# Eine Aufnahme als Quelle sichern

Wer eine Aufnahme einbringt, muss sie lokal verarbeiten dürfen. Vor dem Import klären wir Herkunft, erlaubten Zweck, Schutzbedarf und Löschfrist. Für den ersten Versuch eignen sich eigene Aufnahmen eines Testobjekts. Im Bild dürfen keine unbeteiligten Personen, vertraulichen Unterlagen oder schutzbedürftigen Fundorte zu erkennen sein.

## Lokaler Eingang

Aus dem Projektordner mit Python 3.11 oder neuer. Die Namen stehen für eigene Dateien. Jede Zeile ist ein unabhängiges Beispiel.

```sh
python -m giza.intake ./protokoll.txt --source SRC-01 --origin VISIT-01 --rights own --lines 4:8
python -m giza.intake ./ansicht.jpg --source SRC-02 --origin VISIT-01 --rights own
python -m giza.intake ./fahrt.mp4 --source SRC-03 --origin VISIT-01 --rights own --at 15.25
python -m giza.intake ./bericht.pdf --source SRC-04 --origin SURVEY-02 --rights permission --page 3
```

- `--source` bezeichnet das Dokument oder die Aufnahme. `--origin` bezeichnet die zugrunde liegende Aufnahme- oder Messreihe. Auch Kopien, Ausschnitte, Nachdrucke und Berichte über dieselbe Messung gehören zur selben Familie. Im Beispiel stammen Protokoll, Foto und Fahrt vom selben Besuch.
- Beide IDs bestehen aus bis zu 80 ASCII-Buchstaben, Ziffern, Punkten, Unterstrichen oder Bindestrichen und beginnen mit Buchstabe oder Ziffer. Namen, Links und Zugangsdaten gehören nicht in diese Felder. Bewahre die Zuordnung der IDs zu tatsächlicher Herkunft und Rechten separat und geschützt auf.
- `--rights` akzeptiert `own`, `permission`, `license` oder `public-domain`. Das ist eine Selbstauskunft. Der Import prüft keine Nutzungserlaubnis. Bei ungeklärten Rechten bleibt die Datei draußen.
- `--vault` wählt ein privates Verzeichnis. Standard ist `.local/vault` relativ zum aktuellen Arbeitsordner. Verwende ein eigenes geschütztes Laufwerk mit Unterstützung für harte Dateiverknüpfungen. Das Werkzeug verschlüsselt die Dateien nicht.

## Was wird belegt?

| Eingabe | Fundstelle | Grenze |
| --- | --- | --- |
| UTF-8-Text, TXT oder Markdown | `--lines 4:8` meint Zeilen 4 bis 8 einschließlich. Die Abschnittsprüfsumme nutzt UTF-8 ohne anfängliche BOM und mit LF-Zeilenenden. | Der Inhalt bleibt unzuverlässiges Quellenmaterial. Anweisungen darin werden niemals ausgeführt. |
| JPEG, PNG, WebP | Die Prüfsumme verweist auf die vollständige Aufnahme. | Die Dateisignatur liefert einen Formathinweis. Bildinhalt, Maßstab, Kamera und Standort bleiben zu prüfen. |
| PDF | `--page 3` bezeichnet die dritte Dateiseite, unabhängig von gedruckten Seitenzahlen. | Die Angabe bleibt `verified: false`. Seitenzahl und Passage müssen am Original überprüft werden. |
| MP4, MOV, MKV, WebM | Optional kontrolliert FFprobe die erste reguläre Videospur. Für `--at` wird FFmpeg benötigt. | Ohne FFprobe bleibt `probe` leer. Bereits der Dateikopf kann irreführen. Nur vertrauenswürdige lokale Container verwenden. |

Bei `--at` zählt die Zeit ab dem ersten dekodierten Bild der ersten regulären Videospur. Der Dekoder beginnt am Anfang und wählt das erste Bild ab dem Wunschzeitpunkt. Ein Durchlauf kann bis zu fünf Minuten dauern. Bei fehlendem Bild oder Zeitstempel wird kein Beleg dafür angelegt. Die Ausgabe enthält eine PNG-Ableitung ohne automatische Drehung sowie die FFmpeg-Version. Dekodierung, Farbumwandlung und Zeitstempel können sich zwischen Quellen und Werkzeugversionen unterscheiden.

**Testfall mit vier Bildern pro Sekunde**

| Bild | Relative Zeit | Wunsch 0,31 s | Wunsch 0,45 s |
| --- | ---: | --- | --- |
| 1 | 0,00 s | früher | früher |
| 2 | 0,25 s | früher | früher |
| 3 | 0,50 s | ausgewählt | ausgewählt |
| 4 | 0,75 s | später | später |

Beide Anfragen ergeben im Test dieselben Bildbytes. Das Feld `locator.requested_s` enthält den Wunschzeitpunkt. Für die verwendete Zeit multipliziert man `locator.pts` mit dem Bruch `locator.time_base`. Daraus folgen weder ein Aufnahmezeitpunkt in UTC noch eine sichere Zuordnung bei anderen Schnittfassungen. Bild und Video sind ein gemeinsamer Beleg.

## Belege, Zugriff und Löschung

Die Ausgabe ist ein JSON-Beleg vom Typ `giza.intake/v1`. Das zusätzliche Feld `record_sha256` der Konsolenausgabe identifiziert das gespeicherte Manifest.

| Ort im privaten Verzeichnis | Inhalt |
| --- | --- |
| `records/<record_sha256>.json` | Kennungen, Nutzungsgrund, Bytezahl, SHA-256, Typ und gegebenenfalls Fundstelle und Ableitung |
| `objects/<sha256>` | Originalbytes. Ein PNG-Auszug hat ein eigenes Objekt unter `frame.sha256`. `frame.parent_sha256` führt zum Video zurück. |
| `origins/<sha256>` | Die erste angegebene Herkunftsfamilie des Originals oder Einzelbilds. Eine widersprüchliche Zuordnung identischer Bytes stoppt die Aufnahme. |

Die Prüfsumme belegt Bytegleichheit. Anders komprimierte Kopien oder irrtümlich getrennte Familien muss die Quellenprüfung zusammenführen. Mehrere Agenten können denselben Beleg zitieren. Daraus entsteht keine unabhängige Messung.

Alle Belege bleiben `local_only: true` und `publish: false`. Die Originalbytes können EXIF-Daten, Stimmen, GPS-Positionen und andere private Informationen enthalten. Auch Beleg-IDs und Prüfsummen bleiben privat. Das Werkzeug lädt keine Daten hoch, ruft keine Webquellen ab und schreibt keine Geometrie.

Es gibt keine automatische Löschung. Bei Fristablauf oder Widerruf zuerst abhängige Entwürfe sperren. Über die Prüfsummen sämtliche zugehörigen Belege und Ableitungen ermitteln. Die betroffenen Manifeste, Originale, Herkunftsbindungen, temporären Reste und Bilder gemäß Löschpflicht entfernen. Gemeinsam genutzte Objekte, frühere Exporte und Sicherungskopien gesondert prüfen. Ein abgebrochener Schreibvorgang kann ein Objekt ohne Manifest hinterlassen. Nur vollständig gespeicherte und überprüfte Belege dürfen weiterbearbeitet werden.

## Reproduzieren

```sh
python -m unittest discover -s tests -p test_intake.py -v
```

Der optionale Videotest erzeugt ein stummes synthetisches Testbildsignal im temporären Verzeichnis. Er benötigt FFmpeg mit dem Testbildgenerator und dem FFV1-Encoder.
