# -*- coding: utf-8 -*-
"""
Baut eine stilisierte Mensch-Figur (~1,8 m) aus Primitiven
mit einer 17-Knochen-Armatur und bone-parenting.

In Blender: Scripting-Tab -> Neuen Text-Block anlegen -> dieses Skript
einfuegen -> "Run Script". Oder per CLI:
    blender --python build_figur.py
"""
import bpy
from mathutils import Vector

OX = 2.0  # X-Versatz, damit die Figur nicht auf dem alten Cube steht


# --------------------------------------------------------------------------
# Materialien (Farben immer am BSDF-Node, nicht an material.diffuse_color!)
# --------------------------------------------------------------------------
def get_mat(name, color):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs['Base Color'].default_value = color
    return m


skin = get_mat("Skin", (0.87, 0.65, 0.52, 1))
shirt = get_mat("Shirt", (0.15, 0.35, 0.85, 1))
pants = get_mat("Pants", (0.25, 0.25, 0.28, 1))
shoes = get_mat("Shoes", (0.08, 0.08, 0.08, 1))
hair = get_mat("Hair", (0.25, 0.15, 0.08, 1))


# --------------------------------------------------------------------------
# Armatur: 17 Bones (Menschen-Blockfigur, T-Pose-aehnlich)
# --------------------------------------------------------------------------
BONES = [
    # name,             head,              tail,              parent
    ("hips",  (0, 0, 0.95), (0, 0, 1.05), None),
    ("spine", (0, 0, 1.05), (0, 0, 1.25), "hips"),
    ("chest", (0, 0, 1.25), (0, 0, 1.45), "spine"),
    ("neck",  (0, 0, 1.45), (0, 0, 1.55), "chest"),
    ("head",  (0, 0, 1.55), (0, 0, 1.80), "neck"),
    ("upper_arm.L", ( 0.24, 0, 1.42), ( 0.24, 0, 1.12), "chest"),
    ("forearm.L",   ( 0.24, 0, 1.12), ( 0.24, 0, 0.85), "upper_arm.L"),
    ("hand.L",      ( 0.24, 0, 0.85), ( 0.24, 0, 0.72), "forearm.L"),
    ("upper_arm.R", (-0.24, 0, 1.42), (-0.24, 0, 1.12), "chest"),
    ("forearm.R",   (-0.24, 0, 1.12), (-0.24, 0, 0.85), "upper_arm.R"),
    ("hand.R",      (-0.24, 0, 0.85), (-0.24, 0, 0.72), "forearm.R"),
    ("thigh.L", ( 0.10, 0, 0.95), ( 0.10, 0, 0.52), "hips"),
    ("shin.L",  ( 0.10, 0, 0.52), ( 0.10, 0, 0.08), "thigh.L"),
    ("foot.L",  ( 0.10, 0, 0.08), ( 0.10, -0.22, 0.03), "shin.L"),
    ("thigh.R", (-0.10, 0, 0.95), (-0.10, 0, 0.52), "hips"),
    ("shin.R",  (-0.10, 0, 0.52), (-0.10, 0, 0.08), "thigh.R"),
    ("foot.R",  (-0.10, 0, 0.08), (-0.10, -0.22, 0.03), "shin.R"),
]

arm_data = bpy.data.armatures.new("HumanArm")
arm = bpy.data.objects.new("HumanRig", arm_data)
bpy.context.collection.objects.link(arm)
arm.location = (OX, 0, 0)

bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
for name, h, t, parent in BONES:
    b = eb.new(name)
    b.head = Vector(h)
    b.tail = Vector(t)
    if parent:
        b.parent = eb[parent]
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.view_layer.update()


# --------------------------------------------------------------------------
# Koerperteile (Primitiv-Meshes)
# --------------------------------------------------------------------------
def smooth(obj):
    for p in obj.data.polygons:
        p.use_smooth = True


def add_box(name, loc, size, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(loc[0] + OX, loc[1], loc[2]))
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    o.data.materials.append(mat)
    return o


def add_cyl(name, loc, r, depth, mat):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16, radius=r, depth=depth, location=(loc[0] + OX, loc[1], loc[2]))
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    smooth(o)
    return o


def add_sphere(name, loc, r, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24, ring_count=16, radius=r, location=(loc[0] + OX, loc[1], loc[2]))
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    smooth(o)
    return o


parts = [
    (add_box("Hips",  (0, 0, 1.02), (0.30, 0.20, 0.18), pants), "hips"),
    (add_box("Torso", (0, 0, 1.30), (0.36, 0.22, 0.42), shirt), "chest"),
    (add_cyl("Neck",  (0, 0, 1.50), 0.05, 0.10, skin), "neck"),
    (add_sphere("Head", (0, 0, 1.67), 0.125, skin), "head"),
    (add_sphere("Hair", (0, 0.02, 1.74), 0.115, hair), "head"),
]
for s, sgn in (("L", 1), ("R", -1)):
    parts += [
        (add_cyl("UpperArm." + s, (0.24 * sgn, 0, 1.27), 0.045, 0.30, shirt), "upper_arm." + s),
        (add_cyl("Forearm." + s, (0.24 * sgn, 0, 0.985), 0.040, 0.27, skin), "forearm." + s),
        (add_box("Hand." + s, (0.24 * sgn, 0, 0.79), (0.07, 0.05, 0.12), skin), "hand." + s),
        (add_cyl("Thigh." + s, (0.10 * sgn, 0, 0.735), 0.062, 0.43, pants), "thigh." + s),
        (add_cyl("Shin." + s, (0.10 * sgn, 0, 0.30), 0.050, 0.44, pants), "shin." + s),
        (add_box("Foot." + s, (0.10 * sgn, -0.07, 0.045), (0.10, 0.26, 0.09), shoes), "foot." + s),
    ]

# An Knochen binden (bone parenting mit Weltmatrix-Erhalt)
bpy.context.view_layer.update()
for obj, bone_name in parts:
    mw = obj.matrix_world.copy()
    obj.parent = arm
    obj.parent_type = 'BONE'
    obj.parent_bone = bone_name
    obj.matrix_world = mw

print("Fertig: HumanRig mit %s Koerperteilen an x=%s" % (len(parts), OX))