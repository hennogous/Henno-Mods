"""Generate all colour, height and tangent-space data together in host Python.
The seed and order of calls preserve the reference paint and grain patterns.
"""

import numpy as np
from PIL import Image, ImageFilter

from .atlas import BORDER, GRID, INNER, NAMES, TILE, Herb, Tile

PALETTES = {
    "stonecutter": dict(tile="af4e23", trim="616269"),
    "herbalist": dict(tile="3985b9", trim="223e60"),
}

# Height-to-slope gains at the 480 px painting resolution. Set by material
# against the Pantry Water Mill, Library and Market and checked again at mip 3.
# Keep the flat centres of glazed pots and painted bands much calmer than
# masonry. Herb.LEAVES gets its own selected-to-active bake in project_detail.
HERBALIST_RELIEF = {
    Herb.PLASTER: 19, Tile.ROOF: 16.5, Tile.OAK: 24, Tile.COURSES: 25,
    Herb.SQUARE: 25, Tile.DOOR: 16, Herb.PORCELAIN: 12, Herb.WICKER: 14,
    Tile.IRON: 16, Tile.BOUND: 22, Tile.LOFT: 25, Herb.AWNING: 17,
    Tile.CAP: 17, Herb.FOLIAGE: 8, Herb.POTTERY: 13,
}


