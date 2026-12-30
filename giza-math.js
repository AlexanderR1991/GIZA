import { forms } from './plateau-data.js'
import { volume } from './plateau.js'

const ids = ['khufu', 'khafre', 'menkaure']
// Petrie's height estimates, in inches, and NASA 2024 volumetric mean radii, in km.
const uncertainty = [7, 13, 15]
const radius = [6371, 6051.8, 2439.7]
const data = 'https://github.com/AlexanderR1991/GIZA/blob/ecc25fe55aafa3cad1526bc1f2bb54aa1efa0ba4/data/scales.v1.json'
const nasa = 'https://nssdc.gsfc.nasa.gov/planetary/factsheet/'
const research = 'https://github.com/AlexanderR1991/GIZA/blob/main/research/'

export function geometry({ side: a, height: h }) {
  const s = Math.hypot(a / 2, h)
  return {
    area: a * a, slant: s, mantle: 2 * a * s, edge: Math.hypot(s, a / 2),
    angle: Math.atan2(2 * h, a) * 180 / Math.PI, seked: 7 * a / (2 * h),
    circle: 2 * a / h, golden: 2 * s / a
  }
}

// Use the larger pyramid as numerator, including when opening a smaller site first.
export function ratios(i, j) {
  const first = Math.min(i, j), second = Math.max(i, j)
  const buildings = volume(forms[first]) / volume(forms[second])
  const planets = (radius[first] / radius[second]) ** 3
  return { first, second, buildings, planets, delta: 100 * (buildings / planets - 1) }
}

// True section through the midpoints of opposite sides. No vertical exaggeration.
function section(p, reference) {
  const k = Math.min(174 / p.side, 108 / p.height, 174 / reference.side, 108 / reference.height)
  const x = p.side * k / 2, y = p.height * k
  const theta = Math.atan2(y, x)
  const line = (a, h) => `M${100-a} 118 L100 ${118-h} L${100+a} 118`
  const comparison = reference !== p
  const guide = Array.from({ length: 9 }, (_, i) => line(x * i/10, y * i/10))
  return `<svg viewBox="0 0 200 142" aria-hidden="true" fill="none" stroke="currentColor">
    <path d="M3 118H197 M100 3V122" opacity=".42" stroke-dasharray="2 3"/>
    <path d="${line(x,y)}Z" stroke-width="1.6" fill="currentColor" fill-opacity=".08"/>
    <path d="${guide.join(' ')}" opacity=".12"/>
    <path d="M100 ${118-y}V118h8v-8h-8 M${100-x} 123v9m0 -4h${2*x}m0 -5v9" opacity=".68"/>
    <path d="M${120-x} 118a20 20 0 0 0 ${20*(Math.cos(theta)-1)} ${-20*Math.sin(theta)}" />
    <circle cx="100" cy="${118-y}" r="2.4" fill="currentColor"/>
    ${comparison ? `<path d="${line(reference.side*k/2,reference.height*k)}" stroke="var(--aqua)" stroke-dasharray="4 3" stroke-width="1.8"/>` : ''}
    <g font-size="15" font-family="Georgia, serif" font-style="italic" fill="currentColor" stroke="#0f191f" stroke-width="4" paint-order="stroke">
      <text x="96" y="134">a</text><text x="106" y="${124-y/2}">h</text>
      <text x="${96-x/2-9}" y="${118-y/2}">s</text>
      <text x="${125-x}" y="110">α</text>
    </g></svg>`
}

