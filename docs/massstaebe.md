# Vom Plateau zur Schwelle

**Szene 25 öffnen und die Leertaste drücken.** Die Kamera umrundet die drei Hauptpyramiden in 15 Sekunden. Die gezeigten Spitzen gehören zu Rekonstruktionen. Das Gitter liegt in der Nähe der Bezugsebene von Cheops und hat 100 m Abstand. Die hellen Linien an den Flanken markieren 10 m Höhenunterschied. Sie geben keine Steinlagen wieder.

| Szene | Was zu sehen ist | Grenze |
| --- | --- | --- |
| 25 · Das Plateau | Drei historische Idealformen, getrennte Basishöhen, 360°-Umlauf | Das Gelände zwischen den Bauwerken fehlt. |
| 26 · Die drei Mittelpunkte | Dieselben Flächen von oben, Norden oben, Abstände in der Horizontalen | Die Verbindungslinien sind Rechenhilfen. |
| 27 · Die Vorkammer | Drehung um acht Nuten, das Granitblatt, drei Deckenfelder und die Laufmaße | Die Querposition der Kammer ist offen. Die Seitenflächen sind Ausschnitte. |
| 28 · Die Schwelle | Seitenansicht von Osten und fünf Differenzen zwischen Petrie und Smyth | Die kurzen Striche markieren Niveaus. Sie legen die Länge der Steine nicht fest. |

Mit Ziffernblock 0 die Kamera verlassen. Die Objekte der Vorkammer stehen auch in Szene 15 im Maßstab 1 m pro Blender-Einheit. Im Outliner nach „VK · E1“ oder „VK · leaf“ suchen und mit Ziffernblock Punkt zentrieren. Die Sammlung 27d blendet die Decke aus. F12 rendert das aktuelle Bild. Farben und Körnung dienen der Orientierung. Textblöcke 27 bis 29 enthalten Anleitung, [Messbuch](../data/scales.v1.json) und Rechenprobe.

## Warum Chephren höher reicht

Nach [Petrie 1883, §§25, 66–67, 80–81, 92–93](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=164) stehen hier Quadrate mit mittleren Seitenlängen. Die vier Flanken laufen über der Mitte zusammen. Bei Mykerinos fehlen die Länge der Nordseite und der Azimut der Westseite in §80. Für seine Spitze gibt §81 zwei Lösungen. Die alternative Rekonstruktion aus den Granitlagen mit 65,55 m Bauhöhe bleibt im Messbuch.

| Bauwerk | Seite | Bauhöhe | Basis über Cheops | Spitze über Cheops-Basis |
| --- | ---: | ---: | ---: | ---: |
| Cheops | 230,35 m | 146,71 m | 0 m | 146,71 m |
| Chephren | 215,26 m | 143,87 m | +10,11 m | 153,98 m |
| Mykerinos | 105,50 m | 65,13 m | +12,68 m | 77,81 m |

