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
assert len(scenes) in (4,8)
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
assert bpy.context.scene.name.startswith("01" if len(scenes)==4 else "05")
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

if len(scenes)==8:
    from giza.stones import BOOK, report, evaluate
    raw=load(BOOK)
    fields=evaluate(raw)
    summary=report()
    assert json.loads(bpy.data.texts["05 Steinregister.json"].as_string())==raw
    assert json.loads(bpy.data.texts["06 Kontrollen.json"].as_string())==summary
    assert bpy.data.texts["04 STEINE"].as_string().strip()==(ROOT/"docs/steine.md").read_text(encoding="utf-8").strip()
    gable,walls,gpmp,shells=scenes[4:]
    def verify_vertices(item,expected):
        assert not item.modifiers and not item.parent and not item.constraints
        for p,q in zip(pts(item),expected,strict=True):
            assert (p-Vector(q)).length<.00003, item.name
        assert item["Quelle"].startswith("https://doi.org/") and not item["Befundfreigabe"]
    for s,k,total in zip(scenes[4:],("chevron","chamber","base","chamber"),(4,42,17,42)):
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
