"""Shared scene primitives. All dimensions in metres unless camera-relative."""
import bpy
import bmesh
from mathutils import Matrix

def ink(name, rgb, prefix="Gang"):
    mat = bpy.data.materials.new(prefix+" · "+name)
    mat.diffuse_color = (*rgb,1)
    mat.use_nodes = True
    mat.cycles.emission_sampling = 'NONE'
    tree = mat.node_tree
    tree.nodes.clear()
    light = tree.nodes.new("ShaderNodeEmission")
    light.inputs[0].default_value = (*rgb,1)
    tree.links.new(light.outputs[0],tree.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    return mat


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


def view(name, checksum, frame):
    s = bpy.data.scenes.new(name)
    s["Freigabe 3D-Befund"] = False
    s["Prüfsumme"] = checksum
    s["Rahmen"] = frame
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


def label(cam,txt,x,y,size,mat,align="LEFT"):
    curve = bpy.data.curves.new(txt,"FONT")
    curve.body, curve.align_x, curve.align_y = txt,align,"CENTER"
    scale = cam.data.ortho_scale
    curve.size = size*scale
    item = obj(cam.users_collection[0],cam.name[-2:]+" · "+txt,curve,mat)
    item.parent = cam
    item.location = (x*scale,y*scale,-.2 if cam.data.type=="PERSP" else -.2*scale)
    return item
