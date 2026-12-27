"""Register one purpose-painted Standard sheet. Each panel is used exactly once."""
from pathlib import Path
import sys
import json
from hashlib import sha256

import numpy as np
from PIL import Image

from workshop import CELLS


ORIGINALS = {"Workshop.png": "b17f71f75b184e122139b1d65f49ce6cc9c2ec04816958afa2cee60b81217e9d"}
# Edges traced in the 1254 square original. Half-open bounds exclude transitions.
CROPS = {
    "tile": (1, 1, 626, 352), "plaster": (629, 1, 939, 312),
    "stone": (943, 1, 1253, 312), "wood": (1, 355, 312, 625),
    "ridge": (315, 406, 625, 461), "fascia": (315, 532, 625, 625),
    "brick": (629, 315, 939, 625), "window": (943, 315, 1252, 624),
    "cloth": (1, 628, 236, 978), "weft": (239, 628, 548, 822),
    "warp": (239, 826, 548, 978), "flax": (552, 629, 704, 978),
    "clay": (708, 629, 939, 859), "fan": (942, 629, 1095, 775),
    "char": (1099, 629, 1253, 782), "madder": (942, 786, 1253, 1017),
    "timber": (1, 982, 390, 1115), "red": (197, 1119, 332, 1253),
    "dyed": (394, 982, 585, 1253), "board": (590, 982, 939, 1253),
    "sandstone": (942, 1020, 1253, 1253), "yarn": (708, 864, 939, 978)
}
# Some rectangular islands have spare space on either side of the visible face.
# Keep the entire motif inside its measured UV span. Extend only the outer edge.
FIT = {"cloth": (16, 278, 80, 394), "dyed": (179, 404, 221, 508),
       "ridge": (132, 162, 252, 190), "fan": (388, 265, 444, 311),
       "fascia": (132, 225, 252, 255)}
RESAMPLE = Image.Resampling.LANCZOS


def registered(out, service=False):
    path = out / "Source/Workshop.png"
    if sha256(path.read_bytes()).hexdigest() != ORIGINALS[path.name]:
        raise ValueError("Check UV registration before changing the Workshop painting.")
    sheet = Image.open(path).convert("RGB")
    assert sheet.size == (1254, 1254) and CROPS.keys() == CELLS.keys()
    original = Path("Civ Supply Chains/Textures") / (("CSC_TAILORS_Alt_B" if service else "CSC_TAILORS_B") + ".dds")
    archived = original.with_stem(original.stem + "_old")
    kit = np.asarray(Image.open(archived if archived.exists() else original))[:, :, :3]
    assert kit.shape == (1024, 1024, 3)
    # Match the kit's two purple swatches. Preserve variation from the brushwork.
    targets = {"tile": kit[28:206, 25:77].mean((0, 1)),
               "ridge": kit[28:206, 96:105].mean((0, 1))}
    targets["fan"] = targets["ridge"]
    # Keep warm light in the weave and dye. The original orange cast on the
    # supporting timbers competes with the cloth at Quarter scale.
    targets.update(wood=[128, 77, 46], timber=[128, 77, 46], board=[134, 83, 51],
                   fascia=[130, 77, 47], brick=[171, 87, 52], stone=[165, 141, 116],
                   sandstone=[191, 161, 133], clay=[174, 76, 46], warp=[204, 172, 133])
    contrast = {"tile": .66, "ridge": .70, "wood": 1.08, "timber": 1.06,
                "board": .94, "warp": .72}
    for key, box in CROPS.items():
        src = sheet.crop(box)
        if key == "yarn":
            from inset import DYES
            # Re-register the painted yarn weave to the five terrace lengths.
            strand=src.crop((47,0,90,src.height))
            for i,swatch in enumerate(DYES):
                lo,hi=[round(j*src.width/len(DYES)) for j in (i,i+1)]
                region=(lo,0,hi,src.height)
                tone=list(bytes.fromhex(swatch))
                rgb=np.asarray(strand.resize((hi-lo,src.height),RESAMPLE),float)
                colour = (rgb-rgb.mean((0,1)))*.65 + tone
                src.paste(Image.fromarray(np.rint(colour).clip(0,255).astype("uint8")),region)
        if key in targets:
            pixels = np.asarray(src, float)
            painted = (pixels-pixels.mean((0, 1)))*contrast.get(key, .85) + targets[key]
            src = Image.fromarray(np.rint(painted).clip(0, 255).astype("uint8"))
        yield key, src


def register(out, service=False):
    dest = out / "maps"
    dest.mkdir(exist_ok=True)
    master = Image.new("RGB", (2048, 2048))
    for key, src in registered(out, service):
        x, y, r, b = CELLS[key]
        left, top, right, bottom = FIT.get(key, (x+4, y+4, r-4, b-4))
        assert x+4 <= left < right <= r-4 and y+4 <= top < bottom <= b-4
        img = src.resize(((right-left)*4, (bottom-top)*4), RESAMPLE)
        bleed = np.pad(np.asarray(img), (((top-y)*4, (b-bottom)*4),
                                         ((left-x)*4, (r-right)*4), (0, 0)), mode="edge")
        master.paste(Image.fromarray(bleed), (x*4, y*4))
    master.save(dest / "B_source.png")
    master.resize((512, 512), RESAMPLE).save(dest / "B.png")
    (out / "Source/registration.json").write_text(json.dumps({
        "originals": ORIGINALS, "crops": CROPS, "uv_rectangles": CELLS, "fits": FIT
    }, indent=2))


if __name__ == "__main__":
    register(Path(sys.argv[1]),"--service" in sys.argv)

