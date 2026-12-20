"""Compare Worked base assemblies from csc_model.references.native against Pantry Hex.

The footprint is the union of projected non-decal triangles above ground.
It includes foliage envelopes. It is a consistent density proxy, not alpha-tested
screen coverage. Hero buildings on their own Landmark rows are excluded.
"""

import argparse
import json
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from scipy.spatial.transform import Rotation


@lru_cache(maxsize=300)
def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def attachment_matrix(placement, owner):
    transform = np.eye(4)
    x, y, z = placement["rotation"]
    transform[:3, :3] = (
        Rotation.from_euler("xyz", (x, y, -z)).as_matrix() * placement["scale"]
    )
    transform[:3, 3] = np.asarray(placement["position"]) * 10
    if owner is None:
        if placement["owner"] != placement["bone"]:
            raise ValueError(f"Unresolved anchor {placement['bone']}")
        return transform
    bones = [
        b for m in owner["models"] for b in m["bones"] if b["name"] == placement["bone"]
    ]
    if len(bones) != 1:
        raise ValueError(f"Ambiguous bind pivot {placement['bone']}")
    return np.linalg.inv(np.array(bones[0]["inverseWorld"]).reshape(4, 4).T) @ transform


def instances(job, key, matrix, path):
    asset = job["assets"][key]
    owners = {}
    pieces = []
    for model in asset["models"]:
        raw = (
            read(job["geometries"][model["geometry"]]["extracted"])
            if model["geometry"]
            else None
        )
        owners[model["id"]] = raw
        for group in model["groups"]:
            if "decal" in job["materials"][group["material"]]["shader"].lower():
                continue
            (mesh,) = [m for m in raw["meshes"] if m["name"] == group["mesh"]]
            verts = np.array([v["position"] for v in mesh["vertices"]])
            verts = verts @ matrix[:3, :3].T + matrix[:3, 3]
            first = group["first"]
            faces = np.asarray(mesh["triangles"][first : first + group["count"]])[:, :3]
            pieces.append(verts[faces])
    if pieces:
        yield path, asset["id"], np.concatenate(pieces)
    for i, placement in enumerate(asset["attachments"]):
        local = attachment_matrix(placement, owners[placement["owner"]])
        yield from instances(
            job,
            placement["asset"],
            matrix @ local,
            path + "/" + placement["id"] + "#" + str(i),
        )


class Guide:
    def __init__(self, path):
        # Use the actual reference hull. Some vertices are offset from a
        # mathematically regular tile. Never add this model to an export.
        vs = [v["position"][:2] for m in read(path)["meshes"] for v in m["vertices"]]
        self.hull = cv2.convexHull(np.float32(vs))
        self.mask = self.blank()
        cv2.fillConvexPoly(self.mask, self.project(self.hull.reshape(-1, 2)), 1)
        if len(self.hull) != 6 or not 348000 < self.mask.sum() < 365000:
            raise ValueError("Check scale and identity of the Pantry Hex.fgx reference")

    @staticmethod
    def blank():
        return np.zeros((800, 800), np.uint8)

    @staticmethod
    def project(xy):
        return np.rint(xy * [1, -1] + 400).astype(np.int32)

    def shape(self, triangles, height=0):
        mask = self.blank()
        for face in self.project(
            triangles[triangles[:, :, 2].max(axis=1) > height, :, :2]
        ):
            cv2.fillConvexPoly(mask, face, 1)
        return mask

    def coverage(self, mask):
        return round(float((mask & self.mask).sum() / self.mask.sum() * 100), 2)

    def clearance(self, points):
        sides = self.hull.reshape(6, 2).astype(float)
        edge = np.roll(sides, -1, axis=0) - sides
        inward = np.stack([-edge[:, 1], edge[:, 0]], axis=1)
        inward /= np.linalg.norm(inward, axis=1)[:, None]
        # Minimum signed support distance to each of the six bank lines.
        return (np.asarray(points) @ inward.T).min(axis=0) - (sides * inward).sum(
            axis=1
        )

    def measure(self, job, key, *, bounds_only=False):
        if not bounds_only and job["state"] != "Worked":
            raise ValueError("Compare only like-for-like Worked rows")
        solid, high, roofs = self.blank(), self.blank(), self.blank()
        count = 0
        outside = []
        gaps = []
        for path, name, tris in instances(job, key, np.eye(4), "base"):
            # A solid can sit entirely outside the raster, as can temporary
            # construction stock. Check the original triangles before clipping.
            above = tris[tris[:, :, 2].max(axis=1) > 0]
            if not len(above):
                continue
            distances = self.clearance(above[:, :, :2].reshape(-1, 2))
            gaps.append((distances, path, name))
            if min(distances) < 0:
                outside.append(path)
            if bounds_only:
                continue
            mask = self.shape(above)
            if not mask.any():
                continue
            count += 1
            solid |= mask
            high |= self.shape(tris, 30)
            # Classify roof-bearing buildings separately from plants, carts,
            # walls and supplies. Use their whole projected footprint.
            if any(
                k in name
                for k in (
                    "_Sm_Filler",
                    "_Lg_Filler",
                    "_Storage_S",
                    "_Bld_",
                    "_Bldg",
                    "_Tent",
                    "_DryingShade",
                    "_FillerShop",
                    "_is_Well",
                    "_Shed",
                    "_Tower",
                    "_Silo",
                    "_Well",
                )
            ) and not name.startswith("RES_"):
                roofs |= mask
        if not gaps:
            raise ValueError(f"No visible geometry on {key}")
        bounds = dict(
            asset=job["assets"][key]["id"],
            gaps=np.min([d for d, _, _ in gaps], axis=0).round(2).tolist(),
            nearest=sorted((round(float(min(d)), 2), p, n) for d, p, n in gaps)[:12],
            outside=outside,
        )
        if bounds_only:
            return dict(bounds, state=job["state"])
        return dict(
            bounds,
            instances=count,
            solid_pct=self.coverage(solid),
            above_30_pct=self.coverage(high),
            building_pct=self.coverage(roofs),
        )


