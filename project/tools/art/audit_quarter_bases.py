"""Read CSC Landmark selections and check the B/T and Apothecaries base patterns.

Run from any directory. Point --mod at the actual ModBuddy project, especially
when reviewing a worktree. Only --strict treats unfinished coverage as failure.
"""

import argparse
import json
import math
import re
import struct
import xml.etree.ElementTree as ET
from collections import Counter
from functools import lru_cache
from pathlib import Path

HEROES = {
    "BAKERS": ("WIND_MILL", "BAKERY", "CAFE"),
    "TAILORS": ("TEXTILE_WORKSHOP", "TAILOR", "FASHION_HOUSE"),
    "APOTHECARIES": ("HERBALIST", "APOTHECARY", "ALCHEMIST"),
}
ANCIENT = "ARTERA_ANCIENT"
DEFAULT = "DEFAULT"
APOTH = "APOTHECARIES"
SHADE_TREE = "CSC_ALL_Forest_Decid_02"
FOREST_TREES = {"Tree_Decid_02": SHADE_TREE}
EFFECTS = {
    "HERBALIST": "2_EFFECT_FAITH",
    "APOTHECARY": "3_EFFECT_HEALING",
    "ALCHEMIST": "4_EFFECT_SCIENCE",
}


def xml(path):
    # Firaxis descriptors use both single and double colons without a namespace.
    return ET.fromstring(
        re.sub(rb"AssetObjects:+", b"AssetObjects..", path.read_bytes())
    )


def text(node, key="m_Name"):
    elem = node.find(key) if node is not None else None
    return elem.get("text", "") if elem is not None else ""


def field(node, key):
    return next(
        (e for e in node.iter("Element") if text(e, "m_ParamName") == key), None
    )


def entry(node):
    return text(field(node, "Asset"), "m_EntryName")


def models(ast):
    return ast.findall("m_GeometrySet/m_ModelInstances/Element")


def points(ast):
    return ast.findall(
        "m_BehaviorData/m_behaviorDataSets/m_attachmentPoints/m_Points/Element"
    )


def visible(model):
    result = set()
    for group in model.findall("m_GroupStates/Element"):
        switch = field(group, "Visible")
        if switch is not None and switch.findtext("m_bValue") == "true":
            result.add(text(group, "m_StateName"))
    return result


def cottage_issues(ast):
    """The native plantation cottages use their ruined meshes during construction."""
    states = set().union(*(visible(m) for m in models(ast)))
    if "Construction" in states:
        yield "plantation cottage visible during construction"
    for state in ("Worked", "Pillaged"):
        if state not in states:
            yield f"plantation cottage missing {state}"


def texture_info(mod, texture):
    if not texture:
        return "unbound"
    path = mod / "Textures" / (texture + ".dds")
    if not path.is_file():
        return f"{texture} (no local DDS)"
    with path.open("rb") as source:
        header = source.read(20)
    if len(header) != 20 or header[:4] != b"DDS ":
        return f"{texture} (invalid DDS header)"
    height, width = struct.unpack_from("<II", header, 12)
    return f"{texture} ({width}x{height})"


def describe_materials(mod, ast):
    # Inspect bindings on intact local geometry. A separate light mesh can
    # supply night windows, so individual empty slots are informational.
    materials = set()
    for model in models(ast):
        for group in model.findall("m_GroupStates/Element"):
            switch = field(group, "Visible")
            if (
                text(group, "m_StateName") == "Worked"
                and switch is not None
                and switch.findtext("m_bValue") == "true"
            ):
                materials.add(text(field(group, "Material"), "m_ObjectName"))
    for name in sorted(materials):
        path = mod / "Materials" / (name + ".mtl")
        if not path.is_file():
            continue
        mat = xml(path)
        bindings = []
        for slot in ("BaseColor", "Normal", "AO", "Metalness", "Gloss", "Emissive"):
            texture = text(field(mat, slot), "m_ObjectName")
            bindings.append(f"{slot}={texture_info(mod, texture)}")
        yield name + " | " + " | ".join(bindings)


PROFILES = Path(__file__).with_name("heroes")
DEBRIS = "CSC_ALL_Single_PIL_Decal"
# Only the existing kit scenes predate the custom-hero contract. New work
# in these same Quarters must still register a reviewed pair.
LEGACY_HEROES = {
    "CSC_BAKERS_" + name for name in (
        "Wind_Mill", "Water_Mill", "Bakery", "Cafe", "Wind_Mill_Modern",
        "Water_Mill_Modern", "Bakery_Modern",
    )
} | {"CSC_TAILORS_Textile_Workshop", "CSC_TAILORS_Tailor", "CSC_TAILORS_Fashion_House"}


def profiles():
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in PROFILES.glob("*.json")}


def position(point):
    """AST positions are in AE units. FGX vertices and review notes use ten times that."""
    return tuple(10 * float(point.findtext("m_position/" + a, "nan")) for a in "xyz")


def smoke_points(ast, fx):
    data = ast.find("m_BehaviorData/m_behaviorDataSets")
    bindings = data.findall("m_timelineBindings/m_Bindings/Element")
    timelines = data.findall("m_timelines/m_Timelines/Element")
    for binding in bindings:
        for timeline in timelines:
            if text(binding, "m_TimelineName") != text(timeline):
                continue
            for trigger in timeline.findall("m_Triggers/Element"):
                if text(trigger, "m_FXName") == fx:
                    yield text(binding, "m_SlotName"), text(trigger, "m_AttachmentPointName")


def debris_issues(parent, owner, placements, roof_scale=1):
    cards = [p for p in points(parent) if entry(p) == DEBRIS]
    if Counter(map(text, cards)) != Counter("Debris_" + label for label in placements):
        yield f"check debris placements on {owner}"
    for p in cards:
        label = text(p)
        target = placements.get(label.removeprefix("Debris_"))
        if not target:
            continue
        x, y, size, angle = target
        scale = float(p.findtext("m_scale", "nan"))
        yaw = -math.degrees(float(p.findtext("m_orientation/z", "nan")))
        if (text(p, "m_ModelInstanceName") != owner or text(p, "m_BoneName") != owner
                or not math.isfinite(scale) or scale <= 0):
            yield f"check {label} scale and pivot"
        # Wind Mill and Textile Workshop roof cards span 135–150 model units.
        # The shared card is 100.4 wide. Smaller spills follow their own props.
        # A uniformly resized roof carries its calibrated spill with it.
        elif label.endswith("Roof") and not 1.3 * roof_scale <= scale <= 1.55 * roof_scale:
            yield f"{label} scale {scale} outside the reference roof range"
        elif not math.isclose(size, scale, rel_tol=0.1):
            yield f"{label} scale {scale} differs from {size}"
        if not (math.dist(position(p), (x, y, 0)) <= 5 and abs((yaw-angle+180) % 360-180) <= 10):
            yield f"check {label} placement on {owner}"


