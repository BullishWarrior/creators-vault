"""Ferdie Marsh v2: builds the model and renders two passes per view for the ink composite.

  flat_<view>.png   flat material colours (Workbench, no lighting)
  shade_<view>.png  white-clay lighting with cast shadows (Cycles)

Run: blender -b -P build_ferdie_v2.py -- <output_dir>
Then: python compose_ink.py <output_dir>
"""
import sys
import math
import bpy
import glob
import os
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp"

bpy.ops.wm.read_factory_settings(use_empty=True)


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb(hexcol):
    return tuple(lin(int(hexcol[i:i + 2], 16) / 255) for i in (1, 3, 5))


def make_mat(name, hexcol):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb(hexcol), 1)
    bsdf.inputs["Roughness"].default_value = 1.0
    for k in ("Specular IOR Level", "Specular"):
        if k in bsdf.inputs:
            bsdf.inputs[k].default_value = 0.0
            break
    m.diffuse_color = (*rgb(hexcol), 1)  # used by Workbench flat pass
    return m


INK = make_mat("ink", "#130F11")
SKIN = make_mat("skin", "#D9A66C")
HAIR = make_mat("hair", "#8A8A8A")
RED = make_mat("waistcoat", "#8F2F33")
CREAM = make_mat("cream", "#F1E7C6")
GOLD = make_mat("gold", "#D79B2F")
IRIS = make_mat("iris", "#3A6E8C")
BROW = make_mat("brow", "#4A4A4A")

root = bpy.data.objects.new("Ferdie", None)
bpy.context.collection.objects.link(root)


def link(o, mat):
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    o.parent = root
    return o


def sphere(loc, scale, mat, name="part", rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=loc, segments=64, ring_count=32)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.rotation_euler = rot
    return link(o, mat)


def cyl(loc, radius, depth, mat, rot=(0, 0, 0), name="cyl"):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc, vertices=48)
    o = bpy.context.object
    o.name = name
    o.rotation_euler = rot
    return link(o, mat)


MESH = sys.argv[sys.argv.index("--") + 2]
import numpy as np
TROUSER = make_mat("trouser", "#4A3D52")
SHOE = make_mat("shoe", "#5A3324")
CREAM2 = make_mat("cream2", "#E6D5AC")
RED2 = make_mat("lapel", "#74252B")
MATS = {"skin": SKIN, "cream": CREAM, "cream2": CREAM2, "red": RED, "red2": RED2,
        "trouser": TROUSER, "shoe": SHOE, "hair": HAIR, "ink": INK, "brow": BROW}


def add_mesh(name, verts, faces, mat, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(int(i) for i in f) for f in faces])
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.parent = root
    return o


for path in sorted(glob.glob(f"{MESH}/*.npz")):
    name = os.path.basename(path)[:-4]
    if name in ("strokes", "extra"):
        continue
    d = np.load(path)
    add_mesh(name, d["v"], d["f"], MATS[name.split("_")[0]])

d = np.load(f"{MESH}/strokes.npz")
for i in range(int(d["n"])):
    cu = bpy.data.curves.new(f"s{i}", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.0
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    pts, rad = d[f"p{i}"], d[f"r{i}"]
    sp.points.add(len(pts) - 1)
    for j, (p, r) in enumerate(zip(pts, rad)):
        sp.points[j].co = (*p, 1)
        sp.points[j].radius = float(r)
    m = str(d[f"m{i}"])
    cu.materials.append(MATS[m])
    o = bpy.data.objects.new(f"{'hairstrand' if m == 'hair' else 'detail'}_{i}", cu)
    bpy.context.collection.objects.link(o)
    o.parent = root


def sphere(loc, scale, mat, name):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=loc, segments=48, ring_count=24)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    o.parent = root
    return o


ex = np.load(f"{MESH}/extra.npz")
for i, p in enumerate(ex["buttons"]):
    sphere(tuple(p), (.045, .028, .045), GOLD, f"button{i}")
