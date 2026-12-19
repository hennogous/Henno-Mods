"""Build or extend a local, offline reference shelf from the pinned Civ Asset Tool."""

import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
import subprocess
import sys
import uuid

from catalog import ARCHIVE
from native import ae, job

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
DEFAULTS = """BUILDING_WORKSHOP BUILDING_WATER_MILL BUILDING_MARKET BUILDING_LIBRARY
BUILDING_SHRINE BUILDING_TEMPLE DIS_ENC_Stable DIS_ENC_Barracks_Classical DIS_CTY_Granary_AN
DIS_PRD_BlacksmithA DIS_PRD_FillerShopA DIS_PRD_FillerShopB DIS_PRD_Watermill DIS_PRD_Windmill
DIS_PRD_HandCrane DIS_PRD_StoneBlockA IMP_Quarry_AN_Bldg IMP_Quarry_AN_Leanto IMP_Quarry_AN_Sled_A
IMP_Lumbermill_Medieval_Mill IMP_QuarryREDO_ANC DIS_PRD_Classical_Base_01""".split()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, data):
    temp = path.with_suffix(".temp")
    temp.write_text(json.dumps(data, ensure_ascii=True), encoding="ascii")
    temp.replace(path)


def metadata(path):
    """Read tags in memory only. Some SDK descriptors contain C0 chars or C++ prefixes."""
    data = (
        path.read_bytes()
        .replace(b"AssetObjects::", b"AssetObjects..")
        .replace(b"AssetObjects:", b"AssetObjects.")
    )
    try:
        return ET.fromstring(data.rstrip(b"\x00\r\n\t "))
    except ET.ParseError:
        data = re.sub(rb"[\x00-\x08\x0b\x0c\x0e-\x1f]", b"", data)
        return ET.fromstring(re.sub(rb"(<\/?)([\w.]+):+", rb"\1\2.", data))


def index(archive, pantry):
    cmd = [sys.executable, "-I", "-S", "-B", HERE / "catalog.py", archive, pantry]
    rows = json.loads(subprocess.check_output(cmd))
    assets = {}
    for path in sorted((pantry / "Assets").rglob("*.ast")):
        if path.stem.casefold() in assets:
            raise ValueError(f"Ambiguous base asset stem {path.stem}")
        assets[path.stem.casefold()] = dict(
            name=path.stem,
            path=path.relative_to(pantry).as_posix(),
            links=[],
            states=[],
            kind="Pantry",
            attachments=0,
        )
    missing = []
    for row in rows:
        if not isinstance(row.get("id"), str) or not row["id"].startswith(row["group"] + "_"):
            raise ValueError("Unexpected catalogue response")
        if not row.get("asset"):
            missing.append(row)
            continue
        key = row.pop("asset").casefold()
        if key not in assets:
            raise ValueError(f"Unknown asset in catalogue: {key}")
        assets[key]["links"].append(row)
    for record in assets.values():
        path = pantry / record["path"]
        try:
            # Record advertised states, not a promise of visible geometry.
            ast = metadata(path)
            record["states"] = sorted(
                {e.get("text") for e in ast.iter("m_StateName") if e.get("text")}
            )
            record["attachments"] = len(
                ast.findall("m_BehaviorData/m_behaviorDataSets/m_attachmentPoints/m_Points/Element")
            )
            record["kind"] = ae.txt(ast, "m_ClassName") or "Other"
        except (ValueError, ET.ParseError) as error:
            record["issue"] = str(error)[:150]
    if not assets or not rows:
        raise ValueError("No map catalogue or AST inventory")
    return dict(archive=ARCHIVE, assets=list(assets.values()), missing=missing)


def choose(records, queries):
    chosen = {}
    for query in queries:
        match = [
            r
            for r in records
            if r["name"].casefold() == query.casefold()
            or any(link["id"].casefold() == query.casefold() for link in r["links"])
        ]
        if not match:
            raise ValueError("No matching base Pantry AST or gameplay ID: " + query)
        for record in match:
            chosen[record["name"]] = record
    return list(chosen.values())


def state_for(record, requested):
    states = record["states"]
    if requested:
        if states and requested not in states:
            raise ValueError(f"{requested} is not listed in {states}")
        return requested
    for state in ("Worked", "Default", "Unworked"):
        if state in states:
            return state
    if not states and record["attachments"]:
        return "Worked"
    raise ValueError("No standard visible state. Choose a listed state explicitly.")


def add_study(folder):
    meta = read(folder / "manifest.json")
    check = read(folder / "validation.json")
    if meta["recipe"] != check["recipe"]:
        raise ValueError("Inconsistent study")
    for filename, digest in meta["outputs"].items():
        if not filename.endswith(".blend"):
            continue
        path = (folder / filename).resolve()
        if path.parent != folder or ae.digest(path) != digest:
            raise ValueError(f"Changed study {filename}")
        expanded = path.stem.endswith("-Expanded")
        state = "Expanded" if expanded else "Standard"
        # A trial must coexist with its original and preserve old review links.
        label = meta["recipe"].title()
        if meta.get("herbalist_service"):
            label += " · Incense delivery"
        elif meta.get("loft_study"):
            label += " · Loft study"
        yield dict(
            name=label + (" · Expanded" if expanded else ""),
            links=[],
            states=[state],
            kind="CSC",
            attachments=0,
            blend=str(path),
            expanded=expanded,
            sha=digest,
            expected=check["totals"][state.lower()],
        )


