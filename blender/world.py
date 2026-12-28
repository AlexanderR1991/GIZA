"""GIZA 04. One metre-scale working scene, independent local studies, no autorun."""
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from giza import corridor, globe, world, north
from giza.model import load
from blender import north as old, globe as map_view
from blender.field import (scene, marker, rule, grid, shadow, ink, gilt, layer,
                           mesh, line, camera, light, caption, granite, teal, amber, white, grey)
from blender.build import obj, source

b = old.f.b
book = load(world.BOOK)
site = world.evaluate(book)
atlas = world.report()
raw = load(corridor.BOOK)
study = corridor.evaluate(raw)
report = corridor.report()


def fresh(title,system,meta):
    s = scene(title,"chevron")
    del s["Steinregister"]
    s["Lokales System"] = system
    s["Prüfsumme"] = meta["source_sha256"]
    s["Hinweis"] = "Orientierung · keine gemeinsame Vermessung. Texteditor > 13 START."
    return s


def elevations():
    s = fresh("16  |  Nordkorridor · Dachversuch",raw["frame"],report)
    patch = layer("16a  |  Offene Dachfelder · interpoliert",s)
    test = layer("16b  |  Querprofil E und Kontrollpunkte",s)
    legend = layer("16c  |  Orientierung",s)
    studio = layer("16d  |  Licht",s)
    target = (0,2.77,.16)
    cam = camera(s,studio,Vector(target)+Vector((5,-3.75,-9.6)),target,9.75)
    s.cursor.location = (0,2.8,.4)
    colors = [(.55,.375,.235),(.62,.47,.29),(.45,.32,.21),(.68,.49,.30),
              (.46,.30,.18),(.56,.42,.29),(.55,.36,.19),(.54,.44,.33)]
    for (tag,pts),tone in zip(study["fields"].items(),colors,strict=True):
        material = granite("Dach · Studie "+tag,tone,.73,.85)
        ob = mesh(patch,"Dachfeld "+tag,pts,corridor.TRIANGLES,material)
        old.nfc_note(ob,"B + "+("C" if tag[0]=="E" else "D"),
                     "Interpolation · Ausschnitt · keine Stein-ID","trial."+tag)
        ob["Rahmen"] = raw["frame"]
        ob["Tiefe bekannt"] = False
        ob["Randbeschnitt"] = raw["display_trim"]
    for tag,pts in study["curves"].items():
        ob = old.edges(test,"Probe E · "+tag,pts,[],teal)
        old.nfc_note(ob,"E · "+tag,"Leseprobe ohne Flächenbildung","test."+tag)
        ob["Rahmen"] = raw["frame"]
        if tag!="roof":
            line(test,"Querlinie "+tag,pts,old.tide,.009)
        for p in pts:
            marker(test,"E · Ablesung",p,.024 if tag=="roof" else .013,teal)
    for r in study["tests"]:
        y = study["curves"]["roof"][0][1]
        p,q = [(r["x_m"],y,r[k]) for k in ("model","reading")]
        line(test,"Prüfstrecke E",[p,q],gilt,.009)
        marker(test,"Dach · Modellwert",p,.024,gilt)
    light(studio,"Licht im Korridor",(-1,.8,-2),target,240,1.8,(1,.80,.62))
    light(studio,"Reflexion",(1,4.7,-1),target,130,1.2,(.64,.81,1))
    caption(legend,cam,"G I Z A     /     0 4       +       N O R D K O R R I D O R",-.45,.268,.012,teal)
    caption(legend,cam,"Unter dem Giebeldach",-.452,.219,.038)
    caption(legend,cam,"8 offene Felder    /    Modellversuch",.45,.26,.015,amber,"RIGHT")
    caption(legend,cam,"Blick von unten",.45,.225,.014,grey,"RIGHT")
    caption(legend,cam,"Die Streifen zwischen den Feldern zeigen den Beschnitt.",-.45,-.267,.014,grey)
    caption(legend,cam,"Schnitt E    /    Gegenprobe in Szene 17",.45,-.267,.014,teal,"RIGHT")
    return s


