"""Build GIZA 02. Use Blender background mode with factory startup, never auto-exec input files."""
import sys
import json
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from giza.stones import BOOK, load, evaluate, report
from blender import build as b
from blender.build import (layer, obj, mesh, line, camera, light, caption, paint,
                           granite, source, teal, amber, white, grey, stone)

raw = load(BOOK)
result = evaluate(raw)
meta = report()
ink = paint("Graphit · Kontur",(.004,.008,.012),1)
grid = paint("Raster · Hintergrund",(.027,.064,.076),1)
shadow = paint("Raster · Teilung",(.072,.145,.16),1)
patina = paint("Messpunkte · Rand",(.023,.16,.17),1)
gilt = paint("Messpunkte · Kern",(1,.44,.085),2.1)

def scene(name,frame):
    s = bpy.data.scenes.new(name)
    s.unit_settings.system = "METRIC"
    s.unit_settings.scale_length = 1
    s.unit_settings.length_unit = 'METERS'
    s.render.engine = "CYCLES"
    s.cycles.samples = 48
    s.cycles.max_bounces = 3
    s.cycles.sample_clamp_indirect = 2
    s.cycles.use_denoising = False
    s.render.resolution_x,s.render.resolution_y = 1920,1200
    s.render.resolution_percentage = 100
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.world = bpy.data.worlds.new(name)
    s.world.use_nodes = True
    s.world.node_tree.nodes["Background"].inputs[0].default_value = (.009,.019,.032,1)
    s["Freigabe 3D-Befund"] = False
    s["Lokales System"] = raw[frame]["frame"]
    s["Steinregister"] = meta["source_sha256"]
    s["Hinweis"] = "Eigener Messrahmen, keine Georeferenz. Texteditor > 04 STEINE."
    return s


def record(ob,key,station,detail,code,kind):
    ref = raw["sources"][key]
    source(ob,key+" · "+station,detail,code)
    ob["Kampagne"] = ref["campaign"]
    ob["Quelle"] = ref["doi"]
    ob["Darstellung"] = kind
    ob["Modellstand"] = raw["as_of"]
    ob["Ortsgenauigkeit"] = "unbekannt"
    return ob


def marker(col,name,xyz,r,mat):
    data = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r)
    bm.to_mesh(data)
    bm.free()
    pin = obj(col,name,data)
    pin.location = xyz
    pin.data.materials.append(mat)
    pin.visible_shadow = pin.visible_diffuse = pin.visible_glossy = False
    pin["Status"] = "Symbol · Radius frei"
    return pin


def rule(col,cam,x,y,u,v,material=grid,r=.0006):
    scale=cam.data.ortho_scale
    ob=line(col,"Legende",[(s*scale,t*scale,-.26*scale) for s,t in ((x,y),(u,v))],material,r*scale)
    ob.parent=cam
    ob["Status"]="Diagramm"
    return ob


def dashes(col,key,a,b,material,r,n):
    a,b=Vector(a),Vector(b)
    for k in range(n):
        line(col,key,[a.lerp(b,k/n),a.lerp(b,(k+.52)/n)],material,r)


