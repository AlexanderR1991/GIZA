# Was liegt über der Königskammer?

Von der Decke der Königskammer bis zum inneren First liegen fünf niedrige Räume übereinander. Die Oberseiten der Granitbalken sind uneben. Deshalb können zwei Messungen derselben Kammer je nach Stelle unterschiedliche Höhen ergeben. Im Modell bleiben die Ost- und Westprofile getrennt. Nur ausgewählte sichtbare Flächen sind gefüllt.

![Drehbare Ansicht der oberen Kammern](oben.jpg)

## In Blender erkunden

- **22 · Über der Königskammer** öffnet sich zuerst. Die Leertaste dreht die Kamera in 15 Sekunden einmal um den Aufbau. Mit Ziffernblock 0 in die freie Ansicht wechseln. Die bernsteinfarbenen Felder sind die fünf von der Forschungsgruppe vorgeschlagenen Verschlusssteine. Ihre frühere Funktion bleibt eine Deutung.
- **23 · Zwei Abschrägungen** stellt zwei Profile im selben Maßstab nebeneinander. Die Ansichten sind gegeneinander um 90° gedreht. Die Position auf dem Blatt dient dem Vergleich.
- **24 · Die Ostwand** schaut in der obersten Kammer nach Osten. Die rote Marke zeigt die ungefähre Stelle einer offenen Fuge. Norden liegt links.
- **15 · Bauwerk** führt zur ganzen Pyramide. Suche im Outliner nach `Oben · 48-C5` oder `Oben · 1-C3`. Die neuen Objekte sind dieselben wie in 22. Die Umrisse von neun Deckenfeldern und 20 Bodenfeldern sowie die 42 Referenzflächen der Königskammer in 22 kommen aus dem bisherigen Modell. Änderungen an den Arbeitskopien in 22 werden nicht automatisch nach 15 zurückgeschrieben.
- Im Texteditor der Datei enthalten die Einträge 24 bis 26 Anleitung, [Messbuch](../data/upper.v1.json) und Rechenprobe. Oberflächenkörnung und Farben sind synthetisch. Freie Bereiche im Modell stehen für fehlende Geometrie.

## Eine Höhe aus zwei Zeichnungen

