"""Shared quarter window sheet. UV3 is independent of the surface and AO atlases."""

from .atlas import GRID, Tile


def window_exposure(mask, room):
    """Adjust a freshly painted RGB window mask once, before atlas packing."""
    import numpy as np
    from PIL import Image

    # Ordinary DIS_COM_Base_E shop panes retain less energy than the tall
    # arched opening. The broad Herbalist panes also survive filtering better
    # than the Alchemist's narrow lights. Compare after filtering in linear
    # light, but apply the gain to the authored sRGB channels together.
    gain = {"loft": 0.75, "dispensary": 0.82, "still_house": 0.86}[room]
    rgb = np.asarray(mask, dtype=np.float32)
    # Keep the faint fringe on the reveal. Never run this on a firebox.
    weight = np.clip((rgb[..., 0] - 48) / 80, 0, 1)
    scaled = rgb * (1 - (1 - gain) * weight[..., None])
    return Image.fromarray(np.rint(scaled).astype("uint8"))


def map_loft(mesh):
    """Map the loft paint to slot 0. Leave every other loop on the dark reserve."""
    paint, _, light = mesh.uv_layers
    windows = 0
    for face in mesh.polygons:
        u, v = paint.data[face.loop_start].uv
        if int(u * GRID) + (GRID - 1 - int(v * GRID)) * GRID != Tile.LOFT:
            continue
        windows += 1
        for i in face.loop_indices:
            u, v = paint.data[i].uv
            light.data[i].uv = (u - 0.75, v + 0.5)
    if windows != 4:
        raise ValueError(f"Expected four loft walls, got {windows}")


def dispensary_windows(sheet):
    """Cell 1. Two panes across the long walls, one on the returns.

    The rectangles are UV3 bounds for whole walls, in sheet pixels from
    the top left. The painted shutters and rails remain in silhouette.
    """
    import numpy as np
    from PIL import Image, ImageFilter

    for left, top, width, span, centres in DISPENSARY_WALLS:
        scale = 8
        h = 44
        y, x = np.mgrid[:h * scale, :width * scale] + 0.5
        x = span * (x / (width * scale) - 0.5)
        z = 32 * (0.5 - y / (h * scale))
        dx = np.minimum.reduce([abs(x - c) for c in centres])
        glass = (dx < 6) & (dx > 0.65) & (abs(z) < 7) & (abs(z - 1) > 0.725)
        core = Image.fromarray(glass.astype("uint8") * 255)
        # Bakers and DIS_COM_Base use amber panes with a diffuse fringe
        # outside the opening. Only the core follows the glass silhouette.
        def blur(radius):
            return np.asarray(core.filter(ImageFilter.GaussianBlur(radius * scale))) / 255

        falloff = np.clip(1 - 0.005 * dx**2 - 0.004 * (z + 1.5)**2, 0, 1)
        panes = (0.49 * glass + 0.20 * blur(0.65)) * falloff
        glow = 0.23 * blur(2.6) + 0.37 * blur(5.2)
        strength = panes + glow * np.clip((15 - abs(z)) / 3, 0, 1)
        rgb = np.clip(strength[..., None] * [181, 119, 32], 0, 255)
        cell = Image.fromarray(rgb.astype("uint8")).resize((width, h), Image.Resampling.LANCZOS)
        sheet.paste(window_exposure(cell, "dispensary"), (left, top))


DISPENSARY_WALLS = ((132, 10, 120, 90, (-16, 16)), (147, 74, 90, 66, (0,)))


def map_dispensary(mesh):
    """Register UV3 to the two painted upper wall panels on the 512² source."""
    paint, _, light = mesh.uv_layers
    found = [0, 0]
    for face in mesh.polygons:
        coords = [(512 * paint.data[i].uv.x, 512 * (1 - paint.data[i].uv.y))
                  for i in face.loop_indices]
        x, y = zip(*coords)
        bounds = tuple(round(v, 3) for v in (min(x), min(y), max(x), max(y)))
        for k, (a, b) in enumerate(((3, 277), (283, 509))):
            if bounds != (a, 3, b, 89):
                continue
            left, top, width, _, _ = DISPENSARY_WALLS[k]
            for i, (u, v) in zip(face.loop_indices, coords):
                light.data[i].uv = ((left + width * (u - a) / (b - a)) / 512,
                                    1 - (top + 44 * (v - 3) / 86) / 512)
            found[k] += 1
    if found != [2, 2]:
        raise ValueError(f"Expected two long and two short dispensary walls, got {found}")


def make_sheet(folder):
    """Keep the leaves, sill, mullion and hanging rail silhouetted against the light."""
    from pathlib import Path

    import numpy as np
    from PIL import Image, ImageFilter

    from .atlas import TILE

    # Top left 128² cell. The lower left corner of the sheet remains black
    # for the neutral UV3 islands of every prop sharing the building material.
    # This recipe owns only the first two cells. Keep the Alchemist window
    # and furnace masks and later allocations when regenerating the loft.
    shared = Path(__file__).resolve().parents[4] / "Civ Supply Chains/Textures/CSC_Quarter_Windows_E.dds"
    if shared.exists():
        with Image.open(shared) as previous:
            if previous.size != (512, 512):
                raise ValueError("Check the shared window atlas dimensions before rebuilding")
            sheet = previous.convert("RGB")
        sheet.paste((0, 0, 0), (0, 0, 256, 128))
    else:
        sheet = Image.new("RGB", (512, 512))
    with Image.open(folder / "Herbalist_B.png") as paint:
        x, y = 3 * TILE, 2 * TILE
        pixels = np.asarray(paint.convert("RGB").crop((x, y, x + TILE, y + TILE)))
    # Only the cool dark interior paint is open. Do this at source resolution
    # so the foreground foliage still occludes the core after mip filtering.
    mask = np.clip((76.0 - pixels.max(axis=2)) / 22, 0, 1)
    mask *= pixels[:, :, 2].astype(float) >= pixels[:, :, 0] * 0.87
    core = Image.fromarray((mask * 255).astype("uint8"))
    soft = np.asarray(core.filter(ImageFilter.GaussianBlur(4))) / 255
    halo = np.asarray(core.filter(ImageFilter.GaussianBlur(23))) / 255
    yy, xx = np.mgrid[0:TILE, 0:TILE] / TILE
    warmth = np.clip(1 - 2.8 * (xx - 0.46) ** 2 - 0.85 * ((yy * 2) % 1 - 0.64) ** 2, 0, 1)
    intensity = (0.53 * mask + 0.25 * soft + 0.48 * halo) * warmth
    rgb = np.clip(intensity[..., None] * [191, 139, 66], 0, 255)
    loft = Image.fromarray(rgb.astype("uint8")).resize((128, 128), Image.Resampling.LANCZOS)
    sheet.paste(window_exposure(loft, "loft"))
    dispensary_windows(sheet)
    sheet.save(folder / "CSC_Quarter_Windows_E.png")