def hero_paint(spec, suffix):
    return spec.get("service_paint", spec["paint"] + "_2") if suffix else spec["paint"]


def hero_state_issues(mod, ast, asset, base, spec):
    """Validate a saved custom hero against its reviewed architecture and scene."""
    name = text(ast)
    suffix = name.removeprefix(base)
    if suffix not in ("", "_2"):
        yield f"unexpected variant {name}"
    paint = hero_paint(spec, suffix)
    dark = spec.get("non_emissive", [paint, paint])[int(bool(suffix))]
    shell = base + "_CON+PIL"
    standing = spec.get("standing_mesh", base + "_Mesh")
    expected = {
        standing: (base, {"Worked", "Unworked"}),
        base + "_Shell": (shell, {"Construction", "Pillaged"}),
        "Scaffolding": (shell, {"Construction"}),
    }
    # Extra stock frames own their material and state groups independently.
    scaffolds = spec.get("native_scaffolds", {})
    if scaffolds and spec.get("scaffolds_only_as_props"):
        del expected["Scaffolding"]
    for mesh in spec.get("furnishings", []):
        expected[mesh] = (base, {"Worked", "Unworked"})
    # A shared FGX can carry alternative painted surfaces. Require exactly
    # the active set on the standing building and reject any visible sibling.
    unlit = spec.get("unlit_furnishings", {}).get("service" if suffix else "standard", {})
    for mesh in unlit:
        expected[mesh] = (base, {"Worked", "Unworked"})
    for mesh in spec.get("breakage", []):
        expected[mesh] = (shell, {"Pillaged"})
    for mesh in spec.get("construction_supplies", []):
        expected[mesh] = (shell, {"Construction"})
    found = {key: [] for key in expected}
    wear = set()
    for model in models(ast):
        geo = text(model, "m_GeoName")
        if geo == spec["wear"]:
            wear.update(visible(model))
        for group in model.findall("m_GroupStates/Element"):
            mesh = text(group, "m_MeshName")
            switch = field(group, "Visible")
            if switch is None or switch.findtext("m_bValue") != "true":
                continue
            state = text(group, "m_StateName")
            if mesh not in found:
                if geo != spec["wear"]:
                    yield f"{name} unclassified visible group {mesh} on {geo}"
                continue
            if geo != expected[mesh][0] or text(model) != geo:
                yield f"{name} wrong geometry or pivot on {mesh}"
            found[mesh].append(state)
            material = text(field(group, "Material"), "m_ObjectName")
            should_emit = geo == base and state == "Worked" and mesh not in unlit
            if spec.get("non_emissive") and mesh in spec.get("furnishings", []):
                should_emit = False
            surface = unlit.get(mesh, paint if should_emit else dark)
            # A bespoke scaffold unwrapped into the building atlas needs the
            # same state paint as its stock. Kit frames retain the Pantry map.
            kit_frame = mesh == "Scaffolding" and not spec.get("scaffold_uses_paint")
            if material != ("Pillage_Construction_01" if kit_frame else surface):
                yield f"{name} unexpected material on {mesh} in {state}"
            burn = text(field(group, "BurnMaterial"), "m_ObjectName")
            damaged = geo == shell and state == "Pillaged"
            if burn != ("DefaultBurnMaterial" if damaged else ""):
                yield f"{name} unexpected BurnMaterial {burn!r} on {mesh} in {state}"
            switch = field(group, "EmissiveEnabled")
            lit = switch is not None and switch.findtext("m_bValue") == "true"
            if lit != should_emit:
                yield f"{name} unexpected emission setting on {mesh} in {state}"
    for mesh, states in found.items():
        if sorted(states) != sorted(expected[mesh][1]):
            yield f"{name} {mesh} visible in {sorted(states)}, expected {sorted(expected[mesh][1])}"
    # Permanent paving can outlast the building. Other occupational marks
    # keep the default Worked rule with optional Unworked visibility.
    if "wear_states" in spec:
        if wear != set(spec["wear_states"]):
            yield f"{name} {spec['wear']} visible in {sorted(wear)}, expected {sorted(spec['wear_states'])}"
    elif wear - {"Unworked"} != {"Worked"}:
        yield f"{name} check occupational wear visibility"
    path = mod / "Materials" / (paint + ".mtl")
    if not path.is_file():
        yield f"{name} missing material {paint}"
    else:
        mat = xml(path)
        light = text(field(mat, "Emissive"), "m_ObjectName")
        if texture_info(mod, light) != spec["light"] + " (512x512)":
            yield f"{name} missing shared loft light"
        slots = {"BaseColor": "B", "Normal": "N", "AO": "AO"}
        if spec.get("quarter_atlas"):
            slots.update(Metalness="M", Gloss="G")
        if spec.get("non_emissive"):
            slots["Opacity"] = "O"
            dark_path = mod / "Materials" / (dark + ".mtl")
            if not dark_path.is_file():
                yield f"{name} missing non-emissive material {dark}"
            else:
                unlit_mat = xml(dark_path)
                if text(field(unlit_mat, "Emissive"), "m_ObjectName"):
                    yield f"{dark} must not bind an emissive map"
                for slot in slots:
                    if text(field(unlit_mat, slot), "m_ObjectName") != text(field(mat, slot), "m_ObjectName"):
                        yield f"{dark} and {paint} must share {slot}"
        for slot, code in slots.items():
            tex = text(field(mat, slot), "m_ObjectName")
            if not tex or not all((mod / "Textures" / (tex + ext)).is_file() for ext in (".dds", ".tex")):
                yield f"{name} missing {slot} texture {tex}"
            elif spec.get("quarter_atlas"):
                channel = "Alt_B" if code == "B" and suffix else code
                expected = f"CSC_{spec['quarter']}_{channel}"
                if slot == "AO":
                    expected = spec.get("state_ao", expected)
                if texture_info(mod, tex) != f"{expected} (1024x1024)":
                    yield f"{name} {slot} requires {expected} (1024x1024), got {texture_info(mod, tex)}"

    smoke = list(smoke_points(ast, spec["smoke"]))
    sources = [p for p in points(ast) if ("PILLAGED_A", text(p)) in smoke]
    if (len(smoke) != 1 or len(sources) != 1 or entry(sources[0])
            or text(sources[0], "m_ModelInstanceName") != shell
            or text(sources[0], "m_BoneName") != shell
            or not all(map(math.isfinite, position(sources[0])))):
        yield f"{name} needs one pillage smoke trigger on the shell"

    # A separately pivoted workbench may need its own alternate painted AST.
    # Match the actual child first, then verify its geometry and material.
    painted = {p + suffix: p for p in spec.get("painted_props", [])}
    props = Counter({p + suffix if p + suffix in painted else p: count for p, count in spec["props"].items()})
    # A Service can exchange the cloth on a rack while retaining the AE pose.
    if suffix:
        for original, replacement in spec.get("service_prop_swaps", {}).items():
            props[replacement] += props.pop(original)
    props.update(scaffolds)
    patches = Counter(spec.get("attached_wear", {}))
    # The standard Workshop has a path where the Service cart parks.
    # Check that path against its saved pose instead of requiring a duplicate.
    if not suffix:
        patches.update(spec.get("standard_wear", {}).keys())
    props.update(patches)
    if suffix:
        props[spec["delivery"]] += 1
        props.update(spec.get("service_additions", {}).keys())
    placed = [p for p in points(ast) if entry(p) and entry(p) != DEBRIS]
    if Counter(map(entry, placed)) != props:
        yield f"{name} check occupation props and Service delivery"
    for p in placed:
        culling = "OPTIONAL" if entry(p) in spec.get("optional_culling", ()) else "PERMANENT"
        if (text(field(p, "Cull Mode"), "m_Value") != culling
                or text(p, "m_ModelInstanceName") != base or text(p, "m_BoneName") != base):
            yield f"{name} {text(p)} check independent prop pivot and culling"
        if entry(p) == spec["delivery"] and not math.dist(position(p), spec["road_position"]) <= 5:
            yield f"{name} delivery moved off its reviewed road position"
        if entry(p) == spec["delivery"] and "delivery_scale" in spec:
            if not math.isclose(float(p.findtext("m_scale")), spec["delivery_scale"], abs_tol=1e-5):
                yield f"{name} delivery scale differs from the saved AE pose"
        pose = spec.get("service_additions" if suffix else "standard_wear", {}).get(entry(p))
        if pose and (math.dist(position(p), pose[:3]) > .001 or
                     abs(float(p.findtext("m_orientation/z")) - pose[3]) > .00001 or
                     (len(pose) == 5 and abs(float(p.findtext("m_scale")) - pose[4]) > .00001)):
            yield f"{name} {entry(p)} moved from the saved AE pose"
    for prop in props:
        child = asset(prop)
        if child is None:
            yield f"{name} missing prop {prop}"
            continue
        states = set().union(*(visible(m) for m in models(child)))
        if prop in patches:
            if states != {"Worked", "Pillaged", "Unbuilt", "Construction", "Unworked"}:
                yield f"{name} {prop} check permanent wear {sorted(states)}"
            continue
        if prop in scaffolds:
            if not prop.startswith("PROP_Scaffold_") or states != {"Construction"}:
                yield f"{name} {prop} check Construction-only scaffold {sorted(states)}"
            continue
        if states - {"Unworked"} != {"Worked"}:
            yield f"{name} {prop} check prop visibility {sorted(states)}"
        owner = painted.get(prop, prop)
        if prop in painted:
            if [text(m, "m_GeoName") for m in models(child)] != [owner]:
                yield f"{prop} expected shared geometry {owner}"
            for model in models(child):
                for group in model.findall("m_GroupStates/Element"):
                    if (text(group, "m_StateName") in ("Worked", "Unworked")
                            and text(field(group, "Material"), "m_ObjectName") != dark):
                        yield f"{prop} expected {dark}"
        for issue in debris_issues(child, owner, spec["prop_debris"].get(owner, {})):
            yield f"{name} {issue}"
    for issue in debris_issues(ast, shell, spec["debris"], spec.get("roof_debris_scale", 1)):
        yield f"{name} {issue}"
    card = asset(DEBRIS)
    if card is None or set().union(*(visible(m) for m in models(card))) != {"Pillaged"}:
        yield f"{name} debris must be Pillaged-only"


