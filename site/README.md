# GIZA · Zur Karte beitragen

[Deutsch](https://alexanderr1991.github.io/GIZA/) · [English](https://alexanderr1991.github.io/GIZA/en.html) · [Ortsregister](giza-knowledge.json) · [Studien](../research/README.md) · [Bildnachweise](CREDITS.md)

Die Karte lädt das Ortsregister direkt. Die Sammlung, der Suchindex, die Marker und die Zähler ändern sich mit dem Register. Auf der Karte führt „Wissen ergänzen“ zu einem lokalen Entwurf pro Ort und Browser. Die JSON-Datei kann für eine Prüfung exportiert werden. Ein Entwurf ist kein freigegebener Fund. Bitte nur veröffentlichungsfähige Quellen, keine persönlichen Daten oder sensiblen Fundorte in öffentliche Beiträge übernehmen.

## Karte und Berichte

Die Werkzeugleiste schaltet zwischen Plateau, Ägypten und der eingebetteten 3D-Welt um. Die Sammlung führt zu den vertiefenden Seiten. Die 3D-Szene lädt erst beim Öffnen. Mit dem Mausrad scrollst du zu den Berichten, mit Strg und Mausrad zoomst du. In der vergrößerten Karte zoomt das Mausrad auch ohne Strg. Auf schmalen Bildschirmen öffnet ein Tipp auf einen Ort die Detailansicht.

Links auf Orte wie `#khufu`, auf die Liste unter `#berichte` und auf einzelne Folgen wie `#folge-02` bleiben voneinander unabhängig. Die alten Adressen `berichte.html` und `reports.html` leiten mit Suchparametern und Sprungmarke auf die jeweilige Startseite weiter.

## Forschungsberichte ergänzen

Die [deutsche Liste](https://alexanderr1991.github.io/GIZA/#berichte), die [englische Übersicht](https://alexanderr1991.github.io/GIZA/en.html#berichte) und die Kartensuche nutzen gemeinsam [berichte.json](berichte.json). Es gibt keine Obergrenze für die Zahl der Folgen. Die Folgenummer bleibt dauerhaft erhalten. Sie bestimmt die Reihenfolge auch dann, wenn mehrere Berichte am selben Tag erscheinen.

1. Die geprüfte Webfassung als eigenständig lesbare Datei ablegen, z. B. `berichte/03.html`. Eine Rückverknüpfung auf `../index.html#folge-03` einfügen. Vorläufige Ergebnisse kennzeichnen. Interne Unterlagen und Vorschläge für die Karte bleiben privat.
2. Einen Eintrag mit eindeutiger positiver `number`, ISO-Datum `date`, Textsprache `language`, `title`, `summary` und `topics` ergänzen. Für Titel, Kurztext und jedes Thema ein Paar aus Deutsch und Englisch verwenden. `keywords` ergänzt Synonyme für die Suche. `cover` ist der Dateiname einer eigenen SVG im selben Ordner wie der Bericht, ohne Endung. Standard ist `plateau`.
3. Mit `node tests/test_map.mjs` und `python3 tests/check_map.py` prüfen. Neue Messwerte durchlaufen weiterhin das gesonderte [Prüfverfahren](../AGENTS.md).

## Eintrag prüfen

1. Im Objekt `sources` einen stabilen Schlüssel mit `name` und einer öffentlich prüfbaren HTTPS-Adresse `url` ergänzen. Autor, Abschnitt oder Messreihe nennen. Originalquelle und eigene Rechnung unterscheiden.
2. In `places` die bestehende Ortskennung verwenden oder eine neue Kennung aus Kleinbuchstaben, Zahlen und Bindestrichen anlegen. Alte Kennungen bleiben für Lesezeichen wie [#menkaure](https://alexanderr1991.github.io/GIZA/#menkaure) stabil. `lat` und `lon` sind ungefähre Dezimalgrade. Namen und Einleitung als `name` und `intro` jeweils in der Reihenfolge Deutsch, Englisch angeben. `source` verweist auf den Schlüssel der Quelle.
3. In `facts` die Felder `kind`, `title`, `text` und `source` angeben. Titel und Text stehen wieder in beiden Sprachen. `record` bezeichnet einen belegten Befund, `math` eine Rechnung mit Eingangsgrößen und Einheiten, `idea` eine offene Hypothese mit Gegenprobe. Abweichungen und negative Ergebnisse erhalten. In `related` wechselseitige Verweise zwischen Orten eintragen.
4. Über einen Pull Request prüfen. Die bestehende Freigabe für den digitalen Zwilling ändert sich durch die Karte nicht. Für neue 3D-Messpunkte gilt weiterhin das [Arbeitsprotokoll](../AGENTS.md).

## Methodik und Betrieb

Die Ortsangaben dienen der Orientierung. Für die drei Hauptpyramiden gelten die lokalen Achsen in [GIZA 07](../data/scales.v1.json). Das Bild ist auf die Basismitte von Cheops bei Pixel (1116, 336) mit etwa 1,01 Pixel pro Meter gelegt. Freie Klicks sind keine geodätischen Messungen. Die Übersicht verwendet eine vereinfachte abstandstreue Zylinderprojektion mit Bezugsbreite 28° und heutigen Flussläufen. Für regionale Strecken wird die Großkreisdistanz mit 6371 km Erdradius berechnet. Die angezeigte Gerade ist eine Orientierungshilfe.

Vom Projektstamm aus mit `python3 -m http.server 8000 --directory site` starten. `python3 -m unittest discover`, `node tests/test_giza_math.mjs`, `node tests/test_giza_scale.mjs` und `node tests/test_map.mjs` prüfen die Grundlagen. Für die Browserprüfung mit installiertem Playwright und Chromium `python3 tests/check_map.py` ausführen. Die Website veröffentlicht ausschließlich den geprüften Ordner `site/` im Zweig `gh-pages`. Der Datenstand in `main` ist die Quelle für die nächste Veröffentlichung.

## English

Add a public citation to `sources` and a bilingual fact to the matching place in `places`. Keep IDs stable and use reciprocal links. Separate evidence, calculations and hypotheses. Explain assumptions, limits and possible counterexamples. Share only public material. Drafts remain in your browser until you export and submit them yourself. The survey and 3D registration process remains independent.

## IRIS am Kartenpunkt Cheops

„IRIS · Heute über Gizeh“ lädt erst beim Öffnen das [gemeinsame Modul](https://github.com/AlexanderR1991/alexander-radke/tree/main/exchange). Die Karte übergibt die öffentlichen Koordinaten von `khufu`. Der Browser berechnet den heutigen Sonnenstand und vergleicht den Ort mit Wettermodell, Erdbebenkatalog, Meldungen und zwei NASA-Bilddaten. Die Daten lassen sich mit Herkunft und Zeit als JSON sichern. Eine Störung einzelner Quellen lässt die übrigen Funktionen der Karte unberührt. Es werden keine Ortsentwürfe übertragen, keine Funde eingetragen und keine Modellmaße geändert.

The optional “IRIS · Giza today” panel uses the public Khufu position only. The observations describe present-day conditions. They do not update the historical record or provide a structural assessment.