Wir messen in Abb. 8 auf S. 104 von [Monnier, Laroze und Ciavatti](https://dspace.cuni.cz/handle/20.500.11956/216626) zwei Stirnansichten. Bei einer Seitenwiedergabe von 1078 × 1531 Pixeln liegt der Nullpunkt links oben. Die 5-m-Skala reicht von u = 450 bis 617. Für die Höhe gilt (954 − v) × 5 / 167 Meter. Die Rasterkoordinaten sind manuelle Näherungen. Eine Dezimalstelle in der Auswertung ist als Lesehilfe zu verstehen.

| Ebene | v im Blick nach Osten | v im Blick nach Westen | Höhe über dem Boden, ungefähr |
| --- | ---: | ---: | ---: |
| Boden der Königskammer | 954 | 954 | 0 m |
| Decke der Königskammer | 759 | 758,5 | 5,8–5,9 m |
| C1 · Davison | 664,5 | 664 | 8,7 m |
| C2 · Wellington | 575,5 | 575,5 | 11,3 m |
| C3 · Nelson | 481,5 | 481,5 | 14,1 m |
| C4 · Lady Arbuthnot | 386 | 387 | 17,0 m |
| C5 · Campbell, Innenfirst | 253 | 253 | 21,0 m |

**Was ändert ein Pixel?** Am Bauwerk entspricht ein Pixel der Grafik etwa 3 cm. Wird nur die Länge des Maßstabsbalkens mit 166 oder 168 statt 167 Pixeln angesetzt, reicht die errechnete Firsthöhe von 20,86 bis 21,11 m. Das ist eine Empfindlichkeitsprobe. Weitere Unsicherheiten beim Anlegen der Linien kommen hinzu.

[Vyse, Band II, Anhang S. 112](https://watchtowerdocuments.org/wp-content/documents/1840_Operations_Carried_Out_at_the_Pyramids_of_Gizeh_vol_02_Howa.pdf#page=164) gibt vom Königskammerboden zum Dach der Campbell-Kammer 69 Fuß 3 Zoll an. Das sind 21,1074 m. Der genaue Zielpunkt ist nicht näher angegeben. Dieses Maß wurde zur Kontrolle zurückgehalten. Für C5 beziehen sich seine minimalen und maximalen Höhen nur auf die Mitte.

Die Höhen von 1-C2 und 1-C3 lassen sich zusätzlich in Abb. 2 vergleichen. Dort ist der 1-m-Balken rund 71 Pixel lang. Die oberen Kanten liegen etwa 201 Pixel auseinander, entsprechend 2,83 m. Aus Abb. 8 erhalten wir 2,81 m. Beide Abbildungen stammen aus derselben Untersuchung.

## Wie die Lage im Gebäude entsteht

1. Die Mitte des historischen Königskammerbodens ist der Anzeigeursprung. +X zeigt nach Osten, +Y nach Norden, +Z nach oben. Der [Rahmen von GIZA 04](bauwerk.md) bleibt erhalten.
2. In der Ostansicht lesen wir Y über (288 − u) × 5 / 167, in der Westansicht über (u − 772) × 5 / 167 ab. Keine der Ansichten liefert den fehlenden X-Wert. Wir setzen die Stirnseiten vorläufig symmetrisch bei ± der halben Ost-West-Länge der jeweiligen Kammer nach Vyse. Genau diese Annahme muss ein gemeinsames Messnetz ersetzen.
3. Je Kammer werden an beiden Enden Dach und Boden separat abgelesen. Die dünnen Verbindungslinien dienen der Orientierung. Eine genaue Form zwischen den Enden ist unbekannt. Die Profile 1-C2 und 1-C3 liegen nahe dem östlichen Ende der jeweiligen Nordwand. Der obere Knick von 1-C3 ist in Abb. 2 gegenüber dem Ostende von 1-C2 um etwa 6 Pixel nach Westen versetzt. Auch diese Platzierung bleibt vorläufig.
4. Die Ausschnitte oben stammen aus Abb. 8. Die Nummern der Ostwand folgen Abb. 9. Die Reihen 40 bis 43 sind nur in kleinen Ausschnitten erkennbar. Aus der Zeichnung lassen sich weder Fugenbreiten noch Rückseiten ableiten. Die Ostwand liegt auf einer gemeinsamen Zeichenebene. Die im Text beschriebene Nacharbeit an 45 und 46 darf daraus nicht in Zentimetern bestimmt werden.

## Welche Kanten passen zusammen?

![Zwei lokale Profile im gleichen Maßstab](profile.jpg)

**1-C2, Wellington.** Blick aus dem Schacht nach Westen. Für das Profil des östlichsten Nordwandsteins gelten 1,20 m unten, 0,73 m oben und 1,14 m Höhe. Bei lotrechter Gegenkante ergeben sich aus 0,47 m Rücksprung und 1,14 m Höhe eine Schräge von 1,233 m und 67,59°. Abb. 3 nennt 1,24 m und 67,7°. Die Anzeige verwendet die drei linearen Maße. Die gerundeten Kontrollwerte bleiben daneben erhalten.

**1-C3, Nelson.** Blick nach Norden. Die Oberkante misst 6,16 m, links ist das Profil 1,08 m hoch. Die Unterkante fällt um 1,5° nach Osten. Nach 6,16 m bedeutet das einen Höhenunterschied von rund 16 cm. Hier endet unsere untere Hilfslinie. Die Ecke ist gerundet. Der Schnitt der mathematisch verlängerten Flanken wäre bei x ≈ 6,67 m. Dieser Punkt existiert nur in der Rechnung. Die gestrichelte Linie in 23 zeigt die Richtung der Abschrägung. Weder Radius noch Blocktiefe sind bekannt.

**Warum 0,1° allein wenig entscheiden.** Gegen die Oberkante liefert der Nebenwinkel 180° − 112,2° = 67,8°. Gegen die Unterkante gibt Abb. 4 dagegen 66,3° an. Im Vergleich mit 67,7° ergeben sich 0,1° oder 1,4°. Die Winkelgenauigkeit ist nicht ausreichend dokumentiert, um daraus ein früheres Zusammenpassen abzuleiten. Die beiden vorgeschlagenen Rückbauten auf 1,25 m Höhe sind Hypothesen und bleiben außerhalb der Bauwelt.

## Was bis 4,18 m sichtbar ist

![Ostwand der Campbell-Kammer mit Lage der Fuge und getrennten Maßlinien](campbell.jpg)

Laut Abb. 9–11 und Text S. 103–107 liegen vier erfasste Laserpunkte hinter der Ostwand. Der beschriebene Spalt beginnt an der unteren Nordecke von 48-C5. Zwei horizontale Maße, 4,18 und 3,96 m, laufen im Schnitt bis zur selben östlichen Bezugslinie. Die Maßanfänge unterscheiden sich um 22 cm. Die beiden Zahlen erlauben keinen Schluss auf die Spaltbreite oder die Zahl möglicher Gänge. Die Einzelkoordinaten der Punkte und das Ende der Fuge sind unbekannt. Die Maßlinien stehen deshalb als Diagramm unter der Wand.

## Setzlinien und Fugen

[Flinders Petrie, §§62–63, S. 91–94](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=130) unterscheidet Setzlinien und Fugen. In 22 markieren weiße Striche die Linien und rote die Fugen. Die vier eindimensionalen Reihen sind je für sich mittig platziert. Ihre Strichhöhe und der Abstand von der Decke sind Anzeigehilfen. Nur die Längsstationen stammen aus diesen Angaben. C3 Nord endet bei fraglichen 479 Zoll. Das Ende der Granitblöcke nennt er separat bei 503 Zoll.

| Wand | Nullpunkt | Abstand der äußeren Setzlinien |
| --- | --- | ---: |
| C2 Süd | Bearbeitete Westkante | 435,8 − 22,3 = 413,5 Zoll |
| C4 Nord | Ostende | 450,6 − 37,8 = 412,8 Zoll |
| C4 Süd | Ostende | 446,5 − 32,6 = 413,9 Zoll |

Petrie gibt für die Königskammer darunter 412,8 Zoll im Norden und 412,5 im Süden an. Die äußeren Linien in C4 Nord liegen also genau eine seiner gemessenen Kammerlängen auseinander. Für eine senkrechte Übertragung müssten wir außerdem wissen, wie weit die Nullpunkte der oberen Räume gegeneinander versetzt sind.

## Die Daten, die den nächsten Schritt ermöglichen

Der [Missionsbericht von Ciavatti et al.](https://doi.org/10.4000/14fx6), §§5–9, beschreibt 289 Scannerpositionen, über 24.000 Fotografien, die Einmessung über die Große Galerie und eine blockweise Modellierung in Blender. Die Angabe von 1 Pixel pro Millimeter bei den Orthofotos beschreibt deren Auflösung. Der Fehler einer räumlichen Einpassung lässt sich daraus nicht bestimmen.

Wir haben weder die Rohpunktwolke noch das Blender-Modell der Mission übernommen. Die Kampagne von 2024 und ihre spätere Auswertung zählen als eine Quellenfamilie. Für F11 wären zulässig nutzbare, über mehrere Ebenen verteilte XYZ-Punkte mit Koordinatensystem, Unsicherheiten und einer separaten Prüfmarke besonders wertvoll. F12 prüft die Winkelfrage gegen eine vorab definierte Auswahl anderer Steine. [Arbeitsaufträge](../data/tasks.json)

## Nachbauen

```sh
python -m giza.upper
python -m unittest discover
blender -b --disable-autoexec models/GIZA-05.blend --python-exit-code 1 -P blender/upper.py -- --preview
blender -b --disable-autoexec build/GIZA-06.blend --python-exit-code 1 -P blender/check.py
blender -b --disable-autoexec build/GIZA-06.blend --python-exit-code 1 -P blender/ride.py -- --orbit
```

Der [Blender-Workflow](https://github.com/AlexanderR1991/GIZA/actions/workflows/model.yml) erstellt auch die Vorgänger 04 und 05 neu, prüft die Geometrie nach dem erneuten Öffnen und stellt beim manuellen Start ein Paket mit dem aktuellen Modell, Video, Ansichten und Messbericht bereit. Die ältere [Gangstudie](gang.md) bleibt im Modell erhalten.
