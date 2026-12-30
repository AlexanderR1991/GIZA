import {archiveURL,getReports,issue,matchesReport,reportFile,reportAnchor} from './report-index.js'

const $ = id => document.getElementById(id)
const en = document.documentElement.lang === 'en'
const t = (de,english) => en ? english : de
const translate = pair => pair[Number(en)]
const day = new Intl.DateTimeFormat(t('de-DE','en-GB'),{dateStyle:'long',timeZone:'UTC'})
const query = $('report-query'), topic = $('report-topic'), order = $('report-order')
const form = document.querySelector('#berichte form')
function element(tag,cls,text) {
  const node = document.createElement(tag)
  if (cls) node.className = cls
  if (text) node.textContent = text
  return node
}

function row(entry) {
  const li = element('li')
  li.id = reportAnchor(entry)
  const number = issue(entry.number)
  const article = element('article')
  const cover = element('img','cover')
  cover.src = 'berichte/'+(entry.cover || 'plateau')+'.svg'
  cover.loading = 'lazy'
  cover.alt = ''
  const meta = element('p','meta')
  const date = element('time','',day.format(new Date(entry.date)))
  date.dateTime = entry.date
  meta.append(element('span','',t('Folge ','Issue ')+number),date)
  const title = element('h3')
  const link = element('a','title',translate(entry.title))
  link.href = reportFile(entry)
  link.hreflang = entry.language
  const read = element('span','read',t('Lesen','Read')+(en && entry.language==='de'?' (DE)':'')+' →')
  link.append(read)
  title.append(link)
  const summary = element('p','summary',translate(entry.summary))
  const topics = element('p','topics',entry.topics.map(translate).join('  ·  '))
  const save = element('a','save',t('↓ HTML speichern','↓ Save HTML'))
  save.href = link.href
  save.download = 'GIZA-'+number+'.html'
  save.setAttribute('aria-label',save.textContent+' · '+translate(entry.title))
  article.append(cover,meta,title,summary,topics,save)
  li.append(article)
  return li
}

function showArchive(entries) {
  const topics = new Map(entries.flatMap(r=>r.topics))
  for (const pair of [...topics].sort((a,b)=>translate(a).localeCompare(translate(b),document.documentElement.lang))) {
    topic.add(new Option(translate(pair),pair[0]))
  }
  const params = new URLSearchParams(location.search)
  query.value = params.get('q') || ''
  if (topics.has(params.get('topic'))) topic.value = params.get('topic')
  if (params.get('order') === 'asc') order.value = 'asc'
  const list = $('report-list')
  const rows = new Map()
  function highlight() {
    list.querySelector('[aria-current]')?.removeAttribute('aria-current')
    const anchor = /^#folge-\d+$/.test(location.hash) && $(location.hash.slice(1))
    if (anchor) {
      anchor.setAttribute('aria-current','location')
      anchor.scrollIntoView({block:'center'})
    }
    const other = new URL(archiveURL(!en),location.href)
    other.search = location.search
    other.hash = location.hash
    $('language').href = other.href
  }
  window.addEventListener('hashchange',highlight)
  function update(initial=false) {
    const found = entries.filter(r=>matchesReport(r,query.value)
      && (!topic.value || r.topics.some(pair=>pair[0]===topic.value)))
    if (order.value==='asc') found.reverse()
    const batch = document.createDocumentFragment()
    for (const r of found) {
      if (!rows.has(r.number)) rows.set(r.number,row(r))
      batch.append(rows.get(r.number))
    }
    list.replaceChildren(batch)
    $('report-empty').hidden = found.length>0
    const filtered = query.value.trim() || topic.value
    const noun = entries.length===1 ? t('Bericht','report') : t(filtered ? 'Berichten' : 'Berichte','reports')
    $('report-count').textContent = (filtered ? found.length+t(' von ',' of ') : '')+entries.length+' '+noun
    $('report-clear').hidden = !filtered && order.value==='desc'
    const state = new URLSearchParams()
    if (query.value.trim()) state.set('q',query.value.trim())
    if (topic.value) state.set('topic',topic.value)
    if (order.value==='asc') state.set('order','asc')
    const hash = !initial && location.hash.startsWith('#folge-') ? '#berichte' : location.hash
    const suffix = (state.toString() ? '?'+state : '')+hash
    if (location.protocol!=='file:') history.replaceState(null,'',location.pathname+suffix)
    highlight()
  }
  form.hidden = false
  form.addEventListener('submit',e=>e.preventDefault())
  query.addEventListener('input',()=>update())
  for (const select of [topic,order]) select.addEventListener('change',()=>update())
  $('report-clear').onclick = () => { form.reset(); update(); query.focus() }
  update(true)
  if (location.hash==='#berichte') $('berichte').scrollIntoView()
}

getReports().then(showArchive).catch(error=>{
  console.warn(error)
  const link = element('a','',t('Berichte auf GitHub ansehen','View reports on GitHub'))
  link.href = 'https://github.com/AlexanderR1991/GIZA/tree/main/site/berichte'
  $('report-count').replaceChildren(t('Liste nicht verfügbar. ','List unavailable. '),link)
})