def shell_group_issues(base, spec):
    """A missing declaration used to silently skip the visibility and burn checks."""
    used = {base + "_Shell", "Scaffolding", spec.get("standing_mesh", base + "_Mesh"),
            *spec.get("furnishings", [])}
    for key in ("construction_supplies", "breakage"):
        groups = spec.get(key)
        if not groups:
            yield f"{base} missing custom shell groups for {key}"
            continue
        for mesh in groups:
            if not mesh.strip() or mesh in used:
                yield f"{base} requires a distinct mesh for {key}, got {mesh!r}"
            used.add(mesh)


def hero_pair_issues(mod, base, spec, asset, rows):
    """Landmark selection and preserved AE placements across the Service switch."""
    yield from shell_group_issues(base, spec)
    variants = [(entry(r), text(field(r, "SelectionRule"), "m_Value").strip())
                for r in rows if text(field(r, "Tag_HeroBuilding"), "m_ElementName") == spec["building"]]
    if sorted(variants) != [(base, ""), (base + "_2", f"[CITYPROP:{spec['service']}]")]:
        yield f"{base} expected exactly the standard and Service Landmark variants"
    signatures = []
    textures = []
    for name in (base, base + "_2"):
        ast = asset(name)
        if ast is None or text(ast) != name:
            yield f"{name} missing or mismatched hero AST"
            continue
        yield from hero_state_issues(mod, ast, asset, base, spec)
        painted_variants = {n + "_2" for n in spec.get("painted_props", [])}
        triggers = {t.get("text") for t in ast.iter("m_AttachmentPointName")}
        measured = Counter()

        def placement(p):
            label, prop = text(p), entry(p)
            # AE renumbers copied props and can exchange two identical bales.
            # Match static instances by asset and transform. Timeline anchors
            # still require the exact label referenced by the behavior.
            if prop and label not in triggers:
                label = ""
            if name == base + "_2":
                for original, replacement in spec.get("service_prop_swaps", {}).items():
                    if prop == replacement:
                        prop = original
                        break
            if name == base + "_2" and prop in painted_variants:
                prop = prop.removesuffix("_2")
                label = label.removesuffix("_2")
            # Only one copy of a repeated prop may move between the two layouts.
            # Match it by pose, since AE can renumber the other copies on save.
            poses = spec.get("service_placements", {}).get(prop)
            if poses:
                target = poses["service" if name != base else "standard"]
                # A fifth coordinate pins the scale for each appearance, e.g.
                # a smaller crate beside the Sacristan's cotton basket.
                scale = float(p.findtext("m_scale", "1"))
                if (math.dist(position(p), target[:3]) <= .001
                        and abs(float(p.findtext("m_orientation/z")) - target[3]) <= .00001
                        and (len(target) == 4 or abs(scale - target[4]) <= .00001)):
                    measured[prop] += 1
                    return (label, prop, scale if len(target) == 4 else None,
                            tuple(float(p.findtext("m_orientation/" + a, "0")) for a in "xy"))
            # AE rounds to six decimals on save, including rotations and
            # scales. Compare the deltas below to avoid rounding boundaries.
            return (label, prop, *position(p), float(p.findtext("m_scale", "1")),
                    *(float(p.findtext("m_orientation/" + a, "0")) for a in "xyz"))
        # Ignore only unused AE placeholders. Keep FX anchors even though
        # their asset field is empty.
        signatures.append([placement(p) for p in points(ast)
                                  if entry(p) != spec["delivery"] and entry(p) not in spec.get("service_additions", {}) and
                                  entry(p) not in spec.get("standard_wear", {}) and
                                  (entry(p) or text(p) in triggers or not text(p).startswith("newAttachmentPoint_"))])
        for prop in spec.get("service_placements", {}):
            if measured[prop] != 1:
                yield f"{name} expected one saved pose for {prop}, found {measured[prop]}"
        path = mod / "Materials" / (hero_paint(spec, name.removeprefix(base)) + ".mtl")
        if path.is_file():
            textures.append([text(field(xml(path), k), "m_ObjectName")
                             for k in ("BaseColor", "Normal", "AO", "Metalness", "Gloss", "Emissive")])
    if len(signatures) == 2:
        remaining = list(signatures[1])
        for item in signatures[0]:
            match = next((other for other in remaining if other == item or
                          (len(item) == len(other) == 9 and item[:2] == other[:2]
                           and math.dist(item[2:5], other[2:5]) <= .001
                           and math.dist(item[5:], other[5:]) <= .00001)), None)
            if match is None:
                yield f"{base} Service changes a standard placement"
                break
            remaining.remove(match)
        else:
            if remaining:
                yield f"{base} Service changes a standard placement"
    if len(textures) == 2 and (textures[0][0] == textures[1][0] or textures[0][1:] != textures[1][1:]):
        yield f"{base} expected distinct Service paint and shared surface maps"


