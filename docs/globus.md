# Szene 18 · Gizeh auf dem Globus

**Die Mitte der Cheopspyramide liegt nach unserer Rechnung ungefähr bei 29,979180° N und 31,134204° O.** Die sechs Nachkommastellen helfen beim Vergleichen. Die absolute Lagegenauigkeit ist unbekannt. Die Ortsmarke bezieht sich auf die GPS-Beobachtung vom 26. Februar 2018.

In Blender zeigt F12 die beschriftete Ansicht. Zum Drehen mit Ziffernblock 0 die Kamera verlassen und die Sammlung **18d** mit dem Zielkreis und den Beschriftungen ausblenden. Der orange Punkt in **18c** bleibt auf dem Globus. Das Gradnetz hat 15° Abstand. Die helle Linie ist der Äquator, der kräftigere türkise Fluss der Nil. Der Maßstab des Erdellipsoids ist 1 zu 2 Millionen. Symbolgröße und Abstand der Linien von der Oberfläche dienen der Lesbarkeit. Die Szene enthält weder Gelände noch eine Einpassung der lokalen 3D-Modelle.

## Vom Gipfel zur Basismitte

| Bezug | GPMP Nord in m | GPMP Ost in m | Grundlage |
| --- | ---: | ---: | --- |
| Gipfelmarke E1, auch GI.5 oder G1.5 | 99 998,554 | 499 997,917 | [Dash 2018, S. 18–20](https://aeraweb.org/wp-content/uploads/2022/08/aeragram19_1.pdf#page=18) |
| Nominelle Mitte des Rasters | 100 000,000 | 500 000,000 | [Lehner, Giza, Meter by Meter](https://aeraweb.org/giza-meter-by-meter/) |
| Schnitt der rekonstruierten Verkleidungsdiagonalen | 100 000,023 | 499 999,987 | [Dash 2015, S. 11, Anm. 9 auf S. 14](https://aeraweb.org/wp-content/uploads/2022/08/aeragram16_2.pdf#page=11) |

Die GPS-Messung gilt für die Marke **E1** auf dem Gipfelplateau. Dash gibt für sie 29° 58′ 45,00041″ N und 31° 08′ 03,05680″ O auf WGS84 an. Die Basismitte von 2015 liegt horizontal **1,469 m nördlich und 2,070 m östlich** davon. Dash nennt für seine Mitte im lokalen Raster ±4,9 cm je Achse. Die Unsicherheit der GPS-Lösung ist in dem Bericht nicht beziffert.

Für diese kurze Strecke setzt die [Rechnung](../giza/globe.py) den Maßstab eins und nähert die astronomische Nordrichtung des GPMP-Rasters durch geodätisch Nord an. Das WGS84-Ellipsoid hat die große Halbachse 6 378 137 m und die inverse Abplattung 298,257223563. An E1 entsprechen einem Breitengrad rund 110 852,09 m und einem Längengrad 96 506,43 m. Zur Breite von E1 addieren wir 1,469 geteilt durch den ersten Wert, zur Länge 2,070 geteilt durch den zweiten. Die Ausrichtung der Pyramidenkanten spielt für diese Rechnung keine Rolle.

**Gegenprobe.** Der Mastfuß auf dem Plateau hat eine eigene Position. Dash 2018 setzt auf S. 19 für gleiche Wege nach Norden und Osten dieselbe Anzahl Bogensekunden an. Das ergibt bei der Länge rund 22 cm Unterschied zur lokalen Ellipsoidrechnung. Außerdem ist der Mastfuß aus E1 abgeleitet. Zur Prüfung von Maßstab und Drehung braucht es weitere unabhängig gemessene Passpunkte mit bekanntem Bezugssystem und Messzeitpunkt.

Die GPMP-Höhe von E1 beträgt 197,555 m. Sie bezieht sich über die Marke 472P auf den Meeresspiegel von Alexandria. Sie liefert keine ellipsoidische Höhe. Siehe [Goodman 2007, Giza Reports I, Kap. 3, S. 97–100 und Tab. 3.1](https://www.academia.edu/36669448/Giza_Reports_Vol_1_Project_History_Survey_Ceramics_and_the_Main_Street_and_Gallery_III_4_Operations). Die älteren Winkelangaben auf dem Helmert-Ellipsoid stehen bei Lehner und bleiben von der WGS84-Beobachtung getrennt.

## Kartengrundlage

[Land 1:50 Mio.](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_50m_land.geojson) und [Flüsse 1:110 Mio.](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_rivers_lake_centerlines.geojson) von [Natural Earth, Public Domain](https://www.naturalearthdata.com/about/terms-of-use/). Für die [kompakte Karte](../data/coast.json) wurden Landringe ab 0,5 Quadratgrad gewählt, die künstlichen Kanten am Datumswechsel und am Südpol ausgelassen und vom Flussdatensatz nur der Nil übernommen. Douglas-Peucker-Vereinfachung in Längen- und Breitengraden mit Toleranzen von 0,18° für Land und 0,06° für den Nil, danach Rundung auf 0,01°. Kleine Inseln, Uferdetails und Flussarme können fehlen. Die Linien illustrieren die heutige Geografie.

`python -m giza.globe` liefert die Rechenwerte und die Prüfsummen. Die Projektion im Modell nutzt +X für 0° Länge am Äquator, +Y für 90° Ost am Äquator und +Z für den Nordpol.
