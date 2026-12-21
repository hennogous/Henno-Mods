"""Drying house, herb court and an optional incense station. No kit dependency."""

from collections import Counter
from math import cos, pi, sin

from mathutils import Vector

from ..architecture import Part, octagon, roof_strip, tier
from ..atlas import Herb as H
from ..atlas import Tile as T
from ..ground import Patch
from ..pottery import lid, turn
from ..props import wheel

GROUND = [
    Patch(
        "Herb court",
        "CSC_Level_1_Decals",
        "Walk from the door to the mortar and drying racks. Keep the verge beyond the basket.",
    ),
]


def swatch(i):
    return ((i + 0.07) / 5, 0.025, (i + 0.93) / 5, 0.415)


def sprig(g, base, length, count):
    # Use broad folded leaves only around the silhouette. Inner foliage is a painted cap.
    b = Vector(base)
    for i in range(count):
        a = i * 2.4 + 0.25
        u = Vector((cos(a), sin(a), 0))
        w = Vector((-sin(a), cos(a), 0))
        rise = length * (0.85 + 0.17 * cos(3 * a))
        axis = Vector((0, 0, rise))
        reach = length * 0.92 * (0.8 + 0.24 * sin(a))
        p = b + axis * 0.56 + u * reach * 0.52
        end = b + axis + u * reach
        end.z -= length * (0.4 + 0.15 * sin(i))
        width = length * 0.26
        g.patch(
            [
                [b - w * 0.26, b + w * 0.26],
                [p - w * width, p + w * width],
                [end - w * 0.28, end + w * 0.28],
            ],
            H.FOLIAGE,
            rect=swatch(i % 3),
        )


def drying_bunch(g, x, y, top, length, radius, colour, lean):
    # One flared silhouette per tied bunch. Stagger its tips so the spaces
    # between the leaves survive when the rack occupies only a few pixels.
    rows = []
    for drop, spread in [(0.92, 0.87), (0.62, 1), (0.23, 0.36), (0, 0.25)]:
        row = []
        for i in range(6):
            angle = pi / 2 + pi * i / 3
            tip = (0.09 if i % 2 else -0.18) if not rows else 0
            row.append(
                (
                    x + lean * drop + radius * spread * cos(angle),
                    y - 2.4 * drop + radius * spread * 0.78 * sin(angle),
                    top - length * (drop + tip),
                )
            )
        rows.append(row + row[:1])
    rect = ((colour + 0.03) / 3, 0.49, (colour + 0.97) / 3, 0.98)
    g.patch(rows, H.FOLIAGE, rect=rect)
    # Two loose leaves splay towards the player, clearing the tray behind.
    for side in (-1, 1):
        mid = x + 0.5 * lean + side * radius * 0.81
        g.quad(
            (x + lean + side * radius * 1.24, y - 6, top - length * (0.78 + 0.08 * side)),
            (mid + 1.9, y - 5.3, top - length * 0.55),
            (x + side * 0.8, y - 1, top - length * 0.22),
            (mid - 1.9, y - 5.3, top - length * 0.55),
            H.FOLIAGE,
            rect=swatch(1 if side == 1 else 0),
        )


def basket(g, x, y, z, r, *, buds=True):
    turn(g, x, y, [(r * 0.76, z), (r, z + r), (r * 0.98, z + r * 1.13)], H.WICKER)
    lid(g, x, y, z + r * 1.12, r * 0.98, H.LEAVES)
    sprig(g, (x, y, z + r * 0.94), r * 1.42, 10)
    if not buds:
        return
    for dx, dy, col in [(0.42, 0.14, 3), (-0.28, 0.13, 4), (-0.05, -0.36, 3)]:
        centre = Vector((x + dx * r, y + dy * r, z + r * (2.25 + dx * 0.38)))
        b = Vector((x, y, z + r * 1.1))
        w = Vector((0.65, 0, 0))
        g.patch([[b - w, b + w], [centre - w, centre + w]], H.FOLIAGE, rect=swatch(0))
        turn(
            g,
            centre.x,
            centre.y,
            [(0.8, centre.z - 2.8), (2.65, centre.z), (0.17, centre.z + 3)],
            H.FOLIAGE,
            sides=5,
            rect=swatch(col),
        )


