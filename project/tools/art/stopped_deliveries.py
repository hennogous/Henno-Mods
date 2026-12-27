"""Derive delivery-free Quarter bases from the saved AE placements."""
from pathlib import Path
import argparse
import xml.etree.ElementTree as ET

MOD = Path(__file__).resolve().parents[3] / "Civ Supply Chains"
QUARTERS = ("BAKERS", "TAILORS", "APOTHECARIES")
ROADS = ("03", "04", "05")
SUFFIX = "_No_Delivery"


def stopped_base(source, name, existing=None):
    """Keep the saved layout, including nested stock and the fountain, intact."""
    prefix, _, road = name.partition("Classical_Base_")
    if prefix not in {f"CSC_{q}_" for q in QUARTERS} or road not in ROADS:
        raise ValueError(f"{name}: not a delivery layout")
    delivery = prefix + "Delivery"
    root = ET.fromstring(source)
    if root.find("m_Name").get("text") != name:
        raise ValueError(f"{name}: wrong district asset")
    points = root.find("m_BehaviorData/m_behaviorDataSets/m_attachmentPoints/m_Points")
    route, = [p for p in points if p.find(f".//m_EntryName[@text='{delivery}']") is not None]
    points.remove(route)
    # Tailors 04 has two campfires. Henno placed the second one separately
    # in AE for each state. Keep its stopped position on subsequent exports.
    if name == "CSC_TAILORS_Classical_Base_04" and existing is not None:
        previous = ET.fromstring(existing)
        if previous.find("m_Name").get("text") != name + SUFFIX:
            raise ValueError(f"{name}: wrong stopped asset")
        def campfire(parent):
            point, = [p for p in parent if p.find("m_Name").get("text") == "newAttachmentPoint_81"
                      and p.find(".//m_EntryName[@text='VIL_Tribal_Thatch_Campfire_A_Lit']") is not None]
            return point.find("m_position")
        prior = campfire(previous.find("m_BehaviorData/m_behaviorDataSets/m_attachmentPoints/m_Points"))
        position = campfire(points)
        for axis in "xyz":
            position.find(axis).text = prior.findtext(axis)
    root.find("m_Name").set("text", name + SUFFIX)
    # Keep the AE XML dialect and indentation for easy placement comparisons.
    ET.indent(root, space="\t")
    return ('<?xml version="1.0" encoding="UTF-8" ?>\n'
            + ET.tostring(root, encoding="unicode").replace(" />", "/>") + "\n")


def sync(mod, quarter, write=False):
    for number in ROADS:
        name = f"CSC_{quarter}_Classical_Base_{number}"
        assets = mod / "Assets"
        target = assets / (name + SUFFIX + ".ast")
        try:
            existing = target.read_bytes() if target.is_file() else None
            expected = stopped_base((assets / (name + ".ast")).read_bytes(), name, existing)
        except (OSError, ValueError, ET.ParseError) as error:
            yield f"{name}: cannot derive stopped route ({error})"
            continue
        if target.is_file() and target.read_text(encoding="utf-8") == expected:
            continue
        if write:
            target.write_text(expected, encoding="utf-8")
        else:
            yield f"{target.name} needs regeneration with stopped_deliveries.py --quarter {quarter} --write"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mod", type=Path, default=MOD)
    parser.add_argument("--quarter", choices=QUARTERS)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    quarters = [args.quarter] if args.quarter else QUARTERS
    errors = [error for q in quarters for error in sync(args.mod, q, args.write)]
    for message in errors:
        print(message)
    raise SystemExit(bool(errors))
