"""L-shaped Alchemist after Henno's second reference. Standard massing study."""

from math import cos, pi

from mathutils import Vector

from .alchemist import move, yaw, paving, flask


def window(s, x, y, z, width, height):
    s.box("Window frame", x, y, z, width, 4, height, "wood")
    s.box("Glazing", x, y - 2, z + 2, width - 4, 2, height - 4, "win")
    s.box("Upper light", x, y - 3, z + height * 0.56, width - 4, 1, height * 0.44 - 2, "sky")
    s.box("Transom", x, y - 3.5, z + height * 0.56 - 1, width - 2, 2, 2, "oak")
    for dx in (0,) if width < 22 else (-width / 6, width / 6):
        s.box("Mullion", x + dx, y - 3.5, z + 1, 1.8, 2, height - 2, "oak")
    s.box("Window board", x, y - 2, z - 1, width + 5, 7, 3, "sand")


def pitched(s, span, depth, rise):
    # Local ridge runs front to rear. The kicked eave continues around the return.
    peak = 90 + rise
    section = [(-span, 89), (span, 89), (0, peak)]
    s.rings("Gable", [[(x, y, z) for x, z in section] for y in (-depth, depth)], "ivory")
    for side in (-1, 1):
        a, b, c = (0, peak), (side * (span - 6), 96), (side * (span + 8), 87)
        for start, end, col in ((a, b, "tile"), (b, c, "light")):
            x, z = start
            u, v = end
            s.beam("Slate", (x, 0, z), (u, 0, v), depth * 2 + 12, 5, col, 0.55)
            for y in (-depth - 6, depth + 6):
                s.beam("Glazed verge", (x, y, z), (u, y, v), 5, 7, "edge", 0.6)
        s.box("Eave", c[0], 0, 84, 5, depth * 2 + 15, 5, "deep")
        s.box("Gutter", c[0], 0, 88, 5, depth * 2 + 15, 2, "edge")
    s.box("Ridge", 0, 0, peak - 2, 8, 2 * depth + 19, 7, "light", 1)


def wings(s, plan):
    # Both wings and the tower share the same 6 / 59 / 90 storey levels.
    # Shorten the gabled wing from its street end. Keep the inside corner
    # and shared rear wall fixed so the still and tower keep their bearings.
    w_front, d_front = 29.5, 40.5
    front = plan @ move(-8 - w_front, 39 - d_front)
    back = plan @ move(6.5, 13) @ yaw(90)
    for origin, w, d in ((front, w_front, d_front), (back, 26, 40.5)):
        s.frame = origin
        s.box("Foundation", 0, 0, -3, w * 2 + 6, d * 2 + 6, 10, "base", 0.8)
        s.box("Dado", 0, 0, 6, w * 2 + 3, d * 2 + 3, 10, "sand")
        s.box("Lower storey", 0, 0, 15, w * 2, d * 2, 42, "ivory")
        s.box("Floor beam", 0, 0, 54, w * 2 + 5, d * 2 + 5, 5, "wood")
        s.box("Upper storey", 0, 0, 59, w * 2 + 2, d * 2 + 2, 31, "ivory")
        s.box("Wall plate", 0, 0, 86, w * 2 + 5, d * 2 + 5, 5, "wood")
        for x in (-w, w):
            for y in (-d, d):
                s.box("Corner stone", x, y, 5, 6, 6, 49, "sand")
                s.box("Upright", x, y, 58, 5, 5, 32, "wood")
        if origin == front:
            pitched(s, w, d, 36)
        else:
            # The tower takes the end of the roof in place of a projecting verge.
            pitched(s, w, d - 7, 27)
    for angle in (0, 180):
        s.frame = front @ yaw(angle)
        window(s, 0, -d_front - 2, 63, 22, 20)
        s.box("King post", 0, -d_front - 1, 90, 4, 4, 34, "wood")
        for side in (-1, 1):
            s.beam(
                "Gable strut",
                (side * 20, -d_front - 1, 90),
                (side * 3, -d_front - 1, 110),
                4,
                4,
                "oak",
            )
    s.frame = front @ yaw(-90)
    for x in (-20, 15):
        window(s, x, -w_front - 1, 23, 19, 22)
        window(s, x, -w_front - 2, 63, 22, 20)
    s.frame = front @ yaw(90)
    window(s, -26, -w_front - 2, 63, 16, 20)
    s.frame = plan
    # One substantial stack through the far roof slope.
    s.box("Brick chimney", -54, 10, 89, 17, 20, 47, "brick", 0.7)
    for z in (113, 128):
        s.box("Brick course", -54, 10, z, 19, 22, 3, "band")
    s.box("Coping", -54, 10, 133, 22, 24, 5, "sand", 0.7)
    for y in (5, 15):
        s.lathe("Chimney pot", -54, y, [(138, 4), (146, 3.8), (148, 4.7)], "bronze", 8)
        s.lathe("Chimney throat", -54, y, [(148, 3.5), (148.3, 3.5)], "shadow", 8)


