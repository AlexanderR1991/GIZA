"""Validate the reopened Blender artifact against its public inputs, without running file scripts."""
import bpy
import bmesh
import json
import sys
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from giza.study import STUDY, REPORT, verify, load

meta = verify()
measure = load(STUDY)
profile = load(REPORT)
scenes=sorted(bpy.data.scenes,key=lambda s:s.name)
assert len(scenes) in (4,8,14,18,21,24,28)
assert not bpy.data.libraries
assert not [t for t in bpy.data.texts if t.use_module or t.filepath]
for key, data in [("01 Vermessung.json",measure),("02 Messlinien.json",profile),
                  ("03 Gegenprobe.json",meta)]:
    embedded = json.loads(bpy.data.texts[key].as_string())
    if key.startswith("03"):
        for field in ("slope_deg","coffer_yaw_deg"):
            assert abs(embedded.pop(field)-data[field])<1e-8
        data = {k:v for k,v in data.items() if k in embedded}
    assert embedded == data, key
assert bpy.data.texts["00 START"].as_string().strip()==(ROOT/"docs/blender.md").read_text(encoding="utf-8").strip()
assert bpy.context.scene.name.startswith({4:"01",8:"05",14:"09",18:"15",21:"19",24:"22",28:"25"}[len(scenes)])
for scene in bpy.data.scenes:
    assert scene.unit_settings.scale_length==1 and scene.unit_settings.system=="METRIC"
    assert scene.camera and scene.camera.name in scene.objects
    assert not scene["Freigabe 3D-Befund"]
    if scene in scenes[:4]:
        assert scene["Messbuch"]==meta["model_source"]
        assert scene["Deckenprofil"]==meta["roof_source"]
    assert not [o for o in scene.objects if o.type=="MESH" and o.data.validate(verbose=True)]
a,b,c,d=scenes[:4]
def pts(ob):
    return [ob.matrix_basis@v.co for v in ob.data.vertices]
def bounds(parts):
    vertices=[p for ob in parts for p in pts(ob)]
    return [(min(x),max(x)) for x in zip(*vertices)]
def close(a,b):
    assert abs(a-b)<.00003,(a,b)
X,Y,Z=meta["origin_m"]
W,D,H=meta["room_m"]
coffer=next(o for o in b.objects if o.get("Objekt-ID")=="eg.giza.khufu.kc.coffer")
assert coffer.name in a.objects
tmp=bmesh.new()
tmp.from_mesh(coffer.data)
assert all(e.is_manifold for e in tmp.edges)
assert 1.0<tmp.calc_volume()<1.25
tmp.free()
for (low,high),value in zip(bounds([coffer])[2:],[1.049274]):
    close(high-low,value)
    close(low,Z)
pieces=[o for o in b.objects if o.name.startswith("Boden ")]
assert len(pieces)==20
for pair,expected in zip(bounds(pieces),[(X-W/2,X+W/2),(Y-D/2,Y+D/2),(Z,Z)]):
    for x,y in zip(pair,expected):
        close(x,y)
assert len([o for o in b.objects if o.name.startswith("Decke ")])==9
assert len([o for o in a.objects if o.type=="MESH" and o.name.startswith("Dach ")])==9
for beam in profile["beams"]:
    tag="%02d"%beam["number"]
    ob=b.objects["Decke "+tag]
    assert ob["Objekt-ID"]==beam["id"]
    for p in pts(ob):
        close(p.z,Z+H)
    for sign, side in ((1,"north"),(-1,"south")):
        ends=[p.x for p in pts(ob) if (p.y-Y)*sign>0]
        close(max(ends)-min(ends),beam[side]*.00254)
    copy=a.objects["Dach "+tag+" · Explosionsbild"]
    assert copy.data==ob.data
    close(copy.location.z-ob.location.z,3.55)
for k,xyz in measure["controls"]["points"].items():
    station=c.objects.get("Station · "+k)
    if None in xyz:
        assert station is None
    else:
        assert (station.location-Vector(xyz)*.0254).length<.00003
faces = [o for o in d.objects if o.get("Objekt-ID","").startswith("eg.giza.khufu.casing.")]
assert len(faces)==4
for (lo,hi), span in zip(bounds(faces),[meta["base_m"],meta["base_m"],meta["apex_m"]]):
    close(hi-lo,span)
