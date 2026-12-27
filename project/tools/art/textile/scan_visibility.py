"""Measure per-face visibility on the original Gallery 28 masters for compact.py."""
import json
import sys
from pathlib import Path

import numpy as np
from numba import njit


@njit
def draw(p, faces, hits, size):
    """Orthographic depth test with backface culling, in source triangle order."""
    depth_buffer = np.full((size, size), -1e9, np.float32)
    ids = np.full((size, size), -1, np.int32)
    for i in range(len(faces)):
        a, b, c = faces[i]
        x, y, d = p[a]
        u, v, h = p[b]
        s, t, k = p[c]
        det = (u-x)*(t-y) - (s-x)*(v-y)
        if det < 1e-8:
            continue
        for col in range(max(0, int(min(x,u,s))), min(size, int(max(x,u,s))+1)):
            for row in range(max(0, int(min(y,v,t))), min(size, int(max(y,v,t))+1)):
                beta = ((col-x)*(t-y) - (row-y)*(s-x)) / det
                gamma = ((row-y)*(u-x) - (col-x)*(v-y)) / det
                if beta >= 0 and gamma >= 0 and beta + gamma <= 1:
                    depth = d + beta*(h-d) + gamma*(k-d)
                    if depth > depth_buffer[col, row]:
                        depth_buffer[col, row] = depth
                        ids[col, row] = i
    for i in ids.flat:
        if i >= 0:
            hits[i] += 1


def scan(vertices, faces):
    hits = np.zeros(len(faces), int)
    v = vertices - (vertices.max(0) + vertices.min(0)) / 2
    size = 740
    for elevation in [0, .5, 3, 7, 12, 18, 24, 30, 35, 40, 45, 50, 55, 60, 67, 75, 82, 89, 90]:
        s, c = np.sin(np.radians(elevation)), np.cos(np.radians(elevation))
        for azimuth in range(0, 360, 6 if elevation < 89 else 36):
            a, b = np.cos(np.radians(azimuth)), np.sin(np.radians(azimuth))
            p = v @ np.array([[-b,a,0], [-a*s,-b*s,c], [a*c,b*c,s]]).T
            p[:, :2] = p[:, :2] * (size-8) / np.linalg.norm(np.ptp(v, axis=0)) + size/2
            draw(p, faces, hits, size)
    return hits


def main(source, out):
    out.mkdir(parents=True, exist_ok=True)
    models = json.loads((source / "models.json").read_text())
    for i, model in enumerate(models):
        mesh = model["meshes"][0]
        vertices = np.array(mesh["vertices"])[:, :3]
        faces = np.array(mesh["triangles"])[:, :3]
        hits = scan(vertices, faces)
        np.save(out / f"hits{i}.npy", hits)
        print(model["asset_id"], len(faces), "faces,", sum(hits == 0), "unseen", flush=True)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))