def tower(s, plan):
    # The stair tower terminates the cross wing. Its front facet is the entry.
    base = plan @ move(58, 13)
    s.frame = base

    def tier(name, levels, colour):
        s.lathe(name, 0, 0, [(z, r / cos(pi / 8)) for z, r in levels], colour, 8, 0.35)

    tier("Tower foot", [(-3, 30), (7, 30), (9, 28), (15, 28)], "base")
    # Keep the shared floor beam and all radii fixed. Lift the lantern nine
    # modelling units and put the rest of the extra height into the roof.
    tier("Entrance tower", [(14, 26.4), (105, 26.4)], "ivory")
    tier("Belt", [(53, 27), (57, 30), (59.25, 30)], "wood")
    tier("Tower plate", [(102, 27), (106, 29)], "wood")
    tier("Lantern", [(105, 26), (116, 26)], "vent")
    for i in range(8):
        s.frame = base @ yaw(45 * i)
        # The western half of the lantern is enclosed by the cross roof.
        if i < 4:
            s.box("Lantern post", 10.8, -25.5, 106, 3, 4, 12, "oak")
        if i not in (5, 6, 7):
            s.arch("Tower reveal", 0, -26, 64, 8, 22, 2, "sand")
            s.arch("Arched light", 0, -28, 66, 6, 20, 1, "win")
            s.box("Stile", 0, -29, 66, 1.7, 2, 25, "oak")
            s.box("Window sill", 0, -28, 63, 18, 5, 3, "lime")
    s.frame = base
    tier("Cornice", [(114, 26), (117, 34), (119, 34)], "deep")
    tier("Turquoise trim", [(118, 34.5), (121, 34.5)], "edge")
    tiers = [(121, 34), (130, 24), (145, 15), (164, 7)]
    tier("Tower roof", tiers, "tile")
    for i in range(8):
        s.frame = base @ yaw(22.5 + 45 * i)
        s.tube("Roof hip", [(r / cos(pi / 8), 0, z + 0.55) for z, r in tiers], 1.3, "light")
    s.frame = base
    tier("Cap", [(163, 8), (166, 7)], "brass")
    s.lathe("Finial", 0, 0, [(166, 2), (170, 4), (175, 1)], "glint", 8)
    for y, r, key in ((-25, 14, "sand"), (-28, 12, "dark"), (-29, 10, "wood")):
        s.arch("Entrance", 0, y, 6, r, 25, 3, key)
    for x in (-5, 0, 5):
        s.box("Door board", x, -32, 7, 0.8, 1, 25, "oak")
    for z in (12, 27):
        s.box("Hinge", 0, -32, z, 20, 2, 2, "dark")
    s.box("Knob", 6, -33, 21, 2.4, 2.4, 3, "brass")
    for j in range(3):
        s.box("Step", 0, -44 + j * 5, j * 2, 34 - j * 2, 6, 2.1, "terrace")


