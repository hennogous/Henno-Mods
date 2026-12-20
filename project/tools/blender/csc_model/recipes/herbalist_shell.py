"""Shared unfinished/damaged Herbalist. The open corner faces the work yard."""

from ..architecture import Part, octagon, tier
from ..atlas import Herb as H
from ..atlas import Tile as T
from .herbalist import align_timber


def loft_remnant(g):
    """Keep the near corner high enough to screen the smoke on the loft floor."""
    # Follow the intact taper. The high west jamb shelters the hearth while the
    # lower break across the old drying bay reveals joists on the yard side.
    foot = octagon(0, 0, 33, 30, 8, 48)
    eaves = octagon(0, 0, 30, 27, 7, 76)
    heights = (70, 51, 51, 71, 72, 74, 74, 70)
    breaks = {
        0: [(0.23, 71), (0.32, 66), (0.53, 65), (0.57, 57), (0.78, 55)],
        2: [(0.28, 52), (0.42, 59), (0.64, 60), (0.74, 69)],
        6: [(0.32, 73), (0.42, 66), (0.59, 64), (0.67, 69)],
    }

    def point(side, fraction, height, inside=False):
        rise = (height - 48) / 28
        scale = 0.88 if inside else 1
        xy = []
        for axis in (0, 1):
            def at(i):
                return foot[i][axis] * (1 - rise) + eaves[i][axis] * rise

            xy.append(scale * ((1 - fraction) * at(side) + fraction * at((side + 1) % 8)))
        return (*xy, height)

    for side in range(8):
        profile = [(0, heights[side]), *breaks.get(side, []), (1, heights[(side + 1) % 8])]
        for (u, h), (v, k) in zip(profile, profile[1:]):
            a, b = point(side, u, h), point(side, v, k)
            c, d = point(side, u, h, True), point(side, v, k, True)
            # Use only the plain upper plaster. The ground-storey frieze stops
            # below the sill. Keep a solid return along every exposed edge.
            tile = T.OAK if side % 2 else H.PLASTER
            rect = (u, 0.26, v, 0.96)
            g.quad(point(side, u, 47), point(side, v, 47), b, a, tile, rect=rect)
            g.quad(point(side, u, 47, True), point(side, v, 47, True), d, c,
                   tile, rect=rect, flip=True)
            g.quad(a, b, d, c, T.COURSES)


def shell():
    g = Part()
    base = octagon(0, 0, 35, 32, 8, -5)
    foot = octagon(0, 0, 34, 31, 8, 11)
    tier(g, [base, foot], T.COURSES)
    # Keep the threshold and masonry, with a boarded timber door.
    g.post(-13, -35, 0, 23, 8, 2, T.COURSES)
    g.post(-13, -32, 1, 17, 1, 33, T.DOOR)
    for x in (-22, -4):
        g.beam((x, -32, 0), (x, -32, 37), 3.7, 4, T.OAK, False)
    g.beam((-25, -32, 35), (0, -32, 35), 6, 5, T.OAK)
    top = octagon(0, 0, 33, 30, 8, 45)
    tier(g, [foot, top], [H.PLASTER, T.OAK, H.PLASTER, T.OAK,
                          H.PLASTER, T.OAK, H.SQUARE, T.OAK])
    tier(g, [top, octagon(0, 0, 34, 31, 9, 47)], T.OAK)
    loft_remnant(g)
    # The loft floor remains visible through the broken east wall.
    for i, x in enumerate(range(-30, 31, 6)):
        end = -21 if abs(x) == 30 else (-28, -29, -26)[i % 3]
        g.beam((x, end, 46), (x, 22 if abs(x) == 30 else 29, 46),
               6.05, 2, T.OAK, axis=(1, 0, 0))
    for x, y, height in [(-27, -23, 73), (-27, 22, 76), (25, 22, 74),
                         (26, -23, 52), (-5, 23, 75)]:
        g.beam((x, y, 46), (x * 0.94, y * 0.94, height), 4, 4, T.OAK)
    g.beam((-29, 21, 74), (28, 21, 74), 5, 5, T.BOUND)
    g.beam((-27, -23, 71), (-26, 22, 74), 4, 4, T.OAK, axis=(1, 0, 0))
    g.beam((-14, -30, 48), (-14, -28, 73), 3.4, 4, T.OAK)
    g.beam((-17, -30, 54), (12, -30, 54), 4, 3, T.OAK)
    g.beam((25, 22, 71), (3, 22, 47), 3, 3, T.OAK)
    # Rear roof course on its surviving rafters. The ridge ends short of
    # the missing right slope. Front rafters stop at different lengths.
    for x in (-21, -5, 11):
        g.beam((x, 27, 71), (x * 0.55, 1, 91), 4, 4, T.OAK, axis=(1, 0, 0))
    g.beam((-15, 1, 91), (10, 1, 91), 4, 5, T.OAK)
    for x, y in [(-12, -22), (1, -8)]:
        g.beam((x, 1, 91), (x * 1.65, y, 91 + y * 0.70), 4, 4, T.OAK, axis=(1, 0, 0))
    g.beam((-32, 28, 74), (20, 28, 74), 5, 4, T.OAK)
    g.patch([[(19, 30, 75), (-32, 30, 75)], [(9, 0, 94), (-16, 0, 94)]], T.ROOF)
    # The awning and drying rack lose the cloth, trays, plants and jars.
    # Keep only their structural timbers and leave the delivery lane clear.
    for x, y, h in [(36, -26, 36), (36, 10, 50), (77, 10, 42),
                    (77, -26, 14), (100, -26, 8)]:
        g.beam((x, y, -4), (x, y, h), 4.4, 4.4, T.BOUND)
    g.beam((30, 10, 49), (81, 10, 41), 4, 4, T.OAK)
    g.beam((36, 10, 47), (36, -26, 34), 4, 4, T.OAK, axis=(1, 0, 0))
    g.beam((76, -26, 12), (104, -26, 5), 4, 4, T.OAK)
    return align_timber(g)
