"""Report exact map matches separately from renderer-dependent colour differences."""

import json

import numpy as np
from PIL import Image


def compare(out, reference, name, draft=False):
    report = {}
    targets = (
        ["scale"]
        if draft
        else [
            "standard",
            "expanded",
            "back",
            "scale",
            "quarter",
            "expanded-scale",
            "plan",
            "base-only",
            "west-on",
            "east-on",
        ]
    )
    targets += [name + "_" + c for c in ("B", "N", "H", "A")]
    for stem in targets:
        file = stem + ".png"
        ref = reference / file
        if not ref.is_file() and stem in (name + "_B", name + "_H", name + "_N"):
            ref = reference.parent / "skin3" / file

        def read(p):
            with Image.open(p) as im:
                return np.asarray(im.convert("RGB"), dtype=np.int16)

        lhs, rhs = read(ref), read(out / file)
        if lhs.shape != rhs.shape:
            raise ValueError(f"Size mismatch for {file}")
        delta = np.abs(lhs - rhs)
        report[file] = dict(
            mean=float(delta.mean()),
            maximum=int(delta.max()),
            different_pixels=int(np.any(delta != 0, axis=2).sum()),
        )
    (out / "comparison.json").write_text(json.dumps(report, indent=2))
    for k, v in report.items():
        exact = k in {name + "_" + c + ".png" for c in "BNH"}
        if (exact and v["maximum"]) or v["mean"] > 1.0:
            raise ValueError(f"Inspect {k}: {v}")


def verify_projection(out, name, original):
    """Check the final saved normal data, including its orientation and unchanged neighbours."""
    from .atlas import BORDER, GRID, TILE, Herb

    def pixels(c):
        with Image.open(out / (name + "_" + c + ".png")) as im:
            return np.array(im.convert("RGB"))

    baked = pixels("N")
    height = pixels("H")[:, :, 0].astype(float)
    x, y = Herb.LEAVES % GRID * TILE, Herb.LEAVES // GRID * TILE
    outside = np.any(baked != original, axis=2)
    outside[y : y + TILE, x : x + TILE] = False
    if outside.any():
        raise ValueError("Projection changed a neighbouring swatch")
    crop = np.s_[y + BORDER : y + TILE - BORDER, x + BORDER : x + TILE - BORDER]
    dy, dx = np.gradient(height[crop])
    n = baked[crop].astype(float) / 127.5 - 1
    corr = [
        float(np.corrcoef(s.ravel(), n[:, :, i].ravel())[0, 1]) for i, s in enumerate((-dx, dy))
    ]
    lengths = np.linalg.norm(n, axis=2)
    if not all(c > 0.6 for c in corr) or np.max(abs(lengths - 1)) > 0.02:
        raise ValueError(f"Check tangent axes and unit normals: {corr}")
    dest = out / "projection.json"
    data = json.loads(dest.read_text())
    data.update(gradient_correlation=corr, changed_outside=0)
    dest.write_text(json.dumps(data, indent=2))