print("GIZA validated | 4 scenes | 20 floor fields | 18 widths | 13 controls | manifold coffer")

if len(scenes)>=8:
    from giza.stones import BOOK, report, evaluate
    raw=load(BOOK)
    fields=evaluate(raw)
    summary=report()
    assert json.loads(bpy.data.texts["05 Steinregister.json"].as_string())==raw
    assert json.loads(bpy.data.texts["06 Kontrollen.json"].as_string())==summary
    assert bpy.data.texts["04 STEINE"].as_string().strip()==(ROOT/"docs/steine.md").read_text(encoding="utf-8").strip()
    gable,walls,gpmp,shells=scenes[4:8]
    def verify_vertices(item,expected):
        assert not item.modifiers and not item.parent and not item.constraints
        for p,q in zip(pts(item),expected,strict=True):
            assert (p-Vector(q)).length<.00003, item.name
        assert item["Quelle"].startswith(("https://doi.org/","https://indico.wigner.hu/")) and not item["Befundfreigabe"]
    for s,k,total in zip(scenes[4:8],("chevron","chamber","base","chamber"),(4,42,17,42)):
        assert s["Steinregister"]==summary["source_sha256"]
        assert s["Lokales System"]==raw[k]["frame"]
        items=[ob for ob in s.objects if "Objekt-ID" in ob]
        assert len(items)==len({o["Objekt-ID"] for o in items})==total
        assert all(o["Rahmen"]==s["Lokales System"] for o in items)
    for k,path in fields["north"]["patches"].items():
        obj=gable.objects[k+" · Giebel "+k[-1]]
        verify_vertices(obj,path)
        assert len(obj.data.polygons)==1 and obj.data.polygons[0].normal.y>.999
    for k,point in fields["points"].items():
        obj=gpmp.objects["Punkt "+k]
        verify_vertices(obj,[point])
        assert not obj.data.edges and not obj.data.polygons
    for k,f in fields["blocks"].items():
        front=walls.objects["Front "+k]
        skin=shells.objects["Profil "+k]
        assert skin["Objekt-ID"]==front["Objekt-ID"]
        expected=f["front"][:]
        if k=="Monolith":
            expected.extend([[9.42,0,1.08],[9.42,1.34,1.08],[10.47,1.34,1.08]])
        verify_vertices(front,expected)
        assert len(front.data.polygons)==(2 if k=="Monolith" else 1)
        outward=Vector(dict(N=(0,1,0),W=(-1,0,0),E=(1,0,0),S=(0,-1,0))[f["side"]])
        assert front.data.polygons[0].normal.dot(outward)<-.999
        expected=f["front"][:]
        if f["depth"] and not f["cropped"]:
            expected.extend(Vector(v)+outward*f["depth"] for v in f["front"])
            assert skin["Tiefenmodell"]
            assert len(skin.data.polygons)==(5 if f["layer"]==2 else 4)
            assert all(min(face.vertices)<4 for face in skin.data.polygons)
        else:
            assert not skin["Tiefenmodell"] and len(skin.data.polygons)==1
        verify_vertices(skin,expected)
    assert sum(bool(o.get("Tiefenmodell")) for o in shells.objects)==36
    print("GIZA 02 validated | 4 exterior patches | 42 inside fronts | 36 open studies | 17 GPMP points")