add_mesh("pocket_square", ex["square"], [(0, 1, 2)], CREAM, smooth=False)
for s in (-1, 1):
    n = "l" if s < 0 else "r"
    x, z = s * .19, 4.21
    sphere((x, -.33, z), (.103, .103, .103), CREAM, f"eyewhite_{n}")
    sphere((x - s * .008, -.425, z - .008), (.047, .016, .047), IRIS, f"iris_{n}")
    sphere((x - s * .008, -.441, z - .008), (.022, .008, .022), INK, f"detail_pupil_{n}")
    sphere((x + .008, -.452, z + .008), (.010, .004, .010), CREAM, f"detail_glint_{n}")
    # bow tie wing and shirt collar point
    add_mesh(f"collar_{n}", [(s * .02, -.21, 3.50), (s * .30, -.26, 3.50), (s * .23, -.43, 3.27)], [(0, 1, 2)], CREAM, smooth=False)
    add_mesh(f"bow_{n}", [(0, -.45, 3.34), (s * .17, -.46, 3.43), (s * .17, -.46, 3.25)], [(0, 1, 2)], GOLD, smooth=False)
sphere((0, -.46, 3.34), (.045, .035, .05), GOLD, "bow_knot")

# ---- Scene ----
scene = bpy.context.scene
scene.world = bpy.data.worlds.new("World")
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes["Background"]
BGHEX = "#17131A"
bg.inputs["Color"].default_value = (*rgb(BGHEX), 1)
bg.inputs["Strength"].default_value = 0.0  # no ambient light in the shade pass
scene.world.color = rgb(BGHEX)  # background colour for Workbench

# One main light: high, front, to the left. Soft fill only.
bpy.ops.object.light_add(type="SUN")
key = bpy.context.object
key.data.energy = 4.0
key.data.angle = math.radians(4)
key.rotation_euler = (math.radians(50), 0, math.radians(-38))
bpy.ops.object.light_add(type="SUN")
fill = bpy.context.object
fill.data.energy = 0.9
fill.data.angle = math.radians(40)
fill.rotation_euler = (math.radians(75), 0, math.radians(45))

scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"

CLAY = make_mat("clay", "#FFFFFF")


def camera(name, loc, target, lens):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam = bpy.data.objects.new(name, cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return cam


for _i, _o in enumerate(root.children):
    k = _i + 2
    _o.color = (((k * 53) % 251) / 255 + 0.02, ((k * 97) % 241) / 255 + 0.02, ((k * 31) % 233) / 255 + 0.02, 1)
DETAILS = [o for o in root.children if o.name.startswith("detail")]


def render_pass(path, flat):
    for o in DETAILS:
        o.hide_render = flat != True  # drawn ink gets no outline and casts no shadow
    if flat == "id":
        scene.render.engine = "BLENDER_WORKBENCH"
        scene.display.shading.light = "FLAT"
        scene.display.shading.color_type = "OBJECT"
        scene.display.render_aa = "OFF"
        scene.display.shading.show_cavity = False
        scene.display.shading.show_object_outline = False
        scene.view_layers[0].material_override = None
    elif flat:
        scene.render.engine = "BLENDER_WORKBENCH"
        scene.display.shading.light = "FLAT"
        scene.display.shading.color_type = "MATERIAL"
        scene.display.render_aa = "8"
        scene.display.shading.show_cavity = False
        scene.display.shading.show_object_outline = False
        scene.view_layers[0].material_override = None
    else:
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 24
        scene.cycles.use_denoising = False
        scene.view_layers[0].material_override = CLAY
    scene.render.use_freestyle = False
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def do_view(name, rot_deg, cam):
    root.rotation_euler = (0, 0, math.radians(rot_deg))
    scene.camera = cam
    render_pass(f"{OUT}/flat_{name}.png", True)
    render_pass(f"{OUT}/id_{name}.png", "id")
    render_pass(f"{OUT}/shade_{name}.png", False)
    print("done", name)


full = (0, 0, 2.45)
do_view("front", 0, camera("c_front", (0, -13, 2.45), full, 85))
do_view("three_quarter", 35, camera("c_34", (0, -13, 2.45), full, 85))
do_view("side", 90, camera("c_side", (0, -13, 2.45), full, 85))
do_view("face", 0, camera("c_face", (0, -5.6, 4.17), (0, 0, 4.17), 85))
