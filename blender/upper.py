"""GIZA 06. Add the upper chambers to GIZA 05. No hidden geometry and no autorun."""
from pathlib import Path
from math import cos, radians, sin, tau
import sys
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from giza import upper
from giza.model import encode, load
from blender.drawing import camera, dot, ink, label, layer, line, obj, view

scenes=sorted(bpy.data.scenes,key=lambda s:s.name)
assert len(scenes)==21
assembly=scenes[14]
d=load(upper.BOOK)
r=upper.report()
g=d["mlc"]["f8"]
O=Vector(r["origin_m"])
X,Y,Z=[Vector(a) for a in ((1,0,0),(0,1,0),(0,0,1))]


def page(name,frame):
    s=view(name,r["source_sha256"],frame)
    s.world.color=(.004,.009,.014)
    s.cycles.samples=14
    return s


def colour(title,base):
    return ink(title,base,"Kammern")


ivory=colour("Elfenbein",(.91,.9,.82))
gold=colour("Messing",(1,.62,.28))
cyan=colour("Zeichnung",(.18,.79,.78))
rose=colour("Grenze",(1,.29,.135))
mute=colour("Bezug",(.345,.48,.53))
dim=colour("Raster",(.05,.101,.125))
slate=colour("Kante",(.103,.222,.252))
dark=colour("Fuge",(.009,.014,.017))


def mineral(name,base):
    """Illustrative grain in object space. No surface displacement."""
    mat=colour(name,base)
    nodes=mat.node_tree.nodes
    links=mat.node_tree.links
    source=nodes.new("ShaderNodeTexCoord")
    tex=nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value=24
    tex.inputs["Detail"].default_value=6
    tex.inputs["Roughness"].default_value=.79
    links.new(source.outputs["Object"],tex.inputs["Vector"])
    ramp=nodes.new("ShaderNodeValToRGB")
    for knot,power,t in zip(ramp.color_ramp.elements,(.25,1.35),(.29,.72)):
        knot.position=t
        knot.color=(*(c*power for c in base),1)
    links.new(tex.outputs["Fac"],ramp.inputs[0])
    links.new(ramp.outputs[0],next(n for n in nodes if n.type=="EMISSION").inputs[0])
    return mat


limestone=[mineral("Feld "+str(i),tuple(c*a for c in (.57,.46,.32))) for i,a in enumerate((.76,1,.87))]
amber=mineral("Prüfstein",(.94,.395,.115))
turquoise=mineral("Böschung",(.095,.63,.604))
base=[mineral("Kammer "+str(i),tuple(c*a for c in (.128,.203,.236))) for i,a in enumerate((.78,.96,1.09,1.21))]


def face(col,name,vs,mat):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vs,[],[tuple(range(len(vs)))])
    mesh.update()
    ob=obj(col,name,mesh,mat)
    ob["Befundfreigabe"]=False
    ob["Tiefe bekannt"]=False
    return ob


def card(cam,text,x,y,h=.016,mat=ivory,align="LEFT"):
    return label(cam,text,x,y,h,mat,align)


def stroke(cam,points,mat=dim,width=.00042):
    a=cam.data.ortho_scale
    rule=line(cam.users_collection[0],"Satzlinie",[(x,y,0) for x,y in points],mat,width)
    rule.parent=cam
    rule.scale=(a,)*3
    rule.location.z=-.22*a
    return rule


def header(cam,title,code):
    card(cam,"G I Z A      /      06      +      C H E O P S",-.453,.27,.0135,gold)
    card(cam,title,.453,.27,.0135,mute,"RIGHT")
    stroke(cam,[(-.453,.246),(.453,.246)])
    stroke(cam,[(-.453,-.242),(.453,-.242)])
    card(cam,"INSIDE THE GREAT PYRAMID    /    2024",-.453,-.272,.0125,mute)
    card(cam,code,.453,-.272,.013,gold,"RIGHT")


def path(col,name,pts,mat,radius=.011,closed=False):
    v=[Vector(p) for p in pts]
    return line(col,name,v+v[:int(closed)],mat,radius)


tower=page("22 · Über der Königskammer","Khufu-P25 · KC-Mitte angenommen")
angles=page("23 · Zwei Abschrägungen","Lokale Profiltafeln · gemeinsamer Maßstab")
wall=page("24 · Die Ostwand","Khufu-P25 · angenäherte Ostwand C5")
fields=layer("22a · Ostwand Campbell",assembly,tower,wall)
others=layer("22b · C1 bis C4",assembly,tower)
cuts=layer("22c · Stirnschnitte",assembly,tower)
marks=layer("22d · Messstrecken Petrie",assembly,tower)
inkwork=layer("22e · Orientierung",tower)
basework=layer("22f · Königskammer",tower)
study=layer("23 · Freigestellte Profile",angles)
detail=layer("24 · Detailhilfen",wall)
pivot=obj(tower.collection,"Achse der Kamera",None)
pivot.location=O+10.55*Z


