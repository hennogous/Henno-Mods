"""Tile positions shared by the Herbalist, its leaves and the donkey approach."""
import math

# Original recipe and gait datum. The 03 AE placement is now baked into
# the exported vertices, including both door sets, rather than the base.
DESIGN_ORIGIN = (18, -162)
ORIGIN = (18, -179.96036)
DESIGN_STORAGE = (-31.39355, 167.99297)
STORAGE = (-32.07260, 166.31338)
YAW = 11
# 48 and 76 are the design-space floor and eave. Match the Wind Mill house.
SCALE = .78
GATE_X = -45
DOOR_SHIFT = GATE_X + 36


def yard(x, y, angle):
    """Keep offsets from the original 16-degree layout in its local frame."""
    delta = YAW - 16
    c, s = math.cos(math.radians(delta)), math.sin(math.radians(delta))
    dx, dy = x - DESIGN_ORIGIN[0], y - DESIGN_ORIGIN[1]
    scale = 1 if (x, y) == (18, -254) else SCALE
    anchor = DESIGN_ORIGIN if (x, y) == (18, -254) else ORIGIN
    return (anchor[0] + scale*(c*dx - s*dy), anchor[1] + scale*(s*dx + c*dy)), angle + delta
