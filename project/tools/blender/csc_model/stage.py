"""Blender helpers for the Classical 02 comparison site. Only append review data."""

import bpy


def append_site(path):
    sc = bpy.context.scene
    with bpy.data.libraries.load(str(path), link=False) as (src, load):
        load.collections = [
            n for n in src.collections if n.startswith(("02  •  Classical", "03  •  Cameras"))
        ]
        load.objects = ["Scale proof", "Neighbours"]
        load.worlds = ["Review World"]
    for c in load.collections:
        sc.collection.children.link(c)
    for c in load.objects:
        sc.collection.objects.link(c)
    sc.world = load.worlds[0]
    sc.camera = bpy.data.objects["Review"]
    assert not any("CSC_Level" in o.name for o in bpy.data.objects)


def append_neighbours(path):
    with bpy.data.libraries.load(str(path), link=False) as (src, load):
        load.collections = [n for n in src.collections if n.startswith("Neighbour check")]
    if len(load.collections) != 1:
        raise ValueError("Expected one neighbour reference collection")
    near = load.collections[0]
    bpy.context.scene.collection.children.link(near)
    return near


if __name__ == "__main__":
    import sys
    from pathlib import Path

    source, dest = map(Path, sys.argv[sys.argv.index("--") + 1 :])
    if not bpy.app.background or dest.exists():
        raise ValueError("Use a new output file in background Blender")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    append_site(source)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest))