def herbalist_clearance(guide, job):
    """Compare projected solids for both heroes, including the delivery cart."""
    roots = job["roots"]
    base = "CSC_APOTHECARIES_Ancient_Base_02"
    hero = "CSC_APOTHECARIES_Herbalist"
    if job["state"] != "Worked" or not {base, hero, hero + "_2"} <= roots.keys():
        raise ValueError("Expected Worked Ancient 02 with both Herbalist variants")
    masks = {}
    for name in (hero, hero + "_2"):
        mask = guide.blank()
        for _, _, tris in instances(job, roots[name], np.eye(4), name):
            mask |= guide.shape(tris)
        if not mask.any():
            raise ValueError(f"No projected geometry for {name}")
        masks[name] = mask
    for path, asset, tris in instances(job, roots[base], np.eye(4), base):
        footprint = guide.shape(tris)
        for name, mask in masks.items():
            overlap = int((mask & footprint).sum())
            if overlap:
                yield f"{path} ({asset}) overlaps {name} in plan by {overlap} grid cells"


def review(rows):
    """Review triggers calibrated on comparable Ancient rows. No engine limits."""
    indexed = {row["asset"]: row for row in rows}
    for level, controls in (
        ("01", ["BAKERS_Ancient_Base_01", "TAILORS_Ancient_Base_01"]),
        ("02", ["BAKERS_Ancient_Base_02", "BAKERS_Ancient_Base_03"]),
    ):
        name = "CSC_APOTHECARIES_Ancient_Base_" + level
        refs = ["CSC_" + c for c in controls]
        vanilla = ["DIS_" + q + "_Ancient_Base_" + level for q in ["CMP", "REL", "ENC"]]
        missing = set([name, *refs, *vanilla]) - indexed.keys()
        if missing:
            yield "Missing coverage controls or candidate " + str(sorted(missing))
            continue
        row = indexed[name]
        for field in ("instances", "solid_pct", "above_30_pct", "building_pct"):
            limit = max(indexed[control][field] for control in refs)
            if row[field] > limit:
                yield f"{name} {field} {row[field]} exceeds reference maximum {limit}"
        if min(row["gaps"]) < 50:
            yield f"{name} inspect river clearance near {row['nearest'][0]}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--hex", type=Path, required=True, help="Extracted Pantry Hex.fgx JSON"
    )
    checks = parser.add_mutually_exclusive_group()
    checks.add_argument(
        "--check-herbalist", action="store_true",
        help="Inspect Ancient 02 against the standard and active Herbalist on flat ground",
    )
    checks.add_argument(
        "--check-hex", action="store_true",
        help="Check all solid placements in the selected state, including construction equipment",
    )
    checks.add_argument(
        "--check-ancient",
        action="store_true",
        help="Require both Apothecaries rows, CSC and vanilla controls",
    )
    parser.add_argument("jobs", nargs="+", type=Path)
    args = parser.parse_args()
    guide = Guide(args.hex)
    if args.check_herbalist:
        issues = [issue for f in args.jobs for issue in herbalist_clearance(guide, read(f))]
        if issues:
            raise SystemExit("\n".join(issues))
        print("Ancient 02 clears both Herbalist footprints in plan")
        return
    rows = []
    for f in args.jobs:
        job = read(f)
        for key in job.get("roots", {"single": job.get("root")}).values():
            if "_Base_" in job["assets"][key]["id"]:
                rows.append(guide.measure(job, key, bounds_only=args.check_hex))
    print(json.dumps(rows, indent=2))
    if args.check_hex:
        if not rows:
            parser.error("No base assemblies to check")
        issues = [
            f"{r['asset']} {r['state']} outside Pantry Hex: {path}"
            for r in rows for path in r["outside"]
        ]
        if issues:
            raise SystemExit("\n".join(issues))
    if args.check_ancient:
        issues = list(review(rows))
        if issues:
            raise SystemExit("\n".join(issues))


if __name__ == "__main__":
    main()
