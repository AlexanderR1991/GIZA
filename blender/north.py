"""Generate GIZA 03 from source data, without opening the historical binaries."""
import sys
import json
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from giza import north, baselines, nfc
from giza.model import load
from blender import field as f
from blender.field import (scene, record, marker, rule, dashes, grid, shadow, ink, gilt,
                           layer, mesh, line, camera, light, caption, paint, granite,
                           source, teal, amber, white, grey)

raw = load(north.BOOK)
study = north.evaluate(raw)
meta = north.report()
nfc_data = load(nfc.BOOK)
nfc_result = nfc.evaluate(nfc_data)
nfc_meta = nfc.report()
survey = baselines.evaluate(load(baselines.BOOK))
base_meta = baselines.report()
bronze = paint("Messband · Orange",(.68,.24,.055),1.25)
tide = paint("Messband · Türkis",(.02,.38,.38),1.35)
outline = paint("Giebel · Außenlinie",(.30,.40,.45),.9)
rose = paint("Vergleich · Abweichung",(1,.16,.085),2)


def sheet(s, prefix, target, offset, scale, system):
    s["Lokales System"]=system
    s["Prüfsumme"]=({"11":base_meta,"13":nfc_meta,"14":nfc_meta}.get(prefix,meta))["source_sha256"]
    s["Hinweis"]="Lokale Studie. Keine Einpassung. Texteditor > 07 NORDFRONT."
    guide=layer(prefix+"  |  Legende und Raster",s)
    studio=layer(prefix+"  |  Kamera und Licht",s)
    cam=camera(s,studio,Vector(target)+Vector(offset),target,scale)
    def label(t,x,y,size,mat=white,align="LEFT"):
        caption(guide,cam,t,x,y,size,mat,align)
    return guide,studio,cam,label


def edges(col, name, verts, pairs, mat):
    """Geometry of evidence. A display curve can be hidden without losing the vertices."""
    ob=mesh(col,name,verts,[],mat)
    ob.data.clear_geometry()
    ob.location=(0,0,0)
    ob.data.from_pydata(verts,pairs,[])
    ob.data.update()
    return ob


