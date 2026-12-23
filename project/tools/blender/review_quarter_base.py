"""Matched local inspection of a saved base and optional hero.

Run with background Blender after prepare_ancient_bases.py. The independent
Pantry guide is review-only. This worker never writes an export, XLP or AST.
"""

import argparse
import bpy
import sys
import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path
from mathutils import Matrix, Vector

from runpy import run_path

sys.dont_write_bytecode = True


def district_tint(base_name, comparison_blue):
    """Use the game field for registered Quarters, including worktree previews."""
    quarter = base_name.split("_", 2)[1] if base_name.startswith("CSC_") else ""
    district = f"DISTRICT_CSC_{quarter}_QUARTER"
    fallback = (0.105, 0.435, 0.80, 1)
    if comparison_blue:
        return "Shared comparison blue", fallback
    path = Path(__file__).resolve().parents[3] / "Civ Supply Chains/ArtDefs/CSC_Landmarks.artdef"
    rows = ET.parse(path).findall("./m_RootCollections/Element/Element")
    for row in rows:
        if row.find(f"m_Name[@text='{district}']") is None:
            continue
        field = row.find("./m_Fields/m_Values/Element/m_ParamName[@text='TintColor']/..")
        if field is None:
            raise ValueError(f"{district} has no TintColor in {path}")
        rgb = tuple(float(field.findtext("m_" + c)) for c in "rgb")
        if not all(0 <= value <= 255 for value in rgb):
            raise ValueError(f"Invalid {district} TintColor {rgb}")
        # Approximate the game mask multiplier. The game owns lighting and tonemapping.
        return f"{district} TintColor {rgb}", (*[value / 255 for value in rgb], 1)
    return f"No registered {district}, using comparison blue", fallback


Inspector = run_path(str(Path(__file__).parent / "csc_model/references/render.py"))[
    "Inspector"
]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("directory", type=Path)
parser.add_argument("base", help="Base AST identity recorded in bases.json")
parser.add_argument(
    "--hero", help="Optional independently selected building AST identity"
)
parser.add_argument("--plan", action="store_true")
parser.add_argument("--comparison-blue", action="store_true", help="Use a common blue across Quarters for composition comparisons")
parser.add_argument("--neighbour", help="Second hero to review alongside the first")
parser.add_argument("--save", action="store_true")
opt = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
W = opt.directory.resolve()
job = json.loads((W / "bases.json").read_text(encoding="utf-8"))
job["output"] = str(W)
names = [n for n in (opt.base, opt.hero, opt.neighbour) if n]
if not all(n in job["roots"] and Path(n).name == n for n in names):
    parser.error("Choose prepared AST identities")
title = "-".join(names)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
b = Inspector(job, "sv")

for n in names:
    b.assemble(job["roots"][n], Matrix.Identity(4), root=True)
for i, o in enumerate(b.objects):
    if o.active_material.get("card"):
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            p.z = 0.055 + i * 0.0006
            v.co = o.matrix_world.inverted() @ p
        o.visible_shadow = False
label, tint = district_tint(opt.base, opt.comparison_blue)
sc["preview_tint"] = label
print("Preview tint", label, flush=True)
for mat in bpy.data.materials:
    if mat.use_nodes and mat.node_tree.nodes.get("TintMask"):
        nt = mat.node_tree
        nodes = nt.nodes
        mask = nodes["TintMask"]
        red = nodes.new("ShaderNodeSeparateColor")
        nt.links.new(mask.outputs["Color"], red.inputs[0])
        bs = nodes["Principled BSDF"]
        target = bs.inputs["Base Color"]
        base = target.links[0].from_socket
        mix = nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.label = "District tint • mask R"
        mix.inputs[2].default_value = tint
        nt.links.new(red.outputs["Red"], mix.inputs[0])
        nt.links.new(base, mix.inputs[1])
        nt.links.new(mix.outputs[0], target)
    if mat.get("card"):
        bs = mat.node_tree.nodes.get("Principled BSDF")
        if bs:
            bs.inputs["Specular IOR Level"].default_value = 0.0
raw = json.loads((W / "hex.json").read_text())
vs = [v["position"] for v in raw["meshes"][0]["vertices"]][:6]


def floor(name, vs, color):
    m = bpy.data.meshes.new(name)
    m.from_pydata(vs, [], [list(range(len(vs)))[::-1]])
    m.update()
    o = bpy.data.objects.new(name, m)
    sc.collection.objects.link(o)
    a = bpy.data.materials.new(name)
    a.diffuse_color = (*color, 1)
    a.use_nodes = True
    bs = a.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = 1
    bs.inputs["Specular IOR Level"].default_value = 0.06
    o.data.materials.append(a)


floor("Hex edge", [(x * 1.008, y * 1.008, -0.15) for x, y, z in vs], (0.49, 0.40, 0.22))
floor("Pantry Hex guide", vs, (0.23, 0.292, 0.112))
for o in sc.objects:
    if o.name in ("Pantry Hex guide", "Hex edge"):
        o["review_only"] = True
        o["source"] = "Pantry Hex.fgx reference only. Excluded from export."
sc["review_only"] = True
sc.world = bpy.data.worlds.new("warm day")
sc.world.use_nodes = True
bg = sc.world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.78, 0.85, 1.0, 1)
bg.inputs[1].default_value = 0.85
bpy.ops.object.light_add(type="SUN", location=(-400, -380, 600))
sun = bpy.context.object
sun.rotation_euler = (-sun.location).to_track_quat("-Z", "Y").to_euler()
sun.data.energy = 3.0
sun.data.angle = math.radians(9)
sun.data.color = (1, 0.905, 0.77)
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.data.type = "ORTHO"
cam.data.clip_end = 5000
sc.camera = cam
sc.render.engine = "CYCLES"
sc.cycles.samples = 6
sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.cycles.transparent_max_bounces = 16
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = -0.08
sc.render.image_settings.file_format = "PNG"
sc.render.resolution_percentage = 100


def view(plan):
    cam.location = (0, 0, 1200) if plan else (0, -980, 850)
    cam.rotation_euler = (
        (Vector((0, 0, 0 if plan else 16)) - cam.location)
        .to_track_quat("-Z", "Y")
        .to_euler()
    )
    sc.render.resolution_x, sc.render.resolution_y = (
        (950, 1000) if plan else (1120, 900)
    )
    cam.data.ortho_scale = 790 if plan else 710
    sc.render.filepath = str(W / ("blue-" + title + ("-plan" if plan else "") + ".png"))
    if not plan and opt.save:
        bpy.ops.wm.save_as_mainfile(filepath=str(W / ("blue-" + title + ".blend")))
    bpy.ops.render.render(write_still=True)


if opt.plan:
    view(True)
view(False)
