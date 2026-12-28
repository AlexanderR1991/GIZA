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
assert len(bpy.data.scenes)==4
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
assert bpy.context.scene.name.startswith("01")
for scene in bpy.data.scenes:
    assert scene.unit_settings.scale_length==1 and scene.unit_settings.system=="METRIC"
    assert scene.camera and scene.camera.name in scene.objects
    assert scene["Messbuch"]==meta["model_source"] and not scene["Freigabe 3D-Befund"]
    assert scene["Deckenprofil"]==meta["roof_source"]
    assert not [o for o in scene.objects if o.type=="MESH" and o.data.validate(verbose=True)]
a,b,c,d=sorted(bpy.data.scenes,key=lambda s:s.name)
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