def gable():
    s=scene("09  |  Nordfront · Konturen","chevron")
    c=layer("09a  |  Vier Giebelblöcke",s)
    adj=layer("09b  |  Drei Felder ohne Blockzuordnung",s)
    seg=layer("09c  |  Einzelne Linien ohne Füllung",s)
    inked=layer("09d  |  Zeichnung und Schnittgrenzen",s)
    cross=layer("09e  |  Messlinie H1",s)
    tx,tz,scale=2.04,1.52,13.4
    guide,studio,cam,label=sheet(s,"09",(tx,0,tz),(0,22,0),scale,raw["frame"])
    s.cursor.location=(0,0,1.4)
    for i in range(-6,7):
        line(guide,"Raster x",[(i/2,-.12,-1.95),(i/2,-.12,4.95)],grid,.0036)
    for i in range(-3,10):
        line(guide,"Raster y",[(-3.45,-.12,i/2),(3.45,-.12,i/2)],grid,.0036)
    for tag,verts in study["segments"].items():
        ob=edges(seg,"Linie "+tag,verts,[(0,1)],outline)
        record(ob,"E23","Abb. 2d · "+tag,"Strich ohne Flächenzuweisung",
               "chevron.path."+tag,"Linie")
        ob["Rahmen"]=raw["frame"]
        line(inked,"Nebenlinien",verts,outline,.009)
    tones=[(.54,.40,.255),(.44,.30,.175),(.45,.295,.168),(.59,.435,.291),
           (.16,.235,.25),(.22,.31,.32),(.10,.19,.205)]
    labels=[(-1.3,2.88),(1.3,2.88),(-1.58,.40),(1.58,.40),
            (-2.03,4.383),(1.75,4.157),(2.28,4.56)]
    for (tag,verts),tone,(u,v) in zip(study["patches"].items(),tones,labels,strict=True):
        known=tag in north.FRONT
        material=granite("Aufriss · "+tag,tone,.43,.89)
        for node in material.node_tree.nodes:
            if node.type=="BUMP":
                node.inputs["Distance"].default_value=.007
                node.inputs["Strength"].default_value=.32
        ob=mesh(c if known else adj,"Nord · "+tag,verts,[tuple(range(len(verts)))],material)
        record(ob,"E23","Abb. 1c, 2d · "+tag,
               "Lokaler Aufriss, keine Tiefe" if known else "Teilfeld ohne Stein-ID",
               "chevron."+("" if known else "field.")+tag,"Teilansicht")
        ob["Rahmen"]=s["Lokales System"]
        ob["Projektionsfläche m²"]=study["area_m2"][tag]
        ob["Blockzuordnung"]=known
        for p,q in zip(verts,verts[1:]+verts[:1]):
            a,b=(Vector(point)+Vector((0,.019,0)) for point in (p,q))
            if (abs(a.x-b.x)<1e-5 and abs(abs(a.x)-3.45)<1e-5 or
                    abs(a.z-4.95)<1e-5 and abs(b.z-4.95)<1e-5):
                dashes(inked,"Bildausschnitt",a,b,bronze,.024,max(3,round((a-b).length*8)))
            else:
                line(inked,"Kontur",[a,b],ink,.014)
        marker(guide,"Schild "+tag,(-u,.071,v),.172 if known else .126,ink)
        label(tag[-1],(tx+u)/scale,(v-tz)/scale,.016 if known else .0128,
              white if known else teal,"CENTER")
    # H1 lies on the published profile. A thin overlay prevents z-fighting.
    for key,echo in study["echoes"].items():
        a,b=[Vector(v)+Vector((0,.04,0)) for v in echo["front"]]
        line(cross,"H1 · Rand "+key,[a,b],ink,.023)
        line(cross,"H1 · "+key,[a+Vector((0,.026,0)),b+Vector((0,.026,0))],teal,.011)
        marker(cross,"H1 · Ende "+key,a if key=="CH3" else b,.034,teal)
    light(studio,"Streiflicht",(4,2.9,7),(0,0,1.8),815,4,(1,.85,.66))
    light(studio,"Himmel",(-2,4.1,2.3),(0,0,2),346,5,(.70,.84,1))
    label("G I Z A     /     0 3       +       C H E O P S",-.456,.264,.012,teal)
    label("Nordfront",-.459,.203,.052)
    label("Der Giebel über dem Eingang",-.455,.151,.018)
    label("Aufriss    /    2020–2022",-.455,.117,.015,grey)
    rule(guide,cam,-.455,.08,-.16,.08,shadow)
    for y,key,title,mat in [(.038,"1 – 4","Giebelblöcke",white),
                            (-.005,"A – C","Benachbarte Flächen",teal),
                            (-.048,"H1","Schnitt in Szene 10",teal)]:
        label(key,-.455,y,.016,mat)
        label(title,-.383,y,.017)
    rule(guide,cam,-.455,-.089,-.16,-.089,shadow)
    label("Orange markiert den Bildrand.",-.455,-.13,.016,amber)
    label("Die Lücken bleiben offen.",-.455,-.162,.016,grey)
    label("Elkarmoty et al.    /    2023    /    Abb. 2d",-.455,-.265,.0125,grey)
    x=tx/scale-.5/scale
    rule(guide,cam,x,-.269,x+1/scale,-.269,white,.001)
    for t in (x,x+1/scale):
        rule(guide,cam,t,-.274,t,-.264,white,.0009)
    label("1 m",x+1/scale+.013,-.269,.013)
    return s


