"""Optional orientation plate. The parent builder owns saving and active camera choice."""
import math
from itertools import pairwise

import bmesh
import bpy
from mathutils import Vector

from blender import field as f
from giza import globe as geo


def paths(col, name, lines, mat, width, lift):
    """A single curve datablock per theme. Short chords clear the sphere."""
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = '3D'
    data.bevel_depth = width
    data.bevel_resolution = 0
    data.materials.append(mat)
    ob = f.obj(col, name, data)
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    for points in lines:
        vertices = [geo.xyz(*points[0], lift)]
        for (x,y), (u,v) in pairwise(points):
            n = math.ceil(math.hypot(u-x,v-y) / 3)
            vertices.extend(geo.xyz(x+(u-x)*j/n, y+(v-y)*j/n, lift) for j in range(1,n+1))
        path = data.splines.new('POLY')
        path.points.add(len(vertices)-1)
        for p, xyz in zip(path.points, vertices):
            p.co = (*xyz,1)
    ob["Status"] = "Orientierung · schematisch"
    return ob


def build():
    meta, data = geo.report(), geo.map_data()
    card = meta["card"]
    s = f.scene("18  |  Globus · Gizeh", "base")
    s["Lokales System"] = "WGS84 · Orientierung · 1 : 2 000 000"
    s["Prüfsumme"] = meta["source_sha256"]
    s["Hinweis"] = "Ein horizontaler Passpunkt. Keine Einpassung lokaler 3D-Geometrie."
    del s["Steinregister"]
    world = f.layer("18a  |  Erdellipsoid und Gradnetz",s)
    coast = f.layer("18b  |  Küsten und Nil · Natural Earth",s)
    pins = f.layer("18c  |  Gizeh · Symbol",s)
    guide = f.layer("18d  |  Beschriftung",s)
    studio = f.layer("18e  |  Kamera",s)

    radius = geo.A / geo.SCALE
    earth = f.obj(world, "WGS84 · Ellipsoid im Modellmaßstab", bpy.data.meshes.new("WGS84"))
    # Smooth, view-independent shading without texture dependencies or grain.
    mat = f.paint("Globus · Meer", (.009,.051,.079), 1)
    earth.data.materials.append(mat)
    nt = mat.node_tree
    geo_node = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = Vector((.59,-.60,.53)).normalized()
    nt.links.new(geo_node.outputs["Normal"], dot.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(dot.outputs["Value"], ramp.inputs[0])
    ramp.color_ramp.interpolation = 'EASE'
    ramp.color_ramp.elements[0].color = (.003,.016,.026,1)
    ramp.color_ramp.elements[1].color = (.012,.092,.146,1)
    facing = nt.nodes.new("ShaderNodeLayerWeight")
    rim = nt.nodes.new("ShaderNodeMixRGB")
    rim.blend_type = "ADD"
    rim.inputs[2].default_value = (.001,.091,.115,1)
    nt.links.new(facing.outputs["Fresnel"], rim.inputs[0])
    nt.links.new(ramp.outputs[0], rim.inputs[1])
    nt.links.new(rim.outputs[0], next(n for n in nt.nodes if n.type == 'EMISSION').inputs[0])
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=radius)
    for v in bm.verts:
        v.co.z *= 1 - 1 / geo.INV_F
    bm.to_mesh(earth.data)
    bm.free()
    for poly in earth.data.polygons:
        poly.use_smooth = True
    earth["Status"] = "Gradnetzträger · ohne Gelände"


    grid = [[(lon,lat) for lat in range(-90,91,3)] for lon in range(-180,180,15)]
    grid += [[(lon,lat) for lon in range(-180,181,3)] for lat in range(-75,76,15) if lat]
    paths(world,"Gradnetz · 15°",grid,f.paint("Globus · Raster",(.047,.14,.164),1),.0032,.003)
    paths(world,"Äquator",[[(lon,0) for lon in range(-180,181,3)]],f.grey,.0036,.003)
    sea = f.paint("Globus · Küstenlinie",(.28,.78,.72),1.3)
    for name, lines, mat, r in [("Küsten",data["coast"],sea,.0057),("Nil",[data["nile"]],f.teal,.009)]:
        ob = paths(coast,name,lines,mat,r,.008)
        ob["Quelle"] = data["source"]
        ob["Kartenstand"] = meta["coast_sha256"]

    width, cx = 12.1, .151
    view = Vector(geo.xyz(23,13)).normalized()
    right = Vector((0,0,1)).cross(view).normalized()
    up = view.cross(right)
    target = -width*cx*right
    cam = f.camera(s,studio,target+view*22,target,width)

    xyz = Vector(geo.xyz(card["longitude"], card["latitude"], .024))
    dot = f.marker(pins,"Gizeh · Basismitte",xyz,.047,f.gilt)
    dot["Status"] = "Näherung aus E1 · Symbol überhöht"
    dot["Breite N"] = card["latitude"]
    dot["Länge O"] = card["longitude"]
    dot["Quelle"] = meta["E1"]["source"]
    dot["Basis"] = meta["D15"]["source"]
    # The leader and its ring are removable camera annotations.
    x, y = right.dot(xyz)/width+cx, up.dot(xyz)/width
    ring = f.line(guide,"Zielkreis",[((x+.010*math.cos(j*math.pi/32))*width,
                                      (y+.010*math.sin(j*math.pi/32))*width,-.26*width)
                                     for j in range(65)],f.amber,.006)
    ring.parent = cam
    f.rule(guide,cam,x+.0071,y+.0071,.358,.245,f.amber,.00056)
    f.rule(guide,cam,.358,.245,.455,.245,f.amber,.00056)

    def label(t,x,y,size,mat=f.white,align="LEFT"):
        f.caption(guide,cam,t,x,y,size,mat,align)

    label("G I Z E H",.455,.265,.017,f.amber,"RIGHT")
    label("G I Z A     /     0 4       +       O R I E N T I E R U N G",-.455,.264,.012,f.teal)
    label("Cheopspyramide",-.458,.199,.043)
    label("Mitte der Basis   /   WGS84, angenähert",-.455,.151,.016,f.grey)
    f.rule(guide,cam,-.455,.112,-.154,.112,f.shadow)
    for i,(key,direction) in enumerate([("latitude","N"),("longitude","O")]):
        label(("%.6f°  "%card[key]).replace(".",",")+direction,-.455,.066-i*.048,.033)
    f.rule(guide,cam,-.455,-.027,-.154,-.027,f.shadow)
    label("V O M   M E S S P U N K T   E 1",-.455,-.068,.012,f.teal)
    for i,(d,direction) in enumerate(zip(card["offset_ne_m"],["nach Norden","nach Osten"])):
        label(("%.3f m"%d).replace(".",","),-.455,-.108-i*.034,.018)
        label(direction,-.361,-.108-i*.034,.017,f.grey)
    label("Ein Passpunkt auf dem Gipfelplateau",-.455,-.192,.015)
    label("Die absolute Genauigkeit bleibt offen.",-.455,-.221,.015,f.grey)
    label("Dash   /   2015 + 2018",-.455,-.268,.0125,f.grey)
    label("Natural Earth   /   Gradnetz 15°",.455,-.268,.0125,f.grey,"RIGHT")
    return s