if len(scenes)>=14:
    from giza import north, baselines, nfc
    for name,file in (("07 NORDFRONT","nordfront.md"),("09 FUSSLINIEN","baselines.md")):
        assert bpy.data.texts[name].as_string().strip()==(ROOT/"docs"/file).read_text(encoding="utf-8").strip()
    for name,module in (("08 Nordfront.json",north),("10 Spuren.json",baselines),("12 Schnittpunkte.json",nfc)):
        assert json.loads(bpy.data.texts[name].as_string())==load(module.BOOK)
    reports=[mod.report() for mod in (north,baselines,nfc)]
    assert json.loads(bpy.data.texts["11 Auswertung.json"].as_string())==reports
    face,echoes,foot,muon,sections,elevation=scenes[8:14]
    fields=north.evaluate(load(north.BOOK))
    cuts=nfc.evaluate(load(nfc.BOOK))
    for s,idx,n in zip(scenes[8:14],(0,0,1,0,2,2),(43,10,84,2,8,9),strict=True):
        assert s["Prüfsumme"]==reports[idx]["source_sha256"]
        objs=[ob for ob in s.objects if "Objekt-ID" in ob]
        assert len(objs)==len({o["Objekt-ID"] for o in objs})==n
        assert all(o["Rahmen"]==s["Lokales System"] for o in objs)
    for tag,verts in fields["patches"].items():
        ob=face.objects["Nord · "+tag]
        verify_vertices(ob,verts)
        assert len(ob.data.polygons)==1 and ob.data.polygons[0].normal.y>.999
        assert bool(ob["Blockzuordnung"])==(tag in north.FRONT)
        if tag in north.FRONT:
            assert ob["Objekt-ID"]==gable.objects[tag+" · Giebel "+tag[-1]]["Objekt-ID"]
    for tag,verts in fields["segments"].items():
        ob=face.objects["Linie "+tag]
        verify_vertices(ob,verts)
        assert len(ob.data.edges)==1 and not ob.data.polygons
    for tag,entries in fields["echoes"].items():
        for key,p in entries.items():
            ob=echoes.objects["H1 · "+tag+" · "+key]
            assert face.objects[ob.name]==ob and not ob.data.polygons
            verify_vertices(ob,[p] if len(p)==3 else p)
    for side,group in baselines.evaluate(load(baselines.BOOK)).items():
        for i,(x,y) in enumerate(group["points"],1):
            ob=foot.objects[f"Spur {side}{i:02}"]
            verify_vertices(ob,[[x,y,0]])
            assert not ob["Höhe bekannt"] and bool(ob["Rückrechnung"])==(side=="S")
            assert not ob.data.polygons and not ob.data.edges
    for tag,verts in fields["fits"].items():
        ob=muon.objects["NFC · "+tag]
        verify_vertices(ob,verts)
        assert not ob.data.polygons and len(ob.data.edges)==12
        assert {frozenset(e.vertices) for e in ob.data.edges}==set(map(frozenset,north.EDGES))
        assert json.loads(ob["Parameter"])==load(north.BOOK)["muon"][tag]
    for tag,pts3d in cuts["lines"].items():
        ob=sections.objects["Schnitt · "+tag]
        verify_vertices(ob,pts3d)
        assert not ob.data.polygons and not ob.data.edges
    for tag,verts in cuts["fields"].items():
        ob=elevation.objects["Wandfeld "+tag]
        verify_vertices(ob,verts)
        assert not ob["Tiefe bekannt"] and len(ob.data.polygons)==1
        assert ob.data.polygons[0].normal.x<-.999
    print("GIZA 03 validated | 14 scenes | 7 front fields | H1 conflict | 84 XY | 2 fits | 87 samples | 9 crops")

