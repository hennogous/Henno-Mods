"""Surface charts in the approved blockout frame. V runs down the CN6 sheet."""

from math import sin, cos, pi, radians
import numpy as np

A = "CSC_APOTHECARIES_Alchemist"
PAINT = A + "_Paint"
ORIGIN = np.array([139.0, 80.0, 0.0])


def rot(deg):
    a = radians(deg)
    return np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1.0]])


BASE = ORIGIN + 0.70 * rot(-9) @ np.array([12, 5, 0])

# Pixel boxes within the 128-square Alchemist cell of CSC_Quarter_Windows_E.
FIRE_BOX = (8, 72, 56, 120)
# Pixel box, wall width, top (all start at z=59), opening centres, paint
# mask, opening width, base and height. Both the paint and UV3 use this frame.
ROOMS = {
    "gable": ((4, 4, 84, 36), 60, 86, (0,), "window", 20, 63, 19),
    "side": ((4, 41, 85, 68), 81, 86, (-20, 15), "window", 19, 63, 19),
    "return": ((62, 85, 124, 109), 81, 86, (-26,), "window", 19, 63, 19),
    "tower": ((90, 4, 124, 70), 22, 103, (0,), "arch", 17, 64, 31),
}


def world(p):
    return BASE + 0.70 * rot(-29) @ np.array(p)


def unit(v):
    return v / np.linalg.norm(v)


# Rectangles in the bottom-left cell, before the edge padding.
RECT = dict(
    roof=(0, 0, 256, 128),
    lime=(256, 0, 384, 128),
    stone=(384, 0, 512, 128),
    wood=(0, 128, 128, 256),
    trim=(128, 128, 256, 256),
    brick=(256, 128, 384, 256),
    window=(384, 128, 448, 192),
    arch=(448, 128, 512, 216),
    door=(384, 192, 448, 256),
    vent=(448, 216, 512, 256),
    leather=(0, 256, 128, 384),
    brass=(128, 256, 256, 320),
    iron=(128, 320, 256, 384),
    copper=(256, 256, 384, 384),
    fire=(384, 256, 448, 320),
    char=(448, 256, 512, 320),
    board=(384, 320, 512, 384),
    aqua=(0, 384, 96, 512),
    amber=(96, 384, 192, 512),
    violet=(192, 384, 288, 512),
    blocks=(288, 384, 416, 512),
    leaf=(416, 384, 512, 448),
    mineral=(416, 448, 512, 512),
)