def register(ob,tag,source):
    ob["ID oben"]=tag
    ob["Quelle"]=source
    ob["Lage bestätigt"]=False
    ob["Einordnung"]="Grafische Lage relativ zur Königskammer. Kein Passpunkt."
    ob["Befundfreigabe"]=False


for tag,vertices in r["faces"].items():
    cap=tag.endswith("C5")
    group=fields if cap else others
    pigment=amber if tag in g["closure_candidates"] else limestone[int(tag[:2])%3] if cap else turquoise
    ob=face(group,"Oben · "+tag,vertices,pigment)
    ob.location=O
    register(ob,tag,"MLC26 Abb. 3, 2 und 8" if tag=="1-C2" else "MLC26 Abb. 8 und 9")
    ob["Ausschnitt"]=tag in ("40-C5","41-C5","42-C5","43-C5")
    ob["Verschluss vermutet"]=tag in g["closure_candidates"]
    path(group,"Stirn · "+tag,vertices,dark,.009 if cap else .014,True).location=O

# 1-C3 has no verified radius at the eastern end.
ob=path(others,"Oben · 1-C3",r["open_edge"],cyan,.037)
ob.location=O
register(ob,"1-C3","MLC26 Abb. 2, 4 und 8. Unterkante auf Länge der Oberkante begrenzt.")
for key,pair in r["sections"].items():
    for ix,pts in enumerate(pair):
        ob=path(cuts,"Schnitt · "+key+(" oben" if ix==0 else " unten"),pts,cyan if ix==0 else mute,.021)
        ob.location=O
        ob["Quelle"]="MLC26 Abb. 8 · angenäherte X-Position nach Vyse S. 112"
        ob["Lage bestätigt"]=False
    for end in (0,-1):
        path(inkwork,"Seitenmaß",[O+Vector(s[end]) for s in pair],slate,.012)

for key,pair in r["guides"].items():
    a,b=[O+Vector(v) for v in pair]
    path(inkwork,"Hilfskante "+key,[a,b],slate,.012)
    for pt in (a,b):
        dot(inkwork,"Knoten · "+key,pt,cyan,.053)
    if key.startswith("C5"):
        continue
    for pt in (a,b):
        path(inkwork,"Überstand",[pt-.16*Z,pt+.16*Z],slate,.013)
path(inkwork,"First · Orientierung",[O+Vector(r["sections"]["C5"+k][0][1]) for k in "EW"],slate,.018)

for key,row in r["rulers"].items():
    pair=r["guides"][key]
    # The ruler is below the section for legibility. The actual Z of each line is unknown.
    origin=O+Vector((0,sum(v[1] for v in pair)/2,sum(v[2] for v in pair)/2-.56))
    path(marks,"Stationierung "+key,[origin+x*X for x in row["extent"]],slate,.012)
    for field,tone,code in (("lines_x_m",ivory,"M"),("joints_x_m",rose,"F")):
        for i,x in enumerate(row[field],1):
            pt=origin+x*X
            tick=path(marks,"P83 · "+key+code+str(i),[pt-.19*Z,pt+.19*Z],tone,.026)
            tick["Höhe bekannt"]=False
            tick["Bezug"]="Petrie §63 · z nur für die Anzeige"
            tick["Abstand vom Reihenanfang (m)"]=abs(x-row["extent"][0])

# Use the actual 42 front polygons of the earlier study, transformed once.
bpy.context.window.scene=assembly
graph=bpy.context.evaluated_depsgraph_get()
walls=sorted([o for o in assembly.objects if o.name.startswith("W · Front ")],key=lambda o:o.name)
assert len(walls)==42
for i,o in enumerate(walls):
    matrix=o.evaluated_get(graph).matrix_world
    for polygon in o.data.polygons:
        pts=[matrix@o.data.vertices[j].co for j in polygon.vertices]
        piece=face(basework,"Bezug · "+o.name,pts,base[i%4])
        piece["Vorlage 15"]=o.name
        path(basework,"Steinkante",pts,dark,.013,True)

# The historic roof edges and floor grid supply vertical context. No wall infill.
for o in assembly.objects:
    if o.type=="MESH" and o.name.startswith(("W · Decke ","W · Boden ")):
        matrix=o.evaluated_get(graph).matrix_world
        pts=[matrix@v.co for v in o.data.vertices]
        beam=o.name.startswith("W · Decke ")
        ref=path(basework,"Umriss · "+o.name,pts,slate if beam else dim,.016,True)
        ref["Petrie-Umriss"]=o.name

