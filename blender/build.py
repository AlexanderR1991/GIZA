"""Run with blender -b --factory-startup --python-exit-code 1 -P blender/build.py"""
import sys
from pathlib import Path
from math import radians
import bpy
import bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from giza.study import STUDY, REPORT, verify, load

meta = verify()
data, profile = load(STUDY), load(REPORT)
out = ROOT / "build"
out.mkdir(exist_ok=True)
M = data["metres_per_inch"]
W, D, H = meta["room_m"]
O = Vector(meta["origin_m"])
X, Y = W/2, D/2
Z = [0] + [H-i*data["chamber"]["course"]["mean"]*M for i in reversed(range(5))]
bpy.ops.wm.read_factory_settings(use_empty=True)
main = bpy.context.scene
main.name = "01  |  Königskammer · Schnitt"
inside = bpy.data.scenes.new("02  |  Innenraum · Augenhöhe")
site = bpy.data.scenes.new("03  |  Cheops · Baukörper")
outer = bpy.data.scenes.new("04  |  Verkleidung · Idealform")
for scene in (main, inside, site, outer):
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.length_unit = 'METERS'
    scene.unit_settings.scale_length = 1
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 80
    scene.cycles.sample_clamp_indirect = 1.8
    scene.cycles.sample_clamp_direct = 4
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.film_transparent = False
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.world = bpy.data.worlds.new(scene.name)
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (.011,.021,.036,1)
    bg.inputs[1].default_value = .86
    scene["Hinweis"] = "Studie in Metern | Texteditor > 00 START | Kein Scan"
    scene["Messbuch"] = meta["model_source"]
    scene["Deckenprofil"] = meta["roof_source"]
    scene["Freigabe 3D-Befund"] = False
    scene.cursor.location = O if scene in (main,inside) else (0,0,0)


def layer(name, *scenes):
    col = bpy.data.collections.new(name)
    for s in scenes:
        s.collection.children.link(col)
    return col


def obj(col, name, model):
    item = bpy.data.objects.new(name, model)
    col.objects.link(item)
    return item


def source(ob, ref, status, code=""):
    ob["Beleg"] = ref
    ob["Status"] = status
    ob["Objekt-ID"] = "eg.giza.khufu." + code
    ob["Befundfreigabe"] = False
    return ob


def paint(name, rgb, glow=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb,1)
    mat.use_nodes = True
    if glow:
        nodes = mat.node_tree.nodes
        e = nodes.new("ShaderNodeEmission")
        e.inputs[0].default_value = (*rgb,1)
        e.inputs[1].default_value = glow
        mat.node_tree.links.new(e.outputs[0], nodes.get("Material Output").inputs[0])
    else:
        mat.node_tree.nodes.get("Principled BSDF").inputs['Base Color'].default_value = (*rgb,1)
    return mat