def section():
    s = fresh("17  |  Schnitt E · Gegenprobe",raw["frame"],report)
    col = layer("17a  |  Ablesung und Rechnung",s)
    guide = layer("17b  |  Legende",s)
    Y = study["curves"]["roof"][0][1]
    s.cursor.location = (0,Y,.1)
    target = (.56,Y,.15)
    scale = 5.26
    cam = camera(s,guide,(.56,Y-10,.15),target,scale)
    def label(t,x,y,size,mat=white,align="LEFT"):
        caption(guide,cam,t,x,y,size,mat,align)
    for k in range(-5,6):
        line(col,"25 cm",[(k/4,Y+.1,-1.25),(k/4,Y+.1,1.25)],grid,.002)
        line(col,"25 cm",[(-1.25,Y+.1,k/4),(1.25,Y+.1,k/4)],grid,.002)
    for tag,pts in study["curves"].items():
        if tag!="roof":
            line(col,"Querprofil",pts,old.outline,.005)
        for p in pts:
            marker(col,"Kontur E",p,.015 if tag=="roof" else .009,teal)
    for key in ("W2","E2"):
        points = study["fields"][key]
        for face in corridor.TRIANGLES:
            ends = []
            for i,j in zip(face,face[1:]+face[:1]):
                p,q = points[i],points[j]
                if min(p[1],q[1]) < Y < max(p[1],q[1]):
                    ends.append(corridor.interpolate(p,q,(Y-p[1])/(q[1]-p[1])))
            assert len(ends)==2
            line(col,"Schnittlinie Modell",ends,old.bronze,.004)
    label("G I Z A     /     0 4       +       S C H N I T T    E",-.45,.271,.012,teal)
    label("Blick nach Norden",-.45,.23,.026)
    label("Wie gut passt das Dach?",.175,.178,.0235)
    label("Ablesung E minus Modell",.175,.141,.015,grey)
    label("X in m",.175,.099,.013,grey)
    label("Abstand",.432,.099,.013,grey,"RIGHT")
    for k,row in enumerate(study["tests"]):
        x,z = row["x_m"],row["model"]
        line(col,"Vertikale Differenz",[(x,Y,z),(x,Y,row["reading"])],white,.0035)
        marker(col,"Modell",(x,Y,z),.012,gilt)
        h = .064-.037*k
        label(("%+.1f"%x).replace(".",","),.175,h,.016)
        label(("%+.1f cm"%row["difference_cm"]).replace(".",","),.432,h,.016,amber,"RIGHT")
        rule(guide,cam,.175,h-.018,.432,h-.018)
    label("Alle sechs Werte liegen höher.",.175,-.186,.016)
    label("Ein gemeinsamer Fehler im",.175,-.222,.014,grey)
    label("Höhenbezug bleibt möglich.",.175,-.245,.014,grey)
    label("E   /   Zeichnung",-.45,-.271,.014,teal)
    label("B, C, D   /   Modell",-.24,-.271,.014,amber)
    label("Raster   25 cm",-.018,-.271,.014,grey)
    return s


def mount(col,original,anchor):
    """Own mesh per display instance. Editing the assembly leaves local studies intact."""
    ob = original.copy()
    ob.data = original.data.copy()
    ob.name = "W · "+original.name
    col.objects.link(ob)
    ob.parent = anchor
    ob["Lokale Vorlage"] = original.name
    ob["Einordnung"] = anchor["Einordnung"]
    ob["Lage bestätigt"] = False
    return ob


def visible_at(col,frames):
    # Only annotations change with the view. Evidence never moves on the timeline.
    for ob in col.objects:
        for index in range(1,6):
            if index>1 and ((index in frames)==(index-1 in frames)):
                continue
            ob.hide_render = ob.hide_viewport = index not in frames
            for key in ("hide_render","hide_viewport"):
                ob.keyframe_insert(data_path=key,frame=index)


