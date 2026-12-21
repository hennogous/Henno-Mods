"""Paint the Herbalist's specialty tiles on the common construction atlas."""

import numpy as np

from .atlas import Herb


def roof_pans(x, v, noise, wash):
    """Value and relief for a 60-unit square of interlocking blue clay pans."""
    # Storage M reads as roughly ten pans across 46 units and six rows
    # over 35 units of slope. Offset the laps slightly, preserving long rolls.
    u = 13 * x + .012 * noise
    row = 10 * v + .036 * np.sin(7.7 * np.floor(u)) + .008 * noise
    s, t = u % 1, row % 1
    index = np.floor(u) * 7.92 + np.floor(row) * 14.4
    roll = .5 - .5 * np.cos(2 * np.pi * s)
    joint = np.exp(-((np.minimum(s, 1 - s) / .084) ** 2))
    shadow = np.clip((t - .69) / .31, 0, 1) ** 1.45
    lip = np.exp(-(((t - .103) / .073) ** 2))
    # A chamfer on one lower corner interrupts the horizontal highlight.
    nick = np.clip((.19 - s - t) * 9, 0, 1)
    value = (.98 + .105 * np.sin(index) + .052 * np.cos(11.9 * np.floor(u))
             + .025 * noise + .022 * wash + .09 * roll + .084 * np.sin(2 * np.pi * s)
             - .32 * joint - .34 * shadow + .17 * lip - .29 * nick)
    # The eave catches light, while the ridge cap occludes the high courses.
    wear = np.clip(.52 + .6 * noise, 0, 1)
    value += .13 * wear * np.exp(-(((s - .22) / .115) ** 2)) + .065 * wear * lip
    value *= .915 - .16 * np.clip((v - .45) / .14, 0, 1)
    height = .40 + .17 * roll - .135 * joint + .28 * (1 - t) + .085 * lip - .08 * nick
    return value, height


