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
  assert.ok(html.includes('../berichte.html#'+reportAnchor(r)))
  assert.doesNotMatch(html,/libfile_|\/mnt\/data\/|\.local\/|data:text\/html;base64|<script\b[^>]*\bsrc=/i)
  assert.ok(matchesReport(r,'Folge '+issue(r.number)))
}
assert.deepEqual(readdirSync(new URL('berichte/',site)).filter(n=>n.endsWith('.html')).sort(),
  entries.map(r=>reportFile(r).split('/')[1]).sort())
assert.equal(issue(103),'103')
for (const en of [false,true]) {
  const url=archiveURL(en)
  assert.ok(read(en?'en.html':'index.html').includes('href="'+url+'"'))
  assert.ok(read(url).includes('src="reports.js"'))
}
const one=entries.find(r=>r.number===1), two=entries.find(r=>r.number===2)
assert.ok(matchesReport(one,'PÉTRIE oriongurtel'))
assert.ok(matchesReport(two,'Hipparcos taurus'))
assert.ok(matchesReport(two,'#02') && !matchesReport(one,'02'))
assert.ok(!matchesReport(one,'Issue 2') && !matchesReport(two,'notfound'))
console.log(entries.length,'reports, files, topics and bilingual search OK')