class Surface:
    def __init__(self, name, local=False):
        self.name = name
        self.local = local
        self.charts = []
        self.pose()

    def pose(self, x=0, y=0, z=0, angle=0):
        self.o = np.array([x, y, z])
        self.r = rot(angle)

    def point(self, p):
        p = self.o + self.r @ p
        return p if self.local else world(p)

    def room_light(self, first, room):
        """One continuous projection across glass, reveals, sill and wall."""
        (left, top, right, bottom), span, high, *_ = ROOMS[room]
        origin = self.point([0, 0, 59])
        axes = np.array([self.point(p) - origin for p in ([span, 0, 59], [0, 0, high])])
        for chart in self.charts[first:]:
            # Leave ground-floor supports and lower windows on the dark reserve.
            if chart["xyz"][:, 2].max() < origin[2] - 1e-6:
                continue
            xz = (chart["xyz"] - origin) @ axes.T / (axes * axes).sum(axis=1)
            # The gable corner posts extend above and below the room.
            if room == "gable" and np.min(abs(xz[:, 0])) > 0.4:
                continue
            unit_uv = [0.5, 1] + xz * [1, -1]
            assert unit_uv.min() >= -1e-6 and unit_uv.max() <= 1.000001, room
            chart["room_uv"] = [256 + left, top] + unit_uv * [right - left, bottom - top]

    def chart(self, points, tri, uv, key, *, light=False, dim=None):
        xyz = np.array([self.point(p) for p in points])
        tri = np.array(tri)
        uv = np.array(uv, dtype=float)
        if dim is None:
            dim = [np.linalg.norm(xyz[1] - xyz[0]), np.linalg.norm(xyz[-1] - xyz[0])]
        self.charts.append(dict(xyz=xyz, tri=tri, uv=uv, key=key, light=light, dim=np.array(dim)))

    def face(self, points, key, *, light=False, uv=None):
        p = np.array(points, dtype=float)
        d = np.linalg.norm(p[1] - p[0])
        h = np.linalg.norm(np.cross(p[-1] - p[0], p[1] - p[0])) / d
        if uv is None:
            uv = [(0, 1), (1, 1), (1, 0), (0, 0)][: len(p)]
            if key == "wood" and h > d:
                uv = [(1 - v, u) for u, v in uv]
        if key == "roof":
            # Project on the true slope, including each trapezoid on the tower.
            u = unit(p[1] - p[0])
            v = unit(np.cross(np.cross(u, p[-1] - p[0]), u))
            uv = 0.5 + (p - p.mean(axis=0)) @ np.array([u, -v]).T * 0.70 / np.array([124, 60])
        self.chart(
            p, [(0, i, i + 1) for i in range(1, len(p) - 1)], uv, key, light=light, dim=[d, h]
        )

    def panel(self, x, y, z, w, h, key, *, light=False):
        self.face(
            [(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y, z + h), (x - w / 2, y, z + h)],
            key,
            light=light,
        )

    def beam(self, p, q, width, depth, key="wood", axis=(0, 1, 0), ends=True, *, buried_start=False):
        p, q = map(np.array, (p, q))
        t = unit(q - p)
        u = unit(np.cross(t, axis))
        v = np.cross(t, u)
        corners = [
            u * i * width / 2 + v * j * depth / 2 for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ]
        self.strip([p + c for c in corners], [q + c for c in corners], key, grain=True)
        if ends and not buried_start:
            self.face([p + x for x in corners[::-1]], key)
        if ends:
            self.face([q + x for x in corners], key)

    def strip(self, low, high, key, *, grain=False, closed=True):
        # A continuous UV island around thin timbers and belts. Keep one seam
        # at the back, and centre the front face on the original swatch.
        if closed:
            low = low + low[:1]
            high = high + high[:1]
        width = np.r_[0, np.cumsum(np.linalg.norm(np.diff(low, axis=0), axis=1))]
        height = np.linalg.norm(np.subtract(high[0], low[0]))
        uv = [(t, v) for v in (1, 0) for t in width / width[-1]]
        if grain:
            uv = [(1 - v, u) for u, v in uv]
        n = len(low)
        tris = []
        for i in range(n - 1):
            tris.extend([(i, i + 1, i + 1 + n), (i, i + n + 1, i + n)])
        self.chart(
            low + high, tris, uv, key, dim=[height, width[-1]] if grain else [width[-1], height]
        )

    def box(self, x, y, z, w, d, h, key, *, sides=(0, 1, 2, 3), top=True):
        r = [(x + i * w / 2, y + j * d / 2) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
        small = min(w, d, h) <= 6
        if small and (w > 3 * d or d > 3 * w) and h < min(w, d) * 2 and len(sides) >= 3:
            # Long rails: continuous front / top / back. Both end grain
            # faces remain independent. No underside on these open boxes.
            i = 0 if w > d else 1
            a, b, c, e = [r[(i + k) % 4] for k in range(4)]
            low = [(*a, z), (*a, z + h), (*e, z + h), (*e, z)]
            high = [(*b, z), (*b, z + h), (*c, z + h), (*c, z)]
            self.strip(high, low, key, grain=key == "wood", closed=False)
            for k, face in [(3, low), (1, high[::-1])]:
                if (i + k) % 4 in sides:
                    self.face(face, key)
            return
        if small and h > max(w, d) and sides == (0, 1, 2, 3):
            r = r[3:] + r[:3]
            self.strip([(*a, z) for a in r], [(*a, z + h) for a in r], key, grain=key == "wood")
        else:
            for i in sides:
                a, b = r[i], r[(i + 1) % 4]
                self.face([(*a, z), (*b, z), (*b, z + h), (*a, z + h)], key)
        if top:
            self.face([(*p, z + h) for p in r], key)

    def sweep(self, loops, key, cap=False):
        n = len(loops[0])
        pts = []
        uv = []
        tris = []
        lengths = np.cumsum(
            [0] + [np.linalg.norm(np.subtract(b[0], a[0])) for a, b in zip(loops, loops[1:])]
        )
        for j, row in enumerate(loops):
            for i, p in enumerate(row + row[:1]):
                k = len(pts)
                pts.append(p)
                uv.append((i / n, 1 - lengths[j] / lengths[-1]))
                if i and j:
                    tris.extend([(k - n - 2, k - n - 1, k), (k - n - 2, k, k - 1)])
        width = max(np.linalg.norm(np.subtract(loop[0], loop[1])) for loop in loops) * n
        self.chart(pts, tris, uv, key, dim=[width, lengths[-1]])
        if cap:
            row = loops[-1]
            centre = np.mean(row, axis=0)
            uv = [(0.5, 0.5)] + [
                (0.5 + 0.49 * cos(2 * pi * (i + 0.5) / n), 0.5 - 0.49 * sin(2 * pi * (i + 0.5) / n))
                for i in range(n)
            ]
            self.chart(
                [centre] + row,
                [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)],
                uv,
                key,
                dim=[width / pi] * 2,
            )

    def disk(self, x, y, z, r, key, n):
        angles = [2 * pi * (i + 0.5) / n for i in range(n)]
        self.face(
            [(x + r * cos(a), y + r * sin(a), z) for a in angles],
            key,
            uv=[(0.5 + 0.5 * cos(a), 0.5 - 0.5 * sin(a)) for a in angles],
        )

    def turn(self, x, y, profile, key, n=8, cap=True):
        loops = [
            [
                (x + r * cos(a), y + r * sin(a), z)
                for a in [2 * pi * (i + 0.5) / n for i in range(n)]
            ]
            for z, r in profile
        ]
        self.sweep(loops, key, cap)

    def pipe(self, path, r, key="copper", n=4):
        pts = np.array(path, dtype=float)
        loops = []
        u = None
        for i, p in enumerate(pts):
            t = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
            # Transport the section along the bend, including changes in depth.
            u = unit(np.cross(t, [0, 1, 0])) if u is None else unit(u - t * np.dot(t, u))
            v = np.cross(t, u)
            loops.append(
                [p + r * (cos(2 * pi * j / n) * u + sin(2 * pi * j / n) * v) for j in range(n)]
            )
        self.sweep(loops, key)