def expected_rows(quarter):
    # Keys describe occupants, independent of author-assigned Base_NN names.
    first, third, fourth = HEROES[quarter]
    yield (ANCIENT, (), False), ("Ancient", "S", False)
    yield (DEFAULT, (), False), ("01", "M", False)
    for hero in [first, "WATER_MILL"] if quarter == "BAKERS" else [first]:
        water = hero == "WATER_MILL"
        # Check the first building's unlock when adding a Quarter. Irrigation
        # permits a Herbalist while the city still uses Ancient art.
        if quarter in {"BAKERS", APOTH}:
            yield (ANCIENT, (hero,), False), ("Ancient", "S", False)
        yield (DEFAULT, (hero,), False), ("01" if water else "02", "M", False)
        # Both routes share the store. Wind Mill wear now belongs to the base,
        # so the Water Mill needs neither a route nor a separate store AST.
        large = "L"
        for occupants, road in [
            ((third,), "03"),
            ((fourth,), "04"),
            ((third, fourth), "05"),
        ]:
            key = tuple(sorted((hero, *occupants)))
            yield (DEFAULT, key, False), (road, large, not water)
            if road == "05":
                yield (DEFAULT, key, True), (road, large + "_2", not water)


def service_rule_ok(rule, quarter, classifiers):
    # A missing stage, OR or duplicated classifier must never activate storage.
    parts = re.split(r"\s+and\s+", rule)
    matches = [
        re.fullmatch(
            r"\[CITYPROP:(CSC_" + quarter + r"_STAGE_([234])_EFFECT_\w+_ACTIVE)\]", p
        )
        for p in parts
    ]
    return (
        len(parts) == 3
        and all(m and m[1] in classifiers for m in matches)
        and {m[2] for m in matches} == set("234")
    )


GUIDES = {"hex", "hex_ob", "hexmodelgeo", "dis_simplehexob"}

# expected_rows derives the road from the selected building set. The AST
# suffix varies with the mill and with the three-Service storage upgrade.
COURTS = {
    "BAKERS": "CSC_BAKERS_Mill",
    "TAILORS": "CSC_TAILORS_Needle",
    "APOTHECARIES": "CSC_APOTHECARIES_Caduceus",
}


def centre_issues(name, ast, road):
    """The public well changes with Stage 4. A farm well never fills this role."""
    water = [
        p
        for p in points(ast)
        if entry(p) in {"CSC_ALL_is_Well", "CSC_BAKERS_Well", "Fountain_Round_Lg"}
        or entry(p).endswith("_Fountain")
    ]
    late = road in ("04", "05")
    expected = "CSC_ALL_is_Well"
    courts = [m for m in models(ast) if text(m, "m_GeoName").endswith("_Court")]
    if any(entry(p).startswith("CSC_ALL_Plaza_") for p in points(ast)):
        return [f"{name} remove legacy plaza pieces"]
    if courts and not late:
        return [f"{name} paving requires the Stage 4 building"]
    if late:
        stem = COURTS.get(name.split("_")[1])
        if not stem:
            return [f"{name} missing Quarter court definition"]
        expected = stem + "_Fountain" if road == "05" else "CSC_ALL_Fountain"
        if len(courts) != 1 or text(courts[0], "m_GeoName") != stem + "_Court":
            return [f"{name} expected exactly one matching {stem}_Court"]
        groups = courts[0].findall("m_GroupStates/Element")
        if not groups or any(text(field(g, "Material"), "m_ObjectName") != "CSC_ALL_Court"
                             for g in groups):
            return [f"{name} paving must use the shared CSC_ALL_Court atlas"]
    if [entry(p) for p in water] != [expected]:
        return [f"{name} expected exactly one central {expected}"]
    if late:
        binding = field(water[0], "Asset")
        if (text(binding, "m_XLPPath").lower() != "csc_tilebases.xlp"
                or text(binding, "m_BLPPackage").lower() != "landmarks/csc_tilebases"):
            return [f"{name} fountain must bind to CSC_Tilebases"]
    # Saved AE coordinates (1/10 Blender scale), including the asset pivot offset.
    target = (
        (-0.281662, 0.671530, -0.537039) if late else (-1.227905, -1.975082, -1.290532)
    )
    if any(
        abs(float(water[0].findtext(path)) - want) > 0.0001
        for path, want in zip(
            ("m_position/x", "m_position/y", "m_orientation/z", "m_scale"), (*target, 1)
        )
    ):
        return [f"{name} displaced central {expected}"]
    return []


