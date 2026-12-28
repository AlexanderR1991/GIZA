# Ein Bauwerk, sieben lokale Ursprünge

[Projektstand](stand.md) · [Ortsregister](../data/world.v1.json) · [Transformation](../giza/world.py) · [Blender](../blender/world.py)

![Kamera 1 mit Idealform, Korridor, Kammer und Südseite](bauwerk.jpg)

## In Szene 15 arbeiten

Eine Blender-Einheit entspricht einem Meter. Die Mitte der ursprünglichen Pflasterebene liegt bei (0, 0, 0). X zeigt entlang der Bauachsen nach Osten, Y nach Norden und Z nach oben. Der Blick geht schräg von Osten ins Bauwerk. Der Rahmen zeigt die frühere Idealform. Die hellen Zwischenlinien liegen alle 10 m, das Bodenraster hat 20 m Abstand. Beides sind Zeichenhilfen. Durchsichtige Bereiche bedeuten fehlende Modellierung. Aus ihnen folgt kein Hohlraum.

- **Pfeil rechts oder links** wechselt zwischen den Bildern 1–5. Wer die Kamera verlassen hat, kehrt mit Ziffernblock 0 zurück. Im Menü Ansicht sind die Kamera und das Zentrieren auf die Auswahl auch ohne Ziffernblock erreichbar.
- Im Outliner nach „W · Front NW9“, „W · Nord · CH3“ oder „W · Dachfeld E2“ suchen. Das Objekt auswählen und die Ansicht auf die Auswahl zentrieren. Die benutzerdefinierten Eigenschaften enthalten Herkunft, lokale Vorlage und Einordnung. F12 zeigt die gewählte Kamera mit Licht und Legende. Materialien und Rauheit sind synthetisch.
- Für freies Arbeiten die Sammlungen „15 · Blick“ und gegebenenfalls „15b“ ausblenden. Die Messdaten liegen getrennt von Symbolen und Beschriftungen. „15e“ ist standardmäßig deaktiviert. Sie zeigt die Tiefen aus Szene 08 als offene Kanten. Die Rückseiten bleiben unbekannt.
- Die lokalen Originale in 01–14 und 16 sind eigene Geometrien. Die Kopien in 15 haben eigene Netze und tragen dieselben fachlichen IDs. Die Anzeigegröße von Punkten und die Strichbreiten haben keine messtechnische Bedeutung.

## Räumlicher Zusammenhang

| Ursprung | Darstellung im Bauwerk | Bindung |
| --- | --- | --- |
| P | Grundquadrat, Richtungsstrecken, Boden, Deckenprofile und Truhe | Historische Lage nach Petrie, Einteilungen nach Smyth teils vorläufig |
| KC | 42 moderne Fronten der Kammer | Bodenmitten aufeinandergelegt, Achsen parallel |
| GP | 13 obere Kantenpunkte, vier Festpunkte von 2015 und die ältere Gipfelmarke GI.5 | Ausrichtung und Nullpunkt nach Dash |
| PLAN | 84 zweidimensionale Spuren | Im selben Grundriss, Z = 0 nur zum Zeichnen |
| P23 | Zwei alternative Schätzungen des Korridors | Grobe Lage aus der Seitenansicht |
| CH | Giebel und H1 | Vermuteter Anschluss am unteren Giebelkreuz |
| K26 | Dachfelder und Schnitt E | Relativ zur nördlichen Unterkante des Nagoya-Modells |

Die Lage einer Gruppe lässt sich als Ganzes über „Ursprung · …“ korrigieren. Jede Gruppe besitzt einen eigenen absoluten Bezug zur Bauwelt. Eine Änderung am P23-Ursprung im Blender-Editor verschiebt CH und K26 nicht automatisch. Für eine neue Ausgabe die Herleitung im Ortsregister prüfen und die drei Ursprünge gemeinsam neu berechnen. Es gibt keine automatische Veröffentlichung oder Rückübertragung in die Messbücher.

### Königskammer

![Vergleich der Boden- und Deckenprofile mit heutigen Frontmaßen](kammerlage.jpg)

Die [historischen Lagen](gegenprobe.md) gelten für die Mitte des modellierten Bodens. Der Nordwestpunkt der M26-Ansicht liegt in diesem Vergleich bei etwa (−2,73, −8,40, +42,99) m. Das historische Rechteck der Deckenprofile ist 2,42 mm länger und 7,56 mm breiter als der moderne Grundriss. Das sind Differenzen der Modellmaße, keine Aussage über Veränderungen des Bauwerks. Die Fronten behalten ihre Originalbreiten. Der türkisfarbene Sturz dient der Orientierung. Das angehobene Präsentationsdach aus Szene 01 bleibt draußen. Die beiden farbigen Reihen markieren die Endbreiten der Balken. Die zwischenliegenden Umrisse sind nur im Drahtmodell zu sehen.

### Plateau und Gipfelmarke

