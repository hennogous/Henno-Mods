"""Render one Alchemist study against a packed, read-only Quarter reference.

blender -b <Blockout-02-Long/Alchemist.blend> -P alchemist_study.py -- hall <new-folder>
For an empty scene use recipes.alchemist.build directly.
"""

import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from csc_model.recipes import alchemist

VIEWS = {
    "scale": ((0, 0, 16), (0, -980, 834), 568, 455, 710),
    "quarter": ((0, 0, 16), (0, -980, 834), 1250, 1000, 710),
    "detail": ((152, 60, 45), (0, -980, 834), 840, 690, 239),
    "plan": ((143, 55, 0), (0, 0, 1100), 670, 710, 237),
    "corner": ((152, 67, 48), (-280, -1050, 403), 800, 580, 228),
}


def capture(collection, evaluated):
    graph = bpy.context.evaluated_depsgraph_get()
    result = {}
    for obj in collection.objects:
        if obj.type != "MESH":
            continue
        mesh = obj.evaluated_get(graph) if evaluated else obj
        result[obj.name] = (
            [mesh.matrix_world @ v.co for v in mesh.data.vertices],
            len(mesh.data.polygons),
        )
    return result


def distance(a, b):
    tree = KDTree(len(b))
    for i, v in enumerate(b):
        tree.insert(v, i)
    tree.balance()
    return max(tree.find(v)[2] for v in a)


def compare(old, new):
    if old.keys() != new.keys():
        raise ValueError(f"Different mesh names {old.keys() ^ new.keys()}")
    errors = {}
    counts = []
    for key, (a, faces) in old.items():
        b, new_faces = new[key]
        if len(a) != len(b) or faces != new_faces:
            counts.append(key)
        errors[key] = max(distance(a, b), distance(b, a))
    return dict(
        meshes=len(old),
        vertices=sum(len(a) for a, _ in old.values()),
        max_world_delta=max(errors.values()),
        topology_count_changes=counts,
        over_tolerance={k: v for k, v in errors.items() if v > 0.0},
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("design", choices=["hall", "court"])
    parser.add_argument("output", type=Path)
    parser.add_argument("--views", nargs="+", choices=VIEWS, default=list(VIEWS))
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    folder = args.output.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "Alchemist.blend"
    if not bpy.data.filepath or Path(bpy.data.filepath).resolve().parent == folder:
        raise ValueError("Supply a packed reference and a separate output directory")
    scene = bpy.context.scene
    camera = scene.camera
    old = bpy.data.collections[alchemist.COLLECTION]
    if args.design == "hall":
        baseline = [capture(old, flag) for flag in (False, True)]
    # Only replace the study collection in memory. All surrounding buildings,
    # textures, lights, the road and the trees come from the same plate.
    for obj in list(old.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(old)
    study = alchemist.build(args.design)
    if args.design == "hall":
        report = {
            key: compare(baseline[i], capture(study, bool(i)))
            for i, key in enumerate(("base", "evaluated"))
        }
        (folder / "comparison.json").write_text(json.dumps(report, indent=2))
        print(report, flush=True)
        if any(r["topology_count_changes"] or r["over_tolerance"] for r in report.values()):
            raise ValueError("Geometry differs from the original study")
    scene.cycles.samples = 4
    scene.cycles.max_bounces = 2
    scene.render.film_transparent = False
    for name in args.views:
        center, offset, w, h, span = VIEWS[name]
        camera.location = Vector(center) + Vector(offset)
        camera.rotation_euler = (
            (-Vector(offset)).to_track_quat("-Z", "Y").to_euler() if name != "plan" else (0, 0, 0)
        )
        camera.data.ortho_scale = span
        scene.render.resolution_x = w
        scene.render.resolution_y = h
        scene.render.filepath = str(folder / f"Road05-{name}.png")
        bpy.context.view_layer.update()
        if name == "quarter":
            bpy.ops.wm.save_as_mainfile(filepath=str(target), copy=True)
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