def apothecaries_tree_issues(ast):
    """The well gets one broad forest crown. Other trees use native district foliage."""
    placed = points(ast)
    well = next((p for p in placed if entry(p) == "CSC_ALL_is_Well"), None)
    shade = [p for p in placed if entry(p) == SHADE_TREE]
    if len(shade) != int(well is not None):
        yield "expected one forest shade tree only in the well court"
    elif well is not None and (
        text(shade[0], "m_BoneName") != text(well, "m_BoneName")
        or math.dist(position(shade[0])[:2], position(well)[:2]) > 50
    ):
        yield "no tree within the well court"

    for point in placed:
        tree = entry(point)
        if tree == SHADE_TREE:
            package = "csc_tilebases"
        elif tree.startswith(("Tree_", "CSC_ALL_Forest_")):
            if not re.fullmatch(r"Tree_[BC]_(Lg|Sm)(_Dirt)?", tree):
                yield f"{text(point)} use a native B or C district tree instead of {tree}"
                continue
            package = "tilebases"
        else:
            continue
        binding = field(point, "Asset")
        if (
            text(binding, "m_LibraryName") != "TileBase"
            or text(binding, "m_XLPClass") != "TileBase"
            or text(binding, "m_XLPPath").lower() != package + ".xlp"
            or text(binding, "m_BLPPackage").lower() != "landmarks/" + package
        ):
            yield f"{text(point)} {tree} expected TileBase binding to landmarks/{package}"


def ancient_yard_issues(ast):
    """Keep the west planting and rural wall vocabulary in both openings."""
    placed = points(ast)
    if not any(
        entry(p).startswith(("Tree_B_", "Tree_C_")) and text(p).startswith("West_")
        for p in placed
    ):
        yield "missing district tree in the west yard"
    if any(entry(p).startswith("CSC_ALL_Garden_Wall_Curve") for p in placed):
        yield "refined limestone wall in an Ancient rural yard"


def platform_issues(ast):
    """Seat the two west boxes in the local L-shaped deck, independent of AE names."""
    west = [p for p in points(ast) if entry(p) == "DIS_Ancient_Lg_Filler" and position(p)[0] < -150]
    beds = [p for p in points(ast) if entry(p) == "CSC_APOTHECARIES_HerbBed" and position(p)[0] < -200]
    if len(west) != 1 or len(beds) != 2:
        yield "expected west platform and two herb boxes"
        return
    deck = west[0]
    x, y, z = position(deck)
    scale = float(deck.findtext("m_scale"))
    angle = float(deck.findtext("m_orientation/z"))
    # Measured Pantry DIS_Ancient_Lg_Filler top and CSC HerbBed feet in
    # FGX units. The skirt runs from -4 to the pivot. Henno's AE placements
    # range from fully embedded skirts to feet sitting on the planks.
    # Allow 0.05 scene units for placement precision (0.005 in AE).
    tolerance = .05
    top = z + 13.11 * scale
    margin = tolerance / scale
    for bed in beds:
        bx, by, bz = position(bed)
        yaw = float(bed.findtext("m_orientation/z"))
        size = float(bed.findtext("m_scale"))
        bottom = bz - 4 * size
        if bottom > top + tolerance or bz < top - tolerance:
            yield f"{text(bed)} check platform contact (feet {bottom:.3f}, pivot {bz:.3f}, deck {top:.3f})"
        for dx in (-27, 27):
            for dy in (-11.7, 11.7):
                u = bx - x + size * (dx * math.cos(yaw) + dy * math.sin(yaw))
                v = by - y + size * (dy * math.cos(yaw) - dx * math.sin(yaw))
                px = (u * math.cos(angle) - v * math.sin(angle)) / scale
                py = (u * math.sin(angle) + v * math.cos(angle)) / scale
                if not (-47.37 - margin <= px <= -15.4 + margin
                        and -13.81 - margin <= py <= 29.1 + margin
                        and (px <= -30.1 + margin or py >= 15.57 - margin)):
                    yield f"{text(bed)} overhangs platform"
                    break


def bench_bed_issues(ast):
    beds = [p for p in points(ast) if entry(p) == "CSC_APOTHECARIES_HerbBed"
            and position(p)[0] > 45 and position(p)[1] < -80 and position(p)[2] > 10]
    benches = [p for p in points(ast) if entry(p) == "CSC_ALL_Workbench_Wide"]
    if len(beds) != 4:
        yield "expected four raised growing beds"
    for bed in beds:
        x, y, z = position(bed)
        for bench in benches:
            bx, by, bz = position(bench)
            if (math.dist((x, y), (bx, by)) < 1.5 and abs(z - bz - 11.59) < .05
                    and abs(float(bed.findtext("m_orientation/z")) - float(bench.findtext("m_orientation/z"))) < .02
                    and abs(float(bed.findtext("m_scale")) - .47) < .001
                    and abs(float(bench.findtext("m_scale")) - 1) < .001):
                benches.remove(bench)
                break
        else:
            yield f"{text(bed)} check growing bed support"


