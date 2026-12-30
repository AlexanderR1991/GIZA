# Gizeh · Wo müsste das dritte Quadrat liegen?

**Wie findest du die Pyramide des Mykerinos, wenn du im Grundriss nur Cheops und Chephren siehst?** Aus Petries Messungen kennen wir den Richtungswechsel und das Verhältnis der beiden Strecken. Damit kannst du den dritten Mittelpunkt konstruieren und mit seinem Spiegelort vergleichen.

[Den Winkel selbst einstellen](https://alexanderr1991.github.io/GIZA/studien.html#versuche) · [Spiegelprobe in 3D](https://alexanderr1991.github.io/GIZA/plateau.html#gizeh/spiegel) · [Maßstäbliche Zeichnung](https://github.com/AlexanderR1991/VENUS/blob/7c969e3cbf178f6ab3f00360432d95b8be454fbc/research/giza.svg)

## Vom Messbuch zum Grundriss

A steht für Cheops, B für Chephren und C für Mykerinos. Die [Achskomponenten bei Petrie, § 92](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=164) ergeben im Bild mit positiver Richtung nach rechts und unten die folgenden Verschiebungen. Alle drei Zeilen verwenden britische Zoll. Ein Zoll entspricht 0,0254 m.

| Von | Grundseite | Zum nächsten Mittelpunkt | Nach rechts | Nach unten |
| --- | ---: | --- | ---: | ---: |
| A · Cheops | 9 068,8 | B | −13 165,8 | 13 931,6 |
| B · Chephren | 8 474,9 | C | −9 450,2 | 15 170,4 |
| C · Mykerinos | 4 153,6 | — | — | — |

Petries Nordachse weicht um fünf Bogenminuten nach Westen ab. Cheops und Chephren sind mit ihren Seiten bis auf wenige Bogenminuten an den Himmelsrichtungen ausgerichtet. [Nell und Ruggles, S. 28–32](https://arxiv.org/pdf/1302.5622#page=28) beschreiben kleine Unterschiede zwischen den Seiten. Die beiden Schritte zusammen ergeben für A → C rund **936,16 m**. Der aus den Achsen errechnete Abstand ist um 27,63 mm kürzer als Petries gedruckte Direktstrecke. Die [Prüfung der Rundung](../docs/massstaebe.md#eine-strecke-geht-nicht-auf) lässt die Ursache offen. Die Schablone verwendet die Achsmaße.

## Zwei fast gleiche Schritte

Nimmt man die Grundseite der **jeweils ersten** Pyramide als Einheit, ergeben sich aus den historischen Achsmaßen zwei fast gleiche Werte.

| Zwischen den Mittelpunkten | Abstand | Bezugsseite | Abstand / Seite |
| --- | ---: | ---: | ---: |
| Cheops → Chephren | 486,88 m | 230,35 m | 2,113665 |
| Chephren → Mykerinos | 453,98 m | 215,26 m | 2,108944 |

Der Unterschied beträgt **0,224 %** bezogen auf den Mittelwert. Das beschreibt die Messdaten. Ob jemand diese Beziehung plante, ist unklar. [Petrie selbst hielt eine geplante Verbindung der Mittelpunkte für unwahrscheinlich](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=164). Die drei Seitenlängen stammen aus den [§§ 25](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=82), [66](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=136) und [80](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=150). Für Mykerinos fehlte die Nordseite. Gerechnet wurde vor dem Runden, mit den [Werten aus GIZA 07](https://github.com/AlexanderR1991/GIZA/blob/ecc25fe55aafa3cad1526bc1f2bb54aa1efa0ba4/data/scales.v1.json).

**Die Vorhersage.** Man geht von A nach B. In B biegt man um rund 11,46° nach links ab und geht noch 93,24 % der ersten Strecke. So erreicht man im Modell näherungsweise C. Die Seitenlängen A, B und C verhalten sich wie 1 zu 0,9345 zu 0,4580. Als Kontrolle drehen wir um denselben Winkel nach rechts. Nur der Mittelpunkt wird gespiegelt. Die idealisierten Quadratseiten bleiben im Modell parallel. Abstand, Knick und Größen ergeben zusammen eine Schablone. Die fast gleichen Schritte zählen nicht als zusätzlicher unabhängiger Beleg.

In Bildkoordinaten (rechts, unten) mit $u=B-A$ und $R(x,y)=(-y,x)$ lautet dieselbe Vorhersage

$$C=B+0{,}91383237\,u-0{,}18527191\,R(u).$$

## Eine einzelne Pyramide · was leisten π und der Goldene Schnitt?

Für die rekonstruierte Cheopspyramide liefern die Maße von Petrie mit Höhe $h$ und Grundseite $b$ das Verhältnis $r=h/b≈0{,}63691$. Daraus folgen für eine gerade quadratische Pyramide zwei auffällige Zahlen.

| Größe | Formel | Cheops |
| --- | --- | ---: |
| Grundumfang durch doppelte Höhe | $2/r$ | 3,14017 ≈ π |
| Höhe einer Seitenfläche durch halbe Grundseite | $\sqrt{1+4r^2}$ | 1,61945 ≈ φ |

Beide Zahlen hängen von **derselben** Proportion ab. Wer sie einzeln als Belege wertet, zählt dieselbe Information doppelt. Eine Absicht lässt sich daraus nicht ableiten.

Für die erste Höhenrekonstruktion im [Messbuch](../data/scales.v1.json) ergeben sich für Cheops, Chephren und Mykerinos die Verhältnisse 0,63691, 0,66833 und 0,61730. Für Mykerinos enthält das Messbuch außerdem eine zweite mögliche Höhe. Die [Formstudie](plateau/form.md) und [Hans Jelittos Planetenvergleich](jelitto/rechnung.md) zeigen, wie sich die Wahl der Maße auswirkt.

## Was die Radarfenster zeigen

Die Lage der drei Mittelpunkte diente in VENUS als Schablone für stark vergrößerte Quadrate. In keinem der sieben untersuchten Gebiete erreichte die Anordnung die vorab festgelegte Schwelle. Die Radarbilder liefern dafür keine Höhenmessung.

[Prüfplan](https://github.com/AlexanderR1991/VENUS/blob/7c969e3cbf178f6ab3f00360432d95b8be454fbc/docs/giza-plan.md) · [Messwerte und Gegenproben](https://github.com/AlexanderR1991/VENUS/blob/7c969e3cbf178f6ab3f00360432d95b8be454fbc/research/giza.md) · [Weitere Radartests](README.md#vergleich-mit-radaraufnahmen-der-venus)

### Eine historische Verbindung zur Venus

In [§25 auf Seite 43](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=82) erwähnt Petrie einen Stab, den die Expedition zum Venustransit von 1874 auf der Cheopspyramide errichtet hatte. Er bezog ihn in seine Vermessung ein. Das verbindet zwei Messkampagnen des 19. Jahrhunderts. Über den Zweck der Pyramide sagt es nichts aus.
