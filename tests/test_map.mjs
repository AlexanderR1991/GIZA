import './test_giza_reports.mjs'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {local,measure,project,unproject,onPlateau,three} from '../site/giza-geo.js'
const {places,sources}=JSON.parse(readFileSync(new URL('../site/giza-knowledge.json',import.meta.url)))
const lookup=new Map(places.map(p=>[p.id,p]))
assert.equal(lookup.size,places.length)
function bilingual(a) { assert.ok(Array.isArray(a)&&a.length===2&&a.every(v=>typeof v==='string'&&v.trim())) }
for(const p of places) {
  assert.match(p.id,/^[a-z0-9-]+$/)
  assert.ok(p.lat>20&&p.lat<33&&p.lon>24&&p.lon<37)
  bilingual(p.name)
  bilingual(p.intro)
  assert.ok(sources[p.source]&&p.facts.length>0)
  assert.equal(new Set(p.related).size,p.related.length)
  for(const id of p.related) assert.ok(lookup.get(id)?.related.includes(p.id)&&p.id!==id,id)
  for(const f of p.facts) {
    bilingual(f.title);bilingual(f.text)
    assert.ok(['record','math','idea'].includes(f.kind)&&sources[f.source])
  }
  for(const flag of [false,true]) {
    const point=unproject(project(p,flag),flag)
    assert.ok(Math.hypot(p.lat-point.lat,p.lon-point.lon)<.000003)
  }
}
for(const s of Object.values(sources)) {
  assert.ok(s.name.trim())
  assert.equal(new URL(s.url).protocol,'https:')
}
const [a,b,c]=three.map(id=>lookup.get(id))
assert.ok([a,b,c].every(onPlateau))
assert.deepEqual(local(a),[0,0])
assert.equal(measure(a,b).distance.toFixed(2),'486.88')
assert.equal(measure(b,c).distance.toFixed(2),'453.98')
assert.equal(measure(a,b).bearing.toFixed(2),'223.30')
assert.equal(measure(a,a).bearing,null)
assert.equal(measure(b,a).bearing.toFixed(2),'43.30')
assert.equal(measure(a,lookup.get('sphinx')).exact,false)
const delta=measure(lookup.get('rosetta'),lookup.get('damietta'))
assert.ok(delta.distance>135000 && delta.distance<143000)
console.log(places.length,'places,',places.reduce((n,p)=>n+p.facts.length,0),'entries,',Object.keys(sources).length,'sources, coordinates and distances OK')