# A complete orbit. The five chambers, section lines and the room below stay fixed.
right=Vector((.85,.527,0)).normalized()
up=(Z-.17*right.cross(Z)).normalized()
cam=camera(tower,right.cross(up)*60-right*3.1,right,up,51)
cam.parent=pivot
tower.frame_end=361
tower.render.fps=24
for frame,angle in [(1,0),(361,tau)]:
    pivot.rotation_euler.z=angle
    pivot.keyframe_insert(data_path="rotation_euler",index=2,frame=frame)
for pt in pivot.animation_data.action.fcurves[0].keyframe_points:
    pt.interpolation='LINEAR'
for i in range(4):
    tower.timeline_markers.new(str(i*90)+"°",frame=1+i*90)
tower.frame_set(1)
header(cam,"22    /    RÄUMLICHE STUDIE","23    /    PROFILE        +        24    /    OSTWAND")
card(cam,"Die fünf",-.453,.182,.047)
card(cam,"Kammern",-.453,.133,.047)
card(cam,"Über der Königskammer",-.451,.083,.019,mute)
card(cam,"21 m",-.453,.007,.046,gold)
card(cam,"Vom Boden bis zum First",-.451,-.034,.0165)
card(cam,"Höhen aus dem Schnitt angenähert",-.451,-.061,.014,mute)
for y,mat,title in ((-.106,cyan,"Schnitt und Profil"),(-.134,gold,"Möglicher Verschluss"),(-.162,rose,"Fuge nach Petrie"),(-.19,ivory,"Setzlinie nach Petrie")):
    stroke(cam,[(-.451,y),(-.432,y)],mat,.0018)
    card(cam,title,-.418,y,.015,ivory)
for i,(key,h) in enumerate(zip(d["names"],r["levels_m"]["east"][2:]),1):
    y=(h-10.55)/51-.009
    stroke(cam,[(.239,y),(.259,y)],slate,.0006)
    card(cam,"C"+str(i),.271,y,.014,cyan)
    card(cam,key,.307,y,.0165)
card(cam,"Königskammer",.27,-.147,.017)
card(cam,"Höhenbezug    ± 0 m",.27,-.173,.014,mute)
card(cam,"Drehung    /    Leertaste",-.453,-.227,.012,gold)

# Compare profiles in their own planes with a common scale. This is a separate sheet.
cam=camera(angles,Vector((0,-15,0)),X,Z,10.8)
header(cam,"23    /    PROFILVERGLEICH","1-C2    /    BLICK WEST      +      1-C3    /    BLICK NORD")
card(cam,"Passen die Schrägen zusammen?",-.453,.206,.037)
card(cam,"Zwei Nordwandsteine in verschiedenen Blickrichtungen. Die Zeichnungen haben denselben Maßstab.",-.452,.167,.015,mute)
a=r["profiles"]
for i in range(-9,10):
    t=i*.5
    line(study,"Halbmeter",[(t,.15,-.72),(t,.15,1)],dim,.002)
for z in (-.5,0,.5,1):
    line(study,"Halbmeter",[(-4.6,.15,z),(4.6,.15,z)],dim,.002)
c2=[(-4.35+u,0,-.415+v) for u,v in a["C2_yz"]]
c3=[(-2.39+u,0,.725+v) for u,v in a["C3_xz"]]
face(study,"Lokales Profil 1-C2",c2,turquoise)
path(study,"Wellington",c2,cyan,.009,True)
path(study,"Nelson",c3,gold,.013)
limit=Vector(c3[-1])
delta=radians(a["extension_deg"])
for i in range(10):
    # Discontinuous angle reference only. No rounded end or solid is fitted.
    ray=cos(delta)*X-sin(delta)*Z
    path(study,"Richtung",[limit+ray*(i*.122+u) for u in (0,.064)],rose,.009)
for pt in c2+c3:
    dot(study,"Maßpunkt",pt,ivory,.024)
