"""Apothecary massing study. Swatches are temporary, with no export UV contract.

In Blender call shop() and handcart() on separate Study instances. Iterate
parts.items() for (collection, swatch) keys and call part.mesh(name) for
each value. Parent each assembly to its own pivot. The cart is stationary
and belongs only to the Surgeon variant. Both use the same shop.
"""

from collections import defaultdict
from math import cos, pi, sin

from ..architecture import Part
from ..pottery import turn, lid
from ..shopfront import pitched_side, timber_bay

# Blender XY and yaw in degrees on the saved Classical 03 base.
SHOP_POSE = (-184, -12, 18)
CART_POSE = (-120, -71, -49)


class Study:
    def __init__(self):
        self.group = "Study"
        self.parts = defaultdict(Part)

    def material(self, name):
        return self.parts[self.group, name]

    def block(self, name, x, y, z, w, d, h, **kwargs):
        self.material(name).post(x, y, z, w, d, h, 0, bottom=True, **kwargs)

    def beam(self, name, a, b, size, depth=None, **kwargs):
        self.material(name).beam(a, b, depth or size, size, 0, **kwargs)

    def vessel(self, x, y, z, size=1, *, hanging=False):
        # Distinct shoulder and foot keep the cobalt band legible in shadow.
        def band(name, *profile):
            turn(self.material(name), x, y, [(r * size, z + h * size) for h, r in profile], 0)

        band("milk", (0, 4), (2, 5.3), (4, 5.6))
        band("cobalt", (4, 5.6), (7.5, 5.6))
        band("milk", (7.5, 5.6), (10, 5.8), (11.8, 3.8))
        band("ochre", (11.8, 3.8), (12, 4.65), (13, 4.65), (14, 1.4))
        lid(self.material("ochre"), x, y, z + 14 * size, 1.4 * size, 0)
        if hanging:
            lid(self.material("milk"), x, y, z, 4 * size, 0, bottom=True)

    def shop(self):
        block, beam = self.block, self.beam
        self.group = "01   Dispensary"
        block("stone", 0, 0, -6, 74, 69, 13, taper=0.98)
        block("lime", 0, 9, 7, 71, 48, 65)
        block("shadow", 0, -15.6, 7, 64, 2, 63)
        for s in (-1, 1):
            block("lime", s * 33.5, -24, 7, 4, 18, 65)
            block("oak", s * 33, 30, 7, 5, 6, 65)
            block("oak", s * 34, -1, 68, 5, 69, 5)
            block("stone", s * 32, -32, 0, 9, 10, 14)
        timber_bay(self.material("oak"), 0, -32, 14, 64, 54, 6, 0, brace=12)
        block("honey", 0, -35.2, 68, 73, 1.8, 3)

        self.group = "02   Gable"
        for s in (-1, 1):
            pitched_side(
                self.material("roof"),
                self.material("trim"),
                0,
                -40,
                40,
                44 * s,
                66,
                46,
                0,
                0,
                kick=6,
                sag=2,
                thickness=3.5,
            )
            for y in (-37, 37):
                beam("oak", (s * 37, y, 68), (0, y, 106), 5, 6)
                beam("oak", (s * 33, y, 70), (s * 16, y, 87), 4, 5)
            beam("trim", (0, 0, 111), (0, s * 43, 113.5), 5, 6, axis=(1, 0, 0))
        for y in (-32, 32):
            # The shallow bevel at the apex lives inside the ridge cap.
            self.material("lime").patch(
                [[(-36, y, 72), (36, y, 72)], [(-1, y, 109), (1, y, 109)]], 0, flip=y > 0
            )
            block("oak", 0, y - 3, 72, 5, 5, 35)
            block("oak", 0, y, 70, 72, 5, 3)
        for s in (-1, 1):
            beam("honey", (s * 1, -36, 72), (s * 15, -36, 87), 3.7)
            block("dark", s * 7.2, -33.5, 84, 8, 2, 7)
        block("honey", 0, -36, 81.5, 26, 4, 3)
        block("trim", 0, -42, 109, 8, 5, 8)
        block("ochre", 0, -44.7, 111, 3, 1, 3)
        self.group = "03   Counter and shelves"
        block("oak", 0, -33, 6, 57, 9, 13)
        block("honey", 0, -38, 8, 51, 1.3, 9)
        for x in (-24, 0, 24):
            block("oak", x, -38.7, 7, 2.4, 1.4, 11)
        block("dark", 0, -33, 18, 60, 14, 2)
        block("honey", 0, -33, 20, 61, 15, 2)
        block("stone", 0, -41, 0, 53, 9, 4)
        block("stone", 0, -48, 0, 49, 6, 2)
        for z in (18, 37):
            block("honey", 0, -22.3, z, 60, 12, 2.4)
        for x, scale in [(-21, 1.04), (-7, 1.12), (7, 1.03), (20, 0.93)]:
            self.vessel(x, -22.3, 39.4, scale)
        for x, scale in [(-20, 1), (-6, 1.05), (8, 0.81)]:
            self.vessel(x, -22, 20.4, scale)
        # Keep the working surface open beside the little balance.
        block("brass", 16, -36, 22, 10, 5, 2)
        block("brass", 16, -36, 21, 1.6, 1.6, 18)
        block("brass", 16, -36, 35, 20, 1.6, 1.6)
        for x in (8, 24):
            for s in (-1, 1):
                beam("brass", (x, -36, 35), (x + s * 3.4, -36, 27), 0.55)
            turn(self.material("brass"), x, -36, [(1, 25), (4.1, 27), (4.1, 28)], 0)
            lid(self.material("ochre"), x, -36, 28, 4.1, 0)

        self.group = "04   Private stair and loft"
        block("stone", 55, 4, -5, 43, 56, 14, taper=0.98)
        block("lime", 55, 4, 9, 41, 54, 46)
        for x in (37, 74):
            for y in (-22, 29):
                block("oak", x, y, 8, 4, 5, 50)
        block("oak", 56, 4, 35, 43, 57, 4)
        # The lean-to slopes away from the truss, with a full-height loft
        # window visible between the plate and the overhanging gutter.
        for y in (-23, 31):
            self.material("lime").patch(
                [[(35, y, 55), (75.5, y, 55)], [(35, y, 70), (75.5, y, 59)]], 0, flip=y > 0
            )
        self.material("lime").quad(
            (75.5, -23, 55), (75.5, 31, 55), (75.5, 31, 59), (75.5, -23, 59), 0
        )
        pitched_side(
            self.material("roof"),
            self.material("trim"),
            34,
            -29,
            36,
            49,
            58,
            14,
            0,
            0,
            kick=2,
            sag=1,
        )
        block("dark", 56, -24, 5, 24, 4, 29)
        block("honey", 56, -26.2, 6, 19, 1, 24)
        for x in (46, 66):
            block("oak", x, -27, 5, 2, 2, 27)
        for z in (9, 25):
            block("oak", 56, -27, z, 19, 1.5, 2)
        block("brass", 62, -28, 16, 2, 2, 2)
        block("stone", 56, -30, 0, 29, 9, 5)
        block("stone", 56, -37, 0, 32, 5, 2.5)
        block("oak", 56, -24, 41, 23, 3, 16)
        block("dark", 56, -25.6, 43, 19, 1, 12)
        block("honey", 56, -26.4, 48, 20, 1.8, 1.6)
        block("honey", 56, -26.5, 43, 2, 2, 12)
        block("honey", 56, -26.5, 40, 27, 5, 3)
        block("oak", 55, -23, 57, 41, 5, 2)
        beam("oak", (36, -24, 56), (36, -53, 56), 3.4, axis=(1, 0, 0))
        beam("oak", (36, -32, 45), (36, -46, 56), 2.6, axis=(1, 0, 0))
        block("brass", 36, -50, 49, 1.6, 1.6, 8)
        self.vessel(36, -50, 31, 1.36, hanging=True)

        self.group = "05   Syrup hearth"
        block("stone", -52, 0, -5, 35, 57, 16)
        block("stone", -52, 9, 11, 31, 37, 33)
        block("dark", -52, -10, 11, 30, 3, 34)
        block("stone", -52, -20, 10, 30, 20, 6)
        block("shadow", -52, -21, 16, 20, 15, 3)
        block("coal", -52, -28.6, 17, 11, 1, 1.4)
        timber_bay(self.material("oak"), -52, -26, 11, 30, 30, 4, 0, brace=7)
        pitched_side(
            self.material("roof"),
            self.material("trim"),
            -34,
            -33,
            34,
            -42,
            43,
            19,
            0,
            0,
            kick=3,
            sag=1,
        )
        for y in (-9.5, 27.5):
            self.material("stone").patch(
                [[(-67, y, 44), (-34, y, 44)], [(-67, y, 46), (-34, y, 58)]], 0, flip=y > 0
            )
        block("oak", -66, -14, 11, 4, 23, 31)
        self.material("stone").quad(
            (-67, 27.5, 44), (-67, -9.5, 44), (-67, -9.5, 46), (-67, 27.5, 46), 0
        )
        block("stone", -56, 2, 42, 16, 17, 47, taper=0.85)
        block("sand", -56, 2, 84, 16, 17, 4)
        block("stone", -56, 2, 88, 18, 19, 4)
        block("shadow", -56, 2, 92, 11, 12, 0.3)
        turn(self.material("copper"), -52, -21, [(6, 19), (10.8, 23), (10.8, 29), (6, 34)], 0)
        turn(self.material("brass"), -52, -21, [(6, 34), (7, 35), (7, 36)], 0)
        lid(self.material("dark"), -52, -21, 36, 7, 0)
        for s in (-1, 1):
            block("brass", -52 + s * 11, -21, 27, 4, 2, 2)

    def handcart(self):
        block, beam = self.block, self.beam
        self.group = "Surgeon • street delivery"
        block("dark", 0, 0, 8, 31, 3, 3)
        block("oak", 0, 0, 10, 22, 28, 3)
        for side in (-1, 1):
            x = side * 14
            beam("honey", (side * 9, 13, 10), (side * 7, -35, 7), 2.3, axis=(1, 0, 0))
            block("oak", side * 9, -11, 0, 2, 3, 9)
            block("honey", side * 10, 0, 13, 2, 28, 4)
            for i in range(10):
                a, b = (j * pi / 5 for j in (i, i + 1))
                p = (x, 9 * cos(a), 10 + 9 * sin(a))
                q = (x, 9 * cos(b), 10 + 9 * sin(b))
                beam("oak", p, q, 2, 3, axis=(1, 0, 0))
                if i % 2 == 0:
                    beam("honey", (x, 0, 10), p, 1.4, axis=(1, 0, 0))
            block("brass", x, 0, 8, 5, 4, 4)
        block("honey", 0, 7, 13, 18, 11, 9)
        block("oak", 0, 7, 22, 19, 12, 2)
        for x in (-6, 6):
            block("iron", x, 7, 13, 1.8, 12, 11.3)
        block("brass", 0, 1, 20, 3, 1, 3)
        self.vessel(-4.4, -5.7, 13, 0.75)
        for x in (2.5, 6.6):
            turn(self.material("cloth"), x, -6, [(2, 13), (2, 23)], 0)
            lid(self.material("cloth"), x, -6, 23, 2, 0)
            lid(self.material("sand"), x, -6, 23.1, 0.9, 0)
        block("cobalt", 4.55, -6, 17, 8, 4.1, 2.1)
