"""The original 110-unit gallery, including hand-fit UV1 corrections."""

from mathutils import Matrix

from ..architecture import Part
from ..ground import Patch
from ..panels import arch_path
from ..props import cut, splitstone, wheel

GROUND = [
    Patch(
        "Loading approach",
        "CSC_ALL_Curved_Path",
        "Carry dressed blocks from the arch past the splitting bench to the road.",
        (42, -211),
        62,
        0.78,
    ),
    Patch(
        "Threshold",
        "CSC_ALL_Organic_Patch_S",
        "Continue the loading approach inside the deep arch.",
        (32, -171),
        34,
        1.15,
    ),
    Patch(
        "Splitting bench",
        "CSC_ALL_Organic_Patch_S",
        "Repeated footwork and chips around the cutting block.",
        (24, -219),
        17,
        0.98,
    ),
    Patch(
        "Crane yard",
        "CSC_ALL_Organic_Patch_L",
        "Scuff the slab pickup and crane swing, leaving grass beyond the load.",
        (84, -202),
        -15,
        0.65,
    ),
]


def hall(scene, legacy=False, loft_study=False):
    height = 110
    top = height / 0.91 - 1.9
    g = Part()
    # Portal and wall share the same spring line. Opening has real depth.
    W = 43
    F = -26
    Z = 49
    X = 4
    rad = 16
    sp = 20
    for a, b in [(-W, X - rad), (X + rad, W)]:
        g.quad((a, F, -5), (b, F, -5), (b, F, Z), (a, F, Z), 0, rect=(0, 0, (b - a) / 54, 1))
    for s in (-1, 1):
        g.quad(
            (s * W, -s * 26, -5), (s * W, s * 26, -5), (s * W, s * 26, Z), (s * W, -s * 26, Z), 4
        )
    g.quad((43, 26, -5), (-43, 26, -5), (-43, 26, Z), (43, 26, Z), 4)

    def arc(r, y):
        return [(X + a, y, z) for a, z in arch_path(r, sp, 9)]

    e = arc(rad, F)
    g.patch([e, [(a, F, Z) for a, b, c in e]], 0)
    # Planar mapping through the spandrel keeps the courses horizontal.
    for idx in range(len(g.uvs) - 2 * len(e), len(g.uvs)):
        a, _, c = g.vertices[idx]
        g.uvs[idx] = (0.019 + (a - X + rad) * 0.005, 0.758301 + 0.233398 * (c + 5) / 54)
    throat = [(X - rad, F, -3)] + e + [(X + rad, F, -3)]
    g.patch([throat, [(a, -8, c) for a, b, c in throat]], 3, flip=True)
    g.quad((X - rad, -8, -3), (X + rad, -8, -3), (X + rad, -8, 38), (X - rad, -8, 38), 5)
    for s in (-1, 1):
        g.post(X + s * 19.15, -27, -3, 6.6, 7, sp + 3, 3, 6)
        g.post(X + s * 19.15, -27, sp - 2.6, 8.6, 9, 3, 6)
    for i in range(9):
        near = arc(rad, -31.2 if i != 4 else -33)
        far = arc(23 if i != 4 else 25.5, near[0][1])
        a, b = near[i : i + 2]
        u, w = far[i : i + 2]
        k = 6 if i in (0, 2, 4, 6, 8) else 7
        g.quad(a, b, w, u, k)

        def back(p):
            return (p[0], F + 0.2, p[2])

        g.quad(b, a, back(a), back(b), 7)
        g.quad(u, w, back(w), back(u), k)
        if i == 4:
            g.quad(a, u, back(u), back(a), 7)
            g.quad(w, b, back(b), back(w), 7)
    for x in (-40, 40):
        for y in (-24, 24):
            g.post(x, y, -4, 12, 12, 49, 0, 6, 0.72)
            for idx in range(len(g.uvs) - 20, len(g.uvs) - 4):
                u, v = g.uvs[idx]
                g.uvs[idx] = (0.02 + 0.18 * u, v)
            g.post(x, y, 40, 11, 11, 6, 6)
            g.post(x, y, -4, 13, 13, 12, 7, 6, 0.92)
    # A heavier footing follows the two side walls.
    for s in (-1, 1):
        g.post(42 * s, 0, -4, 5, 39, 12, 3, 7, 0.87)
    g.post(0, 0, 44.5, 91, 57, 5, 15, 2)
    # Generous loading headroom with a timber loft set back behind the eave.
    g.canopy(0, 0, 49, 103, 36, 15, 2, 1.1, 5, 4.4, True, reach=28.5, slope_uv=loft_study)
    loft = top - 26
    for side in (-1, 1):
        x = -2 + side * 38
        y = 1 - side * 18.5
        # The short face has one vent. The earlier atlas repeated two outer bays.
        far = 1 + side * 18.5
        spans = [(y, 1, 0, 0.25), (1, far, 0.75, 1)] if legacy else [(y, far, 0, 0.315)]
        for a, b, u, v in spans:
            g.quad(
                (x, a, 51), (x, b, 51), (x, b, loft - 1), (x, a, loft - 1), 11, rect=(u, 0, v, 1)
            )
        g.quad(
            (-2 - side * 38, y, 51),
            (-2 + side * 38, y, 51),
            (-2 + side * 38, y, loft - 1),
            (-2 - side * 38, y, loft - 1),
            11,
            rect=(0 if legacy else 0.35, 0, 1, 1),
        )
    # Carry the timber plate into the roof soffit and avoid a hidden coplanar cap.
    g.post(-2, 1, loft - 5, 80, 40, 9.1, 2, 2)
    g.beam((-20, -18.45, 63.4), (16, -18.45, 63.4), 4.5, 2.4, 2)
    for x in (-39, 35):
        for y in (-16.5, 18.5):
            g.beam((x, y, 56), (x, y, loft - 2), 4, 4, 2, False)
    g.canopy(-2, 1, loft, 93, 26.5, top - loft, 3.4, 1.8, 5.5, 4.2, reach=20, slope_uv=loft_study)
    o = scene.place(g, "01 • Keystone hall", (22, -155), 34)
    o.data.transform(Matrix.Scale(0.91, 4))
    o["ground_z"] = 0.0
    o["roof_height"] = max(v.co.z for v in o.data.vertices)
    assert abs(o["roof_height"] - height) < 0.01


