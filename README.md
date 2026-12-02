# Aypec Translator

Die mobile Web-App übersetzt eingegebenen oder diktierten Text und fotografierte Schrift. Im Gesprächsmodus wählen zwei Personen ihre Sprachen und sprechen oder tippen abwechselnd. Die Übersetzung wird angezeigt und, soweit das Gerät eine passende Stimme bereitstellt, vorgelesen.

## Mobile Web-App starten

```sh
python -m http.server 3000 --directory mobile
```

Auf demselben Computer ist die App unter http://localhost:3000 erreichbar. Für Kamera und Mikrofon auf dem Handy die bereitgestellte **HTTPS-Adresse direkt in Safari oder Chrome öffnen** und den jeweiligen Zugriff erlauben. Die Spracherkennung hängt von Browser, Sprache und dem Sprachdienst ab. Falls der Browser sie sperrt, kannst du in den Textfeldern das Mikrofon deiner Bildschirmtastatur verwenden. Beim Diktieren mit „Automatisch“ verwendet das Mikrofon die Browsersprache. Wähle die Ausgangssprache ausdrücklich, wenn du in einer anderen Sprache diktierst. Für ein Gespräch müssen beide Sprachen ausdrücklich gewählt werden.

„Kamera starten“ zeigt die Live-Vorschau. „Aufnehmen und übersetzen“ erkennt und übersetzt den Text aus dem aufgenommenen Bild. Alternativ kannst du ein vorhandenes Foto auswählen. Die Texterkennung lädt Sprachmodelle und verarbeitet das Foto im Browser. Der erkannte Text wird wie jeder andere Eingabetext über MyMemory übersetzt. Dafür ist eine Internetverbindung erforderlich. Bei „Automatisch“ erkennt die Foto-Funktion deutsche und englische Schrift. Für weitere Sprachen wähle vor der Aufnahme die Sprache des Fotos.

## Cloudflare Pages mit GitHub verbinden

Im gewünschten Cloudflare-Konto unter **Workers & Pages → Create → Pages → Connect to Git** dieses Repository auswählen.

| Einstellung | Wert |
| --- | --- |
| Production branch | `main` |
| Framework preset | None |
| Build command | leer lassen |
| Build output directory | `mobile` |
| Root directory | Repository-Stammverzeichnis |

Nach dem Deployment die von Cloudflare angezeigte HTTPS-Adresse auf dem Handy öffnen. Künftige Änderungen an `main` werden bei aktiver Git-Integration automatisch ausgerollt.

## Windows-App starten

```powershell
py -m pip install -r requirements.txt
py main.py
```

Die Windows-App aus dem ZIP ist eine separate Desktop-Version für die Textübersetzung. Das neue Logo ist auch dort enthalten.