def publish(root, data):
    # JSON goes into a script element. Never let a user-controlled string end it.
    encoded = json.dumps(
        dict(data, output=str(root), script=str(HERE / "browse.py")), ensure_ascii=True
    ).replace("<", r"\u003c")
    html = (HERE / "browser.html").read_text(encoding="utf-8").replace("/*DATA*/", encoded)
    temp = root / "index.tmp"
    temp.write_text(html, encoding="utf-8")
    temp.replace(root / "index.html")


def build(a):
    root = a.output.resolve()
    if root.is_relative_to(REPO) or root.is_relative_to(a.pantry):
        raise ValueError("Use a study directory outside the repo and Pantry")
    if a.extend:
        data = read(root / "index.json")
        if data.get("archive") != ARCHIVE or data.get("pantry") != str(a.pantry):
            raise ValueError("Different catalogue or SDK. Use a fresh study.")
    else:
        if not a.archive:
            raise ValueError("A fresh catalogue needs --archive")
        root.mkdir(parents=True, exist_ok=False)
        data = index(a.archive, a.pantry)
        data.update(pantry=str(a.pantry), stage=ae.digest(a.stage) if a.stage else None)
        write(root / "index.json", data)
    records = data["assets"]
    selected = choose(
        [r for r in records if r["kind"] != "CSC"], (DEFAULTS if a.workshops else []) + a.select
    )
    for folder in a.study:
        for record in add_study(folder.resolve()):
            records[:] = [
                r for r in records if not (r["kind"] == "CSC" and r["name"] == record["name"])
            ]
            records.append(record)
            selected.append(record)
    if a.find:
        for row in records:
            if a.find.casefold() in (row["name"] + str(row["links"])).casefold():
                print(row["name"], row["states"], sorted({link["id"] for link in row["links"]}))
    if selected:
        if not a.stage or not a.blender:
            raise ValueError("Rendering requires --blender and --stage")
        if data["stage"] not in (None, ae.digest(a.stage)):
            raise ValueError("Stage changed. Start a new shelf.")
        data["stage"] = ae.digest(a.stage)
        data["command"] = dict(blender=str(a.blender), stage=str(a.stage))
        render(root, a, selected)
        write(root / "index.json", data)
    if a.review:
        if not a.review.is_file():
            raise ValueError("Missing CSC review page")
        data["review"] = a.review.as_uri()
        write(root / "index.json", data)
    publish(root, data)
    print(
        root / "index.html",
        len(records),
        "catalogued",
        sum(bool(r.get("preview")) for r in records),
        "rendered",
    )
    errors = [r["name"] for r in selected if r.get("issue")]
    if errors:
        raise SystemExit("Check failed previews in the browser: " + ", ".join(errors))


def render(root, a, selected):
    resolver = ae.Resolver(a.pantry, root)
    run = root / "renders" / uuid.uuid4().hex[:10]
    run.mkdir(parents=True)
    queue = {}
    for i, record in enumerate(selected):
        dest = run / f"{i:03d}"
        dest.mkdir()
        record.pop("issue", None)
        try:
            if record["kind"] == "CSC":
                task = dict(
                    blend=record["blend"], expanded=record["expanded"], state=record["states"][0]
                )
            else:
                state = state_for(record, a.state)
                path = (a.pantry / record["path"]).resolve()
                if not path.is_relative_to(a.pantry / "Assets") or path.suffix.lower() != ".ast":
                    raise ValueError("Outside Pantry")
                task = job(resolver, path, state, root, a.cache or root / "_cache", a.resource)
            task["stage"] = str(a.stage)
            write(dest / "job.json", task)
            queue[dest] = record
            print("Prepared", record["name"], task["state"], flush=True)
        except (ValueError, OSError, RuntimeError, ET.ParseError) as exc:
            record["issue"] = str(exc)[:400]
            print(record["name"], record["issue"], flush=True)
    if not queue:
        return
    write(run / "queue.json", [str(d / "job.json") for d in queue])
    cmd = [
        a.blender,
        "-b",
        "--factory-startup",
        "--disable-autoexec",
        "--threads",
        str(a.threads),
        "--python-exit-code",
        "1",
        "-P",
        HERE / "render.py",
        "--",
        run / "queue.json",
    ]
    with (run / "blender.log").open("wb") as stream:
        result = subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT)
    for dest, record in queue.items():
        required = ["report.json", "paint.png", "clay.png", "plan.png", "inspection.blend"]
        if not all((dest / f).is_file() for f in required):
            error = dest / "error.txt"
            record["issue"] = (
                error.read_text(encoding="utf8")[-350:]
                if error.exists()
                else f"Blender failed ({result.returncode}), see {run}/blender.log"
            )
            continue
        metrics = read(dest / "report.json")
        if any(metrics[k] != count for k, count in record.get("expected", {}).items()):
            record["issue"] = "Geometry totals disagree with the original study"
            continue
        record["preview"] = dict(metrics, folder=dest.relative_to(root).as_posix() + "/")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ["pantry", "archive", "blender", "stage", "cache", "output", "review"]:
        cli.add_argument(
            "--" + key, type=lambda s: Path(s).resolve(), required=key in ("output", "pantry")
        )
    cli.add_argument("--select", nargs="+", default=[], help="Exact gameplay IDs or AST stems")
    cli.add_argument(
        "--study", action="append", default=[], type=Path, help="A csc_model build folder"
    )
    cli.add_argument("--workshops", action="store_true", help="Render a curated starter set")
    cli.add_argument("--extend", action="store_true", help="Update an existing local shelf")
    cli.add_argument("--find", help="Print catalogue matches")
    cli.add_argument("--state", help="Use a particular native group state")
    cli.add_argument("--resource", help="ResourceType for conditional props, e.g. RESOURCE_MARBLE")
    cli.add_argument("--threads", type=int, default=7)
    build(cli.parse_args())
