"""Render the two surveyed 1D profiles for the front page. No world coordinates."""
from .model import ROOT, build, require

FIGURE = ROOT / "docs/profil.svg"


def render(report):
    sides = [("north", "NORD", "#7ee1d7"), ("south", "SÜD", "#ffcd92")]
    width = report["stations"]["north"][-1]
    require(report["profile_separation"] is None and not report["geometry_authority"],
            "Review diagram for changed scope")
    parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="352" viewBox="0 0 1040 352" role="img" aria-labelledby="title description">
<title id="title">GIZA · Die neun sichtbaren Breiten der Deckenbalken</title>
<desc id="description">Nord- und Südseite mit eigenem Nullpunkt im Osten. Nur die horizontale Achse ist maßstäblich. Balken 2 ist hervorgehoben.</desc>
<defs><pattern id="edge" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(32)"><path d="M1 0V7" stroke="#afc7d8" stroke-opacity=".35"/></pattern></defs>
<rect width="1040" height="352" rx="14" fill="#091925"/>
<g font-family="monospace" font-size="16" fill="#c6d9e3">
<text x="36" y="46" font-family="Georgia,serif" font-size="31" fill="#fffaf0">Königskammer · Cheopspyramide</text>
<text x="998" y="44" text-anchor="end">PETRIE / 1883   ·   VII §53</text>
<text x="36" y="89">ZOLL</text>
<text x="116" y="321">OST</text>
<text x="998" y="321" text-anchor="end">WEST →</text>
<text x="554" y="321" text-anchor="middle" fill="#a5becb">Sichtbare Breiten · Abstand der Messlinien frei gewählt</text>''']
    def pos(ticks):
        return 116 + 882 * ticks / width
    for tick in range(0, width + 1, 100):
        x = pos(tick)
        big = tick % 500 == 0
        parts.append(f'<path d="M{x:.3f} 110v-{13 if big else 6}" stroke="#8ba6b7"/>')
        if big:
            parts.append(f'<text x="{x:.3f}" y="87" text-anchor="middle">{tick//10}</text>')
    for row, (side, label, colour) in enumerate(sides):
        y = 124 + row * 84
        parts.append(f'<text x="36" y="{y+39}" fill="{colour}">{label}</text>')
        for beam in report["beams"]:
            n = beam["number"]
            a, b = [pos(v) for v in report["stations"][side][n-1:n+1]]
            box = f'x="{a:.3f}" y="{y}" width="{b-a:.3f}" height="67"'
            parts.append(f'<g data-beam="{n}" data-side="{side}">')
            parts.append(f'<rect {box} fill="{colour}" fill-opacity="{1 if n == 2 else 0.11}" stroke="{colour}"/>')
            if beam["edge"]:
                parts.append(f'<rect {box} fill="url(#edge)"/>')
            ink = "#081b27" if n == 2 else colour
            mid = (a+b)/2
            value = str(beam[side]//10)+","+str(beam[side]%10)
            parts.append(f'<text x="{mid:.3f}" y="{y+26}" text-anchor="middle" font-weight="bold" fill="{ink}">{n}</text>')
            parts.append(f'<text x="{mid:.3f}" y="{y+51}" text-anchor="middle" font-size="13" fill="{ink}">{value}</text></g>')
    return "\n".join(parts+["</g></svg>", ""])


if __name__ == "__main__":
    require(not FIGURE.is_symlink(), "Refusing symbolic output")
    FIGURE.write_bytes(render(build()).encode())
