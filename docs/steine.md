# GIZA 02 · Vom Messpunkt zum Stein

Die Datei öffnet mit dem Nordgiebel. Oben rechts die Szene wählen. Mit Ziffernblock 0 zwischen Kamera und freier Ansicht wechseln, mit F12 rendern. In der Objektliste nach „CH3“, „NW9“, „Monolith“ oder „Punkt S01“ suchen. Unter „Benutzerdefinierte Eigenschaften“ stehen Quelle, Fundstelle und Status. Die Sammlungen für Beschriftung, Konturen und Raster lassen sich ausblenden. Eine Blender-Einheit entspricht einem Meter.

| Szene | Was sich untersuchen lässt | Was offen bleibt |
| --- | --- | --- |
| 05 · Nordgiebel | Vier Ausschnitte der Kalksteinblöcke über dem ursprünglichen Eingang. Türkis markiert die Profilangaben, orange die Grenzen unseres Ausschnitts. | Tiefe, Relief, verdeckte Konturen und Anschluss an das Plateau |
| 06 · Sichtflächen | 42 einzeln wählbare Fronten der unteren Granitlagen. Der türkis hervorgehobene Türsturz hat zusätzlich eine Unteransicht über der Tür. | Fehlende Maßketten, Schacht, Schäden, unter dem Boden liegende Teile und Rückseiten |
| 07 · Plateau | 13 Punkte an der oberen Außenkante der südlichen Verkleidung und vier Vermessungsmarken. Die Punktobjekte bestehen jeweils aus einem Vertex. | Zuordnung zu Einzelsteinen, Zwischenflächen und Geländehöhen außerhalb dieser Punkte |
| 08 · Tiefenstudie | Zu 36 Fronten kommen rechtwinklige Seitenflächen nach den interpretierten Ultraschallechos hinzu. Dieselben IDs wie in Szene 06. | Rückflächen, Grundflächen der untersten Lage und sechs unzureichend bestimmte oder angeschnittene Tiefen |

Die [Szenen 01–04](blender.md) halten die historische Studie fest. Für Beobachtungen an erhaltenen Steinen mit Szene 05 oder 06 beginnen. **Eine Lücke bedeutet hier fehlende Information.** Sie belegt keinen Hohlraum. Licht, Farben, Oberflächenkörnung und Strichstärken sind Gestaltungsmittel.

Die [Eingangsdaten](../data/stones.v1.json) trennen drei lokale Messrahmen. Für den Übergang aller drei Systeme auf Petries Modell fehlen geprüfte Passpunkte. Daher bleiben die Szenen getrennt. Keinen Szenenursprung beim Zusammenführen als gemeinsamen Punkt verwenden. Die Jahreszahlen beziehen sich auf die Aufnahme. Für die Lage am heutigen Tag fehlt eine erneute Vermessung.

## 05 · Die Fuge über dem Nordeingang