def profile():
    s=scene("10  |  Schnitt H1 · Zwei Lesarten","chevron")
    c=layer("10a  |  E23 · Tiefenbereiche",s)
    alternate=layer("10b  |  Anhang A · andere Zuordnung",s)
    symbols=layer("10c  |  Signale und Hilfslinien",s)
    scale=3.84
    guide,_,cam,label=sheet(s,"10",(0,-.485,1.40),(0,0,9),scale,raw["frame"])
    s.cursor.location=(0,0,1.4)
    # Seen from above. East at right, stone 4 therefore appears on the left.
    label("G I Z A     /     0 3       +       P R O F I L    H 1",-.452,.267,.012,teal)
    label("Wie tief reicht der Stein?",-.455,.215,.040)
    label("Blick von oben    /    Nordseite oben",.448,.263,.014,grey,"RIGHT")
    label("Höhe im Aufriss   +1,40 m",.448,.215,.0155,teal,"RIGHT")
    def h(z):
        return (.485-z)/scale
    for i in range(-15,16):
        line(guide,"Raster",[(i/10,j,1.36) for j in (0,-1)],shadow if i%5==0 else grid,.0012)
    for i in range(11):
        line(guide,"Raster",[(j,-i/10,1.36) for j in (-1.5,1.5)],grid,.0012)
        if i%2==0:
            label(("%0.1f"%(.1*i)).replace(".",","),-.404,h(.1*i),.012,grey,"RIGHT")
    label("Tiefe / m",-.404,.158,.012,grey,"RIGHT")
    for key,e in study["echoes"].items():
        axis=e["main"][0]
        u=.75/scale if axis>0 else -.75/scale
        near,far=raw["echoes"][key][1]
        label("BLOCK  "+key[-1],u,.156,.016,white,"CENTER")
        label("ECHO     "+str(round(near*100))+"–"+str(round(far*100))+" cm",u,h(.40),.018,teal,"CENTER")
        for field in ("front","near","far","main","alternative"):
            is_alt=field=="alternative"
            points = [e[field]] if field in ("main","alternative") else e[field]
            ob=edges(alternate if is_alt else c,"H1 · "+key+" · "+field,
                     points,[(0,1)] if len(points)>1 else [],rose if is_alt else teal)
            ref="Anhang A" if is_alt else "§3.2, Abb. 7 und 9"
            record(ob,"E23",ref,"Profilbereich oder Vergleichswert, keine flächige Rückseite",
                   "chevron.H1."+key+"."+field,"Tiefenvergleich")
            ob["Rahmen"]=raw["frame"]
            ob["Referenzblock"]=key
            if len(points)>1:
                line(symbols,"Tiefenmarke",points,white if field=="front" else teal,.004)
            else:
                marker(alternate if is_alt else symbols,"Vergleich · "+field,
                       points[0],.022,rose if is_alt else teal)
        for j in range(1,38):
            dx=j/38*1.5*(1 if axis>0 else -1)
            line(symbols,"Schraffur",[(dx,-d,1.39) for d in (near,far)],tide,.0017)
        line(symbols,"Differenz",[e["main"],e["alternative"]],rose,.003)
        label(("80 cm" if axis>0 else "87 cm")+" im Anhang",u,-.157,.015,rose,"CENTER")
    rule(guide,cam,-.452,-.192,.452,-.192,shadow)
    label("Haupttext   /   Ultraschall",-.452,-.222,.017,teal)
    label("Die Bänder zeigen den Bereich der Echos.",-.452,-.26,.0145,grey)
    label("Anhang A   /   Simulation",.03,-.222,.017,rose)
    label("Die Tiefen sind den Blöcken umgekehrt zugeordnet.",.03,-.26,.0145,grey)
    return s


def traces():
    s=scene("11  |  Fußlinien · Vier Seiten","base")
    scale=500
    guide,_,cam,label=sheet(s,"11",(-82,0,0),(0,0,500),scale,"GPMP-2015 / XY")
    pins=layer("11e  |  Symbole der Spuren",s)
    for i in range(-12,13):
        for j in (0,1):
            line(guide,"Raster",[(i*10,t,-2) if j==0 else (t,i*10,-2) for t in (-120,120)],
                 grid if i else shadow,.11 if i else .21)
    label("G I Z A     /     0 3       +       G P M P",-.45,.26,.012,teal)
    label("84 Spuren",-.453,.204,.044)
    label("Vermessung am Fuß der Pyramide",-.45,.156,.016)
    label("2015    /    Ebene ohne Höhen",-.45,.124,.014,grey)
    rule(guide,cam,-.45,.091,-.147,.091,shadow)
    label("Seite",-.45,.06,.014,grey)
    label("Punkte",-.307,.06,.014,grey)
    label("Abweichung",-.147,.06,.014,grey,"RIGHT")
    for idx,(key,group) in enumerate(survey.items()):
        title={"N":"Nord","E":"Ost","W":"West","S":"Süd"}[key]
        color=gilt if key=="S" else teal
        col=layer("11"+"abcd"[idx]+"  |  "+title+" · Lagepunkte",s)
        for k,(x,y) in enumerate(group["points"],1):
            tag=key+("%02d"%k)
            pin=mesh(col,"Spur "+tag,[(x,y,0)],[],color)
            record(pin,"D15",f"Supplement · {title}, Zeile {k}",
                   "Rückrechnung auf den Fuß" if key=="S" else "Hinweis auf Fußlinie",
                   "gpmp.2015.foot."+tag,"Planpunkt")
            pin["Rahmen"]=s["Lokales System"]
            pin["Höhe bekannt"]=False
            pin["Rückrechnung"]=key=="S"
            pin["XY m"]=[x,y]
            marker(pins,"Zeichen "+tag,(x,y,0),1.04,color)
        v=.023-.035*idx
        label(title,-.45,v,.0165,color)
        label(str(len(group["points"])),-.306,v,.0165)
        label(("%.1f mm"%group["max_mm"]).replace(".",","),-.147,v,.0165,white,"RIGHT")
    rule(guide,cam,-.45,-.113,-.147,-.113,shadow)
    label("Größter Abstand zur Geraden",-.45,-.144,.0145,grey)
    label("entlang der Querachse",-.45,-.168,.0145,grey)
    label("Südwerte sind zurückgerechnet.",-.45,-.209,.015,amber)
    label("Dash und Paulson   /   GDFS 2015",-.45,-.265,.0125,grey)
    label("NORD    /    16",.164,.266,.013,teal,"CENTER")
    label("SÜD    /    13",.164,-.266,.013,amber,"CENTER")
    label("W",-.093,0,.014,teal,"CENTER")
    label("O",.423,0,.014,teal,"CENTER")
    rule(guide,cam,.114,.037,.214,.037,grey,.0008)
    for t in (.114,.164,.214):
        rule(guide,cam,t,.032,t,.042,grey,.0008)
    label("50 m",.164,.062,.013,grey,"CENTER")
    label("Raster 10 m",.164,.014,.013,grey,"CENTER")
    return s


