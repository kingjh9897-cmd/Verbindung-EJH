#!/usr/bin/env python3
"""Verify the latest OTA package and every current entry point. No signing secrets."""
import hashlib
import json
import plistlib
import re
import zipfile
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse, parse_qs

root = Path(__file__).resolve().parents[1]
base = "https://kingjh9897-cmd.github.io/Verbindung-EJH/"
meta = json.loads((root / "latest.json").read_text())
version = meta["version"]
assert re.fullmatch(r"\d+\.\d+\.\d+", version)
assert meta["ipa"] == f"EJH-{version}.ipa"
assert meta["manifest"] == f"manifest-{version}.plist"
assert meta["installPage"] == f"update-{version}.html"
ipa = root / meta["ipa"]
assert ipa.stat().st_size == meta["size"], "IPA size mismatch"
with ipa.open("rb") as f:
    assert hashlib.file_digest(f, "sha256").hexdigest() == meta["sha256"], "IPA digest mismatch"
with zipfile.ZipFile(ipa) as z:
    assert z.testzip() is None, "Damaged IPA"
    info = plistlib.loads(z.read("Payload/EJH.app/Info.plist"))
assert info["CFBundleShortVersionString"] == version
assert str(info["CFBundleVersion"]) == str(meta["build"])
assert info["CFBundleIdentifier"] == meta["bundleIdentifier"]
for name in ("manifest.plist", meta["manifest"]):
    item = plistlib.loads((root / name).read_bytes())["items"][0]
    assert item["assets"][0]["url"] == base + meta["ipa"], name
    assert item["metadata"]["bundle-identifier"] == meta["bundleIdentifier"], name
    assert item["metadata"]["bundle-version"] == str(meta["build"]), name

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href", "")
            if href.startswith("itms-services:"):
                self.links.append(href)

for name in ("index.html", meta["installPage"]):
    html = (root / name).read_text()
    parser = Links()
    parser.feed(html)
    assert len(parser.links) == 1, name
    query = parse_qs(urlparse(parser.links[0]).query)
    assert query["action"] == ["download-manifest"], name
    assert query["url"] == [base + meta["manifest"]], name
    assert f"Version {version}" in html, name
print(f"Verified EJH {version}, build {meta['build']}: IPA, manifests and installation pages agree.")

# Detect uploaded, staged releases which were never promoted to latest.json.
for staged in root.glob("staged-*.json"):
    candidate = json.loads(staged.read_text())
    if int(candidate["build"]) > int(meta["build"]) and (root / candidate["ipa"]).is_file():
        raise SystemExit(f"Uploaded release {candidate['version']} has not been promoted to latest.json; update index and manifest together.")
