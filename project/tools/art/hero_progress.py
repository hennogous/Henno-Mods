"""Keep a resumable CSC hero review. The workflow table is the checklist."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[3]
HEROES = ROOT / "project/tools/art/heroes"
RECORDS = ROOT / "memory/hero_reviews"
STATES = ("checked", "partial", "waiting", "na")


def checklist():
    rules = {}
    for line in (HEROES / "workflow.md").read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ") or line.startswith("| Check "):
            continue
        key, inputs, requirement = map(str.strip, line.strip("|").split("|"))
        deps = [] if inputs == "-" else [x.strip() for x in inputs.split(",")]
        if not re.fullmatch("[a-z_]+", key) or key in rules or set(deps) - rules.keys() or not requirement:
            raise ValueError(f"Check duplicate, invalid or unordered rule {line}")
        rules[key] = (deps, hashlib.sha256(line.encode()).hexdigest())
    if not {"brief", "audits", "game", "acceptance"} <= rules.keys():
        raise ValueError("Incomplete hero checklist")
    return rules


def fingerprint(path):
    if not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def invalidate(entries, rules, key, reason):
    # A missing intermediate check must not stop propagation to later evidence.
    affected = {key}
    for name, (inputs, _) in rules.items():
        if name == key or affected.intersection(inputs):
            affected.add(name)
            if name in entries:
                entries[name].setdefault("stale", {})[key] = reason


def refresh(entries, rules):
    for key, entry in entries.items():
        if key not in rules or key in entry.get("stale", {}):
            continue
        if entry.get("rule") != rules[key][1]:
            invalidate(entries, rules, key, "checklist requirement changed")
        # A map audit cannot establish authorship. Older sign-offs and generic
        # watches lack the reviewer's declaration about the original paintings.
        if key == "paint" and entry.get("state") in {"checked", "na"}:
            sources = entry.get("painted_sources")
            if (entry["state"] == "na" or not sources
                    or not all(entry.get("files", {}).get(s) for s in sources)):
                invalidate(entries, rules, key, "verified painted source required")
        for file, old in entry.get("files", {}).items():
            if fingerprint(ROOT / file) != old:
                invalidate(entries, rules, key, f"changed or missing {file}")


def main(argv=None):
    rules = checklist()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hero", help="Standard AST stem, e.g. CSC_APOTHECARIES_Apothecary")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--init", action="store_true")
    action.add_argument("--change", choices=rules)
    action.add_argument("--record", nargs=2, metavar=("CHECK", "STATE"), help=", ".join(STATES))
    action.add_argument("--ready", action="store_true", help="Exit 1 for unfinished review")
    parser.add_argument("--note", type=str.strip)
    parser.add_argument("--next", type=str.strip, help="Current source, next action and holds")
    parser.add_argument("--watch", action="append", type=Path, default=[])
    parser.add_argument("--painted-source", action="append", type=Path, default=[],
                        help="Original painting inspected for painted authorship (repeat per source)")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args(argv)
    if not re.fullmatch(r"CSC_[A-Z0-9]+_[A-Za-z0-9_]+", args.hero) or args.hero.endswith("_2"):
        parser.error("Use a standard hero AST stem")
    if (args.record or args.change) and not args.note:
        parser.error("Supply evidence or a reason with --note")
    if args.watch and not args.record or args.note and not (args.change or args.record):
        parser.error("Use --watch with --record and --note with --record or --change")
    if args.painted_source and (not args.record or args.record[0] != "paint"):
        parser.error("Use --painted-source with --record paint")
    path = RECORDS / (args.hero + ".json")
    if args.init:
        if path.exists():
            parser.error(f"Existing review {path}")
        data = {"hero": args.hero, "checks": {}}
    else:
        if not path.exists():
            parser.error("No record yet. Use --init after checking the AST name")
        data = json.loads(path.read_text(encoding="utf-8"))
    if data["hero"] != args.hero:
        parser.error("Wrong hero in record")
    entries = data["checks"]
    refresh(entries, rules)
    if args.change:
        invalidate(entries, rules, args.change, args.note)
    if args.record:
        key, state = args.record
        if key not in rules or state not in STATES:
            parser.error("Unknown check or state")
        if state == "na" and key in {"brief", "paint", "audits", "game", "acceptance"}:
            parser.error("This check requires evidence")
        if key == "paint" and state == "checked" and not args.painted_source:
            parser.error("Paint requires --painted-source for each verified original painting")
        files = {}
        paintings = []
        for file in args.watch + args.painted_source:
            painted = file in args.painted_source
            file = file.resolve()
            if not file.is_file():
                parser.error(f"Expected a file at {file}")
            if painted and (not file.stat().st_size or file.suffix.lower() in {
                    ".py", ".js", ".mjs", ".ps1", ".json", ".log", ".md", ".txt"}):
                parser.error(f"Expected an original painting at {file}")
            name = file.relative_to(ROOT) if file.is_relative_to(ROOT) else file
            files[name.as_posix()] = fingerprint(file)
            if painted and name.as_posix() not in paintings:
                paintings.append(name.as_posix())
        # Replacing evidence doesn't imply a new design. Use --change for edits.
        entries[key] = dict(state=state, note=args.note, rule=rules[key][1],
                            date=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        if files:
            entries[key]["files"] = files
        if paintings:
            entries[key]["painted_sources"] = paintings
    if args.next is not None:
        data["next"] = args.next
    if args.init or args.record or args.change or args.next is not None:
        RECORDS.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        tmp.replace(path)
    print(args.hero, data.get("next", ""))
    groups = {}
    for key in rules:
        entry = entries.get(key, {})
        state = "stale" if entry.get("stale") else entry.get("state", "open")
        if not entry.get("note", "").strip():
            state = "open"
        groups.setdefault(state, []).append(key)
        if args.details or state in {"waiting", "partial", "stale"}:
            print(f"{key} [{state}]", entry.get("note", ""))
            for source in entry.get("painted_sources", []):
                print("  Painted source", source)
            for source, reason in entry.get("stale", {}).items():
                print(f"  Recheck after {source} - {reason}")
    for state, keys in groups.items():
        print(f"{state} ({len(keys)})", ", ".join(keys))
    profile = (HEROES / path.name).is_file()
    if not profile:
        print("Missing native hero audit profile", path.name)
    pending = not profile or bool(groups.keys() - {"checked", "na"})
    print("Review incomplete" if pending else "Recorded coverage complete. Verify actual audit and approval evidence.")
    return int(args.ready and pending)


if __name__ == "__main__":
    sys.exit(main())