def distiller(s, plan):
    s.frame = plan @ move(17, -40) @ yaw(23)
    s.box("Firebrick plinth", 0, 0, 0, 38, 38, 22, "sand", 1)
    s.box("Plinth foot", 0, 0, 0, 41, 41, 5, "base", 0.7)
    s.box("Plinth slab", 0, 0, 20, 42, 42, 5, "base", 0.7)
    s.arch("Fire surround", 0, -19, 2, 10, 7, 3, "brick")
    s.arch("Grate", 0, -22, 2, 7, 6, 1, "shadow")
    s.arch("Embers", 0, -23, 3, 5, 1, 1, "amber")
    s.lathe(
        "Copper boiler",
        0,
        0,
        [(24, 14), (28, 19), (36, 21), (49, 21), (56, 18), (62, 11), (64, 10)],
        "bronze",
        16,
        0.45,
    )
    s.lathe(
        "Still head",
        0,
        0,
        [(62, 10), (70, 10), (74, 14), (80, 14), (87, 11), (93, 5), (97, 4)],
        "copper",
        16,
        0.45,
    )
    for z, r in ((28, 20), (46, 22), (62, 12), (74, 15), (94, 5)):
        s.lathe("Brass hoop", 0, 0, [(z, r), (z + 3, r)], "glint", 16, 0.25)
    s.frame = plan
    s.tube(
        "Swan neck",
        [
            (17, -40, 96),
            (17, -40, 103),
            (20, -40, 108),
            (25, -40, 110),
            (32, -40, 109),
            (37, -40, 105),
            (38, -40, 100),
            (38, -40, 77),
        ],
        3.4,
        "copper",
        12,
    )
    s.lathe("Pipe union", 38, -40, [(75, 4.6), (80, 4.6)], "glint")
    s.frame = plan @ move(38, -40) @ yaw(90)
    s.tube(
        "Return", [(0, 0, 76), (0, 0, 72), (2, 0, 68), (6, 0, 66), (33, 0, 66)], 3.4, "copper", 12
    )
    s.frame = plan
    # A short elbow feeds each receiver through the front wall.
    for x, h, col in ((-55.5, 30, "amber"), (-19.5, 18, "aqua")):
        y = -61
        s.box("Pedestal", x, y, 1, 22, 22, h, "sand", 0.7)
        s.box("Base slab", x, y, 0, 26, 26, 5, "base", 0.7)
        s.box("Table stone", x, y, h - 2, 27, 26, 4, "lime", 0.6)
        top = h + 2
        s.lathe(
            "Receiver",
            x,
            y,
            [
                (top, 7),
                (top + 4, 12),
                (top + 11, 14),
                (top + 17, 13),
                (top + 23, 9),
                (top + 27, 4.5),
                (top + 34, 4),
            ],
            col,
            16,
            0.25,
        )
        s.lathe(
            "Glass rim",
            x,
            y,
            [(top + 31, 5.5), (top + 35, 5.5)],
            "mint" if col == "aqua" else "lime",
        )
        s.lathe("Seal", x, y, [(top + 35, 3.8), (top + 38, 4)], "bronze")
        s.frame = plan @ move(x, y) @ yaw(90)
        s.tube(
            "Condenser",
            [
                (0, 0, top + 37),
                (0, 0, top + 40),
                (2, 0, top + 44),
                (6, 0, top + 46),
                (21, 0, top + 46),
            ],
            2.8,
            "copper",
            10,
        )
        s.frame = plan


def bench(s, plan):
    # The free-standing bench follows the diagonal face by the entrance.
    s.frame = plan @ move(94, -17) @ yaw(25)
    for x in (-10, 10):
        for y in (-6, 6):
            s.box("Bench leg", x, y, 0, 4, 4, 16, "wood")
    s.box("Work table", 0, 0, 15, 32, 20, 4, "oak")
    flask(s, -6, 0, 19, 6, "iris")
    s.lathe("Mortar", 7, 0, [(19, 4), (24, 6), (26, 6)], "lime", 8)
    s.beam("Pestle", (7, 0, 25), (12, 0, 33), 3, 3, "base")


def garden_wall(s, plan):
    """Low limestone surround. Keep the centre of the walk open to road 05."""
    # Cubic spans in the workshop plan run from one gatepost to the other.
    # The east return follows the side of the bench, inside the existing tree.
    spans = [
        ((15, -95), (-30, -111), (-74, -97), (-94, -60)),
        ((-94, -60), (-122, -9), (-120, 46), (-86, 65)),
        ((-86, 65), (-34, 94), (31, 79), (68, 55)),
        ((68, 55), (99, 35), (157, -14), (83, -62)),
    ]
    s.frame = plan
    for span in spans:
        a, b, c, d = map(Vector, span)
        sections = []
        for i in range(13):
            t = i / 12
            u = 1 - t
            centre = a * u**3 + 3 * b * u * u * t + 3 * c * u * t * t + d * t**3
            tangent = ((b - a) * u * u + 2 * (c - b) * u * t + (d - c) * t * t).normalized()
            normal = Vector((-tangent.y, tangent.x))
            sections.append((centre, normal))
        for name, low, high, width, colour in (
            ("Yard wall", -2, 10, 5, "sand"),
            ("Coping stone", 10, 13, 6, "ivory"),
        ):
            profile = [(-width / 2, low), (width / 2, low), (width / 2, high), (-width / 2, high)]
            loops = [[(*(p + n * offset), z) for offset, z in profile] for p, n in sections]
            s.rings(name, loops, colour, 0.3)
    for x, y in (spans[0][0], spans[-1][-1]):
        s.box("Gate pier", x, y, -2, 9, 9, 18, "base")
        s.box("Gate cap", x, y, 16, 11, 11, 3, "lime", 0.6)


def elbow(s):
    plan = move(12, 5) @ yaw(-20)
    wings(s, plan)
    tower(s, plan)
    distiller(s, plan)
    bench(s, plan)
    paving(
        s,
        [
            (-10, 76, 106),
            (-21, -10, 106),
            (-32, -12, 102),
            (-43, -18, 83),
            (-54, -70, 76),
            (-65, -73, 74),
            (-76, -71, 16),
            (-76, 38, 69),
            (-87, 42, 64),
            (-98, 42, 60),
        ],
        plan,
    )
