# Wo die Bauwelt noch keinen Anschluss hat

Diese Gegenproben helfen bei der nächsten Registrierung. Sie erzeugen keine neuen Körper in GIZA 05. Winkelähnlichkeit, räumliche Passung und Baugeschichte sind getrennte Fragen.

## Über der Königskammer

[Monnier, Laroze und Ciavatti, 2026](https://dspace.cuni.cz/handle/20.500.11956/216626), *Prague Egyptological Studies* 37, S. 93–115, stellen mehrere Beobachtungen aus den Entlastungskammern vor. Für die folgenden Rechnungen genügen die veröffentlichten Maße.

| Stelle | Angabe der Autoren | Eigene Probe |
| --- | --- | --- |
| Wellington-Kammer, 1-C2, Abb. 3 | Basis 1,20 m, Oberkante 0,73 m, Höhe 1,14 m, Schräge 1,24 m, Winkel 67,7° | Bei senkrechter Gegenkante ergeben sich aus 0,47 m Rücksprung und 1,14 m Höhe rund 1,233 m und 67,59°. Die gerundeten Maße erklären einen kleinen Unterschied. |
| Nelson-Kammer, 1-C3, S. 97 und Abb. 4 | Mindestens 6,16 m Länge, Winkel 112,2° | Der Nebenwinkel 67,8° liegt um 0,1° neben der Angabe für 1-C2. |
| Campbell-Kammer, Ostwand, Abb. 9–11 | Vier Laserbeobachtungen erreichen 4,18 m hinter der Wand | Die Sicht reicht mindestens so weit. Es fehlen eine Endfläche und die einzelnen 3D-Punkte für eine Eintragung. |

**Waren die beiden schrägen Flächen früher ein Paar?** Die Autoren untersuchen die Möglichkeit einer Wiederverwendung. Die Profile sind aus verschiedenen Richtungen gesehen. Eine frühere Berührung wäre erst über Flächennormalen, Abmessungen, Auflager, Bearbeitungsspuren und den verfügbaren Raum zu beurteilen. Die Winkel allein lassen mehrere Anordnungen zu. Als Gegenprobe auch die übrigen zugänglichen Schrägflächen einbeziehen. So lässt sich prüfen, ob eine Ähnlichkeit von 0,1° in dieser Stichprobe selten ist.

Nächster sinnvoller Schritt ist eine eigenständige Profilstudie mit zwei lokalen Rahmen. Für 1-C3 keine unbekannte Tiefe aus dem geschätzten Volumen zurückrechnen. Die aktuelle Lage bleibt von jedem Versuch einer früheren Anordnung getrennt.

## Nördlich des Bauwerks

[Goodman, Giza Reports I, Kap. 3](https://www.academia.edu/36669448/Giza_Reports_Vol_1_Project_History_Survey_Ceramics_and_the_Main_Street_and_Gallery_III_4_Operations), Abschnitt *Resulting Grid Orientation* und Tabelle 3.1, S. 100, geben eine Kontrolle für die Achsrichtung im GPMP-Netz. Von GP10 nach GP9 folgt aus den Tabellenwerten eine Norddifferenz von +4,241 m und eine Ostdifferenz von −511,071 m. Daraus ergeben sich horizontal 511,089 m und ein Azimut von 270° 28′ 31,6″. Gegenüber dem aus den Polaris-Beobachtungen gemittelten Wert von 270° 28′ 30″ bleiben 1,6″ Unterschied. Die Richtung ist bereits zur Orientierung des Netzes verwendet worden. Damit prüfen wir die Lesung der Tabelle und die Achsenkonvention.

Die Rechnung liefert keinen Punkt auf dem Giebel. Für F07 bleiben gemeinsame Punkte im Scan und im Netz sowie mindestens ein unabhängiger Prüfpunkt erforderlich. Einen Höhenfestpunkt mit ungenauer Lage nicht als räumlichen Punkt einsetzen.

```python
from math import atan2, degrees, hypot
print(hypot(1.14, 1.20 - .73), degrees(atan2(1.14, 1.20 - .73)))
print(180 - 112.2 - 67.7)
north, east = 4.241, -511.071
azimuth = degrees(atan2(east, north)) % 360
print(hypot(north, east), azimuth, (azimuth - 270)*3600 - 28*60 - 30)
```

[Koordinaten der Bauwelt](bauwerk.md) · [Arbeitsaufträge](../data/tasks.json)
