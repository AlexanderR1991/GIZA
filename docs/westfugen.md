# Zwischen zwei Vermessungen

**Lassen sich die Bodenfugen allein durch eine Verschiebung in Deckung bringen?** Der erste Versuch nutzt die westlichen Enden der Bodenfugen 1 bis 8. Alle weiteren Westfugen mit zwei Angaben bleiben für die Gegenprobe frei. Die Fugen folgen hier in ihrer Reihenfolge. Die Abstände auf der waagerechten Achse sind keine Ganglängen.

![Bei allen zwölf zurückgehaltenen Bodenfugen liegt Petrie nach dem Vergleich zwischen 6,9 und 27,4 mm weiter südlich](westfugen.svg)

## Eine Fuge nachrechnen

Für die ersten acht Fugen ziehen wir Smyths Schrägmaß von Petries Schrägmaß ab, jeweils in englischen Zoll. Sortiert stehen dort 123,94 · 124,16 · 124,16 · 124,17 · 124,25 · 124,29 · 124,36 · 124,65. Die Mitte zwischen dem vierten und fünften Wert ist **124,21 Zoll**. Diesen Versatz addieren wir fortan zu Smyths Angaben.

Bei F21 bleibt (1174,22 − 1049,3 − 124,21) × 25,4 = **18,034 mm**. Bei F20 sind es **20,320 mm**. Ihre Differenz ist −2,286 mm. Das erklärt, warum sich die Länge eines einzelnen Bodenfeldes auf gut zwei Millimeter gleichen kann, obwohl die Lage seiner Enden um fast zwei Zentimeter abweicht.

Der Wert für F09 bleibt frei. Ein Anschluss von der einen oder der anderen Nachbarfuge ergäbe zwei verschiedene Schätzungen. Bei der Durchsicht der Quellen bleiben insbesondere die Varianten für F13 und F19 in Smyths Tabellen zu prüfen. Die Darstellung verwendet die Summenspalte auf S. 13. Selbst wenn man diese beiden Prüfstellen auslässt, haben alle übrigen zehn Kontrollwerte dasselbe Vorzeichen.

## Was wir prüfen können

Die Abweichungen sind räumlich geordnet. Die Messwerte stammen aus aufeinanderfolgenden Abschnitten, in denen sich ein Fehler mit fortpflanzen kann. Zwölf gleiche Vorzeichen dürfen daher nicht wie zwölf unabhängige Münzwürfe bewertet werden. Schon ein anderer Nullpunkt, ein verrutschter Messstab oder unterschiedliche Bezugskanten könnten das Ergebnis verändern. Die Daten belegen keine Bewegung der Steine.

Petrie prüft auf [S. 57](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=96) fünf Abschnitte zusätzlich mit Messstäben. Die Differenzen der an den Stationen abgelesenen Zahlen reproduzieren alle fünf Bandmaße. Unten stehen die Beträge der Strecken in Zoll. Die letzte Spalte ist das Stabmaß minus das Bandmaß in Millimetern.

| Von | Bis | Band | Stab | Differenz |
| --- | --- | ---: | ---: | ---: |
| Boden 5 | Boden 6 | 59,42 | 59,45 | +0,76 |
| Wand 7 | Boden 8 | 22,72 | 22,72 | 0,00 |
| Wand 14 | Boden 15 | 11,60 | 11,58 | −0,51 |
| Wand 14 | Boden 16 | 36,92 | 36,93 | +0,25 |
| Wand 15 | Boden 16 | 3,53 | 3,47 | −1,52 |

Das kontrolliert unsere Übertragung von Petries Tabelle. Die fünf Vergleiche gehören derselben Kampagne an. Die Stabdifferenzen sind keine Fehlergrenzen für den gesamten Gang.

## Nächste Gegenprobe

Eine dritte Vermessung könnte die beiden letzten schrägen Fugen mit den parallelen Rissen vergleichen. Dazu die Ausrichtung an anderen, gut erkennbaren Stellen bestimmen und danach den Abstand an beiden Rändern messen. Insbesondere wäre zu prüfen, ob der Unterschied von rund **26,4 cm** zwischen westlicher und östlicher Feldlänge erhalten ist. Dieser Vergleich ist unabhängig vom jeweiligen Längennullpunkt.

[Gangstudie und Quellen](gang.md) · [Daten](../data/passage.v1.json) · [Rechnung](../giza/passage.py) · [Tests](../tests/test_passage.py)

`python -m giza.station_plot` erzeugt die Grafik aus dem aktuellen Messbuch. Der Test vergleicht sie mit der abgebildeten Datei.
