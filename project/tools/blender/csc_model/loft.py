"""Opt-in loft material study. Signed distances below use local wall units."""

import numpy as np


def loft_panel(recipe, x, v, noise, wash, grain):
    def sat(t):
        return np.clip(t, 0, 1)

    def rgb(value):
        return np.array(list(bytes.fromhex(value)), dtype=float)

    def tone(col, amount):
        return rgb(col) * amount[..., None]

    def inside(d):
        return sat(0.5 - 2.8 * d)

    def box(a, b, w, h):
        return inside(np.maximum(abs(a) - w, abs(b) - h))

    herbalist = recipe == "herbalist"
    if herbalist:
        # Keep a full gutter between the street bay and the other windows.
        front = v > 0.5
        z = sat(np.where(front, v - 0.52, v) / 0.48) * 28
        u = (x - 0.5) * np.where(front, 50, 44)
        t = z / 28
    else:
        front = x > 0.3325
        u = np.where(front, (x - 0.675) * 76 / 0.65, (x - 0.1575) * 37 / 0.315)
        z = v * 41
        t = (z - 6) / 30

    # Cool lime in shade, warm near the timber or roof below.
    tint = 0.99 + 0.023 * noise + 0.041 * wash - 0.39 * sat((t - 0.58) * 2.5)
    tint -= 0.16 * sat((0.23 - t) * 6)
    wall = tone("e2c89b" if herbalist else "d0bc99", tint)
    h = 0.46 + 0.012 * noise

    def lay(mask, colour, height):
        nonlocal wall, h
        wall += (colour - wall) * mask[..., None]
        h += (height - h) * mask

    if herbalist:
        h += .037 * noise
        d = np.maximum(abs(u) - np.where(front, 13.5, 5.5), abs(z - 12.6) - 6.0)
        # Painted contact beneath the eaves and sill remains readable even
        # when the sub-pixel bevels disappear. Leave the light mask unchanged.
        sill_width = np.where(front, 17, 9)
        falloff = sat((sill_width - abs(u)) / 2) * sat(z / 4.5)
        wall *= (1 - .38 * falloff * sat((6 - z) / 2) - .16 * sat((z - 21) / 6))[..., None]
        wall *= (1 - 0.27 * sat((5 - d) / 3.5))[..., None]
        jamb = abs(u) - np.where(front, 13.5, 5.5) > abs(z - 12.6) - 6.0
        fibres = np.where(jamb, grain.T, grain)
        lay(inside(d - 2.1), tone("784321", 0.93 + 0.08 * fibres), .68 + .04 * fibres)
        lay(inside(d), rgb("492c21"), 0.38)
        lay(inside(d + 1.1), tone("29252a", 0.68 + 0.62 * sat((14 - z) / 7)), 0.15)
        lay(box(u, 5.7 - z, np.where(front, 17, 9), 1.35), tone("b8763b", 0.94 + 0.1 * grain), 0.84)
        lay(box(u, z - 6.58, sill_width, .45), rgb("e8af65"), .84)
        lay(box(u, z - 13, 0.84, 6.9) * (~front), tone("916137", 1 + 0.07 * grain.T), 0.64)
        # Hang two unequal sheaves from a shared pole. Keep leaves and ties
        # on the relief map so this small opening costs no additional mesh.
        lay(box(u, z - 17.8, 14.8, 0.89) * front, rgb("b47a3f"), 0.71)
        for cx, length, hue, tips in [
            (-5.4, 10.9, "537f35", "b6c957"),
            (4.8, 9.3, "478048", "cb9ad7"),
        ]:
            drop = (17.9 - z) / length
            for i, lean in enumerate((-0.47, 0.44, -0.22, 0.23, -0.05)):
                a = drop * (1.18, 1.38, 1.01, 1.11, 0.96)[i]
                b = (u - cx - lean * length * a - 0.19 * noise) / (1.0 + 1.5 * sat(a))
                # Taper to broken tips, echoing the bunches hanging in the yard.
                leaf = sat((1 - abs(b) - abs(2 * a - 1) ** 1.65) * 6)
                bloom = sat((a + 0.12 * noise - 0.59) * 8)
                light = 0.65 + i * 0.05 + 0.24 * drop - 0.31 * b + 0.11 * noise
                color = tone(hue, light * (1 - bloom)) + tone(tips, light * bloom)
                lay(leaf * front, color, 0.57 + 0.04 * i - 0.12 * abs(b))
            lay(box(u - cx, z - 16.3, 1.98, 0.83) * front, rgb("eab652"), 0.86)
    else:
        # The short face meets the lower roof higher up than the front.
        # Lift the end vent above the intersection. Echo the portal with
        # one open masonry arch and the existing projecting timber sill.
        radius = np.where(front, 8.6, 4.1)
        bottom = np.where(front, 14.1, 17.6)
        spring = np.where(front, 19.8, 22.1)
        d = np.maximum(np.hypot(u, np.maximum(z - spring, 0)) - radius, bottom - z)
        wall *= (1 - 0.37 * sat((5 - d) / 3.5))[..., None]
        lay(inside(d - 3.1), rgb("755b42"), 0.51)
        lay(inside(d - 2.6), tone("cfb591", 0.97 + 0.05 * noise - 0.10 * u / radius), 0.76)
        lay(inside(d), rgb("614733"), 0.39)
        lay(inside(d + 1.3), tone("292425", 0.8 + 0.56 * sat((24 - z) / 9)), 0.14)
        # Leave a clear central shadow between the two opened wooden leaves.
        a = abs(u) - 14.5
        shutter = np.maximum(abs(a) - 3.45, abs(z - 19.5) - 5.9)
        lay(inside(shutter - 0.6) * front, rgb("553521"), 0.57)
        lay(inside(shutter) * front, tone("94603b", 1 + 0.08 * grain.T), 0.68)
        lay(box(a, abs(z - 19.5) - 3.9, 3.45, 0.74) * front, rgb("6e4025"), 0.77)
    return wall, h
