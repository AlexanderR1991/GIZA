"""GIZA 07. Append plateau, plan, antechamber and step to 06. No autorun."""
from pathlib import Path
from math import tau, cos, sin
import sys
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from giza import scales
from giza.model import encode, load
from blender.drawing import camera, dot, ink, label, layer, line, obj, view

scenes = sorted(bpy.data.scenes, key=lambda a:a.name)
assert len(scenes)==24
assembly = scenes[14]
raw = load(scales.BOOK)
r = scales.report()
p, a = r["plateau"], r["ante"]
s = raw["ante"]["s"]
X,Y,Z = [Vector(v) for v in ((1,0,0),(0,1,0),(0,0,1))]


def page(name, description):
    sc = view(name,r["source_sha256"],description)
    sc.world.color = (.0035,.007,.011)
    sc.cycles.samples = 12
    return sc


def pigment(name, rgb, grain=0):
    mat = ink(name,rgb,"Giza 07")
    if grain:
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links
        uv = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = grain
        noise.inputs["Detail"].default_value = 5
        noise.inputs["Roughness"].default_value = .73
        links.new(uv.outputs["Object"],noise.inputs["Vector"])
        ramp = nodes.new("ShaderNodeValToRGB")
        for knot,f,z in zip(ramp.color_ramp.elements,(.48,1.30),(.25,.72)):
            knot.position = z
            knot.color = (*(c*f for c in rgb),1)
        links.new(noise.outputs["Fac"],ramp.inputs[0])
        links.new(ramp.outputs[0],next(n for n in nodes if n.type=="EMISSION").inputs[0])
    return mat


white = pigment("Kalk",(.94,.89,.76))
soft = pigment("Schrift",(.39,.55,.59))
gold = pigment("Lot",(1,.57,.21))
aqua = pigment("Fuge",(.13,.84,.77))
rose = pigment("Versatz",(1,.30,.15))
grey = pigment("Silber",(.16,.29,.315))
meshink = pigment("Raster",(.035,.076,.083))
dark = pigment("Schatten",(.012,.030,.039))


def surface(col,name,vertices,mat):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices,[],[tuple(range(len(vertices)))])
    data.update()
    ob = obj(col,name,data,mat)
    ob["Befundfreigabe"] = False
    ob["Lage bestätigt"] = False
    ob["Tiefe bekannt"] = False
    return ob


def card(cam,txt,x,y,size=.015,mat=white,align="LEFT"):
    return label(cam,txt,x,y,size,mat,align)


def pen(cam,points,mat=grey,w=.00038):
    scale = cam.data.ortho_scale
    rule = line(cam.users_collection[0],"Satzlinie",[(x,y,0) for x,y in points],mat,w)
    rule.parent = cam
    rule.scale = (scale,)*3
    rule.location.z = -.24*scale
    return rule


def header(cam,title,chapter,ref,next_view):
    card(cam,"G I Z A      /      0 7",-.454,.269,.015,gold)
    card(cam,chapter,.454,.269,.013,soft,"RIGHT")
    pen(cam,[(-.454,.245),(.454,.245)],meshink)
    card(cam,title,-.454,.197,.038)
    pen(cam,[(-.454,-.247),(.454,-.247)],meshink)
    card(cam,ref,-.454,-.273,.0126,soft)
    card(cam,next_view,.454,-.273,.0126,gold,"RIGHT")


def orbit(sc,centre,right,tilt,scale,shift=0):
    right = Vector(right).normalized()
    up = (Z-tilt*right.cross(Z)).normalized()
    pivot = obj(sc.collection,"Umlauf "+sc.name[:2],None)
    pivot.location = centre
    cam = camera(sc,(2.3*right.cross(up)-shift*right)*scale,right,up,scale)
    cam.data.clip_end = scale*5
    cam.parent = pivot
    sc.frame_end = 361
    for frame, angle in ((1,0),(361,tau)):
        pivot.rotation_euler.z = angle
        pivot.keyframe_insert(data_path="rotation_euler",index=2,frame=frame)
    for pt in pivot.animation_data.action.fcurves[0].keyframe_points:
        pt.interpolation = "LINEAR"
    for idx in range(4):
        sc.timeline_markers.new(str(idx*90)+"°",frame=1+90*idx)
    sc.frame_set(1)
    return cam