def assembly(roof):
    s = fresh("15  |  GIZA · Bauwerk",book["frame"],atlas)
    s.frame_start,s.frame_end = 1,5
    s.cycles.samples = 64
    s["Tasten"] = "Pfeil links / rechts · 1 Bauwerk, 2 Kammer, 3 Giebel, 4 Korridor, 5 Südseite"
    s["Maßstab"] = "1 Einheit = 1 m. Platzierungen am jeweiligen Ursprung prüfen."
    s["Passpunkte für Gesamtmodell"] = 0
    studio = layer("15  |  Kameras und Licht",s)
    roots = layer("15  |  Ursprünge · Platzierungen vorläufig",s)
    detail = {}
    groups = (("P","Historische Stationen"),("KC","Kammer · 42 Fronten"),
              ("CH","Giebel · mit Profil H1"),("K26","Nordkorridor · Dachversuch"),
              ("GP","Plateau · 18 Punkte"),("PLAN","Fußlinien · ohne Höhe"),
              ("P23","Myonen · Vergleichsrahmen"))
    anchors = {}
    for key,title in groups:
        ref = site["frames"][key]
        detail[key] = layer("15 · "+key+"  |  "+title,s)
        a = anchors[key] = obj(roots,"Ursprung · "+key,None)
        a.empty_display_size = .35
        a.location = ref["origin_m"]
        a.rotation_euler.z = ref["rotation_z_rad"]
        a["Einordnung"] = ref["placement"]
        a["Vermessungsanschluss"] = False
        a["Lokaler Schlüssel"] = key
    casing = layer("15a  |  Idealform · Konturen",s)
    cards = layer("15b  |  Übersichtsmarken und Raster",s)
    chamber = layer("15c  |  Boden, Truhe und Deckenprofile · historisch",s)
    seams = layer("15d  |  Kanten · grafisch",s)
    echo = layer("15e  |  Tiefennäherung · optional",s)
    echo.hide_render = echo.hide_viewport = True
    for o in b.inside.objects:
        if o.name.startswith(("Boden ","Sarkophag ·","Decke ")) and "Objekt-ID" in o:
            piece = mount(chamber,o,anchors["P"])
            piece.modifiers.clear()
            if o.name.startswith("Decke "):
                piece.display_type = "WIRE"
                piece.hide_render = True
            if o.name.startswith("Boden "):
                edge = [piece.location+v.co for v in piece.data.vertices]
                line(seams,"Fuge · Boden",edge+[edge[0]],ink,.009).parent = anchors["P"]
        if o.get("Objekt-ID","").startswith("eg.giza.khufu.kc.roof.b") and o.type=="CURVE":
            tick = mount(chamber,o,anchors["P"])
            tick.data.bevel_depth = .019
            for point in tick.data.splines[0].points:
                marker(seams,"Ende · Breite",point.co.xyz,.040,white).parent = anchors["P"]
    for tag,block in old.f.result["blocks"].items():
        mount(detail["KC"],old.f.scenes[1].objects["Front "+tag],anchors["KC"])
        pts = block["front"]
        line(seams,"Kante · "+tag,pts+[pts[0]],ink,.012).parent = anchors["KC"]
        if block["depth"] and not block["cropped"]:
            shell = mount(echo,old.f.scenes[3].objects["Profil "+tag],anchors["KC"])
            shell.display_type = "WIRE"
            verts = [v.co.copy() for v in shell.data.vertices]
            shell.data.clear_geometry()
            shell.data.from_pydata(verts,[(k,k+4) for k in range(4)],[])
            shell.data.update()
    for ob in old.scenes[0].objects:
        if "Objekt-ID" in ob:
            mount(detail["CH"],ob,anchors["CH"])
    for tag,pts in old.study["patches"].items():
        line(seams,"Giebelkante "+tag,pts+[pts[0]],ink,.012).parent = anchors["CH"]
    for tag,values in old.study["echoes"].items():
        line(seams,"Messlinie "+tag,values["front"],teal,.021).parent = anchors["CH"]
    for ob in old.scenes[3].objects:
        if "Objekt-ID" in ob:
            mount(detail["P23"],ob,anchors["P23"])
    for ob in roof.objects:
        if ob.type=="MESH" and "Objekt-ID" in ob:
            mount(detail["K26"],ob,anchors["K26"])
    for tag,pts in study["curves"].items():
        if tag!="roof":
            line(seams,"E · "+tag,pts,old.tide,.007).parent = anchors["K26"]
        for p in pts:
            marker(seams,"Querschnitt E",p,.012,teal).parent = anchors["K26"]
    for key,p in site["points"].items():
        if key=="GI.5":
            ob = mesh(detail["GP"],"W · Punkt GI.5",[p],[],teal)
            source(ob,"Goodman 2007 Tab. 3.1","Historische Festpunkthöhe","gpmp.2007.GI5")
            ob["Quelle"] = "https://www.academia.edu/36669448/"
            ob.parent = anchors["GP"]
            ob["Lage bestätigt"] = False
            ob["Einordnung"] = anchors["GP"]["Einordnung"]
        else:
            mount(detail["GP"],old.f.scenes[2].objects["Punkt "+key],anchors["GP"])
        size = .14 if key.startswith("S") else .83
        marker(detail["GP"],"GP · "+key,p,size,teal).parent = anchors["GP"]
    for side,points in site["plan"].items():
        for i,(x,y) in enumerate(points,1):
            o = old.scenes[2].objects[f"Spur {side}{i:02}"]
            mount(detail["PLAN"],o,anchors["PLAN"])
            marker(detail["PLAN"],"XY · "+side,(x,y,0),.128 if side=="S" else .455,amber).parent = anchors["PLAN"]
    for key,point in site["controls"].items():
        marker(detail["P"],"Feinmarke · "+key,point,.022,amber).parent = anchors["P"]
        mount(cards,b.site.objects["Station · "+key],anchors["P"])
    for a,z in b.controls["segments"]:
        mount(cards,b.site.objects[a+" / "+z],anchors["P"])
    half,top = b.half,b.apex
    base = [(-half,-half,0),(half,-half,0),(half,half,0),(-half,half,0)]
    for j,p in enumerate(base):
        edge = line(casing,"Idealgrat "+str(j),[p,(0,0,top)],grey,.116)
        edge.parent = anchors["P"]
        edge["Status"] = "Petrie §25 · idealisierte frühere Verkleidung"
    line(casing,"Grundquadrat",base+[base[0]],shadow,.11).parent = anchors["P"]
    for z in range(10,146,10):
        pts = [(x*(1-z/top),y*(1-z/top),z) for x,y,_ in base]
        line(cards,"Idealform · je 10 m",pts+[pts[0]],shadow,.048)
    for k in range(-6,7):
        for axis in (0,1):
            line(cards,"Raster 20 m",[(20*k,j,0) if axis else (j,20*k,0)
                                      for j in (-125,125)],grid if k else shadow,.06)
    O = Vector(b.meta["origin_m"])
    for k in (-1,1):
        for j in (-1,1):
            p = O+Vector((k*b.X,j*b.Y,0))
            line(cards,"Kammerhöhe",[p,p+Vector((0,0,b.H))],amber,.21)
    for h in (0,b.H):
        pts = [O+Vector((k*b.X,j*b.Y,h)) for k,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        line(cards,"Kammer · Umriss",pts+[pts[0]],amber,.21)
    for lab,verts in old.study["fits"].items():
        for i,j in north.EDGES:
            line(cards,"Modell "+lab,[verts[i],verts[j]],teal if lab=="Nagoya" else old.bronze,.105).parent = anchors["P23"]
    visible_at(cards,(1,))
    for name,p,aim,power,size,rgb in [
        ("Aufhellung",(-4,-18,46),O,490,5,(.63,.81,1)),
        ("Kammer",(-2,-12,51),O,1250,3,(1,.82,.62)),
        ("Ostlicht",(9,-10,49),O,800,3,(.67,.82,1)),
        ("Nord",(4,96,24),(7,91,20),1000,4,(1,.83,.68)),
        ("Giebel",(11,93,19),(7,91,21),220,3,(.62,.8,1)),
        ("Innen",(11,87,20),(7.2,91,21),330,3,(.65,.78,1)),
        ("Dach",(7.1,88,19.5),(7.2,88,22),150,1.5,(1,.74,.5)),
        ("Dachlicht",(7,85.6,19.8),(7.2,86,22),90,1.1,(.65,.85,1))]:
        light(studio,name,p,aim,power,size,rgb)
    views = [
        ("Gesamtmodell",(0,0,48),(550,214,155),391),
        ("Königskammer",O+Vector((0,0,2.7)),(4,-11,11),22.5),
        ("Nordgiebel",(7.3,91,20.05),(-3,19,3),15.9),
        ("Nordkorridor",(7.27,89,19.73),(6,-5,-6.8),18.6),
        ("Südseite",(-32.54,-114.6,.8),(0,-28,31),48)]
    for index,(title,target,offset,scale) in enumerate(views,1):
        guide = layer(f"15 · Blick {index}  |  {title}",s)
        cam = camera(s,studio,Vector(target)+Vector(offset),target,scale)
        cam.name = "Blick "+str(index)+" · "+title
        cam.data.display_size = .4
        cam.data.clip_end = Vector(offset).length+scale*.65
        s.timeline_markers.new(str(index)+" "+title,frame=index).camera = cam
        def label(t,x,y,size,mat=white,align="LEFT"):
            caption(guide,cam,t,x,y,size,mat,align)
        def pin(p,text,sub,dx,dy,tone):
            local = cam.rotation_euler.to_matrix().transposed()@(Vector(p)-Vector(target))
            x,y = local.x/scale,local.y/scale
            a = "LEFT" if dx>0 else "RIGHT"
            x1,y1 = x+dx,y+dy
            rule(guide,cam,x,y,x1,y1,tone,.00042)
            rule(guide,cam,x1,y1,x1+(.013 if dx>0 else -.013),y1,tone,.00042)
            x1 += .019 if dx>0 else -.019
            label(text,x1,y1+.004,.016,tone,a)
            label(sub,x1,y1-.017,.0128,white,a)
        label("G I Z A     /     0 4        +        C H E O P S",-.45,.269,.012,teal)
        label(title if index!=1 else "Die Pyramide",-.452,.218,.039)
        msg,sub = [
            ("230,35 m   ×   146,71 m","Mittlere Basis und rekonstruierte Höhe"),
            ("42 Sichtflächen   /   9 Deckenfelder","Bodenmitten aus zwei Epochen übereinandergelegt"),
            ("4 Blocknummern   /   3 Randfelder","Position im Bauwerk grob angenähert"),
            ("8 offene Dachfelder","Lage und Neigung versuchsweise angesetzt"),
            ("13 Messpaare   /   2015","Senkrechte Lage der Fußpunkte offen")][index-1]
        label(msg,.45,.26,.018,amber,"RIGHT")
        label(sub,.45,.231,.013,grey,"RIGHT")
        if index==1:
            pin(O+Vector((0,0,3)),"Königskammer","Boden   +42,99 m",-.127,.106,amber)
            pin((7.3,87,21),"Nordkorridor","Lage angenähert",.089,.128,teal)
            pin((-32,-114,1.5),"Südseite","Kantenpunkte",-.064,.072,teal)
            pin(site["controls"]["descending_end"],"Absteigender Gang","Ende der Schräge",-.031,.057,amber)
            label("Idealform   /   Linien im Abstand von 10 m",-.45,-.219,.013,grey)
        elif index==2:
            label("Deckenbreiten oben    /    Truhe in historischer Lage",-.45,-.214,.014,grey)
        elif index==3:
            label("Türkis    /    Ultraschallprofil H1",-.45,-.214,.014,teal)
        elif index==4:
            label("Blick von unten    /    Schnitt E in Türkis",-.45,-.214,.014,teal)
        else:
            label("Obere Außenkante",-.45,.113,.016,teal)
            label("13 gemessene Punkte",.45,.113,.014,grey,"RIGHT")
            label("XY auf Zeichenebene",.45,-.12,.014,grey,"RIGHT")
            for k,point in zip((f"S{i:02}" for i in range(1,14)),site["plan"]["S"]):
                a=world.xyz(site["frames"]["GP"],site["points"][k])
                b0=world.xyz(site["frames"]["PLAN"],[*point,0])
                line(guide,"Paar · "+k,[a,b0],shadow,.022)
            label("Abgeleiteter Grundriss",-.45,-.12,.016,amber)
        rule(guide,cam,-.45,-.242,.45,-.242,shadow,.00045)
        for j,(name,u) in enumerate(zip(("Bauwerk","Kammer","Giebel","Korridor","Südseite"),
                                         (-.45,-.31,-.17,-.05,.083)),1):
            label(str(j).zfill(2)+"   "+name,u,-.271,.0145,teal if j==index else grey)
        label("Pfeiltasten   /   Ansicht wechseln",.45,-.271,.013,white,"RIGHT")
        visible_at(guide,(index,))
    s.frame_set(1)
    s.camera = s.timeline_markers[0].camera
    return s


roof = elevations()
cross = section()
s = assembly(roof)
# Labels are read directly by the camera. Do not send light samples towards them.
for mat in bpy.data.materials:
    if mat.use_nodes and any(n.type=="EMISSION" for n in mat.node_tree.nodes):
        mat.cycles.emission_sampling = "NONE"
earth = map_view.build()
for code,path in [("13 START","docs/stand.md"),("14 BAUWERK","docs/bauwerk.md"),
                  ("15 DACH","docs/dach.md"),("16 GEGENPROBE","docs/gegenprobe.md"),
                  ("17 GLOBUS","docs/globus.md"),("18 Welt.json","data/world.v1.json"),
                  ("19 Dach.json","data/corridor.v1.json")]:
    bpy.data.texts.new(code).write((ROOT/path).read_text(encoding="utf-8"))
bpy.data.texts.new("20 Ortsprüfung.json").write(json.dumps([atlas,report,globe.report()],ensure_ascii=False,indent=2))
bpy.context.window.scene = s
s.frame_set(1)
bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        sp = area.spaces.active
        if area.type=="VIEW_3D":
            sp.use_local_camera = False
            sp.camera = s.camera
            sp.clip_end = 2500
            sp.clip_start = .015
            sp.shading.color_type = "MATERIAL"
            sp.shading.light = "FLAT"
            sp.shading.background_type = "VIEWPORT"
            sp.shading.background_color = (.009,.019,.032)
            sp.overlay.show_overlays = False
            sp.region_3d.view_distance = 325
            sp.region_3d.view_location = (0,0,48)
            sp.region_3d.view_rotation = s.camera.rotation_euler.to_quaternion()
            sp.region_3d.view_perspective = "CAMERA"
            sp.region_3d.view_camera_zoom = 14
        elif area.type=="TEXT_EDITOR":
            sp.text = bpy.data.texts["13 START"]
bpy.ops.wm.save_as_mainfile(filepath=str(b.out/"GIZA-04.blend"),compress=True)
if "--" in sys.argv:
    for flag in sys.argv[sys.argv.index("--")+1:]:
        n,_,view = flag.removesuffix("test").partition("-")
        current = [s,roof,cross,earth][int(n)-15]
        current.frame_set(int(view or 1))
        if flag.endswith("test"):
            current.render.resolution_percentage = 52
            current.cycles.samples = 9
        current.render.filepath = str(b.out/("GIZA-"+flag+".png"))
        bpy.ops.render.render(write_still=True,scene=current.name)
