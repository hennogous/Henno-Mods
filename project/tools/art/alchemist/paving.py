"""Generate the Alchemist's fitted ground decal from CSC's painted cobble courses."""

import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, label

from surfaces import A

DONOR = "CSC_APOTHECARIES_Apothecary_Cobbles"
MATERIAL = A + "_Cobbles"
# The Apothecary running bond uses 90 by 46 texels with a 45 texel closer.
# One half-stone spans 5.2 units in the local frame before the common .70 scale.
ORIGIN = (-106.4, 29.2)
PITCH = 5.2 / 45
SIZE = 2048

# Convex receiver in workshop coordinates. Keep the edges in the clear
# border of both maps so that the paint alone determines the stone ends.
OUTLINE = (
    (-104, -86),
    (-76, -114),
    (-28, -134),
    (76, -134),
    (126, -84),
    (126, 27),
    (65, 27),
    (-104, -26),
)

# End-exclusive half-stone intervals. Rows increase towards the road.
# Leave a short return around the amber receiver and wind the other end
# past the tower steps. The front follows the shared 04/05 road bend.
ROWS = [
    (37, 41),
    (36, 42),
    (35, 43),
    (35, 43),
    (34, 43),
    (32, 43),
    (27, 43),
    (27, 43),
    (27, 43),
    (27, 43),
    (27, 43),
    (4, 43),
    (3, 43),
    (2, 43),
    (2, 43),
    (2, 43),
    (2, 43),
    (2, 43),
    (3, 43),
    (5, 42),
    (5, 40),
    (6, 39),
    (7, 38),
    (11, 37),
    (15, 36),
    (17, 34),
    (20, 30),
]


def uv(x, y):
    return (x - ORIGIN[0]) / (PITCH * SIZE), (ORIGIN[1] - y) / (PITCH * SIZE)


def stones():
    # Keep one continuous course behind the terrace toe. Higher rows return
    # only along its sides so the paving reads as an apron even in Unbuilt.
    for j, (left, right) in enumerate(ROWS, 2):
        spans = [(left, 9), (27, right)] if 13 <= j <= 16 else [(left, right)]
        for i, end in spans:
            while i < end:
                width = 1 if (i + j) % 2 or i + 1 == end else 2
                yield 45 * i, 46 * j, width * 45
                i += width


def sheet():
    mask = np.zeros((SIZE, SIZE), np.uint8)
    for x, y, width in stones():
        mask[y : y + 46, x : x + width] = 1
    assert label(mask)[1] == 1
    # Fade compacted dirt beyond the last bevel. No tile face is cropped.
    outside = distance_transform_edt(1 - mask).astype(np.float32)
    return np.rint(
        255 * np.where(mask, 1, 0.65 * np.clip(1 - outside / 43, 0, 1) ** 1.5)
    ).astype(np.uint8)


def paint(src, channel, alpha):
    src = np.asarray(Image.open(src).convert("RGBA"))
    assert src.shape == (1024, 2048, 4)
    dst = np.empty((SIZE, SIZE, 4), np.uint8)
    dst[:, :, :3] = (170, 129, 79) if channel == "B" else (90, 90, 90)
    dst[:, :, 3] = alpha
    # Sample the interior courses of the approved donor. Both channels use
    # the same sequence. Square closers keep both outer bevels.
    rng = np.random.default_rng(42)
    for x, y, width in stones():
        j = rng.integers(9, 17)
        u = 42 + 45 * (j % 2) + 90 * rng.integers(6, 16)
        v = 46 * j - 19
        tile = src[v : v + 46, u : u + 90]
        assert tile[2:-2, 2:-2, 3].min() > 249
        if width == 45:
            tile = np.concatenate((tile[:, :22], tile[:, -23:]), axis=1)
        dst[y : y + 46, x : x + width, :3] = tile[:, :, :3]
    return Image.fromarray(dst)


def check_border(alpha):
    """Require room for bilinear filtering beyond every visible texel."""
    y, x = np.nonzero(alpha)
    polygon = np.array([uv(*point) for point in OUTLINE]) * alpha.shape[::-1]
    # V increases down the texture, so the interior is on the right.
    for (u, v), (du, dv) in zip(polygon, np.roll(polygon, -1, axis=0) - polygon):
        distance = (x + 0.5 - u) * dv - (y + 0.5 - v) * du
        if distance.min() < np.hypot(du, dv):
            raise ValueError(f"Apron clips the painted border near {u:g}, {v:g}")


def build(out):
    out.mkdir(exist_ok=True, parents=True)
    mask = sheet()
    mod = Path.home() / "Desktop/Working Files/3D Art/Decals/CSC_ALL_Decals/Sources"
    for channel in "BH":
        source = mod / "Textures" / (DONOR + "_" + channel + ".dds")
        target = out / (MATERIAL + "_" + channel)
        level = paint(source, channel, mask).resize((1024, 1024), Image.Resampling.BOX)
        check_border(np.asarray(level.getchannel("A")))
        level.save(target.with_suffix(".png"))
        # Same uncompressed RGBA8 layout as the donor, with a square chain.
        header = bytearray(source.read_bytes()[:128])
        assert struct.unpack_from("<4I", header, 92) == (
            255,
            65280,
            16711680,
            4278190080,
        )
        struct.pack_into("<5I", header, 12, 1024, 1024, 4096, 1, 11)
        with target.with_suffix(".dds").open("wb") as stream:
            stream.write(header)
            for i in range(11):
                stream.write(
                    level.resize((1024 >> i, 1024 >> i), Image.Resampling.BOX).tobytes()
                )
        tex = (
            source.with_suffix(".tex")
            .read_bytes()
            .replace(DONOR.encode(), MATERIAL.encode())
        )
        tex = tex.replace(b"<m_Width>2048", b"<m_Width>1024").replace(
            b"<m_NumMipMaps>12", b"<m_NumMipMaps>11"
        )
        target.with_suffix(".tex").write_bytes(tex)
    mat = mod / "Materials" / (DONOR + ".mtl")
    (out / (MATERIAL + ".mtl")).write_bytes(
        mat.read_bytes().replace(DONOR.encode(), MATERIAL.encode())
    )


if __name__ == "__main__":
    build(Path(sys.argv[1]))
