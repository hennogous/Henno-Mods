"""Layer sources for the still house. Generate at twice the native cell size."""

import sys
import json
from pathlib import Path
from PIL import Image
from scipy import ndimage as nd
import numpy as np
from surfaces import FIRE_BOX, RECT, ROOMS
from building import FILL, RECEIVER_RADIUS_PX, RECEIVER_X


def byte(x):
    return np.clip(np.rint(x), 0, 255).astype("uint8")


def bump(x, w=1):
    return np.exp(-np.square(x / w))


def swatch(name, w, h, active):
    rng = np.random.default_rng(list(RECT).index(name))
    y, x = (np.mgrid[: h * 2, : w * 2] + 0.5) / 2
    u, v = x / w, y / h

    def noise(s):
        a = nd.gaussian_filter(rng.normal(size=x.shape), s)
        return a / (a.std() + 1.0e-6)

    grain = noise(0.8) * 2 + noise(4) * 3 + noise(14) * 4
    rgb = np.zeros((*x.shape, 3))

    def fill(color, mask=True, level=0):
        rgb[:] = np.where(
            np.asarray(mask)[..., None], np.array(color) + np.asarray(level)[..., None], rgb
        )

    depth = grain * 0.037
    gloss = 39
    metal = 0
    light = x * 0
    opacity = x * 0 + 255
    if name in ("stone", "blocks", "brick", "roof", "board"):
        tw, th, color = {
            "stone": (31, 20, [186, 159, 119]),
            "blocks": (39, 26, [125, 113, 97]),
            "brick": (27, 14, [156, 77, 47]),
            "roof": (18, 16, [56, 100, 141] if not active else [83, 152, 188]),
            "board": (130, 20, [147, 91, 49]),
        }[name]
        roof = name == "roof"
        gloss = 76 if roof else 33
        yy = y + 0.23 * noise(6)
        row = yy // th
        xx = x + row * tw * 0.5 + 0.20 * noise(5)
        dx = xx % tw
        dy = yy % th
        edge = np.minimum(dx, tw - dx)
        d = np.minimum(edge, np.minimum(dy, th - dy))
        value = 10 * np.sin((xx // tw) * 81 + row * 33)
        if roof:
            value += (
                34 * dy / th
                - 20
                + 12 * np.cos(dx * 0.35)
                - 38 * bump(dy - 1, 2.4)
                + 42 * bump(dy - th + 2, 0.98)
                + 23 * bump(dx - 2, 1.3)
            )
            depth += 2.1 * dy / th + 0.3 * np.cos(dx * 0.35)
        else:
            value += 25 * bump(dy - 2, 1) - 24 * bump(dy - th + 2, 1) + 14 * bump(dx - 2, 1.3)
        depth -= 1.4 * bump(d, 1.35)
        fill(color, True, value - 55 * bump(d, 1) + grain)
    elif name in ("wood", "trim", "lime"):
        t = y + 0.9 * np.sin(x * 0.09) + 2 * np.sin(x * 0.04 + y * 0.14) + 0.13 * noise(4)
        line = (
            12 * np.sin(t * 0.47)
            + 7 * np.cos(t * 2.7)
            + 14 * np.sin(t * 0.21)
            - 38 * bump((t + 8) % 28 - 2, 1.25)
        )
        if name == "lime":
            line = grain * 1.6 - 22 * bump(y, 13) - 18 * bump(x, 8) - 13 * bump(w - x, 7)
            fill([222, 199, 155], True, line)
            gloss = 24
        else:
            depth += line * 0.035
            c = [125, 71, 35] if name == "wood" else ([36, 78, 109] if active else [89, 162, 183])
            bevel = 26 * bump(y - 7, 3) - 26 * bump(y - h + 7, 4)
            fill(c, True, line * (0.52 if name == "trim" else 1) + bevel + grain)
            gloss = 55 if name == "wood" else 80
    elif name in ("window", "door", "arch", "vent", "char", "fire"):
        r = abs(x - w * 0.5)
        arched = name in ("door", "arch", "fire", "char")
        d = np.minimum.reduce(
            [
                w / 2 - 5 - r,
                h - 5 - y,
                (w / 2 - 5 - np.hypot(r, np.minimum(y - 32, 0))) if arched else y - 5,
            ]
        )
        fill([211, 184, 139], True, grain)
        fill([85, 48, 29], d > 0, grain + 32 * bump(d - 2, 1.5))
        fill([31, 26, 27], d > 4)
        pane = d > 7
        if name in ("window", "arch"):
            bar = (r < 2) | (abs(y - h * 0.52) < 2) | (abs(r - 10) < 1.1)
            fill([49, 84, 103], pane, grain + 39 * v + 51 * bump(x + y * 0.41 - 31, 3))
            fill([91, 50, 27], bar & pane, 25 * bump(r - 1, 1))
            glass = pane & ~bar
            gloss = np.where(glass, 146, 52)
            depth -= 1.8 * np.where(glass, 1 - 0.28 * v, 0)
            light = glass.astype(float)
        if name == "door":
            gap = (x + 1) % 10
            fill([142, 78, 37], pane, grain + 21 * bump(gap - 2) - 53 * bump(gap, 1.7))
            fill([47, 40, 36], pane & ((abs(y - 48) < 2) | (abs(y - 25) < 2)))
            fill([236, 178, 73], np.hypot(x - 43, y - 38) < 3)
            depth -= bump(gap)
        if name == "vent":
            fill([47, 35, 28], pane, 58 * bump(y % 7 - 3, 1.35))
            depth += bump(y % 7 - 3, 1.5)
        if name == "fire":
            fire = bump(r, 14) * bump(y - 48, 11 + 6 * np.cos(x * 0.47))
            rgb[pane] += fire[pane, None] * [390, 189, 39]
            # Broken ember bed, dark fuel and small hot fissures. The arched
            # opening clips the coals and a weaker reflection warms the lip.
            cracks = bump(noise(3.1), 0.36)
            embers = bump(y - 46, 8) * (0.22 + 0.85 * cracks)
            heat = np.where(pane, 0.53 * fire + embers, 0)
            light = np.clip(0.82 * heat + 0.36 * nd.gaussian_filter(heat, 6), 0, 1)
        depth -= 1.2 * (d > 4)
    elif name == "leather":
        # Wrinkled oxhide with dark creases and rubbed thread along the ribs.
        fold = np.cos(4 * np.pi * (y - 4) / (h - 8))
        thread = bump(fold + 0.95, 0.17) * np.maximum(0, np.cos(x * 1.65))
        fill([125, 54, 30], True, grain * 1.8 - 33 * fold + thread * 66)
        depth += -0.9 * fold + 0.48 * thread
        gloss = 68
    elif name == "leaf":
        vein = bump(np.sin(x * 0.31 + y * 0.16 + noise(6) * 0.18), 0.21)
        fill([97, 147, 39], True, grain * 1.6 + noise(8) * 18 + vein * 42)
        depth += 0.55 * vein + noise(5) * 0.24
    elif name == "mineral":
        ridge = noise(9) + 0.33 * noise(4)
        fill([234, 162, 43], True, grain + np.round(ridge) * 21 + 56 * bump(ridge, 0.15))
        depth += 0.5 * np.round(ridge)
        gloss = 105
    elif name in FILL:
        # The two liquids terminate at the same levels as their horizontal
        # discs. Map from chart bounds rather than the padded swatch edges.
        t = (y - 4) / (h - 8)
        az = (x - 4) / (w - 8)
        level = 1 - FILL[name] / 2.52
        # Strong reflections survive screendoor coverage at the game camera.
        # The lid, glass shoulders and meniscus each stay readable in silhouette.
        arc = (az + 0.5) % 0.5
        rim = bump(t - 0.041, 0.022)
        edge = bump(t - level, 0.019)
        shine = bump(arc - 0.165 + 0.105 * (t - 0.46), 0.023) * bump(t - 0.435, 0.128)
        bead = bump(arc - 0.205, 0.016) * bump(t - 0.37, 0.041)
        side = bump(arc - 0.398, 0.025) * bump(t - 0.57, 0.25)
        glint = shine + 0.89 * bead + 0.68 * side
        shade = 17 * np.sin(az * 4 * np.pi) + grain * 0.23
        fill(
            [125, 187, 209], True, shade + 40 * bump(t - 0.395, 0.096) - 42 * bump(t - 0.245, 0.058)
        )
        # Darker bottle necks separate the pipe joints from the pale shoulder.
        fill([36, 81, 98], t < 0.238, shade + 24 * bump(t - 0.213, 0.04))
        liquid = [233, 111, 12] if name == "amber" else [8, 168, 188]
        fill(
            liquid,
            t >= level,
            shade
            + 46 * bump(t - level - 0.035, 0.027)
            - 35 * bump(t - 0.865, 0.09)
            + 24 * bump(t - 0.96, 0.035),
        )
        rgb += (172 * glint + 87 * rim + 90 * edge)[..., None] * [1, 0.98, 0.89]
        # Do not let the screen mask perforate the liquid or highlights.
        clear = 88 + 155 * bump(t - 0.15, 0.118) + 72 * bump(arc - 0.015, 0.052)
        opacity = np.where((t >= level) | (t < 0.08), 255, clear + 230 * glint + 177 * edge)
        depth += 0.48 * edge + 0.8 * rim + 0.17 * shade / 15
        gloss = np.where(t < level, 191, 156)
        metal = 0
    elif name in ("aqua", "amber", "violet"):
        col = {"aqua": [16, 163, 173], "amber": [226, 111, 21], "violet": [134, 48, 163]}[name]
        fill(col, True, grain * 0.45 + 24 * np.sin(6 * x / w) + 24 * v - 26 * bump(v - 0.7, 0.15))
        fill([34, 79, 86], v < 0.32, grain + 25 * np.sin(6 * u))
        line = 62 * bump(v - 0.33, 0.015) + 115 * bump(
            np.abs((u + 0.07) % 0.5) - 0.21, 0.035
        ) * bump(v - 0.5, 0.2)
        rgb += line[..., None]
        gloss = 180
        metal = 14
        depth += line * 0.007
    else:
        gloss = 151
        metal = 175
        rivet = np.hypot((x % 21) - 10, y - h * 0.51)
        fill(
            {"copper": [194, 97, 46], "brass": [209, 149, 58], "iron": [75, 66, 55]}[name],
            True,
            grain
            + 22 * np.sin(u * 19)
            + 27 * np.sin(u * 8)
            + 39 * bump(u - 0.31, 0.046)
            - 35 * bump(v - 0.84, 0.07)
            + 37 * bump(v - 0.15, 0.04)
            - 47 * bump(rivet - 2.6, 0.9)
            + 64 * bump(rivet - 1, 1),
        )
        depth += bump(rivet, 2.5) + bump(v - 0.15, 0.05)
    gy, gx = np.gradient(nd.gaussian_filter(depth, 1.3))
    normals = np.stack([-gx * 2, gy * 2, np.ones_like(x)], 2)
    normals /= np.linalg.norm(normals, axis=2, keepdims=True)
    return dict(
        B=byte(rgb),
        O=byte(opacity),
        N=byte(127.5 + 127.5 * normals),
        M=byte(metal + 0 * x),
        G=byte(gloss + grain * 0.69),
    ), light


def room_masks(sheet, masks):
    """Project the visible panes first, then blur into actual wall space."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "blender"))
    from csc_model.window_light import window_exposure

    scale = 6
    for box, span, top, centers, key, width, sill, height in ROOMS.values():
        left, y0, right, y1 = box
        w, h = right - left, y1 - y0
        y, x = (np.mgrid[: h * scale, : w * scale] + 0.5) / scale
        x = (x / w - 0.5) * span
        z = top - y / h * (top - 59)
        source = masks[key][8:-8, 8:-8]
        core = np.zeros_like(x)
        for cx in centers:
            u, v = 0.5 + (x - cx) / width, 1 - (z - sill) / height
            core += nd.map_coordinates(
                source, [v * source.shape[0] - 0.5, u * source.shape[1] - 0.5], order=1
            )

        # Match the Bakers and Firaxis amber fringe in wall units. The wider
        # component continues onto the reveal instead of ending at the panel.
        def diffuse(radius):
            sigma = radius * scale * np.array([h / (top - 59), w / span])
            return nd.gaussian_filter(core, sigma, mode="constant")

        falloff = np.clip(1 - 0.8 * ((z - sill) / height - 0.36) ** 2, 0, 1)
        # Keep the bars legible. Outside the panes the falloff needs to
        # survive both sRGB decoding and the last few pixels at game zoom.
        fringe = 0.55 * diffuse(3.5) + 0.68 * diffuse(6.7)
        spill = 0.52 * (1 - np.exp(-3.9 * fringe))
        strength = (0.53 * core + 0.14 * diffuse(0.65) + spill) * falloff
        rgb = byte(strength[..., None] * [158, 106, 32])
        room = Image.fromarray(rgb).resize((w, h), Image.Resampling.LANCZOS)
        sheet.paste(window_exposure(room, "still_house"), (left, y0))


def build(out):
    maps = {
        key: Image.new("RGB" if key in ["B", "B_2", "N"] else "L", (1024, 1024))
        for key in ["B", "B_2", "N", "G", "M", "O"]
    }
    e = Image.new("RGB", (128, 128))
    masks = {}
    profile = {
        "regions": {},
        "gloss_pairs": [["copper", "lime", 60], ["roof", "stone", 18], ["aqua", "wood", 65]],
    }
    for key, (x, y, u, v) in RECT.items():
        data, light = swatch(key, u - x, v - y, False)
        data["B_2"] = (
            swatch(key, u - x, v - y, True)[0]["B"] if key in ("roof", "trim") else data["B"]
        )
        for k, b in data.items():
            maps[k].paste(Image.fromarray(b), (2 * x, 2 * y))
        if key in ("window", "arch"):
            masks[key] = light
        if key == "fire":
            left, top, right, bottom = FIRE_BOX
            color = np.stack([255 * light**0.6, 178 * light**1.5, 40 * light**3], axis=-1)
            mask = Image.fromarray(byte(color)).crop((8, 8, 2 * (u - x) - 8, 2 * (v - y) - 8))
            e.paste(mask.resize((right - left, bottom - top)), (left, top))
        role = {
            "roof": "roof",
            "wood": "timber",
            "brick": "masonry",
            "stone": "masonry",
            "blocks": "masonry",
            "arch": "joinery",
            "door": "joinery",
            "window": "joinery",
            "lime": "quiet",
            "trim": "quiet",
        }.get(key, "standard")
        profile["regions"][key] = [
            role,
            [(x + 4) / 512, (y + 4) / 512, (u - 4) / 512, (v - 4) / 512],
        ]
    ao = np.load(out / "bake.npy")
    ao = ao[
        tuple(nd.distance_transform_edt(np.isnan(ao), return_distances=False, return_indices=True))
    ]
    maps["AO2"] = Image.fromarray(byte(255 * ao))
    room_masks(e, masks)
    maps["E"] = e
    for k, img in maps.items():
        img.save(out / (k + ".png"))
        if "--apply" in sys.argv:
            patch(k, img, out)
    (out / "alchemist.json").write_text(json.dumps(profile, indent=2))


def patch_receivers(raw):
    """Write only the two liquid gradients in the shared RGBA8 window DDS."""
    assert raw[88:96] == bytes([32, 0, 0, 0, 255, 0, 0, 0])
    cell = np.zeros((128, 128, 3), dtype=np.uint8)
    h = (113 - (np.arange(128) + 0.5)) / RECEIVER_RADIUS_PX
    for key, rgb in (("amber", [152, 76, 15]), ("aqua", [17, 122, 116])):
        fill = FILL[key]
        glow = np.interp(
            h, [0, .25, fill - .22, fill, fill + .09, fill + .29, fill + .63],
            [.18, .54, .76, 1, .42, .09, 0],
        )
        # Two successive 50% reductions from the first study, in linear sRGB.
        c = byte(glow[:, None] * rgb) / 255.0
        linear = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) * .25
        encoded = np.where(linear <= .0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - .055)
        x = RECEIVER_X[key] - 384
        cell[:, x - 23:x + 23] = byte(encoded * 255)[:, None, :]
    offset = 128
    # Stop at the last separate cell before the shared atlas tail.
    for mip in range(8):
        size = 512 >> mip
        width = size // 4
        level = np.frombuffer(raw, np.uint8, size * size * 4, offset).reshape(size, size, 4)
        if mip:
            cell = byte(cell.reshape(width, 2, width, 2, 3).mean(axis=(1, 3)))
        level[:width, 3 * width:, :3] = cell
        offset += size * size * 4


def patch(slot, img, out):
    base = (
        "CSC_Quarter_Windows_E"
        if slot == "E"
        else "CSC_Atlas_" + slot.split("_")[0] + "_APOTHECARIES" + ("_2" if slot == "B_2" else "")
    )
    path = Path("Civ Supply Chains/Textures") / (base + ".dds")
    if slot == "O" and not path.exists():
        # Use the same linear R8 dimensions and mip chain as the gloss sheet.
        # Untouched cells must sample solid, including future atlas consumers.
        template = path.with_name("CSC_Atlas_G_APOTHECARIES.dds").read_bytes()
        assert template[88] == 8
        raw = bytearray(template[:128]) + bytearray([255]) * (len(template) - 128)
    else:
        raw = bytearray(path.read_bytes())
    backup = out / "before" / path.name
    backup.parent.mkdir(exist_ok=True)
    if not backup.exists():
        backup.write_bytes(raw)
    n = 512 if slot == "E" else 1024
    channels = raw[88] // 8
    prev = None
    offset = 128
    while n:
        level = np.frombuffer(raw, "uint8", count=n * n * channels, offset=offset).reshape(
            n, n, channels
        )
        width = n // (4 if slot == "E" else 2)
        if width:
            x, y = (n // 2, 0) if slot == "E" else (0, n // 2)
            cell = img.resize((width, width), Image.Resampling.LANCZOS)
            level[y : y + width, x : x + width] = np.array(
                cell.convert("RGBA" if channels == 4 else "L")
            ).reshape(width, width, channels)
        else:
            assert prev is not None
            level[:] = byte(prev.reshape(n, 2, n, 2, channels).mean((1, 3)))
        prev = level
        offset += n * n * channels
        n //= 2
    assert offset == len(raw)
    if slot == "E":
        patch_receivers(raw)
    path.write_bytes(raw)


if __name__ == "__main__":
    build(Path(sys.argv[1]))