def herbalist_opening_issues(before, after):
    """Compare the two saved AE assemblies, including empty road control points."""
    construction = {"CSC_ALL_District_Base_CON+PIL", "CSC_ALL_District_Base_CON_Decals"}
    # These points belong to the former cottage yard regardless of their AE
    # names. The southern tree clears the delivery cart only when removed.
    yard = {
        "East_08": "CSC_APOTHECARIES_HerbBed",
        "Garden_15": "RES_Tea_Bld_B",
        "Garden_18": "Tree_B_Lg",
        "Garden_21": "IMP_PLNT_ANC_Wall_Rock_Corner",
        "Garden_Fork_Pine_6": "Tree_B_Lg",
        "DIS_Ancient_flag0010_5": "IMP_Farm_AN_Well",
        "newAttachmentPoint_2": "CSC_ALL_Curved_Path",
        "newAttachmentPoint_7": "CSC_APOTHECARIES_Herbalist_Basket",
    }

    def signature(p, *, opening=False):
        data = ET.fromstring(ET.tostring(p))
        # Compare 02 with the approved changes to 01 in AE units. The tree
        # takes the tea plant's place. AE renumbered the unchanged west flags
        # when the foreground string moved to the lane behind the Herbalist.
        if opening and text(p) == "East_9" and entry(p) == "CSC_APOTHECARIES_HerbBed":
            data.find("m_Name").set("text", "East_19")
        if opening and text(p) == "Garden_Fork_Pine" and entry(p) == "Tree_B_Lg":
            data.find("m_position/x").text = "9.731444"
            data.find("m_position/y").text = "-6.727714"
        # The west planter is seated separately on each base. Account only
        # for the saved Z change. platform_issues checks both physical seats.
        if (opening and text(p) == "East_18" and entry(p) == "CSC_APOTHECARIES_HerbBed"
                and data.findtext("m_position/z") == "1.296478"):
            data.find("m_position/z").text = "1.325464"
        if opening and entry(p) == "DIS_Roped_Flags":
            if text(p) == "newAttachmentPoint_33":
                data.find("m_Name").set("text", "newAttachmentPoint_34")
                data.find("m_position/x").text = "5.367260"
                data.find("m_position/y").text = "-6.192121"
                data.find("m_orientation/z").text = "-1.996372"
            elif text(p) == "newAttachmentPoint_34":
                data.find("m_Name").set("text", "newAttachmentPoint_36")
        # The fire moved from under the shop into the sheltered side yard.
        # Compare its binding, scale, height and other settings as usual.
        if entry(p) == "VIL_Tribal_Thatch_Campfire_A_Lit":
            for axis in "xy":
                data.find("m_position/" + axis).text = ""
        return ET.canonicalize(ET.tostring(data), strip_text=True)

    expected = Counter()
    for p in points(before):
        if text(p, "m_ModelInstanceName") in construction:
            continue
        if text(p) == "newAttachmentPoint_51" and entry(p) == "VIL_Tribal_Thatch_Campfire_A_Lit":
            continue
        if text(p).startswith("Nursery_") or yard.get(text(p)) == entry(p):
            continue
        expected[signature(p, opening=True)] += 1
    # The former campfire was replaced by the Herbalist's four bench beds.
    # Check each new pair by physical position, independent of AE numbering.
    extensions = {"Garden_7": "RES_Tea_Bld_C", "newAttachmentPoint_40": "Shrub_90_Curve_End"}
    for i in (9, 20, 21, 22):
        extensions[f"East_{i}"] = "CSC_APOTHECARIES_HerbBed"
    for i in (7, 9, 10, 12):
        extensions[f"newAttachmentPoint_{i}"] = "CSC_ALL_Workbench_Wide"
    actual = Counter()
    for p in points(after):
        if extensions.get(text(p)) == entry(p):
            del extensions[text(p)]
        else:
            actual[signature(p)] += 1
    for label in extensions:
        yield f"Ancient 02 missing yard placement {label}"
    yield from bench_bed_issues(after)
    for label, difference in (("missing or changed", expected - actual),
                              ("unexpected or changed", actual - expected)):
        for node in difference:
            yield f"Ancient 02 {label} placement {text(ET.fromstring(node))}"
    if any(text(m, "m_GeoName") in construction for m in models(after)):
        yield "Ancient 02 retains district construction geometry"
    if any(text(p, "m_ModelInstanceName") in construction for p in points(after)):
        yield "Ancient 02 retains district construction attachments"


