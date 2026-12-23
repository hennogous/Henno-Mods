"""One editable part in local space. No material assignment or placement here."""

from math import radians

from mathutils import Matrix, Vector

from .atlas import GRID, INSET
from .panels import Panels, roof_courses


class Part(Panels):
    def __init__(self):
        super().__init__(GRID, GRID, INSET)

    def quad(self, a, b, c, d, k, **kw):
        self.patch([[a, b], [d, c]], k, **kw)

    def post(
        self, x, y, z, w, d, h, k, top=None, taper=1, bottom=False, twist=0, shift=(0, 0), cap=True
    ):
        if min(w, d, h, taper) <= 0:
            raise ValueError("Post dimensions must be positive")
        R = Matrix.Rotation(radians(twist), 3, "Z")
        a, b = [
            [
                Vector((x + shift[0] * i, y + shift[1] * i, z + h * i))
                + R @ Vector((u * w / 2 * s, v * d / 2 * s, 0))
                for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]
            for i, s in enumerate([1, taper])
        ]
        for i in range(4):
            j = (i + 1) % 4
            self.quad(a[i], a[j], b[j], b[i], k if isinstance(k, int) else k[i])
        if cap:
            self.quad(*b, top if top is not None else (k if isinstance(k, int) else k[0]))
        if bottom:
            self.quad(*a[::-1], k if isinstance(k, int) else k[0])

    def beam(self, a, b, w, t, k, ends=True, scale=1, axis=(0, 1, 0)):
        a = Vector(a)
        b = Vector(b)
        direction = (b - a).normalized()
        if (
            direction.length < 0.5
            or direction.cross(Vector(axis)).length < 1e-6
            or min(w, t, scale) <= 0
        ):
            raise ValueError("Beam needs a nonzero span, a transverse axis and positive section")
        u = Vector(axis)
        u = (u - direction * u.dot(direction)).normalized() * w / 2
        v = direction.cross(u).normalized() * t / 2
        corners = [u + v, -u + v, -u - v, u - v]
        for i, x in enumerate(corners):
            y = corners[(i + 1) % 4]
            self.quad(a + y, b + scale * y, b + scale * x, a + x, k)
        if ends:
            self.quad(*[a + p for p in corners[::-1]], 2 if k == 9 else k)
            self.quad(*[b + p * scale for p in corners], 2 if k == 9 else k)

    def canopy(
        self,
        x,
        y,
        z,
        W,
        R,
        H,
        kick,
        sag,
        hip,
        thick,
        lower=False,
        *,
        reach=None,
        gable_tile=None,
        slope_uv=False,
    ):
        rows = roof_courses(W, R, z, H, kick=kick, sag=sag, inset=hip)
        for side in (-1, 1):
            rr = [[(x + a, y - b * side, c) for a, b, c in row] for row in rows]
            first = len(self.uvs)
            self.patch(rr, 1, flip=side > 0, rect=(0, 0, 1, 0.835 if lower else 1))
            if slope_uv and len(rr) == 3:
                # The eave kick occupies much less than half the roof slope.
                # Use the same course heights on either side of the bend.
                a, b, c = [Vector(row[len(row) // 2]) for row in rr]
                t = (b - a).length / ((b - a).length + (c - b).length)
                v0, v1 = self.uvs[first][1], self.uvs[-1][1]
                for i in range(first + len(rr[0]), first + 2 * len(rr[0])):
                    self.uvs[i] = (self.uvs[i][0], v0 + t * (v1 - v0))

            def drop(p):
                return (p[0], p[1], p[2] - thick)

            low = [[drop(t) for t in row] for row in rr]
            self.patch(low, 2, flip=side < 0)
            self.patch([low[0], rr[0]], 13, flip=side > 0)
            for end in (0, -1):
                self.patch(
                    [[row[end] for row in low], [row[end] for row in rr]],
                    13,
                    flip=(end == 0) ^ (side > 0),
                )
        # Gable ends reach inside the upper surface and close both verges.
        for s in (-1, 1):
            r = rows + [([(a, -b, c) for a, b, c in row]) for row in rows[-2::-1]]
            outline = [
                (x + s * (W / 2 - hip - 2), y + row[0][1] * 0.925, row[0][2] - 0.7) for row in r
            ]
            span = R * 0.78 if reach is None else reach
            self.patch(
                [[(a, y + max(-span, min(span, b - y)), z - 5) for a, b, c in outline], outline],
                (0 if lower else 5) if gable_tile is None else gable_tile,
                flip=s < 0,
            )
        if not lower:
            self.beam(
                (x - W / 2 + hip - 2, y, z + H), (x + W / 2 - hip + 2, y, z + H), 6.2, 3.8, 13
            )


def octagon(x, y, w, d, clip, z):
    if not 0 < clip < min(w, d):
        raise ValueError("Invalid octagon corner cut")
    return [
        (x + u, y + v, z)
        for u, v in [
            (-w + clip, -d),
            (w - clip, -d),
            (w, -d + clip),
            (w, d - clip),
            (w - clip, d),
            (-w + clip, d),
            (-w, d - clip),
            (-w, -d + clip),
        ]
    ]


def roof_strip(g, rows, tile, span):
    """Unfold parallel horizontal courses, preserving distances on each slope.

    The house origin sets the phase across the roof. A surviving fragment
    uses the same eave and course heights, so it crops the intact tile field.
    """
    across = (Vector(rows[0][1]) - Vector(rows[0][0])).normalized()
    if span <= 0 or abs(across.z) > 1e-5 or across.length < .99:
        raise ValueError("Expected a horizontal eave and positive swatch span")
    start = len(g.vertices)
    g.patch(rows, tile)
    left, bottom = g.uvs[start]
    width = g.uvs[start + 1][0] - left
    height = g.uvs[-1][1] - bottom
    rise = 0
    for j, (a, b) in enumerate(rows):
        direction = Vector(b) - Vector(a)
        if direction.normalized().dot(across) < .999999:
            raise ValueError("Roof courses must run parallel")
        if j:
            step = Vector(a) - Vector(rows[j - 1][0])
            rise += step.cross(across).length
        for i, p in enumerate((a, b)):
            u, v = .5 + Vector(p).dot(across) / span, rise / span
            if not (0 <= u <= 1 and 0 <= v <= 1):
                raise ValueError("Roof exceeds allocated UV swatch")
            g.uvs[start + 2 * j + i] = left + u * width, bottom + v * height


def tier(g, levels, tile, *, courses=None, planar=False, face_rects=None, omit=()):
    """Fit roof courses explicitly or project straight wall details at constant width."""
    if planar and courses:
        raise ValueError("Choose planar walls or roof courses")
    if len(levels) < 2 or any(len(level) != 8 for level in levels):
        raise ValueError("Expected octagonal levels")
    if courses and (
        len(levels) != len(courses) or any(not 0 < w <= 1 or not 0 <= v <= 1 for w, v in courses)
    ):
        raise ValueError("Invalid course mapping")
    for i in range(8):
        if i in omit:
            continue
        k = tile[i] if isinstance(tile, list) else tile
        rect = (0, 0, 0.26 if i % 2 else 0.73, 1) if courses else (0, 0, 1, 1)
        if face_rects:
            rect = face_rects.get(i, rect)
        first = len(g.uvs)
        g.patch([[r[i], r[(i + 1) % 8]] for r in levels], k, rect=rect)
        if planar:
            # A full square UV on a trapezoid kinks a painted vertical post
            # at the triangle diagonal. Use one horizontal axis for the face.
            origin = Vector(levels[0][i])
            axis = (Vector(levels[0][(i + 1) % 8]) - origin).normalized()
            offsets = [(Vector(p) - origin).dot(axis) for p in g.vertices[first:]]
            lo, hi = min(offsets), max(offsets)
            if hi - lo < 1e-6:
                raise ValueError("Zero-width wall panel")
            a, b = g.uvs[first][0], g.uvs[first + 1][0]
            for idx, distance in enumerate(offsets, first):
                g.uvs[idx] = (a + (b - a) * (distance - lo) / (hi - lo), g.uvs[idx][1])
        if courses:
            # Follow the width of each course to avoid implausibly narrow rolls at the crown.
            a, b = g.uvs[first][0], g.uvs[first + 1][0]
            for j, (scale, t) in enumerate(courses):
                for edge in (0, 1):
                    idx = first + 2 * j + edge
                    g.uvs[idx] = (
                        (a + b) * 0.5 + (edge - 0.5) * (b - a) * scale,
                        g.uvs[first][1]
                        + (g.uvs[first + 2 * (len(levels) - 1)][1] - g.uvs[first][1]) * t,
                    )
