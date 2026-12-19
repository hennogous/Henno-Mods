"""Blender-only tangent normal projection for an isolated tile with no UV overlap.

The high mesh is a sampled relief surface in patch units. It is temporary. Never
select the actual building as the target because colour patches are reused.
"""

import json
import sys
from pathlib import Path

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from csc_model.atlas import BORDER, GRID, INNER, NAMES, TILE, Herb


def mesh(name, points, faces):
    data = bpy.data.meshes.new(name)
    data.from_pydata(points, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    data.materials.append(mat)
    return obj


def project(height, amplitude=0.026, samples=181):
    # One unit of patch width. Keep the cage above every displaced vertex.
    if samples < 3 or not 0 < amplitude < 0.1:
        raise ValueError("Check projection resolution and displacement")
    h, w = height.shape
    axis = np.linspace(0, 1, samples)
    coords = [
        (u, v, 0.001 + amplitude * float(height[round((h - 1) * v), round((w - 1) * u)]))
        for v in axis
        for u in axis
    ]
    faces = [
        (i, i + 1, i + samples + 1, i + samples)
        for i in range(samples * (samples - 1))
        if i % samples != samples - 1
    ]
    hi = mesh("Raised master", coords, faces)
    hi.data.polygons.foreach_set("use_smooth", [True] * len(faces))
    low = mesh("Bake receiver", [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [(0, 1, 2, 3)])
    uv = low.data.uv_layers.new(name="Surface")
    for loop in low.data.loops:
        uv.data[loop.index].uv = low.data.vertices[loop.vertex_index].co.xy
    target = bpy.data.images.new("Projected detail", w, h, alpha=False, float_buffer=True)
    target.colorspace_settings.name = "Non-Color"
    nodes = low.active_material.node_tree.nodes
    node = nodes.new("ShaderNodeTexImage")
    node.image = target
    nodes.active = node
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 1
    sc.cycles.device = "CPU"
    hi.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    bpy.ops.object.bake(
        type="NORMAL",
        normal_space="TANGENT",
        use_selected_to_active=True,
        cage_extrusion=amplitude + 0.005,
        max_ray_distance=2 * amplitude + 0.012,
        margin=0,
    )
    raw = np.empty(w * h * 4, dtype=np.float32)
    target.pixels.foreach_get(raw)
    result = raw.reshape(h, w, 4)
    vectors = 2 * result[:, :, :3] - 1
    if (
        not np.all(np.isfinite(vectors))
        or np.min(vectors[:, :, 2]) < 0
        or np.max(np.abs(np.linalg.norm(vectors, axis=2) - 1)) > 0.02
    ):
        raise ValueError("Invalid projection or missed rays")
    if vectors[:, :, :2].std() < 0.015:
        raise ValueError("Empty detail in projection")
    return result, len(faces) * 2


def atlas_patch(out, name, tile):
    def read(channel):
        im = bpy.data.images.load(str(out / (name + "_" + channel + ".png")))
        im.colorspace_settings.name = "Non-Color"
        raw = np.empty(len(im.pixels), dtype="f")
        im.pixels.foreach_get(raw)
        return im, raw.reshape(GRID * TILE, GRID * TILE, 4)

    x, y = tile % GRID * TILE, (GRID - 1 - tile // GRID) * TILE
    _, height = read("H")
    normal, data = read("N")
    target = height[y + BORDER : y + BORDER + INNER, x + BORDER : x + BORDER + INNER, 0]
    detail, tris = project(target)
    data[y : y + TILE, x : x + TILE, :3] = np.pad(
        detail[:, :, :3], ((BORDER, BORDER), (BORDER, BORDER), (0, 0)), mode="edge"
    )
    normal.pixels.foreach_set(data.flatten())
    normal.update()
    normal.save()
    (out / "projection.json").write_text(
        json.dumps(
            dict(
                tile=int(tile),
                high_triangles=tris,
                low_triangles=2,
                normal_z_min=float(detail[:, :, 2].min() * 2 - 1),
                xy_std=float(detail[:, :, :2].std() * 2),
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Run in isolated background Blender")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    atlas_patch(Path(sys.argv[-1]), NAMES["herbalist"], Herb.LEAVES)
