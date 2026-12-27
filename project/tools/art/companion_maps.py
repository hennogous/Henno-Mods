"""Verify that the reviewed B/B_2, N, G and M still belong together per hero."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

import audit_quarter_bases as bases


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "project/tools/blender"))
from csc_model import texture_check

RECORDS = Path(__file__).with_name("companions")
SLOTS = {"B": "BaseColor", "N": "Normal", "G": "Gloss", "M": "Metalness"}


def digest(path, rect, slot):
    """Hash only this allocation in the legacy uncompressed CSC atlas.

    Stop before the shared 1x1 tail. An edit in another quadrant must not
    invalidate a review of this one. Include artist-supplied smaller mips.
    """
    data = path.read_bytes()
    header = np.frombuffer(data, "<u4", 32)
    size = int(header[3])
    channels = 1 if slot in ("G", "M") else 4
    if (data[:4] != b"DDS " or header[4] != size or size != 1024
            or header[7] != 11 or header[22] != channels*8 or header[21] != 0):
        raise ValueError(f"{path.name} expected 1024-square CSC {slot} atlas and full mip chain")
    result = hashlib.sha256(data[:128])
    offset = 128
    while size > 1:
        x, y, u, v = np.rint(np.array(rect)*size).astype(int)
        count = size*size*channels
        pixels = np.frombuffer(data, np.uint8, count, offset).reshape(size, size, channels)
        result.update(pixels[y:v, x:u].tobytes())
        offset += count
        size //= 2
    if offset + channels != len(data):
        raise ValueError(f"{path.name} incorrect mip length")
    return result.hexdigest()


def bindings(mod, spec):
    """Read both palettes and ensure the unlit materials follow the same maps."""
    maps = {}
    for i, suffix in enumerate(("", "_2")):
        names = [bases.hero_paint(spec, suffix)]
        if spec.get("non_emissive"):
            names.append(spec["non_emissive"][i])
        for name in names:
            mat = bases.xml(mod/"Materials"/(name+".mtl"))
            for slot, param in SLOTS.items():
                ident = bases.text(bases.field(mat, param), "m_ObjectName")
                if not ident:
                    raise ValueError(f"{name} missing {param}")
                key = slot+suffix if slot == "B" else slot
                if maps.setdefault(key, ident) != ident:
                    raise ValueError(f"{name} disagrees with shared {key} companion")
    return maps


def snapshot(mod, spec, maps):
    return {slot: digest(mod/"Textures"/(name+".dds"), spec["atlas_rect"], slot)
            for slot, name in maps.items()}


def roof_alignment(base, gloss, rect):
    """Measure registration of fine detail independently of the overall tint."""
    def detail(sheet):
        area = np.rint(np.asarray(rect) * (sheet.size*2)).astype(int)
        patch = sheet.crop(tuple(area))
        blur = patch.filter(ImageFilter.GaussianBlur(2))
        return (np.asarray(patch, float)-np.asarray(blur)).ravel()
    b, g = detail(base), detail(gloss)
    if b.std() < .5 or g.std() < .5:
        return 0.
    return float(np.corrcoef(b, g)[0, 1])


def metalness_issues(cell, profile, rules):
    """Unlisted materials are dielectric. Small fittings occupy part of a swatch."""
    metals, fittings = (set(rules.get(key, [])) for key in ("metal", "fittings"))
    seen = set()
    for name, _, rect in texture_check.regions(profile):
        seen.add(name)
        height, width = cell.shape
        x, y, u, v = np.rint(np.array(rect)*[width, height, width, height]).astype(int)
        area = cell[y:v, x:u]
        coverage = np.mean(area >= 50)
        if name in metals:
            if np.median(area) < 128 or coverage < .9:
                yield f"{name} missing metal coverage"
        elif name in fittings:
            if not 0 < coverage < .1:
                yield f"{name} expected small metal fittings, got {coverage:.1%} coverage"
        elif np.max(area) > 4:
            yield f"{name} unexpected metalness on a nonmetal"
    for name in sorted((metals | fittings) - seen):
        yield f"{name} missing from texture profile"


def issues(mod, spec, changed=None, *, candidate=None):
    if not spec.get("quarter_atlas"):
        return
    hero = spec["building"]
    record = RECORDS/(hero+".json")
    try:
        maps = bindings(mod, spec)
        if changed is not None and not any(n.casefold() in changed for n in maps.values()):
            return
        if candidate is None and not record.is_file():
            yield f"{hero} needs a reviewed B/B_2/N/G/M companion record"
            return
        reviewed = candidate if candidate is not None else json.loads(record.read_text(encoding="utf-8"))
        actual = snapshot(mod, spec, maps)
        stale = [k for k in actual if reviewed.get(k) != actual[k]]
        if stale:
            yield (f"{hero} changed {', '.join(stale)} since companion review. "
                   "Check normal alignment, regenerate gloss and review metalness against current paint.")
        if "metalness" in spec:
            profile = texture_check.profile_for(spec["texture_profile"])
            with Image.open(mod/"Textures"/(maps["M"]+".dds")) as sheet:
                box = np.rint(np.array(spec["atlas_rect"])*(sheet.size*2)).astype(int)
                metal = np.asarray(sheet.crop(tuple(box)).convert("RGB").getchannel("R"))
                for issue in metalness_issues(metal, profile, spec["metalness"]):
                    yield f"{hero} M / {issue}"
        # A fingerprint cannot detect a bad initial review. Painted-06 uses
        # lighter tile faces and dull joints. Test that relationship only
        # for recipes calibrated for it, never for arbitrary matte roofs.
        if "roof_gloss_min" in spec:
            with Image.open(mod/"Textures"/(maps["B"]+".dds")) as b, \
                    Image.open(mod/"Textures"/(maps["G"]+".dds")) as g:
                cell = np.asarray(spec["atlas_rect"]).reshape(2, 2)
                local = np.asarray(spec["roof_rect"]).reshape(2, 2)
                rect = (cell[0] + (cell[1]-cell[0])*local).flatten()
                score = roof_alignment(b.convert("L"), g.convert("RGB").getchannel("R"), rect)
                if score < spec["roof_gloss_min"]:
                    yield f"{hero} roof gloss misaligned with paint ({score:.2f})"
    except (OSError, ValueError) as error:
        yield f"{hero} companion check failed: {error}"


if __name__ == "__main__":
    specs = bases.profiles()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("heroes", nargs="+", choices=specs)
    parser.add_argument("--mod", type=Path, default=ROOT/"Civ Supply Chains")
    parser.add_argument("--record-reviewed", action="store_true",
                        help="After material review only. Never run as an automatic build step.")
    args = parser.parse_args()
    failures = []
    for hero in args.heroes:
        spec = specs[hero]
        if args.record_reviewed:
            data = snapshot(args.mod, spec, bindings(args.mod, spec))
            problems = list(issues(args.mod, spec, candidate=data))
            if problems:
                failures.extend(problems)
                continue
            RECORDS.mkdir(exist_ok=True)
            path = RECORDS/(spec["building"]+".json")
            path.write_text(json.dumps(data, indent=2)+"\n", encoding="utf-8")
        failures.extend(issues(args.mod, spec))
    for message in failures:
        print(message)
    raise SystemExit(bool(failures))
