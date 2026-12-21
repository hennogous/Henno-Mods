"""Street-facing timber bays. The front is -Y, the roof ridge runs along Y."""

from .panels import roof_courses


def pitched_side(
    surface,
    fascia,
    x,
    front,
    back,
    run,
    eave,
    rise,
    roof_tile,
    edge_tile,
    *,
    kick=0,
    sag=0,
    thickness=3,
):
    """Cover one side from a signed eave offset to the high line at x.

    The same section works for either half of a gable or a lower lean-to.
    Build the bargeboards from the actual slope changes. This leaves the
    front open for a truss, rendered wall or recessed commercial bay.
    """
    if back <= front or not run or thickness <= 0:
        raise ValueError("Check roof depth, run and thickness")
    rows = roof_courses(back - front, abs(run), eave, rise, kick=kick, sag=sag)
    side = 1 if run > 0 else -1
    grid = [[(x - side * v, (front + back) * 0.5 + u, z) for u, v, z in row] for row in rows]
    surface.patch(grid, roof_tile, flip=side < 0)
    under = [[(a, b, c - thickness) for a, b, c in row] for row in grid]
    surface.patch(under, roof_tile, flip=side > 0)
    for a, b in zip(grid, grid[1:]):
        for i in (0, -1):
            fascia.beam(a[i], b[i], thickness + 1, thickness + 1, edge_tile)
    for a, b in zip(grid[0], grid[0][1:]):
        fascia.beam(a, b, thickness + 1, thickness, edge_tile, axis=(1, 0, 0))


def timber_bay(frame, x, y, sill, width, clear_height, section, tile, *, brace):
    """Two uprights with a supported lintel and a pair of knee braces.

    Width is measured between post centres. The clear height stops at
    the underside of the lintel. Braces meet the centres of both members.
    """
    if section <= 0 or width <= section or not 0 < brace < min(width / 2, clear_height):
        raise ValueError("Invalid bay or brace size")
    z = sill + clear_height
    frame.post(x, y, z, width + 2 * section, section, section, tile, bottom=True)
    for sign in (-1, 1):
        p = x + sign * width / 2
        frame.post(p, y, sill, section, section, clear_height, tile)
        frame.beam(
            (p, y, z - brace),
            (p - sign * brace, y, z + section / 3),
            section * 0.85,
            section * 0.75,
            tile,
        )
