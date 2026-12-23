"""Stage UV2-only updates to Herbalist quad studies and final triangulated masters.

Run after herbalist_state_bake.py and pack_quarter_ao2.py. Supply the original
Herbalist folder, state bake folder, AO2 preview PNG and a separate output folder.
Saved relative links resolve in the permanent Herbalist and sibling Atlas folders.
"""
import json
from pathlib import Path
import sys

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from herbalist_state_bake import HERO, STATES


def bind_preview(mesh, image_path, relative):
    # The intact studies share paint with small props. Their original AO and
    # their UV2 must stay together when the house moves to a different sheet.
    if mesh.materials[0].users > 1:
        mesh.materials[0] = mesh.materials[0].copy()
    mat = mesh.materials[0]
    tree = mat.node_tree
    target = next((node for node in tree.nodes if node.type == "TEX_IMAGE"
                   and node.inputs["Vector"].links
                   and getattr(node.inputs["Vector"].links[0].from_node, "uv_map", "") == "UV2"), None)
    if target is None:
        # The original shell study had no AO preview branch.
        uv = tree.nodes.new("ShaderNodeUVMap")
        uv.uv_map = "UV2"
        uv.location = (-1050, 490)
        target = tree.nodes.new("ShaderNodeTexImage")
        target.location = (-800, 490)
        tree.links.new(uv.outputs[0], target.inputs["Vector"])
        mix = tree.nodes.new("ShaderNodeMixRGB")
        mix.location = (-310, 420)
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = .5
        base = tree.nodes["Principled BSDF"].inputs["Base Color"]
        tree.links.new(base.links[0].from_socket, mix.inputs[1])
        tree.links.new(target.outputs[0], mix.inputs[2])
        tree.links.new(mix.outputs[0], base)
    image = bpy.data.images.load(str(image_path))
    image.filepath = relative
    image.colorspace_settings.name = "Non-Color"
    target.image = image


def stage(master, bake, atlas, out):
    if out.is_relative_to(master) or out.is_relative_to(Path(__file__).resolve().parents[4]):
        raise ValueError("Use a separate scratch directory")
    (out / "_FINAL").mkdir(exist_ok=True, parents=True)
    for study, name, suffix in STATES:
        stem = HERO + suffix
        data = json.loads((bake / (stem + ".json")).read_text())
        paths = [Path(study + ".blend"), Path("_FINAL") / (stem + "_FINAL.blend")]
        if not suffix:
            paths.append(Path("Herbalist.blend"))
        for rel in paths:
            bpy.ops.wm.open_mainfile(filepath=str(master / rel), load_ui=False, use_scripts=False)
            final = rel.parent.name == "_FINAL"
            if final:
                mesh = bpy.data.objects[HERO + ("_Shell#M" if suffix else "_Mesh#M")].data
                lines = (bake / (stem + ".cn6")).read_text().splitlines()
                rows = [line.split() for line in lines[lines.index("vertices")+1:lines.index("triangles")]]
                if not np.allclose([list(v.co) for v in mesh.vertices],
                                   np.asarray([row[:3] for row in rows], float), rtol=0, atol=.0001):
                    raise ValueError(f"{stem}: final mesh and CN6 disagree")
                uv = [(float(row[14]), 1 - float(row[15])) for row in rows]
                coords = [uv[loop.vertex_index] for loop in mesh.loops]
                bind_preview(mesh, atlas, "//../../Atlas/" + atlas.name)
            else:
                mesh = bpy.data.objects[name].data
                if ([loop.vertex_index for loop in mesh.loops] != data["loops"]
                        or [list(v.co) for v in mesh.vertices] != data["xyz"]):
                    raise ValueError(f"{study}: the study geometry changed")
                coords = data["uv2"]
                bind_preview(mesh, bake / "Herbalist_States_A.png", "//../Atlas/Herbalist_States_A.png")
            for loop, point in zip(mesh.uv_layers["UV2"].data, coords, strict=True):
                loop.uv = point
            bpy.context.preferences.filepaths.save_version = 0
            bpy.ops.wm.save_as_mainfile(filepath=str(out / rel), relative_remap=False, copy=True)


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Run in background Blender")
    stage(*(Path(p).resolve() for p in sys.argv[sys.argv.index("--") + 1:]))
