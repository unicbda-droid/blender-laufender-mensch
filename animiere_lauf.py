# -*- coding: utf-8 -*-
"""
Erstellt die Lauf-Animation "RunCycle" auf der HumanRig-Armatur:
24 Frames, zyklich (CYCLES-Modifier).

Voraussetzung: build_figur.py wurde zuvor ausgefuehrt (oder die
laufender-mensch.blend geladen und die Armatur "HumanRig" vorhanden).

In Blender: Scripting-Tab -> Run Script. Oder per CLI:
    blender laufender-mensch.blend --python animiere_lauf.py
"""
import bpy
import math
from mathutils import Euler, Vector

D = math.radians
FRAMES = [1, 7, 13, 19, 25]  # 5 Keys; Frame 25 == Frame 1 (Loop)

arm = bpy.data.objects["HumanRig"]

# Alte Action entfernen, falls vorhanden
if arm.animation_data and arm.animation_data.action:
    old = arm.animation_data.action
    arm.animation_data.action = None
    bpy.data.actions.remove(old)

bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')


def set_rot(bname, angles_deg):
    """Rotations-Keys (Grad -> Radiant, XYZ-Euler)."""
    pb = arm.pose.bones[bname]
    pb.rotation_mode = 'XYZ'
    for f, a in zip(FRAMES, angles_deg):
        pb.rotation_euler = Euler((D(a[0]), D(a[1]), D(a[2])), 'XYZ')
        pb.keyframe_insert(data_path="rotation_euler", frame=f)


def set_loc(bname, locs):
    """Locations-Keys fuer das Auf/Ab der Huefte."""
    pb = arm.pose.bones[bname]
    for f, v in zip(FRAMES, locs):
        pb.location = Vector(v)
        pb.keyframe_insert(data_path="location", frame=f)


# --------------------------------------------------------------------------
# Laufzyklus
# --------------------------------------------------------------------------
for s, sign in (("L", 1), ("R", -1)):
    # Oberschenkel pendeln +/-30 Grad, gegengepackt
    set_rot("thigh." + s, [
        (30 * sign, 0, 0), (0, 0, 0), (-30 * sign, 0, 0), (0, 0, 0), (30 * sign, 0, 0)])

    # Knie: nur nach hinten beugend (max. 40 Grad), Phase versetzt
    if s == "L":
        knee = [(5, 0, 0), (35, 0, 0), (40, 0, 0), (10, 0, 0), (5, 0, 0)]
    else:
        knee = [(40, 0, 0), (10, 0, 0), (5, 0, 0), (35, 0, 0), (40, 0, 0)]
    set_rot("shin." + s, [(-a[0], 0, 0) for a in knee])

    # Arme schwingen gegenaeufig zu den Beinen
    set_rot("upper_arm." + s, [
        (-25 * sign, 0, 0), (0, 0, 0), (25 * sign, 0, 0), (0, 0, 0), (-25 * sign, 0, 0)])
    set_rot("forearm." + s, [(-20, 0, 0), (-30, 0, 0), (-20, 0, 0), (-30, 0, 0), (-20, 0, 0)])

    # Fuesse kippen leicht
    set_rot("foot." + s, [(10, 0, 0), (-5, 0, 0), (5, 0, 0), (-10, 0, 0), (10, 0, 0)])

# Oberkoerper: Auf/Ab + leichte Vorneigung, Kopf stabilisiert
set_loc("hips", [(0, 0, 0), (0, 0, 0.03), (0, 0, 0), (0, 0, 0.03), (0, 0, 0)])
set_rot("spine", [(0, 4, 0), (0, 6, 0), (0, 4, 0), (0, 6, 0), (0, 4, 0)])
set_rot("head", [(0, -4, 0), (0, -6, 0), (0, -4, 0), (0, -6, 0), (0, -4, 0)])

bpy.ops.object.mode_set(mode='OBJECT')

# --------------------------------------------------------------------------
# Action zyklich machen (Blender 4.4+ und aelterer kompatibel)
# --------------------------------------------------------------------------
act = arm.animation_data.action
act.name = "RunCycle"

fcurves = []
if hasattr(act, "fcurves"):
    fcurves = list(act.fcurves)
else:
    for layer in act.layers:
        for strip in layer.strips:
            for slot in act.slots:
                try:
                    cb = strip.channelbag(slot)
                    if cb:
                        fcurves.extend(cb.fcurves)
                except Exception:
                    pass

for fc in set(fcurves):
    for kp in fc.keyframe_points:
        kp.interpolation = 'BEZIER'
    if not any(m.type == 'CYCLES' for m in fc.modifiers):
        fc.modifiers.new('CYCLES')

sc = bpy.context.scene
sc.frame_start = 1
sc.frame_end = 24
sc.frame_set(1)
print("RunCycle fertig: %d F-Curves, Frames 1-24, zyklich" % len(fcurves))