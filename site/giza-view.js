import {forms} from './plateau-data.js'
import {three,photo,project,unproject,onPlateau,measure,egyptBase} from './giza-geo.js'

export function mapView(places,en,clicked,chooseCluster) {
  const $=id=>document.getElementById(id)
  const t=(de,eng)=>en?eng:de
  const name=p=>p.name[+en]
  const surface=$('surface'), canvas=$('lines'), ctx=canvas.getContext('2d')
  const byId=new Map(places.map(p=>[p.id,p]))
  const pyramids=three.map(id=>byId.get(id))
  const clamp=(n,min,max)=>Math.max(min,Math.min(max,n))
  let w=1,h=1,s=1,cx=0,cy=0,base=1,egypt=false,focus=places[0],pair=null,scheduled=false
  const screen=([x,y])=>[w/2+(x-cx)*s,h/2+(y-cy)*s]
  const world=([x,y])=>[cx+(x-w/2)/s,cy+(y-h/2)/s]
  const point=p=>screen(project(p,egypt))
  const refresh=()=>{
    if(!scheduled) requestAnimationFrame(draw)
    scheduled=true
  }
  function home() {
    base=egypt ? Math.min(w/550,h/(h<500?1270:1120)) : Math.min((w-(w<600?94:140))/1187,h/(h<395?1220:1140))
    s=base
    // Keep Heit el-Ghurab clear of the zoom controls on narrow screens.
    cx=egypt?30:Math.max(-80,614-(w/2-(w<600?62:86))/s)
    cy=egypt?(h<500?-34:10):395
    refresh()
  }
  function region(flag) {
    egypt=flag
    $('egypt').setAttribute('aria-pressed',String(egypt))
    $('plateau').setAttribute('aria-pressed',String(!egypt))
    for(const id of ['sat','geometry','grid']) $(id).parentNode.hidden=egypt
    $('credit').textContent=egypt?t('Natural Earth · Nil heute · Übersicht','Natural Earth · Present-day Nile · Overview'):'Pléiades · © CNES / Airbus DS · Sentinel Hub'
    home()
  }
  function zoom(factor,anchor=[w/2,h/2]) {
    const [x,y]=world(anchor)
    s=clamp(s*factor,base,egypt?95:4.5)
    cx=x-(anchor[0]-w/2)/s
    cy=y-(anchor[1]-h/2)/s
    if(s===base) home()
    refresh()
  }
  function fit(group) {
    if(group.every(onPlateau) && egypt) {region(false);return}
    const coords=group.map(p=>project(p,egypt))
    const [x,y]=[0,1].map(i=>coords.map(pt=>pt[i]))
    const minX=Math.min(...x), maxX=Math.max(...x), minY=Math.min(...y), maxY=Math.max(...y)
    cx=(minX+maxX)/2
    cy=(minY+maxY)/2
    s=clamp(Math.min(w*.62/(maxX-minX||1),h*.6/(maxY-minY||1)),base,egypt?95:2)
    refresh()
  }
  function activate(place,fromList) {
    focus=place
    if(fromList && onPlateau(place)===egypt) region(!egypt)
    const [x,y]=point(place)
    if(fromList && (x<27||y<48||x>w-60||y>h-55||egypt)) {
      ;[cx,cy]=project(place,egypt)
      if(egypt) s=Math.max(s,12)
    }
    refresh()
  }
  function survey(points,refit=false) {
    pair=points
    surface.classList.toggle('measuring',!!pair)
    if(pair && pair.some(p=>!onPlateau(p)) && !egypt) region(true)
    if(refit && pair?.length===2) fit(pair)
    $('hint').hidden=!pair || pair.length===2
    if(pair) $('hint').textContent=pair.length?t('Ziel auf der Karte wählen','Select end point on map'):t('Start auf der Karte wählen','Select start point on map')
    refresh()
  }
  function line(a,b,color,width=1,dash=[]) {
    ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b)
    ctx.setLineDash(dash);ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke()
    ctx.setLineDash([])
  }
  const occupied=[]
  function dimension(a,b,label,colour) {
    line(a,b,'#08151cc7',4)
    line(a,b,colour,1.8)
    const x=(a[0]+b[0])/2,y=(a[1]+b[1])/2
    ctx.font=(w<600?'10':'12')+'px monospace'
    const half=ctx.measureText(label).width/2+7
    if(Math.hypot(a[0]-b[0],a[1]-b[1])<2*half+22) return
    occupied.push([x-half,y-12,x+half,y+12])
    ctx.fillStyle='#061116ed'
    ctx.beginPath();ctx.roundRect(x-half,y-11,half*2,22,4);ctx.fill()
    ctx.textAlign='center';ctx.textBaseline='middle'
    ctx.fillStyle=colour;ctx.fillText(label,x,y+.5)
  }
  function draw() {
    scheduled=false
    cx=clamp(cx,egypt?-500:photo.x,egypt?520:photo.x+photo.w)
    cy=clamp(cy,egypt?-475:photo.y,egypt?570:photo.y+photo.h)
    $('in').disabled=s>=(egypt?95:4.5)
    $('out').disabled=s<=base
    const px=w<530?62:105
    const unit=10**Math.floor(Math.log10(px/s))
    const size=[1,2,5,10].map(v=>v*unit).reduce((a,b)=>Math.abs(a*s-px)<Math.abs(b*s-px)?a:b)
    $('scale').textContent=(+size.toPrecision(3)).toLocaleString(en?'en':'de')+(egypt?' km':' m')
    $('scale').style.width=size*s+'px'
    const pic=$('photo')
    pic.hidden=egypt||!$('sat').checked
    const [x,y]=screen([photo.x,photo.y])
    pic.style.transform='translate('+x+'px,'+y+'px) scale('+s/1.01+')'
    ctx.clearRect(0,0,w,h)
    occupied.length=0
    if(egypt) egyptBase(ctx,screen,s,w,h,en)
    if(!egypt && $('grid').checked) {
      for(let i=-1100;i<=1100;i+=100) {
        line(screen([i,-1100]),screen([i,1100]),'#d5faff4a')
        line(screen([-1100,i]),screen([1100,i]),'#d5faff4a')
      }
    }
    if(!egypt && $('geometry').checked) {
      for(const [i,p] of pyramids.entries()) {
        const [u,v]=point(p), shape=forms[i], d=shape.side*s
        ctx.save();ctx.translate(u,v);ctx.rotate(-shape.rotation)
        ctx.strokeStyle='#ffefc3';ctx.lineWidth=1.2
        ctx.shadowColor='black';ctx.shadowBlur=3
        ctx.strokeRect(-d/2,-d/2,d,d)
        for(const k of [-1,1]) line([-d/2,k*d/2],[d/2,-k*d/2],'#fff4d882',1,[4,3])
        ctx.restore()
      }
      if(!pair) for(const [a,b] of [[0,1],[1,2]]) {
        const d=measure(pyramids[a],pyramids[b]).distance
        dimension(point(pyramids[a]),point(pyramids[b]),d.toFixed(2).replace('.',en?'.':',')+' m','#ffe3aa')
      }
    }
    if($('links').checked && (egypt||onPlateau(focus))) {
      for(const id of focus.related) {
        const p=byId.get(id)
        if(egypt||onPlateau(p)) line(point(focus),point(p),'#87ffed',1.8,[5,6])
      }
    }
    if(pair?.length===2) {
      const m=measure(...pair)
      const km=m.distance>=1000
      const d=(m.distance/(km?1000:1)).toFixed(km?1:m.exact?2:0).replace('.',en?'.':',')
      dimension(...pair.map(point),d+(km?' km':' m'),'#95fff4')
    }
    if(pair) for(const p of pair) {
      ctx.beginPath();ctx.arc(...point(p),14,0,Math.PI*2);ctx.strokeStyle='#8affeb';ctx.lineWidth=3;ctx.stroke()
    }
    drawPins()
  }
  // Lay out actual buttons for keyboard users. Keep the principal landmarks apart.
  const markers=new Map()
  function drawPins() {
    const groups=[]
    for(const p of places) {
      if(!egypt&&!onPlateau(p)) continue
      const [x,y]=point(p)
      if(x<-25||y<-25||x>w+25||y>h+25) continue
      const near=egypt && groups.find(g=>Math.hypot(g.x-x,g.y-y)<37)
      if(near) near.list.push(p)
      else groups.push({x,y,list:[p]})
    }
    const shown=new Set()
    const margin=pair && pair.length<2?44:7
    occupied.push([0,0,w,margin],[w-68,0,w,93],[w-64,h-178,w,h],[0,h-34,245,h])
    for(const g of groups) {
      const current=g.list.includes(focus)
      const p=current?focus:g.list[0]
      const cluster=g.list.length>1
      if(current) [g.x,g.y]=point(p)
      const {x,y}=g
      const key=g.list.map(o=>o.id).join('-')
      shown.add(key)
      let el=markers.get(key)
      if(!el) {
        el=document.createElement('button')
        el.append(document.createTextNode(''),document.createElement('span'))
        el.dataset.place=key
        el.onclick=()=>{
          if(dragged) return
          if(!cluster) clicked(p)
          else if(g.list.every(onPlateau)) showPlateau()
          else if(s>=94) chooseCluster(g.list)
          else fit(g.list)
        }
        markers.set(key,el)
        $('pins').append(el)
      }
      const major=three.includes(p.id)||cluster
      const caption=cluster?(g.list.every(onPlateau)?t('Gizeh','Giza'):g.list.some(a=>onPlateau(a))?t('Region Kairo','Cairo region'):name(p)+' +'):name(p)
      el.setAttribute('aria-label',cluster?caption+' · '+g.list.length+' '+t('Orte','places'):name(p))
      el.setAttribute('aria-pressed',String(current))
      el.className='pin'+(major?' major':'')+(cluster?' cluster':current?' selected':'')
      el.firstChild.nodeValue=cluster?String(g.list.length):''
      el.style.cssText='left:'+x+'px;top:'+y+'px;z-index:'+(current?3:major?2:1)
      const label=el.lastChild
      label.textContent=caption
      g.label=label
      g.rank=current?4:major?3:p.id==='sphinx'?2:1
      g.placement=p.id
      occupied.push([x-15,y-15,x+15,y+15])
    }
    for(const [key,el] of markers) if(!shown.has(key)) {
      el.remove()
      markers.delete(key)
    }
    for(const {x,y,label,rank,placement} of groups.sort((a,b)=>b.rank-a.rank)) {
      const a=label.offsetWidth,b=label.offsetHeight
      const left=[-a-23,-b/2], right=[23,-b/2], up=[-a/2,-b-23], down=[-a/2,23]
      const opts=placement==='khafre'||placement==='rosetta'?[left,right,up,down]:
        placement==='sphinx'?[up,right,left,down]:[right,left,up,down]
      const fit=opts.find(([u,v])=>x+u>5&&x+u+a<w-6&&y+v>3&&y+v+b<h-3&&
        !occupied.some(([l,t,r,d])=>x+u+a+3>l&&x+u<r+3&&y+v+b+3>t&&y+v<d+3))
      const [u,v]=fit||(x>w*.55?left:right)
      const visible=$('labels').checked && !!fit && (egypt||rank>1||w>610||s>base*1.25)
      label.style.cssText='left:'+(17+u)+'px;top:'+(17+v)+'px;visibility:'+(visible?'visible':'hidden')
      if(visible) occupied.push([x+u,y+v,x+u+a,y+v+b])
    }
  }
  $('in').onclick=()=>zoom(1.55)
  $('out').onclick=()=>zoom(1/1.55)
  $('reset').onclick=home
  function showPlateau() {
    region(false)
    if(pair?.some(p=>!onPlateau(p))) clicked(null)
    if(!pair && !onPlateau(focus)) clicked(pyramids[0])
  }
  $('plateau').onclick=showPlateau
  $('egypt').onclick=()=>region(true)
  $('choices').onchange=refresh
  const layers=open=>{
    $('layers').setAttribute('aria-expanded',String(open))
    $('choices').hidden=!open
  }
  $('layers').onclick=()=>layers($('choices').hidden)
  document.addEventListener('pointerdown',e=>{if(!e.target.closest('.options')) layers(false)})
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape' && !$('choices').hidden) {
      e.preventDefault()
      layers(false)
      $('layers').focus()
    }
  })
  surface.onkeydown=e=>{
    dragged=false
    if(e.key==='Home') home()
    else if(e.key==='+'||e.key==='=') zoom(1.5)
    else if(e.key==='-') zoom(1/1.5)
    else if(e.key==='ArrowRight') cx+=60/s
    else if(e.key==='ArrowLeft') cx-=60/s
    else if(e.key==='ArrowUp') cy-=60/s
    else if(e.key==='ArrowDown') cy+=60/s
    else return
    e.preventDefault()
    refresh()
  }
  const position=e=>{
    const rect=surface.getBoundingClientRect()
    return [e.clientX-rect.left,e.clientY-rect.top]
  }
  surface.addEventListener('wheel',e=>{
    if(!e.ctrlKey && !$('atlas').classList.contains('expanded')) return
    e.preventDefault()
    zoom(Math.exp(clamp(-e.deltaY*.0025,-.5,.5)),position(e))
  },{passive:false})
  const touches=new Map()
  let dragged=false,start
  surface.onpointerdown=e=>{
    if(e.button!==0) return
    if(!touches.size) {dragged=false;start=position(e)}
    touches.set(e.pointerId,position(e))
    if(!e.target.closest('.pin')) surface.setPointerCapture(e.pointerId)
    if(touches.size>1) dragged=true
  }
  surface.onpointermove=e=>{
    if(!touches.has(e.pointerId)) return
    const old=touches.get(e.pointerId),pos=position(e)
    touches.set(e.pointerId,pos)
    if(Math.hypot(pos[0]-start[0],pos[1]-start[1])>5) dragged=true
    if(!dragged) return
    if(touches.size===2) {
      const target=[...touches.values()].find(p=>p!==pos)
      const span=p=>Math.max(1,Math.hypot(p[0]-target[0],p[1]-target[1]))
      zoom(span(pos)/span(old),target)
    } else {
      cx-=(pos[0]-old[0])/s;cy-=(pos[1]-old[1])/s
      refresh()
    }
  }
  surface.onpointerup=e=>{
    if(!touches.delete(e.pointerId)) return
    if(!dragged && pair && !e.target.closest('.pin')) {
      const p=unproject(world(position(e)),egypt)
      if(egypt||onPlateau(p)) clicked(p)
    }
  }
  surface.onlostpointercapture=surface.onpointercancel=e=>touches.delete(e.pointerId)
  new ResizeObserver(()=>{
    w=surface.clientWidth;h=surface.clientHeight
    const dpr=Math.min(devicePixelRatio,2)
    canvas.width=w*dpr;canvas.height=h*dpr
    canvas.style.width=w+'px';canvas.style.height=h+'px'
    ctx.setTransform(dpr,0,0,dpr,0,0)
    home()
  }).observe(surface)
  region(false)
  return {activate,survey,region,refresh}
}
