"""Shared quarter window sheet. UV3 is independent of the surface and AO atlases."""

from .atlas import GRID, Tile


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


def make_sheet(folder):
    """Keep the leaves, sill, mullion and hanging rail silhouetted against the light."""
    import numpy as np
    from PIL import Image, ImageFilter

    from .atlas import TILE

    # Top left 128² cell. The lower left corner of the sheet remains black
    # for the neutral UV3 islands of every prop sharing the building material.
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
    sheet.paste(Image.fromarray(rgb.astype("uint8")).resize((128, 128), Image.Resampling.LANCZOS))
    sheet.save(folder / "CSC_Quarter_Windows_E.png")
