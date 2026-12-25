"""Derive the three Herbalist-damaged bases from the saved AE placements."""
from pathlib import Path
import argparse
import xml.etree.ElementTree as ET

MOD = Path(__file__).resolve().parents[4] / "Civ Supply Chains"
BASE = "CSC_APOTHECARIES_Classical_Base_"
DELIVERY = "CSC_APOTHECARIES_Delivery"
SUFFIX = "_No_Delivery"


def stopped_base(source, name):
    """Keep the saved layout, including nested stock and the fountain, intact."""
    root = ET.fromstring(source)
    if root.find("m_Name").get("text") != name:
        raise ValueError(f"{name}: wrong district asset")
    points = root.find("m_BehaviorData/m_behaviorDataSets/m_attachmentPoints/m_Points")
    route, = [p for p in points if p.find(f".//m_EntryName[@text='{DELIVERY}']") is not None]
    points.remove(route)
    root.find("m_Name").set("text", name + SUFFIX)
    # Keep the AE XML dialect and indentation for easy placement comparisons.
    ET.indent(root, space="\t")
    return ('<?xml version="1.0" encoding="UTF-8" ?>\n'
            + ET.tostring(root, encoding="unicode").replace(" />", "/>") + "\n")


def sync(mod, write=False):
    for number in ("03", "04", "05"):
        name = BASE + number
        assets = mod / "Assets"
        target = assets / (name + SUFFIX + ".ast")
        expected = stopped_base((assets / (name + ".ast")).read_bytes(), name)
        if target.is_file() and target.read_text(encoding="utf-8") == expected:
            continue
        if write:
            target.write_text(expected, encoding="utf-8")
        else:
            yield f"{target.name} needs regeneration with stopped.py --write"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mod", type=Path, default=MOD)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    errors = list(sync(args.mod, args.write))
    for message in errors:
        print(message)
    raise SystemExit(bool(errors))
