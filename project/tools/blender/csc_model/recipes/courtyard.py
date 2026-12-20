"""Archived custom shade study. Live yards use CSC_ALL_Forest TileBases.

Return local panel geometry using the existing Herbalist paint swatches.
Run the local AO bake on the tree alone before applying tree_quarter_uvs.
The old 192px AO region is free again in the live Quarter atlas.
"""

from math import cos, pi, sin

from .herbalist import H, T, Part


def tree_quarter_uvs(mesh):
    """Keep the original 320px bed and shade bake intact on the 1024px atlas."""
    if mesh.get("garden_quadrant"):
        raise ValueError("Already in Quarter atlas space")
    for uv in mesh.uv_layers["UV1"].data:
        uv.uv = (0.5 * uv.uv.x, 0.5 + 0.5 * uv.uv.y)
    # The tree occupies [320,512) × [0,192) from the top left on disk.
    for uv in mesh.uv_layers["UV2"].data:
        uv.uv = ((320 + 192 * uv.uv.x) / 1024, (832 + 192 * uv.uv.y) / 1024)
    mesh["garden_quadrant"] = True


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
    for height, spread in ((-0.71, 0.20), (-0.14, 1), (0.64, 0.83), (1, 0.31)):
        ring = []
        for i in range(8):
            a = i * pi / 4 + phase
            r = spread * (1 + 0.14 * cos(3 * a) + 0.06 * sin(5 * a))
            h = height + 0.13 * spread * sin(3 * a + phase)
            ring.append((x + radius * r * cos(a), y + depth * r * sin(a), z + rise * h))
        rows.append(ring + ring[:1])
    # Sample the dark green ramp within the first foliage swatch. Leave
    # its light end for the higher lobes that catch the sun.
    top = 0.39 if z > 44 else 0.30
    part.patch(rows, H.FOLIAGE, rect=(0.025, 0.026, 0.17, top))
    # Close the top and underside so the canopy also reads from above.
    for ring, flip in ((rows[-1], False), (rows[0], True)):
        part.patch(
            [ring[0:3], [ring[7], (x, y, ring[1][2]), ring[3]], ring[6:3:-1]],
            H.FOLIAGE,
            rect=(0.025, 0.03, 0.17, 0.10) if flip else (0.025, top - 0.06, 0.17, top),
            flip=flip,
        )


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
    # Stagger the fork heights and lobes. The dark notches between them
    # survive reduction to gameplay size without radiating leaf cards.
    _crown(part, (23, -2, 39), 14, 13, 12, 0.6)
    _crown(part, (-16, -2, 45), 16, 16, 15, 0.2)
    _crown(part, (-4, 15, 43), 17, 14, 14, 0.4)
    _crown(part, (6, -11, 45), 13, 13, 12, 0.8)
    _crown(part, (1, 4, 53), 17, 14, 16, 0.1)
    return part
