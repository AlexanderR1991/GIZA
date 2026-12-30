import {getReports,issue,matchesReport,reportFile} from './report-index.js'
import {forms} from './plateau-data.js'
import {mapView} from './giza-view.js'
import {renderMath} from './giza-math.js'
import {three,measure,onPlateau} from './giza-geo.js'

const $=id=>document.getElementById(id)
const en=document.documentElement.lang==='en'
const t=(de,english)=>en?english:de
const lang=arr=>arr[Number(en)]
const num=(n,d=2)=>n.toLocaleString(t('de','en'),{minimumFractionDigits:d,maximumFractionDigits:d})
const esc=str=>String(str).replace(/[&<>"']/g,k=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[k]))
const name=p=>esc(lang(p.name))
const panel=$('panel')
const repo='https://github.com/AlexanderR1991/GIZA'
const src=repo+'/blob/main/research/'
const venus='https://alexanderr1991.github.io/VENUS/'+t('','en.html')
const plateau=t('plateau.html','plateau-en.html')
const studies=t('studien.html','studies.html')
const kinds={record:t('Befund','Evidence'),math:t('Rechnung','Calculation'),idea:t('Hypothese','Hypothesis')}
const groups=[
  [t('3D · Gelände und Bauwerke','3D · Terrain and structures'),[
    [plateau+'#gizeh',t('Das Plateau in 3D','3D plateau'),'khufu khafre menkaure queens sphinx'],
    [plateau+'#cheops/king',t('In die Königskammer','Inside the King’s Chamber'),'khufu'],
    [plateau+'#form',t('Spitze abtragen · Restvolumen','Remove the apex · Remaining volume'),'khufu khafre menkaure queens red dahshur'],
    [plateau+'#gizeh/spiegel',t('Die dritte Pyramide · Spiegelprobe','Third pyramid · Mirror test'),'khafre menkaure'],
    [plateau+'#nil',t('Nildelta und frühere Wasserwege','Nile Delta and former waterways'),'rosetta damietta fork aswan tura heit'],
    [plateau+'#zawyet/vessel',t('Zawyet · Die Granitwanne öffnen','Zawyet · Open the granite vat'),'zawyet cairo saqqara'],
    [plateau+'#terra',t('Höhendaten aus TERRA','Elevation data from TERRA'),'sphinx dahshur']
  ]],
  [t('Himmel, Form und Deutung','Sky, form and interpretation'),[
    [t('jelitto.html','jelitto-en.html'),t('Hans Jelitto · Sternenkarte und Werk','Hans Jelitto · Sky map and works'),'khufu menkaure'],
    [plateau+'#planeten',t('Erde, Venus und Merkur im Vergleich','Compare Earth, Venus and Mercury'),'khafre menkaure'],
    [studies+'#massstab',t('Höhenraster · Vier Auflösungen','Elevation grid · Four resolutions'),'sphinx dahshur'],
    [studies+'#human-computer',t('Tempel, Menschen und Mikrochips','Temples, people and microchips'),'edfu dendera heit'],
    [t('human-computer.html','human-computer-en.html'),t('Was der Layoutvergleich belegt','Evidence from the layout comparison'),'edfu dendera abusir'],
    [studies+'#silizium',t('Silizium · Form, Schlüssel und Probe','Silicon · Shape, key and test'),'khufu'],
    [studies+'#versuche',t('Wo wäre die dritte Pyramide?','Where would the third pyramid be?'),'menkaure'],
    [src+'plateau/wild-hypotheses.md',t('Zehn offene Thesen und ihre Gegenproben','Ten hypotheses and their tests'),'khufu khafre']
  ]],
  [t('Archiv und Messbücher','Archive and surveys'),[
    [src+'giza.md',t('Die drei Basismitten und der Spiegelpunkt','Three centres and the mirror point'),'khufu khafre menkaure'],
    [src+'plateau/knowledge-blocks-20261229.md',t('Merers Logbuch und die Organisation der Baustelle','Merer’s log and construction logistics'),'tura khent gem'],
    ['https://github.com/AlexanderR1991/VENUS/blob/7c969e3cbf178f6ab3f00360432d95b8be454fbc/research/earth-blind/SITES.md',t('Dahschur bis Aguada Fénix · VENUS','Dahshur to Aguada Fénix · VENUS'),'dahshur red'],
    [repo+'/blob/main/docs/gang.md',t('Gänge und Fugen · 82 Messmarken','Passages and joints · 82 survey marks'),'khufu'],
    [repo+'/blob/main/docs/oben.md',t('Die fünf Räume über der Königskammer','Five rooms above the King’s Chamber'),'khufu'],
    [repo+'/blob/main/docs/steine.md',t('Stein für Stein · Messbuch','Stone by stone · Survey log'),'khufu aswan'],
    [repo+'/tree/main/models',t('GIZA 01–07 · Blender-Modelle','GIZA 01–07 · Blender models'),'khufu khafre menkaure'],
    [src+'README.md',t('Studien und Kontrollversuche','Studies and controls'),'']
  ]],
  [t('Projekte','Projects'),[
    [repo,t('GIZA · Projekt, Filme und Daten','GIZA · Project, videos and data'),''],
    [venus+'#atlas',t('VENUS · Zum Radar-Atlas','VENUS · Radar atlas'),''],
    ['https://alexanderr1991.github.io/Vera/'+t('de','en')+'/',t('Vera · Offene Forschung','Vera · Open research'),'']
  ]]
]
const links=groups.flatMap(([,items])=>items)
const book=([url,label])=>`<a class="book" href="${esc(url)}">${label}</a>`
const at=p=>links.filter(item=>item[2].split(' ').includes(p.id))


function init({places,sources}) {
  const index=new Map(places.map(p=>[p.id,p]))
  const total=places.reduce((n,p)=>n+p.facts.length,0)
  const ref=key=>`<a class="ref" href="${esc(sources[key].url)}">${esc(sources[key].name)}</a>`
  const related=p=>p.related.map(id=>index.get(id))
  const navTo=p=>`<button class="chip" data-goto="${p.id}">${name(p)}</button>`
  let active=index.get(location.hash.slice(1))||index.get('khufu')
  let mode='explore',pair=[],filter='',subset=places
  const map=mapView(places,en,clicked,group=>search(group))
  const archive = ['#berichte',t('Forschungsberichte','Research reports')]
  const reportLink = r=>book([reportFile(r),t('Folge ','Issue ')+issue(r.number)+' · '+esc(lang(r.title))+
    (en && r.language==='de'?' (DE)':'')])
  let reports=[]
  // An unavailable archive must not prevent use of the map.
  getReports().then(entries=>{
    reports=entries
    if($('finder').open) results()
  }).catch(error=>console.warn(error))
  function clicked(p) {
    if(mode==='measure') {
      if(!p||pair.length===2) pair=[]
      if(p) pair.push(p)
      if(pair.length===2) showPanel(true)
      render()
    } else if(p) select(p,false)
  }
  function select(p,center=true,number=-1) {
    active=p
    mode='explore'
    showPanel(true)
    if(location.hash!=='#'+p.id) history.pushState(null,'','#'+p.id)
    map.activate(p,center)
    render()
    if(number>=0) {
      const row=$('fact-'+number)
      panel.scrollTop=row.getBoundingClientRect().top-panel.getBoundingClientRect().top-10
    }
  }
  let closeIris
  function render() {
    closeIris?.()
    closeIris=undefined
    for(const tab of $('tabs').children) tab.setAttribute('aria-pressed',String(tab.id===mode))
    $('language').hash=location.hash
    syncTools()
    map.survey(mode==='measure'?pair:null)
    if(mode==='explore') explore(active)
    if(mode==='measure') ruler()
    if(mode==='collection') library()
    panel.scrollTop=0
  }
  function explore(p) {
    const n=places.indexOf(p)
    const arrow=(delta,label)=>`<button data-goto="${places[(n+delta+places.length)%places.length].id}" aria-label="${label}">${delta>0?'→':'←'}</button>`
    const facts=p.facts.map((f,i)=>`<article id="fact-${i}" class="fact">
      <div class="tag ${f.kind}">${kinds[f.kind]}</div><h3>${esc(lang(f.title))}</h3>
      <p>${esc(lang(f.text))}</p>${ref(f.source)}</article>`).join('')
    panel.innerHTML=`<div class="row"><button id="browse" class="eyebrow">${onPlateau(p)?t('Gizeh','Giza'):t('Ägypten','Egypt')} · ${String(n+1).padStart(2,'0')} / ${places.length} ▾</button>
      <div class="stepper">${arrow(-1,t('Voriger Ort','Previous place'))}${arrow(1,t('Nächster Ort','Next place'))}</div></div>
      <h2 id="place-name" aria-live="polite">${name(p)}</h2>
      <div class="coord">≈ ${num(p.lat,4)}° N · ${num(p.lon,4)}° ${t('O','E')}</div>
      ${p.id==='khufu'?'<details id="iris"><summary>'+t('IRIS · Heute über Gizeh','IRIS · Giza today')+'</summary><div></div></details>':''}
      <div id="math"></div>
      <p class="desc">${esc(lang(p.intro))}</p>
      ${ref(p.source)}
      <div class="actions"><button id="from" class="action">${t('Von hier messen','Measure from here')}</button>
      <button id="contribute" class="muted">${t('+ Wissen ergänzen','+ Add knowledge')}</button></div>
      ${facts}
      <h3>${t('Verbundene Orte','Related places')}</h3>
      <div class="actions">${related(p).map(navTo).join('')}</div>
      <div class="sub">${t('Weiter erkunden','Explore more')}</div>${at(p).map(book).join('')}
      <div id="notebook"></div>`
    renderMath($('math'),p.id,en)
    // Keep external reads opt-in. The local gazetteer remains authoritative.
    const iris=$('iris')
    if(iris)iris.ontoggle=async()=>{
      const box=iris.querySelector('div')
      closeIris?.()
      closeIris=undefined
      box.replaceChildren()
      if(!iris.open||!iris.isConnected)return
      const host=document.createElement('div')
      host.textContent=t('Öffentliche Quellen werden geladen …','Loading public sources …')
      box.append(host)
      try{
        const {mount}=await import('https://alexanderr1991.github.io/alexander-radke/exchange/panel.mjs')
        if(!host.isConnected||!iris.open)return
        host.replaceChildren()
        closeIris=mount(host,{id:p.id,lat:p.lat,lon:p.lon},en)
      }catch{
        const link=document.createElement('a')
        link.href='https://alexanderr1991.github.io/alexander-radke/#iris-giza'
        link.className='book'
        link.textContent=t('Abruf fehlgeschlagen · Im Projektnetz öffnen ↗','Unavailable · Open project network ↗')
        host.replaceWith(link)
      }
    }
    $('browse').onclick=()=>search()
    $('from').onclick=()=>{mode='measure';pair=[p];render()}
    notes(p)
  }


  function ruler() {
    const choice=i=>`<label for="p${i}">${i?t('Ziel','End'):'Start'}</label>
      <select id="p${i}" ${i&&!pair.length?'disabled':''}>
        <option value="">${pair[i]&&!pair[i].id?num(pair[i].lat,4)+'°, '+num(pair[i].lon,4)+'°':t('Ort wählen','Select place')}</option>
        ${places.map(p=>`<option value="${p.id}" ${pair[i]===p?'selected':''}>${name(p)}</option>`).join('')}</select>`
    let output=''
    if(pair.length===2) {
      const {distance:d,bearing,exact}=measure(...pair)
      const km=d>=1000
      const value=km?num(d/1000,d<10000?2:1)+' km':num(d,exact?2:0)+' m'
      const row=(k,v)=>`<div class="row"><span>${k}</span><b>${v}</b></div>`
      output=`<div class="comparison" aria-live="polite">
        <div class="tag math">${exact?t('Historische Achsmaße','Historical survey axes'):t('Näherung','Approximation')}</div>
        <div class="datum">${exact?'':'≈ '}${value}</div>
        ${row(t('Azimut ab Nord','Azimuth from north'),bearing===null?'—':num(bearing,exact?2:1)+'°')}
        ${forms.map((p,i)=>row(name(index.get(three[i]))+t(' · Grundseite',' · Base'),num(d/p.side,exact?4:2)+' ×')).join('')}</div>
        <p class="fine">${exact?t('Achsen nach Petrie. Die Nachkommastellen dienen dem Nachrechnen.','Petrie’s survey axes. Extra decimals are for reproducibility.'):
        pair.every(onPlateau)?t('Lokale Luftlinie. Die Lage im Bild ist nur angenähert.','Local straight line. The image registration is approximate.'):
        t('Großkreis und Anfangsrichtung auf einer Kugel mit 6.371 km Radius. Die Verbindung im Kartenbild ist schematisch.','Great circle and initial heading on a sphere with radius 6,371 km. The map line is schematic.')}</p>`
    }
    const ratio=i=>measure(index.get(three[i]),index.get(three[i+1])).distance/forms[i].side
    panel.innerHTML=`<div class="eyebrow">${t('Messwerkzeug','Measuring tool')}</div>
      <h2>${t('Zwei Punkte','Two points')}</h2>
      <p>${t('Wähle zwei Orte oder tippe frei in die Karte. Ein dritter Klick beginnt eine neue Strecke.','Choose two places or tap the map. A third click starts a new measurement.')}</p>
      <div id="pair">${choice(0)}${choice(1)}</div>${output}
      <div class="actions"><button id="clear" class="action">${t('Neu messen','Start over')}</button>
      ${pair.length===2?`<button id="swap" class="muted">${t('Richtung umkehren','Reverse')}</button>`:''}</div>
      <h3>${t('Zwei fast gleiche Schritte','Two nearly equal steps')}</h3>
      <p>${t('Teile jeden Abstand durch die Grundseite der ersten Pyramide im Paar.','Divide each distance by the base edge of the first pyramid in the pair.')}</p>
      ${[0,1].map(i=>`<button class="match" data-example="${i}">${name(index.get(three[i]))} → ${name(index.get(three[i+1]))} · ${num(ratio(i),4)} ×</button>`).join('')}
      <p>${num(200*Math.abs(ratio(0)-ratio(1))/(ratio(0)+ratio(1)),3)} % ${t('Differenz bezogen auf den Mittelwert der beiden Verhältnisse. Ob die Anordnung geplant war, bleibt offen.','difference relative to the mean of both ratios. Whether this was intentional is unknown.')}</p>
      ${ref('angles')}`
    const update=()=>{render();map.survey(pair,true)}
    for(const i of [0,1]) $('p'+i).onchange=e=>{
      if(!e.target.value) pair=pair.slice(0,i)
      else pair[i]=index.get(e.target.value)
      update()
    }
    $('clear').onclick=()=>{pair=[];render()}
    if($('swap')) $('swap').onclick=()=>{pair.reverse();update()}
    for(const b of panel.querySelectorAll('[data-example]')) b.onclick=()=>{
      const i=+b.dataset.example
      pair=[index.get(three[i]),index.get(three[i+1])]
      update()
    }
  }
  function library() {
    const sections=groups.map(([label,items],i)=>
      `<details class="group" ${i===0?'open':''}><summary>${label}</summary>${items.map(book).join('')}</details>`).join('')
    panel.innerHTML=`<div class="eyebrow">GIZA · ${places.length} ${t('Orte','places')}</div>
      <h2>${t('Sammlung','Collection')}</h2>
      <p>${total} ${t('Einträge','entries')} · ${Object.keys(sources).length} ${t('Quellen','sources')}</p>
      <div class="actions">${Object.entries(kinds).map(([k,v])=>`<button class="chip" data-kind="${k}">${v} · ${places.reduce((n,p)=>n+p.facts.filter(f=>f.kind===k).length,0)}</button>`).join('')}</div>
      <button class="action" id="browse">${t('Alle Orte anzeigen','Browse all places')} ↗</button>
      <div class="sub">${t('Weiter erkunden','Explore more')}</div>
      ${sections}
      <div class="sub">${t('Mitforschen','Contribute')}</div>
      <a class="book" href="giza-knowledge.json" download>${t('Orte und Quellen als JSON','Places and sources as JSON')}</a>
      ${book([repo+'/blob/main/site/README.md',t('Einen Ort ergänzen','Add a place')])}
      ${book([t('en.html','index.html')+location.search+'#'+active.id,t('English','Deutsch')])}
      <button class="match" id="credits">${t('Kartengrundlagen und Bildrechte','Map data and image credits')}</button>`
    $('credits').onclick=()=>$('info').showModal()
    $('browse').onclick=()=>search()
    for(const button of panel.querySelectorAll('[data-kind]')) button.onclick=()=>search(places,button.dataset.kind)
  }


  function notes(p) {
    const key='giza:note:v1:'+p.id
    let draft=null
    try { draft=JSON.parse(localStorage.getItem(key)) } catch {}
    $('notebook').innerHTML=`<details id="add"><summary>${t('Wissen ergänzen','Add knowledge')} · ${name(p)}</summary>
      <p class="fine">${t('Dein Entwurf bleibt in diesem Browser. Teile nur öffentliche Quellen und keine privaten Fundorte. Nach Prüfung kann der Beitrag in die Karte einfließen.','Your draft stays in this browser. Share only public sources and no private locations. Contributions can join the map after review.')}</p>
      <form id="draft">
      <label for="type">${t('Art des Eintrags','Entry type')}</label>
      <select id="type">${Object.entries(kinds).map(([k,v])=>`<option value="${k}">${v}</option>`).join('')}</select>
      <label for="entry">${t('Was hast du beobachtet oder berechnet?','What did you observe or calculate?')}</label>
      <textarea id="entry" required maxlength="900"></textarea>
      <label for="source">${t('Quelle und Fundstelle','Source and reference')}</label>
      <input id="source" required maxlength="350">
      <label for="test">${t('Unsicherheit oder nächste Gegenprobe','Uncertainty or next test')}</label>
      <input id="test" required maxlength="350">
      <div class="actions"><button type="submit" class="action">${t('Lokal speichern','Save locally')}</button>
      <button type="button" class="muted" id="export">${t('JSON exportieren','Export JSON')}</button></div>
      <div id="status" role="status" class="fine"></div></form>
      <a class="book" target="_blank" rel="noopener noreferrer" href="${repo}/issues/new">${t('Auf GitHub zur Prüfung vorschlagen','Propose for review on GitHub')}</a>
      <p class="fine">${t('Füge dort deinen JSON-Export als Text ein. Erst wenn du den Vorschlag absendest, ist er öffentlich.','Paste your exported JSON as text. It becomes public when you submit the proposal.')}</p></details>`
    if(draft) for(const key of ['type','entry','source','test']) $(key).value=draft[key]||''
    $('contribute').onclick=()=>{
      $('add').open=true
      $('entry').focus({preventScroll:true})
      $('add').scrollIntoView({block:'start'})
    }
    const read=()=>({place:p.id,language:document.documentElement.lang,type:$('type').value,
      entry:$('entry').value.trim(),source:$('source').value.trim(),test:$('test').value.trim()})
    $('draft').onsubmit=e=>{
      e.preventDefault()
      try {
        localStorage.setItem(key,JSON.stringify(read()))
        $('status').textContent=t('Entwurf für diesen Ort gespeichert.','Draft saved for this place.')
      } catch {
        $('status').textContent=t('Speicher nicht verfügbar. Bitte JSON exportieren.','Storage unavailable. Please export JSON.')
      }
    }
    $('export').onclick=()=>{
      if(!$('draft').reportValidity()) return
      const a=document.createElement('a')
      a.download='giza-'+p.id+'.json'
      a.href=URL.createObjectURL(new Blob([JSON.stringify(read(),null,2)],{type:'application/json'}))
      a.click()
      setTimeout(()=>URL.revokeObjectURL(a.href),3000)
    }
  }
  const norm=s=>s.toLowerCase().normalize('NFD').replace(/\p{Diacritic}/gu,'').replace(/ß/g,'ss')
  function search(list=places,kind='') {
    subset=list
    filter=kind
    $('query').value=''
    $('filters').innerHTML=Object.entries({'':t('Alle','All'),...kinds}).map(([k,v])=>`<button class="chip" data-kind="${k}">${v}</button>`).join('')
    for(const button of $('filters').children) button.onclick=()=>{filter=button.dataset.kind;results()}
    results()
    $('finder').showModal()
    $('query').focus()
  }
  function results() {
    const term=$('query').value.trim(),query=norm(term)
    const matches=s=>norm(s).includes(query)
    for(const b of $('filters').children) b.setAttribute('aria-pressed',String(filter===b.dataset.kind))
    const rows=[],facts=[]
    for(const p of subset) {
      if(!filter && matches([p.id,...p.name,...p.intro].join(' '))) rows.push(`<button class="match" data-goto="${p.id}">${name(p)}<small>${p.facts.length} ${t('Einträge','entries')}</small></button>`)
      if(query||filter) p.facts.forEach((f,i)=>{
        if((!filter||f.kind===filter)&&matches([...p.name,...f.title,...f.text,sources[f.source].name].join(' ')))
          facts.push(`<button class="match" data-goto="${p.id}" data-no="${i}">${esc(lang(f.title))}<small>${name(p)} · ${kinds[f.kind]}</small></button>`)
      })
    }
    if(query&&!filter&&subset===places) {
      if(matches(archive[1])||matches(t('Berichte','Reports'))) rows.push(book(archive))
      const found=reports.filter(r=>matchesReport(r,term))
      rows.push(...found.slice(0,5).map(reportLink))
      if(found.length>5) rows.push(book(['?q='+encodeURIComponent(term)+'#berichte',
        t('Alle Berichte zur Suche','All matching reports')+' ('+found.length+')']))
      rows.push(...links.filter(([,label])=>matches(label)).map(book))
    }
    $('results').innerHTML=rows.concat(facts).join('')||`<p>${t('Keine Treffer. Versuche ein anderes Wort.','No results. Try another word.')}</p>`
    $('results').scrollTop=0
  }
  $('finder').addEventListener('keydown',e=>{
    if(e.key==='Enter'&&e.target===$('query')) $('results').firstElementChild?.click()
  })
  $('find').onclick=()=>search()
  $('query').oninput=results
  for(const node of [$('results'),panel]) node.addEventListener('click',e=>{
    if(e.target.closest('a')) {
      if(node===$('results')) $('finder').close()
      if(e.target.closest('a').hash==='#berichte') expand(false)
      return
    }
    const button=e.target.closest('[data-goto]')
    if(!button) return
    $('finder').close()
    const p=index.get(button.dataset.goto)
    if(mode==='measure'&&subset!==places&&node===$('results')) clicked(p)
    else select(p,true,Number(button.dataset.no??-1))
  })
  const atlas=$('atlas')
  const compact=matchMedia('(max-width:850px)')
  function syncTools() {
    for(const tab of $('tabs').children) {
      tab.setAttribute('aria-controls','inspector')
      tab.setAttribute('aria-expanded',String(tab.id===mode && (!compact.matches || atlas.classList.contains('panel-open'))))
    }
  }
  function showPanel(open) {
    atlas.classList.toggle('panel-open',open)
    syncTools()
  }
  compact.addEventListener('change',syncTools)
  $('fold-panel').onclick=()=>{
    showPanel(false)
    $(mode).focus({preventScroll:true})
  }
  for(const b of $('tabs').children) b.onclick=()=>{
    if(b.id===mode && compact.matches && atlas.classList.contains('panel-open')) {
      showPanel(false)
      return
    }
    showPanel(true)
    if(b.id==='measure' && mode!=='measure') pair=[]
    mode=b.id
    if(mode==='explore') map.activate(active,true)
    render()
  }
  document.addEventListener('keydown',e=>{
    if(e.key==='/'&&!document.querySelector('dialog[open]')&&!e.target.matches('input,textarea,select')){
      e.preventDefault();search()
    }
  })
  window.addEventListener('hashchange',()=>{
    const place=index.get(location.hash.slice(1))
    if(place) select(place)
    if(!location.hash) {
      active=index.get('khufu')
      mode='explore'
      map.activate(active,true)
      showPanel(false)
      render()
    }
    if(location.hash==='#berichte' || location.hash.startsWith('#folge-')) expand(false)
  })
  $('credit').onclick=()=>$('info').showModal()
  $('info-body').innerHTML=`<p>${t('Gold verbindet die drei Basismitten im historischen Modell. Türkise Punkte markieren weitere Orte. Die gestrichelten Verbindungen zeigen inhaltliche Bezüge, keine rekonstruierten Wege.','Gold connects the three base centres in the historical model. Turquoise points mark other places. Dashed connections are thematic links, not reconstructed routes.')}</p>
    <p>${t('Das Bild ist näherungsweise ausgerichtet. Verwende für Vergleiche der drei Pyramiden die markierten Mittelpunkte. Die Ägyptenkarte zeigt heutige Flussläufe stark vereinfacht.','Image registration is approximate. Use the marked centres to compare the three pyramids. The overview greatly simplifies modern waterways.')}</p>
    <p>Pléiades · © CNES (2021), Distribution Airbus DS · <a href="https://www.flickr.com/photos/sentinelhub/51672229979/">Sentinel Hub</a> · <a href="https://creativecommons.org/licenses/by/2.0/">CC BY 2.0</a> · ${t('Farbfilter, Ausschnitt und Linien ergänzt','Colour filter, crop and line overlays added')}.</p>
    <p>Natural Earth · <a href="${repo}/blob/main/data/coast.json">${t('Küsten und Nil','Coasts and Nile')}</a> · ${ref('nile')} · ${ref('giza')}</p>
    ${book([repo+'/blob/main/site/CREDITS.md',t('Alle Bildnachweise','All image credits')])}`
  map.activate(active,true)
  showPanel(index.has(location.hash.slice(1)))
  render()
}

// The map can fill the viewport without stealing scroll from the reports.
function expand(open) {
  $('atlas').classList.toggle('expanded',open)
  $('berichte').inert=open
  document.querySelector('footer').inert=open
  const label=open?t('Karte verkleinern','Reduce map'):t('Karte vergrößern','Enlarge map')
  $('expand').setAttribute('aria-pressed',String(open))
  $('expand').setAttribute('aria-label',label)
  $('expand').title=label
}
$('expand').onclick=()=>expand(!$('atlas').classList.contains('expanded'))
window.addEventListener('keydown',event=>{
  if(event.key==='Escape' && !event.defaultPrevented && !document.querySelector('dialog[open]')) expand(false)
})

const world=$('world'), frame=world.querySelector('iframe')
$('three').onclick=()=>{
  const delta=$('egypt').getAttribute('aria-pressed')==='true'
  frame.src=plateau+'?embed=1#'+(delta?'nil':'gizeh')
  world.showModal()
}
world.onclose=()=>frame.removeAttribute('src')
window.addEventListener('message',e=>{
  if(e.origin===location.origin && e.source===frame.contentWindow && e.data==='giza:plateau:close') world.close()
})
for(const b of document.querySelectorAll('.close')) b.onclick=()=>b.closest('dialog').close()

fetch('giza-knowledge.json').then(res=>{
  if(!res.ok) throw new Error(String(res.status))
  return res.json()
}).then(init).catch(error=>{
  console.error(error)
  $('atlas').classList.add('panel-open')
  panel.innerHTML='<p>'+t('Die Karte konnte nicht geladen werden.','Map could not load.')+'</p>'+book([plateau,t('3D-Welt öffnen','Open 3D world')])+book([src+'README.md',t('Forschung öffnen','Open archive')])
})
