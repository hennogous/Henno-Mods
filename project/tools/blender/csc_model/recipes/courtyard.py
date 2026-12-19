"""Broad courtyard shade for the Apothecaries Blender study.

Return local panel geometry using the existing Herbalist paint swatches.
The caller owns atlas placement, baking and attachment transforms.
"""

from math import cos, pi, sin

from .herbalist import H, T, Part, swatch


def _bough(part, sections):
    rows = []
    for x, y, z, radius in sections:
        ring = [
            (x + radius * cos(a), y + radius * sin(a), z)
            for a in (i * 2 * pi / 6 for i in range(6))
        ]
        rows.append(ring + ring[:1])
    part.patch(rows, T.OAK)


def _crown(part, centre, radius, depth, rise, phase):
    """Undulate the leaf masses so the rim breaks up against pale ground."""
    x, y, z = centre
    rows = []
    for height, spread in ((-0.58, 0.13), (-0.29, 1), (0.57, 0.79), (1, 0.16)):
        ring = []
        for i in range(8):
            a = i * pi / 4 + phase
            r = spread * (1 + 0.10 * cos(3 * a) + 0.07 * sin(5 * a))
            h = height + 0.19 * spread * sin(3 * a + phase)
            ring.append((x + radius * r * cos(a), y + depth * r * sin(a), z + rise * h))
        rows.append(ring + ring[:1])
    # Keep the painted flowers on the low beds. A quieter green under the
    # folded edge leaves makes the tree readable next to the blue well.
    part.patch(rows, H.FOLIAGE, rect=swatch(0 if z < 44 else 1))
    # Close the top and underside so the canopy also reads from above.
    for ring, flip in ((rows[-1], False), (rows[0], True)):
        part.patch(
            [ring[0:3], [ring[7], (x, y, ring[1][2]), ring[3]], ring[6:3:-1]],
            H.FOLIAGE,
            rect=swatch(0 if flip else 1),
            flip=flip,
        )
    # A few overhanging leaves carry the bright edge at game distance.
    for i in range(5):
        a = phase + 2 * pi * i / 5
        blade = []
        for span, width, h in (
            (0.42, 0.05, 0.86),
            (0.84, 0.23, 0.61),
            (1.17, 0.025, -0.02),
        ):
            blade.append(
                [
                    (
                        x + radius * (span * cos(a) - side * width * sin(a)),
                        y + depth * (span * sin(a) + side * width * cos(a)),
                        z + rise * h,
                    )
                    for side in (-1, 1)
                ]
            )
        part.patch(blade, H.FOLIAGE, rect=swatch(1 + int(z > 44 and i % 2)), flip=True)


def shade_tree():
    """Fork away from the well, leaving a clear view under the branches."""
    part = Part()
    _bough(
        part,
        [(0, 0, -5, 6), (-2, 0, 8, 4), (4, 0, 21, 3.8), (1, 2, 33, 3), (6, 3, 50, 2)],
    )
    _bough(part, [(3, 0, 17, 3), (10, 0, 27, 2.5), (22, -2, 35, 2), (24, -2, 40, 1.5)])
    _bough(part, [(2, 1, 24, 3), (-11, -1, 30, 2.3), (-16, -2, 42, 1.4)])
    _bough(part, [(2, 2, 27, 2.6), (-3, 14, 33, 2), (-4, 17, 42, 1.2)])
    _crown(part, (22, -1, 39), 15, 14, 13, 0.6)
    _crown(part, (-14, -2, 41), 17, 16, 14, 0.2)
    _crown(part, (-2, 15, 43), 18, 14, 15, 0.4)
    _crown(part, (5, -9, 47), 17, 14, 14, 0.8)
    _crown(part, (5, 3, 54), 17, 14, 14, 0.1)
    return part