export function renderMath(container, id, en) {
  const i = ids.indexOf(id)
  container.replaceChildren()
  if (i < 0) return
  const t = (de, english) => en ? english : de
  const names = t(['Cheops', 'Chephren', 'Mykerinos'], ['Khufu', 'Khafre', 'Menkaure'])
  const worlds = t(['Erde', 'Venus', 'Merkur'], ['Earth', 'Venus', 'Mercury'])
  const fmt = (n, d = 2) => n.toLocaleString(t('de-DE', 'en-US'), { minimumFractionDigits:d, maximumFractionDigits:d })
  const diff = n => (n < 0 ? '−' : '+') + fmt(Math.abs(n), 3) + ' %'
  const p = forms[i], g = geometry(p)
  const row = (label, formula, value) =>
    `<div><dt>${label} <small>${formula}</small></dt><dd>${value}</dd></div>`
  const root = document.createElement('div')
  root.className = 'gmath'
  root.innerHTML = `
    <div class="gmath-cut">
      ${section(p,p)}
      <dl>
        ${row(t('Grundkante','Base edge'), 'a', fmt(p.side) + ' m')}
        ${row(t('Höhe','Height'), 'h', fmt(p.height) + ' m')}
        ${row(t('Neigung','Slope'), 'α', fmt(g.angle) + '°')}
      </dl>
    </div>
    <dl class="gmath-vol">${row(t('Volumen','Volume'), 'a²h / 3', fmt(volume(p),0)+' m³')}</dl>
    <p class="gmath-caption">${t('Idealform nach','Ideal model after')} <a href="${data}">Petrie · 1883</a></p>
    <details>
      <summary>${t('Geometrie, Seked und π','Geometry, seked and π')}</summary>
      <dl>
        ${row(t('Umfang','Perimeter'), '4a', fmt(p.side*4)+' m')}
        ${row(t('Diagonale','Base diagonal'), 'a√2', fmt(p.side * Math.SQRT2)+' m')}
        ${row(t('Grundfläche','Footprint'), 'a²', fmt(g.area,0)+' m²')}
        ${row(t('Seitenhöhe','Slant height'), 's = √(h² + a²/4)', fmt(g.slant)+' m')}
        ${row(t('Seitenkante','Lateral edge'), '√(h² + a²/2)', fmt(g.edge)+' m')}
        ${row(t('Mantelfläche','Lateral area'), '2as', fmt(g.mantle,0)+' m²')}
        ${row(t('Neigung','Slope'), 'arctan(2h/a)', fmt(g.angle)+'°')}
        ${row('Seked', '7a / (2h)', fmt(g.seked,3))}
      </dl>
      <p>${t('Pro Elle Höhe weicht die Flanke um','For each cubit of rise the face recedes by')} ${fmt(g.seked)} ${t('Handbreit zurück. Eine Elle zählt sieben Handbreit.','palms. A cubit is seven palms.')} <a href="https://web.ujaen.es/investiga/egiptologia/journalarchitecture/downloads/JAEA1-2016.pdf#page=48">JAEA 1</a></p>
      <p><b>${t('Wie nah kommen wir π und φ?','How close can we get to π and φ?')}</b><br>
      ${t('Ändere die Höhe innerhalb von Petries Angabe','Vary the height within Petrie’s estimate')} (±${fmt(uncertainty[i]*.0254)} m). ${t('Die Basis bleibt gleich.','The base stays fixed.')}</p>
      <label>${t('Testhöhe','Test height')} <span class="gmath-height"></span>
        <input type="range" aria-label="${t('Testhöhe','Test height')}" min="-${uncertainty[i]}" max="${uncertainty[i]}" value="0">
      </label>
      <dl class="gmath-fit"></dl>
      <p>${t('Beide Verhältnisse folgen aus derselben Neigung. Eine bewusste Wahl der Konstanten ist damit offen.','Both ratios follow from one slope. Whether either constant was intentional remains open.')} <a href="${research}plateau/form.md">${t('Herleitung','Derivation')}</a></p>
    </details>
    <details class="gmath-pair">
      <summary>${t('Pyramiden und Planeten vergleichen','Compare pyramids and planets')}</summary>
      <label>${t('Vergleiche','Compare')} <b>${names[i]}</b> ${t('mit','with')}
        <select>${names.map((name,j) => i===j ? '' : `<option value="${j}">${name}</option>`).join('')}</select>
      </label>
      <div class="gmath-result" aria-live="polite"></div>
      <p>${t('Der Unterschied hängt von den rekonstruierten Maßen ab. Die Zahlen allein belegen keine Bauabsicht.','The difference depends on the reconstructed dimensions. The numbers alone cannot establish design intent.')}</p>
      <p><a href="${research}jelitto/rechnung.md">${t('Jelittos Vergleich und Gegenprobe','Jelitto’s comparison and control')}</a></p>
    </details>`
  container.append(root)
  const slider = root.querySelector('input')
  function recalculate() {
    const height = p.height + Number(slider.value)*.0254
    const test = geometry({ ...p, height })
    const label = fmt(height,3)+' m'
    slider.setAttribute('aria-valuetext', label)
    root.querySelector('.gmath-height').textContent = label
    root.querySelector('.gmath-fit').innerHTML =
      row('2a / h', fmt(test.circle,5), diff(100*(test.circle/Math.PI-1)) + t(' zu π',' vs π')) +
      row('2s / a', fmt(test.golden,5), diff(100*(test.golden/((1+Math.sqrt(5))/2)-1)) + t(' zu φ',' vs φ'))
  }
  const select = root.querySelector('select')
  function compare() {
    const j = Number(select.value)
    const { first:a, second:b, buildings, planets, delta } = ratios(i,j)
    root.querySelector('.gmath-result').innerHTML = `
      ${section(p,forms[j])}
      <p class="gmath-key"><b>${names[i]}</b> <span>${names[j]}</span></p>
      <p>${t('Im Schnitt liegen beide Basen auf gleicher Höhe. Für jedes Paar teilen wir das größere Volumen durch das kleinere.','The sections share a baseline. We divide the larger volume by the smaller.')}</p>
      <dl>
        ${row(names[a]+' / '+names[b], 'B', fmt(buildings,5))}
        ${row(worlds[a]+' / '+worlds[b], 'P', fmt(planets,5))}
        ${row(t('Abweichung','Difference'), '100 × (B/P − 1)', diff(delta))}
      </dl>
      <p>P = (${fmt(radius[a],1)} km / ${fmt(radius[b],1)} km)³<br>
        NASA 2024 · <a href="${nasa}venusfact.html">${worlds[0]} / Venus</a>${b===2 ? ` · <a href="${nasa}mercuryfact.html">${worlds[b]}</a>` : ''}</p>
      <p>${b===2 ?
        t('Bei Merkur behalten wir zur Gegenprobe die Volumenregel bei. Jelitto verglich Cheops und Mykerinos anhand der Grundkanten mit den größten Sonnenabständen von Erde und Merkur.','We keep the volume rule to test Mercury. Jelitto compared the base lengths of Khufu and Menkaure with the maximum distances of Earth and Mercury from the Sun.') :
        t('Hans Jelitto verglich diese beiden Verhältnisse. Wechsle zu Mykerinos, um dieselbe Regel an Merkur zu testen.','Hans Jelitto compared these ratios. Choose Menkaure to test the same rule with Mercury.')}</p>`
  }
  slider.addEventListener('input', recalculate)
  select.addEventListener('change', compare)
  recalculate()
  compare()
}