site = page("25 · Das Plateau","P §92 · Norden oben in 26 · Z aus NR Tab. 12 Anm. 15")
plan = page("26 · Die drei Mittelpunkte","P §92 · geographisch Nord · horizontal")
ante = page("27 · Die Vorkammer","Smyth II · Darstellung in P §64 · X offen")
step = page("28 · Die Schwelle","P §47 · lokale Seitenansicht, X unbekannt")
ideal = layer("25a · Idealflächen nach Petrie",site,plan)
grid = layer("25b · Bezugsraster 100 m",site,plan)
light = layer("25c · Höhenmarken",site)
fixed = layer("26a · Horizontalprojektion",plan)
field = layer("27a · Vorkammer in Cheops",assembly,ante)
cuts = layer("27b · Nutprofile und Kanten",assembly,ante)
walk = layer("27c · Bodenstationen",assembly,ante)
ceiling = layer("27d · Deckenfelder",assembly,ante)
detail = layer("28a · Drei Höhen in Originalgröße",step)

# G1 at origin. Grid is a drafting aid, not a reconstruction of terrain.
for value in range(-1000,401,100):
    line(grid,"Ostwert "+str(value),[(value,-1030,-.7),(value,300,-.7)],meshink,.26)
    line(grid,"Nordwert "+str(value),[(-905,value,-.7),(310,value,-.7)],meshink,.26)
for x in range(-800,301,100):
    for y in range(-1000,301,100):
        if (x+y)%200 == 0:
            line(grid,"Kreuz O",[(x-4,y,-.6),(x+4,y,-.6)],grey,.43)
            line(grid,"Kreuz N",[(x,y-4,-.6),(x,y+4,-.6)],grey,.43)

centre = Vector((-258,-338,46))
cam = orbit(site,centre,(.82,.572,0),.37,1530)
header(cam,"Die drei Pyramiden","25     /     GIZEH      +      IDEALFORMEN",
       "PETRIE    /    1883        +        HÖHENBEZUG NACH VYSE","26    /    GRUNDRISS")
card(cam,"Die Spitze von Chephren liegt im Modell rund 7 m höher.",-.452,.156,.016,soft)
card(cam,"100 m",.453,.202,.019,white,"RIGHT")
card(cam,"RASTER",.453,.175,.012,gold,"RIGHT")
palette = []
for m,base in enumerate(((.70,.57,.39),(.96,.54,.204),(.26,.64,.59))):
    palette.append([pigment("Flanke %s–%s"%(m,k),tuple(c*gain for c in base),.87)
                    for k,gain in enumerate((.98,.44,.22,.71))])
for i, row in enumerate(raw["plateau"]["forms"]):
    key = row["id"]
    form = p["forms"][key]
    corners = [Vector(v) for v in form["corners_m"]]
    peak = Vector(form["apex_m"])
    c = Vector(form["centre_m"])
    tone = (white,gold,aqua)[i]
    for j, (u,v) in enumerate(zip(corners,corners[1:]+corners[:1])):
        face = surface(ideal,"Ideal · "+key+" "+str(j),[u,v,peak],palette[i][j])
        face["Idealform"] = key
        face["Quelle"] = row["ref"]
        face["Hinweis"] = "Rekonstruierte Ebene ohne Aussage zum heutigen Erhalt."
        line(ideal,"Grat "+key,[u,peak],tone,.34)
        line(ideal,"Fuß "+key,[u,v],tone,.43)
        if i:
            line(light,"Basislot "+key,[u,u-Z*u.z],grey,.34)
    # Thin contours every 10 m above the local foot, not courses of blocks.
    for h in range(10,int(form["height_m"]),10):
        vs = [v.lerp(peak,h/form["height_m"]) for v in corners]
        line(light,"Höhenriss "+key+" +"+str(h),vs+[vs[0]],tone,.163)
    dot(light,"Scheitel "+key,peak,tone,2.1)
    x = [.167,-.136,-.452][i]
    pen(cam,[(x,-.166),(x+.023,-.166)],tone,.0017)
    card(cam,row["name"],x+.033,-.166,.021,tone)
    vals = ("%.1f m   +   %.1f m   =   %.1f m"%(form["height_m"],c.z,peak.z)).replace(".",",")
    card(cam,vals,x,-.206,.015,white)
