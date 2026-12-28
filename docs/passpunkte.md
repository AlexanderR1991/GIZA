# Einpassung an einem vierten Punkt prüfen

Eine neue Vermessung hat häufig eine eigene Lage im Raum. Der erste Test fragt, ob eine reine Drehung und Verschiebung die beiden Koordinatensysteme plausibel verbindet. Die grafisch geschätzten Positionen aus der [Kammerstudie](oben.md) sind dafür ungeeignet.

Start mit `python -m giza.tiecheck --demo`. Das Beispiel ist vollständig synthetisch. Drei Punkte treffen genau. Bei D ist absichtlich ein Höhenfehler von 10 mm eingebaut. Dies ist keine Angabe zur Genauigkeit der Pyramide.

## Eingabe

Zwei rechtshändige kartesische Systeme, alle Koordinaten in Metern. Dieselbe physische Marke muss in beiden Aufnahmen identifizierbar sein. Messdatum, Rahmen, Punktdefinition, Rechte und geschätzte Ableseunsicherheit separat dokumentieren. Die Reihenfolge und die Kontrollpunkte vor der Rechnung festlegen.

```json
{
  "units": "m",
  "fit": [
    {
      "id": "A",
      "source": [0,0,0],
      "target": [7,-2,3]
    },
    {
      "id": "B",
      "source": [3,0,0],
      "target": [7,1,3]
    },
    {
      "id": "C",
      "source": [0,4,0],
      "target": [3,-2,3]
    }
  ],
  "holdout": [
    {
      "id": "D",
      "source": [1,1,2],
      "target": [6,-1,5.01]
    }
  ]
}
```

Eine eigene, zulässige Vergleichsdatei unter `.local/` aufbewahren. In PowerShell mit `Get-Content -Raw -Encoding utf8 .local/punkte.json | python -m giza.tiecheck` ausführen. In einer POSIX-Shell genügt `python -m giza.tiecheck < .local/punkte.json`. Der Befehl liest nur die Eingabe, schreibt keine Dateien und gibt keine Koordinaten, Kennungen oder Transformationsmatrix aus.

## Was das Ergebnis bedeutet

- A legt den Ursprung fest, AB die erste Richtung, ABC die Ebene. Das Kreuzprodukt bestimmt die dritte Achse. Beide Systeme erhalten ein orthonormales Dreibein. Es wird kein Maßstab angepasst.
- `fit_mm` gibt die Abstände der ersten drei Paare nach der Übertragung an. Weil A und die Richtung AB bevorzugt sind, ist die Reihenfolge wichtig. Das Verfahren ist eine Diagnose vor einer möglichen Ausgleichsrechnung.
- `holdout_mm` gibt die Abstände in Reihenfolge der unbenutzten Kontrollpunkte an. Maximum und quadratisches Mittel beziehen sich ausschließlich auf diese Punkte. Bei nur einem Prüfpunkt sind beide gleich.
- `triangle_sines` nahe null weisen auf fast kollineare Marken hin. Unter 0,01 bricht der Test als numerische Vorsichtsmaßnahme ab. Das ist keine fachliche Qualitätsgrenze.
- `out_of_plane_m` zeigt den absoluten Abstand der Kontrollpunkte von der Ebene ABC im ersten System. Liegen alle in der Ebene, kann eine Spiegelung an dieser Ebene verborgen bleiben. Für die Räume über der Königskammer sind zusätzliche unabhängige Marken auf mehreren Höhen besonders wertvoll.

Selbst kleine Abstände gelten nur für die gewählten Marken. Die Entscheidung über einen Anschluss bleibt eine eigene, dokumentierte Prüfung. Das Werkzeug ändert keine Szene und keine Freigabe.