def audit(mod, quarter, pantry=None, ancient_only=False):
    issues, lines = [], []
    prefix = "CSC_" + quarter + "_"
    districts = xml(mod / "ArtDefs/CSC_Landmarks.artdef").findall(
        "m_RootCollections/Element/Element"
    )
    dist = next(
        (d for d in districts if text(d) == "DISTRICT_" + prefix + "QUARTER"), None
    )
    if dist is None:
        return [], [f"No district Landmark for {quarter} in {mod}"]
    collections = {
        text(c, "m_CollectionName"): c.findall("Element")
        for c in dist.find("m_ChildCollections")
    }
    sets = {
        text(s): tuple(
            sorted(
                e.get("text").removeprefix("BUILDING_" + prefix)
                for e in s.iter("m_ElementName")
                if e.get("text")
            )
        )
        for s in collections["BuildingSets"]
    }
    ranges = xml(mod / "ArtDefs/CSC_GamePropertyRanges.artdef")
    classifiers = set()
    for row in ranges.findall("m_RootCollections/Element/Element"):
        prop = text(field(row, "Property Name"), "m_Value")
        if text(
            field(row, "Property Source"), "m_Value"
        ) != "CITY" or not prop.endswith("_ART"):
            continue
        for interval in row.findall("m_ChildCollections/Element/Element"):
            bounds = field(interval, "Range")
            if (
                text(interval) == prop.removesuffix("_ART") + "_ACTIVE"
                and bounds is not None
                and float(bounds.findtext("m_x")) == 1
                and float(bounds.findtext("m_y")) >= 1
            ):
                classifiers.add(text(interval))
    xlp = xml(mod / "XLPs/CSC_Tilebases.xlp")
    for row in xlp.findall("m_Entries/Element"):
        for key in ("m_EntryID", "m_ObjectName"):
            if text(row, key).lower() in GUIDES:
                issues.append("Reference hex in exported XLP")
    names = {
        text(e, "m_EntryID"): text(e, "m_ObjectName")
        for e in xlp.findall("m_Entries/Element")
    }

    @lru_cache(None)
    def asset(name):
        owned = name.startswith("CSC_")
        if owned and name not in names:
            issues.append(f"{name} missing from CSC_Tilebases.xlp")
        if not owned and not pantry:
            issues.append(f"{name} native states unchecked (provide --pantry)")
            return None
        root = mod if owned else pantry
        path = root / "Assets" / (names.get(name, name) + ".ast")
        if not path.is_file():
            issues.append(f"Unresolved AST {path}")
            return None
        root = xml(path)
        if any(text(m, "m_GeoName").lower() in GUIDES for m in models(root)):
            issues.append(f"{name} includes a reference hex")
        return root

    def check(label, actual, wanted):
        if actual != wanted:
            issues.append(f"{label} found {actual!r}, expected {wanted!r}")

    if quarter == APOTH:
        # A copied Landmark retains the donor's tint even if the hero and
        # storage use the correct textures. Check the district field itself.
        tint = field(dist.find("m_Fields"), "TintColor")
        try:
            rgb = (
                tuple(float(tint.findtext("m_" + c)) for c in "rgb")
                if tint is not None
                else None
            )
        except (ValueError, TypeError):
            rgb = None
        check("Apothecaries TintColor", rgb, (15, 97, 178))

    expected = dict(expected_rows(quarter))
    seen = Counter()
    ancient = {}
    stopped = Counter()
    if not ancient_only:
        import stopped_deliveries as damaged

        producer = HEROES[quarter][0]
        interval = prefix + producer + "_PILLAGED_ACTIVE"
        if interval not in classifiers:
            issues.append(f"Missing producer damage interval {interval}")
        issues.extend(damaged.sync(mod, quarter))
        cargo = {
            "BAKERS": "CSC_BAKERS_Flour_Closed",
            "TAILORS": "CSC_ALL_Textile_Bale",
            APOTH: "CSC_APOTHECARIES_Herbalist_HerbBox",
        }[quarter]
        children = [cargo, "CSC_ALL_Delivery_Donkey"]
        for child in [prefix + "Delivery", *children]:
            route_asset = asset(child)
            if route_asset is None:
                continue
            if child == prefix + "Delivery":
                check(child + " attachments", sorted(entry(p) for p in points(route_asset)), sorted(children))
            check(child + " district state", set().union(*(visible(model) for model in models(route_asset))), {"Worked"})
    for b in collections["BaseVariants"]:
        name = entry(b)
        era = text(field(b, "Tag_Era"), "m_ElementName")
        if ancient_only and era != ANCIENT:
            continue
        group = text(field(b, "Set_HeroBuildings"), "m_ElementName")
        rule = text(field(b, "SelectionRule"), "m_Value").strip()
        if not ancient_only and name.endswith(damaged.SUFFIX):
            # Damage overrides the Service variant. The matching saved layout
            # must be identical apart from the route, checked by sync above.
            road, _, runs = expected.get((era, sets.get(group), False), (None, None, False))
            check(name + " replaces an animated route", runs, True)
            check(name + " damage layout", name, f"{prefix}Classical_Base_{road}{damaged.SUFFIX}")
            check(name + " damage rule", rule, f"[CITYPROP:{interval}]")
            priority = field(b, "Priority")
            check(name + " damage priority", priority.findtext("m_nValue") if priority is not None else None, "2")
            stopped[road] += 1
            ast = asset(name)
            if ast is not None:
                check(name + " stopped route", [p for p in points(ast) if entry(p) == prefix + "Delivery"], [])
            lines.append(f"{era} / {group} / {producer} pillaged -> {name}")
            continue
        key = era, sets.get(group), bool(rule)
        seen[key] += 1
        if key not in expected:
            issues.append(f"{name} unrecognised selection {key}")
            continue
        road, size, delivery = expected[key]
        if rule and not service_rule_ok(rule, quarter, classifiers):
            issues.append(
                f"{name} check all three active Service classifiers in {rule}"
            )
        priority = field(b, "Priority")
        check(
            name + " priority",
            priority.findtext("m_nValue") if priority is not None else None,
            str(int(bool(rule))),
        )
        if not name.startswith(prefix):
            issues.append(f"{name} borrowed from another Quarter")
        ast = asset(name)
        if ast is None:
            continue
        geo = [text(m, "m_GeoName") for m in models(ast)]
        refs = [entry(p) for p in points(ast)]
        stores = [s for s in refs if "_Storage_" in s]
        routes = [s for s in refs if s.endswith("_Delivery") and s not in stores]
        flags = [s for s in refs if s.startswith("DIS_Ancient_flag_")]
        roads = [g for g in geo if g.endswith("_Road_Decals")]
        lines.append(
            f"{era} / {group} / {'3 active' if rule else 'fallback'} -> {name} | "
            f"{roads} | {stores} | {routes} | {flags}"
        )
        road_id = "Ancient_Base" if road == "Ancient" else "Classical_Base_" + road
        check(name + " roads", roads, ["CSC_ALL_" + road_id + "_Road_Decals"])
        issues.extend(centre_issues(name, ast, road))
        check(name + " storage", stores, [prefix + "Storage_" + size])
        check(name + " delivery", routes, [prefix + "Delivery"] if delivery else [])
        if quarter == "BAKERS" and size.startswith("L"):
            wear = [entry(p) for p in points(ast) if text(p).startswith("WindMillWear_")]
            check(name + " route wear", wear, ["CSC_ALL_Organic_Patch_S"] * (4 if delivery else 0))
        for child in stores + routes:
            asset(child)
        if quarter == APOTH and name.startswith(prefix):
            if name.endswith(("_Classical_Base_02", "_Classical_Base_03")):
                issues.extend(f"{name} {issue}" for issue in bench_bed_issues(ast))
            if delivery:
                turn = [p for p in points(ast) if text(p) == "TurnPine"]
                if (len(turn) != 1 or entry(turn[0]) != "Tree_C_Lg"
                        or math.dist(position(turn[0]), (-107, -222, 0)) > .1
                        or abs(float(turn[0].findtext("m_scale")) - .91) > .001):
                    issues.append(f"{name} check delivery bend against swept tree placement")
            fixed = prefix + "Herbalist_ClosedDoors"
            check(name + " fixed entrance count", geo.count(fixed), int(name.endswith("_Base_02")))
            for model in models(ast):
                if text(model, "m_GeoName") == fixed:
                    check(name + " door states", visible(model), {"Worked", "Unworked"})
            issues.extend(f"{name} {issue}" for issue in apothecaries_tree_issues(ast))
            if name.endswith(("_Ancient_Base_01", "_Ancient_Base_02", "_Classical_Base_01", "_Classical_Base_02")):
                issues.extend(f"{name} {issue}" for issue in platform_issues(ast))
            if era == ANCIENT:
                ancient[bool(key[1])] = ast
                issues.extend(f"{name} {issue}" for issue in ancient_yard_issues(ast))
            for p in points(ast):
                child = entry(p)
                if not child:
                    continue
                if child not in stores + routes:
                    check(
                        name + " " + text(p) + " culling",
                        text(field(p, "Cull Mode"), "m_Value"),
                        "OPTIONAL",
                    )
                if child.endswith(("PLNT_ANC_Bld_B", "PLNT_ANC_Bld_C")):
                    cottage = asset(child)
                    if cottage is not None:
                        issues.extend(
                            f"{name} {child} {issue}"
                            for issue in cottage_issues(cottage)
                        )
                elif child.startswith("CSC_"):
                    asset(child)
                elif pantry and not (pantry / "Assets" / (child + ".ast")).is_file():
                    issues.append(f"{name} unresolved native child {child}")
            if not key[1]:
                check(name + " icon flag", flags, ["DIS_Ancient_flag_CMP"])
                if not any(n.startswith("PROP_Scaffold") for n in refs) or not any(
                    n.startswith("PROP_Lumber") for n in refs
                ):
                    issues.append(f"{name} missing construction equipment or timber")
        if not key[1]:
            for part in (
                "CSC_ALL_District_Base_CON_Decals",
                "CSC_ALL_District_Base_CON+PIL",
            ):
                check(name + " " + part, geo.count(part), 1)
            check(name + " construction flags", len(flags), 1)
    if not ancient_only:
        check(producer + " damage variants", stopped, Counter(damaged.ROADS))
    for key in expected:
        if ancient_only and key[0] != ANCIENT:
            continue
        check(f"{key} base variants", seen[key], 1)

    if len(ancient) == 2:
        before, after = ancient[False], ancient[True]
        # Only the broad crown beside the well needs a local forest wrapper.
        for raw, name in FOREST_TREES.items():
            tree = asset(name)
            if tree is None:
                continue
            kind = raw.split("_")[1]
            check(name + " class", text(tree, "m_ClassName"), "TileBase")
            check(
                name + " native geometry",
                [text(m, "m_GeoName") for m in models(tree)],
                ["Trees_" + raw.removeprefix("Tree_")],
            )
            for model in models(tree):
                check(
                    name + " visibility",
                    visible(model),
                    {"Worked", "Unworked", "Construction"},
                )
                for group in model.findall("m_GroupStates/Element"):
                    check(
                        name + " material",
                        text(field(group, "Material"), "m_ObjectName"),
                        "Trees_" + kind,
                    )

        issues.extend(herbalist_opening_issues(before, after))
        # Compare actual stock placements. The larger loading deck brings
        # additional boards and fencing even when the goods haven't changed.
        stock_counts = {}
        for size in (("S",) if ancient_only else ("S", "M")):
            variant = prefix + "Storage_" + size
            obj = asset(variant)
            if obj is None:
                continue
            model = "CSC_Storage_" + size
            check(
                variant + " geometry",
                sorted(text(m, "m_GeoName") for m in models(obj)),
                [model, model + "_CON+PIL", model + "_PIL_Decals"],
            )
            deck = "CSC_ALL_Storage_" + size + "_Ext"
            check(
                variant + " loading deck",
                [text(field(p, "Cull Mode"), "m_Value") for p in points(obj)
                 if entry(p) == deck],
                ["PERMANENT"],
            )
            stock = [p for p in points(obj) if text(p).startswith("Stock_") and entry(p)]
            stock_counts[size] = len(stock)
            if not stock:
                issues.append(variant + " missing Stock_ placements")
            for p in stock:
                label = variant + " " + text(p)
                check(label + " anchor", text(p, "m_ModelInstanceName"), model)
                check(label + " cull", text(field(p, "Cull Mode"), "m_Value"), "OPTIONAL")
            for name in sorted({entry(p) for p in stock}):
                child = asset(name)
                if child is not None:
                    check(
                        name + " storage states",
                        sorted(set().union(*(visible(m) for m in models(child))) - {"Unworked"}),
                        ["Worked"],
                    )
        if stock_counts.keys() == {"S", "M"} and stock_counts["M"] <= stock_counts["S"]:
            issues.append(f"Storage_M needs more stock than Storage_S, found {stock_counts}")

        for variant in (prefix + "HerbBed", prefix + "DryingShade"):
            obj = asset(variant)
            if obj is not None:
                check(
                    variant + " visibility",
                    sorted(set().union(*(visible(m) for m in models(obj)))),
                    ["Worked"],
                )
    if quarter == APOTH and not ancient_only:
        variants = Counter()
        for effect in EFFECTS.values():
            classifier = prefix + "STAGE_" + effect + "_ACTIVE"
            if classifier not in classifiers:
                issues.append(f"Missing or mismatched city interval {classifier}")
        for row in collections["BuildingVariants"]:
            name = entry(row)
            hero = text(field(row, "Tag_HeroBuilding"), "m_ElementName").removeprefix(
                "BUILDING_" + prefix
            )
            rule = text(field(row, "SelectionRule"), "m_Value").strip()
            if rule and hero in EFFECTS:
                check(
                    name + " rule",
                    rule,
                    f"[CITYPROP:{prefix}STAGE_{EFFECTS[hero]}_ACTIVE]",
                )
            variants[hero, bool(rule)] += 1
            ast = asset(name)
            if ast is None:
                continue
            states = [
                f"{text(m, 'm_GeoName')}={sorted(visible(m))}" for m in models(ast)
            ]
            lines.append(f"{name} direct visibility | " + " | ".join(states))
            lines.extend(describe_materials(mod, ast))
        for hero in HEROES[quarter]:
            for active in (False, True):
                check(
                    f"{hero} active={active} hero variants", variants[hero, active], 1
                )
    if not ancient_only:
        import window_calibration

        rows = collections.get("BuildingVariants", [])
        contracts = profiles()
        for base, spec in contracts.items():
            if spec["quarter"] == quarter:
                issues.extend(window_calibration.audit(mod, pantry, base, spec))
                issues.extend(hero_pair_issues(mod, base, spec, asset, rows))
        for row in rows:
            name = entry(row)
            base = name.removesuffix("_2")
            if base not in LEGACY_HEROES and contracts.get(base, {}).get("quarter") != quarter:
                issues.append(f"{name} missing hero review profile")
    return lines, list(dict.fromkeys(issues))


