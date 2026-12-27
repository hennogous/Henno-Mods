"""Enlightenment distillation house. Build the standing and damaged states together."""

from math import cos, sin, pi
import numpy as np
from surfaces import A, Surface


CHIMNEY = (13, -15, 157)
# Table geometry is local to the flask-and-mortar assembly. Centre the
# 34-unit board on the outer tower wall beyond the stair approach.
BENCH_CENTRE = (106, 28, 0)
BENCH_YAW = 49


# Keep the inner returns on both projecting piers. The two
# outer faces meet the side plaster at the corner of the wing.
def post(s, centre, half, front, back, bottom, top, material):
    # The stone pier projects beyond the 29.5-unit half-width of the wall.
    # Return its outer edge to the plaster so there is no slit from behind.
    shoulder = 29.5 if material == "stone" else 30
    path = [
        (max(centre - half, -shoulder), back),
        (centre - half, front),
        (centre + half, front),
        (min(centre + half, shoulder), back),
    ]
    s.strip(
        [(*p, bottom) for p in path],
        [(*p, top) for p in path],
        material,
        closed=False,
        grain=material == "wood",
    )


def wing(s, shell):
    # Three continuous exterior courses. Drop foundations to world -30.
    for x, y, w, d in [(-37.5, -1.5, 59, 81), (6.5, 13, 81, 52)]:
        sides = (0, 1, 2, 3) if x < 0 else (0, 2)
        if x < 0:
            # One continuous foundation strip below grade.
            rect = [
                (x + i * (w + 5) / 2, y + j * (d + 5) / 2)
                for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            ]
            s.strip([(*p, -43) for p in rect], [(*p, 0) for p in rect], "blocks")
        else:
            s.box(x, y, -43, w + 5, d + 5, 43, "blocks", top=False, sides=sides)
        s.box(x, y, 0, w + 5, d + 5, 15, "stone", sides=sides)
        s.box(x, y, 15, w, d, 40, "lime", top=False, sides=sides)
        s.box(x, y, 54, w + 5, d + 5, 5, "wood", sides=sides)
        s.box(x, y, 86, w + 4, d + 4, 5, "wood", top=False, sides=sides)
    # The front mahogany frame survives even when the panes are missing.
    for angle in [0, 180]:
        s.pose(-37.5, -1.5, angle=angle)
        first = len(s.charts)
        for side in (-1, 1):
            s.panel(side * 20.5, -41, 59, 18, 27, "lime")

            if shell:
                s.box(side * 11, -42, 60, 3, 5, 26, "wood", top=False)
            else:
                # The pane and plaster hide the back of each intact jamb.
                post(s, side * 11, 1.5, -44.5, -40.5, 60, 86, "wood")
            post(s, side * 28, 2, -43.5, -40.5, 58, 88, "wood")
            post(s, side * 28, 3, -44, -40.5, 4, 54, "stone")
        s.panel(0, -41, 59, 23, 4, "lime")
        s.panel(0, -41, 82, 23, 4, "lime")
        s.box(0, -42, 61, 26, 6, 3, "wood")
        s.box(0, -42, 81, 26, 5, 3, "wood", top=False)
        if not shell:
            s.panel(0, -42, 63, 20, 19, "window")
            s.room_light(first, "gable")
        s.face(
            [(-29.5, -40.5, 90), (29.5, -40.5, 90), (0, -40.5, 126)],
            "lime",
            uv=[(0, 1), (1, 1), (0.5, 0)],
        )
        s.panel(0, -43, 90, 4, 35, "wood")
        for side in (-1, 1):
            s.face(
                [
                    (side * 21 - 2, -43.2, 90),
                    (side * 21 + 2, -43.2, 90),
                    (side * 2 + 2, -43.2, 109),
                    (side * 2 - 2, -43.2, 109),
                ],
                "wood",
            )
    for a in [-90, 90]:
        s.pose(-37.5, -1.5, angle=a)
        first = len(s.charts)
        s.panel(0, -30, 59, 81, 4, "lime")
        s.panel(0, -30, 82, 81, 4, "lime")
        left = -40.5
        for x in [-20, 15] if a == -90 else [-26]:
            s.panel((left + x - 9.5) / 2, -30, 63, x - 9.5 - left, 19, "lime")
            left = x + 9.5
        s.panel((left + 40.5) / 2, -30, 63, 40.5 - left, 19, "lime")
        for x in [-20, 15] if a == -90 else [-26]:
            if not shell:
                s.panel(x, -30, 63, 19, 19, "window")
            s.panel(x, -33, 61, 22, 2, "wood")
            s.box(x, -31, 61, 22, 4, 2, "wood", sides=())
            if a == -90:
                s.panel(x, -30.2, 22, 18, 23, "window")
        if not shell:
            s.room_light(first, "side" if a == -90 else "return")
    s.pose()
    s.panel(16, -13.5, 59, 49, 27, "lime")
    # The rear wall faces north. The shell gets its inward copy in create().
    s.pose(13, 39.6, angle=180)
    s.panel(0, 0, 59, 64, 27, "lime")
    s.pose()
    s.panel(34, -16, 58, 4, 31, "wood")
    # A partial roof over the back half exposes the supported rafters.
    for cx, cy, a, w, d, h in [
        (-37.5, -1.5, 0, 29.5, 46.5, 126),
        (6.5, 13, 90, 26, 39.5, 117),
    ]:
        s.pose(cx, cy, angle=a)
        for side in (-1, 1):
            start = -d if not shell else (-d * 0.16 if side == -1 else d * 0.38)
            path = [(side * (w + 8), 87), (side * (w - 6), 96), (0, h)]
            lo, hi = (start, d) if side == 1 else (d, start)
            for (x, z), (u, v) in zip(path, path[1:]):
                s.face([(x, lo, z), (x, hi, z), (u, hi, v), (u, lo, v)], "roof")
                if not shell:
                    for y in (-d, d) if a == 0 else (d,):
                        s.beam((x, y, z - 1), (u, y, v - 1), 5, 4, "trim", ends=False)
            s.box(side * (w + 8), (start + d) / 2, 84, 4, d - start, 5, "trim")
            if shell:
                # Turn the exposed lining down the pitch in a single strip.
                s.strip(
                    [(x, lo, z - 1) for x, z in path],
                    [(x, hi, z - 1) for x, z in path],
                    "wood",
                    closed=False,
                )
                for y in (-d + 7, 0, d - 7):
                    s.beam((side * (w + 5), y, 86), (0, y, h - 2), 4, 4, ends=False)
        s.box(0, 0, h - 2, 7, d * 2 + 3, 6, "trim" if not shell else "wood")
        if shell:
            # Carry the broken ceiling across the top of the perimeter rail.
            # Separate the two overlapping deck planes at the elbow.
            half, end = w + 2, d - 4
            z = 89.08 if a else 89.16
            s.box(0, 0, z, 2 * half, 2 * end, 2, "board", sides=())
            # The missing panes expose the ceiling from inside the room.
            s.face(
                [(-half, -end, z), (-half, end, z), (half, end, z), (half, -end, z)],
                "board",
            )
            for y in (-d + 7, 0, d - 7):
                s.box(0, y, 89, 5, 5, h - 91, "wood", top=False)
    s.pose()


