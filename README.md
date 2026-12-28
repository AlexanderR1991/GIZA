# GIZA

**Wie viel von einem Stein kennen wir wirklich?**

GIZA beginnt an der Decke der Königskammer in der Cheopspyramide. Langfristig soll man vom Nildelta bis zu einer einzelnen Fuge gehen und an jeder Stelle sehen können, wer sie wann und wie vermessen hat.

[Im Vera-Forschungslabor ausprobieren](https://alexanderr1991.github.io/Vera/de/open-source-forschung/archaeologie/#giza) · [English exhibit](https://alexanderr1991.github.io/Vera/en/open-source-forschung/archaeologie/#giza) · [Forschungsplan](docs/architektur.md) · [Quellen](docs/quellen.md)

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
python -m giza orchestrate
python -m giza.profile examples/profile-synthetic.json
python -m unittest discover -v
```

| Werkzeug | Was heute funktioniert |
| --- | --- |
| [Messbuch](data/petrie-1883.json) | 18 Breiten, zwei Positionsreihen, acht berechnete Fugenversätze. Alle Längen im Messbuch sind ganze Zehntelzoll. |
| [Lokaler Eingang](docs/medien.md) | Textzeilen, PDF-Seitenverweise, Fotos, Videos und Einzelbilder mit Herkunft und Prüfsumme erfassen. |
| [Agentenaufträge](data/tasks.json) | Zehn Aufgaben, Zuteilung nach Priorität und Abhängigkeiten, Wiederaufnahme und Gegenlesung. |
| [Bildmessung](docs/profil.md) | Manuell markierte Strecke auf einer entzerrten Messlinie prüfen. Die Beispieldaten sind synthetisch. |
| [Vera](exchange/vera-request.v1.json) | Frage einlesen, den [Messbericht](exchange/roof.v1.json) reproduzieren und in beiden Projekten vergleichen. |

Mit einem benachbarten [Vera](https://github.com/AlexanderR1991/Vera)-Checkout prüft `python -m giza sync ../Vera` den Austausch. Der Befehl liest nur. Das [Arbeitsprotokoll](AGENTS.md) beschreibt Bearbeitung und Freigabe.

## Was als Nächstes zählt

Für die erste unabhängige Gegenmessung brauchen wir einen zur Auswertung freigegebenen, maßhaltigen Ausschnitt der Deckenunterseite an der Nordwand. Er soll die ersten beiden Fugen von Osten zeigen, mit Maßbezug, Kontrollpunkten und Angaben zur Aufnahme. Ein [Vermessungsbericht von 2025](https://doi.org/10.4000/14fx6) beschreibt dafür interessante Aufnahmen. Ob ein geeigneter Ausschnitt zugänglich ist, bleibt zu klären.

Die beiden Deckenprofile stammen aus einer einzigen Vermessung. Das Blender-Modell bezieht zusätzlich Smyths Aufzeichnungen ein. Es enthält **keinen vollständig vermessenen 3D-Stein**. Die begehbare Ansicht in Unreal bleibt ein späterer Arbeitsschritt.

Für einen neuen Arbeitslauf liest [der Planer](giza/orchestrate.py) den [Projektstand](data/checkpoint.v1.json) und überprüft das Messbuch, die Blender-Datei und die lokalen Entwürfe. Er verteilt Aufträge an verfügbare Bearbeiter. Die [Startanleitung](AGENTS.md) gilt auch nach einem Wechsel der Agenten.

Die Rohaufnahmen und Arbeitsbelege bleiben lokal. Das Projekt enthält keine fremden Scans oder Fotografien. Eine Projektlizenz wurde noch nicht festgelegt. Für verlinktes Material gelten die jeweiligen Bedingungen.