def granite(name, tone, coarse=1, rough=.53):
    """Metre-based, synthetic granite. Never bake this texture into evidence."""
    mat = paint(name, tone)
    nt = mat.node_tree
    def add(kind, x, y):
        n = nt.nodes.new("ShaderNode"+kind)
        n.location = (x,y)
        return n
    def link(socket, port):
        nt.links.new(socket, port)
    tex = add("TexCoord",-1190,200)
    bs = nt.nodes.get("Principled BSDF")
    bs.inputs['Roughness'].default_value = rough
    bs.location = (550,200)
    nt.nodes.get("Material Output").location = (890,200)
    def noise(scale, detail, row):
        t = add("TexNoise",-950,row)
        t.inputs["Scale"].default_value = scale
        t.inputs["Detail"].default_value = detail
        t.inputs["Roughness"].default_value = .67
        link(tex.outputs["Object"],t.inputs[0])
        return t.outputs[0]
    def ramp(f, values, y):
        n = add("ValToRGB",-670,y)
        link(f,n.inputs[0])
        r = n.color_ramp
        r.elements.remove(r.elements[1])
        for k, (v, col) in enumerate(values):
            el = r.elements.new(v) if k else r.elements[0]
            el.position = v
            el.color = (*col,1)
        return n.outputs[0]
    def mult(a,b,power,y):
        n = add("MixRGB", -235+y*.38, y)
        n.blend_type = 'MULTIPLY'
        n.inputs[0].default_value = power
        link(a,n.inputs[1])
        link(b,n.inputs[2])
        return n.outputs[0]
    mass = noise(1.7,6,520)
    medium = noise(18*coarse,5,170)
    grains = noise(130*coarse,2,-200)
    detail = noise(560,2,-550)
    base = ramp(mass,[(.26,tuple(k*.39 for k in tone)),(.51,tone),
                      (.77,tuple(k*1.65 for k in tone))],510)
    mottle = ramp(medium,[(.31,(.21,.19,.16)),(.50,(.84,.77,.71)),
                          (.63,(1.18,1.21,1.3)),(.72,(.75,.71,.64))],190)
    flecks = ramp(grains,[(.35,(.065,.07,.095)),(.41,(.11,.12,.15)),(.445,(.86,.74,.66)),
                          (.53,(1,.91,.85)),(.59,(1.52,1.72,1.97)),(.67,(.49,.51,.55))],-210)
    link(mult(mult(base,mottle,.69,245),flecks,.91,25),bs.inputs["Base Color"])
    bump = add("Bump",253,-350)
    bump.inputs['Strength'].default_value = .32
    bump.inputs['Distance'].default_value = .002
    link(mult(grains,detail,.63,-422),bump.inputs["Height"])
    link(bump.outputs[0],bs.inputs["Normal"])
    return mat


stone = [granite("Granit · Studie %02d" % (i+1), tuple(c*f for c in (.248,.154,.117)))
         for i,f in enumerate((.95,.74,1.04,.89,1.13,.81))]
floorstone = [granite("Boden · %02d"%i,(.193*f,.137*f,.110*f),1.1,.42)
              for i,f in enumerate((.8,1,.9,1.06))]
red = granite("Truhe · Rotgranit",(.146,.059,.044),.83,.41)
teal = paint("Messlinie · Nord",(.15,.87,.94),1.8)
amber = paint("Messlinie · Süd",(1,.49,.17),1.7)
white = paint("Legende · Elfenbein",(.93,.91,.83),1.6)
grey = paint("Legende · Schiefer",(.34,.52,.62),1.12)
dark = paint("Schattenfuge",(.018,.012,.014))
brass = paint("Modellkante",(.38,.28,.18))
ice = paint("Schnitt · Kalkstein",(.33,.31,.26))
vellum = paint("Schnitt · Schatten",(.091,.123,.155))


def mesh(col,name,verts,faces,mat,origin=(0,0,0),solid=0,bevel=0):
    center = sum((Vector(v) for v in verts),Vector())/len(verts)
    model = bpy.data.meshes.new(name)
    model.from_pydata([Vector(v)-center for v in verts],[],faces)
    model.update()
    item = obj(col,name,model)
    item.location = Vector(origin)+center
    model.materials.append(mat)
    if solid:
        mod = item.modifiers.new("Anzeigetiefe · frei gewählt","SOLIDIFY")
        mod.thickness = solid
        mod.offset = -1
        item["Anzeigetiefe m"] = solid
    if bevel:
        edge = item.modifiers.new("Lichtkante · schematisch","BEVEL")
        edge.width, edge.segments = bevel, 3
        edge.harden_normals = True
    return item


def line(col,name,coords,material,thickness=.009):
    curve = bpy.data.curves.new(name,"CURVE")
    curve.dimensions = '3D'
    curve.bevel_depth = thickness
    curve.bevel_resolution = 2
    path = curve.splines.new('POLY')
    path.points.add(len(coords)-1)
    for p,v in zip(path.points,coords):
        p.co = (*v,1)
    curve.materials.append(material)
    ob = obj(col,name,curve)
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    return ob


