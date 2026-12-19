"""Create a file-based review beside one or more completed full builds."""

import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from atlas import NAMES


def review(root, folders, references=None, page_name="review.html"):
    if Path(page_name).name != page_name or not page_name.endswith(".html"):
        raise ValueError("Choose a local HTML filename")
    builds = []
    peers = set()
    if references:
        references = references.resolve()
        if not (references / "index.html").is_file():
            raise ValueError(f"No reference shelf in {references}")
        catalogue = json.loads((references / "index.json").read_text())
        peers = {r["sha"] for r in catalogue["assets"] if r["kind"] == "CSC" and r.get("preview")}
    for folder in folders:
        path = root / folder
        meta = json.loads((path / "manifest.json").read_text())
        if (
            meta["mode"] != "full"
            or path.parent.resolve() != root.resolve()
            or not folder.replace("-", "").replace("_", "").isalnum()
        ):
            raise ValueError("Use full builds in simple named subdirectories")
        summary = json.loads((path / "validation.json").read_text())
        ground = path / "ground.json"
        patches = json.loads(ground.read_text()) if ground.is_file() else []
        if patches:
            for stem in ("scale-bare", "yard-bare", "yard"):
                if not (path / (stem + ".png")).is_file():
                    raise ValueError(f"Missing ground comparison {folder}/{stem}")
        recipe = meta["recipe"]
        standard = meta["outputs"].get(NAMES[recipe] + ".blend")
        expanded = meta["outputs"].get(NAMES[recipe] + "-Expanded.blend")
        compared = path / "comparison.json"
        diff = json.loads(compared.read_text()) if compared.is_file() else {}
        builds.append(
            dict(
                label=recipe.title(),
                folder=folder + "/",
                stem=NAMES[recipe],
                metrics=summary["totals"],
                patches=patches,
                shared=summary.get("shared_ground"),
                height=round(max(p["top"] for p in summary["parts"].values()), 1),
                tested=len(diff),
                changed=sum(t["different_pixels"] for t in diff.values()),
                project=meta["projected"],
                references=(references / "index.html").as_uri() if references else None,
                peer=standard if standard in peers else None,
                expanded_peer=expanded if expanded in peers else None,
            )
        )
    page = Path(__file__).with_name("review.html").read_text(encoding="utf8")
    (root / page_name).write_text(
        page.replace("/*BUILD_DATA*/", json.dumps(builds)), encoding="utf8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("folders", nargs="+")
    parser.add_argument("--references", type=Path, help="Local Firaxis reference shelf")
    parser.add_argument("--page", default="review.html", help="Review filename in the build root")
    args = parser.parse_args()
    review(args.root, args.folders, args.references, args.page)
