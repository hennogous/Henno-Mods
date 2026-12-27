"""Check new and modified CSC surface maps, including those outside the Blender exporter."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

import audit_quarter_bases as bases
import companion_maps
import window_calibration

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "project/tools/blender"))
from csc_model import texture_check


def changes(since):
    """Include staged, unstaged and untracked DDS files. Review the current pixels."""
    folder = "Civ Supply Chains/Textures"
    paths = set()
    for cmd in (["diff", "--diff-filter=ACMRT", "--name-only", since],
                ["ls-files", "--others", "--exclude-standard"]):
        raw = subprocess.check_output(["git", *cmd, "-z", "--", folder], cwd=ROOT)
        for name in raw.decode().split("\0"):
            if name.lower().endswith(".dds"):
                paths.add(ROOT / name)
    return sorted(paths)


def surfaces(paths, specs, materials, profiles):
    """Resolve engine slots first. Conventional suffixes also cover staged, unbound maps."""
    pending = {p.stem.casefold(): p for p in paths}
    if not pending:
        return
    hero = {}
    for spec in specs.values():
        for suffix in ("", "_2"):
            hero.setdefault(bases.hero_paint(spec, suffix), []).append(spec)
    seen = set()
    # A shared paint slot may also have an unprofiled consumer. Prefer the
    # named swatches over a single statistic across the same atlas rectangle.
    for mat in sorted(materials.glob("*.mtl"), key=lambda p: (p.stem not in hero, p.name)):
        root = bases.xml(mat)
        for value in root.findall("m_CookParams/m_Values/Element"):
            slot = {"BaseColor": "B", "Normal": "N", "Gloss": "G"}.get(bases.text(value, "m_ParamName"))
            path = pending.get((bases.text(value, "m_ObjectName") or "").casefold())
            if not path or not slot:
                continue
            # Several heroes can bind the same material but use distinct cells.
            for spec in hero.get(mat.stem, [{}]):
                profile = profiles.get(path.stem, spec.get("texture_profile"))
                rect = tuple(spec.get("atlas_rect", (0, 0, 1, 1)))
                key = path, slot, rect
                if key not in seen:
                    yield path, slot, texture_check.profile_for(profile) if profile else texture_check.SINGLE, rect
                    seen.add(key)
    bound = {key[0] for key in seen}
    for path in paths:
        match = re.search(r"_(B|N|G)(?:_\d+)?$", path.stem, re.I)
        if path not in bound and match:
            name = profiles.get(path.stem)
            yield path, match[1].upper(), texture_check.profile_for(name) if name else texture_check.SINGLE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", default="HEAD")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pantry", type=Path, default=window_calibration.DEFAULT_PANTRY)
    parser.add_argument("--emissive-only", action="store_true",
                        help="Check all profiled hero windows, regardless of Git changes")
    parser.add_argument("--profiles", type=Path, help="JSON mapping DDS stems to texture profile names")
    args = parser.parse_args()
    profiles = json.loads(args.profiles.read_text()) if args.profiles else {}
    # The standalone dispensary pilot predates the Quarter atlas migration.
    profiles.setdefault("CSC_APOTHECARIES_Apothecary_G", "apothecary")
    paths = [] if args.emissive_only else changes(args.since)
    specs = bases.profiles()
    mod = ROOT / "Civ Supply Chains"
    files = list(surfaces(paths, specs, mod / "Materials", profiles))
    # One shared DDS can change several buildings. Audit every allocated cell,
    # including neighbours that the author did not intend to repaint.
    changed = {path.stem.casefold() for path in paths}
    companion_errors = [message for spec in specs.values()
                        for message in companion_maps.issues(mod, spec, changed)] if changed else []
    for error in companion_errors:
        print(error, file=sys.stderr)
    light_errors = []
    for hero, spec in specs.items():
        if args.emissive_only or spec["light"].casefold() in changed:
            print("E", spec["light"], hero)
            light_errors.extend(window_calibration.audit(mod, args.pantry, hero, spec, args.out.parent))
    for error in light_errors:
        print(error, file=sys.stderr)
    if args.emissive_only:
        if not specs:
            parser.error("No hero profiles to calibrate")
        args.out.write_text(json.dumps({"heroes": sorted(specs), "findings": light_errors},
                                       indent=2) + "\n", encoding="utf-8")
        return int(bool(light_errors))
    for path, slot, profile, *_ in files:
        print(slot, path.name, len(list(texture_check.regions(profile))), "region(s)")
    texture_check.check(files, args.out)
    if light_errors or companion_errors:
        raise SystemExit(1)
    print(f"Checked {len(files)} B/N/G allocations. Compare this list with the generated maps.")


if __name__ == "__main__":
    sys.exit(main())