def ring(radius, z):
    return [
        np.array([radius * cos(a) / cos(pi / 8), radius * sin(a) / cos(pi / 8), z])
        for a in [(i + 0.5) * pi / 4 for i in range(8)]
    ]


def tower(s, shell):
    s.pose(58, 13)
    # The level belt meets the transverse wing. Omit only the concealed west wall.
    for bottom, top, r, key in [
        (-43, 0, 30, "blocks"),
        # Bring the tower sill just above the intersecting wing footing.
        (0, 15.5, 30, "stone"),
        (15.5, 54, 26.4, "lime"),
        (54, 59, 29, "wood"),
        (59, 103, 26.4, "lime"),
        (103, 107, 29, "wood"),
        (107, 116, 26, "vent"),
        (116, 121, 34, "trim"),
    ]:
        low, high = ring(r, bottom), ring(r, top)
        if shell and top == 121:
            # Turn the projecting fascia under the eaves as one strip.
            s.sweep([ring(26, bottom), low, high], key)
        elif top != 103:
            order = (
                [4, 5, 6, 7, 0, 1, 2, 3] if top < 103 else [4, 5, 6, 7, 0, 1, 2, 3, 4]
            )
            s.strip(
                [low[i] for i in order], [high[i] for i in order], key, closed=False
            )
        else:
            for i in (2, 4):
                s.face([low[i], low[i + 1], high[i + 1], high[i]], key)
        if top in (15.5, 59) or (not shell and top in (107, 121)):
            s.face(
                high,
                key,
                uv=[
                    (
                        0.5 + 0.5 * cos((i + 0.5) * pi / 4),
                        0.5 - 0.5 * sin((i + 0.5) * pi / 4),
                    )
                    for i in range(8)
                ],
            )
    for i in range(5):
        s.pose(58, 13, angle=i * 45)
        first = len(s.charts)
        # The arch paint includes the stone surround. Only the sill projects.
        # Keep the hole through the upper wall when the glazing is gone.
        for side in (-1, 1):
            s.panel(side * 9.71, -26.4, 59, 2.44, 44, "stone")
            if shell:
                # The broken pane exposes the backs of both stone jambs.
                jamb = s.charts[-1]
                s.charts.append(dict(jamb, tri=jamb["tri"][:, ::-1]))
        s.panel(0, -26.4, 59, 17, 5, "lime")
        s.panel(0, -26.4, 95, 17, 8, "lime")
        if not shell:
            s.panel(0, -26.4, 64, 17, 31, "arch")
        s.panel(0, -31, 62, 18, 3, "stone")
        s.box(0, -28.5, 62, 18, 5, 3, "stone", sides=())
        if not shell:
            s.room_light(first, "tower")
    # Move the whole entrance to the face between the front and right windows.
    s.pose(58, 13, angle=45)
    s.box(0, -28, 14, 22, 4, 33, "stone", sides=(1, 3))
    s.panel(0, -30.1, 6, 22, 41, "door")
    for j in range(3):
        s.box(0, -42 + j * 5, -26, 34 - j * 2, 6, 28 + 2 * j, "stone", sides=(0, 1, 3))
        # Keep a single broad course per tread and size the risers to it.
        for face in s.charts[-4:]:
            uv = face["uv"]
            width, height = face["dim"]
            uv[:, 0] = 0.5 + (uv[:, 0] - 0.5) * width / 48
            uv[:, 1] = 0.17 + uv[:, 1] * height / 48
    s.pose(58, 13)
    if shell:
        # Keep the eaves bearing on the walls. The exposed curb looks down
        # through both former ceiling caps into the upper laboratory.
        # Close only the exposed shoulder of the belt, leaving the room open.
        s.strip(ring(29, 107), ring(26, 107), "wood")
        # A continuous timber lining turns under the lintel above the
        # broken windows. The overhanging fascia has its own flat soffit.
        s.sweep([ring(34, 121), ring(26, 121), ring(26, 103), ring(29, 103)], "wood")
        s.beam((-23, 15, 118), (23, 15, 118), 4, 5, "wood", axis=(0, 0, 1), ends=False)
        # One joist has failed between bearings. Cap only the exposed breaks.
        for x, end, drop in [(-27, -10, 4), (27, 16, 1)]:
            s.beam(
                (x, -7, 119),
                (end, -7, 119 - drop),
                5,
                4,
                "wood",
                axis=(0, 0, 1),
                buried_start=True,
            )
    for i in range(8):
        j = (i + 1) % 8
        path = [(121, 34), (130, 24), (145, 15), (164, 7)]
        if shell and i in (0, 5, 6, 7):
            s.beam(
                ring(31, 119)[i],
                ring(13, 144)[i],
                3,
                3,
                axis=(1, 0, 0),
                buried_start=True,
            )
            continue
        for (z, r), (v, t) in zip(path, path[1:]):
            low, high = ring(r, z), ring(t, v)
            s.face([low[i], low[j], high[j], high[i]], "roof")
        if shell:
            # One inward-facing lining per intact roof facet, continuous
            # over the changes of pitch. Keep the painted tile faces split.
            s.strip(
                [ring(r, z)[i] for z, r in path],
                [ring(r, z)[j] for z, r in path],
                "wood",
                closed=False,
            )
        if not shell:
            s.pose(58, 13, angle=22.5 + i * 45)
            # Raised seam follows the same four stations on the octagonal spire.
            rib = [(r / cos(pi / 8) + 0.55, z + 0.9) for z, r in path]
            s.strip(
                [(r, 1.2, z) for r, z in rib],
                [(r, -1.2, z) for r, z in rib],
                "trim",
                closed=False,
            )
            s.pose(58, 13)
    if not shell:
        s.turn(
            0,
            0,
            [(163, 8), (166, 7), (167, 2), (170, 4), (175, 0.9)],
            "brass",
            5,
            False,
        )
    s.pose()


