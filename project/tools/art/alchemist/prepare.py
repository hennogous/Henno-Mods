"""Allocate the shared AO cell and emit the three native UV streams."""

from pathlib import Path
import sys
import json
from building import create
import numpy as np
from surfaces import A, FIRE_BOX, RECT, unit


def layout(charts):
    for c in charts:
        uv = c["uv"]
        if c["key"] == "wood" and len(uv) == 4 and uv[0, 0] == uv[1, 0]:
            uv = np.stack([uv[:, 1], 1 - uv[:, 0]], 1)
        if len(uv) > 10 and np.allclose(uv[0], (0, 1)):
            uv = uv.copy()
            y = np.unique(uv[:, 1])
            uv[:, 1] = np.searchsorted(y, uv[:, 1]) / (len(y) - 1)
        c["map"] = (uv - uv.min(0)) / np.ptp(uv, axis=0)
        a, b, d = c["map"][c["tri"]].transpose(1, 0, 2)
        c["minimum"] = 1.3 / min(abs(np.linalg.det(np.stack([b - a, d - a], 1))))

    def pack(k):
        rows = []
        for c in charts:
            size = np.maximum(c["dim"] * k, 2)
            size = np.ceil(size * max(1, np.sqrt(c["minimum"] / np.prod(size))))
            c["size"] = size
        for c in sorted(charts, key=lambda x: -max(x["size"])):
            u, v = sorted(c["size"])
            for row in rows:
                if row[0] + u + 4 <= 512:
                    break
            else:
                y = rows[-1][2] if rows else 0
                row = [0, y, y + v + 4]
                rows.append(row)
            uv = c["map"] * c["size"]
            if c["size"][0] > c["size"][1]:
                uv = uv[:, ::-1]
            c["ao"] = (uv + np.array(row[:2]) + [2, 514]) / 1024
            row[0] += u + 4
        return rows[-1][-1] <= 512

    a, b = 0.05, 3
    for _ in range(16):
        k = (a + b) / 2
        if pack(k):
            a = k
        else:
            b = k
    assert pack(a)
    print("AO texels/unit", a)


def mesh(s):
    vertices = []
    triangles = []
    for c in s.charts:
        p, tri, uv, key = [c[k] for k in ("xyz", "tri", "uv", "key")]
        x, y, u, v = RECT[key]
        tex = (uv * [u - x - 8, v - y - 8] + [x + 4, y + 516]) / 1024
        assert uv.min() >= -0.001 and uv.max() <= 1.001, (key, uv)
        em = uv * 0.002 + [0.01, 0.988]
        if "room_uv" in c:
            em = c["room_uv"] / 512
        elif c["light"]:
            assert key == "fire"
            left, top, right, bottom = FIRE_BOX
            em = (uv * [right - left, bottom - top] + [256 + left, top]) / 512
        n = np.zeros_like(p, dtype=float)
        t = n.copy()
        for i, j, k in tri:
            d = np.array([p[j] - p[i], p[k] - p[i]])
            a = np.array([tex[j] - tex[i], tex[k] - tex[i]])
            # Angle weighting keeps thin strips evenly shaded at each corner.
            edges = p[[j, k, i]] - p[[i, j, k]]
            edges /= np.linalg.norm(edges, axis=1)[:, None]
            angle = np.arccos(np.clip((-edges * np.roll(edges, 1, axis=0)).sum(1), -1, 1))
            n[[i, j, k]] += angle[:, None] * unit(np.cross(*d))
            t[[i, j, k]] += angle[:, None] * unit(np.linalg.solve(a, d)[0])
            triangles.append([int(r) + len(vertices) for r in (i, j, k)] + [0])
        for i, j in enumerate(p):
            z = unit(n[i])
            b = unit(np.cross(z, t[i]))
            vertices.append(
                np.concatenate([j, z, np.cross(b, z), b, tex[i], c["ao"][i], em[i]]).tolist()
            )
    print(s.name, len(vertices), len(triangles))
    return dict(
        name=s.name, materials=[dict(name="Surface")], vertices=vertices, triangles=triangles
    )


def main(out):
    parts = create()
    layout([c for s in parts.values() for c in s.charts])
    meshes = {k: mesh(s) for k, s in parts.items()}
    models = []
    for name, names in [(A, [A + "_Mesh"]), (A + "_CON+PIL", [A + "_Shell"])] + [
        (k, [k]) for k in list(parts)[2:]
    ]:
        models.append(dict(asset_id=name, kind="model", meshes=[meshes[n] for n in names]))
    (out / "models.json").write_text(json.dumps(models))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