def crane(scene):
    g = Part()
    g.post(0, 0, -2, 23, 22, 10, 3, 7, 0.82)
    g.post(0, 0, 8, 18, 17, 3, 6)
    g.beam((0, 0, 10), (-3, 0, 60), 10, 10, 9, True, 0.68)
    g.beam((-14, 0, 49), (42, 0, 63), 8, 7.8, 9, True, 0.72)
    g.beam((0, 0, 22), (25, 0, 58), 5, 5, 2)
    g.beam((-11, 0, 50), (-2, 0, 34), 4.6, 4.6, 2)
    g.beam((0, -2, 22.5), (0, -12, 22.5), 4.8, 4.8, 8, True, axis=(1, 0, 0))
    wheel(g, 0, -8, 22.5, 11)
    g.beam((0, -10, 22.5), (0, -13, 22.5), 3.7, 3.7, 14, True, axis=(1, 0, 0))
    g.beam((37, 0, 63), (37, 0, 37), 1.75, 1.75, 14, False)
    g.beam((7, -7, 27.5), (35, -2.1, 61), 1.45, 1.45, 14, False)
    g.post(37, 0, 34.4, 4.4, 4.4, 4.8, 8)
    splitstone(g, 37, 0, 13, 29, 14, 12)
    for x in (29, 45):
        for s in (-1, 1):
            g.beam((37, 0, 35), (x, 7.12 * s, 22.4), 2.6, 1.3, 12, False, axis=(1, 0, 0))
            g.quad(
                (x - 1.6, s * 7.12, 12.7),
                (x + 1.6, s * 7.12, 12.7),
                (x + 1.6, s * 7.12, 22.7),
                (x - 1.6, s * 7.12, 22.7),
                12,
                flip=s == 1,
            )
        g.quad(
            (x - 1.6, -7.12, 12.7),
            (x - 1.6, 7.12, 12.7),
            (x + 1.6, 7.12, 12.7),
            (x + 1.6, -7.12, 12.7),
            12,
        )
    scene.place(g, "02 • Swing crane", (99, -188), -32)


def work(scene):
    g = Part()
    for i in (-12, 0, 12):
        g.post(i, 0, 0, 5, 21, 3, 2)
    splitstone(g, -7, 0, 3, 21, 18, 13)
    cut(g, 12, 0, 3, 10, 17, 12, 7, -5)
    for i in [-5, 0, 5]:
        g.post(3, i, 15, 3.5, 2.7, 4.8, 8, 13, 0.83)
    g.beam((-14, 5, 17), (0, -6, 17.35), 2.7, 2.7, 2, True, axis=(0, 0, 1))
    g.beam((-14.4, -0.8, 19), (-7, 8.5, 19), 6.5, 6.8, 9, True, axis=(0, 0, 1))
    for x, y, t in [(12, -13, 22), (17, -11, -30), (20, -6, 54), (-10, 12, 66)]:
        g.post(x, y, 0, 3, 2.6, 1.6, 7, 6, 0.58, twist=t)
    scene.place(g, "03 • Splitting bench", (26, -218), 17)
    g = Part()
    for i in range(3):
        g.post(i * 6, 0, 0, 5.6, 18, 25 - i * 4, 7 if i != 1 else 6, 6, shift=(3, 0))
    g.post(17, 0, 0, 5, 19, 6, 2, 2)
    scene.place(g, "04 • Slab rack", (58, -191), 23)
    g = Part()
    for x in (-9, 9):
        g.post(x, 0, 0, 5, 21, 3, 2)
    for y in (-4.5, 4.5):
        for x in (-8, 8):
            g.post(x, y, 3, 15.7, 8.8, 8, 7, 6)
    for x in (-10, 10):
        cut(g, x, 0, 11, 11, 18, 9)
        g.post(x, 0, 20, 3.1, 18.5, 0.7, 12)
        for s in (-1, 1):
            g.quad(
                (x - 1.55, 9.25 * s, 2.4),
                (x + 1.55, 9.25 * s, 2.4),
                (x + 1.55, 9.25 * s, 20.4),
                (x - 1.55, 9.25 * s, 20.4),
                12,
                flip=s == 1,
            )
    scene.place(g, "05 • Wall consignment", (72, -222), -10, expanded=True)


def build(scene, legacy=False, loft_study=False):
    hall(scene, legacy, loft_study)
    crane(scene)
    work(scene)
