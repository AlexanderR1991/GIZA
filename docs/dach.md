# Kann man das Dach aus drei Ansichten vorhersagen?

**Sechs von sechs Prüfpunkten liegen in der Zeichnung höher als im Modell.** Die Abstände reichen von 2,0 bis 6,1 cm im Maßstab der Vorlage. Ein gemeinsamer Fehler im Höhenbezug könnte alle sechs Vorzeichen erklären. Wir haben die Flächen deshalb in der ursprünglichen Versuchslage belassen.

![Dachuntersicht mit vier Ausschnitten je Seite und der Lage des Querprofils](dach.jpg)

## Was in der Datei zu finden ist

[K26 · Kunihiro Morishima, Muographers 2026, PDF S. 18](https://indico.wigner.hu/event/1727/contributions/4704/attachments/3294/6801/Muographers2026_morishima.pdf#page=18) zeigt A, C und F. Die vollständige eingebettete Rastergrafik enthält zusätzlich die Deckenansicht B, die Westansicht D und den Querschnitt E. Sie enthält auch die Legende. Punktierung bedeutet unsichere Daten, Schraffur fehlende Daten. Das ist kein Hinweis auf das Material im schraffierten Bereich.

Alle Ansichten zählen als **eine Quelle**. Die zusätzlichen Schnitte sind in der normalen Seitenansicht ausgeblendet. Zur Reproduktion in der [dokumentierten PDF](../data/nfc.v1.json) das eingebettete Bildobjekt 211 der Seite 18 in Originalgröße prüfen. Das [Messbuch](../data/corridor.v1.json) nennt die SHA-256 des JPEG und ausgewählte Koordinaten. Hier stehen keine Originalaufnahmen oder Planreproduktionen. [HIP Institute](https://vimeo.com/1019127488) beschreibt die endoskopische Photogrammetrie und verweist auf den [Plansatz in BSFE 211](https://doi.org/10.3917/bsfe.211.0068). Eine Identität aller Linien mit dem Erstdruck haben wir nicht geprüft.

## So entsteht Szene 16

1. Im Bild mit 1240 × 2044 Pixeln zählt u ab links, v ab oben. Wir lesen an den Enden des Meterbalkens u = 546 und 611 ab. Ein Pixel entspricht damit rund 15 mm. Eine andere Wahl der Randpixel ändert den Maßstab. Die Dezimalstellen im Rechenweg beschreiben keine Vermessungsgenauigkeit.
2. Die Markierungen E und F liegen in A, B und C bei u ≈ 408 und 631. In D ist die Reihenfolge umgekehrt. Aus den Marken 521 und 744 folgt dieselbe Spanne von 223 Pixeln. Nord zeigt in B nach links. Wir interpretieren die obere Hälfte als Osten. Spiegelt man D mit u′ = 1152 − u, stimmen die fünf verglichenen Stellen je Seite am äußeren Dachrand auf höchstens vier Pixel mit den Längsansichten überein. Das spricht dafür, die obere Reihe von Szene 14 als Projektion der Dachschrägen offenzuhalten.
3. Aus B folgen X = (1441 − v) / 65 und Y = (631 − u) / 65. Die Höhen sind eine Annahme. Der äußere Rand wird auf die B-Marke gelegt, 17 Pixel über A im Osten und 16 im Westen. Für das innere Ende verwenden wir die benachbarte Firstkontur aus C bzw. D, außerhalb der schmalen Spitzen. Die A-Marken liegen in C und D bei v = 195 und 613. Wir übertragen die Nachbarhöhe ohne Korrektur der Längsposition.
4. Je zwei benachbarte Querkanten begrenzen ein Feld. Die [Berechnung](../giza/corridor.py) schneidet an jeder Seite sechs Prozent des Parameterbereichs ab und bildet jeweils zwei Dreiecke. Die **acht Felder** reichen nur bis vor F. Die Lücken zwischen ihnen sind künstlicher Beschnitt. Sie zeigen keine Fugenbreiten. Die Felder haben weder eine Dicke noch eine archäologische Stein-ID. Die Materialwirkung ist frei gestaltet.
5. Erst nach Bildung der Dreiecke werden die sechs Höhen aus E eingesetzt. Der Schnitt liegt rund 3,43 m nördlich von F. Wir verwenden X = (u − 347) / 65 und Z = (1835 − v) / 65. Für jedes X wird die tatsächliche Dreieckshöhe am Schnitt baryzentrisch berechnet. Die Messpunkte liegen auf nur zwei Feldern. Das Verfahren prüft weder die übrigen sechs Felder noch die Lage in der Pyramide.

![Höhenvergleich in Schnitt E, Ablesungen in Türkis und Dreiecksschnitte in Orange](schnitt-e.jpg)

## Hält die zweite Fuge einer Gegenprobe stand?

Die [frühere Auswertung](nordfront.md) bezog jede Ansicht separat auf ihre 9,3-m-Maßlinie. Die Endpunkte dieser Linien fallen nicht zusammen. Eine zweite Ablesung erfolgte ohne Kenntnis der ersten Koordinaten, diesmal von den Spitzen der schwarzen Einschnitte in A und der Höhe der A-Marke in C. Beides sind Lesungen derselben Zeichnung.

| Nordwert A minus C im Maßstab der Zeichnung | Fuge 1 | Fuge 2 | Fuge 3 | Fuge 4 | Fuge 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 03 · getrennte Maßstäbe | +0,7 cm | −7,3 cm | −3,2 cm | −0,7 cm | +1,6 cm |
| 04 · dieselben Ablesungen, gemeinsamer Balken | −1,5 cm | −9,2 cm | −4,6 cm | −1,5 cm | +1,5 cm |
| 04 · zweite Lesung, gemeinsamer Balken | −1,2 cm | −7,4 cm | −3,7 cm | +0,3 cm | +1,4 cm |

Eine zusätzliche Probe lässt die zweite Stelle aus der Einpassung heraus. Aus den Nachbarn 1 und 3 folgt die erwartete Pixelposition in A als A₁ + (C₂ − C₁) × (A₃ − A₁) / (C₃ − C₁). Die tatsächliche Ablesung liegt in der ersten Lesung 4,27 Pixel rechts davon, in der zweiten 3,40 Pixel. Getrennte Nullpunkte und lineare Maßstäbe erklären die Differenz allein also nicht.

Wir verschieben alle sechs beteiligten Strichpositionen unabhängig um jeweils ±1 Pixel und prüfen alle 64 Eckfälle. Die Restdifferenz reicht in der ersten Lesung von +0,24 bis +8,31 Pixel, in der zweiten von −0,63 bis +7,43 Pixel. Bei ±2 Pixeln schließen beide Bereiche Null ein. Diese Empfindlichkeitsprobe ist kein statistisches Konfidenzintervall. Für eine Aussage über den Stein brauchen wir eine höher aufgelöste Darstellung mit eindeutiger Schnitthöhe und einen unabhängig kontrollierten räumlichen Bezug.
