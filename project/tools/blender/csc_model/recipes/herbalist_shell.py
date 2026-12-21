"""Shared unfinished/damaged Herbalist. The open corner faces the work yard."""

from ..architecture import Part, roof_strip
from ..atlas import Herb as H
from ..atlas import Tile as T
from .herbalist import ROOF_SPAN, align_timber, ground_storey, loop, openings


def loft_remnant(g):
    """Keep the near corner high enough to screen the smoke on the loft floor."""
    # Follow the intact taper. The high west jamb shelters the hearth while the
    # lower break across the old drying bay reveals joists on the yard side.
    foot = loop(33, 30, 8, 48)
    eaves = loop(30, 27, 7, 76)
    heights = (70, 51, 51, 71, 72, 74, 74, 70)
    def point(side, fraction, height, inside=False):
        rise = (height - 48) / 28
        scale = 0.88 if inside else 1
        xy = []
        for axis in (0, 1):
            def at(i):
                return foot[i][axis] * (1 - rise) + eaves[i][axis] * rise

            xy.append(scale * ((1 - fraction) * at(side) + fraction * at((side + 1) % 8)))
        return (*xy, height)

    def wall(side, u, v, h, k, tile):
        a, b = point(side, u, h), point(side, v, k)
        c, d = point(side, u, h, True), point(side, v, k, True)
        rect = (u, .26, v, .96)
        g.quad(point(side, u, 48), point(side, v, 48), b, a, tile, rect=rect)
        g.quad(point(side, u, 48, True), point(side, v, 48, True), d, c,
               tile, rect=rect, flip=True)
        g.quad(a, b, d, c, T.COURSES)

    # The intact bay and vents are painted. A broken wall must instead have
    # a real opening, so no clipped glass or hanging herbs survive the break.
    for side, h in enumerate(heights):
        k = heights[(side + 1) % 8]
        if side % 2:
            wall(side, 0, 1, h, k, T.OAK)
            continue
        u = .18 if side == 0 else .32
        v = 1 - u
        left = (71, 52, 72, 73)[side // 2]
        right = (54, 60, 73, 71)[side // 2]
        wall(side, 0, u, h, left, H.PLASTER)
        wall(side, v, 1, right, k, H.PLASTER)
        wall(side, u, v, 52, 52, H.PLASTER)
        # Recessed timber jambs close the wall thickness. The yard-side
        # window has lost one jamb and the lintel with the awning.
        for edge, height in ((u, left), (v, right)):
            if side == 0 and edge == v:
                height = 70
            if height > 52:
                g.beam(point(side, edge, 51), point(side, edge, height), 3.4, 4, T.OAK)
        axis = (0, 1, 0) if side in (0, 4) else (1, 0, 0)
        for z in {0: (53, 69), 2: (53,), 4: (53, 68), 6: (53, 68)}[side]:
            g.beam(point(side, u, z), point(side, v, z), 4, 3, T.OAK, axis=axis)


def shell():
    g = Part()
    ground_storey(g)
    openings(g)
    loft_remnant(g)
    # The loft floor remains visible through the broken east wall.
    for i, x in enumerate(range(-30, 31, 6)):
        end = -21 if abs(x) == 30 else (-28, -29, -26)[i % 3]
        g.beam((x, end, 47), (x, 22 if abs(x) == 30 else 29, 47),
               6.05, 2, T.OAK, axis=(1, 0, 0))
    for x, y, height in [(-27, -23, 73), (-27, 22, 76), (25, 22, 74),
                         (26, -23, 52), (-5, 23, 75)]:
        g.beam((x, y, 46), (x * 0.94, y * 0.94, height), 4, 4, T.OAK)
    g.beam((-29, 21, 74), (28, 21, 74), 5, 5, T.BOUND)
    g.beam((-27, -23, 71), (-26, 22, 74), 4, 4, T.OAK, axis=(1, 0, 0))
    g.beam((25, 22, 71), (3, 22, 47), 3, 3, T.OAK)
    # Rear roof course on its surviving rafters. The ridge ends short of
    # the missing right slope. Front rafters stop at different lengths.
    for x in (-21, -5, 11):
        g.beam((x, 27, 74), (x * 0.55, 1, 101), 4, 4, T.OAK, axis=(1, 0, 0))
    g.beam((-13, 1, 101), (10, 1, 101), 4, 5, T.OAK)
    for x, y in [(-12, -22), (1, -8)]:
        g.beam((x, 1, 101), (x * 1.65, y, 101 + y), 4, 4, T.OAK, axis=(1, 0, 0))
    g.beam((-29, 28, 76), (20, 28, 76), 5, 4, T.OAK)
    roof_strip(g, [[(19, 35, 80), (-28, 35, 80)], [(15, 29, 82), (-23, 29, 82)],
                   [(8, 12, 99), (-12, 12, 99)], [(7, 9, 102), (-10, 9, 102)]],
               T.ROOF, ROOF_SPAN)
    # The awning and drying rack lose the cloth, trays, plants and jars.
    # Keep only their structural timbers and leave the delivery lane clear.
    for x, y, h in [(36, -26, 36), (36, 10, 50), (77, 10, 42),
                    (77, -26, 14), (100, -26, 8)]:
        g.beam((x, y, -4), (x, y, h), 4.4, 4.4, T.BOUND)
    g.beam((30, 10, 49), (81, 10, 41), 4, 4, T.OAK)
    g.beam((36, 10, 47), (36, -26, 34), 4, 4, T.OAK, axis=(1, 0, 0))
    g.beam((76, -26, 12), (104, -26, 5), 4, 4, T.OAK)
    return align_timber(g)