def package_issues(mod, blp):
    """Cross-check cooked strings alongside the source checks, without loading the game."""
    data = blp.read_bytes()
    rows = xml(mod / "XLPs/CSC_Tilebases.xlp").findall("m_Entries/Element")
    for row in rows:
        ident = text(row, "m_EntryID")
        if ident.encode() not in data:
            yield f"Missing cooked entry {ident}"
    if any(
        token in data
        for token in (
            b"\x00Hex\x00",
            b"Hex.fgx",
            b"Hex_OB",
            b"DIS_SimpleHexOB",
            b"HexModelGeo",
        )
    ):
        yield "Reference hex name detected in cooked package"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--mod",
        type=Path,
        default=Path(__file__).resolve().parents[3] / "Civ Supply Chains",
    )
    parser.add_argument("--quarter", choices=HEROES, default=APOTH)
    parser.add_argument("--pantry", type=Path, help="SDK pantry containing Assets/")
    parser.add_argument("--blp", type=Path, help="Also check cooked CSC_Tilebases.blp")
    parser.add_argument(
        "--ancient-only",
        action="store_true",
        help="Check Ancient base assembly independently of later bases and separate hero rows",
    )
    parser.add_argument(
        "--strict", action="store_true", help="Fail on any reported finding"
    )
    args = parser.parse_args()
    lines, issues = audit(args.mod, args.quarter, args.pantry, args.ancient_only)
    if args.blp:
        issues.extend(package_issues(args.mod, args.blp))
    print(f"{args.quarter} | {args.mod}")
    print(*lines, sep="\n")
    print(f"{len(issues)} findings")
    for issue in issues:
        print("-", issue)
    return int(args.strict and bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
