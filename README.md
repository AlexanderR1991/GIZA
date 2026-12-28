# GIZA

**Wie viel von einem Stein kennen wir wirklich?**

GIZA beginnt an der Decke der Königskammer in der Cheopspyramide. Langfristig soll man vom Nildelta bis zu einer einzelnen Fuge gehen und an jeder Stelle sehen können, wer sie wann und wie vermessen hat.

[Im Vera-Forschungslabor ausprobieren](https://alexanderr1991.github.io/Vera/de/open-source-forschung/archaeologie/#giza) · [English exhibit](https://alexanderr1991.github.io/Vera/en/open-source-forschung/archaeologie/#giza) · [Forschungsplan](docs/architektur.md) · [Quellen](docs/quellen.md)

## GIZA 03 · Kann man dieselbe Fuge zweimal finden?

[**GIZA-03.blend herunterladen**](https://raw.githubusercontent.com/AlexanderR1991/GIZA/main/models/GIZA-03.blend) · [Die sechs neuen Szenen und ihre Quellen](docs/nordfront.md) · [Messbuch der Schnitte](data/nfc.v1.json) · [Agenten koordinieren](docs/orchestrierung.md)

[![Vier Kalksteinblöcke am Nordgiebel, drei angrenzende Felder und die Messlinie H1](docs/nordfront.jpg)](docs/nordfront.md)

Die Datei öffnet mit **Szene 09**. Die türkisfarbene Linie liegt auf den beiden unteren Steinen. Drehe die Ansicht, um die Tiefenmarken dahinter zu sehen. In **10** fällt eine Unstimmigkeit auf. Die Studie ordnet die Echos von etwa 87 und 80 cm im Anhang den jeweils anderen Blöcken zu. Beide Varianten bleiben sichtbar. Die Rückseiten bleiben offen.

**Szene 11** zeigt [84 Positionen rund um die Basis](docs/baselines.md). **12** vergleicht zwei Schätzungen des Nordkorridors aus Myonenmessungen. Die unterschiedlichen Bezugssysteme sind getrennt. Es gibt noch keine geprüfte Verbindung vom Giebel zur Basis.

[![Grundriss, Längs- und Querschnitt des Nordkorridors mit fünf markierten Stellen](docs/nordkorridor.jpg)](docs/nordfront.md)

In **13** liegen 87 abgelesene Punkte aus drei Ansichten im Raum. Die Quelle ist eine [Forschungspräsentation aus Nagoya, S. 18](https://indico.wigner.hu/event/1727/contributions/4704/attachments/3294/6801/Muographers2026_morishima.pdf#page=18). Die Zahlen 1 bis 5 markieren mögliche Fugen der Ostwand. **14** zeigt neun einzeln anwählbare Ausschnitte der Wand im Aufriss.

[![Neun Ausschnitte der Ostwand. Die zweite Markierung zeigt die größte Abweichung zwischen zwei Ansichten.](docs/ostwand.jpg)](docs/nordfront.md)

**Fuge 2 liegt in den beiden Ablesungen rund 7 cm auseinander.** Ein Bildpixel entspricht bereits rund 1,5 cm. Der Unterschied ist ein Anlass, die Zeichnung und die Zuordnung zu prüfen. Ob die Steine selbst versetzt sind, bleibt offen.

## GIZA 02 · Welche Steine lassen sich heute verorten?

[**GIZA-02.blend herunterladen**](https://raw.githubusercontent.com/AlexanderR1991/GIZA/main/models/GIZA-02.blend) · [Steine und Quellen](docs/steine.md) · [Messdaten](data/stones.v1.json) · [Agenten koordinieren](docs/orchestrierung.md)

[![Tiefenstudie der unteren Steinlagen mit offenem Mauerwerk und türkis markiertem Sturz](docs/steintiefen.jpg)](docs/steine.md)

Diese Fassung enthält die Szenen 01 bis 08. Zum Vergleich der Sichtflächen in **06** mit der Ultraschallstudie in **08** in Blender oben rechts die Szene wechseln. Über der Tür liegt der türkis markierte Granitsturz. Für ihn stimmt die abgeleitete Tiefe von etwa 1,34 m mit einer Lasermessung der Forschenden innerhalb von 30 mm überein. Das ist ein lokaler Vergleich. Die übrigen Steine haben diese Kontrolle nicht.

- **05 · Nordgiebel** zeigt vier einzeln auswählbare Ausschnitte der Kalksteinblöcke. Die Prüfung an drei Profilpunkten ergibt Unterschiede von etwa 4 bis 75 mm zur Zeichnung.
- **06 · Königskammer** enthält 42 Fronten nach veröffentlichten Maßketten. Wer „Front NW9“ auswählt, findet die zwei widersprüchlichen Tiefenangaben in den Objekteigenschaften.
- **07 · Plateau** beginnt mit 13 Punkten auf der oberen Außenkante der südlichen Verkleidung und vier Festpunkten von 2015.
- **08 · Tiefenstudie** ergänzt bei 36 Fronten eine rechtwinklige Näherung aus Echos. Die Rückseiten bleiben offen.

[![Die vier Blockausschnitte am Nordgiebel mit drei Fugenpunkten](docs/nordgiebel.jpg)](docs/steine.md)

Für die Lage zählt die jeweilige Vermessungsepoche. Der gemeinsame räumliche Anschluss fehlt noch. Deshalb haben Nordgiebel, Kammer und Plateau getrennte lokale Koordinaten. Fehlende Flächen zeigen Wissenslücken. Das Modell liefert keinen Nachweis für zusätzliche Hohlräume.

## GIZA 01 · Die erste Blender-Datei

[**GIZA-01.blend herunterladen**](https://raw.githubusercontent.com/AlexanderR1991/GIZA/main/models/GIZA-01.blend) · [Ansichten, Maße und Quellen](docs/blender.md) · [Agenten koordinieren](docs/orchestrierung.md)

[![Schnitt durch die Königskammer mit angehobener Decke und markiertem zweiten Balken](docs/koenigskammer.jpg)](models/GIZA-01.blend)

Wähle oben rechts in Blender zwischen Schnitt, Innenraum, Baukörper und idealisierter Verkleidung. Für den Rundgang in Szene 02 liegt die Kamera auf Augenhöhe. Das Modell verbindet Messungen aus dem 19. Jahrhundert mit ausdrücklich gekennzeichneten Annahmen. Die Geometrie kann man unabhängig von der Darstellung prüfen.

![Sichtbare Breiten der neun Balken an der Nord- und Südwand in britischen Zoll, von Ost nach West. Balken 2 ist hervorgehoben.](docs/profil.svg)

*Jede Zeile hat ihren eigenen Nullpunkt an der Ostwand. Die Schraffur kennzeichnet die beiden Randbalken. Wie weit sie hinter die Seitenwände reichen, ist aus den sichtbaren Breiten nicht abzulesen.*

## Versuch 01 · Zwei Enden desselben Balkens

Am zweiten Balken von Osten gibt [W. M. Flinders Petrie, 1883, VII §53, S. 81–82](https://pdfs.petrieproject.com/cu31924012038927.pdf#page=120) im Norden 45,5 und im Süden 45,8 britische Zoll an. Wir können die Rechnung auf zwei Wegen prüfen.

| Was vergleichen wir? | Norden | Süden |
| --- | ---: | ---: |
| Gedruckte sichtbare Breite | 45,5 in | 45,8 in |
| Differenz der Fugenpositionen | 67,9 − 22,4 in | 63,6 − 17,8 in |
| Nachgerechnet | 45,5 in | 45,8 in |

Die Differenz zwischen Süd und Nord beträgt **+0,3 Zoll**. Mit dem [heutigen Umrechnungswert](https://www.nist.gov/pml/owm/si-units-length) sind das ungefähr **+7,6 mm**. Die beiden Rechenwege beruhen auf derselben Vermessung. Die Fehlergrenze für diese Breiten bleibt unbekannt. Ob die Kanten auf dem Weg von einer Wand zur anderen gerade, gekrümmt oder beschädigt sind, bleibt offen.

**Eine echte Streitfrage.** In der Druckspalte *Skew* an der vierten Fuge ist das Dezimalzeichen im Scan schwer erkennbar. Aus den gedruckten Positionen folgen 167,6 − 169,5 = −1,9 Zoll. Der vierte **Balken** hingegen ist am Südende um +1,9 Zoll breiter. Wer Fugenposition und Balkenbreite verwechselt, erhält hier sogar das umgekehrte Vorzeichen. GIZA bewahrt die offene Lesart und die Rechnung getrennt auf.

## Lokal nachrechnen

Python 3.11 oder neuer genügt. Die folgenden Befehle laufen im Projektordner ohne Konto, Netzwerk, GPU oder Unreal Engine. Für einzelne Videobilder sind FFmpeg und FFprobe optional.

```sh
python -m giza check
python -m giza beam 2
python -m giza study
python -m giza stones
python -m giza.north
python -m giza.nfc
python -m giza.baselines
python -m giza orchestrate
python -m giza.profile examples/profile-synthetic.json
python -m unittest discover -v
```

| Werkzeug | Was heute funktioniert |
| --- | --- |
| [Messbuch](data/petrie-1883.json) | 18 Breiten, zwei Positionsreihen, acht berechnete Fugenversätze. Alle Längen im Messbuch sind ganze Zehntelzoll. |
| [Lokaler Eingang](docs/medien.md) | Textzeilen, PDF-Seitenverweise, Fotos, Videos und Einzelbilder mit Herkunft und Prüfsumme erfassen. |
| [Agentenaufträge](data/tasks.json) | Sechzehn Aufgaben, Zuteilung nach Priorität und Abhängigkeiten, Wiederaufnahme und Gegenlesung. |
| [Bildmessung](docs/profil.md) | Manuell markierte Strecke auf einer entzerrten Messlinie prüfen. Die Beispieldaten sind synthetisch. |
| [Vera](exchange/vera-request.v1.json) | Frage einlesen, den [Messbericht](exchange/roof.v1.json) reproduzieren und in beiden Projekten vergleichen. |

Mit einem benachbarten [Vera](https://github.com/AlexanderR1991/Vera)-Checkout prüft `python -m giza sync ../Vera` den Austausch. Der Befehl liest nur. Das [Arbeitsprotokoll](AGENTS.md) beschreibt Bearbeitung und Freigabe.

## Was als Nächstes zählt

Für die Außensteine suchen wir einen kalibrierten Ausschnitt der Nordfront mit einem nachprüfbaren Anschluss an das Plateaunetz. Die [Aufträge F01 bis F06](data/tasks.json) verbinden die Suche mit den Messpunkten, dem Widerspruch bei H1 und der zweiten Fuge im Korridor.

Für die erste unabhängige Gegenmessung brauchen wir einen zur Auswertung freigegebenen, maßhaltigen Ausschnitt der Deckenunterseite an der Nordwand. Er soll die ersten beiden Fugen von Osten zeigen, mit Maßbezug, Kontrollpunkten und Angaben zur Aufnahme. Ein [Vermessungsbericht von 2025](https://doi.org/10.4000/14fx6) beschreibt dafür interessante Aufnahmen. Ob ein geeigneter Ausschnitt zugänglich ist, bleibt zu klären.

Die beiden Deckenprofile stammen aus einer einzigen Vermessung. Das Blender-Modell bezieht zusätzlich Smyths Aufzeichnungen ein. Es enthält **keinen vollständig vermessenen 3D-Stein**. Die begehbare Ansicht in Unreal bleibt ein späterer Arbeitsschritt.

Für einen neuen Arbeitslauf liest [der Planer](giza/orchestrate.py) den [Projektstand](data/checkpoint.v1.json) und überprüft das Messbuch, die Blender-Datei und die lokalen Entwürfe. Er verteilt Aufträge an verfügbare Bearbeiter. Die [Startanleitung](AGENTS.md) gilt auch nach einem Wechsel der Agenten.

Die Rohaufnahmen und Arbeitsbelege bleiben lokal. Das Projekt enthält keine fremden Scans oder Fotografien. Eine Projektlizenz wurde noch nicht festgelegt. Für verlinktes Material gelten die jeweiligen Bedingungen.
