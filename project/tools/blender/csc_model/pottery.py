"""Revolved surfaces and octagonal caps with explicit UV seams, for panel meshes."""

from math import cos, pi, sin


def ring(x, y, r, z, sides=8):
    if r <= 0 or sides < 3:
        raise ValueError("A ring needs a positive radius and at least three sides")
    points = [
        (x + r * cos((i + 0.5) * 2 * pi / sides), y + r * sin((i + 0.5) * 2 * pi / sides), z)
        for i in range(sides)
    ]
    return points + points[:1]


def turn(part, x, y, profile, tile, *, sides=8, rect=(0, 0, 1, 1)):
    """Trace an outer wall upwards and optionally return down its hollow inside."""
    part.patch([ring(x, y, r, z, sides) for r, z in profile], tile, rect=rect)


def lid(part, x, y, z, r, tile, *, rect=(0, 0, 1, 1), bottom=False):
    """Cover an eight-sided rim with a 3x3 grid. Use the same angle as turn()."""
    p = ring(x, y, r, z)
    part.patch(
        [[p[5], p[6], p[7]], [p[4], (x, y, z), p[0]], [p[3], p[2], p[1]]],
        tile,
        rect=rect,
        flip=bottom,
    )
