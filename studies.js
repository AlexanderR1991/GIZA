import { forms } from "./plateau-data.js";
import "./giza-scale.js";

const byId = id => document.getElementById(id);
const lang = document.documentElement.lang;
const t = (de,en) => lang === "de" ? de : en;
const fmt = (n,digits) => n.toLocaleString(lang,{minimumFractionDigits:digits,maximumFractionDigits:digits});

function sync() {
  document.querySelector(".lang").hash = location.hash;
  const target=byId(location.hash.slice(1));
  if (target?.matches("details")) target.open = true;
}
addEventListener("hashchange",sync);
sync();

// The local plane uses +x east and +z south. A left turn increases this angle,
// which is measured eastward from the south axis. Keep the second length fixed.
const [a,b,c] = forms;
const segment = (p,q) => ({
  length:Math.hypot(q.x-p.x,q.z-p.z),
  angle:Math.atan2(q.x-p.x,q.z-p.z)
});
const ab=segment(a,b), bc=segment(b,c);
const turn = byId("turn");
const known = +(180*(bc.angle-ab.angle)/Math.PI).toFixed(2);
const presets = {straight:0,actual:known,mirror:-known};
for (const [id,line,base] of [["ab",ab,a],["bc",bc,b]]) {
  byId(id).textContent=fmt(line.length,2)+" m ÷ "+fmt(base.side,2)+" m ≈ "+fmt(line.length/base.side,4);
}
byId("footprints").innerHTML=forms.map(({x,z,side,rotation})=>{
  const r=side/2;
  return `<g transform="translate(${x} ${z}) rotate(${-rotation*180/Math.PI})" fill="var(--aqua)" stroke="var(--aqua)">
    <rect x="${-r}" y="${-r}" width="${side}" height="${side}" fill-opacity=".09" stroke-width="4"/>
    <path d="M${-r} ${-r} L${r} ${r} M${-r} ${r} L${r} ${-r}" stroke-width="3"/>
    <circle r="8"/></g>`;
}).join("");
const guess = byId("guess");
const rect=guess.querySelector("rect");
for(const name of ["x","y"]) rect.setAttribute(name,-c.side/2);
for(const name of ["width","height"]) rect.setAttribute(name,c.side);

function draw() {
  const change=turn.valueAsNumber;
  const heading=ab.angle + change*Math.PI/180;
  const x=b.x + bc.length*Math.sin(heading), z=b.z + bc.length*Math.cos(heading);
  const miss=Math.hypot(x-c.x,z-c.z);
  guess.setAttribute("transform",`translate(${x} ${z}) rotate(${-c.rotation*180/Math.PI})`);
  byId("walk").setAttribute("d",`M${a.x} ${a.z} L${b.x} ${b.z} L${x} ${z}`);
  byId("gap").setAttribute("d",`M${x} ${z} L${c.x} ${c.z}`);
  const direction=change>0?t(" links"," left"):change<0?t(" rechts"," right"):"";
  byId("angle").value=fmt(Math.abs(change),2)+"°"+direction;
  byId("miss").value=miss<.1?"< "+fmt(.1,1)+" m":fmt(miss,1)+" m";
  turn.setAttribute("aria-valuetext",byId("angle").value);
  for (const [id,angle] of Object.entries(presets))
    byId(id).setAttribute("aria-pressed",String(change===angle));
}
turn.oninput=draw;
for(const [id,angle] of Object.entries(presets)){
  byId(id).onclick=()=>{turn.value=angle;draw()};
}
draw();

const ratio = byId("ratio");
function decode() {
  const width = ratio.valueAsNumber;
  const shape = width === 100 ? t("Kreis","Circle") : t("Ellipse","Ellipse");
  byId("receive").setAttribute("rx",34*width/100);
  byId("decoded").value = width+"% · "+shape;
}
ratio.oninput = decode;
decode();

const plates = {
  edfu:[t("Horustempel · Edfu","Temple of Horus · Edfu"),
    t("Vom Tor unten führt eine gerade Achse durch den Hof bis zum Heiligtum. Die Punkte stehen für Säulen.",
      "A central axis leads from the gate at the bottom through the court to the sanctuary. Dots mark columns.")+
    " E. A. Wallis Budge · The Nile, 1893 · Internet Archive Book Images"],
  tl072:["ST TL072 · ZeptoBars",
    t("Die beiden Hälften liegen fast spiegelbildlich nebeneinander. Der Chip enthält zwei Operationsverstärker.",
      "The two halves are almost mirror images. This chip contains two operational amplifiers.")+
    " © ZeptoBars · CC BY 3.0"],
  dendera:[t("Tempelbezirk · Dendera","Temple complex · Dendera"),
    t("Das Licht zeichnet die Umrisse der Säulen vor dem dunklen Innenraum nach.",
      "The columns stand out against the dark interior.")+" © LBM1948 · 1999 · CC BY-SA 4.0"],
  uln2003:["ULN2003 · ZeptoBars",
    t("Was wie eine Säulenreihe aussieht, sind sieben nebeneinanderliegende Schaltstufen.",
      "What looks like a colonnade is a row of seven switching stages.")+" © Zeptobars.ru · CC BY 3.0"]
};
const box=byId("lightbox"), picture=byId("picture"), reframe=byId("reframe");
function zoom(active){
  picture.classList.toggle("zoom",active);
  picture.scrollTop=picture.scrollLeft=0;
  reframe.textContent=active?t("Einpassen","Fit"):t("Vergrößern","Enlarge");
}
for (const link of document.querySelectorAll("a[data-plate]")){
  link.addEventListener("click",event=>{
    if(event.ctrlKey || event.metaKey || event.altKey || event.shiftKey || !box.showModal) return;
    event.preventDefault();
    const [title,note]=plates[link.dataset.plate];
    byId("picture-title").textContent=title;
    byId("picture-note").textContent=note;
    byId("original").href=link.href;
    const image=link.querySelector("img").cloneNode();
    image.loading="eager";
    picture.replaceChildren(image);
    zoom(false);
    box.showModal();
  });
}
reframe.onclick=()=>zoom(!picture.classList.contains("zoom"));
box.onclose=()=>picture.replaceChildren();