if len(scenes)>=18:
    from giza import corridor, globe, world
    s,roof,cross,earth=scenes[14:18]
    bpy.context.window.scene=s
    s.frame_set(1)
    graph=bpy.context.evaluated_depsgraph_get()
    assert graph.scene.original==s
    graph.update()
    raw=load(world.BOOK)
    batch=world.evaluate(raw)
    trial=corridor.evaluate(load(corridor.BOOK))
    for code,path in [("13 START","docs/stand.md"),("14 BAUWERK","docs/bauwerk.md"),
                      ("15 DACH","docs/dach.md"),("16 GEGENPROBE","docs/gegenprobe.md"),
                      ("17 GLOBUS","docs/globus.md"),("18 Welt.json","data/world.v1.json"),
                      ("19 Dach.json","data/corridor.v1.json")]:
        assert bpy.data.texts[code].as_string().strip()==(ROOT/path).read_text(encoding="utf-8").strip()
    summaries=[m.report() for m in (world,corridor,globe)]
    assert json.loads(bpy.data.texts["20 Ortsprüfung.json"].as_string())==summaries
    for scene,idx in zip((s,roof,cross,earth),(0,1,1,2)):
        assert scene["Prüfsumme"]==summaries[idx]["source_sha256"]
    assert s.frame_current==s.frame_start==1 and s.frame_end==len(s.timeline_markers)==5
    assert not bpy.data.libraries and all(not t.use_module for t in bpy.data.texts)
    for tag,verts in trial["fields"].items():
        ob=roof.objects["Dachfeld "+tag]
        verify_vertices(ob,verts)
        assert not ob["Tiefe bekannt"] and ob["Rahmen"]=="K26-B-F"
        assert tuple(tuple(p.vertices) for p in ob.data.polygons)==corridor.TRIANGLES
        assert all(p.normal.z<0 for p in ob.data.polygons)
    for tag,verts in trial["curves"].items():
        ob=roof.objects["Probe E · "+tag]
        verify_vertices(ob,verts)
        assert not ob.data.edges and not ob.data.polygons
    for key,ref in batch["frames"].items():
        anchor=s.objects["Ursprung · "+key]
        assert not anchor.parent and not anchor.animation_data and not anchor.constraints
        assert not anchor["Vermessungsanschluss"] and anchor["Einordnung"]==ref["placement"]
        for pos in ((0,0,0),(7,-5,2)):
            assert (anchor.evaluated_get(graph).matrix_world@Vector(pos)-Vector(world.xyz(ref,pos))).length<.00003,(key,anchor.matrix_world,ref)
    optional=next(col for col in s.collection.children if col.name.startswith("15e "))
    assert optional.hide_viewport and optional.hide_render
    optional.hide_viewport=False
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    copies=[ob for ob in s.objects if "Lokale Vorlage" in ob]
    for ob in copies:
        orig=bpy.data.objects[ob["Lokale Vorlage"]]
        assert ob.data!=orig.data and ob["Objekt-ID"]==orig["Objekt-ID"]
        assert not ob["Lage bestätigt"] and not ob["Befundfreigabe"] and not ob.constraints
        assert ob.parent["Einordnung"]==ob["Einordnung"]
        if ob.type=="MESH":
            frame=batch["frames"][ob.parent["Lokaler Schlüssel"]]
            for v,local in zip(ob.data.vertices,pts(orig),strict=True):
                assert (ob.evaluated_get(graph).matrix_world@v.co-Vector(world.xyz(frame,local))).length<.00004, ob.name
    for part,count in [("Boden ",20),("Decke ",9),("Front ",42),("Profil ",36),("Spur ",84),
                       ("Dachfeld ",8),("H1 · ",10),("Station · ",13),("Punkt ",17),("NFC · ",2)]:
        assert sum(o["Lokale Vorlage"].startswith(part) for o in copies)==count,part
    assert all(not ob.data.polygons for ob in copies if ob["Lokale Vorlage"].startswith("Profil "))
    assert all(not ob["Höhe bekannt"] for ob in copies if ob["Lokale Vorlage"].startswith("Spur "))
    assert all("Dach " not in o["Lokale Vorlage"] for o in copies)
    for name in fields["patches"]:
        assert s.objects["W · Nord · "+name].parent["Lokaler Schlüssel"]=="CH"
    assert (Vector(batch["points"]["GI.5"])-pts(s.objects["W · Punkt GI.5"])[0]).length<.00001
    stable={ob.name:ob.evaluated_get(graph).matrix_world.copy() for ob in copies}
    for view in (1,2,3,4,5,4,2,1):
        s.frame_set(view)
        assert s.camera.name.startswith("Blick "+str(view))
        for col in s.collection.children:
            if col.name.startswith("15 · Blick "):
                hidden=not col.name.startswith("15 · Blick "+str(view))
                assert all(ob.hide_render==ob.hide_viewport==hidden for ob in col.objects)
        assert all(ob.evaluated_get(graph).matrix_world==stable[ob.name] for ob in copies)
    dot=earth.objects["Gizeh · Basismitte"]
    for field,key in (("Breite N","latitude"),("Länge O","longitude")):
        close(dot[field],summaries[2]["card"][key])
    print("GIZA 04 validated | 18 scenes | 5 cameras in one frame |",len(copies),
          "instances | 8 open patches | 6 tests | no animation of stones")

