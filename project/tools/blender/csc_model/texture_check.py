"""Audit generated Civ VI paint, normal and gloss maps within their UV allocations."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

# Conservative lower bounds, calibrated on CSC's Herbalist against Storage M
# and the Pantry Water Mill, Library and Market. These are screening thresholds,
# not paint targets. See README for the required actual-material comparison.
#               B luminance span, B edge response, N tangent spread
LIMITS = {
    "standard": (18, 3, 8),
    "roof": (40, 11, 20),
    "timber": (38, 5, 13),
    "masonry": (38, 6, 14),
    "joinery": (55, 10, 15),
    "quiet": (10, 1.5, 3),
}


def regions(profile):
    """Expand a regular atlas or use named UV rectangles for irregular sheets."""
    if "cells" in profile:
        cols, rows = profile["grid"]
        pad = profile.get("inset", 0)
        cells = profile["cells"]
        if not (cols > 0 and rows > 0 and 0 <= pad < .5 and len(cells) == cols * rows):
            raise ValueError("Provide one named material per cell and a fractional inset below 0.5")
        for i, (name, role) in enumerate(cells):
            y, x = divmod(i, cols)
            yield name, role, [(x + pad)/cols, (y + pad)/rows, (x + 1 - pad)/cols, (y + 1 - pad)/rows]
    elif profile.get("regions"):
        for name, (role, rect) in profile["regions"].items():
            yield name, role, rect
    else:
        raise ValueError("Empty texture review profile")


def measure(patch, slot, role):
    """Screen for detail that survives filtering, excluding constant tilt and ramps."""
    contrast, edge, relief = LIMITS[role]
    src = patch.convert("L" if slot == "B" else "RGB")
    # Use a fixed review footprint per material, independent of atlas resolution.
    # This is a box-filtered proxy, not a claim about the engine's active mip.
    size = 30 if slot == "B" else 60
    small = np.asarray(src.resize((size, size), Image.Resampling.BOX), dtype=float)
    issues = []
    if slot == "B":
        spread = np.ptp(np.percentile(small, [2, 98]))
        # Second differences reject a plain gradient with lots of global contrast.
        response = np.mean([np.abs(np.diff(small, n=2, axis=i)).mean() for i in (0, 1)])
        score = dict(luma_span=spread, edges=response)
        if spread < contrast or response < edge:
            issues.append("weak painted detail")
        before, after = np.asarray(src).std(), small.std()
    else:
        # Measure variation about the mean, so even a tilted flat normal fails.
        xy = small[..., :2].std(axis=(0, 1))
        after = np.linalg.norm(xy)
        before = np.linalg.norm(np.asarray(src)[..., :2].std(axis=(0, 1)))
        score = dict(x=xy[0], y=xy[1], relief=after)
        if after < relief or (role == "roof" and min(xy) < 10):
            issues.append("flat or weak normals")
    # Fine random noise can inflate contrast and normal spread on the master.
    score["retained"] = after / max(before, .01)
    if score["retained"] < .32:
        issues.append("detail lost under filtering")
    return {k: round(float(v), 3) for k, v in score.items()}, issues


def gloss_scores(patch):
    # G is linear red. Filter before comparing materials so single bright
    # pixels and uncorrelated grain cannot stand in for a glazed surface.
    red = patch.convert("RGB").getchannel("R")
    small = red.resize(tuple(min(d, 24) for d in red.size), Image.Resampling.BOX)
    lo, mid, hi = np.percentile(np.asarray(small), [10, 50, 90])
    return dict(p10=float(lo), median=float(mid), p90=float(hi))


def gloss_issues(scores, profile):
    # A quiet, uniformly matte swatch is fine. Check the spread across
    # the whole allocation and the ordering of known material pairs.
    if len(scores) == 1:
        region = next(iter(scores.values()))
        span = region["p90"] - region["p10"]
    else:
        span = np.ptp([r["median"] for r in scores.values()])
    if span < 12:
        yield "flat or indistinguishable gloss across the allocation"
    for shiny, matte, minimum in profile.get("gloss_pairs", []):
        gap = scores[shiny]["median"] - scores[matte]["median"]
        if gap < minimum:
            yield f"gloss {shiny} vs {matte} differs by {gap:g}, expected at least {minimum}"


def audit(path, slot, profile, atlas=(0, 0, 1, 1)):
    if slot not in ("B", "N", "G"):
        raise ValueError("Expected B, N or G")
    report = dict(file=path.name, slot=slot, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                  regions={}, findings=[])
    with Image.open(path) as sheet:
        bounds = np.asarray(atlas).reshape(2, 2)
        if not (np.all(bounds[0] < bounds[1]) and bounds.min() >= 0 and bounds.max() <= 1):
            raise ValueError("Invalid atlas bounds")
        for name, role, rect in regions(profile):
            uv = np.asarray(rect).reshape(2, 2)
            if (not name or name in report["regions"] or not np.all(uv[0] < uv[1])
                    or not (uv.min() >= 0 and uv.max() <= 1)):
                raise ValueError(f"Invalid region {name!r}")
            area = np.rint((bounds[0] + (bounds[1] - bounds[0]) * uv) * sheet.size).astype(int)
            if np.any(area[1] - area[0] < 4):
                raise ValueError(f"{name} needs at least four texels on each axis")
            patch = sheet.crop(tuple(area.flatten()))
            # A polished mirror must reproduce its donor exactly. Relief or
            # colour variation here would break up the reflection.
            if name in profile.get("uniform_finish", {}):
                expected = profile["uniform_finish"][name][slot]
                pixels = np.asarray(patch.convert("RGB"))
                if slot == "G":
                    pixels = pixels[..., :1]
                if len(expected) != pixels.shape[-1] or not np.all(pixels == expected):
                    report["findings"].append(f"{path.name} / {name} expected uniform {slot} {expected}")
                if slot != "G":
                    report["regions"][name] = dict(role=role, rect=rect, expected=expected)
                    continue
            if slot == "G":
                report["regions"][name] = dict(role=role, rect=rect, **gloss_scores(patch))
                continue
            scores, issues = measure(patch, slot, role)
            report["regions"][name] = dict(role=role, rect=rect, **scores)
            report["findings"].extend(f"{path.name} / {name} ({role}) / {msg}" for msg in issues)
    if slot == "G":
        report["findings"].extend(f"{path.name} / {msg}" for msg in gloss_issues(report["regions"], profile))
    return report


def check(files, output, *, preview=False):
    reports = [audit(*entry) for entry in files]
    output.write_text(json.dumps(reports, indent=2) + "\n")
    errors = [s for report in reports for s in report["findings"]]
    if errors:
        if not preview:
            raise ValueError("\n".join(errors) + f"\nSee {output}")
        print("Provisional texture study", *errors, sep="\n")


def profile_for(recipe):
    path = Path(__file__).with_name("textures") / (recipe + ".json")
    return json.loads(path.read_text())


SINGLE = {"regions": {"surface": ["standard", [0, 0, 1, 1]]}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, action="append", default=[])
    parser.add_argument("--normal", type=Path, action="append", default=[])
    parser.add_argument("--gloss", type=Path, action="append", default=[])
    parser.add_argument("--profile", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if not (args.base or args.normal or args.gloss):
        parser.error("Supply --base, --normal or --gloss")
    profile = json.loads(args.profile.read_text()) if args.profile else SINGLE
    check([(path, slot, profile) for slot, paths in (("B", args.base), ("N", args.normal), ("G", args.gloss))
           for path in paths], args.out)
