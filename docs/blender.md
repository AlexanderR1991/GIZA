# GIZA 01 · Königskammer

Öffne in Blender 4.3.2 oder neuer die Szenenauswahl oben rechts. Jede Szene hat eine eigene Kamera. Mit Ziffernblock 0 wechselst du zwischen Kamera und freier Ansicht. F12 rendert die aktuelle Szene. Das Modell braucht keine externen Texturen oder Erweiterungen.

## Vier Ansichten

1. **Königskammer · Schnitt** zeigt die West- und Nordwand. Die Deckenfelder sind als verknüpfte Kopien um 3,55 m angehoben. Balken 2 ist türkis markiert. Die farbigen Kanten zeigen Nord und Süd. Die Sammlungen 01 bis 05 enthalten zusätzliche Elemente nur für die Darstellung.
2. **Innenraum · Augenhöhe** zeigt die angenäherte Kammer in ihrer Modellposition. Die Kamera blickt aus 1,70 m Höhe nach Westen. Für eine freie Erkundung Kameraansicht verlassen und über Ansicht → Navigation den Gehmodus starten. Die Sammlung 15 enthält die beiden Messprofile, Sammlung 22 die verstärkten Fugenlinien. Zur Vermessung nur die Grundflächen im Bearbeitungsmodus verwenden. Licht, Granitstruktur und Kantenrundungen sind illustrativ.
3. **Cheops · Baukörper** zeigt 13 Messpunkte, fünf Verbindungslinien und die Lage der Kammer. Orange markiert Stationen und Raumhülle. Die Linien verbinden ausgewählte Messstellen. Sie beschreiben keine Gangquerschnitte. Fehlende X-Werte bleiben leer. Blick aus östlicher Richtung, Norden rechts.
4. **Verkleidung · Idealform** zeigt die ursprüngliche Hülle als glatte, quadratische Annäherung. Das Raster auf der Bezugsebene hat 10 m Abstand. Es gibt hier weder ein Geländeaufmaß noch eine Rekonstruktion des heutigen Verwitterungszustands.

Im Texteditor liegen die Eingangsdaten und die Gegenprobe. Die Objekte tragen unter „Benutzerdefinierte Eigenschaften“ ihre Herkunft und den Modellstatus. Originale bleiben extern. Die Datei enthält keine ausführbaren Startskripte.

## Maßstab und Grenzen

1 Blender-Einheit entspricht 1 m. Ursprung ist die Basismitte auf Petries Pflasterniveau. Die lokalen Gebäudeachsen zeigen ungefähr nach Osten (+X), Norden (+Y) und oben (+Z). Eine geografische Einpassung fehlt. Historische britische Zoll werden näherungsweise mit 0,0254 m umgerechnet. Zusätzliche Stellen sichern die Reproduzierbarkeit der Rechnung.

