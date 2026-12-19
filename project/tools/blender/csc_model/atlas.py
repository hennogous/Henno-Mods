"""Shared geometry and raster contract. Importable without Blender or Pillow."""

from enum import IntEnum

GRID = 4
TILE = 512
BORDER = 16
INNER = TILE - 2 * BORDER
# Match the 110-unit benchmark's 8.5/256 inset on a 512 px tile.
INSET = (BORDER + 1) / TILE


class Tile(IntEnum):
    WALL = 0
    ROOF = 1
    OAK = 2
    COURSES = 3
    ARCHES = 4
    DOOR = 5
    CUT = 6
    ROUGH = 7
    IRON = 8
    BOUND = 9
    WHEEL = 10
    LOFT = 11
    LEATHER = 12
    CAP = 13
    ROPE = 14
    TRIM = 15


# Slots replaced only on the Herbalist sheet.
class Herb(IntEnum):
    PLASTER = 0
    SQUARE = 4
    PORCELAIN = 6
    WICKER = 7
    LEAVES = 10
    AWNING = 12
    FOLIAGE = 14
    POTTERY = 15


NAMES = {"stonecutter": "Stoneworks", "herbalist": "Herbalist"}
