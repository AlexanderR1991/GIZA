# Vom Fund zum digitalen Zwilling

**Wenn wir einen Stein anklicken, sollen wir auch erfahren können, wo unser Wissen über ihn endet.** Jede Aussage braucht eine Fundstelle, einen Zeitpunkt und eine Gegenprobe. Die Darstellung darf schöner werden, ohne dadurch mehr Gewissheit vorzutäuschen.

## 01 · Der erste vollständige Weg

```mermaid
flowchart TD
  V["Vera stellt eine Messfrage"] --> T["Aufgabe und Gegenprobe"]
  Q["Lokale Aufnahme"] --> I["Beleg und Herkunft"]
  P["Gedruckte Tabelle"] --> I
  T --> A["Agenten lesen und messen"]
  I --> A
  A --> D["Privater Entwurf"]
  D --> H{"Fachliche Prüfung"}
  H -->|offen| T
  H -->|belegt| B["Öffentliches Messbuch per Review"]
  B --> C["Einheiten und Rechenprobe"]
  V --> C
  C --> R["Versionierter Messbericht"]
  R --> L["Vera zeigt Messlinien und Grenzen"]
  L -->|neue Frage| V
```

Heute laufen Erfassung, Arbeitsvergabe, Entwurfsprüfung, Rechenprobe, Bericht und Austausch als lokale Python-Befehle. Die Recherche und inhaltliche Bewertung übernehmen Menschen und beauftragte Agenten. Die Pfeile über die fachliche Prüfung sind redaktionelle Entscheidungen. Ein Entwurf kann weder den veröffentlichten Befund ändern noch einen Export starten. Die statische Website bleibt auch bei Ausfall eines Forschungswerkzeugs lesbar.

### Forschungsfrage und Rückweg

