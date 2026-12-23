"""Stage linear R8 Herbalist and Apothecary gloss from registered material areas.

The two paints share UV1. Use Standard for surface wear so the roof colour
reversal never flips roughness. The older standalone study and the latest
dispensary have different jar and sign placements. Read each job's own B/N/M.
"""
import argparse
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageFilter

from pack_herbalist_atlas import ROOT, TEX, load_dds
from pack_quarter_ao2 import half

sys.path.insert(0, str(ROOT / "project/tools/blender"))
from csc_model import texture_check

ATLAS = "CSC_Atlas_{}_APOTHECARIES"
SHOP = "CSC_APOTHECARIES_Apothecary_{}"
# Linear 8-bit G. Keep pitch, unsealed clay, plaster and fabric quiet.
# The shallow highlights on worn slate sit below those on fired glaze.
HERBS = {
    "plaster": 44, "roof": 98, "oak": 75, "stone": 54,
    "window": 78, "door": 72, "porcelain": 152, "wicker": 48,
    "wheel": 69, "strapped beam": 73, "leaves": 74, "loft": 62,
    "awning": 35, "trim": 107, "stalks": 42, "terracotta": 60,
}
SHOP_G = {
    "dressed stone": 54, "blue slate": 101, "oiled oak": 88,
    "upper front and rear": 47, "cut arch and attic louvre": 52,
    "glazed ridge": 135, "receiving doors and window": 55, "staff entry": 52,
    "counter inlay": 94, "paving": 48, "walnut": 86, "blue fascia": 91,
    "aqua": 161, "madder": 151, "linen": 33, "brass": 165,
    "recessed ceramics": 61, "medicine drawers": 84, "porcelain wrap": 153,
    "gable truss": 48, "upper returns": 47,
}


def generate(folder, recipe):
    herbalist = recipe == "herbalist"
    template, levels = (ATLAS, HERBS) if herbalist else (SHOP, SHOP_G)
    side = 1024 if herbalist else 512

    def channel(slot):
        path = folder / (template.format(slot) + ".dds")
        with Image.open(path) as image:
            if image.size != (side, side):
                raise ValueError(f"Unexpected size for {path}")
            return np.array(image.convert("RGB"), dtype=float)[:512, :512]

    b, n, metal = channel("B"), channel("N"), channel("M")[:, :, 0]
    r, g, blue = b.transpose(2, 0, 1)
    # Use local contrast for grain and tile edges. Do not copy baked lighting
    # or global pigment brightness into gloss. Grooves break up highlights.
    luma = b @ [.299, .587, .114]
    blur = np.array(Image.fromarray(luma.astype("uint8")).filter(ImageFilter.GaussianBlur(2)))
    grain = np.clip((luma - blur) * .32, -14, 11)
    slope = np.linalg.norm(n[:, :, :2] - 128, axis=2)
    # Warm bevels on the masonry can approach the hue of cut wood. Feather
    # that classification, keeping the bright limestone on the matte side.
    oak = np.clip((r * .84 - g) / 22, 0, 1) * np.clip((175-r)/42, 0, 1)
    ceramic = np.clip((blue-r*.94)/18, 0, 1)
    profile = texture_check.profile_for(recipe)
    result = np.zeros((512, 512), dtype=np.uint8)
    for name, _, rect in texture_check.regions(profile):
        x, y, end, bottom = np.rint(np.array(rect)*512).astype(int)
        area = np.s_[y:bottom, x:end]
        value = np.full((bottom-y, end-x), levels[name], dtype=float)
        if name in ("upper front and rear", "upper returns", "gable truss",
                    "cut arch and attic louvre", "staff entry", "receiving doors and window"):
            value += (79 - value) * oak[area]
            value[(blue > r * 1.25)[area]] = 104
        if name == "recessed ceramics":
            value += (151-value)*np.maximum(ceramic[area], np.clip((blue[area]-120)/42, 0, 1))
        if name == "cut arch and attic louvre":
            # The enamel jar on the sign occupies a small inset in the arch field.
            sign = np.s_[189-y:208-y, 57-x:77-x]
            value[sign] += (151-value[sign]) * ceramic[area][sign]
        if name in ("window", "loft"):
            value[(r + g + blue < 167)[area]] = 42
        if name == "recessed ceramics":
            value[(r + g + blue < 98)[area]] = 35
        value = np.maximum(value, 38 + metal[area] * .64)
        value += grain[area] - np.minimum(slope[area]*.18, 19)
        result[area] = np.rint(np.clip(value, 18, 192)).astype(np.uint8)
    # Extend the nearest registered surface into gutters before mip generation.
    from scipy.ndimage import distance_transform_edt
    nearest = distance_transform_edt(result == 0, return_distances=False, return_indices=True)
    return result[tuple(nearest)]


def stage(folder, out, recipe):
    herbalist = recipe == "herbalist"
    name = (ATLAS if herbalist else SHOP).format("G")
    side = 1024 if herbalist else 512
    source = folder / (name + ".dds")
    header, _ = load_dds(source, side, 1)
    fields = np.frombuffer(header, "<u4")
    if tuple(fields[[7, 20, 22, 23]]) != (side.bit_length(), 0x40, 8, 255):
        raise ValueError(f"Check Firaxis scalar DDS header in {source}")
    out.mkdir(exist_ok=True, parents=True)
    tile = generate(folder, recipe)
    master = out / (recipe.capitalize() + "_G.png")
    Image.fromarray(tile).save(master)
    data = bytearray(source.read_bytes())
    pos = len(header)
    # Preserve the other three cells including their authored mip levels.
    for size in (2**i for i in reversed(range(side.bit_length()))):
        level = np.frombuffer(data, np.uint8, size*size, pos).reshape(size, size)
        level[:len(tile), :len(tile)] = tile
        if size == side:
            Image.fromarray(level).save(out / (name + ".png"))
        if size > 1:
            tile = half(level if size == 2 else tile)
        pos += level.size
    if pos != len(data):
        raise ValueError("Unexpected mip chain")
    dest = out / source.name
    dest.write_bytes(data)
    profile = texture_check.profile_for(recipe)
    texture_check.check([(master, "G", profile),
                         (dest, "G", profile, (0, 0, 512/side, 512/side))],
                        out / (recipe + "-gloss.json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--shop", type=Path, default=TEX, help="Standalone Apothecary DDS folder")
    args = parser.parse_args()
    if args.out.resolve().is_relative_to(ROOT):
        parser.error("Use a separate staging folder")
    stage(TEX, args.out, "herbalist")
    stage(args.shop, args.out, "apothecary")