Die Basishöhen stammen aus [Nell und Ruggles, Tabelle 12, Anm. 15](https://arxiv.org/pdf/1302.5622#page=37). Sie referieren Maragioglio und Rinaldi, die ihrerseits Vyse anführen. Für Chephren ergibt sich 12,68 − 2,57 = 10,11 m. Die Autoren nennen als grobe Vergleichswerte 59, 69 und 72 m. Die überlieferten Stellen sind zur Nachrechnung erhalten. Die Genauigkeit des gemeinsamen Höhennetzes ist unbekannt. Die Spitzenlage von Chephren liegt in dieser Rekonstruktion rund 7 m über der von Cheops.

### Eine Strecke geht nicht auf

Die Achsen in §92 weichen um 5 Bogenminuten nach Westen von Nord ab. Ab Cheops sind die tabellierten absoluten Achsbeträge S und W nach Süden und Westen abzutragen. Für den positiven Winkel a = 5′ ergeben sich in Metern x = 0,0254 (S sin a − W cos a) und y = −0,0254 (S cos a + W sin a). X zeigt nach Osten, Y nach Norden und Z nach oben. Der Blender-Drehwinkel jeder Idealform ist das Negative ihres Azimuts. Die Bauachsen in Szene 15 bleiben separat. Es gibt keinen neuen Anschluss ans GPMP-Netz oder an die Globe-Szene.

| Strecke | Hypotenuse in m | Gedruckt in Zoll | Rechnung minus Druck |
| --- | ---: | ---: | ---: |
| Cheops – Chephren | 486,8775 | 19 168,4 | +0,14 mm |
| Cheops – Mykerinos | 936,1579 | 36 857,7 | −27,63 mm |
| Chephren – Mykerinos | 453,9765 | 17 873,2 | −2,82 mm |

Die beiden Achsenketten schließen. Für die lange Strecke liefert die Wurzel aus 29 102² + 22 616² aber 36 856,612 Zoll. Wären beide Komponenten und die direkte Strecke auf den nächsten Zehntelzoll gerundet, könnten höchstens (√2 + 1) × 0,05 × 25,4 = 3,07 mm allein aus dieser Rundung folgen. Der Unterschied ist größer. Die Ursache bleibt offen. Der Test betrifft die gedruckten Zahlen einer Kampagne, nicht die absolute Messgenauigkeit. Das Modell folgt den Achsen.

![Die drei Mittelpunkte in der Horizontalprojektion](mitten.jpg)

## Was an der Vorkammer zusammenpasst

Als örtliche Skizze dient [Smyth, Band II, S. 92–99](https://watchtowerdocuments.org/wp-content/documents/1867_Life_and_Work_at_the_Great_Pyramid_02_Smyth_bw.pdf#page=149), Messungen von 1865. Die Werte stammen aus dem indexierten Text. Eine Prüfung am Druckbild bleibt offen. Die Vergleichsreihe folgt [Petrie, S. 75–79](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=114) und der Zusammenfassung auf [S. 95](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=134).

- Der lokale Nullpunkt der Vorkammer liegt mittig am Nordende auf Bodenhöhe. Für die Anzeige stehen dort X = 284,4, Y = −113,7 und Z = 1692,6 britische Zoll. Petrie setzt hinter den seitlichen Bezug ein Fragezeichen. Die Galerieachse liefert hier nur eine Anzeigeannahme.
- Die Nuten liegen nach Smyth im Osten und Westen an verschiedenen Stationen. Die rückwärtigen Felder bilden ausgewählte sichtbare Bereiche als Ebenen ab. Die Markierungen enden am Boden. Die erste Nut endet höher, an der Unterseite des Granitblatts. An den drei südlichen Westnuten bleibt oben je ein Bereich von 9 Zoll für die gemeldeten Ausrundungen offen. Die Kontur der beschädigten Rippen fehlt.
- Das untere Feld des Granitblatts endet nach 27,5 Zoll. Smyth nennt 27,5 bis 28 Zoll. Die oberen Marken zeigen die anschließenden Randhöhen auf dieser Annahme. Die Bruchfläche bleibt offen. Die Dicke aus dem oberen Plan auf S. 96 ist im Osten um 0,3 und im Westen um 0,2 Zoll größer als der Textwert auf S. 99. Die Unterseite folgt dem Plan. Die verdeckten Enden fehlen.
- Die drei Deckenfelder haben die Längen 41,5, 38,5 und etwa 36,5 Zoll. Ihre Summe von 116,5 Zoll bleibt erhalten. Petrie nennt 116,30 Zoll mittlere Länge und 116,08 Zoll zwischen den östlichen Bodenstationen. Sein mittleres Deckenniveau 1841,8 Zoll und die 1841,5 Zoll am Südende sind verschiedene Angaben.
- Die schmalen Bänder stellen Laufmaße ab der Vorderkante der Großen Stufe dar. Lage quer zur Achse, Breite, Ebene und die Position der beiden eingezeichneten Gangquerschnitte sind schematisch. Der südliche Querschnitt verwendet die Untergrenze der berichteten Ganghöhe. Der Türdurchgang selbst bleibt offen.

![Nuten und Granitblatt, vom Norden gesehen](vorkammer.jpg)

### B03 · Boden und Mauerbasis trennen

Petrie gibt am Ende des Gangbodens 1692,0 und auf dem erhöhten Kammerboden 1692,8 Zoll über dem Pflaster an. Die Differenz von 0,8 Zoll entspricht rechnerisch 20,32 mm. Smyth beschreibt unabhängig etwa 0,8 Zoll. Die Mauerbasis liegt bei 1688,5 Zoll und ist ein dritter Bezug. Aus den Messungen ergibt sich keine heutige Türhöhe.

Petries östliche Laufmaße beginnen an der Galeriesüdwand. Für den Vergleich werden 61,32 Zoll hinzugezählt. Es gibt keine nachträgliche Anpassung der Fugen.

| Ostseite ab Stufe | Petrie in Zoll | Smyth in Zoll | P minus S |
| --- | ---: | ---: | ---: |
| Galeriesüdwand bzw. zweite Bodenmarke | 61,32 | 62,2 | −22,4 mm |
| Granitbeginn | 126,22 | 126,7 | −12,2 mm |
| Nächste Bodenfuge | 173,47 | 173,9 | −10,9 mm |
| Folgende Bodenfuge | 259,73 | 259,7 | +0,8 mm |
| Gangende | 330,36 | 330,3 | +1,5 mm |

Die Zuordnung der zweiten Marke zur Galeriewand ist eine Vergleichshypothese. Beschädigte Stufenkanten, seitlich verschiedene Messlinien und Rundung können die Differenzen beeinflussen. Die enge Übereinstimmung am Gangende belegt keine millimetergenaue Registrierung. B03 bleibt bis zur räumlichen Gegenprobe offen.

![Drei Höhen und der Messvergleich](schwelle.jpg)

## Reproduzieren

Im Projektordner mit Python ab 3.11 und Blender 4.3.2 ausführen. Die vorhandene Datei 06 kann als Ausgangspunkt dienen. Der GitHub-Lauf baut auch die älteren Szenen neu auf.

```sh
python -m giza orchestrate
python -m giza.scales
python -m unittest discover
blender -b --disable-autoexec models/GIZA-06.blend --python-exit-code 1 -P blender/scales.py -- --preview
blender -b --disable-autoexec build/GIZA-07.blend --python-exit-code 1 -P blender/check.py
blender -b --disable-autoexec build/GIZA-07.blend --python-exit-code 1 -P blender/ride.py -- --plateau
```

Offen bleiben insbesondere ein neues gemeinsames Nivellement, die Kontrolle der langen Distanz anhand der ursprünglichen Triangulation und Passpunkte mit individueller Unsicherheit in der Vorkammer. Freie Flächen stehen für fehlende Daten.