if len(scenes)>=21:
    from giza import passage
    section,detail,walk=scenes[18:21]
    assert bpy.data.texts["21 GANG"].as_string().strip()==(ROOT/"docs/gang.md").read_text(encoding="utf-8").strip()
    assert json.loads(bpy.data.texts["22 Stationen.json"].as_string())==load(passage.BOOK)
    result=passage.report()
    assert json.loads(bpy.data.texts["23 Gegenprobe.json"].as_string())==json.loads(json.dumps(result))
    for study_scene in (section,detail,walk):
        assert study_scene["Prüfsumme"]==result["source_sha256"]
    marks=[o for o in section.objects if "ID Gang" in o]
    assert len(marks)==82 and len([o for o in detail.objects if "ID Gang" in o])==6
    for ob in marks:
        entry=result["marks"][ob["ID Gang"]]
        assert s.objects[ob.name]==walk.objects[ob.name]==ob
        assert (Vector(entry["display_m"])-ob.location).length<.00002
        assert not ob.parent and not ob.animation_data and not ob.constraints
        assert not ob["Lage bestätigt"] and not ob["Befundfreigabe"]
    for key in ("39","64"):
        assert (section.objects["Abzweig · §"+key].location-Vector(result["j"+key])).length<.00002
    assert len(section.objects["Schnitt F08"].data.splines[0].points)==2
    assert not any(o.name.startswith("Gang · PF09") for o in bpy.data.objects)
    for n,row in enumerate(result["vertical_depth_guides"]):
        name="Tiefe bei %.0f Zoll · Marke" % row["at_in"]
        assert (section.objects[name].location-Vector(row["bottom"])).length<.00002
        assert not section.objects[name]["Querposition bekannt"]
    assert walk.frame_end==601 and walk.render.fps==24
    bpy.context.window.scene=walk
    walk_graph=bpy.context.evaluated_depsgraph_get()
    for frame in (1,301,601,1):
        walk.frame_set(frame)
        cam=walk.camera.evaluated_get(walk_graph)
        target=Vector(result["start"])+(3.55+(frame-1)/24)*Vector(result["down"])+.54*Vector(result["normal"])
        cursor=next(o for o in walk.objects if o.name.startswith("Position") and o.parent==walk.camera)
        assert abs(cursor.evaluated_get(walk_graph).location.x-.343*((frame-1)/1500-.2))<.00001
        assert (cam.location-target).length<.00003
        assert (cam.matrix_world.to_quaternion()@Vector((0,0,-1))-Vector(result["down"])).length<.00001
    print("GIZA 05 validated | 21 scenes | 82 markers | 25 m camera path | 0 closed blocks")

if len(scenes)>=24:
    from giza import upper
    tower,angles,wall=scenes[21:24]
    result=upper.report()
    assert bpy.data.texts["24 OBEN"].as_string().strip()==(ROOT/"docs/oben.md").read_text(encoding="utf-8").strip()
    assert json.loads(bpy.data.texts["25 Oberbau.json"].as_string())==load(upper.BOOK)
    assert json.loads(bpy.data.texts["26 Profilprüfung.json"].as_string())==result
    for target in (tower,angles,wall):
        assert target["Prüfsumme"]==result["source_sha256"]
    bpy.context.window.scene=tower
    tower_graph=bpy.context.evaluated_depsgraph_get()
    origin=Vector(result["origin_m"])
    fields=[ob for ob in tower.objects if "ID oben" in ob]
    assert len(fields)==16 and len([o for o in wall.objects if "ID oben" in o])==10
    assert len([o for o in tower.objects if "Vorlage 15" in o])>=42
    assert len([o for o in tower.objects if "Petrie-Umriss" in o])==29
    for ob in fields:
        key=ob["ID oben"]
        assert s.objects[ob.name]==ob and not ob["Lage bestätigt"] and not ob["Befundfreigabe"]
        assert (ob.location-origin).length<.00002
        assert not ob.parent and not ob.animation_data and not ob.constraints
        if key=="1-C3":
            curve=ob.data.splines[0]
            assert not curve.use_cyclic_u
            for point,coord in zip(curve.points,result["open_edge"],strict=True):
                assert (point.co.xyz-Vector(coord)).length<.00001
        else:
            assert len(ob.data.polygons)==1 and not ob["Tiefe bekannt"]
            assert ob["Quelle"].startswith("MLC26") and not ob.modifiers
            for point,coord in zip(pts(ob),result["faces"][key],strict=True):
                assert (point-origin-Vector(coord)).length<.00003, key
    assert len([o for o in tower.objects if o.name.startswith("P83 · ")])==14
    assert tower.frame_end==361
    start=tower.camera.evaluated_get(tower_graph).matrix_world.translation.copy()
    for frame in (91,181,271,361,1):
        tower.frame_set(frame)
        pos=tower.camera.evaluated_get(tower_graph).matrix_world.translation
        assert ((pos-start).length<.001)==(frame in (361,1))
        assert all((o.evaluated_get(tower_graph).matrix_world.translation-origin).length<.00002 for o in fields)
    print("GIZA 06 validated | 24 scenes | 10 east wall patches | 2 profiles | 360 degree orbit")