card(cam,"Bauhöhe   +   Basis über Cheops   =   Spitzenlage",.453,.14,.0127,soft,"RIGHT")

# True north plan with actual centres, heights suppressed by projection only.
pc = Vector((-255,-352,0))
span = 2240
cam = camera(plan,pc+1700*Z-340*X,X,Y,span)
cam.data.clip_end = 3500
header(cam,"Drei Mittelpunkte","26     /     DRAUFSICHT      +      NORDEN OBEN",
       "PETRIE    /    § 92      +      HORIZONTALSTRECKEN","27    /    VORKAMMER")
card(cam,"Die dritte Strecke",-.453,.133,.021,gold)
card(cam,"Zwischen Cheops und Mykerinos weicht",-.453,.098,.015)
card(cam,"die gedruckte Distanz um 2,8 cm von",-.453,.075,.015)
card(cam,"der Rechnung aus den Achsen ab.",-.453,.052,.015)
for j, (k,t) in enumerate((("12","Cheops  /  Chephren"),("23","Chephren  /  Mykerinos"),("13","Cheops  /  Mykerinos"))):
    dist = p["comparisons"][k]["horizontal_m"]
    y = -.013-.059*j
    card(cam,t,-.453,y,.015,soft)
    card(cam,("%.2f m"%dist).replace(".",","),-.175,y,.019,gold if k=="13" else white,"RIGHT")
    pen(cam,[(-.453,y-.026),(-.175,y-.026)],meshink)
card(cam,"Ursache der Differenz offen",-.453,-.206,.013,soft)
pos = [Vector(f["centre_m"][:2]+[170]) for f in p["forms"].values()]
for j, (a0,b0) in enumerate(((pos[0],pos[1]),(pos[1],pos[2]),(pos[2],pos[0]))):
    count = int((a0-b0).length/13)
    for i in range(count):
        line(fixed,"Strecke "+str(j),[a0.lerp(b0,t/count) for t in (i,i+.59)],gold if j==2 else white,.88)
for i, v in enumerate(pos):
    dot(fixed,"Basismitte G"+str(i+1),v,white,5.5)
    x0 = (v.x-cam.location.x)/span
    y0 = (v.y-cam.location.y)/span
    start = x0+(.062,.059,.038)[i]
    pen(cam,[(start,y0),(start+.018,y0)],soft)
    card(cam,raw["plateau"]["forms"][i]["name"],start+.025,y0,.017)
pen(cam,[(.432,.141),(.432,.188),(.428,.178)],gold,.0008)
card(cam,"N",.432,.203,.016,gold,"CENTER")
pen(cam,[(.32,-.191),(.32+200/span,-.191)],white,.0011)
for n in (0,100,200):
    x = .32+n/span
    pen(cam,[(x,-.195),(x,-.187)],white,.0006)
card(cam,"200 m",.32,-.213,.013,soft)

# Only single open patches. The wall returns are profile guides, not intact ribs.
O = Vector(a["origin_m"])
warm = pigment("Rose",(.61,.355,.235),29)
stone = pigment("Granit",(.49,.34,.248),32)
teal = pigment("Schnitt",(.08,.33,.32),33)
shade = pigment("Unterseite",(.25,.189,.134),26)
bronze = pigment("Granitblatt",(.96,.44,.118),35)


def tag(ob,source,kind):
    ob.location = O
    ob["Vorkammer"] = kind
    ob["Quelle"] = source
    ob["Rahmen"] = "Smyth II · X nur zur Anzeige, N-Boden nach P §64"
    ob["Lage bestätigt"] = False
    ob["Befundfreigabe"] = False
    return ob


for key, vs in a["patches_m"].items():
    roof = key.startswith("roof")
    col = ceiling if roof else field
    mat = shade if roof else bronze if key=="leaf" else teal if key[0]=="E" else warm
    source = "S II S. 96" if roof else "S II S. 96, 99" if key=="leaf" else "S II S. 97–98"
    tag(surface(col,"VK · "+key,vs,mat),source,key)
    tag(line(col,"Kontur · "+key,vs+[vs[0]],gold if key=="leaf" else grey,.005),source,"Rand")
