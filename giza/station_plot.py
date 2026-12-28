"""Regenerate the station comparison in the public research notes."""
from . import passage


def chart():
    r = passage.report()
    rows = r["marks"]
    shift = r["offset"]
    lines = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 544" width="1160" height="544" role="img" aria-labelledby="name desc">
<title id="name">Westliche Bodenfugen der Cheopspyramide</title>
<desc id="desc">Petrie minus Smyth nach Verschiebung um 124,21 Zoll. F1 bis F8 bestimmen den Versatz. F9 fehlt in Petries Tabelle. Die zwölf weiteren Abstände sind positiv.</desc>
<rect width="1160" height="544" fill="#101c26"/>
<g font-family="system-ui, sans-serif" fill="#e6eceb">
<text x="54" y="52" font-size="16" letter-spacing="3.2" fill="#efb579">GIZA   /   05     +     WESTLICHER BODENRAND</text>
<text x="54" y="98" font-weight="550" font-size="31">Wie gut passen die beiden Messreihen zusammen?</text>
<text x="54" y="134" font-size="19" fill="#a5bec7">Petrie minus verschobener Smyth in mm. Positive Werte liegen bei Petrie weiter südlich.</text>
<path d="M92 181H1110 M92 241H1110 M92 301H1110 M92 421H1110" stroke="#30414b"/>
<path d="M92 361H1110" stroke="#8098a3" stroke-width="1.5"/>
<g font-size="16" text-anchor="end" fill="#aac0c9">
<text x="79" y="187">+30</text><text x="79" y="247">+20</text><text x="79" y="307">+10</text>
<text x="79" y="367">0</text><text x="79" y="427">−10</text>
</g>
<g text-anchor="middle" font-size="15">''']
    for i in range(1,22):
        x = 120 + 48*(i-1)
        p = rows.get(f"PF{i:02}")
        if p is None:
            lines.append(f'<path d="M{x} 179V422" stroke="#77919d" stroke-dasharray="3 7"/>')
        else:
            delta = (p["raw"]-rows[f"SW{i:02}"]["raw"]-shift)*passage.M*1000
            y = 361-round(6*delta)
            colour = "#66dace" if i in r["withheld_mm"] else "#efb579"
            lines.append(f'<path d="M{x} 361V{y}" stroke="{colour}" stroke-width="3"/>')
            lines.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{colour}"/>')
            label = f"{delta:.1f}".replace(".",",").replace("-","−")
            lines.append(f'<text x="{x}" y="{y-13 if y<361 else y+24}" fill="{colour}">{label}</text>')
        lines.append(f'<text x="{x}" y="454" fill="#c0d0d5">{i:02}</text>')
    lines.append('''</g>
<circle cx="95" cy="505" r="6" fill="#efb579"/><text x="112" y="511" font-size="18">F01–08   ·   Anschluss</text>
<text x="460" y="511" fill="#99afba" font-size="18" text-anchor="middle">F09 fehlt</text>
<circle cx="610" cy="505" r="6" fill="#66dace"/><text x="627" y="511" font-size="18">F10–21   ·   Gegenprobe ohne Nachjustierung</text>
</g>
</svg>''')
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    print(chart(),end="")