FILL = {"amber": 1.18, "aqua": 0.91}
# Centre columns of the two gradients in the top-right 128 px cell of
# CSC_Quarter_Windows_E. The bottom of each receiver is at row 113.
RECEIVER_X = {"amber": 416, "aqua": 480}
RECEIVER_RADIUS_PX = 39.2


def glass(s, x, y, z, r, key):
    if r < 5:
        # Keep small samples opaque and cut down their radial resolution.
        s.turn(
            x,
            y,
            [
                (z, 0.6 * r),
                (z + r, r),
                (z + 1.86 * r, 0.38 * r),
                (z + 2.52 * r, 0.39 * r),
            ],
            key,
            5,
            False,
        )
        if key != "violet":
            s.charts[-1]["uv"][:, 1] = 0.69 + 0.30 * s.charts[-1]["uv"][:, 1]
        s.disk(x, y, z + r * 2.52, 0.39 * r, key, 5)
        s.charts[-1]["uv"][:] = [0.46, 0.695] + s.charts[-1]["uv"] * [0.39, 0.075]
        return
    first = len(s.charts)
    level = FILL[key]
    radius = (
        1 - 0.2 * (level - 1) / 0.54
        if level > 1
        else 0.93 + 0.07 * (level - 0.38) / 0.62
    )
    s.turn(
        x,
        y,
        [
            (z + r * h, r * w)
            for h, w in (
                (0, 0.53),
                (0.38, 0.93),
                (1, 1),
                (1.54, 0.8),
                (1.92, 0.31),
                (2.4, 0.31),
                (2.52, 0.41),
            )
        ],
        key,
        8,
        False,
    )
    # Anchor the painted waterline to a flat liquid surface through the globe.
    uv = s.charts[-1]["uv"]
    uv[:, 1] = 1 - np.repeat(np.array([0, 0.38, 1, 1.54, 1.92, 2.4, 2.52]) / 2.52, 9)
    s.disk(x, y, z + level * r, r * radius, key, 8)
    s.charts[-1]["uv"][:] = [0.46, 0.695] + s.charts[-1]["uv"] * [0.39, 0.075]
    # Project both the glass and the liquid disk by height. Small samples
    # exit above and keep the unlit UV3 reserve, including on the bench.
    bottom = s.point([x, y, z])[2]
    height = s.point([x, y, z + r])[2] - bottom
    for chart in s.charts[first:]:
        h = (chart["xyz"][:, 2] - bottom) / height
        chart["room_uv"] = np.column_stack(
            (np.full_like(h, RECEIVER_X[key]), 113 - h * RECEIVER_RADIUS_PX)
        )