def chevrons():
    s=scene("05  |  Nordgiebel · vier Steine","chevron")
    c=layer("50  |  Kalkstein · Ausschnitte",s)
    borders=layer("51  |  Fugen und Schnittgrenzen",s)
    check=layer("52  |  Profile · Fugenpunkte",s)
    guide=layer("53  |  Raster und Beschriftung",s)
    studio=layer("54  |  Kamera und Licht",s)
    mid=Vector((1.66,0,1.58))
    cam=camera(s,studio,mid+Vector((0,21,0)),mid,11.7)
    s.cursor.location=(0,0,1.4)
    for i in range(-6,7):
        line(guide,"Raster x",[(i/2,-.18,-1.69),(i/2,-.18,4.81)],grid,.0036)
    for i in range(-3,10):
        line(guide,"Raster y",[(-3.1,-.18,i/2),(3.1,-.18,i/2)],grid,.0036)
    # Diagram coordinates are not relief. No solidify, displacement or bevel.
    for i,(tag,verts) in enumerate(result["north"]["patches"].items()):
        tone=[(.50,.37,.229),(.40,.30,.207),(.46,.29,.154),(.57,.424,.29)][i]
        material=granite("Kalkstein · Illustration "+tag,tone,.39,.91)
        for node in material.node_tree.nodes:
            if node.type=="BUMP":
                node.inputs["Distance"].default_value=.006
                node.inputs["Strength"].default_value=.28
        ob=mesh(c,tag+" · Giebel "+str(i+1),verts,[tuple(range(len(verts)))],material)
        record(ob,"E23","Abb. 1c, 2d · Block "+str(i+1),
               "Planare Teilansicht · Tiefe, Relief und Rand außerhalb des Fensters offen",
               "chevron."+tag,"Ausschnitt")
        ob["Rahmen"]=s["Lokales System"]
        for a,bp in zip(verts,verts[1:]+verts[:1]):
            u,v=[Vector(p)+Vector((0,.018,0)) for p in (a,bp)]
            cropped = (abs(u.x-v.x)<1e-5 and abs(abs(u.x)-2.3)<1e-5 or
                       abs(u.z-4.75)<1e-5 and abs(v.z-4.75)<1e-5)
            if cropped:
                dashes(borders,"Bildrand",u,v,gilt,.020,max(5,round((u-v).length*6)))
            else:
                line(borders,"Zeichnungskante",[u,v],ink,.014)
    light(studio,"Streiflicht",(5,1.8,7),(0,0,1.8),610,3.8,(1,.83,.62))
    light(studio,"Himmel",(-2,3.8,1.3),(0,0,2),285,4.2,(.70,.84,1))
    # Crosshairs indicate coordinates reported in the paper. Neither the fronts
    # nor the check points are moved to make them match.
    for k,(x,y) in raw["chevron"]["cross_checks_m"].items():
        marker(check,k+" · Rand",(-x,.055,y),.066,ink)
        dot=marker(check,k,(-x,.112,y),.039,teal)
        dot["Profil XY m"]=[x,y]
        dot["Abweichung Zeichnung mm"]=meta["delta_mm"][k]
        dot["Status"]="Messprofil · Symbol vor die Fläche gesetzt"
        dot["Quelle"]=raw["sources"]["S25"]["doi"]
        line(check,k+" · Teilstrich",[(-x-.08,.09,y),(-x+.08,.09,y)],teal,.009)
        line(check,k+" · Teilstrich",[(-x,.09,y-.08),(-x,.09,y+.08)],teal,.009)
    for k,(x,z) in enumerate(((-1.27,3.11),(1.27,3.11),(-1.62,.35),(1.62,.35)),1):
        marker(guide,"Nummer "+str(k),(-x,.055,z),.168,ink)
        caption(guide,cam,"0"+str(k),(mid.x+x)/11.7,(z-mid.z)/11.7,.0148,white,"CENTER")
    def label(t,x,y,size,mat=white,align="LEFT"):
        caption(guide,cam,t,x,y,size,mat,align)
    label("G I Z A     /     0 2       +       C H E O P S",-.453,.261,.012,teal)
    label("Nordgiebel",-.456,.202,.048)
    label("Vier Kalksteinblöcke",-.453,.152,.021)
    label("Nordseite   /   2020–2022",-.453,.119,.015,grey)
    rule(guide,cam,-.453,.079,-.198,.079,shadow)
    label("F U G E N P U N K T E",-.453,.041,.013,teal)
    label("Zeichnung minus Profil",-.453,.009,.016)
    for k,(key,value) in enumerate(meta["delta_mm"].items()):
        y=-.03-.032*k
        label(key,-.453,y,.016,teal)
        label("X" if k<2 else "Y",-.399,y,.015,grey)
        label(("%+.1f mm"%value).replace(".",","),-.235,y,.017,white,"RIGHT")
    rule(guide,cam,-.453,-.133,-.198,-.133,shadow)
    label("Orange markiert den Bildrand.",-.453,-.166,.015,amber)
    label("Die Tiefe bleibt offen.",-.453,-.195,.015,grey)
    label("Elkarmoty et al. 2023    /    Schumacher et al. 2025",-.453,-.268,.012,grey)
    x=.105
    rule(guide,cam,x,-.247,x+1/11.7,-.247,white,.001)
    for t in (x,x+1/11.7):
        rule(guide,cam,t,-.252,t,-.242,white,.0009)
    label("1 m",x+1/23.4,-.269,.013,white,"CENTER")
    return s


