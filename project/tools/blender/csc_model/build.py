"""Host Python entry point. Commit only source. Keep every generated file in a new directory."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import PIL
from PIL import Image

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from csc_model.atlas import NAMES
from csc_model.paint import paint_atlas
from csc_model import texture_check


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("recipe", choices=NAMES)
    for flag in ["output", "stage", "neighbours", "blender"]:
        p.add_argument("--" + flag, type=Path, required=True)
    p.add_argument(
        "--reference", type=Path, help="Optional baseline directory containing blends and renders"
    )
    p.add_argument("--draft", action="store_true")
    p.add_argument(
        "--herbalist-service",
        action="store_true",
        help="Keep the drying loft and build both roof colours and the incense delivery",
    )
    p.add_argument("--loft-study", action="store_true", help="Trial upper walls and roof courses")
    p.add_argument("--ground", type=Path, help="Cached CSC card geometry from prepare_ground.py")
    p.add_argument(
        "--legacy-stonecutter",
        action="store_true",
        help="Reproduce the original height study including its simulated ground",
    )
    p.add_argument("--threads", type=int, default=7)
    p.add_argument(
        "--project",
        action="store_true",
        help="Use the high-resolution tray relief on the Herbalist",
    )
    a = p.parse_args()
    if a.herbalist_service:
        if a.recipe != "herbalist":
            p.error("Incense delivery belongs to the Herbalist")
        a.loft_study = True
    out = a.output.resolve()
    if out.is_relative_to(ROOT.parents[3]):
        p.error("Use a fresh output directory outside the repository")
    for f in (a.stage, a.neighbours, a.blender):
        if not f.is_file():
            p.error(f"Missing {f}")
    if a.project and a.recipe != "herbalist":
        p.error("Only the Herbalist has a projection patch")
    if a.legacy_stonecutter and (a.recipe != "stonecutter" or a.ground or a.loft_study):
        p.error("The historical Stonecutter uses only its original stage")
    if a.ground and not a.ground.is_file():
        p.error("Missing ground fixture")
    if a.threads < 1:
        p.error("Threads must be positive")
    if a.reference and not (a.reference / (NAMES[a.recipe] + ".blend")).is_file():
        p.error("Missing reference scene")
    profile = texture_check.profile_for(a.recipe)
    code = {str(f.relative_to(ROOT)): digest(f) for f in sorted(ROOT.rglob("*.py"))}
    code["textures/" + a.recipe + ".json"] = digest(ROOT / "textures" / (a.recipe + ".json"))
    out.mkdir(parents=True, exist_ok=False)

    def blender(script, *args):
        command = [
            a.blender,
            "-b",
            "--factory-startup",
            "--disable-autoexec",
            "--threads",
            str(a.threads),
            "--python-exit-code",
            "1",
            "-P",
            ROOT / (script + ".py"),
            "--",
            *args,
        ]
        log = out / (script + ".log")
        print(script, flush=True)
        with log.open("wb") as h:
            result = subprocess.run(command, stdout=h, stderr=subprocess.STDOUT)
        if result.returncode:
            raise RuntimeError(log.read_text(errors="replace")[-1600:])

    if not a.legacy_stonecutter:
        if not a.ground:
            from csc_model.prepare_ground import prepare

            a.ground = out / "ground-source.json"
            prepare(a.ground)
        a.ground = a.ground.resolve()
    paint_atlas(
        out,
        a.recipe,
        legacy=a.legacy_stonecutter,
        loft_study=a.loft_study,
        service_art=a.herbalist_service,
    )
    if a.project:
        from csc_model.compare import verify_projection

        with Image.open(out / (NAMES[a.recipe] + "_N.png")) as im:
            original = np.array(im.convert("RGB"))
        blender("project_detail", out)
        verify_projection(out, NAMES[a.recipe], original)
    # Inspect the final pixels after any selected-to-active bake. Keep the two
    # historical Stonecutter studies reproducible, with findings in their report.
    maps = ["B", "N"] + (["B_2"] if a.herbalist_service else [])
    texture_check.check(
        [(out / f"{NAMES[a.recipe]}_{k}.png", k[0], profile) for k in maps],
        out / "texture-review.json",
        preview=a.draft or a.recipe == "stonecutter",
    )
    blender(
        "worker",
        a.recipe,
        out,
        a.stage.resolve(),
        a.neighbours.resolve(),
        "draft" if a.draft else "full",
        a.ground or "-",
        *(["--loft-study"] if a.loft_study else []),
        *(["--herbalist-service"] if a.herbalist_service else []),
    )
    blender(
        "validate",
        out,
        a.recipe,
        a.neighbours.resolve(),
        a.reference.resolve() if a.reference else "-",
    )
    metrics = json.loads((out / "validation.json").read_text())
    print(metrics["totals"], flush=True)
    if metrics["intersections"] or metrics["road_warnings"]:
        print("Review placement warnings in validation.json")
    if metrics["totals"]["expanded"]["vertices"] > 2200:
        print("Warning: over the advisory CSC vertex range")
    if not a.draft:
        blender("diagnostics", out, NAMES[a.recipe])
    if a.reference:
        from csc_model.compare import compare

        compare(out, a.reference, NAMES[a.recipe], a.draft)
    report = dict(
        recipe=a.recipe,
        projected=a.project,
        ground_sha256=digest(a.ground) if a.ground else None,
        legacy_stonecutter=a.legacy_stonecutter,
        loft_study=a.loft_study,
        herbalist_service=a.herbalist_service,
        mode="draft" if a.draft else "full",
        inputs={str(f.resolve()): digest(f) for f in [a.stage, a.neighbours]},
        code=code,
        blender=metrics["blender"],
        python=sys.version,
        numpy=np.__version__,
        pillow=PIL.__version__,
        threads=a.threads,
        reference=str(a.reference.resolve()) if a.reference else None,
        outputs={f.name: digest(f) for f in out.iterdir() if f.suffix in (".png", ".blend")},
    )
    (out / "manifest.json").write_text(json.dumps(report, indent=2))
    print(out)


if __name__ == "__main__":
    main()
