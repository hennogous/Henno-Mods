"""Pack the approved Herbalist paint and joint AO without changing other atlas cells.

Run on the authoring PNGs. No dependency on a particular scratch folder.
The caller reviews the staged DDS files before promoting them to ModBuddy.
"""
import argparse
from pathlib import Path
import subprocess

import numpy as np


ROOT = Path(__file__).resolve().parents[3]
TEXCONV = ROOT / "project/tools/directxtex/texconv.exe"
TEX = ROOT / "Civ Supply Chains/Textures"


def load_dds(path, size, channels):
    data = path.read_bytes()
    if data[:4] != b"DDS " or data[84:88] == b"DX10":
        raise ValueError(f"Expected legacy uncompressed DDS at {path}")
    if tuple(np.frombuffer(data, "<u4", 2, 12)) != (size, size) or int.from_bytes(data[88:92], "little") != 8 * channels:
        raise ValueError(f"Unexpected DDS layout at {path}")
    return data[:128], np.frombuffer(data, np.uint8, size * size * channels, 128).reshape(size, size, channels)


def patch(source, slot, folder):
    size = 496 if slot == "AO" else 512
    # Match the existing game channel formats. Use sRGB filtering for colour
    # and keep the tangent and AO channels linear.
    subprocess.run([TEXCONV, "-nologo", "-y", "--ignore-srgb", "-m", "1",
                    "-w", str(size), "-h", str(size), "-if", "FANT",
                    "-f", "R8G8B8A8_UNORM", *(["-srgb"] if slot.startswith("B") else []),
                    "-o", folder, source], check=True)
    _, pixels = load_dds(folder / (source.stem + ".dds"), size, 4)
    if slot == "N":
        vec = pixels[:, :, :3].astype(float) - 127.5
        length = np.linalg.norm(vec, axis=2, keepdims=True)
        if length.min() < 1:
            raise ValueError("Degenerate normal in reduced sheet")
        pixels = pixels.copy()
        pixels[:, :, :3] = np.rint(127.5 * (1 + vec / length)).astype(np.uint8)
    return pixels


def pack(master, ao, out):
    if out.resolve().is_relative_to(ROOT):
        raise ValueError("Stage in a separate review folder")
    work = out / "patches"
    work.mkdir(parents=True, exist_ok=True)
    for slot in ("B", "B_2", "N", "AO"):
        name = "CSC_Atlas_" + slot.split("_")[0] + "_APOTHECARIES"
        if slot == "B_2":
            name += "_2"
        original = TEX / (name + ".dds")
        if slot == "B_2" and not original.exists():
            original = TEX / "CSC_Atlas_B_APOTHECARIES.dds"
        channels = 1 if slot == "AO" else 4
        header, _ = load_dds(original, 1024, channels)
        data = bytearray(original.read_bytes())
        tile = patch(ao if slot == "AO" else master / ("Herbalist_" + slot + ".png"), slot, work)
        if slot == "AO":
            # 16 px white reserve on two edges for the unlit shell and moving gates.
            padded = np.full((512, 512, 1), 255, np.uint8)
            padded[:496, :496] = tile[:, :, :1]
            tile = padded
        # The existing 11-level atlas uses a box reduction. Replace only the
        # top-left region of each mip. The last 1x1 represents all four cells.
        offset = len(header)
        side = 1024
        while side:
            level = np.frombuffer(data, np.uint8, side * side * channels, offset).reshape(side, side, channels)
            level[:len(tile), :len(tile)] = tile
            offset += level.size
            if side > 1:
                child = tile if side > 2 else level
                tile = ((child.reshape(len(child)//2, 2, len(child)//2, 2, channels)
                         .sum(axis=(1, 3)) + 2) // 4).astype(np.uint8)
            side //= 2
        if offset != len(data):
            raise ValueError(f"Expected complete 1K mip chain in {original}")
        (out / (name + ".dds")).write_bytes(data)
        descriptor = original.with_suffix(".tex").read_bytes()
        (out / (name + ".tex")).write_bytes(descriptor.replace(original.stem.encode(), name.encode()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("master", type=Path)
    parser.add_argument("ao", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    pack(args.master, args.ao, args.out)