def paint_atlas(out, recipe, *, legacy=False, loft_study=False, service_art=False):
    palette = PALETTES[recipe]
    rng = np.random.default_rng(128)
    N = INNER
    y, x = np.mgrid[0:N, 0:N] / (N - 1)
    v = 1 - y

    def clouds(w, h):
        a = rng.normal(size=(h, w)).astype("f")
        return np.array(Image.fromarray(a).resize((N, N), Image.Resampling.BICUBIC))

    def rgb(hex):
        return np.array(list(bytes.fromhex(hex)))

    def solid(c):
        return np.broadcast_to(rgb(c), (N, N, 3)).copy().astype(float)

    def mix(a, b, t):
        return a + (b - a) * np.clip(t, 0, 1)[..., None]

    def band(u, r, w=0.02):
        return np.clip((r - abs(u)) / w, 0, 1)

    def grad(t):
        return np.clip(t, 0, 1)

    coarse = clouds(10, 9)
    fine = clouds(52, 43)
    hair = clouds(118, 109)
    noise = coarse * 0.58 + fine * 0.29 + hair * 0.13
    grain = clouds(3, 40) + clouds(9, 110) * 0.53
    A = np.zeros((GRID * TILE, GRID * TILE, 3), np.uint8)
    B = A.copy()
    H = A.copy()

    def save(k, c, h, r=1.0):
        pans = recipe == "herbalist" and k == Tile.ROOF
        h = np.asarray(h) + 0.009 * noise
        soft = (
            np.asarray(
                Image.fromarray(np.uint8(grad(h) * 255)).filter(
                    ImageFilter.GaussianBlur(1.45 if pans else 2.45)
                )
            )
            / 255
        )
        dy, dx = np.gradient(soft)
        face = np.clip(1 + (dx + dy) * 2 * r, 0.69, 1.28)
        c = np.clip((c + noise[..., None] * 1.3) * face[..., None], 0, 255)
        # A steep, rounded leading edge must survive the small gameplay mips.
        # Change the slope independently of the painted highlight above.
        strength = 3.65 * r
        if recipe == "herbalist":
            strength = HERBALIST_RELIEF.get(k, strength)
            if not pans and k != Herb.LEAVES:
                # Broaden the bevel across several texels. A one-pixel
                # highlight vanishes before a board reaches gameplay size.
                padded = np.pad(soft, 4, mode="edge")
                dx = (padded[4:-4, 8:] - padded[4:-4, :-8]) / 8
                dy = (padded[8:, 4:-4] - padded[:-8, 4:-4]) / 8
        n = np.stack((-dx * strength, dy * strength, np.ones_like(h)), axis=2)
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        u = (k % GRID) * TILE
        w = (k // GRID) * TILE
        for im, data in [
            (A, c),
            (B, (n * 0.5 + 0.5) * 255),
            (H, np.repeat(grad(h)[..., None], 3, axis=2) * 255),
        ]:
            im[w : w + TILE, u : u + TILE] = np.pad(
                data.astype(np.uint8), ((BORDER, BORDER), (BORDER, BORDER), (0, 0)), mode="edge"
            )

    def glow(z, c):
        return z[..., None] * rgb(c)

    def tint(col, a):
        return col * a[..., None]

    # Sample points in cell zero of the 256px Apothecaries icon, measured from
    # the upper left. Mute both paints for the inactive workshop. Keep the
    # two reflected-light patterns identical when the Service changes.
    if service_art:

        def muted(hexcode):
            c = solid(hexcode)
            return 0.60 * c + 0.40 * (c @ [0.213, 0.715, 0.072])[..., None]

        dark = muted("0f5bae")  # 111,176
        pale = muted("41d0fc")  # 31,129
        # Mix wing cyan (84,82) with the lower shield (128,202) to retain
        # visible tile highlights in the brighter daytime game lighting.
        bright = 0.28 * solid("08befd") + 0.72 * solid("1482d1")
        deep = solid("09297c")  # 70,140

    def paint(c, h, mask, color, depth):
        return mix(c, color, mask), h + (depth - h) * np.clip(mask, 0, 1)

    pock = clouds(26, 21)
    worn = clouds(15, 13)
    wash = clouds(5, 5)

    def blocks(cols, rows, base, dark):
        a = v * rows + 0.025 * noise + 0.013 * pock + 0.006 * hair
        i = np.floor(a)
        u = x * cols + (i % 2) * 0.49 + 0.02 * noise + 0.075 * np.sin(23 * i) + 0.01 * hair
        j = np.floor(u)
        # Chips interrupt mostly long, quiet, straight arrises.
        L, R = (u % 1) * 1.6, (1 - u % 1) * 1.6
        bot, top = a % 1, 1 - a % 1
        edge = np.minimum.reduce(
            [L, R, bot, top, (L + bot) * 0.66 - 0.024, (R + top) * 0.7 - 0.036]
        )
        edge -= 0.054 * grad(pock * 1.6 - 0.42)
        h = 0.39 + 0.33 * grad((edge - 0.008) * 10)
        t = np.sin(65.3 * j + 74 * i)
        m = solid(base) + (noise * 5 + worn * 3 + wash * 4 + 10 * t + 12 * (a % 1 - 0.5))[..., None]
        m += glow(grad(1 - top * 7) * grad(1.3 + fine) * grad(1 + coarse), "241c13")
        m -= glow(grad(1 - bot * 5) * grad(1.2 - wash * 0.4), "271f19")
        m -= glow(grad(0.34 - edge) * grad(1.2 + fine + pock), "453628")
        m += glow(grad(coarse * 0.7 + pock * 0.72 - 1) * grad(edge * 10), "171815")
        return mix(solid(dark), m, 0.24 + 0.76 * grad((edge - 0.005) * 27)), h

    stone, h = blocks(4, 6, "c6b59b", "695647")
    stone = tint(stone, 0.68 + 0.30 * grad(v * 3) - 0.245 * grad(1 - (1 - v) * 6))
    veils = grad(0.38 + 0.45 * worn + 0.31 * coarse + 0.45 * wash)
    stone += glow(veils, "100d0b") - glow(grad((0.42 - v) * 3) * veils, "1f120a")
    stone += glow(grad(1.0 - abs(v - 0.35) * 4) * grad(0.6 * fine + 0.7 * pock + 0.18), "0e0e0b")
    save(Tile.WALL, stone, h, 0.78)
    # Coarse clay pans with a darker underlap and an offset, worn raised roll.
    rolls, courses = (8, 4) if loft_study else (10, 5)
    U = (
        x * rolls
        + 0.019 * noise
        + 0.008 * pock
        + 0.032 * np.sin(6 * v + np.floor(x * rolls + 0.34) * 5)
    )
    V = (
        v * courses
        + 0.018 * noise
        + 0.025 * np.sin(24 * np.floor(U) + 17 * np.floor(v * courses + 0.06))
    )
    across = U % 1
    w = V % 1
    rim = band(across - 0.24, 0.195, 0.16)
    seam = grad((0.08 - np.minimum(across, 1 - across)) * 19)
    lip = band(w - 0.13, 0.11, 0.08)
    edge = grad((0.065 - w) * 21) + grad((w - 0.888) * 9)
    val = 0.081 * np.sin(np.floor(U) * 7.92 + np.floor(V) * 14.4) + 0.036 * np.cos(
        np.floor(U) * 22.5
    )
    tone = (
        0.99
        + val
        + rim * 0.115
        - 0.095 * seam
        - 0.145 * band(across - 0.47, 0.124, 0.095)
        + lip * 0.055
        - 0.172 * edge
        - 0.106 * w
    )
    clay = tint(solid(palette["tile"]), tone) + glow(
        grad(0.66 * noise + 0.26 * pock + 0.5 * lip), "211706"
    )
    clay -= glow(grad(wash * 0.45 + coarse * 0.4 + 0.26) * grad(1 - v * 2), "20160e")
    clay += glow(grad(1 - abs(across - 0.18) * 16) * grad(coarse * 0.5 + 0.45), "100c05")
    clay += glow(grad(wash * 0.4 + coarse * 0.45 + 0.15) * grad(1 - w * 1.3), "130f06")
    clay = tint(clay, 1 - 0.23 * grad((v - 0.745) * 5) - 0.08 * grad((abs(x - 0.5) - 0.4) * 12))
    if loft_study:
        # Keep the Quarter hue but group the rolls into a quieter mass.
        undercoat = solid("367da5" if recipe == "herbalist" else "97472d")
        clay = 0.72 * clay + tint(undercoat, 0.26 + 0.025 * wash - 0.06 * (1 - v))
    roof_h = 0.46 + 0.26 * rim - 0.07 * seam + 0.08 * lip - 0.11 * edge
    if recipe == "herbalist":
        from .botanical import roof_pans

        value, roof_h = roof_pans(x, v, noise, wash)
        clay = tint(solid(palette["tile"]), value)
    if service_art:
        light = (clay @ [0.213, 0.715, 0.072]) / 111
        clay = tint(dark, light)
        active_roof = tint(bright, 0.94 * light)
    save(Tile.ROOF, clay, roof_h, 0.75)
    bevel = grad(np.minimum(v, 1 - v) * 14)
    flow = v + 0.025 * clouds(3, 8) + 0.006 * fine
    woodgrain = clouds(3, 32) * 7 + clouds(6, 72) * 4 + np.sin(75 * flow) * 3 + coarse * 4

    def wood(base):
        c = solid(base) + woodgrain[..., None]
        c -= glow(grad(1 - bevel) * 0.9 + grad(1 - abs(v - 0.2) * 8) * 0.21, "422b20")
        c += glow(band(v - 0.88, 0.045, 0.04) * grad(0.66 + grain * 0.3), "322211")
        for i in range(13):
            u0 = rng.random()
            v0 = rng.uniform(0.14, 0.86)
            m = band(v - v0 + 0.004 * noise, 0.009, 0.007) * band(
                x - u0, rng.uniform(0.05, 0.4), 0.065
            )
            c += glow(m * (1 if i % 2 else -1), "2b1f14")
        return c

    timber = wood("9d5a28")
    if recipe == "herbalist":
        # Broad strokes survive on narrow posts where the hairline grain disappears.
        timber += glow(band(flow - 0.81, .058, .042), "211b11")
        timber -= glow(band(flow - 0.14, .063, .04), "301d12")
    wh = 0.46 * bevel + 0.135 + 0.021 * grain
    if recipe == "herbalist":
        # Groove the same long fibres painted on the oak. The edge bevels
        # remain continuous across the corner posts and the bound rails.
        wh += .049 * grain + .055 * band(flow - .81, .058, .042)
    save(Tile.OAK, timber, wh)
    slate, sh = blocks(3.2, 2, "8b7b68", "433e39")
    save(Tile.COURSES, slate, sh, 0.7)

    def window(c, h, num, half, bottom, top, arched=True):
        u = (x * num) % 1 - 0.5
        if arched:
            dist = np.maximum(
                np.hypot(u, np.maximum(0, (v - top) * 1.75)) - half, (bottom - v) * 1.75
            )
        else:
            dist = np.maximum.reduce([abs(u) - half, (bottom - v) * 1.65, (v - top) * 1.65])
        # Painted outer seam, lintel and a broader inner contact shadow.
        span = grad((0.16 - dist) * 8)
        c = tint(c, 1 - 0.42 * span)
        c, h = paint(
            c,
            h,
            grad((0.105 - dist) * 65),
            solid("60341f") if not arched else solid("775d44"),
            0.59,
        )
        c, h = paint(
            c,
            h,
            grad((0.079 - dist) * 80),
            wood("a05c2b") if not arched else solid("dbc395") + 4 * noise[..., None],
            0.8,
        )
        c, h = paint(c, h, grad((0.013 - dist) * 85), solid("392925"), 0.38)
        dark = (
            solid("241f22")
            + glow(grad((top - v) * 1.8), "1a2023")
            + glow(grad(0.7 + coarse * 0.38), "090808")
        )
        c, h = paint(c, h, grad((-dist - 0.01) * 80), dark, 0.22)
        bars = band(u, 0.029, 0.012) + band(
            (v - bottom) - (0.185 if arched else 0.146), 0.017, 0.012
        )
        c, h = paint(c, h, grad(bars) * grad(-dist * 80), solid("6f482e"), 0.46)
        sill = band(v - bottom + 0.037, 0.038, 0.013) * band(u, half + 0.15, 0.012)
        c, h = paint(c, h, sill, wood("b78350") if not arched else solid("cfb38c"), 0.93)
        return c, h

    save(Tile.ARCHES, *window(stone, h, 2, 0.146, 0.36, 0.605), 0.88)
    oak = np.swapaxes(wood("71401f"), 0, 1)
    j = grad(np.minimum((x * 8) % 1, 1 - (x * 8) % 1) * 13)
    for z in [0.18, 0.64]:
        mask = band(y - z, 0.051, 0.01)
        oak = mix(oak, timber * 0.82, mask)
        j = np.where(mask > 0.1, 1, j * 0.88)
    if recipe == "herbalist":
        # The lintel casts a shadow. Pegs and a single forged latch make the
        # entrance legible between the planter and mortar at gameplay scale.
        oak = tint(oak, .99 - .42 * grad(1 - y * 4) + .065 * np.sin(17 * np.floor(x * 8)))
        for z in (.18, .64):
            oak -= glow(band(y - z - .063, .034, .024), "402517")
            oak += glow(band(y - z + .035, .013, .008), "462e17")
            peg = band(np.hypot(abs(x - .5) - .34, (y - z) * 2), .044)
            oak = mix(oak, solid("452922"), peg)
        latch = band(x - .777, .088) * band(y - .55, .082)
        oak = mix(oak, solid("302a27"), latch)
        oak += glow(band(np.hypot(x - .777, (y - .55) * 2) - .05, .025), "bf8949")
        j = np.maximum(j, latch)
        j += .07 * grain.T * (1 - latch)
    save(Tile.DOOR, oak * (0.72 + 0.28 * j)[..., None], 0.7 * j)
    # Split faces have broad sediment layers, small chisel scars and a pale arris.
    vein = v + 0.035 * coarse + 0.056 * wash + 0.013 * pock + 0.009 * fine
    for k, base in [(6, "e0d1b3"), (7, "aca394")]:
        edge = np.minimum.reduce([x, v, 1 - x, 1 - v])
        lines = band(vein - 0.28, 0.021, 0.022) + band(vein - 0.76, 0.012, 0.014)
        phase = np.sin(54 * vein + coarse)
        c = solid(base) + (wash * 6 + coarse * 4 + pock * 3 + fine * 2 + phase * 2)[..., None]
        c -= glow(lines * grad(0.6 + 0.42 * wash), "1f1b18")
        c += glow(grad(1 - 15 * edge) * grad(0.85 + 0.6 * noise), "171610")
        c -= glow(grad(-worn * 0.85 - 0.72) * grad(-fine * 0.62 - 0.15), "392b1c")
        c += glow(grad(wash * 0.6 + 0.3) * band(vein - 0.34, 0.055, 0.05), "100f0a")
        save(k, c, 0.58 + 0.028 * noise + 0.018 * pock - 0.037 * lines, 0.62)
    metal = solid("493f41") + (noise * 5)[..., None]
    save(Tile.IRON, metal, 0.65 * bevel)
    # Forged collars and nail heads share shape and edge lighting with the relief.
    m = band(abs(x - 0.5) - 0.38, 0.043, 0.004)
    peg = band(np.hypot(abs(x - 0.5) - 0.38, (v - 0.5) * 0.24), 0.021, 0.006)
    iron = tint(metal, 0.8 + 0.24 * bevel) + glow(
        band(abs(x - 0.5) - 0.355, 0.005, 0.004), "241e14"
    )
    c = mix(tint(timber, 1 - 0.3 * band(abs(x - 0.5) - 0.38, 0.062, 0.015)), iron, m)
    save(Tile.BOUND, mix(c, solid("bb8f54"), peg), wh * 0.65 + m * 0.23 + peg * 0.22)
    rad = np.hypot(x - 0.5, y - 0.5) * 2
    t = np.arctan2(y - 0.5, x - 0.5)
    spoke = grad((0.12 - abs(np.sin(4 * t)) * 0.6 * rad) * 30)
    frame = grad((rad - 0.71) * 60)
    h1 = np.maximum.reduce([spoke, frame, grad((0.27 - rad) * 55)])
    wheel_wood = wood("b77435")
    if service_art:
        # The eight spokes are painted on one disc. Sample along each spoke
        # and bend the grain around the outer rim, keeping the hub as end grain.
        spoke_angle = (t + np.pi / 8) % (np.pi / 4) - np.pi / 8
        along = np.where(rad > 0.71, (t / (2 * np.pi) + 0.5) % 1, rad)
        across = np.where(rad > 0.71, (rad - 0.71) / 0.29, 0.5 + rad * np.sin(spoke_angle) * 3)
        sample = wheel_wood[(grad(across) * (N - 1)).astype(int), (grad(along) * (N - 1)).astype(int)]
        wheel_wood = mix(wheel_wood, sample, grad((rad - 0.24) * 30))
    c = mix(solid("39251e"), wheel_wood, h1)
    c = mix(c, metal, band(rad - 0.83, 0.045, 0.009) + grad((0.21 - rad) * 35))
    rivets = band(np.sin(4 * t), 0.15, 0.06) * band(rad - 0.83, 0.035, 0.01)
    c = mix(c, solid("e7a458"), rivets)
    save(
        Tile.IRON if service_art else Tile.WHEEL,
        mix(c, solid("e7a458"), grad((0.11 - rad) * 30)),
        0.13 + 0.59 * h1 + rivets * 0.12,
    )
    if legacy:
        # Lime plaster between timber framing. Lower portion tucks into the roof.
        wall = solid("e2c89d") + (noise * 4 + wash * 4)[..., None]
        stud = band(((x + 0.125) * 4) % 1 - 0.5, 0.079, 0.011)
        rail = band(v - 0.245, 0.044, 0.009) + band(v - 0.842, 0.064, 0.007)
        shad = band(((x + 0.125) * 4) % 1 - 0.5, 0.136, 0.05)
        wall = tint(
            wall, 1 - 0.32 * shad - 0.33 * grad((v - 0.63) * 4) - 0.2 * grad((0.40 - v) * 7)
        )
        wall = mix(wall, np.swapaxes(wood("65341b"), 0, 1), stud)
        wall = mix(wall, wood("965027"), rail)
        wall, depth = window(wall, 0.48 + 0.19 * stud + 0.25 * rail, 4, 0.186, 0.397, 0.684, False)
        studpin = band(((x + 0.125) * 4) % 1 - 0.5, 0.04, 0.018) * band(v - 0.246, 0.018, 0.01)
        wall += glow(studpin, "594023")
        # Paired ventilating timber shutters below the ridge.
        cx = abs(x - 0.5)
        cy = abs(v - 0.537)
        surround = band(cx, 0.226, 0.007) * band(cy, 0.268, 0.012)
        wall, depth = paint(wall, depth, surround, solid("512e20"), 0.49)
        wall, depth = paint(
            wall, depth, band(cx, 0.21, 0.006) * band(cy, 0.24, 0.011), wood("98603a"), 0.73
        )
        slats = ((v - 0.345) * 13) % 1
        inner = band(cx, 0.175, 0.005) * band(cy, 0.196, 0.012)
        boards = tint(wood("784320"), 0.56 + slats * 0.655)
        wall, depth = paint(wall, depth, inner, boards, 0.23 + 0.24 * slats)
        wall, depth = paint(
            wall, depth, inner * band(cx, 0.016, 0.005), np.swapaxes(wood("b7773a"), 0, 1), 0.68
        )
        wall, depth = paint(
            wall, depth, band(cx, 0.239, 0.01) * band(v - 0.297, 0.038, 0.007), wood("b57943"), 0.88
        )
    else:
        # Size the openings in wall units. The visible gallery sits above
        # the lower roof, while the Herbalist has the full 28 units exposed.
        plaster = solid("e9cf9f") + (noise * 4 + wash * 4)[..., None]
        wall = tint(plaster, 0.98 - 0.37 * grad((v - 0.61) * 2.7) - 0.21 * grad((0.26 - v) * 5))
        depth = 0.46 + 0.01 * noise
        if recipe == "herbalist":
            # Two tall bays. Keep their heads below the projected eave.
            post = band(x - 0.5, 0.036)
            wall, depth = paint(wall, depth, post, np.swapaxes(wood("834625"), 0, 1), 0.72)
            wall, depth = window(wall, depth, 2, 0.184, 0.185, 0.675, False)
        else:
            # A single vent on the short wall and one pair of shutters
            # over the loading arch. Leave plaster clear beside the opening.
            end = x < 1 / 3
            dx = abs(np.where(end, (x - 0.1575) * 37 / 0.315, (x - 0.675) * 76 / 0.65))
            edge = np.maximum(dx - np.where(end, 5, 15), abs(v * 41 - 22) - 8)
            wall = tint(wall, 1 - 0.26 * grad((4 - edge) * 0.4))
            wall, depth = paint(wall, depth, grad(2.6 - edge), wood("784020"), 0.74)
            wall, depth = paint(wall, depth, grad(0.7 - edge), solid("302725"), 0.25)
            slat = ((v * 41 - 14) / 5.3) % 1
            boards = tint(wood("935632"), 0.58 + 0.47 * slat)
            wall, depth = paint(wall, depth, grad(-edge - 0.6) * (~end), boards, 0.36 + 0.19 * slat)
            bar = band(dx, 1.08, 0.3) * grad(-edge)
            wall, depth = paint(wall, depth, bar, np.swapaxes(wood("925429"), 0, 1), 0.74)
    if loft_study:
        from .loft import loft_panel

        wall, depth = loft_panel(recipe, x, v, noise, wash, grain)
    save(Tile.LOFT, wall, depth, 0.85)
    leather = solid("843d24") + (8 * coarse + 4 * grain)[..., None]
    save(Tile.LEATHER, tint(leather, 0.72 + 0.28 * bevel), bevel * 0.65)
    edge = grad(np.minimum(v, 1 - v) * 10)
    cap = solid(palette["trim"]) + (noise * 4 + wash * 3 + grain * 1.4)[..., None]
    cap += glow(band(v - 0.84, 0.068, 0.04), "201f1d")
    if service_art:
        cap += pale - solid(palette["trim"])
    cap_tone = 0.71 + 0.29 * edge - 0.12 * band((x * 6) % 1 - 0.04, 0.035, 0.02)
    cap_height = edge * .56
    if recipe == "herbalist":
        cap_height += .095 * band(v - .84, .068, .04) - .16 * band((x * 6) % 1 - .04, .035, .02)
    save(
        Tile.CAP,
        tint(cap, cap_tone),
        cap_height,
    )
    save(Tile.ROPE, wood("cf9854"), bevel * 0.6)
    trim = solid("d4bb93") + (noise * 6)[..., None]
    z = band(v - 0.46, 0.14, 0.025)
    save(Tile.TRIM, mix(trim, solid("975323"), z), 0.72 * bevel - 0.28 * z)
    if recipe == "herbalist":
        from .botanical import paint_herbs

        paint_herbs(save, x, v, noise, coarse, grain, loft_study=loft_study)
    for channel, data in [("B", A), ("N", B), ("H", H)]:
        Image.fromarray(data).save(out / (NAMES[recipe] + "_" + channel + ".png"))
    if recipe == "herbalist" and loft_study:
        from .window_light import make_sheet

        make_sheet(out)
    if service_art:
        # Only the two building swatches change. Normal, height and AO are shared.
        save(Tile.ROOF, active_roof, roof_h, 0.75)
        save(Tile.CAP, tint(cap - pale + deep, cap_tone), cap_height)
        Image.fromarray(A).save(out / (NAMES[recipe] + "_B_2.png"))