def corridor():
    s=scene("12  |  Nordkorridor · Zwei Messungen","chevron")
    m=raw["muon"]
    guide,_,cam,label=sheet(s,"12",(0,-5,1.6),(10.2,5.9,5.2),16.7,m["frame"])
    s.cursor.location=(0,-5,1.85)
    label("G I Z A     /     0 3       +       M Y O N E N",-.45,.264,.012,teal)
    label("Der Nordkorridor",-.453,.211,.041)
    label("Ein Hohlraum   /   Zwei Schätzungen",.449,.261,.016,white,"RIGHT")
    label("Horizontaler Vergleich   ·   Raster 1 m",.449,.226,.014,grey,"RIGHT")
    for x in range(-2,3):
        line(guide,"Meter",[(x,y,0) for y in (0,-11)],shadow if x==0 else grid,.006)
    for i in range(12):
        line(guide,"Meter",[(x,-i,0) for x in (-2,2)],grid,.006)
    for k,(lab,points) in enumerate(study["fits"].items()):
        tone=(teal,amber)[k]
        dim=(tide,bronze)[k]
        col=layer("12"+"ab"[k]+"  |  "+lab,s)
        shape=edges(col,"NFC · "+lab,points,north.EDGES,tone)
        source(shape,"P23 · Tab. 1 · "+lab,"Horizontale Vergleichshülle, kein Stein",
               "nfc.table1."+lab)
        shape["Quelle"]=m["doi"]
        shape["Rahmen"]=m["frame"]
        shape["Parameter"]=json.dumps(m[lab])
        shape["Neigung Darstellung °"]=0
        for idx,(i,j) in enumerate(north.EDGES):
            line(col,"Umriss "+lab,[points[i],points[j]],dim if idx>=8 else tone,
                 .010 if idx>=8 else .017)
        for p in points:
            marker(col,"Ecke des Vergleichsrahmens",p,.031,tone)
        for i in (0,1,4,5):
            x,y,z=points[i]
            dashes(col,"Lot zur Zeichenebene",(x,y,0),(x,y,z),dim,.007,7)
        u=(-.45,.047)[k]
        label(lab,u,-.203,.021,tone)
        w,h,l=m[lab][:3]
        label(("Länge  %.2f ± %.2f m"%tuple(l)).replace(".",","),u+.119,-.203,.017)
        label(("Breite  %.2f m      /      Höhe  %.2f m"%(w[0],h[0])).replace(".",","),
              u,-.241,.015,grey)
    label("Procureur et al.    /    2023    /    Tab. 1",-.45,-.279,.012,grey)
    label("Die Rahmen zeigen keine Wandoberflächen.",.047,-.279,.0125,grey)
    return s


def nfc_note(ob,tag,status,suffix):
    source(ob,"K26 · S. 18 · "+tag,status,"nfc.k26."+suffix)
    ob["Quelle"]=nfc_data["source"]["url"]
    ob["Rahmen"]=nfc_data["frame"]
    ob["Ortsgenauigkeit"]="Unbekannt · Zeichnungsablesung"