def paint_herbs(save, x, v, noise, coarse, grain, *, loft_study=False):
    def flat(hexcode):
        return np.array(list(bytes.fromhex(hexcode)), dtype=float)

    def rgb(hexcode):
        return np.broadcast_to(flat(hexcode), (*x.shape, 3)).copy()

    def sat(a):
        return np.clip(a, 0, 1)

    def band(a, r, blur=0.005):
        return sat((r - abs(a)) / blur)

    def over(c, m, color):
        return c + (color - c) * sat(m)[..., None]

    def tint(c, t):
        return c * t[..., None]

    def ring(y):
        return band(v - y, 0.034) + 0.7 * band(v - y - 0.052, 0.009)

    # Plaster, darker at grade and under eaves, with a ceramic dado.
    plaster = rgb("efd9a8") + (noise * 6 + coarse * 4)[..., None]
    plaster = tint(plaster, 0.80 + 0.2 * sat(v * 4) - 0.25 * sat((v - 0.76) * 4))
    # Thin washes at the corners and wear along the base of the lime render.
    plaster = tint(plaster, 1 - .16 * sat(1 - 10 * np.minimum(x, 1 - x)))
    scuff = sat((.34 - v + .08 * coarse) * 9) * sat((noise - .3) * 2)
    plaster = over(plaster, scuff * .56, flat("b69165"))
    trim = band(v - 0.135, 0.074)
    plaster = over(plaster, trim, flat("326481"))
    motif = band(abs((x * 9) % 1 - 0.5) + abs(v - 0.135) * 5 - 0.23, 0.052) * trim
    plaster = over(plaster, motif, flat("ffcf65"))
    render = .46 + .12 * trim + .049 * noise - .08 * scuff
    save(Herb.PLASTER, plaster, render)
    # Central open square window, timber reveals and shadowed inner shelf.
    u = abs(x - 0.5)
    y = abs(v - 0.59)
    d = np.maximum(u - 0.245, y - 0.218)
    c = tint(plaster, 1 - 0.34 * sat((0.14 - d) * 8))
    h = render.copy()
    for edge, col, z in [
        (0.084, "653618", 0.63),
        (0.061, "bb7234", 0.8),
        (0.015, "512d20", 0.6),
        (0, "242027", 0.13),
    ]:
        m = sat((edge - d) * 170)
        frame_grain = np.where(u - 0.245 > y - 0.218, grain.T, grain)
        c = over(c, m, flat(col) + (frame_grain if edge else grain)[..., None] * 4)
        h = h + (z + (.044 * frame_grain if edge else 0) - h) * m
    c = tint(c, 1 - .39 * sat((v - .20) * 11) * band(v - .265, .06) * band(u, .352))
    sill = band(v - 0.327, 0.04) * band(u, 0.367)
    c = over(c, sill, flat("cf8c45"))
    save(Herb.SQUARE, c, h * (1 - sill) + 0.9 * sill)
    # Thrown ware with a lapis inlay and a painted scroll under the lip.
    p = rgb("e9dfbc") + (noise * 4 + np.sin(v * 86) * 3)[..., None]
    p = tint(p, 0.79 + 0.23 * sat(v * 1.6))
    m = band(v - 0.715, 0.124)
    p = over(p, m, flat("20476e"))
    pattern = band(v - 0.72 - 0.046 * np.sin(16 * np.pi * x), 0.024) * m
    p = over(p, pattern, flat("76ccd2"))
    p = over(p, ring(0.55) + ring(0.86), flat("c69745"))
    save(Herb.PORCELAIN, p, .48 + .17 * band(v - .9, .078) + .05 * pattern
         + .08 * (ring(.55) + ring(.86)))
    # Wide weave, with alternating wraps and two bound edges.
    a, b = x * 20, v * 7
    weave = np.cos(np.pi * a) * np.cos(np.pi * b)
    c = rgb("b57937") + (noise * 5 + grain * 5 + weave * 22)[..., None]
    crack = band(b % 1 - 0.5, 0.067, 0.041)
    c = over(c, crack * 0.7, flat("573414"))
    c = over(c, band(abs(v - 0.5) - 0.415, 0.057), flat("81451f"))
    save(Herb.WICKER, c, 0.53 + 0.11 * weave - 0.14 * crack)
    # Scatter leaves in layers. One mask drives pigment, raised central vein and relief.
    rng = np.random.default_rng(42)
    c = rgb("354221") + noise[..., None] * 9
    h = 0.16 + noise * 0.018
    palette = ["54812f", "70932d", "306746", "76aa46", "39764c", "a2b343"]
    for layer in range(3):
        for j in range(6):
            for i in range(7):
                px = (i + rng.uniform(0.06, 0.94)) / 7
                py = (j + rng.uniform(0.1, 0.9)) / 6
                angle = rng.random() * np.pi
                w = rng.uniform(0.036, 0.073)
                length = rng.uniform(0.105, 0.18)
                a = ((x - px) * np.cos(angle) + (v - py) * np.sin(angle)) / length
                b = ((v - py) * np.cos(angle) - (x - px) * np.sin(angle)) / w + 0.28 * a * a
                shape = 1 - a * a - abs(b) ** 1.37
                mask = sat(shape * 9)
                vein = band(b, 0.065, 0.05)
                leaf = (
                    flat(rng.choice(palette))
                    * (0.78 + 0.22 * shape + 0.14 * np.tanh(7 * b) + 0.13 * a)[..., None]
                )
                c = over(c, sat((shape + 0.2) * 4) * 0.52, flat("1e331e"))
                c = over(c, mask, leaf + vein[..., None] * flat("40431a"))
                height = 0.27 + layer * 0.145 + 0.18 * sat(shape) + 0.08 * vein
                h += (height - h) * mask
    for i in range(24):
        px, py = rng.uniform(0.05, 0.95, 2)
        r = np.hypot(x - px, v - py)
        petal = sat((0.032 - r + 0.008 * np.sin(5 * np.arctan2(v - py, x - px))) * 200)
        c = over(c, petal, flat("f8d873" if i % 2 else "bba6d4"))
        c = over(c, sat((0.014 - r) * 250), flat("e29427"))
        h += petal * (0.9 - h)
    rim = sat(14 * np.minimum.reduce([x, v, 1 - x, 1 - v]))
    save(Herb.LEAVES, tint(c, 0.6 + 0.4 * rim), h * rim, 0.63)
    # Striped canvas and a gold fringe. The seams are structural, the dye is flat.
    cycles = 4 if loft_study else 7
    t = (x * cycles) % 1
    stripe = band(t - 0.5, 0.255, 0.02)
    c = over(rgb("368d9b"), stripe, flat("e4d59c"))
    if loft_study:
        c = over(rgb("437b86"), stripe, flat("d6bf89"))
    c = tint(c, 1 - 0.15 * np.cos(x * (cycles * 2) * np.pi) - 0.13 * sat((v - 0.68) * 4))
    c = over(c, band(v - 0.079, 0.036), flat("e5ab4d"))
    canvas = .54 - .085 * np.cos(x * cycles * 2 * np.pi) - .13 * band(t - .5, .032)
    save(Herb.AWNING, c + noise[..., None] * 4, canvas + .08 * band(v - .079, .036), .54)
    p = rgb("ad502d") + (noise * 6 + np.sin(v * 100) * 3)[..., None]
    p = over(p, band(v - 0.72, 0.095), flat("743320"))
    p = over(p, ring(0.66), flat("f6c462"))
    save(Herb.POTTERY, p, .5 + .125 * band(v - .72, .12) + .08 * ring(.66))
    # Narrow swatches for the few leaves and blooms that break silhouette.
    c = rgb("709239")
    for i, colour in enumerate(("427746", "87ab43", "bbd657", "a46baa", "edb943")):
        c = over(c, (np.floor(x * 5) == i).astype(float), flat(colour))
    vein = band((x * 5) % 1 - 0.5, 0.05, 0.04)
    c = tint(c, 0.68 + 0.4 * sat(v / 0.44) + 0.17 * vein)
    h = 0.51 + 0.12 * vein
    # Upper half of FOLIAGE wraps the three types of dried bunch. The tie
    # falls on the narrow third row of the mesh, above the flower heads.
    t = sat((v - 0.49) / 0.49)
    u = ((x * 3) % 1 - 0.03) / 0.94
    stalk = u * 9 + 0.19 * np.sin(t * 11 + 2 * np.pi * u)
    furrow = np.cos(2 * np.pi * stalk)
    bloom = sat((0.39 - t + 0.18 * furrow) * 11)
    # Stagger the heads and break up the stripes with pairs of small flowers.
    petals = np.cos(42 * t + np.sin(2 * np.pi * stalk) * 3) * np.cos(4 * np.pi * stalk)
    for i, (leaf, tip) in enumerate(
        [("44814c", "a7cf51"), ("367655", "bd87d7"), ("719037", "f7bb41")]
    ):
        active = (v > 0.46) & (np.floor(x * 3) == i)
        dried = over(rgb(leaf), bloom, flat(tip))
        dried = tint(dried, 0.87 + 0.18 * furrow + 0.12 * np.sin(28 * t + furrow))
        dried = over(dried, bloom * sat((petals - 0.25) * 3) * 0.6, flat("ffedac"))
        dried = over(dried, band(t - 0.705, 0.103), flat("643c20"))
        dried = over(dried, band(t - 0.705, 0.066), flat("ffcb69"))
        c = over(c, active, dried)
        heads = 0.48 + 0.13 * furrow + 0.06 * petals * bloom
        h = np.where(active, heads + 0.2 * band(t - 0.705, 0.085), h)
    save(Herb.FOLIAGE, c + noise[..., None] * 5, h)
