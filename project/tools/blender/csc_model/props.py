"""Small working parts drawn on an existing Part. Dimensions are local."""

import math
from math import cos, pi, radians, sin

from mathutils import Matrix, Vector

from .atlas import GRID, Tile


def wheel(g, x, y, z, r, tile=Tile.WHEEL, *, sides=12):
    if sides not in (8, 12):
        raise ValueError("Unsupported wheel grid")
    n = sides

    def circle(off):
        return [
            (x + r * cos(a * 2 * pi / n + pi / n), y + off, z + r * sin(a * 2 * pi / n + pi / n))
            for a in range(n + 1)
        ]

    g.patch([circle(-2.2), circle(2.2)], 2, flip=True)
    # Each cap shares the rim's angles. Smaller wheels use a 3x3 grid.
    for off in (-2.2, 2.2):
        rows = []
        last = n // 4
        for j in range(last + 1):
            row = []
            for i in range(last + 1):
                a, b = i / (last / 2) - 1, j / (last / 2) - 1
                t = math.atan2(b, a)
                if sides == 8 and (a or b):
                    u, v = cos(t + pi / 8), sin(t + pi / 8)
                elif i in (0, last) or j in (0, last):
                    t = round((t - pi / 12) / (pi / 6)) * pi / 6 + pi / 12
                    u, v = cos(t), sin(t)
                else:
                    u, v = a, b
                row.append((x + r * u, y + off, z + r * v))
            rows.append(row)
        first = len(g.uvs)
        g.patch(rows, tile, flip=off > 0)
        for j, (xx, _, zz) in enumerate(g.vertices[first:], first):
            g.uvs[j] = (
                (tile % GRID + 0.5 + 0.462 * (xx - x) / r) / GRID,
                (GRID - 0.5 - tile // GRID + 0.462 * (zz - z) / r) / GRID,
            )


def cut(g, x, y, z, w, d, h, k=6, angle=0):
    # The top arris is broad enough to catch the light even on a small load.
    rot = Matrix.Rotation(radians(angle), 3, "Z")
    rows = [
        [
            Vector((x, y, z + level)) + rot @ Vector((u * (w * 0.5 - m), v * (d * 0.5 - m), 0))
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]
        for level, m in [(0, 0), (0.82 * h, 0), (h, min(w, d, h) * 0.15)]
    ]
    for i in range(4):
        g.patch([[row[i], row[(i + 1) % 4]] for row in rows], k)
    g.quad(*rows[-1], 6)
    g.quad(*rows[0][::-1], 7)


def splitstone(g, x, y, z, w, d, h):
    # Broken corners give a different silhouette from the plank-wrapped stock.
    a, b = w / 2, d / 2
    ring = [
        (-a + 2, -b),
        (a - 3.8, -b),
        (a, -b + 3),
        (a, b - 1.6),
        (a - 2, b),
        (-a + 2.7, b),
        (-a, b - 2),
        (-a, -b + 2.2),
    ]
    rings = [
        [(x + u, y + v, z) for u, v in ring],
        [
            (x + u, y + v, z + h * (0.68, 0.87, 0.61, 0.8, 0.82, 0.69, 0.72, 0.75)[i])
            for i, (u, v) in enumerate(ring)
        ],
        [(x + u * 0.88, y + v * 0.72, z + h) for u, v in ring],
    ]
    for i in range(8):
        j = (i + 1) % 8
        g.quad(rings[0][i], rings[0][j], rings[1][j], rings[1][i], 7)
        g.quad(rings[1][i], rings[1][j], rings[2][j], rings[2][i], 6)
    for i in [0, 2]:
        r = rings[i]
        ctr = (x, y, r[0][2])
        g.patch(
            [[r[0], r[1], r[2]], [r[7], ctr, r[3]], [r[6], r[5], r[4]]], 6 if i else 7, flip=i == 0
        )