def sections():
    s=scene("13  |  Nordkorridor · Drei Schnitte","chevron")
    guide,_,cam,label=sheet(s,"13",(0,.87,-.08),(-11,5.4,6.6),13.3,nfc_data["frame"])
    col={p:layer("13"+p+"  |  Schnitt "+p,s) for p in "ACF"}
    visual=layer("13  |  Stützstellen und Verbindungslinien",s)
    s.cursor.location=(0,0,0)
    for i in range(-4,7):
        line(guide,"Raster",[(x,i,-1.23) for x in (-1.6,1.6)],shadow if i==0 else grid,.006)
    for i in (-1,0,1):
        line(guide,"Raster",[(i,y,-1.23) for y in (-4,6)],shadow if i==0 else grid,.006)
    for tag,pts in nfc_result["lines"].items():
        panel=tag[-1]
        tone,dim={"A":(teal,tide),"C":(white,outline),"F":(amber,bronze)}[panel]
        ob=edges(col[panel],"Schnitt · "+tag,pts,[],tone)
        nfc_note(ob,panel,"Einzelpunkte aus der Schnittzeichnung",tag)
        line(visual,"Lesehilfe · "+tag,pts,dim,.012)
        for i,p in enumerate(pts):
            marker(visual,tag+" · "+str(i+1),p,.026 if panel!="F" else .032,tone)
    stations=layer("13  |  Fünf mögliche Fugen in A",s)
    samples=dict(zip((u for u,v in nfc_data["samples"]["east_A"]),nfc_result["lines"]["east_A"]))
    for i,(u,delta) in enumerate(zip(nfc_data["east_joints_A_u"],nfc_meta["delta_cm"]),1):
        p=samples[u]
        tone=rose if i==2 else teal
        dot=marker(stations,"Fuge A · "+str(i),p,.055,tone)
        dot["Vergleich A minus C in cm"]=delta
        dot["Status"]="Kandidat in Schnitt A · Kontrolle in Szene 14"
        tip=Vector(p)+Vector((0,0,.81))
        line(stations,"Hinweis Fuge",[p,tip],tone,.008)
        local=cam.rotation_euler.to_quaternion().inverted()@(tip-cam.location)
        label(str(i),local.x/13.3,local.y/13.3+.012,.014,tone,"CENTER")
    label("G I Z A     /     0 3       +       S P - N F C",-.455,.264,.012,teal)
    label("Im Nordkorridor",-.458,.212,.041)
    label("87 abgelesene Punkte",.45,.255,.019,white,"RIGHT")
    label("Fugen 1 bis 5    /    Vergleich in Szene 14",.45,.221,.014,grey,"RIGHT")
    for x,key,t,m in [(-.45,"A","Grundriss",teal),(-.143,"C","Längsschnitt",white),(.169,"F","Querschnitt",amber)]:
        rule(guide,cam,x,-.195,x+.269,-.195,shadow)
        label(key,x,-.226,.022,m)
        label(t,x+.046,-.226,.019,m)
    label("Morishima    /    2026    /    S. 18",-.45,-.273,.012,grey)
    label("Die Linien verbinden Ablesepunkte. Die Flächen bleiben offen.",.437,-.273,.013,grey,"RIGHT")
    return s


