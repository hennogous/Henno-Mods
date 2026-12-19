"""Inspect a render_ae_asset.py snapshot without changing the saved AST or icon camera.

Run Blender in background with its runtime-texture snapshot open, then pass
-P review_ae_layout.py -- --output FRESH_DIR [--turn 40 --elevation 35].
The saved review scene contains named cameras and packed maps. Angles are
degrees. A turn of zero looks north from the negative Y axis.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def main(args):
    scene = bpy.context.scene
    objects = [obj for obj in scene.objects if obj.get("render_snapshot_only")]
    if not objects or not scene.get("placement_authority"):
        raise ValueError("Open the reconstructed AST snapshot first")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    points = [obj.matrix_world @ vertex.co for obj in objects for vertex in obj.data.vertices]
    center = Vector([(min(axis) + max(axis)) / 2 for axis in zip(*points)])
    span = 2.12 * max((p - center).length for p in points)
    scene.render.use_compositing = False
    scene.render.image_settings.media_type = "IMAGE"
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_depth = "8"
    scene.render.resolution_x = scene.render.resolution_y = args.size
    scene.cycles.samples = args.samples
    scene.render.film_transparent = True
    views = [("approach", args.turn, args.elevation), ("overhead", 0, 90),
             ("reverse", args.turn + 180, args.elevation)]
    cameras = {}
    for label, turn, elevation in views:
        yaw, pitch = map(math.radians, [turn, elevation])
        axis = Vector((math.sin(yaw) * math.cos(pitch),
                       -math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
        cam = bpy.data.objects.new(label, bpy.data.cameras.new(label))
        scene.collection.objects.link(cam)
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = span
        cam.data.clip_end = max(1000, 5 * span)
        cam.location = center + axis * (3 * span)
        cam.rotation_euler = (-axis).to_track_quat('-Z', 'Y').to_euler()
        if elevation == 90:
            cam.rotation_euler = (0, 0, 0)
        cameras[label] = cam
    scene.camera = cameras["approach"]
    scene.render.filepath = "//approach.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "layout.blend"))
    for label, cam in cameras.items():
        scene.camera = cam
        scene.render.filepath = str(out / (label + ".png"))
        bpy.ops.render.render(write_still=True)
    (out / "layout.json").write_text(json.dumps({
        "views": views, "center": list(center), "span": span,
        "objects": {obj.name: obj["ae_semantic_path"] for obj in objects},
    }, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--turn", type=float, default=13)
    parser.add_argument("--elevation", type=float, default=36)
    parser.add_argument("--size", type=int, default=860)
    parser.add_argument("--samples", type=int, default=8)
    main(parser.parse_args(sys.argv[sys.argv.index("--") + 1:]))
