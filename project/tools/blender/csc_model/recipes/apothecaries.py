"""Local prop masters for the Apothecaries garden.

Keep the Herbalist patch UVs while authoring. After the joint AO unwrap
(shade first, bed second), map the two masters into the current Quarter
atlas once. Existing ASTs own repeated placements and the state bindings.
"""

from .herbalist import Part, drying_bunch, sprig, H, T


def shade():
    g = Part()
    # The linen sags between supports. Leave clearance at the -4 fold and
    # across the middle of the rear rail. Keep the hanging rail at Z 31.
    drop = 1.6
    for s in (-1, 1):
        g.post(s * 26, 4, -4, 4, 5, 43 - drop, T.OAK, taper=0.77, shift=(s * 1.1, 0))
        g.post(s * 26, -7, -4, 3.8, 4, 37, T.OAK, taper=0.84)
        g.beam((s * 26, -13, 32.4 - drop), (s * 26, 10, 40.5 - drop),
               2.6, 2.7, T.OAK, axis=(1, 0, 0))
    g.beam((-30, -7, 31), (30, -7, 31), 3.7, 3.7, T.OAK)
    g.beam((-29, 4, 37.5 - drop), (29, 4, 37.5 - drop), 3, 3, T.OAK)
    for i, (length, hue) in enumerate([(14, 0), (17, 1), (13, 2), (16, 0), (15, 1)]):
        drying_bunch(
            g, -19.8 + i * 9.9, -7, 31, length, 4.6, hue, 1.3 if i % 2 else -1.3
        )
    # A scalloped, tensioned linen roof with a turned front hem.
    rows = []
    for y, z in [(-14, 31), (-14, 35), (-4, 36.3), (11, 44.4)]:
        rows.append(
            [
                (x, y, z - (1 - (x / 32) ** 2) * 1.85 + (0.6 if abs(x) == 16 else 0))
                for x in (-32, -16, 0, 16, 32)
            ]
        )
    g.patch(rows, H.AWNING)
    g.post(0, 0, -3, 44, 13, 11, T.BOUND, H.LEAVES, taper=1.04)
    return g


def bed():
    g = Part()
    g.post(0, 0, -4, 54, 22, 10, T.OAK, H.LEAVES, taper=1.025, cap=False)
    for x in (-25, 25):
        for y in (-10, 10):
            g.post(x, y, -4, 3.6, 3.4, 13, T.OAK, taper=0.81)
    for i, x in enumerate((-16, 0, 16)):
        z = (11, 13, 11)[i]
        g.patch(
            [
                [
                    (x + dx, y, 6 + (z - 6) * a * b)
                    for dx, a in [(-9.24, 0.19), (0, 1), (9.24, 0.19)]
                ]
                for y, b in [(-11.27, 0), (0, 1), (11.27, 0)]
            ],
            H.LEAVES,
        )
        sprig(g, (x, -0.4, z - 3), 9 if i != 1 else 11, 5)
    return g


def quarter_uvs(mesh):
    """Apply once to fresh panel UVs before CN6 export. Reserve the top-left AO block."""
    if mesh.get("garden_quadrant"):
        raise ValueError("Already in Quarter atlas space")
    for uv in mesh.uv_layers["UV1"].data:
        uv.uv = (0.5 * uv.uv.x, 0.5 + 0.5 * uv.uv.y)
    for uv in mesh.uv_layers["UV2"].data:
        uv.uv = (uv.uv.x * 0.3125, 1 - 0.3125 + uv.uv.y * 0.3125)
    mesh["garden_quadrant"] = True
