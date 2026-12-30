// North is up. Plateau units are metres, overview units are kilometres.
// The Pléiades photograph is an illustration, never a source of survey coordinates.
import {forms} from './plateau-data.js'
import {deltaRivers} from './nile.js'
export const three = ['khufu','khafre','menkaure']
const rad = Math.PI / 180
export const photo = {x:-1116/1.01, y:-336/1.01, w:2048/1.01, h:1350/1.01}
export function local(p) {
  const shape = forms[three.indexOf(p.id)]
  return shape ? [shape.x, shape.z] : [(p.lon-31.134204)*96506.43, (29.979180-p.lat)*110852.09]
}
export const onPlateau = p => {
  const [x,y] = local(p)
  return x>photo.x && y>photo.y && x<photo.x+photo.w && y<photo.y+photo.h
}
const regional = ([lon,lat]) => [(lon-31.3)*111.195*Math.cos(28*rad),(28-lat)*111.195]
export const project = (p, egypt) => egypt ? regional([p.lon,p.lat]) : local(p)
export const unproject = ([x,y], egypt) => egypt ?
  {lon:31.3+x/(111.195*Math.cos(28*rad)), lat:28-y/111.195} :
  {lon:31.134204+x/96506.43, lat:29.979180-y/110852.09}
export function measure(a,b) {
  const exact = three.includes(a.id) && three.includes(b.id)
  let distance, bearing
  if (onPlateau(a) && onPlateau(b)) {
    const [x,y]=local(a), [u,v]=local(b)
    distance = Math.hypot(u-x,v-y)
    bearing = Math.atan2(u-x,y-v)
  } else {
    // Great-circle distance and initial azimuth on a sphere with mean radius 6371 km.
    const p=a.lat*rad, q=b.lat*rad, l=(b.lon-a.lon)*rad
    const h=Math.sin((p-q)/2)**2 + Math.cos(p)*Math.cos(q)*Math.sin(l/2)**2
    distance=12742000*Math.asin(Math.sqrt(Math.min(1,h)))
    bearing=Math.atan2(Math.sin(l)*Math.cos(q),Math.cos(p)*Math.sin(q)-Math.sin(p)*Math.cos(q)*Math.cos(l))
  }
  return {distance, bearing:distance<.001 ? null : (360+bearing/rad)%360, exact}
}

// Natural Earth, public domain. Regional subset of AlexanderR1991/GIZA
// ecc25fe/data/coast.json with the existing VENUS delta for the two river mouths.
const coasts = [
  [[11,48],[20.12,32.22],[21.64,32.94],[23.09,32.62],[23.29,32.21],[24.88,31.98],[25.23,31.53],[26.77,31.47],[29.07,30.83],[31.08,31.6],[31.89,31.54],[32.14,31.34],[31.77,31.29],[32.6,31.07],[33.9,31.18],[34.48,31.59],[35.98,34.55],[36,48]],
  [[45,12],[41.66,18.01],[40.76,19.76],[39.28,20.97],[39.06,22.59],[38.46,23.71],[37.54,24.29],[37.15,25.29],[35.18,28.03],[34.62,28.06],[34.97,29.56],[34.22,27.76],[33.25,28.57],[32.47,29.93],[32.66,28.93],[33.55,27.9],[35.19,24.48],[35.78,23.94],[35.5,23.78],[35.7,22.95],[36.87,22.02],[37.26,21.11],[37.47,18.82],[38.57,18.07],[39,12]]
].map(a=>a.map(regional))
const streams = deltaRivers.map(a=>a.map(([x,y])=>regional([31.03+x/95.90,30.60-y/110.86])))
const upper=[[30.35,20.65],[31.77,22.44],[32.59,22.86],[32.86,23.35],[32.9,23.66],[32.84,24.89],[32.52,25.61],[32.75,26],[32.66,26.08],[32.12,26.14],[31.09,27.3],[30.85,27.77],[30.8,28.46],[31.17,29.3]].map(regional)
streams.push([...upper,streams[0][0]])
export function egyptBase(ctx,screen,scale,width,height,en) {
  const grad=ctx.createRadialGradient(width*.47,height*.38,10,width*.47,height*.38,Math.hypot(width,height)*.6)
  grad.addColorStop(0,'#4e4235')
  grad.addColorStop(1,'#191e21')
  ctx.fillStyle=grad
  ctx.fillRect(0,0,width,height)
  function lines(paths,color,w,water=false) {
    ctx.beginPath()
    for(const pts of paths) {
      ctx.moveTo(...screen(pts[0]))
      for(const p of pts.slice(1)) ctx.lineTo(...screen(p))
      if(water) ctx.closePath()
    }
    if(water) { ctx.fillStyle='#0a2634'; ctx.fill() }
    ctx.lineWidth=w
    ctx.strokeStyle=color
    ctx.stroke()
  }
  lines(coasts,'#70909c',1,true)
  const grid=[]
  const step = scale>7?.1:scale>2?.5:1
  for(let lon=17;lon<47;lon+=step) grid.push([[lon,16],[lon,38]].map(regional))
  for(let lat=16;lat<38;lat+=step) grid.push([[17,lat],[47,lat]].map(regional))
  lines(grid,'#eee8c11a',.8)
  for(const [w,color] of [[22,'#60a49b16'],[10,'#66c7b124'],[3.5,'#279da7'],[1.2,'#acede7']]) lines(streams,color,w)
  ctx.textAlign='center'
  ctx.font='italic 16px Georgia'
  ctx.fillStyle='#dad7c187'
  for(const [de,eng,lon,lat] of [['Westliche Wüste','Western Desert',28.3,27.9],['Östliche Wüste','Eastern Desert',33.7,27.1],['Mittelmeer','Mediterranean',29.5,32.2],['Sinai','Sinai',33.75,29.8]]) {
    const [x,y]=screen(regional([lon,lat]))
    if(x>65&&x<width-65&&y>65&&y<height-35) ctx.fillText(en?eng:de,x,y)
  }
}