def elevation():
    s=scene("14  |  Ostwand · Neun Ausschnitte","chevron")
    mid,scale=2.26,6.86
    guide,studio,cam,label=sheet(s,"14",(0,mid,.05),(-12,0,0),scale,nfc_data["frame"]+" / C")
    col=layer("14a  |  Aufriss Ost · obere Reihe",s)
    lower=layer("14b  |  Aufriss Ost · untere Reihe",s)
    marks=layer("14c  |  Schnittkanten und Feldnamen",s)
    test=layer("14d  |  Vergleich an A",s)
    s.cursor.location=(0,mid,0)
    light(studio,"Seitenlicht",(-1.7,4.2,3.8),(0,mid,.1),320,3.8,(1,.82,.59))
    light(studio,"Reflexion",(-3,-.6,.5),(0,mid,0),145,3.1,(.68,.82,1))
    tones=[(.35,.25,.16),(.54,.412,.267),(.43,.285,.15),(.39,.275,.195),(.58,.42,.23)]
    for i,(tag,verts) in enumerate(nfc_result["fields"].items()):
        top=tag.startswith("U")
        mat=granite("Kalkstein · Feld "+tag,tones[(i if top else i+2)%5],.49,.88)
        ob=mesh(col if top else lower,"Wandfeld "+tag,verts,[tuple(range(len(verts)))],mat)
        nfc_note(ob,"C · "+tag,"Teilprojektion, keine Wandposition oder Tiefe","field."+tag)
        ob["Rahmen"]=s["Lokales System"]
        ob["Tiefe bekannt"]=False
        center=ob.location
        marker(marks,"Schild "+tag,(-.03,center.y,center.z),.100,ink)
        label(tag,(mid-center.y)/scale,(center.z-.05)/scale,.014,white,"CENTER")
        for p,q in zip(verts,verts[1:]+verts[:1]):
            u,v=(Vector(pt)+Vector((-.015,0,0)) for pt in (p,q))
            if abs(u.z-v.z)<.00001:
                dashes(marks,"Schnittrand",u,v,gilt,.006,round((u-v).length*11))
            else:
                line(marks,"Lesekante",[u,v],ink,.007)
    label("G I Z A     /     0 3       +       O S T W A N D",-.45,.268,.012,teal)
    label("Fünf Fugen im Vergleich",-.452,.215,.039)
    label("Längsschnitt C    /    Blick nach Osten",.45,.26,.014,grey,"RIGHT")
    label("Orange markiert die Ausschnitte.",.45,.216,.014,amber,"RIGHT")
    for i,d in enumerate(nfc_meta["delta_cm"]):
        v=nfc_result["fields"]["L"+str(min(i+1,4))][1 if i<4 else 4]
        tone=rose if i==1 else teal
        marker(test,"Station C "+str(i+1),Vector(v)+Vector((-.03,0,0)),.023,tone)
        u=(mid-v[1])/scale
        label(str(i+1),u,-.157,.015,tone,"CENTER")
        label(("%+.1f cm"%d).replace(".",","),u,-.191,.016,tone,"CENTER")
    label("Nordwert aus A minus Nordwert aus C",-.45,-.243,.016)
    label("Eine Zeichnung    /    Zwei Ansichten",-.45,-.271,.013,grey)
    label("Die größte Differenz liegt an Fuge 2.",.45,-.243,.016,rose,"RIGHT")
    label("Morishima    /    2026    /    S. 18",.45,-.271,.013,grey,"RIGHT")
    return s


scenes=[gable(),profile(),traces(),corridor(),sections(),elevation()]
# Show the profile on orbiting the front, without cloning evidence or importing the grid.
for col in scenes[1].collection.children:
    if col.name.startswith(("10a ","10b ","10c ")):
        scenes[0].collection.children.link(col)
for key,file in [("07 NORDFRONT",ROOT/"docs/nordfront.md"),("08 Nordfront.json",north.BOOK),
                 ("09 FUSSLINIEN",ROOT/"docs/baselines.md"),("10 Spuren.json",baselines.BOOK),
                 ("12 Schnittpunkte.json",nfc.BOOK)]:
    bpy.data.texts.new(key).write(file.read_text(encoding="utf-8"))
bpy.data.texts.new("11 Auswertung.json").write(json.dumps([meta,base_meta,nfc_meta],indent=2,ensure_ascii=False))
bpy.context.window.scene=scenes[0]
bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=="VIEW_3D":
            sp=area.spaces.active
            sp.camera=scenes[0].camera
            sp.region_3d.view_distance=10
            sp.region_3d.view_location=(2.04,0,1.52)
            sp.region_3d.view_rotation=scenes[0].camera.rotation_euler.to_quaternion()
            sp.region_3d.view_perspective="CAMERA"
        elif area.type=="TEXT_EDITOR":
            area.spaces.active.text=bpy.data.texts["07 NORDFRONT"]
if __name__=="__main__":
    bpy.ops.wm.save_as_mainfile(filepath=str(f.b.out/"GIZA-03.blend"),compress=True)
    if "--" in sys.argv:
        for which in sys.argv[sys.argv.index("--")+1:]:
            s=scenes[int(which.removesuffix("test"))-9]
            if which.endswith("test"):
                s.render.resolution_percentage=52
                s.cycles.samples=6
            s.render.filepath=str(f.b.out/("GIZA-"+which+".png"))
            bpy.ops.render.render(write_still=True,scene=s.name)