- **Hülle.** Petrie §25, S. 43. Mittlere Seite 9068,8 ±0,5 in. Aus der Neigung bestimmte Höhe 5776 ±7 in. Die Modellspitze über der Mitte ist eine Idealisierung.
- **Lage.** S. 83, §55. Die Achsmitten an der Basis ergeben +2,507 m und −11,019 m. Die Mitten der Höhenbereiche von Boden und Decke ergeben +42,991 und +48,835 m. Aus den gegenüberliegenden Wänden folgt die Modellbreite von 5,243 m. Die Länge von 10,472 m folgt aus den beiden Deckenprofilen. Der Abstand der basalen Wandkoordinaten ist 12,7 mm größer. Wir skalieren die Profile nicht um.
- **Wände.** S. 81–83, §52–55 und Smyth II S. 105–111. Vier obere Kurse von je 47,040 in geben unten 41,94 in sichtbare Höhe. Die erste Lage reicht unter den realen Boden. Der Sturz verbindet die zweite und dritte Lage. Die obersten Fugen folgen Petrie. Die unteren Fugen sind eine Arbeitshypothese aus Smyths groben Maßketten, teils aus Einzellängen und Summen erschlossen. Die dritte Ostlage bleibt mangels sicherer Lesung ungeteilt. Das ist keine Aussage über die Anzahl ihrer Steine. Der Zugang reicht im Modell bis zur ersten Fuge. Die beschädigten Schachtmünder sind vereinfacht, der südliche mit der Breite an der Lagerfuge. Kein Schachtverlauf wird extrapoliert.
- **Boden.** Smyth II S. 103–104. Sechs Streifen werden anhand beider Endreihen auf die Modelllänge eingepasst. Die Teilstrecken jedes Streifens werden auf die Raumtiefe normiert. Die beiden südlichen Halbsteine sind angenähert. Der gestörte Nordwestrand ist eben ergänzt. Zwanzig Anzeigefelder ergeben keine gesicherte Steinzahl.
- **Decke.** Petrie S. 81–82, §53. Je zwei sichtbare Endbreiten begrenzen neun Felder. Reihenfolge von Ost nach West. Die Verbindung der Endpunkte ist eine gerade Interpolation. Unbekannt bleiben Verlauf, Dicke und Überstand. Die unklare Lesart an Fuge 4 bleibt in den Daten. Boden, Wand und Dach erhalten für die Ansicht 11,5 / 17 / 18 cm Anzeigetiefe. Jeder dieser Modifikatoren lässt sich ausschalten.
- **Sarkophag.** Petrie S. 84–86, §57–59. Offener Körper nach mittleren Maßebenen, mit abgesenktem Westrand. Die Nordwestecke und die beiden westlichen Wandabstände vor dem Anheben bestimmen die angenäherte historische Stellung. Das ergibt rund 2,06° Drehung um +Z. Drei unbenutzte Abstände weichen um +8,3, −21,4 und +2,6 mm ab (Modell minus Tabelle). Neigung, Schiefwinkligkeit, Ausbrüche, Deckelnut und Stiftlöcher sind ausgelassen. Die ursprüngliche Position bleibt offen.
- **Baukörper.** Petrie S. 95, §64. Die Messpunkte beschreiben verschiedene Merkmale wie Böden, Wandansätze und Dächer. Der virtuelle Endpunkt der Galerie ist kein vermessener Stein. Der Körper der Königskammer in Szene 03 markiert nur das lichte Raumvolumen.

## Quellen

- W. M. Flinders Petrie, *The Pyramids and Temples of Gizeh*, 1883. [Hülle](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=82) · [Decke](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=120) · [Lage](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=122) · [Truhe](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=124) · [Messpunkte](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=134).
- C. Piazzi Smyth, *Life and Work at the Great Pyramid*, Bd. II, 1867, Messungen 1865. [S. 103–111](https://watchtowerdocuments.org/wp-content/documents/1867_Life_and_Work_at_the_Great_Pyramid_02_Smyth_bw.pdf#page=161) · [Zweiter Scan](https://upload.wikimedia.org/wikipedia/commons/2/21/Life_and_Work_at_the_Great_Pyramid_During_the_Months_of_January%2C_February%2C_March%2C_and_April%2C_A.D_..._%28IA_lifeandworkatgr02smytgoog%29.pdf#page=178). Zwei Textfassungen derselben Quelle. Vor jeder Genauigkeitssteigerung die widersprüchlichen Wandtabellen am Druck und an einer neuen Vermessung prüfen.

## Reproduktion

Im [GIZA-Projekt](https://github.com/AlexanderR1991/GIZA) vom Hauptverzeichnis aus ausführen. Die Ausgabe landet unter `build/GIZA-01.blend`. Der Neuaufbau schreibt nur in den Ausgabeordner. Die abgelegte Datei unter `models/` bleibt erhalten. Der Prüfer vergleicht die Modellmerkmale. Blender-Dateien müssen beim Wiederaufbau nicht bytegleich sein.

```sh
python -m giza study
blender -b --factory-startup --python-exit-code 1 -P blender/build.py
blender -b --disable-autoexec build/GIZA-01.blend --python-exit-code 1 -P blender/check.py
```

Mit `-- 1view 3view` am Ende des Aufbauaufrufs entstehen zusätzlich zwei Ansichten. Die vollständige Kamerareihe lässt sich mit `-- 1 2 3 4` rendern.
