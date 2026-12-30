import assert from 'node:assert/strict'
import {readFileSync,readdirSync} from 'node:fs'
import {issue,archiveURL,matchesReport,reportFile,reportAnchor} from '../site/report-index.js'

const site = new URL('../site/',import.meta.url)
const read = file => readFileSync(new URL(file,site),'utf8')
const entries = JSON.parse(read('berichte.json'))
const topics = new Map()
const languages = pair => assert.ok(Array.isArray(pair) && pair.length===2 &&
  pair.every(value=>typeof value==='string' && value.trim()))
assert.equal(new Set(entries.map(r=>r.number)).size,entries.length)
for (const r of entries) {
  assert.ok(Number.isSafeInteger(r.number) && r.number>0)
  assert.equal(new Date(r.date).toISOString().slice(0,10),r.date)
  languages(r.title)
  languages(r.summary)
  assert.ok(r.topics.length>0)
  for (const pair of r.topics) {
    languages(pair)
    if (topics.has(pair[0])) assert.equal(topics.get(pair[0]),pair[1])
    topics.set(...pair)
  }
  if (r.keywords) assert.ok(r.keywords.every(s=>typeof s==='string' && s.trim()))
  const cover = r.cover || 'plateau'
  assert.match(cover,/^[a-z0-9-]+$/)
  assert.match(read('berichte/'+cover+'.svg'),/^<svg/)
  const html = read(reportFile(r))
  assert.ok(html.includes('lang="'+r.language+'"'))
  assert.ok(html.includes('../index.html#'+reportAnchor(r)))
  assert.doesNotMatch(html,/libfile_|\/mnt\/data\/|\.local\/|data:text\/html;base64|<script\b[^>]*\bsrc=/i)
  assert.ok(matchesReport(r,'Folge '+issue(r.number)))
}
assert.deepEqual(readdirSync(new URL('berichte/',site)).filter(n=>n.endsWith('.html')).sort(),
  entries.map(r=>reportFile(r).split('/')[1]).sort())
assert.equal(issue(103),'103')
assert.ok(matchesReport({...entries[0],number:1001},'Folge 1001'))
for (const en of [false,true]) {
  const page=read(en?'en.html':'index.html')
  const legacy=read(en?'reports.html':'berichte.html')
  const ids=[...page.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1])
  assert.equal(new Set(ids).size,ids.length)
  assert.ok(page.includes('src="reports.js"') && page.includes('src="giza-map.js"'))
  assert.ok(page.indexOf('id="atlas"') < page.indexOf('id="berichte"'))
  assert.ok(ids.includes('report-list') && ids.includes('map'))
  const tools=page.split('id="tools"')[1].split('class="stage"')[0]
  assert.equal(tools.match(/<a\s/gi)?.length,1)
  assert.ok(tools.includes('<a class="vera-project" href="https://alexanderr1991.github.io/Vera/'+(en?'en':'de')+'/"'))
  assert.ok(legacy.includes('href="'+archiveURL(en)+'"'))
  assert.ok(legacy.includes('location.search') && legacy.includes('location.hash'))
}
const one=entries.find(r=>r.number===1), two=entries.find(r=>r.number===2)
assert.ok(matchesReport(one,'PÉTRIE oriongurtel'))
assert.ok(matchesReport(two,'Hipparcos taurus'))
assert.ok(matchesReport(two,'#02') && !matchesReport(one,'02'))
assert.ok(!matchesReport(one,'Issue 2') && !matchesReport(two,'notfound'))
console.log(entries.length,'reports, files, topics and bilingual search OK')

// Re-run the offline report directly. Keep the plate readings independent of Smyth.
const three=entries.find(r=>r.number===3)
assert.ok(matchesReport(three,"Königskammer Vermessung"))
assert.ok(matchesReport(three,"south wall ceiling"))
const report=read(reportFile(three))
const input=JSON.parse(report.match(/<script id="data" type="application\/json">([\s\S]*?)<\/script>/)[1])
const math=report.match(/<script id="math">([\s\S]*?)<\/script>/)[1]
const {study}=await import('data:text/javascript;charset=utf-8,'+encodeURIComponent(math+'\nexport {study}'))
const model=study(input)
const close=(v,w)=>assert.ok(Math.abs(v-w)<1e-7,`${v} differs from ${w}`)
close(model.deviation('south',.5),21.59)
close(model.deviation('north',.5),7.62)
close(model.deviation('north',.3125),0)
for(const pos of [0,.5,1]) assert.ok(model.deviation('south',pos)>=10.16-1e-8)
close(model.rise('north'),110*412.59*25.4/(1087*50))
close(model.rise('south'),58.5*412.53*25.4/(1117*50))
close(model.change(1,'flat'),model.rise('south'))
for(const mode of ['flat','level','extend']){
  close(model.change(0,mode),0)
  for(const t of model.positions) assert.ok(Number.isFinite(model.change(t,mode)))
}
close(model.change(1,'level'),19.70368975)
close(model.change(.5,'extend'),-19.84514572)
close(model.change(.58,'extend'),-10.05970429)
close(model.change(1,'extend'),21.96268608)
const shifted=structuredClone(input)
shifted.smyth_in_W_mid_E.south[1]+=1
for(const t of [0,.5,.58,1]) close(study(shifted).change(t,'extend'),model.change(t,'extend'))
console.log('King’s Chamber · height interpolation, plate scale and floor controls OK')
