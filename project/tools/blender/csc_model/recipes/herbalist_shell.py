"""Shared unfinished/damaged Herbalist. The open corner faces the work yard."""

from ..architecture import Part, roof_strip
from ..atlas import Herb as H
from ..atlas import Tile as T
from .herbalist import ROOF_SPAN, align_timber, footings, ground_storey, loop, openings, service_opening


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


def roof_frame(g, corner):
    """Seat the surviving hip and rear slope. Leave the work yard open."""
    # The rear course runs from y=29, z=82 to y=9, z=102. Its underside
    # sits on the sloped faces of the rafters, not on their centrelines.
    g.beam((-29, 27, 75.5), (20, 27, 75.5), 6, 6, T.OAK)
    # The upper edge meets the 45-degree tile plane three units above
    # the centreline. Taper away beneath it to avoid coplanar faces.
    head_scale = 3 * 2**0.5 / 4
    for x in (-21, -5, 11):
        g.beam((x, 29, 79), (x * 0.55, 9, 99), 4, 4, T.OAK,
               scale=head_scale, axis=(1, 0, 0))
    # A short ridge under the last row of tiles. The hip runs to the
    # head of the surviving corner post, clear of the drying-bay lintel.
    ridge = (-12, 8, 99)
    g.beam((-13, 8, 99), (10, 8, 99), 4, 4, T.OAK)
    # Sink the cut end into the post so the high edge also has a seat.
    g.beam(ridge, (corner[0], corner[1], corner[2] - 1.5), 4, 4, T.OAK, axis=(1, 0, 0))
    g.beam((-27, 32, 78.5), (18, 32, 78.5), 6, 3, T.OAK)
    roof_strip(g, [[(19, 35, 80), (-28, 35, 80)], [(15, 29, 82), (-23, 29, 82)],
                   [(8, 12, 99), (-12, 12, 99)], [(7, 9, 102), (-10, 9, 102)]],
               T.ROOF, ROOF_SPAN)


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

    def post(x, y, height):
        head = (x * 0.94, y * 0.94, height)
        g.beam((x, y, 46), head, 4, 4, T.OAK)
        return head

    corner = post(-27, -23, 73)
    for x, y, height in [(-27, 22, 76), (25, 22, 74), (26, -23, 52), (-5, 23, 75)]:
        post(x, y, height)
    g.beam((-29, 21, 74), (28, 21, 74), 5, 5, T.BOUND)
    g.beam((-27, -23, 71), (-26, 22, 74), 4, 4, T.OAK, axis=(1, 0, 0))
    g.beam((25, 22, 71), (3, 22, 47), 3, 3, T.OAK)
    roof_frame(g, corner)
    # The awning and drying rack lose the cloth, trays, plants and jars.
    # Keep only their structural timbers and leave the delivery lane clear.
    for x, y, h in [(36, -26, 36), (36, 10, 50), (77, 10, 42),
                    (77, -26, 14), (100, -26, 8)]:
        g.beam((x, y, -4), (x, y, h), 4.4, 4.4, T.BOUND)
    g.beam((30, 10, 49), (81, 10, 41), 4, 4, T.OAK)
    g.beam((36, 10, 47), (36, -26, 34), 4, 4, T.OAK, axis=(1, 0, 0))
    g.beam((76, -26, 12), (104, -26, 5), 4, 4, T.OAK)
    footings(g, damaged=True)
    service_opening(g)
    return align_timber(g)