def jar(g, x, y, z, r, service_art=False):
    turn(
        g,
        x,
        y,
        [(0.6 * r, z), (r, z + r), (0.54 * r, z + 1.66 * r), (0.62 * r, z + 1.86 * r)],
        H.POTTERY,
    )
    # In the delivery atlas the lid shares the wheel's iron and brass hub.
    rect = (0.435, 0.435, 0.565, 0.565) if service_art else (0, 0, 1, 1)
    lid(g, x, y, z + 1.86 * r, 0.62 * r, T.IRON, rect=rect)


def align_timber(g):
    """Run the oak and strapped timber along the length of each four-corner board."""
    uses = Counter(i for face in g.faces for i in face)
    for face in g.faces:
        # Skip grids (e.g. wheels, roof courses) with shared panel vertices.
        if max(face) - min(face) != 3 or any(uses[i] > 1 for i in face):
            continue
        i = min(face)
        uv = g.uvs[i:i + 4]
        u, v = uv[0]
        if int(u * 4) + (3 - int(v * 4)) * 4 not in (T.OAK, T.BOUND):
            continue
        a, b, c, d = map(Vector, g.vertices[i:i + 4])
        if (c - a).length + (d - b).length > (b - a).length + (d - c).length + 0.1:
            # A quarter turn preserves handedness for the normal map.
            g.uvs[i:i + 4] = [uv[1], uv[3], uv[0], uv[2]]
    return g


def loop(w, d, c, z):
    return octagon(0, 0, w, d, c, z)


def ground_storey(g):
    # Carry the loft corners down through the sill to a slightly broader plinth.
    tier(g, [loop(35, 32, 8, -5), loop(34, 31, 8, 11)], T.COURSES)
    tier(
        g,
        [loop(34, 31, 8, 11), loop(33, 30, 8, 45)],
        [H.PLASTER, T.OAK, T.ARCHES, H.PLASTER, T.ARCHES, H.PLASTER, T.ARCHES, T.OAK],
    )
    tier(g, [loop(33, 30, 8, 45), loop(34, 31, 9, 46), loop(33, 30, 8, 48)], T.OAK)


def openings(g):
    # A single framed timber door and square drying-room window.
    g.post(-13, -31, 0, 17, 2, 34, T.DOOR)
    for x in (-22, -4):
        g.beam((x, -32, 0), (x, -32, 37), 3.7, 4, T.OAK, False)
    g.beam((-25, -32, 35), (0, -32, 35), 6, 5, T.OAK)
    g.post(-13, -35, 0, 23, 8, 2, T.COURSES)
    g.post(12, -30.61, 14, 24, 1.8, 29, [H.SQUARE, T.OAK, T.OAK, T.OAK], T.OAK, cap=False)


ROOF_SPAN = 60