def bellows(s):
    # The lower board rests on a timber shelf pitched to match the paddles.
    # Two short knee braces and the brass air nozzle enter the terrace wall.
    s.pose(39, -46, 8.5, angle=-9)
    s.pipe([(-4, 0, 9), (6, 0, 9)], 2.3, "brass", 6)
    s.beam((-3, 0, 5.515), (24, 0, 2.68), 3, 12, "wood", buried_start=True)
    for y in (-4, 4):
        s.beam((-1.5, y, -6.2), (21, y, 2.35), 3.7, 3.8, "wood", ends=False)
    outline = [(4, -3), (18, -10), (29, -6), (29, 6), (18, 10), (4, 3)]

    def section(t, scale):
        return [
            (x, y * scale, 8.5 - 0.105 * x + t * (1 + 0.43 * x)) for x, y in outline
        ]

    # Pleat peaks alternate with recessed valleys between the two boards.
    s.sweep([section(i / 4, 1 if i % 2 else 0.75) for i in range(5)], "leather")
    for t, offset in [(0, -2.0), (1, 0)]:
        low = [(x, y, z + offset) for x, y, z in section(t, 1.04)]
        high = [(x, y, z + 2) for x, y, z in low]
        s.strip(low, high, "board")
        s.face(high, "board", uv=[((x - 4) / 25, 0.5 - y / 22) for x, y, z in high])
        z = low[3][2]
        s.beam(
            (26, 0, z + 1),
            (38, 0, z + 1 + (-0.105 + 0.43 * t) * 9),
            3.7,
            2.7,
            "wood",
            axis=(0, 1, 0),
        )
    s.pose()


