"""An open distilling court with a two-storey study and detached brick furnace."""

from math import cos, sin, pi
from .alchemist import move, yaw, paving, flask


def study_house(s):
    # The upper glazed room projects past the ground-floor entrance.
    s.frame = house = move(-45, 4)
    s.box("Slab", 0, 0, -2, 84, 86, 9, "base", 1)
    s.box("Plinth", 0, 0, 6, 82, 84, 8, "sand")
    s.box("Stone walls", 0, 0, 13, 78, 80, 40, "ivory")
    s.box("String course", 0, 0, 49, 82, 84, 5, "sand")
    s.box("Floor", 0, -3, 53, 87, 92, 5, "wood")
    s.box("Upper room", 0, -3, 58, 81, 88, 31, "ivory")
    for x in (-37, 37):
        for y in (-39, 39):
            s.box("Quoin", x, y, 5, 7, 7, 46, "sand")
            s.box("Pillar base", x, y, 3, 10, 10, 13, "base")
        s.box("Timber", x, -47, 56, 5, 5, 36, "oak")
        s.box("Corbel", x, -45, 46, 6, 10, 7, "wood")
    for i in range(3):
        s.box("Threshold", -12, -57 + 5 * i, i * 2, 36 - 2 * i, 7, 2.1, "terrace")
    for r, y, key in ((16, -40, "sand"), (13, -43, "lime"), (11, -45, "dark"), (9, -46, "wood")):
        s.arch("Entrance", -12, y, 6, r, 23, 3, key)
    for z in (12, 26):
        s.box("Ironwork", -12, -49, z, 19, 1.8, 2, "dark")
    s.box("Handle", -6, -50, 20, 2, 2, 3, "brass")
    s.arch("Casement", 19, -40, 18, 10, 13, 3, "wood")
    s.arch("Glass", 19, -43, 20, 8, 11, 1, "sky")
    s.box("Divider", 19, -45, 19, 2, 2, 20, "oak")
    s.box("Ledge", 19, -42, 16, 23, 8, 3, "lime")
    for angle, offset in ((0, 47), (90, 40), (-90, 40), (180, 41)):
        s.frame = house @ yaw(angle) @ move(0, -offset)
        s.box("Solar", 0, -1, 60, 63, 4, 26, "wood")
        for x in (-20, 0, 20):
            s.box("Light", x, -3, 63, 16, 2, 20, "sky")
            s.box("Lower pane", x, -4, 63, 16, 1, 11, "win")
            s.box("Muntin", x, -5, 63, 1.6, 2, 21, "oak")
        s.box("Crosspiece", 0, -5, 73, 62, 2, 2.2, "oak")
        s.box("Sill", 0, -3, 57, 70, 10, 5, "oak")
    s.frame = house
    s.box("Plate", 0, -2, 86, 88, 95, 6, "wood")
    gable = [(-42, 91), (42, 91), (0, 136)]
    s.rings("Gable", [[(x, y, z) for x, z in gable] for y in (-47, 42)], "sand")
    for side in (-1, 1):
        a, b = (side * 51, -3, 87), (0, -3, 138)
        s.beam("Blue slate", a, b, 108, 6, "tile", 0.7)
        s.box("Eave", side * 51, -3, 84, 5, 111, 6, "deep")
        for y in (-57, 51):
            s.beam("Verge", (side * 52, y, 86), (0, y, 139), 5, 7, "edge", 0.6)
        for t in (12, 25, 38):
            s.beam(
                "Slate seam",
                (side * (t + 2), -3, 140 - t),
                (side * (t - 2), -3, 144 - t),
                104,
                1,
                "hue",
                0,
            )
    s.box("Ridge", 0, -3, 137, 9, 115, 6, "light", 1)
    # A bright round light under the peak.
    for y, r, key in ((-47, 15, "wood"), (-50, 12, "brass"), (-52, 10, "win")):
        circle = [(r * cos(t * pi / 8), 108 + r * sin(t * pi / 8)) for t in range(16)]
        s.rings("Oculus", [[(x, v, z) for x, z in circle] for v in (y, y - 3)], key, 0.4)
    for dx in (-7, 7):
        s.beam("Lead", (-dx, -55, 101), (dx, -55, 115), 2, 2, "glint")