for key, vs in a["profiles_m"].items():
    tag(line(cuts,"Nut · "+key,vs,aqua if key[0]=="E" else white,.005),"S II S. 97–98","Profil")
for key, vs in a["boundaries_m"].items():
    tag(line(cuts,"Traufe · "+key,vs,soft,.006),"S II S. 96","Kante")

# Visible face only below the lowest reported course height. Do not complete the broken crest.
va, vb = (Vector(a["patches_m"]["leaf"][i]) for i in (0,3))
lift = s["leaf_lower_range"][0]*.0254*Z
front = [va,vb,vb+lift,va+lift]
tag(surface(field,"VK · Unteres Feld",front,bronze),"S II S. 96, 99 · 27,5 Zoll","Blatt")
tag(line(field,"Untergrenze der Fuge",front[2:],gold,.007),"S II S. 99","Grenze")
# Short top-edge strokes, no guessed curvature across the broken strip.
for idx,v in enumerate((va,vb)):
    lo = v+lift
    hi = lo+s["leaf_upper_ew"][idx]*.0254*Z
    tag(line(cuts,"Höhenmarke Blatt",[lo,hi],gold,.006),"S II S. 99","Höhenmarke")
    tag(dot(cuts,"Blatt oben",hi,gold,.021),"S II S. 99","Höhenmarke")

# Five floor intervals. Width and constant elevation only as a legend for chainage.
for i,side in enumerate(("e","w")):
    sign = 1-2*i
    measures = s["floor_"+side]
    for j,value in enumerate(measures):
        y = (s["plan_north_ew"][i]-value)*.0254
        x = sign*.50
        mark = tag(dot(walk,"S · "+side.upper()+str(j),(0,0,0),gold,.024),"S II S. 92","Station")
        mark.location = O+Vector((x,y,0))
        mark["Laufmaß Zoll"] = value
        mark["Querposition bekannt"] = False
        if not j:
            continue
        prior = (s["plan_north_ew"][i]-measures[j-1])*.0254
        pts = [(x+dx,t,0) for t,dx in ((y,-.043),(y,.043),(prior,.043),(prior,-.043))]
        ob = tag(surface(walk,"Band · "+side+str(j),pts,stone if j>2 else teal),
                 "S II S. 92 · Symbolband, keine Bodenfläche","Laufmaß")
        ob["Querposition bekannt"] = False
for name,at,w,h in (("Nord",.60,*s["passage_n_wh"]),
                    ("Süd",-3.92,s["passage_s_w"],min(s["passage_s_h_range"]))):
    half = w*.0254/2
    pts = [(-half,at,0),(-half,at,h*.0254),(half,at,h*.0254),(half,at,0)]
    ob = tag(line(cuts,"Lichtraum · "+name,pts,grey,.006),
             "S II S. 94 · Gangmaß, Position schematisch","Gangmaß")
    ob["Längsposition bekannt"] = False

pivot = O-1.47*Y+1.79*Z
cam = orbit(ante,pivot,(-.84,.54,0),.32,12.3,.102)
header(cam,"Die Vorkammer","27     /     CHEOPS      +      BLICK ZUM GRANITBLATT",
       "SMYTH    /    1865        +        LAGE NACH PETRIE, X OFFEN","28    /    SCHWELLE")
card(cam,"Acht Nuten",-.452,.115,.024)
card(cam,"Vier an jeder Seitenwand.",-.452,.08,.015,soft)
card(cam,"Die westliche Verkleidung endet",-.452,.054,.015,soft)
card(cam,"rund 22 cm höher als die östliche.",-.452,.029,.015,soft)
for j,(title,mat) in enumerate((("Ostwand",aqua),("Westwand",white),("Granitblatt",gold))):
    y = -.041-.034*j
    pen(cam,[(-.452,y),(-.425,y)],mat,.0017)
    card(cam,title,-.412,y,.016)
card(cam,"Die oberen Bruchkanten bleiben offen.",-.452,-.194,.013,soft)
card(cam,"15 s    /    UMLAUF",.45,-.207,.013,soft,"RIGHT")

