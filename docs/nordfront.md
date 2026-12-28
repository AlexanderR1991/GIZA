# GIZA 03 · Vom Nordgiebel in den Korridor

**Kann man dieselbe Fuge im Grundriss und in der Seitenansicht wiederfinden?** In Szene 13 liegen fünf markierte Stellen an der Ostseite des Nordkorridors. Szene 14 zeigt die zugehörigen Kandidaten aus einer zweiten Ansicht. Die zweite Markierung verdient eine Nachmessung. In unserer Ablesung liegen die beiden Positionen rund sieben Zentimeter auseinander.

## In Blender erkunden

[GIZA-03.blend](../models/GIZA-03.blend) öffnet mit dem Nordgiebel. Oben rechts die Szene wählen, mit Ziffernblock 0 die Kamera verlassen und mit der mittleren Maustaste drehen. F12 rendert die beschriftete Ansicht. Eine Blender-Einheit entspricht einem Meter. Im Texteditor stehen unter „07 NORDFRONT“ diese Notizen und unter „11 Auswertung.json“ die Kontrollwerte. Quelle und Status sind auch in den benutzerdefinierten Eigenschaften der Datenobjekte hinterlegt.

| Szene | Beim Erkunden | Grenze der Aussage |
| --- | --- | --- |
| 09 · Nordfront | „Nord · CH3“ auswählen. Beim Drehen unter die Ansicht sieht man die Tiefenmarken hinter dem Giebel. | Vier bekannte Blocknummern, drei angrenzende Felder ohne Stein-ID und 26 offene Liniensegmente. |
| 10 · Schnitt H1 | Die Sammlung „10b“ blendet die umgekehrte Zuordnung aus dem Anhang ein und aus. | Der Blick von oben vertauscht links und rechts gegenüber Szene 09. Block 3 liegt östlich der Fuge. |
| 11 · Fußlinien | „Spur N01“ und „Spur S01“ mit den [Vermessungsangaben](baselines.md) vergleichen. | 84 Positionen im Plan. Die 13 südlichen Fußpunkte sind abgeleitet. |
| 12 · Nordkorridor | „12a“ und „12b“ einzeln betrachten. | Zwei vereinfachte Myonenmodelle desselben Raums. |
| 13 · Drei Schnitte | Die drei Schnitte drehen und die fünf markierten Stellen mit Szene 14 vergleichen. | 87 aus einer Zeichnung abgelesene Punkte. Linien zwischen ihnen sind Lesehilfen. |
| 14 · Ostwand | „Wandfeld L1“ bis „L4“ zeigen die untere Reihe, „U1“ bis „U5“ die obere. | Neun Ausschnitte im Aufriss. Lage quer zur Wand, obere und untere Enden sowie Tiefen sind offen. |

[01–04](blender.md) und [05–08](steine.md) sind erhalten. Die Szenen teilen **keinen geprüften räumlichen Ursprung**. Für den Giebel gehören 09 und 10 zusammen. Szene 11 nutzt die horizontalen Achsen von 07. 12 hat einen eigenen Bezugsrahmen. 13 und 14 lassen sich entlang der Korridorachse vergleichen. Die Farben, Lichtverhältnisse und Gesteinstexturen sind Illustrationen. Unmodellierte Stellen sind Wissenslücken.

## 13 und 14 · Was tragen die drei Ansichten?

