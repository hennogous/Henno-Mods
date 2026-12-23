"""Bake the two Herbalist building meshes into one Quarter AO2 cell.

Run in background Blender with -- <Herbalist master directory> <scratch output>.
Read the quad studies, check their triangle correspondence to the actual CN6,
and stage new UV2 only. The scaffold and attachments retain their own materials.
"""
import json
from pathlib import Path
import sys

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from csc_model.occlusion import bake
from csc_model.scene import atlas
from csc_model.validate import check_uv

HERO = "CSC_APOTHECARIES_Herbalist"
STATES = (("Herbalist-Expanded", "01 • Blue drying house", ""),
          ("Herbalist-Shell", "Herbalist shell", "_CON+PIL"))


def transfer(ob, source, target):
    """Match face corners, since CN6 orders vertices by first triangle use."""
    lines = source.read_text().splitlines()
    start = lines.index("vertices") + 1
    end = lines.index("triangles")
    stop = next(i for i in range(end + 1, len(lines)) if lines[i].startswith(("mesh:", "end")))
    mesh = ob.data
    mesh.calc_loop_triangles()
    if len(mesh.loop_triangles) != stop - end - 1 or len(mesh.vertices) != end - start:
        raise ValueError(f"{source.name}: a topology change needs a full geometry export")
    uv2 = {}
    for face, line in zip(mesh.loop_triangles, lines[end + 1:stop], strict=True):
        indices = list(map(int, line.split()[:3]))
        for loop, idx in zip(face.loops, indices, strict=True):
            point = ob.matrix_world @ mesh.vertices[mesh.loops[loop].vertex_index].co
            position = list(map(float, lines[start + idx].split()[:3]))
            if not np.allclose(point, position, atol=.0001, rtol=0):
                raise ValueError(f"{source.name}: unmatched CN6 vertex {idx}")
            u, v = mesh.uv_layers["UV2"].data[loop].uv
            # The top-left cell occupies the first half on both DDS axes.
            pair = (u / 2, (1 - v) / 2)
            if uv2.setdefault(idx, pair) != pair:
                raise ValueError(f"{source.name}: UV2 seam requires vertex split at {idx}")
    if len(uv2) != len(mesh.vertices):
        raise ValueError("Unused CN6 vertices")
    for idx, pair in uv2.items():
        fields = lines[start + idx].split()
        fields[14:16] = [f"{value:.8f}" for value in pair]
        lines[start + idx] = " ".join(fields)
    target.write_text("\n".join(lines) + "\n")


def main(master, out):
    if out.is_relative_to(master) or out.is_relative_to(Path(__file__).resolve().parents[4]):
        raise ValueError("Use a separate scratch directory")
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    material = atlas(master, "Herbalist")
    objects = []
    for study, name, suffix in STATES:
        with bpy.data.libraries.load(str(master / (study + ".blend"))) as (data, target):
            if name not in data.objects:
                raise ValueError(f"Missing {name} in {study}")
            target.objects = [name]
        ob = target.objects[0]
        scene.collection.objects.link(ob)
        ob.hide_set(False)
        ob.hide_render = False
        for layer in ("UV3", "UV2"):
            ob.data.uv_layers.remove(ob.data.uv_layers[layer])
        ob.data.materials.clear()
        ob.data.materials.append(material)
        objects.append(ob)
    bpy.context.view_layer.update()
    # Joint packing, isolated local rays. Neither the other state nor the
    # temporary scaffold should cast shadows onto surviving masonry.
    objects[1].location.x += 500
    bpy.context.view_layer.update()
    bake(scene, objects, material, out, "Herbalist_States", white_gutters=True)
    objects[1].location.x -= 500
    bpy.context.view_layer.update()
    check_uv(out, objects)
    for ob, (_, _, suffix) in zip(objects, STATES, strict=True):
        file = HERO + suffix
        transfer(ob, master / "_FINAL/CN6" / (file + ".cn6"), out / (file + ".cn6"))
        # Keep the face-corner map for the editable quad studies as well.
        (out / (file + ".json")).write_text(json.dumps({
            "xyz": [list(v.co) for v in ob.data.vertices],
            "loops": [l.vertex_index for l in ob.data.loops],
            "uv2": [list(item.uv) for item in ob.data.uv_layers["UV2"].data],
        }))


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Run in background Blender")
    main(*(Path(p).resolve() for p in sys.argv[sys.argv.index("--") + 1:]))