if len(scenes)==28:
    from giza import scales
    site,plan,ante,step = scenes[24:28]
    ref = scales.report()
    assert bpy.data.texts["27 MASSSTÄBE"].as_string().strip()==(ROOT/"docs/massstaebe.md").read_text(encoding="utf-8").strip()
    assert json.loads(bpy.data.texts["28 Maßbuch.json"].as_string())==load(scales.BOOK)
    assert json.loads(bpy.data.texts["29 Kontrolle.json"].as_string())==ref
    for sc in scenes[24:]:
        assert sc["Prüfsumme"]==ref["source_sha256"]
    assert len([ob for ob in site.objects if "Idealform" in ob])==12
    for key,form in ref["plateau"]["forms"].items():
        for j in range(4):
            ob=site.objects["Ideal · "+key+" "+str(j)]
            assert ob==plan.objects[ob.name] and ob["Idealform"]==key
            assert not ob["Befundfreigabe"] and not ob["Lage bestätigt"]
            assert not ob.parent and not ob.animation_data and not ob.constraints
            for v,w in zip(pts(ob),[form["corners_m"][j],form["corners_m"][(j+1)%4],form["apex_m"]],strict=True):
                assert (v-Vector(w)).length<.00015
    anchor=Vector(ref["ante"]["origin_m"])
    for key,points in ref["ante"]["patches_m"].items():
        ob=ante.objects["VK · "+key]
        assert ob==s.objects[ob.name] and len(ob.data.polygons)==1
        assert not ob["Lage bestätigt"] and not ob["Tiefe bekannt"] and not ob["Befundfreigabe"]
        for v,w in zip(pts(ob),points,strict=True):
            assert (v-anchor-Vector(w)).length<.00002
    for key,points in ref["ante"]["profiles_m"].items():
        ob=ante.objects["Nut · "+key]
        assert not ob.data.splines[0].use_cyclic_u
        for v,w in zip(ob.data.splines[0].points,points,strict=True):
            assert (v.co.xyz-Vector(w)).length<.00002
    for side,corner,height in (("O",0,18.0),("W",3,23.5)):
        peak=Vector(ref["ante"]["patches_m"]["leaf"][corner])
        peak.z+=(27.5+height)*.0254
        marker=ante.objects["Blatt oben "+side]
        assert (marker.location-anchor-peak).length<.00002
    assert len([ob for ob in ante.objects if ob.get("Vorkammer")=="Station"])==12
    assert abs(step.objects["Schwelle · raised"].location.z-.02032)<.000001
    assert abs(step.objects["Schwelle · base"].location.z+.08890)<.000001
    for sc in (site,ante):
        bpy.context.window.scene=sc
        graph=bpy.context.evaluated_depsgraph_get()
        assert sc.frame_end==361
        start=sc.camera.evaluated_get(graph).matrix_world.translation.copy()
        for frame in (91,181,271,361,1):
            sc.frame_set(frame)
            pos=sc.camera.evaluated_get(graph).matrix_world.translation
            assert ((pos-start).length<.002)==(frame in (361,1))
            for ob in sc.objects:
                if "Vorkammer" in ob or "Idealform" in ob:
                    assert not ob.parent and not ob.animation_data and not ob.constraints
    print("GIZA 07 validated | 28 scenes | 3 ideal forms | 8 grooves | 2 historical series")
