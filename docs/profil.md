# Wie breit ist die sichtbare Stelle?

Der erste Bildtest prüft einen bereits entzerrten, geraden Messabschnitt mit gemeinsamem Maßstab. Er erzeugt keine 3D-Geometrie. Ein schräges Touristenfoto, ein Panorama oder ein Lineal vor einer tiefer liegenden Fuge reichen dafür nicht aus.

## Rechenprobe mit synthetischen Marken

```sh
python -m giza.profile examples/profile-synthetic.json
```

[Die Beispieldaten](../examples/profile-synthetic.json) sind erfunden. A, B und C bestimmen die Gerade. D und E bleiben beim Anpassen verdeckt. Die maximal erlaubte absolute Abweichung aller fünf Marken beträgt in diesem Beispiel 0,25 mm.

| Marke entlang der Zeile | Rolle | Pixel | Referenz in mm | Modell in mm | Modell minus Referenz in mm |
| --- | --- | ---: | ---: | ---: | ---: |
| A | Anpassung | 100 | 0,10 | 0,00 | −0,10 |
| linke Kante | Ablesung | 160 | — | 30,00 | — |
| D | unabhängige Kontrollstelle | 200 | 50,15 | 50,00 | −0,15 |
| B | Anpassung | 300 | 99,80 | 100,00 | +0,20 |
| E | unabhängige Kontrollstelle | 400 | 149,95 | 150,00 | +0,05 |
| rechte Kante | Ablesung | 472 | — | 186,00 | — |
| C | Anpassung | 500 | 200,10 | 200,00 | −0,10 |

Die Gerade minimiert die Summe der quadrierten Abweichungen in Millimetern an den Anpassungsmarken. Für diese Daten gilt $m(x)=0{,}5x-50$. Zwischen den beiden sichtbaren Kanten liegen $186-30=156$ mm. Der Achsenversatz fällt bei der Differenz weg.

**Gegenprobe.** Ändere in einer privaten Kopie allein die Referenz von D auf 52 mm. Die Gerade bleibt gleich. D verfehlt das Ziel um 2 mm. Dann fehlt das Ergebnisfeld `visible_width_mm`. Schon ein einziger Fehler über der Grenze stoppt die Breitenangabe, auch an einer Anpassungsmarke.

## Vorgehen für eine echte Aufnahme

1. Vor dem Auswerten den Zweck, die zulässige Abweichung `limit_mm` und die getrennten Markengruppen im Versuchsplan festhalten. Protokoll und Grenzwert versionieren. Das Programm kann die zeitliche Reihenfolge der Entscheidungen nicht beweisen.
2. Aufnahme und unabhängige Referenzvermessung im [privaten Eingang](medien.md) sichern. Verwende eine entzerrte Aufnahme oder ein gerades Profil, dessen Maßstab in derselben Ebene liegt. Für ein abgeleitetes Bild den Elternbeleg, die Entzerrung und die Kamerakalibrierung separat dokumentieren.
3. In einer privaten Kopie des JSON `mode` auf `real` setzen. `image_receipt` und `survey_receipt` enthalten jeweils den Wert `record_sha256` der beiden Eingangsbelege. Der erste Beleg muss ein Bild oder einen konkreten Videoauszug betreffen. Der zweite muss eine Text- oder PDF-Quelle mit eigener Quellen-ID und Herkunftsfamilie bezeichnen. `survey_locator` nennt die genaue Tabelle, Seite oder Zeilen. Der Test prüft die Beleg- und Objektprüfsummen einschließlich des Elternvideos. Ob die Referenz tatsächlich unabhängig und richtig abgeschrieben ist, muss jemand fachlich prüfen.
4. `basis` auf `rectified-line` oder `ruler` setzen. In `profile_locator` Achse, Zeile, Ursprung, Richtung und Pixelkonvention angeben. Wähle die Richtung steigender Millimeterwerte. Die Liste `controls` benötigt mindestens drei Anpassungsmarken, `checks` mindestens zwei vorher reservierte Kontrollstellen. Keine doppelte ID, Pixel- oder Millimeterposition. Die zwei geordneten Kanten `edges_px` und alle Kontrollstellen müssen innerhalb des aufgespannten Pixelbereichs liegen.
5. Die Unsicherheit der Referenz in `reference_uncertainty_mm` als positive Zahl dokumentieren oder ausdrücklich `"unknown"` setzen. Art, Herleitung und mögliche gemeinsame Fehler im Messprotokoll erläutern.

```sh
python -m giza.profile .local/profil.json --vault .local/vault
```

Der Bericht enthält die Profilprüfsumme, Abweichungen und die Entscheidung. Rückgabecode 0 bedeutet eingehaltene Toleranz, 1 eine Überschreitung und 2 eine ungültige Eingabe. Berichte mit echten Belegen bleiben privat.

**Aussagegrenze.** Die Anpassung gewichtet die Marken gleich. Der Grenzwert ist keine Messunsicherheit. Der Test berechnet kein Konfidenzintervall, prüft weder Bildinhalt noch Entzerrung und erkennt keine gemeinsam verzerrten Kontrollpunkte. Eine bestandene Prüfung erlaubt nur die Angabe einer sichtbaren Strecke entlang dieser Achse. Tiefe, verdeckte Kanten, vollständige Steinbreite und räumliche Lage bleiben offen.