def furnace(s, shell):
    # The cuts on both ends run parallel to the diagonal tower facets.
    s.pose()

    def outline(d):
        # Intersection of the offset front, side and diagonal planes.
        k = (2**0.5 - 1) * d
        return [
            (-67 - d, -40),
            (-67 - d, -70 - k),
            (-57 - k, -80 - d),
            (12 + k, -80 - d),
            (39 + d, -53 - k),
            (39 + d, -12),
        ]

    def band(low, high, key):
        s.strip(low, high, key, closed=False)

    def masonry(a, b, z, h, offset=0):
        width = np.linalg.norm(np.subtract(a, b))
        u = width / 70
        v = (h - z) / 46
        s.face(
            [(*a, z), (*b, z), (*b, h), (*a, h)],
            "brick",
            uv=[(offset, v), (offset + u, v), (offset + u, 0), (offset, 0)],
        )

    def coping(base, lip, z):
        for a, b, c, d in zip(base, base[1:], lip, lip[1:]):
            w = np.linalg.norm(np.subtract(a, b)) / 70
            s.face(
                [(*a, z), (*b, z), (*d, z + 4), (*c, z + 4)],
                "stone",
                uv=[(0, 0.65), (w, 0.65), (w, 0.55), (0, 0.55)],
            )

    def paving(pts, z):
        points = np.array(pts)
        span = np.ptp(points, axis=0)
        uv = (points - points.min(axis=0)) / span
        uv[:, 1] = 1 - uv[:, 1]
        s.chart(
            [(*p, z) for p in pts],
            [(0, j, j + 1) for j in range(1, len(pts) - 1)],
            uv,
            "stone",
            dim=span * 0.7,
        )

    wall = outline(0)
    rim = outline(1.35)
    for i in (0, 1, 2, 4):
        masonry(wall[i], wall[i + 1], -25, 21)
    masonry(wall[3], wall[4], -25, 0)
    # Centre the actual recess in the flat, 45 degree return below the still.
    centre = (np.array(wall[3]) + wall[4]) / 2
    half = np.linalg.norm(np.subtract(wall[4], wall[3])) / 2
    s.pose(*centre, angle=45)
    arch = [(-10, 0), (-10, 10), (-7, 15), (0, 18), (7, 15), (10, 10), (10, 0)]
    frame = [
        (-half, 0),
        (-half, 11),
        (-half, 21),
        (0, 21),
        (half, 21),
        (half, 11),
        (half, 0),
    ]

    def opening(y):
        return [(x, y, z) for x, z in arch]

    band(opening(0), [(x, 0, z) for x, z in frame], "brick")
    s.charts[-1]["uv"] = np.array(
        [(0.5 + x / 70, (21 - z) / 46) for x, z in arch + frame]
    )
    band(opening(-1.7), [(1.23 * x, 0, z * 1.155) for x, z in arch], "stone")
    band(opening(4), opening(-1.7), "iron")
    s.face([(-10, -1.7, 0.1), (10, -1.7, 0.1), (10, 4, 0.1), (-10, 4, 0.1)], "stone")
    s.panel(0, 4, -1, 22, 20, "char" if shell else "fire", light=not shell)
    s.pose()
    coping(wall, rim, 21)
    paving([(-8, -40)] + rim[:3] + [(-8, -81.35)], 25)
    paving([(-8, -81.35)] + rim[3:] + [(-8, -12)], 25)
    # Run the short bevel through the upper course beneath the amber globe.
    upper = wall[:3] + [(-38, -80), (-38, -40)]
    lip = rim[:3] + [(-37, -81.35), (-37, -40)]
    for a, b in zip(upper, upper[1:]):
        masonry(a, b, 25, 33)
    coping(upper, lip, 33)
    paving(lip, 37)

    x, y, z = CHIMNEY
    # Taper out of the brick return into a round, hollow stack.
    # Repeat brick courses up the shaft without increasing the atlas footprint.
    n = 10
    for za, zb, r, t in [
        (0, 59, 14.5, 12),
        (59, 106, 12, 10.8),
        (106, z - 9, 10.8, 10.3),
    ]:
        if shell and za >= 106:
            break
        s.turn(x, y, [(za, r), (zb, t)], "brick", n, False)
    top = 106 if shell else z - 9
    s.turn(
        x,
        y,
        [
            (top, 10.3 if not shell else 10.8),
            (top + 3, 13.4),
            (top + 9, 13.4),
            (top + 9, 8.2),
        ],
        "stone",
        n,
        False,
    )
    s.turn(x, y, [(top + 9, 8.2), (top - 2, 7.7)], "iron", n, False)
    s.disk(x, y, top - 2, 7.7, "iron", n)
    s.pose(16, -50, angle=23)