def camera(s,col,eye,target,scale=None,lens=22):
    c = bpy.data.cameras.new(s.name)
    ob = obj(col,"Kamera · "+s.name,c)
    ob.location = Vector(eye)
    ob.rotation_euler = (Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    c.clip_start, c.clip_end, c.lens = .025, 2500, lens
    if scale:
        c.type, c.ortho_scale = "ORTHO", scale
    c.passepartout_alpha = 1
    s.camera = ob
    return ob


def light(col,name,xyz,aim,power,diameter,color):
    d = bpy.data.lights.new(name,'AREA')
    d.energy = power
    d.shape = 'DISK'
    d.color, d.size = color, diameter
    ob = obj(col,name,d)
    ob.location = Vector(xyz)
    ob.rotation_euler = (Vector(aim)-ob.location).to_track_quat('-Z','Y').to_euler()
    return ob


def caption(col,camera,txt,x,y,size,mat=white,align='LEFT'):
    """Camera-plane type on a removable display layer. Coordinates relative to image width."""
    scale = camera.data.ortho_scale
    letters = bpy.data.curves.new(txt,'FONT')
    letters.body = txt
    letters.size = size*scale
    letters.align_x = align
    letters.align_y = 'CENTER'
    letters.materials.append(mat)
    ob = obj(col,txt,letters)
    ob.parent = camera
    ob.location = (x*scale,y*scale,-.25*scale)
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    ob["Status"] = "Legende · keine Geometrie"
    return ob


def panel(col,name,verts,mat,normal,thickness,bevel=.004):
    a,b,c = map(Vector,verts[:3])
    if (b-a).cross(c-a).dot(Vector(normal))<0:
        verts.reverse()
    return mesh(col,name,verts,[tuple(range(len(verts)))],mat,O,thickness,bevel)

floor_col = layer("11  Boden · Smyth 103–104",main,inside)
coffer_col = layer("12  Truhe · Petrie 57–59",main,inside)
wall_cols = {k: layer("13  "+k+"wand",inside,*([main] if k in ("Nord","West") else []))
             for k in ("Nord","Süd","West","Ost")}
roof_col = layer("14  Deckenfelder · Interpolation",inside)
profiles = layer("15  Profile · Originalbreiten",inside)
draw = layer("01  Schnitt · Legende",main)
lift = layer("02  Dach · versetzte Kopien",main)
guide = layer("03  Maßlinien · Schema",main)
seams = layer("05  Fugen · Schnittgrafik",main)
inside_seams = layer("22  Fugen · grafisch verstärkt",inside)
ink = paint("Fugen · Tinte",(.017,.011,.010),.8)
def seams_for(o,dest,dz,weight):
    pts = [o.location + v.co + Vector((0,0,dz)) for v in o.data.vertices]
    line(dest,"Kontur · "+o.name,pts+[pts[0]],ink,weight)

cam_a = layer("04  Studio",main)
cam_b = layer("21  Innenlicht · Studie",inside)
frame = layer("31  Hülle · Idealform",site)
context = layer("32  Messpunkte · Petrie 64",site)
section = layer("33  Schnitt · Darstellung",site)
cam_c = layer("34  Kamera und Licht",site)
labels = layer("35  Schnitt · Legende",site)

# The floor plan is fitted to the display rectangle. The two sides are fitted independently.
f = data["floor"]
def floor_x(i,t):
    n,s = f["north_from_east"], f["south_from_east"]
    return X-W*((1-t)*n[i]/n[-1]+t*s[i]/s[-1])


for i,row in enumerate(f["east_edges_lengths_ns"]):
    for j,length in enumerate(row):
        t = sum(row[:j])/sum(row)
        u = sum(row[:j+1])/sum(row)
        y1,y2 = Y-D*t,Y-D*u
        a,b = floor_x(i,t),floor_x(i+1,t)
        c,d = floor_x(i,u),floor_x(i+1,u)
        cuts = [0,1]
        if i in (0,2) and j==len(row)-1:
            edge = f["south_partial_from_east"][i//2]
            cuts.insert(1,(c-(X-W*edge/f["south_from_east"][-1]))/(c-d))
        for k,(p,q) in enumerate(zip(cuts,cuts[1:])):
            ident = f"{i+1}.{j+1}.{k+1}"
            corners = [(a+p*(b-a),y1,0),(a+q*(b-a),y1,0),(c+q*(d-c),y2,0),(c+p*(d-c),y2,0)]
            area = panel(floor_col,"Boden "+ident,corners,floorstone[(i*3+j+k)%4],(0,0,1),.115,.005)
            hint = "Fugen interpoliert, Höhen eingeebnet"
            if i>=3 and j==0:
                hint += " · gestörter Nordrand ergänzt"
            source(area,"Smyth II S.103–104",hint,"kc.floor."+ident)
            area["Abschnitt Ostseite in"] = length


def grid_solid(col,name,axes,occupied,mat,origin,bevel):
    """Boundary of a rectilinear union. Shared internal faces disappear."""
    xs,ys,zs = axes
    faces, indices, points = {}, {}, []
    for i,(x,x2) in enumerate(zip(xs,xs[1:])):
        for j,(y,y2) in enumerate(zip(ys,ys[1:])):
            for k,(z,z2) in enumerate(zip(zs,zs[1:])):
                if not occupied(i,j,k):
                    continue
                pts = [(a,b,c) for c in (z,z2) for a,b in ((x,y),(x2,y),(x2,y2),(x,y2))]
                for v in pts:
                    if v not in indices:
                        indices[v] = len(points)
                        points.append(v)
                for sides in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
                    face = tuple(indices[pts[s]] for s in sides)
                    key = tuple(sorted(face))
                    if key in faces:
                        faces.pop(key)
                    else:
                        faces[key]=face
    return mesh(col,name,points,list(faces.values()),mat,origin,bevel=bevel)


a = data["coffer"]
L,B,A = [v*M for v in a["outer_lwh"]]
n,e,s,w = [v*M for v in a["walls_nesw"]]
anchor = O + Vector((-X+a["nw_from_w"]*M,Y-a["nw_from_n"]*M,0))
coffer = grid_solid(coffer_col,"Sarkophag · mittlere Ebenen",
                    ([0,w,B-e,B],[-L,-L+s,-n,0],[0,M*a["base"],A-M*a["west_rebate"],A]),
                    lambda i,j,k: not ((i==1 and j==1 and k>0) or (i==0 and k==2)),red,anchor,.004)
coffer.rotation_euler.z = radians(meta["coffer_yaw_deg"])
coffer.location = anchor + coffer.rotation_euler.to_matrix() @ (coffer.location-anchor)
source(coffer,"Petrie VII S.84–86","Hohlkörper nach Maßebenen · Stand vor Anheben, ohne Neigung","kc.coffer")
for key, value in meta["coffer_residual_mm"].items():
    coffer["Restfehler mm · "+key] = value

samples = data["wall_samples"]
stations = samples["from_corner_by_course"]
top = data["chamber"]["top_splits_from_east"]
vent = samples["north_vent_from_east"]
vent_z = sum(samples["north_vent_floor"])*.5*M
sx,sw,sz,st = samples["south_vent_bbox"]

for key,side,width,normal,point in (
    ("north_from_west","Nord",W,(0,-1,0),lambda r,z:(r-X,Y,z)),
    ("west_from_south","West",D,(1,0,0),lambda r,z:(-X,r-Y,z)),
    ("south_from_east","Süd",W,(0,1,0),lambda r,z:(X-r,-Y,z)),
    ("east_from_north","Ost",D,(-1,0,0),lambda r,z:(X,Y-r,z))):
    col = wall_cols[side]
    for lev,pieces in enumerate(stations[key]+[top[key.split("_")[0]]]):
        last = width
        if side=="Nord" and lev<3:
            last -= M*samples["north_door_width" if lev==0 else "north_lintel_width"]
        pos = [m*M for m in pieces or []]
        if lev==4 and side=="Nord":
            pos = [W-t for t in reversed(pos)]
        splits = [0]+pos+[last]
        if side=="Nord" and lev==1:
            splits.append(W)
        for seg,(left,right) in enumerate(zip(splits,splits[1:])):
            assert left<right
            lintel = side=="Nord" and lev==1 and right==W
            z0,z1 = Z[lev],Z[lev+2 if lintel else lev+1]
            tag = f"{side} {lev+1}.{seg+1:02d}"
            code = f"kc.{key.split('_')[0]}.{lev+1}.{seg+1:02d}"
            # Notches at wall openings indicate only the approximate mouth.
            outline = [(left,z0),(right,z0),(right,z1),(left,z1)]
            if side in ("Nord","Süd") and lev==0:
                l,r,low = ((W-vent[1]*M,W-vent[0]*M,vent_z) if side=="Nord" else
                           (93*M,104*M,sz*M))
                if left < r and right > l:
                    outline = [(left,z0),(right,z0)]
                    if right>r:
                        outline += [(right,z1),(r,z1)]
                    outline += [(min(right,r),low),(max(left,l),low)]
                    if left<l:
                        outline += [(l,z1),(left,z1)]
            if side=="Süd" and lev==1 and left<93*M<104*M<right:
                l,r = 93*M,104*M
                outline[1:1] = [(l,z0),(l,st*M-.105),((l+r)*.5,st*M),(r,st*M-.105),(r,z0)]
            objname = "Sturz · Nord 2–3" if lintel else tag
            ob = panel(col,objname,[point(x,z) for x,z in outline],
                       stone[(seg*5+lev*3+len(side))%6],normal,.17,.005)
            text = "Einteilung nach Fugen · Verlauf angenähert"
            if pieces is None:
                text = "Fugen ungesichert · ungeteiltes Anzeigefeld"
            source(ob,"Petrie VII §52" if lev==4 else "Smyth II S.105–111 · vorläufig",text,code)
            ob["Unterkante über Modellboden m"] = z0
            ob["Oberkante über Modellboden m"] = z1

# Only the two edge widths are measured. Split boards are display surfaces.
offset = Vector((0,0,3.55))
for i,beam in enumerate(profile["beams"]):
    xn, xs = [[X-v*M/10 for v in profile["stations"][side][i:i+2]] for side in ("north","south")]
    corners = [(xn[0],Y,H),(xn[1],Y,H),(xs[1],-Y,H),(xs[0],-Y,H)]
    label = f"{i+1:02d}"
    ob = panel(roof_col,"Decke "+label,corners,stone[(i+2)%6],(0,0,-1),.18,.006)
    source(ob,"Petrie VII §53","Sichtfeld · Fugen gerade interpoliert · Tiefe unbekannt","kc.roof.b"+label)
    ob["Breite N in"],ob["Breite S in"] = beam["north"]/10,beam["south"]/10
    lifted = ob.copy()
    lifted.name = "Dach "+label+" · Explosionsbild"
    lifted.location += offset
    lifted["Status"] = "Grafische Kopie · 3,55 m angehoben"
    lift.objects.link(lifted)
    for side,ends,y,color in (("Nord",xn,Y,teal),("Süd",xs,-Y,amber)):
        pts = [O+Vector((x,y,H)) for x in ends]
        tick = line(profiles,side+" "+label,pts,color,.003)
        source(tick,"Petrie VII §53","Breite aus Tabelle · Raumlage angenähert",
               "kc.roof.b"+label+"."+side)
        tick["Breite in"] = abs(ends[1]-ends[0])/M
        adj = Vector((0,.012 if side=="Nord" else -.012,.185))
        line(guide,side+" "+label+" · Kopie",[v+offset+adj for v in pts],color,.024)

# The guide lines and the presentation roof never enter the metric view.
profiles.hide_render = True
for x in (-X,X):
    for y in (-Y,Y):
        for j in range(10):
            a0 = H+.19+j*.335
            line(guide,"Lot · Explosionsbild",[O+Vector((x,y,a0)),O+Vector((x,y,a0+.11))],grey,.006)
for a0,b0 in (((-X,-Y-.44,0),(X,-Y-.44,0)),((X+.42,-Y,0),(X+.42,Y,0))):
    line(guide,"Lichte Weite",[O+Vector(a0),O+Vector(b0)],grey,.008)
    for corner in (a0,b0):
        line(guide,"Endmarke",[O+Vector(corner)+Vector((0,0,k)) for k in (-.085,.085)],teal,.013)

for part in list(floor_col.objects)+[ob for col in wall_cols.values() for ob in col.objects]:
    if part.name in main.objects:
        seams_for(part,seams,0,.013)
    seams_for(part,inside_seams,0,.0036)
for ob in roof_col.objects:
    seams_for(ob,inside_seams,0,.004)
for ob in lift.objects:
    seams_for(ob,seams,.182,.014)
    seams_for(ob,seams,0,.014)
    for vertex in ob.data.vertices:
        low = ob.location+vertex.co
        line(seams,"Deckenrand",[low,low+Vector((0,0,.18))],ink,.014)
    if ob["Objekt-ID"].endswith("b02"):
        ob.material_slots[0].link = 'OBJECT'
        ob.material_slots[0].material = granite("Balken 2 · Akzent",(.082,.29,.315))
# Separate presentation layers keep the camera legible without modifying observations.
def studio(s,col,eye,target,power,size,rgb):
    light(col,"Studio",O+Vector(eye),O+Vector(target),power,size,rgb)


target = O + Vector((-2.55,-1.52,4.40))
a_cam = camera(main,cam_a,target+Vector((13,-23,12)),target,24.5)
studio(main,cam_a,(3,-6,14),(0,0,3),2600,7,(1,.80,.62))
studio(main,cam_a,(-7,1,16),(0,0,7),3100,6,(.62,.8,1))
studio(main,cam_a,(7,3,7),(0,0,3),1800,6,(1,.7,.5))
studio(main,cam_a,(0,-5,4),(0,1,2),920,6,(.64,.8,1))
studio(main,cam_a,(-3,1,4),(-3,0,0),320,3,(1,.75,.49))
caption(draw,a_cam,"G I Z A     /     0 1                          K H U F U",-.454,.259,.013,teal)
caption(draw,a_cam,"Königskammer",-.455,.204,.043)
caption(draw,a_cam,"Cheopspyramide   /   Gizeh",-.453,.162,.017,grey)
caption(draw,a_cam,"01    DECKE",-.453,.078,.015,amber)
caption(draw,a_cam,"9 Felder, 18 Breiten",-.453,.049,.021)
caption(draw,a_cam,"Nord",-.453,.020,.014,teal)
caption(draw,a_cam,"Süd",-.399,.020,.014,amber)
caption(draw,a_cam,"Feld 2 markiert",-.453,-.005,.014,grey)
caption(draw,a_cam,"Dach um 3,55 m angehoben",-.453,-.027,.014,grey)
caption(draw,a_cam,"02    LICHTER RAUM",-.453,-.083,.015,amber)
caption(draw,a_cam,"10,47 × 5,24 m",-.453,-.113,.023)
caption(draw,a_cam,"Höhe ca. 5,84 m",-.453,-.142,.015,grey)
caption(draw,a_cam,"Boden ca. +42,99 m",-.453,-.166,.015,grey)
caption(draw,a_cam,"PETRIE    1883      /      SMYTH    1867",-.453,-.266,.012,grey)
caption(draw,a_cam,"Fugen teils interpoliert",.456,-.283,.012,grey,"RIGHT")

b_cam = camera(inside,cam_b,O+Vector((3.3,-1.55,1.70)),O+Vector((-3.45,.16,2.23)),lens=22)
inside.view_settings.exposure = -.62
studio(inside,cam_b,(2.3,-1.95,2.65),(-3.85,1.55,1.65),365,2.25,(1,.74,.47))
studio(inside,cam_b,(-2.87,1.88,3.8),(-4.4,-.54,1.12),330,1.25,(1,.78,.55))
studio(inside,cam_b,(-3.7,-2.16,.41),(-4.85,-1.8,3.2),140,.87,(1,.58,.31))
studio(inside,cam_b,(1.24,2.14,.28),(-1.5,2.06,3.21),145,.85,(.62,.82,1))
studio(inside,cam_b,(3.2,.3,1.9),(1.2,-.16,4.8),90,2,(.71,.8,1))

# Architectural section. The near faces are removable to leave station lines visible.
half = meta["base_m"]/2
apex = meta["apex_m"]
v = [(-half,-half,0),(half,-half,0),(half,half,0),(-half,half,0),(0,0,apex)]
for j,side in enumerate(("Süd","Ost","Nord","West")):
    face = mesh(frame,side+" · ideale Verkleidung",[v[j],v[(j+1)%4],v[4]],[(0,1,2)],ice)
    source(face,"Petrie §25","Quadratische Idealhülle, ursprüngliche Höhe","casing."+str(j))
    face.hide_render = side != "West"
    if face.hide_render:
        face.display_type = "WIRE"
    line(section,"Grat "+side,[v[j],v[4]],grey,.14)
line(section,"Grundquadrat",v[:4]+[v[0]],grey,.12)
for side in (-1,1):
    line(section,"Schnitt · Kante",[(0,side*half,0),v[4]],white,.24)
line(section,"Pflaster",[(0,-half-5,0),(0,half+5,0)],grey,.10)
for tick in range(-10,11):
    line(section,"Teilung 10 m",[(0,tick*10,0),(0,tick*10,-1.15)],grey,.09)
controls = data["controls"]
points = {k: Vector([q*M for q in xyz]) for k,xyz in controls["points"].items() if None not in xyz}
for name,pos in points.items():
    geom = bpy.data.meshes.new("Station "+name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.75)
    bm.to_mesh(geom)
    bm.free()
    pin = obj(context,"Station · "+name,geom)
    pin.location = pos
    pin["Koordinaten in"] = controls["points"][name]
    pin["Petrie ± in"] = str(controls["reported_pm_xyz_in"][name])
    pin.data.materials.append(amber)
    source(pin,"Petrie VII §64","Tabellenposition · Markergröße frei","point."+name)
for a,b in controls["segments"]:
    axis = line(context,a+" / "+b,[points[a],points[b]],teal,.29)
    source(axis,"Petrie VII §64","Sehne zwischen Stationen, keine Gangoberfläche",a+"."+b)
box = grid_solid(context,"Königskammer · Raumhülle",([-X,X],[-Y,Y],[0,H]),
                 lambda i,j,k:True,amber,O,0)
source(box,"Petrie VII §53,55","Idealisiertes Lichtmaß","kc.envelope")
for z in range(0,42,3):
    line(section,"Lot · Kammer",[(O.x,O.y,z),(O.x,O.y,z+1.15)],amber,.1)
# Slight oblique look from the east; ±Y are the sides of the diagram.
c_cam = camera(site,cam_c,(470,-52,96),(0,0,56),335)
light(cam_c,"Streiflicht",(130,-180,260),(0,0,60),605000,160,(1,.79,.51))
light(cam_c,"Fülllicht",(140,175,195),(0,0,50),275000,105,(.5,.71,1))
caption(labels,c_cam,"G I Z A     /     0 3",-.456,.263,.014,teal)
caption(labels,c_cam,"Cheops",-.457,.214,.042)
caption(labels,c_cam,"Ideale Außenhülle",-.455,.171,.016,grey)
caption(labels,c_cam,"146,71 m",.456,.254,.026,white,"RIGHT")
caption(labels,c_cam,"rekonstruierte Höhe",.456,.222,.014,grey,"RIGHT")
caption(labels,c_cam,"230,35 m",.456,.167,.026,white,"RIGHT")
caption(labels,c_cam,"mittlere Basis",.456,.135,.014,grey,"RIGHT")
caption(labels,c_cam,"KÖNIGSKAMMER",-.159,-.024,.012,amber)
caption(labels,c_cam,"+42,99 m",-.159,-.045,.014,white)
caption(labels,c_cam,"Eingang",.324,-.090,.014,amber)
caption(labels,c_cam,"Unterirdische Kammer",-.262,-.236,.013,white)
caption(labels,c_cam,"SÜD",-.452,-.155,.015,grey)
caption(labels,c_cam,"NORD",.452,-.155,.015,grey,"RIGHT")
caption(labels,c_cam,"Messpunkte und Königskammer",-.455,-.266,.015,amber)
caption(labels,c_cam,"Verbindungslinien, keine Gangwände",.455,-.266,.015,teal,"RIGHT")

# A second view of the same four faces. The base is a display plane, not a terrain survey.
skin = layer("41  Rekonstruierte Hülle",outer)
plinth = layer("42  Bezugsebene · Pflaster",outer)
cam_d = layer("43  Kamera und Licht",outer)
text_d = layer("44  Legende",outer)
for face in frame.objects:
    displayed = face.copy()
    displayed.name = face.name + " · Ansicht"
    displayed.display_type = "SOLID"
    displayed.hide_render = False
    skin.objects.link(displayed)
size = half + 13
mesh(plinth,"Bezugsquadrat",[(x*size,y*size,-.1) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],
     [(0,1,2,3)],vellum,solid=1.5,bevel=.22)
for x in range(-130,131,10):
    for axis in (0,1):
        path = [(x,y,-.035) if axis else (y,x,-.035) for y in (-size,size)]
        line(plinth,"Raster 10 m",path,grey,.045)
for j in range(4):
    line(plinth,"Eckachse",[v[j],v[(j+1)%4]],amber,.17)
d_cam = camera(outer,cam_d,(309,-446,219),(0,0,50),392)
light(cam_d,"Abendlicht",(-310,-250,340),(0,0,30),2000000,35,(1,.79,.51))
light(cam_d,"Himmelslicht",(360,195,220),(0,0,10),1400000,205,(.63,.8,1))
caption(text_d,d_cam,"G I Z A     /     0 4",-.456,.264,.015,teal)
caption(text_d,d_cam,"Verkleidung",-.456,.214,.037,white)
caption(text_d,d_cam,"Ideale Form nach Petrie",-.456,.177,.015,grey)
caption(text_d,d_cam,"51° 52' ",.453,.238,.035,amber,"RIGHT")
caption(text_d,d_cam,"Neigung der Flächen",.451,.199,.015,grey,"RIGHT")
caption(text_d,d_cam,"Raster 10 m",-.456,-.271,.015,grey)
caption(text_d,d_cam,"Basis 230,35 m   /   Höhe 146,71 m",.456,-.271,.015,white,"RIGHT")

# Embedded, non-executable notes and exact source inputs.
for filename,contents in (("00 START", (ROOT/"docs/blender.md").read_text(encoding="utf-8")),
                          ("01 Vermessung.json",STUDY.read_text(encoding="utf-8")),
                          ("02 Messlinien.json",REPORT.read_text(encoding="utf-8"))):
    bpy.data.texts.new(filename).write(contents)
import json
bpy.data.texts.new("03 Gegenprobe.json").write(json.dumps(meta,indent=2,ensure_ascii=False))
bpy.context.window.scene = main
bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            sp.clip_end = 2500
            sp.overlay.show_overlays = False
            sp.shading.type = 'SOLID'
            sp.shading.color_type = 'MATERIAL'
            sp.shading.light = 'STUDIO'
            sp.shading.show_cavity = True
            sp.shading.cavity_type = 'BOTH'
            sp.shading.show_specular_highlight = False
            sp.region_3d.view_distance = 15
            sp.region_3d.view_location = target
            sp.region_3d.view_rotation = a_cam.rotation_euler.to_quaternion()
            sp.region_3d.view_perspective = 'CAMERA'
            sp.region_3d.view_camera_zoom = 10
        if area.type == 'TEXT_EDITOR':
            area.spaces.active.text = bpy.data.texts["00 START"]
bpy.context.preferences.filepaths.save_version = 0
if __name__ == '__main__':
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"GIZA-01.blend"),compress=True)
    if "--" in sys.argv:
        for which in sys.argv[sys.argv.index("--")+1:]:
            idx = int(which[0])-1
            scene = (main,inside,site,outer)[idx]
            if "test" in which:
                scene.render.resolution_percentage = 48
                scene.cycles.samples = 10
            elif "view" in which:
                scene.render.resolution_percentage = 90
                scene.cycles.samples = 96 if idx == 0 else 36
            scene.render.filepath = str(out/("GIZA-"+which+".png"))
            bpy.ops.render.render(write_still=True,scene=scene.name)
