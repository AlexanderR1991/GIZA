"""GIZA 05. Extend a freshly generated 04 or the archived 04. No scripts in the file."""
from pathlib import Path
import sys
import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from giza import passage
from giza.model import encode, load

scenes = sorted(bpy.data.scenes, key=lambda x:x.name)
assert len(scenes) == 18 and scenes[14].name.startswith("15")
assembly = scenes[14]
book = load(passage.BOOK)
r = passage.report()
data = r["marks"]
M = passage.M
O, D, E, U = [Vector(r[key]) for key in ("start","down","east","normal")]
W = book["smyth"]["mean_breadth"]*M/2
shift = r["offset"]*M


def at(s, x=0, h=0):
    return O+s*D+x*E+h*U


def ink(name, rgb):
    mat = bpy.data.materials.new("Gang · "+name)
    mat.diffuse_color = (*rgb,1)
    mat.use_nodes = True
    mat.cycles.emission_sampling = 'NONE'
    tree = mat.node_tree
    tree.nodes.clear()
    light = tree.nodes.new("ShaderNodeEmission")
    light.inputs[0].default_value = (*rgb,1)
    tree.links.new(light.outputs[0],tree.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    return mat


salt = ink("Schrift",(.88,.9,.83))
sand = ink("Smyth", (1,.62,.27))
blue = ink("Petrie", (.13,.78,.85))
grey = ink("Hinweis",(.34,.48,.54))
red = ink("Abweichung",(1,.24,.1))
edge = ink("Hilfslinie",(.078,.17,.205))
dim = ink("Maßnetz",(.025,.062,.088))
gold = ink("Verbindung",(.39,.21,.076))
fill = ink("Skizze",(.055,.105,.122))
copper = ink("Feld",(.16,.079,.032))


def layer(name, *views):
    col = bpy.data.collections.new(name)
    for view in views:
        view.collection.children.link(col)
    return col


def obj(col, name, block, mat=None):
    item = bpy.data.objects.new(name,block)
    col.objects.link(item)
    if mat:
        block.materials.append(mat)
    return item


def line(col,name,points,mat,radius=.003):
    curve = bpy.data.curves.new(name,"CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 1
    spline = curve.splines.new("POLY")
    spline.points.add(len(points)-1)
    for pt, co in zip(spline.points,points):
        pt.co = (*co,1)
    return obj(col,name,curve,mat)


def dot(col,name,pos,mat,radius):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=2,radius=radius)
    bm.to_mesh(mesh)
    bm.free()
    item = obj(col,name,mesh,mat)
    item.location = pos
    item["Markensymbol"] = True
    return item


def patch(col,name,pts,mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(pts,[],[(0,1,2,3)])
    mesh.update()
    item = obj(col,name,mesh,mat)
    item["Befundfreigabe"] = False
    item["Modellannahme"] = "Ebene zwischen Messpunkten. Keine Materialgrenze."
    return item


def view(name):
    s = bpy.data.scenes.new(name)
    s["Freigabe 3D-Befund"] = False
    s["Prüfsumme"] = r["source_sha256"]
    s["Rahmen"] = "Khufu-P25 · Projektion §39 · 1 m · historische Studie"
    s.unit_settings.system = "METRIC"
    s.world = bpy.data.worlds.new(name)
    s.world.color = (.005,.011,.019)
    s.render.engine = "CYCLES"
    s.cycles.samples = 10
    s.cycles.use_denoising = False
    s.cycles.max_bounces = 0
    s.render.resolution_x = 1920
    s.render.resolution_y = 1200
    s.render.resolution_percentage = 100
    s.view_settings.view_transform = "Standard"
    s.render.fps = 24
    return s


def camera(s,loc,x,y,scale):
    name = "Optik · "+s.name[:2]
    cam = obj(s.collection,name,bpy.data.cameras.new(name))
    cam.location = loc
    cam.rotation_euler = Matrix((x,y,x.cross(y))).transposed().to_euler()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = scale
    cam.data.clip_start = .005
    cam.data.clip_end = 200
    s.camera = cam
    return cam


def label(cam,txt,x,y,size,mat=salt,align="LEFT"):
    curve = bpy.data.curves.new(txt,"FONT")
    curve.body, curve.align_x, curve.align_y = txt,align,"CENTER"
    scale = cam.data.ortho_scale
    curve.size = size*scale
    item = obj(cam.users_collection[0],cam.name[-2:]+" · "+txt,curve,mat)
    item.parent = cam
    item.location = (x*scale,y*scale,-.2 if cam.data.type=="PERSP" else -.2*scale)
    return item


def heading(cam,code,headline,sub):
    label(cam,"G I Z A     /     05     +     C H E O P S",-.452,.267,.013,sand)
    label(cam,code,.452,.267,.013,grey,"RIGHT")
    label(cam,headline,-.454,.212,.042)
    label(cam,sub,-.451,.17,.015,grey)
    for y in (.244,-.233):
        bar = line(cam.users_collection[0],"Satzspiegel",[(-.452,y,0),(.452,y,0)],edge,.00042)
        bar.parent = cam
        bar.scale = (cam.data.ortho_scale,)*3
        bar.location.z = -.21*cam.data.ortho_scale


section = view("19 · Absteigender Gang")
detail = view("20 · Die schräge Fuge")
walk = view("21 · Kamerafahrt im Gang")
survey = layer("19a · 82 Messmarken",assembly,section,walk)
outline = layer("19b · Querschnitte 1865",assembly,section,walk)
trace = layer("19c · Leselinien",section,walk)
junction = layer("19d · Anschluss nach §39 und §64",assembly,section)
diagrams = layer("20 · Fugenprojektion",detail)
path = layer("21 · Strecke in Metern",walk)
for key,mark in data.items():
    material = {"SW":sand,"SE":sand,"PF":blue,"PW":grey}[key[:2]]
    ob = dot(survey,"Gang · "+key,mark["display_m"],material,.024 if key[0]=="S" else .019)
    ob["ID Gang"] = key
    ob["Beleg"] = "Smyth II S. 13" if key[0]=="S" else "Petrie §35 S. 55–56"
    ob["Zoll ab Quellnull"] = mark["raw"]/100
    ob["Anzeige ab Schwelle (m)"] = mark["s_m"]
    ob["Lage bestätigt"] = False
    ob["Befundfreigabe"] = False
    if key[0]=="P":
        v = Vector(mark["display_m"])
        line(trace,"Zeiger "+key,[v,v+(-E if key[1]=="F" else U)*.34],material,.009)
    if key[0]=="S" and int(key[2:]) >= 19:
        diagrams.objects.link(ob)

for n,lo,hi,h1,h2 in book["smyth"]["sections"]:
    s = data[f"SW{n:02}"]["s_m"]
    a,b = at(s,-lo*M/2),at(s,lo*M/2)
    pts = [a,b]
    if h1 and h2 and hi:
        pts += [at(s,hi*M/2,h2*M),at(s,-hi*M/2,h1*M),a]
    line(outline,f"Schnitt F{n:02}",pts,grey,.009)
    if n==21:  # no upper breadth, show height rulers separately
        for sign, height in [(-1,h1),(1,h2)]:
            v = at(s,sign*lo*M/2)
            line(outline,"Höhenmaß F21",[v,v+U*height*M],grey,.008)

def pair(i):
    return [Vector(data[f"S{side}{i:02}"]["display_m"]) for side in "WE"]


for n in range(1,22):
    a,b = pair(n)
    line(trace,f"Sehne F{n:02}",[a,b],sand if n>=20 else gold,.006)
    if n>1:
        c,d = pair(n-1)
        for start,end in ((c,a),(d,b)):
            line(trace,"Randhilfe",[start,end],edge,.007)
        # Thin ribbons only. Keep the unobserved, damaged middle open.
        for sign,st,en in [(1,c,a),(-1,d,b)]:
            patch(trace,"Randprojektion",[st,en,en+sign*E*.072,st+sign*E*.072],fill)

for row in r["vertical_depth_guides"]:
    name = "Tiefe bei %.0f Zoll" % row["at_in"]
    if row["top"] != row["bottom"]:
        line(outline,name,[row["top"],row["bottom"]],red,.014)
    ob = dot(outline,name+" · Marke",row["bottom"],red,.029)
    ob["Querposition bekannt"] = False
    ob["Beleg"] = "Smyth II S. 14–15 · ungefähre vertikale Tiefe"

j,k = Vector(r["j39"]),Vector(r["j64"])
a,b,c = (Vector(r["asc"][key]) for key in ("actual_floor","plug_foot","plug_upper_1883"))
for name,pt,mat in (("§39",j,blue),("§64",k,red),("Sohlenanfang",a,salt),
                    ("Pfropfen unten",b,sand),("Pfropfen oben 1883",c,sand)):
    dot(junction,"Abzweig · "+name,pt,mat,.058)
line(junction,"Differenz",[j,k],red,.02)
line(junction,"Sohle verlängert",[j,a],edge,.015)
line(junction,"Sohle bis Pfropfen",[a,b],grey,.018)
line(junction,"Pfropfen · axiale Spanne 1883",[b,c],sand,.028)

# Oblique view, far enough away to see the splayed ends.
X = (D+.315*U).normalized()
Y = (U-.315*D).normalized()
Y = (.8*Y+.6*E).normalized()
cam = camera(section,at(19.45,0,1.18)+X.cross(Y)*42,X,Y,36.8)
heading(cam,"19    /    LÄNGSANSICHT","Unter der Nordseite",
        "Zwei Vermessungen des absteigenden Gangs    /    Lage im Bauwerk angenähert")
label(cam,"NORD    /    Eingang",-.443,.121,.014,salt)
label(cam,"Verlängerte Sohle",.43,.047,.015,grey,"RIGHT")
label(cam,"Granitpfropfen",.43,.075,.019,sand,"RIGHT")
label(cam,"SÜD    /    Tiefer ins Bauwerk",.39,-.192,.014,salt,"RIGHT")
label(cam,"1865     Smyth",-.449,-.107,.018,sand)
label(cam,"21 Fugen an beiden Bodenrändern",-.449,-.133,.015,grey)
label(cam,"1883     Petrie",-.449,-.175,.018,blue)
label(cam,"20 Bodenfugen und 20 Wandfugen im Westen",-.449,-.201,.015,grey)
label(cam,"20    /    Fuge 21 im Detail",-.452,-.268,.016)
label(cam,"21    /    Kamerafahrt mit Leertaste starten",.452,-.268,.016,sand,"RIGHT")

def leader(pos, text, delta, mat):
    rel = Vector(pos)-cam.location
    x,y = rel.dot(X)/36.8,rel.dot(Y)/36.8
    sign = 1 if delta>0 else -1
    bar = line(section.collection,"Hinweis · "+text,
               [(x,y+.01*sign,0),(x,y+delta-.014*sign,0)],edge,.00048)
    bar.parent = cam
    bar.scale = (36.8,)*3
    bar.location.z = -7.5
    label(cam,text,x,y+delta,.014,mat,"CENTER")


for idx in (4,7,11,15):
    row = data[f"SW{idx:02}"]
    leader(at(row["s_m"],.52,1.2),f"F{idx:02}",.024,grey)
leader(r["vertical_depth_guides"][6]["bottom"],"Bodenvertiefung   /   ca. 79 cm",-.065,red)
leader(j,"Abzweig   /   17,8 cm Differenz",.084,salt)

# True-scale plan normal to the sloping plane. X increases towards the south.
centre = (data["SW19"]["s_m"]+data["SW21"]["s_m"])/2
cam = camera(detail,at(centre,0,6)+E*.129,D,E,4.14)
heading(cam,"20    /    DRAUFSICHT AUF DIE SCHRÄGE","Die schräge Fuge",
        "Smyth   /   1865      ·      Blick senkrecht auf die Bodenebene      ·      Norden links")
def plan(x,y):
    return at(centre+x,y+.129,-.018)


for i in range(-18,19):
    h = .60 if i%5 else .635
    line(diagrams,"Raster",[plan(i/10,-.61),plan(i/10,h)],dim if i%5 else edge,.001)
for i in range(-6,7):
    line(diagrams,"Raster",[plan(-1.8,i/10),plan(1.8,i/10)],dim if i%5 else edge,.001)
for i in (19,20,21):
    a,b = pair(i)
    line(diagrams,f"Gerade F{i}",[a,b],sand if i<21 else red,.005)
    x = (data[f"SW{i}"]["s_m"]-centre)/4.14
    label(cam,"F"+str(i),x,-.185,.018,red if i==21 else salt,"CENTER")
    if i == 19:
        continue
    c,d = pair(i-1)
    for v,w in [(c,a),(d,b)]:
        line(diagrams,"Rand",[v,w],sand,.003)
    patch(diagrams,"Vergleichsebene F"+str(i-1)+" / F"+str(i),
          [v-U*.024 for v in (c,a,b,d)],fill if i==20 else copper)
a,b = pair(21)
p = a+E*2*W
line(diagrams,"Lotrechte zum Westrand",[a,p,b],red,.0025)
line(diagrams,"Maßstrich",[p-.035*E,p+.035*E],red,.004)
x20,x21 = [(data[f"SW{i}"]["s_m"]-centre)/4.14 for i in [20,21]]
label(cam,"39,9 cm",(x21+(data["SE21"]["s_m"]-centre)/4.14)/2,.124,.021,red,"CENTER")
label(cam,"OST",-.448,.093,.014,grey)
label(cam,"WEST",-.448,-.158,.014,grey)
label(cam,"91,9 cm",.157,.056,.021,salt,"CENTER")
label(cam,"118,4 cm",.19,-.115,.021,salt,"CENTER")
label(cam,"Endpunkte nach Smyth",-.198,-.013,.018,sand,"CENTER")
label(cam,"Verlauf dazwischen offen",-.198,-.045,.016,salt,"CENTER")
label(cam,"Rechenfläche    /    mittlere Breite 1,055 m",-.452,-.268,.016,grey)
label(cam,"Raster    10 cm",.452,-.268,.016,grey,"RIGHT")

# Only the camera and its scale cursor move. Traverse along the measured incline at one metre per second.
cam = camera(walk,at(3.55,0,.54),-E,U,1)
cam.data.type = "PERSP"
cam.data.lens = 21
walk.frame_end = 601
for frame,s in [(1,3.55),(601,28.55)]:
    cam.location = at(s,0,.54)
    cam.keyframe_insert(data_path="location",frame=frame)
for curve in cam.animation_data.action.fcurves:
    for pt in curve.keyframe_points:
        pt.interpolation = 'LINEAR'
for i in range(4,31):
    for sign in (-1,1):
        a = at(i,sign*W)
        line(path,"Meterstrich",[a,a+.05*U],salt,.005)
    if i%5==0:
        walk.timeline_markers.new(str(i)+" m",frame=1+round((i-3.55)*24))
for name,i in [("F04",4),("F07",7),("F09",9),("F11",11),("F15",15),("F20",20)]:
    walk.timeline_markers.new(name+" · vor der Fuge",frame=1+round((data["SW"+name[1:]]["s_m"]-4.55)*24))
walk.frame_set(1)
# Camera plane at 0.2 m, perspective width = 0.343 m.
cam.data.ortho_scale = .343
label(cam,"G I Z A    /    05      +      MESSFAHRT",-.45,.26,.014,sand)
label(cam,"1 m/s     /     Richtung Süden",.45,.26,.014,salt,"RIGHT")
label(cam,"Historische Maße    /    1865 und 1883",-.45,.228,.014,grey)
# A camera-local distance scale. No handler or driver is needed for playback.
def hud(name, points, mat, diameter):
    item = line(walk.collection,name,points,mat,diameter)
    item.parent = cam
    item.scale = (.343,)*3
    item.location.z = -.2
    return item


hud("Strecke",[(-.2,.172,0),(.2,.172,0)],edge,.0007)
for i in range(6):
    x = -.2+.08*i
    hud("Teilung",[(x,.168,0),(x,.176,0)],grey,.0006)
    label(cam,str(i*5)+" m",x,.19,.012,grey,"CENTER")
cursor = hud("Position",[(0,.164,0),(0,.18,0)],sand,.0019)
for frame,x in [(1,-.2),(601,.2)]:
    cursor.location.x = .343*x
    cursor.keyframe_insert(data_path="location",index=0,frame=frame)
for pt in cursor.animation_data.action.fcurves[0].keyframe_points:
    pt.interpolation = 'LINEAR'
walk.frame_set(1)

for code,filename in (("21 GANG","docs/gang.md"),("22 Stationen.json","data/passage.v1.json")):
    bpy.data.texts.new(code).write((ROOT/filename).read_text(encoding="utf-8"))
bpy.data.texts.new("23 Gegenprobe.json").write(encode(r).decode())
bpy.context.window.scene = section
bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        sp = area.spaces.active
        if area.type == "VIEW_3D":
            sp.use_local_camera = False
            sp.camera = section.camera
            sp.clip_start = .005
            sp.clip_end = 2500
            sp.shading.color_type = "MATERIAL"
            sp.shading.light = "FLAT"
            sp.shading.background_type = "VIEWPORT"
            sp.shading.background_color = (.005,.011,.019)
            sp.overlay.show_overlays = False
            sp.region_3d.view_distance = 31
            sp.region_3d.view_location = at(18)
            sp.region_3d.view_rotation = section.camera.rotation_euler.to_quaternion()
            sp.region_3d.view_perspective = "CAMERA"
            sp.region_3d.view_camera_zoom = 12
        if area.type == "TEXT_EDITOR":
            sp.text = bpy.data.texts["21 GANG"]

out = ROOT/"build"
out.mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"GIZA-05.blend"),compress=True)
if "--preview" in sys.argv:
    for s,filename in ((section,"gang"),(detail,"fuge"),(walk,"fahrt")):
        s.render.image_settings.file_format = "JPEG"
        s.render.image_settings.quality = 94
        s.render.filepath = str(out/(filename+".jpg"))
        bpy.ops.render.render(write_still=True,scene=s.name)