def masonry(depths):
    prefix="8" if depths else "6"
    s=scene("08  |  Tiefenstudie · Ultraschall" if depths else
            "06  |  Königskammer · Sichtflächen","chamber")
    cols={k:layer(prefix+str(i)+"  |  "+side,s) for i,(k,side) in
          enumerate(zip("NWES",["Nordwand","Westwand","Ostwand","Südwand"]))}
    joints=layer(prefix+"4  |  Konturen zur Orientierung",s)
    guide=layer(prefix+"5  |  Beschriftung",s)
    studio=layer(prefix+"6  |  Kamera und Licht",s)
    target=Vector((5.235,-2.62,1.0))
    eye=target+Vector((9,-21,23) if depths else (8,-20,17))
    cam=camera(s,studio,eye,target,22.8 if depths else 17.65)
    s.cursor.location=target
    light(studio,"Seitenlicht",(15,-11,2.4),target,1300,7,(1,.82,.62))
    light(studio,"Diffuse Aufhellung",(4,-2,-4),target,385,6,(.7,.83,1))
    light(studio,"Kalklicht",(-1,-6,9),target,1980,5,(1,.83,.68))
    light(studio,"Himmel",(12,3,7),target,1500,6,(.65,.83,1))
    light(studio,"Randlicht",(5,-11,4),target,600,4,(1,.85,.7))
    turquoise=granite("Türsturz · Hervorhebung "+prefix,(.092,.42,.42),.85,.56)
    tunnel=granite("Studie · Anschnitt "+prefix,(.116,.073,.056),1.2,.65)
    for i,(tag,value) in enumerate(result["blocks"].items()):
        side=value["side"]
        col=cols[side]
        corners=[Vector(v) for v in value["front"]]
        depth=value["depth"] if depths and not value["cropped"] else None
        color=turquoise if tag=="Monolith" else stone[(i*5+i//3)%6]
        faces=[(0,1,2,3)]
        verts=corners[:]
        # An interpretive layer only. Do not invent a back, an underground base
        # or a full stone at a masked profile. The front plane stays fixed.
        if depth:
            offset=(corners[1]-corners[0]).cross(corners[3]-corners[0]).normalized()*-depth
            verts.extend([v+offset for v in corners])
            faces += [(3,2,6,7),(0,3,7,4),(2,1,5,6)]
            if value["layer"]==2:
                faces.append((1,0,4,5))
        elif tag=="Monolith":
            # The vertical section in Fig. 8 shows the soffit over the door.
            verts.extend(Vector(v) for v in [(9.42,0,1.08),(9.42,1.34,1.08),(10.47,1.34,1.08)])
            faces=[(0,4,1,2,3),(1,4,5,6)]
        name=("Profil " if depths else "Front ")+tag
        ob=mesh(col,name,verts,faces,color)
        record(ob,"M26",f'Abb. 8, {value["fig"]}c, Tab. 3 · '+tag,
               "Rechtwinklige Annäherung am Echo, Rückfläche offen" if depth else
               "Nominelle Sichtfläche, nur der Sturz enthält die Untersicht über dem Durchgang",
               "kc.M26."+tag,"Interpretation" if depth else "Sichtfläche")
        ob["Rahmen"]=s["Lokales System"]
        ob["Block"]=tag
        ob["Ausschnitt"]=value["cropped"]
        ob["Tiefe Tabelle mm"]=str(value["table"] or "offen")
        ob["Tiefe Abb. mm"]=str(value["drawing"] or "offen")
        ob["Tiefenmodell"]=bool(depth)
        if depth:
            ob["Tiefe m"]=depth
        if tag=="Monolith":
            ob["Laserabgleich"]="Echo 1,34 m. Abweichung zur Lasermessung höchstens 30 mm."
        if depths and not depth:
            ob.data.materials[0]=tunnel
        for a,q in zip(corners,corners[1:]+corners[:1]):
            line(joints,"Sichtkante",[a,q],ink,.013)
        if depth:
            line(joints,"Tiefenprofil",[corners[3],verts[7],verts[6],corners[2]],ink,.012)
        if value["cropped"]:
            line(joints,"Maskierung",[corners[3],corners[2]],amber,.017)
    title="Steintiefen" if depths else "Königskammer"
    caption(guide,cam,"G I Z A     /     0 2        +        "+("0 8" if depths else "0 6"),-.454,.264,.013,teal)
    caption(guide,cam,title,-.456,.223,.033)
    caption(guide,cam,"36 angenäherte Tiefen" if depths else "42 einzelne Sichtflächen",.455,.259,.021,white,"RIGHT")
    caption(guide,cam,"Ultraschall   /   Modell" if depths else "Maßketten   /   Innenansicht",.455,.227,.015,grey,"RIGHT")
    caption(guide,cam,"Türkis   /   Türsturz",-.455,-.244,.016,teal)
    caption(guide,cam,"3,11 × 2,38 m    /    Tiefe ca. 1,34 m",-.455,-.272,.014)
    caption(guide,cam,"Maier et al. 2026    /    Aufnahmen 2022",.455,-.272,.013,grey,"RIGHT")
    caption(guide,cam,"Rückseiten offen" if depths else "Orange   /   Ausschnitt am Schacht",.455,-.241,.015,amber,"RIGHT")
    return s


def plateau():
    s=scene("07  |  Plateau · GPMP 2015","base")
    c=layer("70  |  Oberkante Süd · Messpunkte",s)
    control=layer("71  |  Vermessungsmarken",s)
    guide=layer("72  |  Raster und Beschriftung",s)
    studio=layer("73  |  Kamera",s)
    scale=500
    cam=camera(s,studio,(-83,0,500),(-83,0,0),scale)
    s.cursor.location=(-32,-114,1.94)
    # Display grid behind the marks. There is deliberately no ground mesh.
    for j in range(-120,121,10):
        for axis in (0,1):
            line(guide,"Raster 10 m",[(j,k,-5) if axis else (k,j,-5) for k in (-120,120)],
                 shadow if j==0 else grid,.25 if not j else .13)
    for k,p in result["points"].items():
        is_control=k in raw["base"]["controls"]
        # The evidence itself is a single vertex. Marker sizes are cosmetic.
        pin=mesh(control if is_control else c,"Punkt "+k,[p],[],teal if is_control else amber)
        record(pin,"D15","Tab. 1 · "+k if is_control else "Supplement Süd · Zeile "+str(int(k[1:])),
               "Kontrollmarke" if is_control else "Punkt an der oberen Außenkante",
               "gpmp.2015."+k,"Punkt")
        pin["Rahmen"]=s["Lokales System"]
        pin["N E H mm"]=raw["base"]["controls"][k] if is_control else raw["base"]["south"][int(k[1:])-1]
        if is_control:
            marker(guide,"Festpunkt "+k,p,2.1,teal)
            x,y=(p[0]+83)/scale,p[1]/scale
            caption(guide,cam,k,x,y+(.021 if y>0 else -.022),.014,teal,"CENTER")
        else:
            marker(guide,"Oberkante "+k,p,.86,gilt)
    def label(t,x,y,size,mat=white):
        caption(guide,cam,t,x,y,size,mat)
    label("G I Z A     /     0 2       +       G P M P",-.455,.264,.012,teal)
    label("Am Fuß der",-.458,.204,.039)
    label("Pyramide",-.458,.162,.039)
    label("Vermessung   /   2015",-.454,.114,.016,grey)
    rule(guide,cam,-.455,.08,-.14,.08,shadow)
    label("04   Festpunkte",-.455,.04,.019,teal)
    label("13   Punkte an der Südkante",-.455,.003,.019,amber)
    label("Höhen über dem Meeresspiegel",-.455,-.048,.014,grey)
    label("61,927 bis 61,946 m",-.455,-.083,.022)
    label("38,356 m in Ost-West-Richtung",-.455,-.123,.015)
    # A second scale on the camera overlay exposes the 19 mm height range.
    # This is a scatterplot only. No interpolation between points.
    rule(guide,cam,-.455,-.146,-.15,-.146,grid)
    rule(guide,cam,-.455,-.198,-.15,-.198,grid)
    for k,p in result["points"].items():
        if k.startswith("S"):
            px=-.452+.30*(p[0]+51.736)/38.356
            py=-.194+.044*(p[2]-1.927)/.019
            rule(guide,cam,px,py-.0023,px,py+.0023,amber,.0016)
    label("West     /     Höhenprofil überhöht      /     Ost",-.455,-.216,.013,grey)
    label("Raster 10 m    /    Norden oben",-.455,-.26,.014,grey)
    label("Dash und Paulson   /   GDFS 2015",.066,-.28,.013,grey)
    label("Keine Geländeoberfläche",.129,.278,.014,grey)
    return s


scenes=[chevrons(), masonry(False), plateau(), masonry(True)]
for key,file in [("04 STEINE",ROOT/"docs/steine.md"),("05 Steinregister.json",BOOK)]:
    bpy.data.texts.new(key).write(file.read_text(encoding="utf-8"))
bpy.data.texts.new("06 Kontrollen.json").write(json.dumps(meta,indent=2,ensure_ascii=False))
bpy.context.window.scene=scenes[0]
bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=="VIEW_3D":
            sp=area.spaces.active
            sp.camera=scenes[0].camera
            sp.region_3d.view_distance=9
            sp.region_3d.view_location=(1.66,0,1.58)
            sp.region_3d.view_rotation=scenes[0].camera.rotation_euler.to_quaternion()
            sp.region_3d.view_perspective="CAMERA"
        elif area.type=="TEXT_EDITOR":
            area.spaces.active.text=bpy.data.texts["04 STEINE"]

if __name__=="__main__":
    bpy.ops.wm.save_as_mainfile(filepath=str(b.out/"GIZA-02.blend"),compress=True)
    if "--" in sys.argv:
        for which in sys.argv[sys.argv.index("--")+1:]:
            s=scenes[int(which[0])-5]
            if "test" in which:
                s.render.resolution_percentage=52
                s.cycles.samples=6
            s.render.filepath=str(b.out/("GIZA-"+which+".png"))
            bpy.ops.render.render(write_still=True,scene=s.name)