def laboratory(s, shell):
    furnace(s, shell)
    # The hearth carries the same boiler in all states. The head and pipework
    # fit last during construction and are lost first when the workshop burns.
    boiler = [(25, 14), (28, 19), (38, 21), (49, 21), (56, 18)]
    head = [(62, 11), (70, 10), (74, 14), (80, 14), (87, 11), (94, 4)]
    s.turn(0, 0, boiler if shell else boiler + head, "copper", cap=False)
    s.turn(0, 0, [(46, 22), (49, 22)], "brass", cap=False)
    if shell:
        # Turn the lip inward and descend into the vessel so the opening
        # still has a visible far wall and floor with backface culling on.
        s.turn(0, 0, [(56, 18), (58, 18.5), (58, 15.5)], "brass", cap=False)
        s.turn(0, 0, [(58, 15.5), (47, 18), (31, 15)], "copper", cap=False)
        s.disk(0, 0, 31, 15, "iron", 8)
    else:
        s.turn(0, 0, [(74, 15), (77, 15)], "brass", cap=False)
        s.pose()
        s.pipe(
            [
                (16, -50, 92),
                (16, -50, 104),
                (12, -52, 110),
                (4, -54, 111),
                (-19.5, -64, 102),
                (-46, -61, 98),
                (-53, -61, 95),
                (-55.5, -61, 89),
                (-55.5, -61, 71.5),
            ],
            3.7,
            n=5,
        )
        s.pipe([(-19.5, -64, 102), (-19.5, -64, 59.5)], 3.4, n=6)
        s.turn(-19.5, -64, [(97, 5), (105, 5)], "brass", 6, False)
        bellows(s)
    for x, h, key in [(-55.5, 35, "amber"), (-19.5, 23, "aqua")]:
        s.pose(x, -64 if key == "aqua" else -61)
        if not shell:
            glass(s, 0, 0, h + 2, 14, key)
            s.turn(0, 0, [(h + 36, 5.6), (h + 40, 5)], "brass", 6, False)
    s.pose()


def bench(s):
    for x in (-8, 15):
        for y in (-4, 4):
            s.box(x, y, -7, 2.5, 2.5, 18, "wood", top=False)
    s.box(4, 0, 10.5, 34, 15, 2.8, "board")
    glass(s, -8, 0, 13.3, 4.4, "violet")
    s.turn(1.5, 0, [(13.3, 2), (18.3, 4)], "stone", 6)
    s.beam((1.5, 0, 17), (4.5, 0, 23), 2, 2, "wood", ends=False)
    # A shallow light-coloured sample tray separates the leaves from the ore.
    s.box(13.5, 0, 13.3, 14, 13, 2.1, "stone")
    s.turn(10.5, 0, [(15.4, 3.8), (18.3, 4.2), (21.2, 1.2)], "leaf", 5)
    for x, y, h in [(16, -2, 4.2), (17, 2, 5.8)]:
        s.turn(x, y, [(15.4, 2.7), (15.4 + h, 1.25)], "mineral", 4)


def delivery(s):
    # Outgoing university samples ride together in a divided crate.
    s.box(0, 0, 7, 28, 16, 3, "wood", top=False)
    s.box(0, 0, 10, 25, 15, 6, "board")
    for side in (-1, 1):
        s.pose(0, side * 10, 8)
        s.r = np.array([[1.0, 0, 0], [0, 0, side], [0, -side, 0]])
        s.turn(0, 0, [(-1, 8), (1, 8)], "iron", 8)
        s.disk(0, 0, 1.3, 3, "brass", 6)
    s.pose()
    for y in (-5, 5):
        s.beam((9, y, 8), (29, y, 5), 2, 2, ends=False)
    s.box(10, 0, -4, 2, 3, 12, "wood", top=False)
    for x, key in [(-8, "amber"), (0, "aqua"), (8, "violet")]:
        glass(s, x, 0, 15.5, 3.8, key)


def create():
    result = {}
    for shell in [False, True]:
        s = Surface(A + ("_Shell" if shell else "_Mesh"))
        wing(s, shell)
        tower(s, shell)
        if shell:
            # Line exposed plaster. Reversed faces use their own interior AO charts.
            for chart in list(s.charts):
                if chart["key"] == "lime" and chart["xyz"][:, 2].min() >= 40:
                    s.charts.append(dict(chart, tri=chart["tri"][:, ::-1]))
        laboratory(s, shell)
        result[s.name] = s
    for name, fn, local in [
        (A + "_Bench", bench, True),
        (A + "_Pharmacologist", delivery, True),
    ]:
        s = Surface(name, local)
        fn(s)
        result[name] = s
    return result
