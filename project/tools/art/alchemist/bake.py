"""Blender background bake. Shell and staging timber do not shadow the intact house."""

import sys
import json
import math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

out = Path(sys.argv[-1])
size = 1024
ao = np.full((size, size), np.nan, dtype=np.float32)
rays = []
for i in range(32):
    z = (i + 0.5) / 32
    r = math.sqrt(1 - z * z)
    rays.append(Vector((r * math.cos(2.4 * i), r * math.sin(2.4 * i), z)))
for model in json.loads((out / "models.json").read_text()):
    for mesh in model["meshes"]:
        vertices = np.array(mesh["vertices"])
        faces = np.array(mesh["triangles"])[:, :3]
        tree = BVHTree.FromPolygons(vertices[:, :3].tolist(), faces.tolist(), all_triangles=True)
        for tri in faces:
            val = vertices[tri]
            uv = (val[:, 14:16] * 2 - [0, 1]) * size - 0.5
            x, y = np.ceil(uv.min(0)).astype(int)
            u, v = np.floor(uv.max(0)).astype(int)
            yy, xx = np.mgrid[y : v + 1, x : u + 1]
            xy = np.column_stack([xx.ravel(), yy.ravel()])
            w = (xy - uv[0]) @ np.linalg.inv(uv[1:] - uv[0])
            w = np.column_stack([1 - w.sum(1), w])
            active = w.min(1) >= -1.0e-6
            normal = Vector(np.cross(val[1, :3] - val[0, :3], val[2, :3] - val[0, :3])).normalized()
            directions = [d if normal.dot(d) > 0 else -d for d in rays]
            for (i, j), q in zip(xy[active], w[active] @ val[:, :3]):
                p = Vector(q) + normal * 0.081
                occ = 0
                for d in directions:
                    distance = tree.ray_cast(p, d, 28)[3]
                    if distance is not None:
                        occ += 1 - distance / 28
                ao[j, i] = np.clip(
                    0.995 - 0.78 * occ / 32 - 0.26 * np.clip((3 - p.z) / 33, 0, 1), 0.18, 1
                )
        print(mesh["name"], np.isfinite(ao).sum(), flush=True)
np.save(out / "bake.npy", ao)
