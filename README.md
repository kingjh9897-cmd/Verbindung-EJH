# EJH Installationsseite

Die aktuelle signierte Version ist 0.2.2 (Build 13).

- `index.html`: Hauptseite mit direktem OTA-Link, ohne JavaScript oder stillen Rückfall auf alte Versionen.
- `manifest.plist`: Alias zur aktuellen IPA, auch für alte gecachte HTML-Seiten.
- Versionsgebundene IPA, Manifest und Installationsseite vermeiden wiederverwendete Download-URLs.
- `latest.json`: Metadaten für die spätere Update-Erkennung in EJH.
- `Scripts/validate_release.py`: prüft Dateihash, Größe, Info.plist, Manifest und beide Installationslinks. Bei jedem Push wird ein separater Ubuntu-Validierungsworkflow ausgeführt. GitHub Pages (Branch-Deployment) wartet nicht automatisch auf diesen Test.

Für neue Releases zuerst die signierte versionierte IPA hochladen, danach alle aktuellen Metadaten, Hauptseite und beide Manifest-Verweise gemeinsam aktualisieren. Vor Veröffentlichung den Validator ausführen. Alte Dateien nicht überschreiben; Versionslinks beibehalten. Browser/CDN-Caches sind nicht vollständig durch HTML kontrollierbar. Der versionsspezifische Link bleibt als Alternative. Keine Zertifikatsschlüssel oder Passwörter hier speichern.

Nach dem IPA-Upload muss die geprüfte staged-Version in latest.json, index.html und manifest.plist gemeinsam aktiviert werden. Der Validator meldet jetzt einen Fehler, wenn ein neueres vorbereitetes Paket vorhanden ist, die Update-Metadaten aber noch auf eine ältere Version zeigen.