Vera führt [die Frage](https://github.com/AlexanderR1991/Vera/blob/main/public/research/giza/request.v1.json). Der [lokale Stand](../exchange/vera-request.v1.json) bindet Sprache, Ort, Zeitraum und Messgröße. GIZA prüft beim Abgleich auch, ob `khufu` im Nilatlas genau einmal vorkommt. Die [Antwort](../exchange/roof.v1.json) enthält die SHA-256-Prüfsummen der beiden Eingaben. Dazu werden die eingelesenen Objekte in UTF-8 mit sortierten Schlüsseln, zwei Leerzeichen Einzug und abschließendem LF ausgegeben. Ein Hash macht eine Änderung erkennbar. Er sagt nichts über die Güte der Beobachtung.

1. `python -m giza check` baut die Antwort im Speicher nach und prüft sie byteweise.
2. `python -m giza sync ../Vera` vergleicht Frage, Ort und Bericht mit dem benachbarten Projekt. Bei einer geänderten Frage stoppt der Vorgang.
3. Nach fachlicher Prüfung kann `--write` die Antwort in `public/research/giza/roof.v1.json` aktualisieren. Die Veröffentlichung in Vera erfolgt per eigenem Pull Request. Beide Projekte lesen lokal. Es gibt keinen gegenseitigen Schreibzugriff auf GitHub.
4. Eine neue Messgröße erfordert eine neue überprüfbare Frage. Beispiel für den nächsten Durchlauf wäre die Abweichung einer modernen, unabhängig skalierten Messlinie von der historischen Nordbreite des zweiten Balkens.

### Aufgabenteilung

| Auftrag | Arbeitsweise | Wann halten wir an? |
| --- | --- | --- |
| K01 · Transkription | Originaltabelle zuerst lesen, Einheit und Position festhalten, dann die Breite aus der Positionsreihe nachrechnen | Endpunkte oder Spaltenzuordnung bleiben unklar |
| K02 · Gegenlesung | Zweites Druckexemplar für Fuge 4 suchen, Zahlzeichen getrennt von berechnetem Versatz dokumentieren | Nur dieselbe digitalisierte Seite ist verfügbar |
| K03 · Rechte | Publikation, Bild, Rohdaten und Erlaubnis zur Ableitung einzeln klären | Herkunft oder Nutzungsumfang unvollständig |
| K04 · Messung | Zwei Personen markieren unabhängig die Fugen. Eine zweite Vermessung liefert den Vergleich | Maßstab stammt von der zu prüfenden Breite oder Kontrollen versagen |
| K05 · Identität | Katalognummer und Originalzeichnung abgleichen, Abhängigkeit der Maße untersuchen | Mehrere URLs verdecken einen gemeinsamen Ursprung |
| D01 · Landschaft | In Tanis Herkunft, Wiederverwendung und heutigen Standort getrennt erfassen | Stein und Mauer haben nur eine undifferenzierte Datierung |

[Aufträge mit Fundstellen](../data/tasks.json) · [Ablauf für Agenten](../AGENTS.md) · [Quellensichtung und konkrete Versuche](quellen.md)

## 02 · Was wir heute tatsächlich wissen

Für die Seite $s$ und den Balken $i$ summieren wir die sichtbaren Breiten $w$ ab der Ostwand. Der Nullpunkt gehört zur jeweiligen Seite.

$$x_{s,0}=0,\qquad x_{s,i}=\sum_{k=1}^{i} w_{s,k}$$

$$\Delta w_i = w_{S,i} - w_{N,i},\qquad d_i = x_{S,i} - x_{N,i}$$

Die Breitenänderung eines Balkens ergibt sich auch aus $d_i-d_{i-1}$. Die Auswertung vergleicht die Summen mit den gedruckten Positionen und die inneren Breitenunterschiede mit einer weiteren Spalte. Beide Zeilen enden in der Transkription bei 412,3 britischen Zoll. Das ist eine interne Rechenprobe derselben Quelle. Fuge 4 behält ein offenes Druckzeichen. Die ursprüngliche Zehntelteilung ist keine Fehlertoleranz.

**Ein einfacher Gegenbeweis gegen zu viel Geometrie.** Sei $u$ der normierte Weg von Nord nach Süd. Für eine beliebige gedachte Linie $x(u)$ zwischen zwei Endpunkten hat auch $x(u)+a\sin(\pi u)$ für jedes $a$ dieselben Endpunkte. Schon zwei verschiedene kleine Werte für $a$ ergeben zwei unterscheidbare Verläufe. Die Tabelle kann nicht zwischen ihnen entscheiden. Selbst ein angenommener Abstand der Messlinien würde daran nichts ändern. Im Bericht bleiben Abstand, Überstände, räumliche Transformation, Messunsicherheit und Körper leer.

### Der nächste Messversuch

- Ziel ist die sichtbare Breite von `eg.giza.khufu.kc.roof.b02` auf der Nordseite zwischen Fuge 1 und 2. Zuerst klären, an welchem Querschnitt Petrie gemessen hat und welche Kanten er als Grenze ansah.
- Benötigt werden eine freigegebene entzerrte Aufnahme oder ein vermessener Schnitt, Aufnahmezeit, Achsen, Einheiten, Kameradaten bzw. Scanverfahren, Nachbearbeitung, Referenzpunkte und deren Unsicherheit. Bildauflösung und Lagefehler getrennt dokumentieren.
- Vor der Messung Toleranz aus dem Verwendungszweck begründen. Mindestens drei Referenzmarken für den [eindimensionalen Versuch](profil.md) und mindestens zwei andere zum Testen auswählen. Die historische Breite bleibt bei der Kalibrierung verdeckt. Verdeckungen markieren.
- Absolute Fehler an zurückgehaltenen Kontrollpunkten und Abweichung der zwei Ablesungen ausweisen. Bei einem Fehler oberhalb der vereinbarten Grenze gibt das Werkzeug keine Breite frei. Bei unklarer Vergleichbarkeit beide Epochen getrennt zeigen.
- Auch ein erfolgreicher Vergleich beweist weder eine Verformung noch die mathematische Absicht der Erbauer. Fehlende historische Fehlergrenzen lassen sich durch mehr Nachkommastellen nicht ersetzen.

## 03 · Ausbau bis zum Nildelta

Die [historische Studie](blender.md) und der [Stand der erfassten Steine](steine.md) liegen in getrennten Szenen. F01 bis F04 prüfen den Anschluss der Nordfront, den Profilvergleich, widersprüchliche Tiefen und die Zuordnung der südlichen Messpunkte. Die aktuelle Studie verwendet publizierte Ansichten und Messwerte. Für Stufe 2 fehlt weiterhin eine unabhängig geprüfte Oberfläche. Seine Flächen haben keine Befundfreigabe. Die folgenden Stufen betreffen die unabhängige Vermessung und die spätere wissenschaftliche Freigabe. [Aufgaben B01 bis B04](../data/tasks.json) prüfen Höhen, Positionen, Zugang und Truhe.

| Stufe | Was hinzukommt | Abnahme vor dem Weitergehen |
| --- | --- | --- |
| 1 · Profil | Unabhängig kontrollierte Bildmessung für Balken 2 | Maßstab, Fundstelle und Fehler der zurückgehaltenen Punkte nachvollziehbar |
| 2 · Oberfläche | Kalibrierte Mehrbildaufnahme oder Laserscan, unveränderte Einzelbeobachtungen und Sichtbarkeitsmasken | Aufnahmegeometrie, Maßstab, dreidimensionale Restfehler und reale Lücken ausgewiesen. Gegen unabhängigen Schnitt prüfen |
| 3 · Bauteil | Mehrere Flächen pro möglichem Stein. Beobachtete Oberfläche, rechnerische Ergänzung und historische Hypothese als getrennte Ebenen | Zwei einander widersprechende Deutungen sind nebeneinander abrufbar. Beim Ausblenden aller Annahmen bleiben nur beobachtete Flächen |
| 4 · Königskammer | Gemeinsames lokales Vermessungsnetz und Begehung in Unreal | Kontrollstrecken nach Import zurückmessen. Sichtgeometrie, Kollision und ergänzte Flächen getrennt schaltbar. Klick führt zum Befund |
| 5 · Plateau und Delta | Räumliche Kacheln pro Ort und Epoche. Transformationsketten zwischen lokalen Netzen und geodätischem Bezug | Erster Vergleichsort Tanis. Datierung und Herkunft wiederverwendeter Steine, Höhenbezug, Kontrollpunkte und Schutzbedarf geprüft |

### Daten, die bei jeder Erweiterung erhalten bleiben müssen

**Objekt und Zeit.** Eine ID bezeichnet ein Objekt oder einen vermuteten Zusammenhang. Eine Aufnahme ist ein Ereignis mit eigenem Datum. Bauphase, spätere Nutzung, Restaurierung, Vermessung und Publikation sind unterschiedliche Ereignisse. Eine neue Aufnahme darf die historische Beobachtung nicht überschreiben.

**Metrik.** Für jeden neuen Koordinatenrahmen Ursprung, Achsen, Einheit, Händigkeit, Höhenbezug und Geltungszeit dokumentieren. Jede Transformation bekommt Version, Gültigkeitsbereich, Kontrollpunkte, Restfehler und Umkehrtest. Ortsmarken aus Vera dienen der Navigation. Eine Kameraposition auf der Weltkarte genügt nicht zum Ausrichten eines Blocks.

**Beweiskette.** Dateibeleg → konkreter Ausschnitt → einzelne Beobachtung → Berechnung mit Programmversion → Entscheidung → versionierte Fläche. Vor einer Veröffentlichung prüfen, welche Ergebnisse sich ändern, wenn eine vollständige Messkampagne entfällt. Bei abhängigen Messungen keine künstliche Verkleinerung der Unsicherheit durch Mittelung. Widersprüche als eigene Befunde mit Begründung erhalten.

**Darstellung.** Eine spätere Exportdatei enthält pro Fläche stabile ID, Epoche, Bezugssystem, Maßstab, Herkunft des Materials, Status und Verweis auf die öffentliche Herleitung. Eine fotorealistische Textur ist eine eigene Ableitung. Generierte Pixel dürfen nie als Quelle in die Vermessung zurückfließen. Die wissenschaftliche Ansicht startet mit sichtbaren Lücken. Ein Rückexport aus der Engine wird gegen bekannte Kontrollstrecken geprüft. Änderungen an Beleuchtung und Darstellung dürfen das Messbuch nicht ändern.

## 04 · Wiederholbarkeit auf GitHub

Bei Pull Requests und Änderungen auf dem Hauptzweig vergleicht der [Prüflauf](../.github/workflows/research.yml) GIZA mit einem festen [Stand von Vera](https://github.com/AlexanderR1991/Vera/commit/3236633bd29a95c035642e2f88a439dd1e363e10). Ein manueller Lauf über „Run workflow“ vergleicht mit Veras aktuellem Hauptzweig. Das erlaubt eine gezielte Prüfung auf Änderungen, ohne frühere Tests vom heutigen Datenbestand abhängig zu machen.

Der zweite Checkout liest nur die öffentliche Frage, den Bericht und den Nilatlas. Kein Code aus Vera wird ausgeführt. Vor einem Wechsel der Referenz beide Versionen vergleichen, Abweichungen erklären und die feste Commit-ID im Prüflauf gemeinsam mit dem Datenstand aktualisieren. Der Prüflauf installiert bei Bedarf FFmpeg aus den Ubuntu-Paketquellen des temporären Läufers. Die beiden Videotests verwenden ein lokal erzeugtes Testsignal. Beim Test auf dem eigenen Rechner bleiben FFmpeg und FFprobe optional.
