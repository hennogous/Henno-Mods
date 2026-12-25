"""Stage one 512² Quarter AO2 cell and its linear R8 mip chain. Preserve neighbours."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from pack_herbalist_atlas import ROOT, TEX, load_dds


def half(pixels):
    h, w = pixels.shape
    return ((pixels.reshape(h // 2, 2, w // 2, 2).sum(axis=(1, 3)) + 2) // 4).astype(np.uint8)


def pack(source, out, quarter, cell):
    if out.resolve().is_relative_to(ROOT):
        raise ValueError("Stage in a separate review folder")
    out.mkdir(parents=True, exist_ok=True)
    name = f"CSC_Atlas_AO2_{quarter}"
    original = TEX / (name + ".dds")
    template = original if original.exists() else TEX / f"CSC_Atlas_AO_{quarter}.dds"
    header, _ = load_dds(template, 1024, 1)
    # Firaxis scalar DDS uses DDPF_RGB and an 8-bit red mask. An ordinary
    # luminance header can crash AE even when the preview appears correct.
    fields = np.frombuffer(header, "<u4")
    if tuple(fields[[7, 20, 22, 23]]) != (11, 0x40, 8, 255):
        raise ValueError("Expected the tested Firaxis R8 header with 11 levels")
    if original.exists():
        existing, pixels = load_dds(original, 1024, 1)
        if header != existing:
            raise ValueError("Check existing AO2 header before merging")
        atlas = pixels[:, :, 0].copy()
    else:
        atlas = np.full((1024, 1024), 255, np.uint8)
    with Image.open(source) as image:
        if image.size != (1024, 1024):
            raise ValueError("Expected a 2x supersampled quadrant")
        tile = half(np.asarray(image.getchannel("R")))
    y, x = divmod(cell, 2)
    atlas[y*512:(y+1)*512, x*512:(x+1)*512] = tile
    Image.fromarray(atlas).save(out / (name + ".png"))
    # Neighbouring cells can have authored lower mips. Replace this quadrant
    # at each resolution and average only the shared final 1x1 texel.
    size = template.stat().st_size
    data = bytearray(original.read_bytes() if original.exists()
                     else header + b"\xff" * (size - len(header)))
    offset = len(header)
    if len(data) != size:
        raise ValueError("Incomplete AO mip chain")
    for level in range(10):
        side = 1024 >> level
        edge = side // 2
        pixels = np.frombuffer(data, np.uint8, side * side, offset).reshape(side, side)
        pixels[y*edge:(y+1)*edge, x*edge:(x+1)*edge] = tile
        offset += pixels.size
        if edge > 1:
            tile = half(tile)
    if offset != size - 1:
        raise ValueError("Unexpected AO mip chain length")
    data[offset] = round(float(pixels.mean()))
    (out / (name + ".dds")).write_bytes(data)
    descriptor = template.with_suffix(".tex").read_bytes()
    (out / (name + ".tex")).write_bytes(descriptor.replace(template.stem.encode(), name.encode()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--quarter", required=True, choices=["APOTHECARIES", "BAKERS", "TAILORS"])
    parser.add_argument("--cell", type=int, required=True, choices=range(4),
                        help="0 top left, 1 top right, 2 bottom left, 3 bottom right")
    args = parser.parse_args()
    pack(args.source, args.out, args.quarter, args.cell)