def house(g, loft_study=False):
    ground_storey(g)
    tier(
        g,
        [loop(33, 30, 8, 48), loop(30, 27, 7, 76)],
        [T.LOFT, T.OAK, T.LOFT, T.OAK, T.LOFT, T.OAK, T.LOFT, T.OAK],
        planar=True,
        # Reserve the drying bay for the street. Other faces get a small vent.
        face_rects={i: (0, 0.52, 1, 1) if i == 0 else (0, 0, 1, 0.48) for i in (0, 2, 4, 6)}
        if loft_study
        else None,
    )
    # Deep flared blue roof, short ridge, heavy eaves and a bound cap.
    tier(g, [loop(30, 27, 7, 76), loop(38, 35, 10, 76.8)], T.OAK)
    tier(g, [loop(38, 35, 10, 76.8), loop(38, 35, 10, 80)], T.CAP)
    roof = [loop(38, 35, 10, 80), loop(32, 29, 9, 82), loop(16, 12, 4, 99), loop(13, 9, 3, 102)]
    for side in range(8):
        rows = [(r[side], r[(side + 1) % 8]) for r in roof]
        roof_strip(g, rows, T.ROOF, ROOF_SPAN)
    tier(g, [loop(13, 9, 3, 102), loop(13, 9, 3, 105)], T.CAP)
    p = loop(13, 9, 3, 105)
    g.patch([[p[0], p[1], p[2]], [p[7], (0, 0, 106), p[3]], [p[6], p[5], p[4]]], T.CAP)
    g.beam((-13, 0, 106.3), (13, 0, 106.3), 6, 6, T.CAP)
    for x in (-10, 10):
        g.post(x, 0, 103.9, 2, 6.6, 6.1, H.PORCELAIN)
    openings(g)
    # Raised planter below the left window.
    g.post(-36, 0, 8, 7, 28, 5, T.OAK, H.LEAVES, bottom=True)
    for y in (-10, 0, 10):
        sprig(g, (-38, y, 12), 11, 7)
    # Two shallow wall trays keep the window unobstructed.
    for z in (10, 18):
        g.post(11, -34, z, 24, 8, 3, T.OAK, H.LEAVES)
    for x in (0, 22):
        g.beam((x, -34, 7), (x, -34, 21), 2.1, 2, T.OAK, False)
    g.beam((0, -34, 42), (25, -34, 42), 8.6, 3, T.OAK)
    drying_bunch(g, 2, -37.6, 42, 16, 5.2, 0, -0.7)
    drying_bunch(g, 19, -37.6, 42, 15, 5.1, 1, -0.5)


def shelter(g, service_art=False):
    # Lighter cloth awning extends from the right wall. The outside post carries the trays.
    for x in [36, 77]:
        for y in [-26, 10]:
            g.beam((x, y, 0), (x, y, 43 if x == 77 else 51), 4.4, 4.4, T.BOUND, False)
    for y in [-26, 10]:
        g.beam((28, y, 50.85), (81, y, 42.55), 4.3, 4.5, T.OAK)
    for x, z in [(36, 49.9), (77, 42.4)]:
        g.beam((x, -30, z), (x, 14, z), 4, 4, T.OAK, axis=(1, 0, 0))
    # Sweep the stripes from the attachment out to the free edge.
    rows = [
        [(x, y, z + s) for y, s in [(-31, 0.3), (-10, -1.05), (15, 0)]]
        for x, z in [(83, 37), (83, 46), (66, 48), (48, 51), (29, 55)]
    ]
    g.patch(rows, H.AWNING)
    for i in (-1, 0):
        rim = [r[i] for r in rows[1:]]
        g.patch([[(x, y, z - 4) for x, y, z in rim], rim], T.CAP, flip=i == 0)
    # The three trays continue out past the roof, with a knee brace.
    g.beam((77, -26, 12), (97, -26, 29), 3.5, 3.5, T.OAK, False)
    for z in (11, 21, 31):
        g.post(89, -26, z, 26, 13, 3.65, T.OAK, H.LEAVES, bottom=True)
    g.beam((100, -26, 0), (100, -26, 42), 3.5, 3.6, T.OAK, False)
    g.beam((75, -26, 41), (107, -26, 41), 4, 4, T.BOUND)
    for x, length, colour, lean in [(84, 16, 2, -1), (95, 20, 0, 0), (106, 17, 1, 1)]:
        g.beam((x, -26, 41), (x, -38, 41), 2, 2, T.OAK, axis=(1, 0, 0))
        drying_bunch(g, x, -37, 41, length, 5.5, colour, lean)
    basket(g, 46, -7, 0, 9, buds=False)
    jar(g, 62, 0, 0, 6, service_art)
    jar(g, 63, -13, 0, 5, service_art)