**K26** · Kunihiro Morishima, Nagoya University, [Muographers 2026, PDF S. 18, Three-view drawing of SP-NFC](https://indico.wigner.hu/event/1727/contributions/4704/attachments/3294/6801/Muographers2026_morishima.pdf#page=18). Der Vortrag zeigt eine Rekonstruktion aus Endoskopbildern und LiDAR. Verwendet wurden die gedruckten Maße und eigene Ablesungen aus den drei sichtbaren Ansichten. Die Originalpunktwolke liegt GIZA nicht vor. Das Vortragsjahr ist kein neuer Vermessungszeitpunkt.

Die Vergleichstabelle nennt 2,0 m Breite, 2,2 m Höhe und 9,3 m Länge für die Photogrammetrie. Im Grundriss ist an anderer Stelle eine Querstrecke von 2,3 m bemaßt, im Längsschnitt eine lokale Höhe von 1,6 m. Für die Skalierung gilt jeweils die **im betreffenden Bild** vermaßte Strecke. Nur die Zeichnung des Querschnitts F zeigt hier unmittelbar die Giebelform. Außerhalb von F wird kein gleichbleibendes Dach unterstellt.

### Ablesung reproduzieren

[Messbuch K26](../data/nfc.v1.json) · [Berechnung](../giza/nfc.py). Die Seite verwendet drei sichtbare Ausschnitte derselben 1240 × 2044 Pixel großen Rastergrafik. Pixelursprung links oben. Die Offsets in der Tabelle werden vom Pixelpaar des eingebetteten Bildes abgezogen. Alle weiteren Einträge beziehen sich auf die so verschobenen Koordinaten. Das Messbuch enthält nur ausgewählte Ablesungen.

| Schnitt | Offset u, v | Länge je horizontalem Pixel | Länge je vertikalem Pixel | Lokaler Nullpunkt in Pixeln |
| --- | --- | --- | --- | --- |
| A · Grundriss | 110, 830 | 9,3 m / 605 | 2,3 m / 149 | 521, 200 |
| C · Blick nach Osten | 110, 0 | 9,3 m / 608 | 1,6 m / 102 | 521, 195 |
| F · Blick nach Süden | 0, 0 | 2,0 m / 130 | 2,2 m / 146 | 817, 1840 |

Der Nullpunkt ist eine Arbeitshypothese aus den Schnittmarken. F bestimmt die Längsstation, A die Höhe. Als Mittellinie dient die Mitte der Markierungen C und D. Der Abstand von C zur Mittellinie ist hier vernachlässigt. Für jede Achse gilt (Nullpunkt − Ablesung) × Länge je Pixel. Blender verwendet X nach Osten, Y nach Norden und Z nach oben. A liegt in XY, C in YZ und F in XZ. Die Parallelprojektion der Wand in Szene 14 liegt auf X = 0. Das bezeichnet die Zeichenebene. Aus dem Aufriss folgt keine Lage der Wand in der Gangmitte.

Am Schnitt F unterscheiden sich die nächstgelegenen Ablesungen für Ost und West um ungefähr 2 cm und weniger als 1 cm, für First und Boden um etwa 1 und 3 cm. Das prüft Achsen und Größenordnungen intern. Es liefert keine absolute Genauigkeit. Die Linien enden vor unsicherem Material, etwa am schraffierten Teil des Bodens.

### Fünf mögliche Fugen

Im Grundriss sind fünf Einschnitte der Ostkontur erkennbar. In C schneiden wir die fünf zugehörigen Striche der unteren Reihe bei v = 195. Ihre Reihenfolge und Lage sprechen für die Paarung. Die Zuordnung ist vorläufig. Alle Werte beruhen auf derselben Abbildung.

| Von Nord nach Süd | u in A | u in C | Nordwert A − C |
| --- | ---: | ---: | ---: |
| 1 | 223 | 222 | +0,7 cm |
| **2** | **269** | **263** | **−7,3 cm** |
| 3 | 338 | 335 | −3,2 cm |
| 4 | 410 | 409 | −0,7 cm |
| 5 | 512 | 513 | +1,6 cm |

Beispiel für Fuge 2. Die Differenz beträgt (521 − 269) × 9,3 / 605 − (521 − 263) × 9,3 / 608 ≈ −0,073 m. Schon ein Pixel entspricht gut 1,5 cm. Verschiebt man in beiden Ansichten Fugenstrich und Nullpunkt gegenläufig um jeweils einen Pixel, ändert sich die Differenz um bis zu 6,1 cm bei fester Skalierung. Das ist eine Empfindlichkeitsrechnung. Aus diesen Daten lässt sich kein baulicher Versatz ableiten.

Oben werden nur die Zeilen 130 bis 180, unten 190 bis 247 dargestellt. Die Zwischenräume sind frei gewählte Masken. Die Kontur zwischen den abgelesenen seitlichen Grenzen wird geradlinig angenähert. Es fehlen eine metrische Kontrollaufnahme und eine belastbare Zuordnung zur Nordfassade. Die neun Felder bleiben deshalb Projektionen.

## 09 und 10 · Wo endet der Kalkstein?

**E23** · M. Elkarmoty et al. (2023), [NDT & E International 139, 102809](https://doi.org/10.1016/j.ndteint.2023.102809), [Korrekturfassung S. 2, Abb. 1c und 2d](https://comeval.scu.eg/uploads/8697/8697_7_82066_2023-08-02_01%3B28.pdf#page=2), S. 6 Abb. 7 und 9, S. 9 Anhang A. © Die Autoren, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Vektorknoten ausgewählt, in Meter umgerechnet, beschnitten und neu gruppiert. [Messbuch](../data/north.v1.json) und [Berechnung](../giza/north.py). Die Pfadnummern sind nullbasierte Indizes in PyMuPDF 1.26.6, Seite 2, get_drawings(). Die SHA-256-Prüfsumme der verwendeten PDF steht im Messbuch.

Die [Achsen aus Szene 05](steine.md) bleiben erhalten. Das neue Fenster reicht horizontal von −3,45 bis +3,45 m und vertikal von −1,95 bis +4,95 m. Die vier Projektionen umfassen zusammen rund 28,46 m² gegenüber 23,16 m² im älteren Ausschnitt. Die Differenz betrifft die abgebildete Fläche. Aus der Projektion lässt sich keine tatsächliche Oberfläche berechnen. A, B und C bezeichnen angrenzende Felder ohne archäologische Blocknummer.

Die Seitenlinien der oberen Blöcke enden an den schrägen Fugen. Für einen Anschluss wird der Endpunkt auf die aufnehmende Linie projiziert. Der größte Eingriff entspricht rund 1,5 mm im Maßstab der Zeichnung. Bei CH2 liegt der Knick schon bei X ≈ 2,284 m. Die alte Szene führte die schräge Fuge bis zum früheren Bildrand bei 2,30 m fort und schloss dadurch ein kleines Dreieck ein. 09 korrigiert diese Stelle. Die Auslassung unter CH3 bleibt bestehen. Für die Ortsgenauigkeit ist weiterhin der Unterschied von rund 75 mm am [Kontrollprofil V1](https://doi.org/10.1038/s41598-025-91115-8) relevant.

| Block | Ultraschall auf H1 bei Höhe 1,40 m | Haupttext und vertikales Profil | Anhang A |
| --- | --- | --- | --- |
| 3 · Osten | 0,84 bis 0,90 m | ca. 0,87 m | 0,80 m |
| 4 · Westen | 0,79 bis 0,81 m | ca. 0,80 m | 0,87 m |

Die Radarinterpretation in Abschnitt 3.1 und die Ultraschallbeschreibung in 3.2 stützen dieselbe Reihenfolge. Anhang A nennt in der Beschreibung der Simulation die umgekehrte Zuordnung. Beide Angaben bleiben sichtbar. Die Darstellung verwendet für beide Alternativen die X-Stationen der vertikalen Profile bei ±0,40 m und legt sie zum Vergleich auf H1. Ein Punkt ist ein Vergleichswert, kein gemessener Einzelreflektor an dieser exakten Stelle. Die Bänder umfassen die genannten Minima und Maxima über die Profilabschnitte. Sie zeigen weder eine durchgehende Rückfläche noch Konfidenzintervalle.

## 12 · Zwei Messungen desselben Korridors

**P23** · S. Procureur et al. (2023), [Nature Communications 14, 1144](https://doi.org/10.1038/s41467-023-36351-0), [Tabelle 1 auf S. 11](https://pmc.ncbi.nlm.nih.gov/articles/PMC9981702/), Abb. 3a und 5 sowie Methoden. Die Rahmen geben die zwei unabhängigen Auswertungen von Nagoya und CEA wieder. Nagoya schätzt die Länge auf 9,06 ± 0,07 m, CEA auf 9,23 ± 0,48 m. Gegenüber den gerundeten 9,3 m aus K26 sind die Zentralwerte um 24 bzw. 7 cm kürzer. Das ist kein statistischer Widerspruchstest. Die Definitionen der Endflächen, unregelmäßige Begrenzungen und die Unsicherheit der Photogrammetrie bleiben zu klären.

Die Fußnote der Tabelle zählt X nach Süden, Y nach Westen ab dem absteigenden Gang. Der Text nennt bei der Beschreibung des Ursprungs auch die Giebelmitte. Abb. 3a zeigt eine nach Norden positive x-Achse. Hier gelten konsequent die Tabellenzeichen. Die Nordkante des Vergleichsrahmens liegt bei Blender (−Y, −X, Z) bezogen auf ihre untere Mitte. Die geschätzten Neigungen sind mit 0° vereinbar. Für den Vergleich werden beide Rahmen waagerecht dargestellt, die publizierten Winkel und Fehler stehen im Datensatz. Es gibt keine automatische Verbindung zu Szene 09 oder 13.

## Wo die nächste Messung ansetzen kann

- **Nordfassade.** W. Neubauer et al., [CIPA 2005, S. 5, Abb. 8](https://www.cipaheritagedocumentation.org/wp-content/uploads/2018/12/Neubauer-e.a.-Combined-high-resolution-laser-scanning-and-photogrammetrical-documentation-of-the-pyramids-at-Giza.pdf#page=5), zeigen die Digitalisierung einzelner Steine aus Scan und Foto mit PHIDIAS. Der [Projektbericht](https://www.researchgate.net/publication/237347170_The_Scanning_of_the_Pyramids_Project) beschreibt das lokale Netz. Für die Übernahme fehlen uns der tatsächliche Ausschnitt mit 3D-Knoten, die geprüfte Transformation ins Plateaunetz und die Nutzungsbedingungen. Eine perspektivische Abbildung ist dafür unzureichend.
- **Messprofile.** [Schumacher et al. 2025](https://doi.org/10.1038/s41598-025-91115-8) nennen in „Data availability“ eine Bezugsmöglichkeit auf begründete Anfrage. Wichtig sind Profilspuren samt Richtung und Passpunkten für H1, H2 und V1. [Pugacheva et al.](https://doi.org/10.1038/s41598-025-29081-4) ergänzen den Vergleich mit elektrischer Widerstandstomographie. Die räumliche Verteilung des Widerstands ist keine steingenaue Kantengeometrie.
- **Korridor.** Zuerst eine höher aufgelöste Fassung mit Zuordnung von Fuge 2, Schnittlage A und Profil F prüfen. Für eine Einpassung in die Nordfassade braucht es gemeinsame, verteilte 3D-Passpunkte und zusätzliche zurückgehaltene Kontrollpunkte. Keine dieser Quellen berechtigt für sich zu einer geschlossenen Wand.

## Lokal nachbauen

Im Repo mit Python ab 3.11 und Blender 4.3.2 getestet. Die Eingabedateien sind im Repo enthalten. Der Aufbau liest keine fremden Blend-Dateien ein. Die Zahlen hinter dem letzten Doppelstrich wählen die gewünschten Renderings.

```sh
python -m giza.north
python -m giza.nfc
python -m giza.baselines
python -m unittest discover
blender -b --factory-startup --python-exit-code 1 -P blender/north.py -- 9 10 11 12 13 14
blender -b --disable-autoexec build/GIZA-03.blend --python-exit-code 1 -P blender/check.py
```

Der letzte Schritt öffnet die Datei und vergleicht unter anderem Quelltexte, Koordinaten, Flächen, fehlende Tiefen und Verbindungen mit den Messbüchern. Für den geprüften Stand im Repository denselben Befehl mit models/GIZA-03.blend ausführen. Geometrie und Datensätze sind reproduzierbar. Blender-Dateien können bei erneutem Speichern unterschiedliche Binärprüfsummen erhalten.