# True scale, side view. Draw only the three points in the YZ plane.
# From the east, +Y (north) points right. The long line segments are level references.
pr = raw["ante"]["p"]
cx = pr["end"][1]
cz = pr["end"][2]
cam = camera(step,1.7*X+.13*Y-.028*Z,Y,Z,.69)
header(cam,"Die letzte Stufe","28     /     CHEOPS      +      BLICK NACH WESTEN",
       "PETRIE    /    § 47        +        SMYTH II    /    S. 92","25    /    PLATEAU")
for k,txt,colour,n in (("raised","Kammerboden",gold,-1),("end","Gangboden",aqua,1),("base","Mauerbasis",soft,-1)):
    _,south,h = pr[k]
    pt = Vector((0,(cx-south)*.0254,(h-cz)*.0254))
    point = dot(detail,"Schwelle · "+k,pt,colour,.0018)
    point["Quelle"] = "P §47 S. 76 · Profil in YZ"
    point["Querposition bekannt"] = False
    line(detail,"Niveau "+k,[pt,pt+Y*n*.122],colour,.00048)
    px,pz = (pt.y-.13)/.69,(pt.z+.028)/.69
    card(cam,txt,px+.168*n,pz+.019,.015,colour,"RIGHT" if n>0 else "LEFT")
    if k=="base":
        card(cam,"10,9 cm unter dem Kammerboden",px-.168,pz-.024,.013,soft)
pen(cam,[(-.196,.041),(-.196,.070)],white,.0006)
card(cam,"ca. 2 cm",-.193,.136,.021,white,"CENTER")
card(cam,"Gemeinsamer Bezug an der Großen Stufe",.076,.152,.016)
card(cam,"Petrie minus Smyth   /   Ostseite",.076,.122,.014,soft)
for j,(key,title) in enumerate((("gallery","Galeriewand"),("granite","Granitbeginn"),
                               ("joint2","Bodenfuge II"),("joint3","Bodenfuge III"),("end","Gangende"))):
    mm = a["p_minus_s_mm"][key]
    y = .077-.043*j
    card(cam,title,.076,y,.0145)
    pen(cam,[(.368,y),(.368+mm*.0059,y)],aqua if mm>0 else gold,.0027)
    card(cam,("%+.1f mm"%mm).replace(".",","),.451,y,.014,white,"RIGHT")
pen(cam,[(.368,.094),(.368,-.111)],soft,.00054)
card(cam,"Verschiedene Messlinien und Rundungen sind möglich.",.076,-.155,.013,soft)
card(cam,"Die Höhe der Tür bleibt offen.",.076,-.184,.015,white)
pen(cam,[(-.452,-.196),(-.452+.05/.69,-.196)],white,.001)
card(cam,"5 cm",-.452,-.218,.013,soft)

for title,filename in (("27 MASSSTÄBE","docs/massstaebe.md"),("28 Maßbuch.json","data/scales.v1.json")):
    bpy.data.texts.new(title).write((ROOT/filename).read_text(encoding="utf-8"))
bpy.data.texts.new("29 Kontrolle.json").write(encode(r).decode())
bpy.context.window.scene = site
site.frame_set(1)
bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        sp = area.spaces.active
        if area.type=="VIEW_3D":
            sp.use_local_camera = False
            sp.camera = site.camera
            sp.clip_start = .005
            sp.clip_end = 10000
            sp.shading.color_type = "MATERIAL"
            sp.shading.light = "FLAT"
            sp.shading.background_type = "VIEWPORT"
            sp.shading.background_color = (.0035,.007,.011)
            sp.overlay.show_overlays = False
            sp.region_3d.view_distance = 1220
            sp.region_3d.view_location = centre
            sp.region_3d.view_rotation = site.camera.matrix_world.to_quaternion()
            sp.region_3d.view_perspective = "CAMERA"
            sp.region_3d.view_camera_zoom = 12
        if area.type=="TEXT_EDITOR":
            sp.text = bpy.data.texts["27 MASSSTÄBE"]
out = ROOT/"build"
out.mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"GIZA-07.blend"),compress=True)
if "--preview" in sys.argv:
    for sc,name in ((site,"plateau07"),(plan,"mitten"),(ante,"vorkammer"),(step,"schwelle")):
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 92
        sc.render.filepath = str(out/(name+".jpg"))
        bpy.ops.render.render(write_still=True,scene=sc.name)
