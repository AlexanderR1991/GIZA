import assert from 'node:assert/strict'
import { forms } from '../site/plateau-data.js'
import { difference, volume, mirrorPoint } from '../site/plateau.js'
import { geometry, ratios } from '../site/giza-math.js'

const reflected = mirrorPoint()
assert.equal(reflected.separation.toFixed(2),'180.41')
for (const pivot of forms.slice(0,2)) {
  const distance = p => Math.hypot(p.x-pivot.x,p.z-pivot.z)
  assert.ok(Math.abs(distance(forms[2])-distance(reflected))<1e-9)
}

// A section with a 3:4:5 right triangle.
const test = geometry({side:6,height:4})
assert.equal(test.slant,5)
assert.equal(test.mantle,60)
assert.equal(test.area,36)
assert.equal(test.seked,5.25)
assert.ok(Math.abs(test.edge**2 - 34) < 1e-12)
assert.ok(Math.abs(test.angle - 53.130102354) < 1e-8)
assert.deepEqual(forms.map(p => Math.round(volume(p))), [2594817,2222145,241628])

// Reference results in research/plateau/form.md and research/plateau/README.md.
const khufu = geometry(forms[0])
assert.equal(khufu.circle.toFixed(5),'3.14017')
assert.equal(khufu.golden.toFixed(5),'1.61945')
assert.equal(geometry({...forms[0], height:5769*.0254}).circle.toFixed(5),'3.14398')
assert.equal(geometry({...forms[0], height:5783*.0254}).golden.toFixed(5),'1.62066')
for (const [i,j,expected] of [[0,1,'0.084'],[0,2,'-39.696'],[1,2,'-39.747']]) {
  const ratio = ratios(i,j)
  assert.deepEqual(ratios(j,i),ratio)
  assert.equal(ratio.delta.toFixed(3),expected)
  if (i===0) assert.equal(ratio.delta,difference(j))
}
console.log('Giza geometry, slope sensitivity and planetary ratios OK')
