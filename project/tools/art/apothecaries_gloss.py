"""Stage the three painted Apothecaries G/M cells. Use --shop for the legacy pilot.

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
STILL_G = {
    "roof": 79, "lime": 29, "stone": 39, "wood": 58, "trim": 83,
    "brick": 37, "window": 52, "arch": 52, "door": 46, "vent": 44,
    "leather": 69, "brass": 156, "iron": 138, "copper": 155,
    "fire": 39, "char": 36, "board": 42, "aqua": 174, "amber": 174,
    "violet": 176, "blocks": 38, "leaf": 44, "mineral": 107,
}


def metalness(b, recipe):
    """Linear masks in the current paint frame. Glass and glaze are dielectrics."""
    m = np.zeros(b.shape[:2], dtype=np.uint8)
    if recipe == "herbalist":
        return m
    r, g, blue = b.astype(float).transpose(2, 0, 1)
    gold = np.clip(np.minimum.reduce(((r-140)/54, (g-90)/51, (g-blue-29)/40)), 0, 1)
    # Exclude dim reflections on polished wood between adjacent drawers.
    gold[gold < .25] = 0
    if recipe == "alchemist":
        from alchemist.surfaces import RECT
        scale = len(m)//512
        for metal in ("brass", "iron", "copper"):
            x, y, u, v = np.array(RECT[metal])*scale
            m[y:v, x:u] = 175
        knob = np.s_[223*scale:235*scale, 421*scale:435*scale]
        m[knob] = np.rint(175*gold[knob])
    elif recipe == "apothecary":
        m[432:468, 492:512] = 176  # Dedicated brass swatch
        # Restrict brass to the painted pulls, door rings and rivets. The
        # old texture's dark recess in the arch also carried a metallic mask.
        for x, y, u, v in ((308, 383, 380, 456), (308, 153, 394, 211), (118, 274, 161, 325)):
            m[y:v, x:u] = np.rint(200*gold[y:v, x:u])
    else:
        raise ValueError(f"Unknown metalness recipe {recipe}")
    return m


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
    return gloss(b, n, metal, recipe, levels)


def gloss(b, n, metal, recipe, levels):
    r, g, blue = b.transpose(2, 0, 1)
    # Use local contrast for grain and tile edges. Do not copy baked lighting
    # or global pigment brightness into gloss. Grooves break up highlights.
    luma = b @ [.299, .587, .114]
    blur = np.array(Image.fromarray(luma.astype("uint8")).filter(ImageFilter.GaussianBlur(len(b)/256)))
    grain = np.clip((luma - blur) * .32, -14, 11)
    slope = np.linalg.norm(n[:, :, :2] - 128, axis=2)
    # Warm bevels on the masonry can approach the hue of cut wood. Feather
    # that classification, keeping the bright limestone on the matte side.
    oak = np.clip((r * .84 - g) / 22, 0, 1) * np.clip((175-r)/42, 0, 1)
    ceramic = np.clip((blue-r*.94)/18, 0, 1)
    profile = texture_check.profile_for(recipe)
    result = np.zeros(b.shape[:2], dtype=np.uint8)
    for name, _, rect in texture_check.regions(profile):
        x, y, end, bottom = np.rint(np.array(rect)*len(b)).astype(int)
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
        if recipe == "alchemist" and name in ("window", "arch"):
            # Panes are cool slate-blue, with warm wood framing.
            value += 94*np.clip((blue-r+2)/20, 0, 1)[area]
        elif name in ("window", "loft"):
            value[(r + g + blue < 167)[area]] = 42
        if name == "recessed ceramics":
            value[(r + g + blue < 98)[area]] = 35
        value = np.maximum(value, np.where(metal[area] > 0, 38 + metal[area] * .64, 0))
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


def pack_scalar(source, dest, cells):
    """Only touch the three building cells, including their own mip chains."""
    header, _ = load_dds(source, 1024, 1)
    data = bytearray(source.read_bytes())
    offset = len(header)
    for level in range(10):
        size = 1024 >> level
        side = size//2
        pixels = np.frombuffer(data, np.uint8, size*size, offset).reshape(size, size)
        for i, patch in enumerate(cells):
            x, y = i%2*side, i//2*side
            pixels[y:y+side, x:x+side] = patch
        offset += size*size
        if side > 1:
            cells = [half(patch) for patch in cells]
    if offset + 1 != len(data):
        raise ValueError("Unexpected scalar mip layout")
    # The final 1x1 is the only mip shared by all four quadrants.
    data[offset] = int(half(pixels)[0, 0])
    dest.write_bytes(data)


def quarter(out, art):
    out.mkdir(exist_ok=True, parents=True)
    maps = {s: load_dds(TEX/(ATLAS.format(s)+".dds"), 1024, 4)[1] for s in ("B", "N")}
    packed = {"G": [], "M": []}
    for i, (recipe, levels) in enumerate((("herbalist", HERBS), ("apothecary", SHOP_G),
                                          ("alchemist", STILL_G))):
        x, y = i%2*512, i//2*512
        b, n = [maps[s][y:y+512, x:x+512, :3].astype(float) for s in ("B", "N")]
        # Keep the existing double-resolution Alchemist authoring masters.
        if recipe == "alchemist":
            source = art/"Alchemist/Source"
            high = [np.asarray(Image.open(source/(s+".png")).convert("RGB"), float) for s in ("B","N")]
            for master, current in zip(high, (b, n)):
                down = master.reshape(512, 2, 512, 2, 3).mean((1, 3))
                if np.abs(down-current).mean() > 1:
                    raise ValueError("Alchemist master and packed cell differ")
            b, n = high
        m = metalness(b, recipe)
        g = gloss(b, n, m, recipe, levels)
        for slot, pixels in (("G", g), ("M", m)):
            Image.fromarray(pixels).save(out/(recipe.capitalize()+"_"+slot+".png"))
            packed[slot].append(half(pixels) if len(pixels) == 1024 else pixels)
    for slot, cells in packed.items():
        name = ATLAS.format(slot)
        dest = out/(name+".dds")
        pack_scalar(TEX/dest.name, dest, cells)
        Image.fromarray(load_dds(dest, 1024, 1)[1][:,:,0]).save(out/(name+".png"))
    texture_check.check([(out/(ATLAS.format("G")+".dds"), "G", texture_check.profile_for(recipe),
                          (x, y, x+.5, y+.5)) for recipe, x, y in (
                              ("herbalist", 0, 0), ("apothecary", .5, 0), ("alchemist", 0, .5))],
                        out/"quarter-gloss.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--shop", type=Path, help="Legacy standalone Apothecary DDS folder")
    parser.add_argument("--art", type=Path, default=Path.home()/"Desktop/Working Files/3D Art/APOTHECARIES")
    args = parser.parse_args()
    if args.out.resolve().is_relative_to(ROOT):
        parser.error("Use a separate staging folder")
    if args.shop:
        stage(TEX, args.out, "herbalist")
        stage(args.shop, args.out, "apothecary")
    else:
        quarter(args.out, args.art)