[Dash, AERAGRAM 16(2), S. 11](https://aeraweb.org/wp-content/uploads/2022/08/aeragram16_2.pdf#page=11) gibt für das Zentrum der rekonstruierten Verkleidung N 100000,023 und E 499999,987 m an. Die mittlere Richtung weicht um −3′54″ (±44″) vom Vermessungsraster ab. Wir ziehen die Mitte von den GPMP-Koordinaten ab, dann drehen wir das Paar (Ost, Nord) mathematisch um −234 Bogensekunden. Zur Vorzeichenprobe dient die von Westen nach Osten leicht nach Norden laufende Nordspur. Die Streuung der vier Seiten bleibt erhalten. Der Vergleich nimmt an, dass die historische Idealmitte die heutige Rekonstruktion derselben Mitte repräsentiert.

Für räumliche Punkte ziehen wir das [angenommene Plattformniveau von 60,430 m](baselines.md) ab. Die [Gipfelmarke GI.5](globus.md) liegt so bei +137,125 m. Sie bezeichnet einen Vermessungspunkt. Aus ihrer Differenz zur Idealspitze lässt sich keine Zahl verlorener Steinlagen ableiten. Die historischen Werte der Marke und das Netz von 2015 stammen aus verschiedenen Epochen.

### Nordbereich

![Giebelprojektion und angenäherte Dachlage von Süden gesehen](nordlage.jpg)

1. [Petrie §35 und §64](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=94) verortet die frühere Eingangsschwelle etwa 7,29 m östlich der Bauwerksmitte und 16,97 m über dem Pflaster. Für die Orientierung nutzen wir den Ostwert der Gangachse. Der Nordkorridor liegt höher.
2. [Procureur et al. 2023, Abb. 7g](https://www.nature.com/articles/s41467-023-36351-0.pdf#page=9) zeigen das gelbe CEA-Feld in der Seitenansicht. Wir lesen am eingebetteten Bild mit 2000 × 2402 Pixeln von links oben ab. Die Marken bei u = 607 und 1394 entsprechen 70 und 105 m, v = 1786 und 2278 entsprechen 25 und 5 m. Die gelbe Fläche reicht ungefähr von 81,34 bis 90,50 m und von 20,24 bis 21,75 m. Wir interpretieren die horizontale Achse grob als Nordabstand von der Mitte. Der Bezug zu Petries Achsen ist ungeprüft.
3. Der Abstand aus Tabelle 1 von 0,45 m nach Süden ergibt eine Giebelfront bei etwa 91 m Nord. Für den Höhenursprung ergibt die Rechnung 20,24 − 1,34 ≈ 19 m. Die 1,51 m aus der Grafik weichen von der Tabellenhöhe 1,86 m ab. Die Nagoya-Angabe von rund 20 m Bodenhöhe und 0,72 m relativ zum Ursprung stützt nur die Größenordnung. Die Arbeitsposition (7,3, 91, 19) m ist ein grober Platzhalter. Keine Änderung der publizierten Modellmaße.
4. [Abb. 3a und Methoden](https://doi.org/10.1038/s41467-023-36351-0) beschreiben den unteren Kreuzungspunkt des Giebels. Wir legen das untere mittlere Ende von CH3 im [Aufriss E23](nordfront.md) versuchsweise dorthin. Die Rückansicht zeigt ebenfalls nur diese ebene Projektion. Die Linie H1 läuft auf der Zeichenebene. Die seitlichen Abstände der Myonenmodelle beziehen sich laut Tabellenfußnote auf den absteigenden Gang. Eine Abweichung seiner Achse vom Giebel bleibt möglich.
5. Die lokalen Dachfelder folgen probeweise dem nördlichen Ende des Nagoya-Modells. Der Ursprung K26 liegt rund 5,46 m weiter südlich am Schnitt F und 0,98 m über dem angenommenen Boden. Wir verwenden die ungedrehte horizontale Näherung aus Szene 12. CEA bleibt eine alternative Schätzung. Kein Übergang zum Giebel wird ergänzt.

## Nachbauen und prüfen

Python ab 3.11 und Blender 4.3.2. Die Prüfungen vergleichen gespeicherte Geometrie, Ursprünge, alle fünf Kameras und die zugehörigen Quellwerte. Versteckte Tiefenkanten werden für den Test eingeblendet. Das Original wird dabei nur gelesen.

```sh
python -m giza.world
python -m giza.corridor
python -m giza.globe
blender -b --factory-startup --python-exit-code 1 -P blender/world.py
blender -b --disable-autoexec build/GIZA-04.blend --python-exit-code 1 -P blender/check.py
```

Zum Rendern an den Bauaufruf etwa `-- 15 15-2 15-3 15-4 15-5 16 17 18` anhängen. Die Ergebnisse landen in `build/`. Die Binärdatei kann nach einem Neubau andere interne IDs besitzen. Ihre Prüfsumme kennzeichnet die jeweilige Ausgabe.