def gallery(s):
    # Low, sheltered rear bench connects the two tall masses.
    s.frame = move(37, 27)
    for x in (-29, 29):
        for y in (-16, 16):
            s.box("Gallery post", x, y, 0, 5, 5, 50 + y * 0.4, "wood")
            s.box("Shoe", x, y, 0, 8, 8, 8, "sand")
        s.beam("Brace", (x, -16, 30), (0.55 * x, -16, 43), 4, 4, "oak")
    s.box("Tie", 0, -16, 41, 70, 6, 5, "wood")
    s.box("Worktop", 0, 0, 15, 62, 22, 4, "oak")
    for x in (-25, 25):
        s.box("Trestle", x, 0, 1, 5, 19, 15, "wood")
    for x, col in ((-19, "iris"), (0, "amber"), (19, "aqua")):
        flask(s, x, 0, 19, 7, col)
    s.rings(
        "Lean-to",
        [
            [
                (x, y, z + dz)
                for x, y, z in [(-38, -26, 40), (38, -26, 40), (38, 26, 61), (-38, 26, 61)]
            ]
            for dz in (0, 5)
        ],
        "hue",
        0.6,
    )
    for y, z in ((-26, 40), (26, 61)):
        s.box("Drip edge", 0, y, z, 79, 4, 6, "light")


def furnace(s):
    s.frame = move(99, 7) @ yaw(-6)
    s.lathe("Footing", 0, 0, [(-2, 35), (6, 35), (9, 32)], "base", 12, 1)
    s.lathe(
        "Furnace",
        0,
        0,
        [(6, 31), (42, 31), (54, 28), (69, 19), (92, 14), (109, 14)],
        "brick",
        12,
        1,
    )
    for z, r in ((10, 32), (43, 32), (51, 30), (72, 20), (98, 16)):
        s.lathe("Course", 0, 0, [(z, r), (z + 4, r)], "band", 12, 0.5)
    for z, r in ((37, 32), (78, 19), (101, 17)):
        s.lathe("Iron hoop", 0, 0, [(z, r), (z + 2, r)], "dark")
    s.lathe("Chimney lip", 0, 0, [(106, 15), (111, 19), (117, 19)], "sand", 12, 0.6)
    s.lathe("Soot", 0, 0, [(117, 14), (117.4, 14)], "shadow")
    for y, r, key in ((-25, 17, "base"), (-30, 14, "sand"), (-33, 11, "shadow")):
        s.arch("Fire mouth", 0, y, 7, r, 13, 4, key)
    s.arch("Fire", 0, -37, 8, 8, 5, 1, "amber")
    s.arch("Coals", 0, -38, 8, 5, 1, 1, "glint")
    for x in (-6, 0, 6):
        s.box("Grate", x, -39, 8, 1.6, 2, 11, "dark")
    s.box("Hearth", 0, -34, 1, 36, 19, 7, "base")


def retort(s):
    # A large globe and a smaller receiver cross the front of the yard.
    center = move(26, -57) @ yaw(8)
    for angle in (0, 120, 240):
        s.frame = center @ yaw(angle)
        s.beam("Tripod", (25, 0, 1), (15, 0, 32), 5, 5, "bronze", 0.5)
        s.box("Pad", 25, 0, 0.4, 8, 7, 3, "brass")
    s.frame = center
    s.lathe("Spirit lamp", 0, 0, [(1, 12), (6, 13), (10, 9), (12, 5)], "copper", 12, 0.5)
    s.lathe("Flame", 0, 0, [(12, 5), (16, 4), (20, 1)], "glint")
    s.lathe("Cradle", 0, 0, [(20, 15), (24, 19), (28, 20)], "bronze", 16)
    s.lathe(
        "Retort",
        0,
        0,
        [(24, 14), (30, 20), (40, 23), (49, 22), (57, 18), (64, 10), (68, 7), (82, 6)],
        "aqua",
        16,
        0.45,
    )
    s.lathe("Foot ring", 0, 0, [(27, 20), (30, 21)], "glint", 16)
    s.lathe("Elixir", 0, 0, [(30, 20.25), (40, 23.25), (45, 22.8)], "solution", 16)
    s.lathe("Meniscus", 0, 0, [(44, 23), (46, 23)], "mint", 16)
    s.lathe("Collar", 0, 0, [(68, 8), (74, 8)], "brass", 16)
    s.lathe("Spout", 0, 0, [(80, 7), (85, 8)], "mint", 16)
    s.lathe("Stopper", 0, 0, [(85, 5), (91, 6)], "wood")
    s.tube(
        "Delivery pipe",
        [(4, 0, 76), (13, 0, 76), (20, 0, 73), (40, 0, 55), (45, 0, 50), (45, 0, 40)],
        [5, 4.8, 4.5, 4, 4, 3.8],
        "copper",
        12,
    )
    s.lathe("Receiver stand", 45, 0, [(1, 18), (5, 18), (9, 14)], "wood", 12, 0.4)
    flask(s, 45, 0, 9, 13, "iris")


def court(s):
    study_house(s)
    gallery(s)
    furnace(s)
    retort(s)
    paving(
        s,
        [
            (2, -6, 121),
            (-9, -7, 128),
            (-20, -8, 131),
            (-31, -10, 124),
            (-42, -84, 118),
            (-53, -92, 109),
            (-64, -94, 93),
            (-75, -46, 87),
            (-86, -10, 44),
        ],
    )
