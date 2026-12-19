"""Reopen the saved study. Inspect paint and normal mapping independently."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

D, name = sys.argv[sys.argv.index("--") + 1 :]
D = Path(D)
if not bpy.app.background:
    raise RuntimeError("Run diagnostics in background Blender")
bpy.ops.wm.open_mainfile(filepath=str(D / (name + ".blend")), load_ui=False, use_scripts=False)
sc = bpy.context.scene
for c in sc.collection.children:
    if c.name.startswith("02 "):
        c.hide_render = True
sun = next(o for o in sc.objects if o.type == "LIGHT" and o.data.type == "SUN")
sc.world = bpy.data.worlds.new("Studio")
sc.world.color = (0.34, 0.34, 0.34)
sc.render.resolution_x = sc.render.resolution_y = 740
sc.cycles.samples = 6
sc.cycles.max_bounces = 2
sc.cycles.transparent_max_bounces = 4
mat = next(o for o in sc.objects if o.get("purpose")).data.materials[0]
nt = mat.node_tree
bs = nt.nodes["Principled BSDF"]
normal = bs.inputs["Normal"].links[0].from_socket
base = next(n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image.name.startswith(name + "_B"))
em = nt.nodes.new("ShaderNodeEmission")
nt.links.new(base.outputs[0], em.inputs["Color"])
socket = nt.nodes["Material Output"].inputs["Surface"]


def frame(stem):
    sc.render.filepath = str(D / (stem + ".png"))
    bpy.ops.render.render(write_still=True)


sc.view_settings.exposure = 0
nt.links.new(em.outputs[0], socket)
frame("base-only")
nt.links.new(bs.outputs[0], socket)
nt.links.remove(bs.inputs["Base Color"].links[0])
bs.inputs["Base Color"].default_value = (0.43, 0.43, 0.43, 1)
bs.inputs["Roughness"].default_value = 0.84
sun.data.energy = 2.35
sun.data.color = (1, 1, 1)
for label, dir in [("west", (1, 0.66, -0.8)), ("east", (-1, 0.8, -0.72))]:
    sun.rotation_euler = Vector(dir).to_track_quat("-Z", "Y").to_euler()
    nt.links.remove(bs.inputs["Normal"].links[0])
    frame(label + "-off")
    nt.links.new(normal, bs.inputs["Normal"])
    frame(label + "-on")
bpy.ops.wm.open_mainfile(
    filepath=str(D / (name + "-Expanded.blend")), load_ui=False, use_scripts=False
)
c = next(c for c in bpy.data.collections if c.name.startswith("20 "))
assert not c.hide_render and not c.hide_viewport
assert all(im.packed_file for im in bpy.data.images if im.users and im.source == "FILE")
print("Expanded packed with shipment")