**E23** · M. Elkarmoty et al. (2023), [NDT & E International 139, 102809](https://doi.org/10.1016/j.ndteint.2023.102809), [S. 2, Abb. 1c und 2d](https://comeval.scu.eg/uploads/8697/8697_7_82066_2023-08-02_01%3B28.pdf#page=2), S. 6 Abb. 7. Aus der auf einem Lasermodell beruhenden Zeichnung wurden Vektorknoten übernommen, in Meter umgerechnet, beschnitten und neu dargestellt. © Die Autoren, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Aufnahmen November 2020, Februar und Oktober 2022.

1. Im PDF der Korrekturfassung werden die Linien in typografischen Punkten ab der linken oberen Seitenecke abgelesen. In Abb. 2d liegen die äußeren X-Teilstriche bei 455,164 und 544,278 pt für −3 und +3 m. Für Y liegen −2 und +5 m bei 298,924 und 194,958 pt. Die übrigen Teilstriche dienen als interne Kontrolle.
2. Die lineare Abbildung jeder Achse lautet v = a + (p − pₐ) · (b − a) / (pᵦ − pₐ). Bei Blick von Norden zeigt die rechte Bildseite nach Westen. Für den lokalen Aufriss gilt in Blender (−X, 0, Y). Die Null ist die Zeichenebene. Aus dem Aufriss folgt keine Ebenheit der Steinoberflächen.
3. Das Fenster reicht horizontal von −2,30 bis +2,30 m und nach oben bis +4,75 m. Seine Kanten sind künstliche Schnitte. An Block 3 bleibt der Streifen unter der unregelmäßigen Innenlinie frei, weil die räumliche Bedeutung der zweiten Kontur unklar ist. Strichmitten und leicht versetzte Linienenden bleiben erhalten. Schmale Spalten im Modell haben damit keine physikalisch bestimmte Breite.

**S25** · T. Schumacher et al. (2025), [Scientific Reports 15, 9275](https://doi.org/10.1038/s41598-025-91115-8), Abb. 1 und Abschnitte H1, H2, V1. Wir schneiden die gezeichnete Mittellinie bei den beiden angegebenen Höhen sowie die Fuge 4/2 an der angegebenen X-Position. Dabei bleiben die Kontrollpunkte von der Achsenkalibrierung ausgeschlossen.

| Profil | Angabe im Artikel | Zeichnung minus Profil, gerundet |
| --- | --- | --- |
| H1, Fuge 3/4 | X = 0 bei Y = 1,40 m | X ca. −4 mm |
| H2, Fuge 3/4 | X = 0 bei Y = 2,00 m | X ca. −10 mm |
| V1, Fuge 4/2 | Y ≈ 2,25 m bei X = 0,40 m | Y ca. +75 mm |

Beide Artikel nutzen die Kampagnen von 2020 bis 2022. Die Abweichungen messen den Unterschied zwischen der vereinfachten Zeichnung und den Profilangaben. Insbesondere V1 spricht gegen eine millimetergenaue Übernahme. Vermessungsfehler, Vereinfachung der Skizze und Profilregistrierung lassen sich so nicht trennen. Die Symbole liegen für die Anzeige vor der Fläche. Zur Auswertung die Eigenschaft „Profil XY m“ verwenden.

## 06 und 08 · Wo endet der Granit?

**M26** · B. Maier et al. (2026), [Scientific Reports 16, 19035](https://doi.org/10.1038/s41598-026-54151-6), [Volltext](https://pmc.ncbi.nlm.nih.gov/articles/PMC13279776/). Maßketten und Echoangaben aus Abb. 2, 4, 8–15 und Tabelle 3 transkribiert, in Millimeter umgerechnet und neu modelliert. © Die Autoren, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Die Ansichten stützen sich auf G. Dormion (2004), *La chambre de Chéops*. Die Ultraschallkampagnen fanden im Februar und Oktober 2022 statt. Die veröffentlichten Frontmaße sind keine neue millimetergenaue Bauaufnahme von 2022.

Ursprung ist die nordwestliche Innenecke auf dem nominellen Fußbodenniveau. X zeigt ostwärts, Y nordwärts und Z nach oben. Der Raum erstreckt sich bis X = 10,470 m und Y = −5,235 m. Wir lesen die Wandansichten in Abb. 8 aus dem Raum heraus. Eine hochgestellte 5 an der Hundertstelstelle bedeutet einen weiteren halben Zentimeter. Die Tabelle nennt die im Programm verwendete Reihenfolge, die bei unvollständigen Ketten an der bemaßten Ecke beginnt.

| Wand | Lage 1 | Lage 2 | Maßkette |
| --- | --- | --- | --- |
| Nord | NW1 bis NW7 ab West, 9,420 m plus 1,050 m Eingang | NW8 bis NW12 und Sturz ab West, 10,470 m | Abb. 2, 4, 9 |
| West | WW1 bis WW5 ab Süd | WW6 bis WW9 ab Süd | Abb. 10–11, jeweils 5,235 m |
| Ost | EW5 bis EW2 ab Süd, 4,765 m | EW6 bis EW8 ab Nord, 5,235 m | Abb. 12–13 |
| Süd | SW10 bis SW4 ab West, 6,970 m | SW19 bis SW13 ab West, 7,520 m einschließlich des ausgelassenen SW13 | Abb. 14–15 |

Die Höhen 1,08 und 1,195 m aus Abb. 9a werden für die anderen Wände als gemeinsame Arbeitsebenen angenommen. Am Nordschaft enden NW6 und NW7 vorsorglich bereits bei 0,80 m. Diese frei gewählte Maskierung ist orange markiert. SW13 am beschädigten Bereich bleibt trotz Breitenangabe offen. Auch EW1, SW1–3 und SW11–12 sind ausgelassen. Lokale Kantenverluste und Unebenheiten an den übrigen Steinen sind nicht erfasst.

**Der bisher am besten prüfbare Fall ist der Sturz.** Seine Front beginnt bei X = 7,36 m und Z = 1,08 m. Sie ist 3,11 m breit und 2,38 m hoch. Die Unterseite über dem 1,05 m breiten Eingang wird im rechtwinkligen Modell 1,34 m weit nach Norden geführt. Die Autoren vergleichen das Rückwandecho mit einer zugänglichen Laserdistanz und berichten eine Übereinstimmung innerhalb von 30 mm. Das gilt allein für diesen Tiefenvergleich. Es ist keine Fehlerschranke für sämtliche Koordinaten.

| Stein | Tabelle 3 | Zeichnung | Folge |
| --- | --- | --- | --- |
| NW9 | 0,70 m | Abb. 9c, 2,00 m | Tiefe offen. Auch das Signal bei etwa 2 m ist mehrdeutig. |
| NW12 | 1,70 m | Abb. 9c, 2,00 m | Tiefe offen |
| WW9 | 1,50 m | Abb. 11c, Lesung 1,505 m | Mögliche Rundung. Auch Abb. 11b weicht ab. Tiefe offen. |
| SW6 | keine Angabe | Abb. 14c, gestrichelt | Tiefe offen |

Die Rückwandechos können auch innere Grenzflächen betreffen. Nur bei übereinstimmenden Angaben und unbeschnittener Front zeigt Szene 08 eine rechtwinklige Näherung nach dem Ansatz der Autoren. Das Modell nimmt an, dass ein einzelner Profilwert über die Front gilt. Alle Rückseiten bleiben offen. Die Kontur einer Seitenfläche in dieser Ansicht ist kein weiterer Messwert.

## 07 · Das erste Stück Plateau

**D15** · G. Dash und J. Paulson, [The 2015 Survey of the Base of the Great Pyramid](https://doi.org/10.1177/030751331610200114), [Tabelle 1, Südseite und Abb. 6](https://www.academia.edu/36742756/The_2015_Survey_of_the_Base_of_the_Great_Pyramid), [Supplement, Südseite](https://www.dashfoundation.org/GDFS2015-coordinates-casing.pdf). Verwendet werden nur die ersten drei Spalten Northing, Easting und Elevation. Die zurückgerechneten Koordinaten am mutmaßlichen Fuß der Verkleidung bleiben ausgeschlossen.

Die Achsen des Giza Plateau Mapping Project werden lokal verschoben. In Metern gilt X = E − 500000, Y = N − 100000 und Z = H − 60. Höhen beziehen sich auf den im Bericht verwendeten Höhenanschluss 472P. Die 60 m sind ein Rechenoffset. S01 bis S13 bezeichnen die Reihenfolge der Messungen von Ost nach West. Es gibt keine nachgewiesene Zuordnung dieser Punkte zu 13 verschiedenen Steinen. Im Südwesten wird die 2015 verwendete Marke W-NW geführt. Die vier Marken bilden keine rekonstruierten Ecken.

Die 13 Höhen reichen von 61,927 bis 61,946 m über dem Meer. Die Skizze links überhöht den Höhenbereich von 19 mm, rechts steht die Draufsicht. Die Punktobjekte enthalten die unverzerrten Werte. Der horizontale Abschlussfehler der Traverse von 4 mm beschreibt das Messnetz. Er lässt sich nicht pauschal auf jeden Kantenpunkt übertragen.

## Fortsetzung

- [Wiener Laserscanprojekt, S. 11–12, Abb. 8](https://www.researchgate.net/publication/237347170_The_Scanning_of_the_Pyramids_Project). Die Gruppe berichtet von einer Digitalisierung der einzelnen Steine der Nordfront aus Laserscan und kalibrierten Fotos. Gesucht werden ein freigegebener Ausschnitt des Giebels, seine Passpunkte und die Transformation zum Plateau.
- [AERA und Aarhus, AERAgram 25, S. 6–9](https://aeraweb.org/wp-content/uploads/2026/05/AERAgram25_1-2.pdf#page=6) und [ISAC 2024–2025, S. 46–47](https://isac.uchicago.edu/publications/annual-report-2024-2025). Der südliche Boden wurde 2024 aufgenommen, weitere Seiten 2025. Nächste Gegenprobe ist die Wiedererkennung der Südkante im Streifen E 499948,264 bis 499986,620 m. Die publizierten Ansichten reichen zur räumlichen Registrierung nicht aus.
- [Pugacheva et al. 2025](https://doi.org/10.1038/s41598-025-29081-4). Für Rohdaten den Abschnitt zur Verfügbarkeit beachten. Die zur Inversion vereinfachte Geometrie kann keine vermessene Steinfläche ersetzen.

Eine neue Aufnahme bekommt eine eigene Epoche. Für einen gemeinsamen räumlichen Anschluss brauchen wir identische, räumlich verteilte Passpunkte, zusätzliche unabhängige Kontrollpunkte und dokumentierte Restfehler. Vorher kein Verschieben per Augenmaß. Die [Aufträge](../data/tasks.json) F01 bis F04 halten die nächsten Prüfungen fest.

## Nachbauen

Blender 4.3.2 und Python ab 3.11. Der Aufbau liest das öffentliche Register und die Eingaben der ersten Studie. Keine Netzverbindung oder Erweiterung nötig. Die Ausgabe bleibt unter `build/`.

```sh
python -m giza.stones
blender -b --factory-startup --python-exit-code 1 -P blender/field.py
blender -b --disable-autoexec build/GIZA-02.blend --python-exit-code 1 -P blender/check.py
```

Der Zusatz `-- 5test 6test 7test 8test` beim Aufbau erzeugt kleine Vorschauen. Für die volle Auflösung `-- 5 6 7 8` verwenden. Der Prüfer testet die Übereinstimmung mit den Eingaben. Seine numerische Toleranz ist keine Aussage über die reale Lagegenauigkeit.