def grinding(service_art=False):
    g = Part()
    for x in (-17, 17):
        for y in (-7.5, 7.5):
            g.beam((x, y, 0), (x * 0.95, y, 14), 4, 4, T.OAK, False)
    g.post(0, 0, 13, 44, 21, 4.2, T.BOUND, T.OAK, bottom=True)
    g.beam((-17, -7.5, 6), (17, -7.5, 6), 3, 3, T.OAK, False)
    # A heavy hollow mortar. The pale rim and diagonal pestle must survive reduction.
    x = -6
    turn(
        g,
        x,
        0,
        [
            (6, 17.2),
            (8, 18.6),
            (8, 20.2),
            (5.4, 21.5),
            (10, 26),
            (12, 34),
            (12, 36),
            (9.5, 36),
            (8, 29),
        ],
        H.PORCELAIN,
    )
    lid(g, x, 0, 29, 8, H.LEAVES)
    first = len(g.vertices)
    turn(g, 0, 0, [(3, 0), (2.3, 14), (3, 21), (3.8, 24), (3.5, 26)], H.PORCELAIN)
    lid(g, 0, 0, 26, 3.5, H.PORCELAIN, rect=(0.1, 0.03, 0.9, 0.42))
    start = Vector((-7, 0, 28.5))
    rotation = Vector((0, 0, 1)).rotation_difference(Vector((-14, 2, 21)))
    for i in range(first, len(g.vertices)):
        g.vertices[i] = start + rotation @ Vector(g.vertices[i])
    jar(g, 13, 4, 17.2, 5.4, service_art)
    g.post(12, -5, 17.2, 14, 7, 0.6, T.OAK, H.LEAVES)
    return g


def incense():
    g = Part()
    g.post(0, 0, 0, 25, 20, 4, T.COURSES)
    g.post(0, 0, 4, 18, 14, 11, T.CAP, H.PORCELAIN, 0.83)
    g.post(0, 0, 15, 23, 18, 3, H.POTTERY, H.PORCELAIN)
    turn(g, 0, 0, [(7, 18), (6, 21), (11, 24), (12, 27), (10, 28), (6, 33), (3, 34)], H.POTTERY)
    lid(g, 0, 0, 34, 3, T.IRON)
    for i in (-1, 0, 1):
        g.beam((i * 1.1, 0, 33), (i * 4.2, 0, 46 - abs(i) * 3), 1.2, 1.2, T.OAK)
    return g


def incense_cart():
    """Two-wheeled handcart with a full herb pannier and bundled incense for the Shrine."""
    g = Part()
    for sign in (-1, 1):
        wheel(g, 0, sign * 12.5, 10.1, 11, tile=T.IRON, sides=8)
        g.beam((-13, sign * 7, 11), (34, sign * 7.8, 15), 3.2, 3.2, T.OAK, False)
    g.post(0, 0, 10, 32, 21, 7, T.BOUND, T.OAK)
    g.post(-7, 0, 17, 15, 17, 10, H.WICKER, H.LEAVES, 1.13)
    turn(g, 8, 0, [(5, 17), (8, 23), (5, 29)], H.PORCELAIN)
    lid(g, 8, 0, 29, 5, H.POTTERY)
    # Closed, fanned bundles above the rim. Their bases sit inside the jar.
    for i in (-1, 1):
        g.post(8 + i * 1.8, 0, 28, 3.5, 4.2, 13 + 2 * i, T.BOUND, T.OAK, shift=(3 * i, 0))
    return g


def build(scene, loft_study=False, service_art=False):
    g = Part()
    house(g, loft_study)
    shelter(g, service_art)
    scene.place(align_timber(g), "01 • Blue drying house", (18, -162), 16)
    scene.place(align_timber(grinding(service_art)), "02 • Mortar bench", (72, -218), -8)
    g = Part()
    basket(g, 0, 0, 0, 10.6)
    scene.place(g, "03 • Fresh herbs", (107, -215), -10)
    if service_art:
        # A little farther round the road than the doorway so the clay
        # threshold pot stays visible at the game's oblique camera angle.
        cart = scene.place(align_timber(incense_cart()), "04 • Incense cart", (18, -254), -12, expanded=True)
        cart["road_delivery"] = True
    else:
        scene.place(incense(), "04 • Incense service", (133, -199), -15, expanded=True)
