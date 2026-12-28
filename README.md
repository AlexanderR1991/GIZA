# GIZA · Die Cheopspyramide in Blender

**Warum liegen zwei Fugen mitten im Gang so schräg?** In GIZA 05 kannst du vom Nordeingang aus 25 Meter in die Pyramide fahren. Unterwegs begegnen dir 82 historische Messmarken aus zwei Vermessungen. An der letzten Bodenfuge liegt das östliche Ende fast 40 Zentimeter näher am Eingang als das westliche.

[**Kamerafahrt ansehen · 25 s**](https://raw.githubusercontent.com/AlexanderR1991/GIZA/main/docs/GIZA-05.mp4) · [**GIZA-05.blend herunterladen**](https://raw.githubusercontent.com/AlexanderR1991/GIZA/main/models/GIZA-05.blend) · [Maße und Quellen](docs/gang.md) · [Gesamtes Bauwerk](docs/bauwerk.md) · [Vera](https://alexanderr1991.github.io/Vera/de/open-source-forschung/archaeologie/#giza) · [English exhibit](https://alexanderr1991.github.io/Vera/en/open-source-forschung/archaeologie/#giza)

[![Messmarken am absteigenden Gang und Anschluss des aufsteigenden Gangs](docs/gang.jpg)](docs/gang.md)

In Blender 4.3.2 oben rechts die Szene wählen. **19** zeigt den Gang, **20** die schrägen Fugen. In **21** mit der **Leertaste** die Fahrt starten. **15** führt zurück zur ganzen Pyramide. Die Lage der Marken im Bauwerk ist angenähert. Alle Quellen und Rechenschritte liegen auch in der Datei.

[![Die beiden Enden von Fuge 21 sind entlang der Schräge um 39,9 Zentimeter versetzt](docs/fuge.jpg)](docs/gang.md)

**Wie genau passen die Messungen zusammen?** Nach dem Abgleich an den ersten acht Westfugen liegen alle zwölf übrigen Vergleichspunkte bei Petrie weiter südlich. Der Abstand zweier benachbarter Fugen kann trotzdem fast identisch sein. [Die Gegenprobe in einer Grafik](docs/westfugen.md)

## Die gemeinsame Bauwelt

In der Gesamtansicht stehen die Königskammer, der Nordgiebel, Teile des Nordkorridors, die Gangstudie und die Spuren am Fuß der Pyramide. Jeder Meter im Modell entspricht einem Meter am Bauwerk. Die Genauigkeit der Lage ist je nach Quelle unterschiedlich.

[![Das Bauwerk mit beschrifteter Königskammer, Südseite, Nordkorridor und absteigendem Gang](docs/bauwerk.jpg)](docs/bauwerk.md)

## Eine Szene, fünf Blickwinkel

In **Szene 15** mit **← und →** zwischen den fünf Bildern wechseln. Ziffernblock 0 verlässt die Kamera. Im Outliner zum Beispiel „W · Front NW9“ auswählen und mit Ziffernblock Punkt zentrieren. F12 rendert die Ansicht.

| Bild | Was sich erkunden lässt | Wie sicher ist die Lage? |
| --- | --- | --- |
| 1 · Gesamt | [Idealform, 13 Stationen und Gangachsen](docs/blender.md) | Historische Bezugspunkte. Die Linien verbinden Messstellen. |
| 2 · Kammer | [42 Wandflächen und neun Deckenfelder](docs/steine.md) | Die Grundrisse aus zwei Epochen liegen auf derselben Mitte. |
| 3 · Nordgiebel | [Vier Blöcke, drei Ausschnitte und das Echo H1](docs/gegenprobe.md) | Lokal abgelesene Konturen. Lage im Bauwerk angenähert. |
| 4 · Korridor | [Acht offene Dachfelder und sechs Gegenproben](docs/dach.md) | Modellversuch. Die Zeichnung liegt im Querschnitt 2,0 bis 6,1 cm höher. |
| 5 · Südseite | [13 obere Kantenpunkte und ihre abgeleiteten Fußpunkte](docs/baselines.md) | Lage im Plateaunetz. Keine gemessene Höhe der Fußpunkte. |

**Die Leerstellen sind bewusst gesetzt.** Die Idealform zeigt, wie groß die Pyramide ursprünglich war. Freier Raum in der Darstellung belegt keinen Hohlraum. Noch ist kein einzelner Stein vollständig von allen Seiten vermessen. Die nächsten [Aufträge](data/tasks.json) prüfen die Fugen im Druckbild und in heutigen Aufnahmen. Gemeinsame Vermessungspunkte zwischen Nordgiebel und Plateau und die Höhenlage der Dachfelder sind weiterhin offen.

Die Szenen 01–14 enthalten die [früheren Einzelstudien](docs/fruehe-studien.md). 16 und 17 vertiefen den Dachversuch. Der [Globus in 18](docs/globus.md) dient separat der Orientierung. Langfristig soll GIZA vom Nildelta bis zur einzelnen Fuge führen.

[Nächste Messstellen über der Königskammer und am Plateau](docs/anschluesse.md) · [Ausgangsstand 04](docs/stand.md)

## Selbst prüfen und weiterforschen

Mit Python ab 3.11 im Projektordner ausführen. Für die Berechnungen genügen die Standardbibliothek und das ausgecheckte Repo.

```sh
python -m giza check
python -m giza.passage
python -m giza.world
python -m giza.corridor
python -m giza orchestrate
python -m unittest discover
```

[Neubau in GitHub starten](https://github.com/AlexanderR1991/GIZA/actions/workflows/model.yml) · [Arbeitsprotokoll](AGENTS.md) · [Forschungsplan](docs/architektur.md) · [Quellen](docs/quellen.md) · [Agenten koordinieren](docs/orchestrierung.md) · [Medien erfassen](docs/medien.md) · [Bildmessung](docs/profil.md) · [Vera-Messbericht](exchange/roof.v1.json)

Ein benachbarter Vera-Checkout lässt sich mit `python -m giza sync ../Vera` lesend prüfen. Rohaufnahmen bleiben lokal. Eine Projektlizenz wurde noch nicht festgelegt. Für Fremdmaterial gelten die jeweiligen Bedingungen.
