# Wo berührte die Verkleidung das Pflaster?

An der Nordseite liegen 16 Hinweise auf die frühere Fußlinie über eine Strecke von **51,274 m** verteilt. Zwischen dem 13. und 14. Punkt liegen allein **18,482 m** ohne weiteren Tabellenwert. Eine Gerade durch die Punkte kann zeigen, wie gut die Spuren zueinander passen. Welche Steine dazwischen lagen und welche heute noch stehen, bleibt offen.

## Die 84 Positionen lesen

**D15** · G. Dash und J. Paulson (2016), [The 2015 Survey of the Base of the Great Pyramid](https://doi.org/10.1177/030751331610200114). Die Zahlen stammen aus dem [Supplement, Abschnitt Observations](https://www.dashfoundation.org/GDFS2015-coordinates-casing.pdf). Das [Messbuch](../data/baselines.v1.json) erhält die Zeilenfolge jeder Seite. Auf der Nordseite folgen die Zeilen von West nach Ost, auf der Ostseite von Süd nach Nord, auf der Südseite von Ost nach West und auf der Westseite von Nord nach Süd.

- Im Norden, Osten und Westen erfasste das Team Hinweise an der Unterkante der Verkleidung und auf dem Pflaster. Dazu zählen Ritzlinien und schwächer erkennbare Spuren. An der Ostseite war die Verkleidung weitgehend entfernt. Für eine steingenaue Zuordnung fehlen Belege.
- Im Süden wurden 13 Punkte an der **oberen** Außenkante gemessen. Die Autoren rechneten die vermutete Fußlinie zurück. In diesem Plan stehen die Spalten *Adjusted Northing* und *Easting* (6 und 7). Die räumlichen Messpunkte der Oberkante bleiben in [Szene 07](steine.md#07--das-erste-stück-plateau) separat. Beide Reihen gehen auf dieselben 13 Beobachtungen zurück.

Zur Tabellenangabe im bisherigen Steinregister gilt in der [Autorenfassung](https://www.academia.edu/36742756/The_2015_Survey_of_the_Base_of_the_Great_Pyramid) folgende Zuordnung. Tabelle 1 enthält die vier Festpunkte, Tabelle 2 die Nordseite und Tabelle 3 die Südseite einschließlich der Rückrechnung. Abb. 1–3 zeigen verschiedene Arten von Spuren.

## Gegenprobe am ersten Südpunkt

Für die erste Zeile ist der Nordwert oben 99 885,990 m und am abgeleiteten Fuß 99 884,808 m. Der Unterschied beträgt 1,182 m. Die Höhe von 61,934 m liegt 1,504 m über dem angesetzten Plattformniveau von 60,430 m. Nimmt man je 14 Einheiten Höhe 11 Einheiten Rücksprung an, ergeben sich rund 1,182 m. Bei allen 13 Punkten bleibt die Differenz dieser Näherung zum tabellierten Versatz unter einem Millimeter.

Die publizierte Korrektur der ersten Zeile lautet −1,181 m. Addiert man die gedruckten Werte, landet man einen Millimeter neben dem gedruckten Fußpunkt. Die Tabelle lässt offen, wie stark Rundung und weitere Rechenschritte dazu beitragen. Wir übernehmen die ausgewiesenen Fußpunkte unverändert. Der Vergleich prüft die Spaltenwahl und die Größenordnung. Er liefert keine unabhängige Messung der Böschung oder der Lage.

## Wie gut passen die Spuren auf eine Gerade?

Im GPMP-Netz von 2015 gilt in Metern X = E − 500000 und Y = N − 100000. Das Messbuch speichert zuerst den Nordwert und dann den Ostwert in ganzen Millimetern. Das Programm zieht den Ursprung vor der Umrechnung in Meter ab und gibt jedes Paar als [X, Y] zurück. Die Draufsicht besitzt **keine Höhenwerte**. Eine Zeichenebene bei Z = 0 bezeichnet weder Meereshöhe noch das Niveau des Pflasters. Ein räumlicher Anschluss an Petries Modell oder den Giebel ist offen.

| Seite | Punkte | Spannweite längs | Größte Lücke längs | Ausgleich | Größte Abweichung quer |
| --- | ---: | ---: | ---: | --- | ---: |
| Nord | 16 | 51,274 m | 18,482 m | Y aus X | 8,7 mm |
| Ost | 25 | 15,634 m | 3,256 m | X aus Y | 15,5 mm |
| Süd, abgeleitet | 13 | 38,356 m | 12,311 m | Y aus X | 5,4 mm |
| West | 30 | 49,425 m | 8,713 m | X aus Y | 21,9 mm |

Für jede Seite berechnet [das Programm](../giza/baselines.py) eine eigene ungewichtete Ausgleichsgerade nach der Methode der kleinsten Quadrate. Die größte Abweichung ist der größte absolute Unterschied zwischen Tabellenwert und Gerade entlang der jeweiligen Querachse. Der Wert beschreibt die Streuung der vorhandenen Punkte. Er begrenzt weder den Vermessungsfehler noch die Lage einer Ecke außerhalb des beobachteten Abschnitts. Die Spannweite enthält alle Lücken. Aus ihr lässt sich keine Länge erhaltenen Mauerwerks ableiten.

Am Nordrand ergibt sich näherungsweise Y = 115,1945533 + 0,00072820116 · X. Bei X = −5,299 m liegt der Tabellenwert 115,182 m rund 8,7 mm unter dem rechnerischen Nordwert. Für die Rechnung verwenden wir die lokalen Koordinaten und ungerundeten Regressionskoeffizienten. Eine schon gerundete Steigung kann bei einem Ostwert um 500 000 m das Ergebnis merklich verschieben.

## Lokal nachrechnen

```sh
python -m giza.baselines
python -m unittest -v tests.test_baselines
```

Der Bericht enthält die SHA-256-Prüfsumme des kanonisch codierten Messbuchs. Die Tests prüfen unter anderem die Rückumrechnung aller 84 Positionen, die Reihenfolge, die Seitenzuordnung und den Bezug zur Oberkante im [Steinregister](../data/stones.v1.json).

Für die nächste Gegenprobe braucht es georeferenzierte Detailaufnahmen mit erkennbaren Fugen, dokumentierter Epoche und zusätzlichen Kontrollpunkten. Erst damit kann man prüfen, ob eine Position zu einem konkreten erhaltenen Stein gehört.