card(cam,"1-C2   /   Wellington",-.435,.116,.016,cyan)
card(cam,"1-C3   /   Nelson",-.222,.116,.016,gold)
card(cam,"6,16 m",.067,.09,.015,ivory,"CENTER")
card(cam,"1,08 m",-.206,.014,.014)
card(cam,"112,2°",.275,.038,.018)
card(cam,"1,20 m",-.348,-.067,.014,ivory,"CENTER")
card(cam,"Radius offen",.42,-.082,.014,rose,"RIGHT")
card(cam,"67,7°",-.369,.011,.016,dark,"CENTER")
card(cam,"Gefälle der Unterkante    1,5°",.04,-.073,.016,gold,"CENTER")
stroke(cam,[(-.453,-.108),(.453,-.108)])
card(cam,"0,1°",-.452,-.155,.036,cyan)
card(cam,"Differenz zur Oberseite",-.353,-.144,.017)
card(cam,"180° − 112,2° = 67,8°",-.353,-.174,.015,mute)
card(cam,"1,4°",.025,-.155,.036,gold)
card(cam,"Differenz zur Unterseite",.123,-.144,.017)
card(cam,"67,7° − 66,3° = 1,4°",.123,-.174,.015,mute)
card(cam,"Die Winkel allein belegen keinen früheren Kontakt.",-.452,-.214,.015,ivory)

# East wall in situ, viewed to the east. Measurement bars are separate camera graphics.
v=Vector(r["C5_opening_hint_m"])
center=O+Vector((v.x,0,19.65))
cam=camera(wall,center-14*X,-Y,Z,10.7)
header(cam,"24    /    CAMPBELL    +    BLICK NACH OSTEN","NORDEN LINKS      /      SÜDEN RECHTS")
card(cam,"Hinter der Ostwand",-.453,.206,.037)
card(cam,"Zehn sichtbare Ausschnitte. Der Spalt liegt an der unteren Nordecke von 48-C5.",-.452,.167,.015,mute)
for tag,vertices in r["faces"].items():
    if not tag.endswith("C5"):
        continue
    n=int(tag[:2])
    u,z=sum(-p[1] for p in vertices)/len(vertices)/10.7,(sum(p[2] for p in vertices)/len(vertices)-19.65)/10.7
    if n in (45,46,48,49):
        card(cam,tag,u,z,.015,dark,"CENTER")
    else:
        y=-.094 if n<44 else .064
        x={43:-.266,42:-.11,41:.113,40:.26,47:-.321,44:.322}[n]
        stroke(cam,[(u,z),(x,y+(.014 if y<0 else -.014))],mute,.00064)
        card(cam,str(n),x,y,.014,ivory,"CENTER")
dot(detail,"Spalt · Suchstelle",O+v,rose,.038)
stroke(cam,[(-.453,-.118),(.453,-.118)])
card(cam,"4,18 m",-.453,-.162,.034,gold)
card(cam,"Vier Laserpunkte hinter der Wand",-.451,-.201,.014)
for gap,y,t in [(0,-.15,"4,18 m"),(.22,-.186,"3,96 m")]:
    x=.427-(4.18-gap)/10.7
    stroke(cam,[(x,y-.006),(x,y+.006)],gold,.0008)
    stroke(cam,[(x,y),(.427,y)],gold,.0007)
    card(cam,t,.019,y,.014,ivory,"RIGHT")
stroke(cam,[(.427,-.14),(.427,-.195)],rose,.0012)
card(cam,"Zwei Bezugslinien   /   Ende der Fuge unbekannt",.429,-.216,.013,mute,"RIGHT")

for code,filename in (("24 OBEN","docs/oben.md"),("25 Oberbau.json","data/upper.v1.json")):
    bpy.data.texts.new(code).write((ROOT/filename).read_text(encoding="utf-8"))
bpy.data.texts.new("26 Profilprüfung.json").write(encode(r).decode())
bpy.context.window.scene=tower
tower.frame_set(1)
bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        sp=area.spaces.active
        if area.type=="VIEW_3D":
            sp.use_local_camera=False
            sp.camera=tower.camera
            sp.clip_start=.005
            sp.clip_end=2500
            sp.shading.color_type="MATERIAL"
            sp.shading.light="FLAT"
            sp.shading.background_type="VIEWPORT"
            sp.shading.background_color=(.004,.009,.014)
            sp.overlay.show_overlays=False
            sp.region_3d.view_distance=35
            sp.region_3d.view_location=pivot.location
            sp.region_3d.view_rotation=tower.camera.rotation_euler.to_quaternion()
            sp.region_3d.view_perspective="CAMERA"
            sp.region_3d.view_camera_zoom=12
        if area.type=="TEXT_EDITOR":
            sp.text=bpy.data.texts["24 OBEN"]

out=ROOT/"build"
out.mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"GIZA-06.blend"),compress=True)
if "--preview" in sys.argv:
    for s,filename in ((tower,"oben"),(angles,"profile"),(wall,"campbell")):
        s.render.image_settings.file_format="JPEG"
        s.render.image_settings.quality=95
        s.render.filepath=str(out/(filename+".jpg"))
        bpy.ops.render.render(write_still=True,scene=s.name)
