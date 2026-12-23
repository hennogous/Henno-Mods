"""Original joint UV2 layout for props and the garden.

Keep the approved Quarter_A.png for existing props. Repacking requires all
consumers of this cell to move together. Use herbalist_state_bake.py for the
current house and shell. Never transfer this script's placeholder UV3.
"""
import json
from pathlib import Path
import sys

import bpy
from mathutils import Matrix

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from csc_model.recipes import apothecaries
from csc_model.scene import atlas
from csc_model.occlusion import bake
from csc_model.validate import check_uv
from scene_export.decode_blend import decode_mesh


def main(master, out):
    out.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    with bpy.data.libraries.load(str(master / "Herbalist-Expanded.blend")) as (data, target):
        target.objects = sorted(n for n in data.objects if n[:2] in ("01", "02", "03", "04"))
    objects = list(target.objects)
    assert len(objects) == 4
    for ob in objects:
        assert ob.get("purpose") == "Procedural study"
        for name in ("UV3", "UV2"):
            ob.data.uv_layers.remove(ob.data.uv_layers[name])
    for name, recipe in (("DryingShade", apothecaries.shade), ("HerbBed", apothecaries.bed)):
        objects.append(bpy.data.objects.new(name, recipe().mesh(name)))
    mat = atlas(master, "Herbalist")
    for ob in objects:
        scene.collection.objects.link(ob)
        ob.data.materials.clear()
        ob.data.materials.append(mat)
        ob.hide_set(False)
        ob.hide_render = False
    bpy.context.view_layer.update()
    # Local-only rays keep independent AE placements from baking into one another.
    # Supersample the 496 px AO region. Keep the moving doors' white strip.
    bake(scene, objects, mat, out, "Quarter")
    check_uv(out, objects)
    names = ("Herbalist", "Herbalist_Mortar", "Herbalist_Basket", "Herbalist_Cart",
             "DryingShade", "HerbBed")
    for i, (name, ob) in enumerate(zip(names, objects, strict=True)):
        apothecaries.quarter_uvs(ob.data)
        mesh = decode_mesh(ob, Matrix.Identity(4) if i else ob.matrix_world, require_weights=False)
        (out / (name + ".json")).write_text(json.dumps(mesh))


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Run in background Blender")
    main(*(Path(p).resolve() for p in sys.argv[sys.argv.index("--") + 1:]))
