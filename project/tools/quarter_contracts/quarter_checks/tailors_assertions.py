"""Executable Tailors phase assertions.

Each phase begins red. Replace its sentinel with contract-derived database,
modifier-graph, replacement, and localization assertions before implementing
that phase. The phase handoff validator cannot pass while the sentinel remains.
"""

from __future__ import annotations

from pathlib import Path
import hashlib
import json
import re
import sqlite3
from typing import Any


REQUIREMENTS_BY_PHASE = {
    "foundation": {
        "I.IDENTITY_AND_TYPES",
        "I.MATERIAL_CLASSES",
        "I.DISTRICT_DEFINITION",
        "I.DISTRICT_MATERIAL_ADJACENCY",
        "I.DISTRICT_CUSTOMER_ADJACENCIES",
        "I.DISTRICT_RIVER",
    },
    "materials_and_stage2": {
        "I.PUTTING_OUT_BASE",
        "I.MATERIAL_IMPROVEMENT_EXCHANGES",
        "I.STAGE2_DEFINITION",
        "I.STAGE2_BASE_INPUT",
        "I.STAGE2_CUSTOMER_AND_LOCAL",
        "I.DOCKMASTER",
    },
    "stage3": {
        "I.WHOLESALE_TRADE",
        "I.REGIONAL_MARKETS",
        "I.STAGE3_DEFINITION_LOCAL_SPECIALISTS",
        "I.STAGE3_POP_CUSTOMERS",
        "I.SACRISTAN",
        "I.STAGE3_TRADE",
    },
    "stage4": {
        "I.PUTTING_OUT_SPECIALTY",
        "I.GREAT_EXHIBITIONS",
        "I.STAGE4_DEFINITION_LOCAL_SPECIALISTS",
        "I.STAGE4_SPEC_INPUT",
        "I.STAGE4_POP_CUSTOMERS",
        "I.STAGE_MANAGER",
        "I.STAGE4_TRADE",
    },
    "compatibility": {"I.CITY_LIGHTS", "I.PRESERVED_RESOURCE_MODSUPPORT"},
    "localization_and_integration": {
        "I.LOCALIZATION_COMPLETE",
        "I.MODBUDDY_WIRING",
    },
}


IMPLEMENTED_ASSERTION_PHASES = {
    "foundation", "materials_and_stage2", "stage3", "stage4",
    "compatibility", "localization_and_integration",
}


def _runtime_database() -> Path:
    import os
    fixture = os.environ.get("CSC_GAMEPLAY_DATABASE")
    if fixture:
        return Path(fixture)
    return Path.home() / "AppData/Local/Firaxis Games/Sid Meier's Civilization VI/Cache/DebugGameplay.sqlite"


def _clean_quarter_rows(connection: sqlite3.Connection, quarter: str) -> None:
    connection.execute("PRAGMA foreign_keys = OFF")
    tables = connection.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    ).fetchall()
    for (table,) in tables:
        columns = connection.execute(f'PRAGMA table_info("{table}")').fetchall()
        text_columns = [row[1] for row in columns if str(row[2]).upper() in {"TEXT", ""}]
        # Definition rows are identified by their type, not translated text.
        # Market/Temple descriptions mention Tailors but remain vanilla objects
        # needed by the rebuilt transaction catalogue. Removing those objects
        # hid real integration errors before binding validation was introduced.
        definition_keys = {
            "Buildings": "BuildingType", "Districts": "DistrictType", "Types": "Type",
            "Resources": "ResourceType", "Improvements": "ImprovementType",
            "Units": "UnitType", "Technologies": "TechnologyType", "Civics": "CivicType",
            "Policies": "PolicyType",
        }
        if table in definition_keys:
            text_columns = [definition_keys[table]]
        if not text_columns:
            continue
        predicate = " OR ".join(f'"{column}" LIKE ?' for column in text_columns)
        try:
            connection.execute(f'DELETE FROM "{table}" WHERE {predicate}', [f"%{quarter}%"] * len(text_columns))
        except sqlite3.DatabaseError:
            # Read-only/virtual helper tables are irrelevant to gameplay rows.
            continue


def _load_phase_database(root: Path) -> tuple[sqlite3.Connection | None, list[str]]:
    source = _runtime_database()
    if not source.is_file():
        return None, [f"offline gameplay cache is missing: {source}"]
    source_connection = sqlite3.connect(f"file:{source.as_posix()}?mode=ro", uri=True)
    connection = sqlite3.connect(":memory:")
    source_connection.backup(connection)
    source_connection.close()
    connection.create_function(
        "Make_Hash",
        -1,
        lambda *values: int.from_bytes(
            hashlib.sha256("|".join(str(value) for value in values).encode("utf-8")).digest()[:7],
            "big",
        ),
    )
    _clean_quarter_rows(connection, "TAILORS")
    # This fixture replays the shared transaction compiler before ModSupport.
    # It regenerates every material tag, including Apothecaries. A snapshot
    # taken after Oceans also has the later nested-set argument on that ID.
    # Remove just that replacement in the copy so the tag has one argument.
    connection.execute("""
        DELETE FROM RequirementArguments
        WHERE RequirementId='REQ_CSC_APOTHECARIES_PLOT_HAS_MATERIAL_BASE'
          AND Name='RequirementSetId' AND Value='REQSET_CSC_APOTHECARIES_BASE_OR_KELP'
    """)
    helper_columns = {
        row[1] for row in connection.execute('PRAGMA table_info("CSC_AbilityAttachModifiers")')
    }
    if helper_columns and "NotificationQuarter" not in helper_columns:
        # Runtime caches created by an earlier build are only an offline fixture.
        # Bring the in-memory copy up to the current shared-helper schema before
        # loading the Tailors SQL; the source cache is never modified.
        connection.execute(
            "ALTER TABLE CSC_AbilityAttachModifiers ADD COLUMN NotificationQuarter TEXT"
        )
    scripts = [
        "Civ Supply Chains/Lua_UI/Adjacencies/CSC_AdjacencySchema.sql",
        "Civ Supply Chains/Lua_UI/Adjacencies/CSC_AdjacencySources.sql",
        "Civ Supply Chains/Data/CSC_Q_ALL_Schema.sql",
        "Civ Supply Chains/Data/CSC_Q_ALL_Common.sql",
        "Civ Supply Chains/Data/CSC_Q_TAILORS.sql",
        "Civ Supply Chains/Data/CSC_Q_TAILORS_GOLD.sql",
        "Civ Supply Chains/Data/CSC_Q_TAILORS_MC_MODE.sql",
        "Civ Supply Chains/Data/CSC_Q_TAILORS_MC_MODE_GOLD.sql",
        "Civ Supply Chains/Data/CSC_Q_ALL_TransactionProcessor.sql",
        "Civ Supply Chains/Data/CSC_Q_ALL_TradeRouteReader.sql",
        "Civ Supply Chains/Lua_UI/Adjacencies/CSC_AdjacencyProcessor.sql",
        "Civ Supply Chains/Lua_UI/Notifications_Suk_MCUIS/CSC_UI_DB_Dynamic.sql",
        "Civ Supply Chains/ModSupport/ModSupport_SUIA.sql",
    ]
    try:
        for relative in scripts:
            connection.executescript((root / relative).read_text(encoding="utf-8-sig"))
    except (OSError, sqlite3.DatabaseError) as failure:
        connection.close()
        return None, [f"offline database integration failed: {failure}"]
    return connection, []


def _scalar(connection: sqlite3.Connection, sql: str, values: tuple[Any, ...] = ()) -> Any:
    row = connection.execute(sql, values).fetchone()
    return None if row is None else row[0]


def _expect(failures: list[str], actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        failures.append(f"{label}: expected {expected!r}, found {actual!r}")


def _validate_tailors_icon_bindings(
    root: Path, bindings: tuple[tuple[str, int], ...]
) -> list[str]:
    failures: list[str] = []
    icon_source = (
        root / "Civ Supply Chains/Icons/CSC_TAILORS_ICONS.sql"
    ).read_text(encoding="utf-8")
    for icon, index in bindings:
        exact_row = (
            r"\(\s*" + re.escape(f"'{icon}'")
            + r"\s*,\s*'ICON_ATLAS_CSC_TAILORS'\s*,\s*"
            + str(index)
            + r"\s*\)"
        )
        if not re.search(exact_row, icon_source):
            failures.append(f"Tailors icon binding missing: {icon} index {index}")
    return failures


def _validate_dockmaster_mcuis_signs(source: str) -> list[str]:
    failures: list[str] = []
    expected_supply_chain = (
        "Supply Chain: {3_TotalStackCount} supplied "
        "{3_TotalStackCount : plural 1?Textile Workshop; other?Textile Workshops;} "
        "[ICON_ARROW] adjacent Lighthouse."
    )
    dockmaster_state_keys = (
        "LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION",
        "LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION_NEW",
        "LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION_INCREASED",
        "LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION_DECREASED",
        "LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION_REMOVED",
    )
    for key in dockmaster_state_keys:
        match = re.search(rf"## {key}\n(.*?)(?=\n## |\Z)", source, flags=re.DOTALL)
        if match is None:
            failures.append(f"Dockmaster MCUIS localization missing {key}")
        else:
            fragment = match.group(1).strip()
            if (
                key == "LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION"
                and expected_supply_chain not in fragment
            ):
                failures.append(
                    "Dockmaster MCUIS Preview must display and pluralize the contributing Textile Workshop count"
                )
            if re.search(r"(?:[+-]\s*\{1_|\b(?:less|lost|fewer)\s+\{[12]_)", fragment):
                failures.append(
                    f"{key}: MCUIS dynamically signs amounts; do not add a literal sign or directional qualifier"
                )
            if key != "LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION" and fragment.endswith(
                (".", "!", "?")
            ):
                failures.append(
                    f"{key}: notification state fragments omit terminal punctuation because the shared summary appends it"
                )
    return failures


def _material_design_expectations(root: Path) -> tuple[list[dict[str, Any]], list[str]]:
    """Read intended resources/roles from design, and engine bindings separately."""
    import yaml

    expected: list[dict[str, Any]] = []
    failures: list[str] = []
    for folder in sorted((root / "project/specs").iterdir()):
        design_path = folder / "design.yaml"
        scoped = folder / "materials.yaml"
        if not design_path.exists() and not scoped.exists():
            continue
        design = yaml.safe_load((design_path if design_path.exists() else scoped).read_text())
        if not design_path.exists():
            canonical = root / design["canonical_source"]
            from quarter_checks.source import design_digest
            if design_digest(canonical, materials_only=True) != design["canonical_source_sha256"]:
                failures.append(f"{scoped}: canonical material declaration requires reconciliation")
            profile = yaml.safe_load((folder / "material-validation.yaml").read_text())
            implementation = None
        else:
            control = yaml.safe_load((folder / "control.yaml").read_text())
            if control["phase_gates"]["foundation"]["status"] not in {"approved", "implementing", "ready_for_review", "accepted"}:
                continue
            implementation = yaml.safe_load((folder / "implementation.yaml").read_text())
            profile = None
        quarter = design["identity"]["abbreviation"]
        for role, categories in design["materials"].items():
            code = {"base": "BASE", "specialty": "SPEC"}[role]
            for category, resources in categories.items():
                for resource in resources:
                    tag = f"CLASS_CSC_{quarter}_{code}"
                    if implementation is not None:
                        if category == "optional" or resource.get("separate_input"):
                            bindings = [item for item in implementation.get("preserved_inputs", []) if item.get("resource") == resource["resource"] and item.get("class") == tag]
                            if len(bindings) != 1:
                                failures.append(f"{design_path}: {resource['resource']} requires exactly one implementation binding")
                                continue
                            binding = bindings[0]
                        else:
                            binding = {"file": implementation["planned_outputs"]["core"], "criteria": []}
                    else:
                        binding = profile["optional"][resource["mod"]] if category == "optional" else profile["animal"] if resource.get("animal_resource") else profile["csc"] if category == "csc" else profile["core"]
                    expected.append({"resource": resource["resource"], "tag": tag, "quarter": quarter, "role": code, "file": binding["file"], "criteria": frozenset(binding.get("criteria", []))})
    if not expected:
        failures.append("No active design-contract material declarations found")
    return expected, failures


def _validate_mapped_resource_pedia(root: Path) -> list[str]:
    """Validate gameplay and reciprocal Pedia against design-contract mappings."""
    expected, failures = _material_design_expectations(root)
    quarters = {item["quarter"] for item in expected}
    manifest = json.loads((root / "project/modbuddy/CivSupplyChains.actions.json").read_text())
    actions = manifest["blocks"]["inGameActions"]
    mod_root = root / "Civ Supply Chains"
    mapping_actions = []
    resource_ids: set[str] = {item["resource"] for item in expected}
    for action in actions:
        if action.get("type") != "UpdateDatabase":
            continue
        statements = []
        for relative in action.get("files", []):
            path = mod_root / relative
            if path.suffix.lower() != ".sql":
                continue
            text = path.read_text(encoding="utf-8-sig")
            text = re.sub(r"/\*.*?\*/|--[^\n]*", "", text, flags=re.S)
            for statement in text.split(";"):
                if re.match(r"\s*INSERT\s+(?:OR\s+\w+\s+)?INTO\s+TypeTags\b", statement, re.I) and re.search(r"CLASS_CSC_\w+_(?:BASE|SPEC)", statement):
                    statements.append(statement + ";")
                    resource_ids.update(re.findall(r"'((?:RESOURCE_)\w+)'", statement))
        if statements:
            mapping_actions.append((action, statements))
    scenarios = {item["criteria"] for item in expected} | {frozenset()}
    # Resourceful 2 and Sukritact both supply Gold. Test the combination in
    # manifest order as well as each pack alone, including the animal setting.
    gold_tags = {item["tag"] for item in expected if item["resource"] == "RESOURCE_GOLD2"} & {
        item["tag"] for item in expected if item["resource"] == "RESOURCE_GOLD"}
    both_gold = frozenset({"ModSupport_R2", "ModSupport_SR"})
    if gold_tags:
        scenarios.update((both_gold, both_gold | {"CSC_A_RESOURCES"}))
    # Observe additional conditions to detect undeclared optional mappings too.
    for action, statements in mapping_actions:
        if any(f"CLASS_CSC_{quarter}_{role}" in statement
               for quarter in quarters for role in ("BASE", "SPEC")
               for statement in statements):
            scenarios.add(frozenset(action.get("criteria", [])))
    for item in expected:
        matching = [action for action, _ in mapping_actions if item["file"].removeprefix("Civ Supply Chains/") in action.get("files", [])]
        if len(matching) != 1 or frozenset(matching[0].get("criteria", [])) != item["criteria"]:
            failures.append(f"{item['resource']} -> {item['tag']}: gameplay file/action criteria differ from implementation binding")
    for enabled in sorted(scenarios, key=lambda value: tuple(sorted(value))):
        connection = sqlite3.connect(":memory:")
        try:
            connection.executescript("CREATE TABLE Features(FeatureType TEXT PRIMARY KEY); CREATE TABLE Resources(ResourceType TEXT PRIMARY KEY); CREATE TABLE TypeTags(Type TEXT, Tag TEXT, UNIQUE(Type,Tag)); CREATE TABLE LocalizedText(Language TEXT, Tag TEXT, Text TEXT, PRIMARY KEY(Language,Tag));")
            connection.executemany("INSERT INTO Resources VALUES(?)", ((resource,) for resource in sorted(resource_ids)))
            connection.executemany("INSERT INTO Features VALUES(?)", ((item,) for item in sorted(resource_ids) if item.startswith("FEATURE_")))
            for action, statements in mapping_actions:
                if set(action.get("criteria", [])).issubset(enabled):
                    for statement in statements:
                        connection.executescript(statement)
            for action in sorted(actions, key=lambda item: int(item.get("properties", {}).get("LoadOrder", 0))):
                if action.get("type") != "UpdateText" or not set(action.get("criteria", [])).issubset(enabled):
                    continue
                for relative in action.get("files", []):
                    path = mod_root / relative
                    if path.suffix.lower() != ".sql":
                        continue
                    text = path.read_text(encoding="utf-8-sig")
                    if "CHAPTER_CSCQUAR" in text or re.search(r"CHAPTER_CSC(?:BASE|SPEC)", text):
                        connection.executescript(text)
            scenario = ", ".join(sorted(enabled)) or "core"
            actual = {(resource, tag) for resource, tag in connection.execute("SELECT DISTINCT Type, Tag FROM TypeTags") if any(tag == f"CLASS_CSC_{quarter}_{role}" for quarter in quarters for role in ("BASE", "SPEC"))}
            intended = {(item["resource"], item["tag"]) for item in expected if item["criteria"].issubset(enabled)}
            for resource, tag in sorted(actual - intended):
                failures.append(f"[{scenario}] {resource} -> {tag}: unexpected gameplay material mapping")
            # Late gameplay cleanup deletes the R2 resource but leaves its
            # TypeTags. A surviving tag alone must not create a Pedia entry.
            for tag in sorted(gold_tags):
                quarter, role = re.fullmatch(r"CLASS_CSC_(\w+)_(BASE|SPEC)", tag).groups()
                chapter = f"LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_{quarter}_QUARTER_CHAPTER_CSC{role}_PARA_1"
                body = _scalar(connection, "SELECT Text FROM LocalizedText WHERE Language='en_US' AND Tag=?", (chapter,)) or ""
                icons = re.findall(r"\[ICON_(RESOURCE_GOLD2?)\]", body)
                wanted = (["RESOURCE_GOLD"] if "ModSupport_SR" in enabled else
                          ["RESOURCE_GOLD2"] if "ModSupport_R2" in enabled else [])
                if icons != wanted:
                    failures.append(f"[{scenario}] {quarter}: expected Gold icons {wanted}, got {icons}")
            for resource, tag in sorted(intended):
                if (resource, tag) not in actual:
                    failures.append(f"[{scenario}] {resource} -> {tag}: design-required gameplay mapping is missing")
                if resource == "RESOURCE_GOLD2" and tag in gold_tags and both_gold.issubset(enabled):
                    continue
                match = re.fullmatch(r"CLASS_CSC_(\w+)_(BASE|SPEC)", tag)
                if not match:
                    continue
                quarter, role = match.groups()
                label = "[ICON_CSC_BASE] Base Materials:" if role == "BASE" else "[ICON_CSC_SPEC] Specialty Materials:"
                pages = "FEATURES" if resource.startswith("FEATURE_") else "RESOURCES"
                prefix = f"LOC_PEDIA_{pages}_PAGE_{resource}_CHAPTER_CSCQUAR"
                title = _scalar(connection, "SELECT Text FROM LocalizedText WHERE Language='en_US' AND Tag=?", (prefix + "_TITLE",))
                reverse = _scalar(connection, "SELECT Text FROM LocalizedText WHERE Language='en_US' AND Tag=?", (prefix + "_PARA_1",)) or ""
                group = re.search(re.escape(label) + r"\[NEWLINE\]\[NEWLINE\](.*?)(?=\[ICON_CSC_(?:BASE|SPEC)\]\s+(?:Base|Specialty) Materials:|$)", reverse)
                bullet = f"[ICON_BULLET] [ICON_{quarter}]"
                if title != "Supply Chains" or reverse.count(label) != 1 or not group or group.group(1).count(bullet) != 1:
                    failures.append(f"[{scenario}] {resource} -> {tag}: reciprocal pedia chapter missing, duplicated, or wrong material role")
                quarter_tag = f"LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_{quarter}_QUARTER_CHAPTER_CSC{role}_PARA_1"
                quarter_text = _scalar(connection, "SELECT Text FROM LocalizedText WHERE Language='en_US' AND Tag=?", (quarter_tag,)) or ""
                if quarter_text.count(f"[ICON_{resource}]") != 1:
                    failures.append(f"[{scenario}] {resource} -> {tag}: Quarter material list entry missing or duplicated")
                elif not any(re.fullmatch(rf"\[ICON_BULLET\]\s*\[ICON_{resource}\] +\S.*", line.strip())
                             for line in quarter_text.split("[NEWLINE]")):
                    failures.append(f"[{scenario}] {resource} -> {tag}: expected one Civilopedia bullet before the material icon")
        except (OSError, sqlite3.DatabaseError) as error:
            failures.append(f"mapped resource pedia validation failed: {error}")
        finally:
            connection.close()
    return failures


def _validate_resource_pedia_contract(root: Path) -> list[str]:
    failures: list[str] = []
    optional_bindings = (
        ("RESOURCE_AOM_HEMP", "CLASS_CSC_TAILORS_BASE", "Hemp", "[ICON_CSC_BASE] Base Materials:",
         "Civ Supply Chains/ModSupport/ModSupport_CH.sql",
         "project/localization/ModSupport_CH_TAILORS_TEXT.md",
         "Civ Supply Chains/ModSupport/ModSupport_CH_TAILORS_TEXT.sql",
         "ModSupport_CH_Tailors_Text", ["ModSupport_CH"]),
        ("RESOURCE_LEU_P0K_LLAMAS", "CLASS_CSC_TAILORS_BASE", "Llamas", "[ICON_CSC_BASE] Base Materials:",
         "Civ Supply Chains/ModSupport/ModSupport_LAR_A.sql",
         "project/localization/ModSupport_LAR_A_TAILORS_TEXT.md",
         "Civ Supply Chains/ModSupport/ModSupport_LAR_A_TAILORS_TEXT.sql",
         "ModSupport_LAR_A_Tailors_Text", ["CSC_A_RESOURCES", "ModSupport_LAR"]),
        ("RESOURCE_BAMBOO", "CLASS_CSC_TAILORS_BASE", "Bamboo", "[ICON_CSC_BASE] Base Materials:",
         "Civ Supply Chains/ModSupport/ModSupport_R2.sql",
         "project/localization/ModSupport_R2_TEXT.md",
         "Civ Supply Chains/ModSupport/ModSupport_R2_TEXT.sql",
         "ModSupport_R2_Text", ["ModSupport_R2"]),
        ("RESOURCE_GOLD2", "CLASS_CSC_TAILORS_SPEC", "Gold", "[ICON_CSC_SPEC] Specialty Materials:",
         "Civ Supply Chains/ModSupport/ModSupport_R2.sql",
         "project/localization/ModSupport_R2_TEXT.md",
         "Civ Supply Chains/ModSupport/ModSupport_R2_TEXT.sql",
         "ModSupport_R2_Text", ["ModSupport_R2"]),
        ("RESOURCE_CASHMERE", "CLASS_CSC_TAILORS_SPEC", "Cashmere", "[ICON_CSC_SPEC] Specialty Materials:",
         "Civ Supply Chains/ModSupport/ModSupport_R2_A.sql",
         "project/localization/ModSupport_R2_A_TAILORS_TEXT.md",
         "Civ Supply Chains/ModSupport/ModSupport_R2_A_TAILORS_TEXT.sql",
         "ModSupport_R2_A_Tailors_Text", ["CSC_A_RESOURCES", "ModSupport_R2"]),
        ("RESOURCE_GOLD", "CLASS_CSC_TAILORS_SPEC", "Gold", "[ICON_CSC_SPEC] Specialty Materials:",
         "Civ Supply Chains/ModSupport/ModSupport_SR.sql",
         "project/localization/ModSupport_SR_TAILORS_TEXT.md",
         "Civ Supply Chains/ModSupport/ModSupport_SR_TAILORS_TEXT.sql",
         "ModSupport_SR_Tailors_Text", ["ModSupport_SR"]),
    )
    manifest_path = root / "project/modbuddy/CivSupplyChains.actions.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    actions = {action["id"]: action for action in manifest["blocks"]["inGameActions"]}
    project_text = (root / "Civ Supply Chains/CivSupplyChains.civ6proj").read_text(encoding="utf-8-sig")

    localization_paths = {
        "project/localization/CSC_BAKERS_TEXT.md",
        "project/localization/CSC_TAILORS_TEXT.md",
        "Civ Supply Chains/Text/CSC_BAKERS_TEXT.sql",
        "Civ Supply Chains/Text/CSC_TAILORS_TEXT.sql",
    }
    localization_paths.update(binding[5] for binding in optional_bindings)
    localization_paths.update(binding[6] for binding in optional_bindings)
    localization_paths.update(
        path.relative_to(root).as_posix()
        for path in (root / "project/localization").glob("*.md")
    )
    localization_paths.update(
        path.relative_to(root).as_posix()
        for folder in (root / "Civ Supply Chains/Text", root / "Civ Supply Chains/ModSupport")
        for path in folder.glob("*.sql")
    )
    for relative in sorted(localization_paths):
        text = (root / relative).read_text(encoding="utf-8-sig")
        if "Base material:" in text or "Specialty material:" in text:
            failures.append(f"{relative}: singular resource-role line would create duplicate pedia lists")
        if re.search(r"(?:Base|Specialty) Materials:\[NEWLINE\]\[ICON_BULLET\]", text):
            failures.append(f"{relative}: resource role label must leave one open line before its first bullet")

    for relative in (
        "project/localization/CSC_BAKERS_TEXT.md",
        "project/localization/CSC_TAILORS_TEXT.md",
    ):
        text = (root / relative).read_text(encoding="utf-8-sig")
        titles = re.findall(
            r"## LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_(?:BAKERS|TAILORS)_QUARTER_CHAPTER_(?:CSCBASE|CSCSPEC|CSCGOODS|CSCSALES)_TITLE\n([^\n]+)",
            text,
        )
        expected_titles = [
            "Base Materials", "Specialty Materials",
            "Goods Providers", "Sales Districts",
        ]
        if titles != expected_titles:
            failures.append(f"{relative}: four Quarter pedia section headers must use plain titles without texticons")

    tailors_source = (root / "project/localization/CSC_TAILORS_TEXT.md").read_text(encoding="utf-8-sig")
    sales_prose = (
        "Bales of cloth move naturally through the Harbor",
        "The Commercial Hub brings staple provisions and finished cloth into the same busy exchange",
        "Vestments, hangings and ceremonial cloth",
        "Costumes, drapery and fashionable display",
        "+1 [ICON_Food] Food from each adjacent Bakers'' Quarter, and +1 [ICON_Gold] Gold in return.",
        "+1 [ICON_Culture] Culture from each adjacent Tailors'' Quarter, and +1 [ICON_Gold] Gold in return.",
        "INSERT OR REPLACE INTO LocalizedText (Language, Tag, Text)",
        "LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_COMMERCIAL_HUB_CHAPTER_CSCHAIN_PARA_1",
    )
    for exact in sales_prose:
        if exact not in tailors_source:
            failures.append(f"Tailors sales-district pedia prose/composition missing: {exact}")

    for resource, resource_class, display_name, group_label, mapping_file, source_file, generated_file, action_id, criteria in optional_bindings:
        mapping = (root / mapping_file).read_text(encoding="utf-8-sig")
        if resource not in mapping or resource_class not in mapping:
            failures.append(f"{mapping_file}: missing {resource} -> {resource_class} gameplay mapping")
        reverse_tag = f"LOC_PEDIA_RESOURCES_PAGE_{resource}_CHAPTER_CSCQUAR_PARA_1"
        quarter_entry = f"[ICON_{resource}] {display_name}"
        for relative in (source_file, generated_file):
            text = (root / relative).read_text(encoding="utf-8-sig")
            reciprocal_present = (
                f"{group_label}[NEWLINE][NEWLINE][ICON_BULLET] [ICON_TAILORS] Tailors' Quarter" in text
                or f"{group_label}[NEWLINE][NEWLINE][ICON_BULLET] [ICON_TAILORS] Tailors'' Quarter" in text
            )
            if reverse_tag not in text or quarter_entry not in text or not reciprocal_present:
                failures.append(f"{relative}: incomplete Quarter-side/reciprocal pedia pair for {resource}")
        action = actions.get(action_id)
        expected_file = generated_file.removeprefix("Civ Supply Chains/")
        if action is None:
            failures.append(f"action manifest missing {action_id}")
        else:
            if action.get("type") != "UpdateText" or action.get("files") != [expected_file]:
                failures.append(f"{action_id}: must be an UpdateText action for {expected_file}")
            if action.get("criteria", []) != criteria:
                failures.append(f"{action_id}: criteria must exactly match {criteria}")
        gameplay_action_id = Path(mapping_file).stem
        gameplay_action = actions.get(gameplay_action_id)
        expected_gameplay_file = mapping_file.removeprefix("Civ Supply Chains/")
        if gameplay_action is None:
            failures.append(f"action manifest missing {gameplay_action_id}")
        else:
            if (
                gameplay_action.get("type") != "UpdateDatabase"
                or gameplay_action.get("files") != [expected_gameplay_file]
            ):
                failures.append(
                    f"{gameplay_action_id}: must be an UpdateDatabase action for {expected_gameplay_file}"
                )
            if gameplay_action.get("criteria", []) != criteria:
                failures.append(
                    f"{gameplay_action_id}: gameplay criteria must exactly match text criteria {criteria}"
                )
        content_path = expected_file.replace("/", "\\")
        if f'Content Include="{content_path}"' not in project_text:
            failures.append(f".civ6proj Content missing {content_path}")

    combined_text_file = "Civ Supply Chains/ModSupport/ModSupport_R2_SR_TEXT.sql"
    combined_action = actions.get("ModSupport_R2_SR_Text", {})
    if (
        combined_action.get("type") != "UpdateText"
        or combined_action.get("files") != ["ModSupport/ModSupport_R2_SR_TEXT.sql"]
        or combined_action.get("criteria") != ["ModSupport_R2", "ModSupport_SR"]
        or int(combined_action.get("properties", {}).get("LoadOrder", 0)) <= 103
    ):
        failures.append("combined R2/SR Gold pedia correction must load after both resource text actions")
    if 'Content Include="ModSupport\\ModSupport_R2_SR_TEXT.sql"' not in project_text:
        failures.append(".civ6proj Content missing combined R2/SR Gold pedia correction")

    connection = sqlite3.connect(":memory:")
    try:
        connection.execute("CREATE TABLE LocalizedText (Language TEXT, Tag TEXT PRIMARY KEY, Text TEXT)")
        for relative in (
            "Civ Supply Chains/Text/CSC_BAKERS_TEXT.sql",
            "Civ Supply Chains/Text/CSC_TAILORS_TEXT.sql",
            "Civ Supply Chains/ModSupport/ModSupport_CH_TAILORS_TEXT.sql",
            "Civ Supply Chains/ModSupport/ModSupport_LAR_A_TAILORS_TEXT.sql",
            "Civ Supply Chains/ModSupport/ModSupport_R2_TEXT.sql",
            "Civ Supply Chains/ModSupport/ModSupport_R2_A_TAILORS_TEXT.sql",
            "Civ Supply Chains/ModSupport/ModSupport_SR_TAILORS_TEXT.sql",
        ):
            connection.executescript((root / relative).read_text(encoding="utf-8-sig"))
        failures.extend(_validate_mapped_resource_pedia(root))
        flax = _scalar(
            connection,
            "SELECT Text FROM LocalizedText WHERE Tag='LOC_PEDIA_RESOURCES_PAGE_RESOURCE_CSC_FLAX_CHAPTER_CSCQUAR_PARA_1'",
        )
        expected_flax = (
            "[ICON_CSC_BASE] Base Materials:[NEWLINE][NEWLINE][ICON_BULLET] [ICON_BAKERS] Bakers' Quarter"
            "[NEWLINE][ICON_BULLET] [ICON_TAILORS] Tailors' Quarter"
        )
        _expect(failures, flax, expected_flax, "Flax composed Base Materials pedia list")
        base_list = _scalar(
            connection,
            "SELECT Text FROM LocalizedText WHERE Tag='LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_CSCBASE_PARA_1'",
        ) or ""
        spec_list = _scalar(
            connection,
            "SELECT Text FROM LocalizedText WHERE Tag='LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_CSCSPEC_PARA_1'",
        ) or ""
        for resource, _, display_name, group_label, *_ in optional_bindings:
            material_list = base_list if group_label == "[ICON_CSC_BASE] Base Materials:" else spec_list
            entry = f"[ICON_{resource}] {display_name}"
            if material_list.count(entry) != 1:
                failures.append(f"Tailors {group_label[:-1]} list must contain {entry} exactly once")
            reverse = _scalar(
                connection,
                f"SELECT Text FROM LocalizedText WHERE Tag='LOC_PEDIA_RESOURCES_PAGE_{resource}_CHAPTER_CSCQUAR_PARA_1'",
            ) or ""
            if reverse.count(group_label) != 1 or reverse.count("[ICON_TAILORS] Tailors' Quarter") != 1:
                failures.append(f"{resource} reciprocal pedia list is absent, duplicated, or mis-grouped")
            if f"{group_label}[NEWLINE][NEWLINE][ICON_BULLET]" not in reverse:
                failures.append(f"{resource} reciprocal pedia list must leave one open line after {group_label}")
        connection.executescript((root / combined_text_file).read_text(encoding="utf-8-sig"))
        combined_spec_list = _scalar(
            connection,
            "SELECT Text FROM LocalizedText WHERE Tag='LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_CSCSPEC_PARA_1'",
        ) or ""
        if "[ICON_RESOURCE_GOLD2] Gold" in combined_spec_list or combined_spec_list.count("[ICON_RESOURCE_GOLD] Gold") != 1:
            failures.append("Tailors Pedia must list only Sukritact's Gold when both resource mods are active")
    except (OSError, sqlite3.DatabaseError) as failure:
        failures.append(f"resource pedia localization composition failed: {failure}")
    finally:
        connection.close()
    return failures


def _validate_city_lights_contract(
    root: Path, gameplay_connection: sqlite3.Connection | None = None
) -> list[str]:
    failures: list[str] = []
    rural = (
        "DISTRICT_RURALCOMMUNITYA",
        "DISTRICT_COREX_FRONTIER_TOWN",
        "DISTRICT_RURALCOMMUNITYB",
        "DISTRICT_COREX_TROYU",
        "DISTRICT_COREX_TSIKHE",
        "DISTRICT_RURALCOMMUNITYC",
        "DISTRICT_COREX_GYOSON",
    )
    urban = (
        "DISTRICT_COREEXPANSIONA",
        "DISTRICT_COREX_XIAN",
        "DISTRICT_COREX_UPAPITHA",
        "DISTRICT_COREX_VENICE_01",
        "DISTRICT_COREEXPANSIONB",
        "DISTRICT_COREX_VENICE_02",
        "DISTRICT_COREX_FUERTE",
        "DISTRICT_COREEXPANSIONC",
        "DISTRICT_COREX_ELYSEE",
    )
    gameplay_path = root / "Civ Supply Chains/ModSupport/ModSupport_CL.sql"
    source_path = root / "project/localization/ModSupport_CL_TEXT.md"
    generated_path = root / "Civ Supply Chains/ModSupport/ModSupport_CL_TEXT.sql"
    gameplay = gameplay_path.read_text(encoding="utf-8-sig")
    source = source_path.read_text(encoding="utf-8-sig")
    generated = generated_path.read_text(encoding="utf-8-sig")

    for district in rural:
        for tag in ("CLASS_CSC_TAILORS_GOODS_PROVIDER", "CLASS_CSC_TAILORS_SALES_CULTURE"):
            if not re.search(rf"'{district}'\s*,\s*'{tag}'", gameplay):
                failures.append(f"City Lights gameplay missing {district} -> {tag}")
    for district in urban:
        for tag in ("CLASS_CSC_TAILORS_SALES", "CLASS_CSC_TAILORS_SALES_CULTURE"):
            if not re.search(rf"'{district}'\s*,\s*'{tag}'", gameplay):
                failures.append(f"City Lights gameplay missing {district} -> {tag}")

    processor = (
        root / "Civ Supply Chains/Lua_UI/Adjacencies/CSC_AdjacencyProcessor.sql"
    ).read_text(encoding="utf-8-sig")
    if not re.search(
        r"'CLASS_CSC_TAILORS_GOODS_PROVIDER'\s*,\s*'LOC_CLASS_CSC_GOODS_PROVIDER_NAME'\s*,\s*'CSC_Goods'",
        processor,
    ):
        failures.append(
            "Tailors goods-provider adjacency class lacks the Bakers-pattern readable CSC_AdjacencyObjects tooltip registration"
        )

    reciprocal_description_lines = (
        "[NEWLINE][NEWLINE]Yield bonus from Quarters, and +1 [ICON_Production] Production in return.",
        "[NEWLINE][NEWLINE]Yield bonus from Quarters, and +1 [ICON_Gold] Gold in return.",
    )
    tailors_quarter_lines = (
        "+1 [ICON_Production] Production from each adjacent [ICON_CSC_GOODS] Rural Community, and +1 [ICON_Culture] Culture in return.",
        "+1 [ICON_Gold] Gold from each adjacent [ICON_CSC_SALES] Urban Borough, and +1 [ICON_Culture] Culture in return.",
    )
    bakers_quarter_lines = (
        "+1 [ICON_Production] Production from each adjacent [ICON_CSC_GOODS] Rural Community, and +1 [ICON_Food] Food in return.",
        "+1 [ICON_Gold] Gold from each adjacent [ICON_CSC_SALES] Urban Borough, and +1 [ICON_Food] Food in return.",
    )
    invalid_city_lights_description_keys = (
        "LOC_DISTRICT_COREEXPANSIONA_VENICE_DESCRIPTION",
        "LOC_DISTRICT_COREX_VENICE_02_DESCRIPTION",
    )
    for relative, text in ((source_path, source), (generated_path, generated)):
        for exact in reciprocal_description_lines + tailors_quarter_lines + bakers_quarter_lines:
            if exact not in text:
                failures.append(f"{relative}: missing exact City Lights reciprocal text {exact}")
        for exact in (
            "Rural Communities supply nearby Quarters with raw goods and a dependable workforce",
            "Urban Boroughs gather households, shops and passing customers into dense markets",
            "LOC_PEDIA_DISTRICTS_PAGE_' || DistrictType || '_CHAPTER_CSCHAIN_TITLE",
            "LOC_PEDIA_DISTRICTS_PAGE_' || DistrictType || '_CHAPTER_CSCHAIN_PARA_1",
        ):
            if exact not in text:
                failures.append(f"{relative}: incomplete integrated City Lights pedia content: {exact}")
        for invalid_key in invalid_city_lights_description_keys:
            if invalid_key in text:
                failures.append(f"{relative}: targets nonexistent City Lights description key {invalid_key}")

    manifest = json.loads(
        (root / "project/modbuddy/CivSupplyChains.actions.json").read_text(encoding="utf-8")
    )
    actions = {action["id"]: action for action in manifest["blocks"]["inGameActions"]}
    expected_actions = {
        "ModSupport_CL": ("UpdateDatabase", ["ModSupport/ModSupport_CL.sql"], ["ModSupport_CL"]),
        "ModSupport_CL_TEXT": ("UpdateText", ["ModSupport/ModSupport_CL_TEXT.sql"], ["ModSupport_CL"]),
    }
    for action_id, (action_type, files, criteria) in expected_actions.items():
        action = actions.get(action_id, {})
        if (
            action.get("type") != action_type
            or action.get("files") != files
            or action.get("criteria", []) != criteria
        ):
            failures.append(f"{action_id}: City Lights action type, file, or criteria drift")

    if gameplay_connection is not None:
        try:
            gameplay_connection.execute(
                "DELETE FROM ImprovementModifiers WHERE ImprovementType='IMP_CL_TRADING_POST' AND ModifierId='MOD_CSC_BAKERS_SPEC_IMPROVEMENT_ATTACH_QUARTER'"
            )
            gameplay_connection.executescript(gameplay)
            expected_tag_counts = {
                "CLASS_CSC_TAILORS_GOODS_PROVIDER": len(rural),
                "CLASS_CSC_TAILORS_SALES_CULTURE": len(rural) + len(urban),
                "CLASS_CSC_TAILORS_SALES": len(urban),
            }
            scoped_types = rural + urban
            placeholders = ",".join("?" for _ in scoped_types)
            for tag, expected_count in expected_tag_counts.items():
                actual_count = _scalar(
                    gameplay_connection,
                    f"SELECT COUNT(*) FROM TypeTags WHERE Tag=? AND Type IN ({placeholders})",
                    (tag, *scoped_types),
                )
                _expect(failures, actual_count, expected_count, f"City Lights {tag} mappings")
            _expect(
                failures,
                gameplay_connection.execute(
                    "SELECT Name, ArtdefOverlayEntry FROM CSC_AdjacencyObjects WHERE CustomAdjacentObject='CLASS_CSC_TAILORS_GOODS_PROVIDER'"
                ).fetchone(),
                ("LOC_CLASS_CSC_GOODS_PROVIDER_NAME", "CSC_Goods"),
                "Tailors Rural Community adjacency tooltip presentation",
            )
        except sqlite3.DatabaseError as failure:
            failures.append(f"City Lights gameplay integration failed: {failure}")

    connection = sqlite3.connect(":memory:")
    try:
        connection.execute("CREATE TABLE LocalizedText (Language TEXT, Tag TEXT PRIMARY KEY, Text TEXT)")
        for description_tag in (
            "LOC_DISTRICT_RURALCOMMUNITYA_DESCRIPTION",
            "LOC_DISTRICT_COREX_FRONTIER_TOWN_DESCRIPTION",
            "LOC_DISTRICT_RURALCOMMUNITYB_DESCRIPTION",
            "LOC_DISTRICT_COREX_TROYU_DESCRIPTION",
            "LOC_DISTRICT_COREX_TSIKHE_DESCRIPTION",
            "LOC_DISTRICT_RURALCOMMUNITYC_DESCRIPTION",
            "LOC_DISTRICT_COREX_GYOSON_DESCRIPTION",
            "LOC_DISTRICT_COREEXPANSIONA_DESCRIPTION",
            "LOC_DISTRICT_COREX_XIAN_DESCRIPTION",
            "LOC_DISTRICT_COREX_UPAPITHA_DESCRIPTION",
            "LOC_DISTRICT_COREEXPANSIONB_DESCRIPTION",
            "LOC_DISTRICT_COREX_FUERTE_DESCRIPTION",
            "LOC_DISTRICT_COREEXPANSIONC_DESCRIPTION",
            "LOC_DISTRICT_COREX_ELYSEE_DESCRIPTION",
        ):
            connection.execute(
                "INSERT INTO LocalizedText VALUES ('en_US', ?, 'City Lights base description.')",
                (description_tag,),
            )
        for core_text in (
            root / "Civ Supply Chains/Text/CSC_BAKERS_TEXT.sql",
            root / "Civ Supply Chains/Text/CSC_TAILORS_TEXT.sql",
        ):
            connection.executescript(core_text.read_text(encoding="utf-8-sig"))
        connection.executescript(generated)

        tailors_description = _scalar(
            connection,
            "SELECT Text FROM LocalizedText WHERE Tag='LOC_DISTRICT_CSC_TAILORS_QUARTER_DESCRIPTION'",
        ) or ""
        for exact in tailors_quarter_lines:
            _expect(
                failures,
                tailors_description.count(exact),
                1,
                f"Tailors City Lights district-description line {exact}",
            )
        ordered_tailors_bonuses = (
            "Production from every 2 adjacent River segments.",
            "Base or [ICON_CSC_SPEC] Specialty Materials resource from this supply chain.",
            "[ICON_CSC_SALES] Harbor, and +1 [ICON_Production] Production in return.",
            "[ICON_CSC_SALES] Commercial Hub, Holy Site and Theater Square, and +1 [ICON_Culture] Culture in return.",
            *tailors_quarter_lines,
        )
        ordered_positions = [tailors_description.find(text) for text in ordered_tailors_bonuses]
        if any(position < 0 for position in ordered_positions) or ordered_positions != sorted(ordered_positions):
            failures.append(
                "Tailors City Lights district description must follow the design order with City Lights bonuses last"
            )

        bakers_description = _scalar(
            connection,
            "SELECT Text FROM LocalizedText WHERE Tag='LOC_DISTRICT_CSC_BAKERS_QUARTER_DESCRIPTION'",
        ) or ""
        for exact in bakers_quarter_lines:
            _expect(
                failures,
                bakers_description.count(exact),
                1,
                f"Bakers City Lights district-description line {exact}",
            )
        ordered_bakers_bonuses = (
            "Production from every 2 adjacent River segments once the Water Mill is built",
            "Base or [ICON_CSC_SPEC] Specialty Materials resource from this supply chain.",
            "[ICON_CSC_SALES] City Center and Commercial Hub, and +1 [ICON_Food] Food in return.",
            "[ICON_CSC_SALES] Entertainment Complex and Water Park, and +1 [ICON_Culture] Culture in return.",
            *bakers_quarter_lines,
        )
        ordered_positions = [bakers_description.find(text) for text in ordered_bakers_bonuses]
        if any(position < 0 for position in ordered_positions) or ordered_positions != sorted(ordered_positions):
            failures.append(
                "Bakers City Lights district description must follow the design order with City Lights bonuses last"
            )

        quarter_pedia_tags = (
            "LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_BAKERS_QUARTER",
            "LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER",
        )
        for quarter_tag in quarter_pedia_tags:
            for chapter in ("CSCGOODS", "CSCSALES"):
                _expect(
                    failures,
                    _scalar(
                        connection,
                        "SELECT Text FROM LocalizedText WHERE Tag=?",
                        (f"{quarter_tag}_CHAPTER_{chapter}_PARA_1",),
                    ),
                    None,
                    f"{quarter_tag} {chapter} body is generated by Civilopedia Lua",
                )

        for district in rural + urban:
            title = _scalar(
                connection,
                "SELECT Text FROM LocalizedText WHERE Tag=?",
                (f"LOC_PEDIA_DISTRICTS_PAGE_{district}_CHAPTER_CSCHAIN_TITLE",),
            )
            overview = _scalar(
                connection,
                "SELECT Text FROM LocalizedText WHERE Tag=?",
                (f"LOC_PEDIA_DISTRICTS_PAGE_{district}_CHAPTER_CSCHAIN_PARA_1",),
            ) or ""
            _expect(failures, title, "Supply Chains", f"{district} City Lights pedia title")
            if overview.count("[NEWLINE][NEWLINE]") != 1:
                failures.append(f"{district}: City Lights pedia must contain one flavour/mechanics paragraph break")
            if "Bakers' Quarter" in overview or "Tailors' Quarter" in overview:
                failures.append(f"{district}: integrated City Lights pedia must not hard-code the current Quarter roster")
            if district in rural:
                if "goods and a dependable workforce" not in overview or "+1 [ICON_Production] Production" not in overview:
                    failures.append(f"{district}: Rural Community pedia must explain goods/workforce provision and its Production exchange")
            elif "urban" not in overview.lower() or "+1 [ICON_Gold] Gold" not in overview:
                failures.append(f"{district}: Urban Borough pedia must explain its urban sales role and Gold exchange")
    except sqlite3.DatabaseError as failure:
        failures.append(f"City Lights localization composition failed: {failure}")
    finally:
        connection.close()
    return failures


def _foundation_assertions(root: Path, connection: sqlite3.Connection) -> list[str]:
    failures: list[str] = _validate_resource_pedia_contract(root)
    failures.extend(_validate_city_lights_contract(root, connection))
    expected_types = {
        "DISTRICT_CSC_TAILORS_QUARTER",
        "BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP",
        "BUILDING_CSC_TAILORS_TAILOR",
        "BUILDING_CSC_TAILORS_FASHION_HOUSE",
        "BUILDING_CSC_TAILORS_STAGE_2_SERVICE",
        "BUILDING_CSC_TAILORS_STAGE_3_SERVICE",
        "BUILDING_CSC_TAILORS_STAGE_4_SERVICE",
        "BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI",
        "BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY",
        "BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY",
    }
    actual_types = {
        row[0]
        for row in connection.execute(
            "SELECT Type FROM Types WHERE Type LIKE 'DISTRICT_CSC_TAILORS_%' OR Type LIKE 'BUILDING_CSC_TAILORS_%'"
        )
    }
    _expect(failures, actual_types, expected_types, "Tailors object Types")
    _expect(
        failures,
        connection.execute(
            "SELECT ResourceType, Tag FROM (SELECT Type AS ResourceType, Tag FROM TypeTags) WHERE Tag IN ('CLASS_CSC_TAILORS_BASE','CLASS_CSC_TAILORS_SPEC') ORDER BY ResourceType"
        ).fetchall(),
        [
            ("RESOURCE_COTTON", "CLASS_CSC_TAILORS_BASE"),
            ("RESOURCE_CSC_FLAX", "CLASS_CSC_TAILORS_BASE"),
            ("RESOURCE_DYES", "CLASS_CSC_TAILORS_SPEC"),
            ("RESOURCE_SILK", "CLASS_CSC_TAILORS_SPEC"),
            ("RESOURCE_SILVER", "CLASS_CSC_TAILORS_SPEC"),
        ],
        "core material mappings",
    )
    district = connection.execute(
        "SELECT PrereqCivic, Cost, Maintenance FROM Districts WHERE DistrictType='DISTRICT_CSC_TAILORS_QUARTER'"
    ).fetchone()
    _expect(failures, district, ("CIVIC_CRAFTSMANSHIP", 60, 1), "district definition")
    _expect(
        failures,
        _scalar(connection, "SELECT COUNT(*) FROM CSC_QuarterMaterialAdjacencyConfig WHERE QuarterKey='TAILORS' AND YieldType='YIELD_PRODUCTION' AND YieldChange=1"),
        2,
        "material adjacency configuration",
    )
    _expect(
        failures,
        _scalar(connection, "SELECT COUNT(*) FROM CSC_AdjacencyRules WHERE DistrictType='DISTRICT_CSC_TAILORS_QUARTER' AND ID='CSC_CITY_ALL_SALES_GOLD_TO_TAILORS' AND YieldType='YIELD_GOLD' AND YieldChange=1"),
        1,
        "Quarter customer Gold adjacency",
    )
    _expect(
        failures,
        _scalar(connection, "SELECT COUNT(*) FROM CSC_AdjacencyRules WHERE ID='CSC_TAILORS_PRODUCTION_FROM_RIVER_EDGES' AND YieldChange=0.5 AND AdjacencyType='FROM_RIVER_CROSSING'"),
        1,
        "river-edge adjacency",
    )
    _expect(
        failures,
        connection.execute(
            "SELECT DistrictType,PolicyType FROM CSC_QuarterPolicyAdjacencyConfig WHERE QuarterKey='TAILORS' ORDER BY DistrictType,PolicyType"
        ).fetchall(),
        [
            ("DISTRICT_COMMERCIAL_HUB", "POLICY_ECONOMIC_UNION"),
            ("DISTRICT_COMMERCIAL_HUB", "POLICY_TOWN_CHARTERS"),
            ("DISTRICT_HARBOR", "POLICY_ECONOMIC_UNION"),
            ("DISTRICT_HARBOR", "POLICY_NAVAL_INFRASTRUCTURE"),
            ("DISTRICT_HOLY_SITE", "POLICY_SCRIPTURE"),
            ("DISTRICT_THEATER", "POLICY_AESTHETICS"),
            ("DISTRICT_THEATER", "POLICY_SPORTS_MEDIA"),
        ],
        "Tailors adjacency policy mappings",
    )
    source = (root / "project/localization/CSC_TAILORS_TEXT.md").read_text(encoding="utf-8")
    for exact in (
        "A district in your city specializing in tailoring.",
        "+1 [ICON_Gold] Gold from each adjacent [ICON_CSC_SALES] Harbor, and +1 [ICON_Production] Production in return.",
        "+1 [ICON_Gold] Gold from each adjacent [ICON_CSC_SALES] Commercial Hub, Holy Site and Theater Square, and +1 [ICON_Culture] Culture in return.",
        "Fibres processed in a workshop become tailored consumer goods, then fashion and performance goods sold into the institutions where a city presents itself to its people and the wider world.",
    ):
        if exact not in source:
            failures.append(f"foundation localization missing exact pattern: {exact}")
    history_match = re.search(
        r"## LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_HISTORY_PARA_1\n(.*?)(?=\n## LOC_PEDIA_BUILDINGS_PAGE_|\Z)",
        source,
        flags=re.DOTALL,
    )
    if history_match is None:
        failures.append("Tailors Quarter Historical Context is missing")
    elif re.search(r"\barc\b", history_match.group(1), flags=re.IGNORECASE):
        failures.append("Tailors Quarter Historical Context must imply its progression without calling it an arc")
    return failures


def _validate_textile_workshop_description(description: str) -> list[str]:
    failures: list[str] = []
    positions = [
        description.find(token)
        for token in (
            "Base Materials improvement",
            "from the local Tailor and Fashion House",
            "from each adjacent Lighthouse",
        )
    ]
    if any(position < 0 for position in positions) or positions != sorted(positions):
        failures.append(
            "Textile Workshop description must order Base input, local Tailor/Fashion House sales, then adjacent Lighthouse sales"
        )
    service_sentence = "- At Naval Tradition, a Lighthouse adjacent to a supplied Textile Workshop establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_NAME} service in the Harbor: +20% [ICON_Production] Production toward Renaissance Era or earlier naval units and +1 [ICON_GreatAdmiral] Great Admiral point from each adjacent supplied Textile Workshop, and +1 [ICON_Citizen] Citizen slot in the Harbor."
    if service_sentence not in description.splitlines():
        failures.append("Textile Workshop must give the Lighthouse unlock and Dockmaster effects from tailors.md")
    return failures


def _validate_textile_workshop_pedia(source: str) -> list[str]:
    failures: list[str] = []
    prefix = "LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP_CHAPTER"
    entries = re.findall(
        rf"^## ({prefix}_[A-Z0-9_]+)\n(.*?)(?=^## |\Z)",
        source,
        flags=re.MULTILINE | re.DOTALL,
    )
    expected_suffixes = (
        "CSCHAIN_TITLE",
        "CSCHAIN_PARA_1",
        "HISTORY_TITLE",
        "HISTORY_PARA_1",
        "HISTORY_PARA_2",
    )
    expected_tags = [f"{prefix}_{suffix}" for suffix in expected_suffixes]
    if [tag for tag, _ in entries] != expected_tags:
        failures.append("Textile Workshop Pedia must follow the Mills' Supply Chains and two-paragraph Historical Context structure")
    sections = {tag: body.strip() for tag, body in entries}
    if sections.get(f"{prefix}_CSCHAIN_TITLE") != "Supply Chains":
        failures.append("Textile Workshop Pedia title must be Supply Chains")
    if sections.get(f"{prefix}_HISTORY_TITLE") != "Historical Context":
        failures.append("Textile Workshop Pedia title must be Historical Context")
    supply = sections.get(f"{prefix}_CSCHAIN_PARA_1", "")
    if any(token not in supply.lower() for token in (
        "cotton", "flax", "wool", "spinning", "loom", "tailor", "fashion house", "lighthouse",
    )) or "[ICON_" in supply:
        failures.append("Textile Workshop Supply Chains prose must narrate materials, clothmaking, and both local and harbor customers")
    for suffix in ("HISTORY_PARA_1", "HISTORY_PARA_2"):
        paragraph = sections.get(f"{prefix}_{suffix}", "")
        if len(paragraph.split()) < 45 or "[ICON_" in paragraph:
            failures.append(f"Textile Workshop {suffix} must be substantive historical prose")
    return failures


def _stage2_assertions(root: Path, connection: sqlite3.Connection) -> list[str]:
    failures: list[str] = []
    building = connection.execute(
        "SELECT PrereqTech, Cost, Maintenance, PrereqDistrict FROM Buildings WHERE BuildingType='BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP'"
    ).fetchone()
    _expect(failures, building, ("TECH_CONSTRUCTION", 80, 2, "DISTRICT_CSC_TAILORS_QUARTER"), "Textile Workshop definition")
    service = connection.execute(
        "SELECT Cost, MustPurchase, CitizenSlots, PrereqDistrict FROM Buildings WHERE BuildingType='BUILDING_CSC_TAILORS_STAGE_2_SERVICE'"
    ).fetchone()
    _expect(failures, service, (0, 1, 1, "DISTRICT_HARBOR"), "Dockmaster hidden building")
    _expect(
        failures,
        _scalar(connection, "SELECT Pillage FROM Buildings_XP2 WHERE BuildingType='BUILDING_CSC_TAILORS_STAGE_2_SERVICE'"),
        0,
        "Dockmaster pillage flag",
    )
    _expect(
        failures,
        _scalar(connection, "SELECT COUNT(*) FROM Modifiers WHERE ModifierId LIKE 'MOD_CSC_TAILORS_DOCKMASTER_EFFECT_%' AND ModifierType='MODIFIER_CSC_TAILORS_SINGLE_CITY_ADJUST_UNIT_TAG_ERA_PRODUCTION'"),
        12,
        "Dockmaster mechanical modifier family",
    )
    _expect(
        failures,
        _scalar(connection, "SELECT COUNT(*) FROM BuildingModifiers WHERE BuildingType='BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP' AND ModifierId LIKE 'MOD_CSC_TAILORS_STAGE_2_DOCKMASTER_ATTACH_%'"),
        12,
        "Dockmaster attach family",
    )
    _expect(
        failures,
        _scalar(connection, "SELECT COUNT(DISTINCT OwnerRequirementSetId || '|' || SubjectRequirementSetId) FROM Modifiers WHERE ModifierId LIKE 'MOD_CSC_TAILORS_STAGE_2_DOCKMASTER_ATTACH_%'"),
        1,
        "Dockmaster gate equivalence",
    )
    _expect(
        failures,
        _scalar(connection, "SELECT COUNT(*) FROM CSC_AbilityAttachModifiers WHERE ModifierId LIKE 'MOD_CSC_TAILORS_STAGE_2_DOCKMASTER_ATTACH_%'"),
        1,
        "Dockmaster MCUIS anchor",
    )
    _expect(
        failures,
        connection.execute(
            "SELECT AbilityEffectModifierId, AbilityArgumentAmount, AbilityDesc, AbilityNewDesc, AbilityIncreasedDesc, AbilityDecreasedDesc, AbilityRemovedDesc FROM CSC_AbilityAttachModifiers WHERE ModifierId='MOD_CSC_TAILORS_STAGE_2_DOCKMASTER_ATTACH_ANCIENT_NAVAL_MELEE'"
        ).fetchone(),
        (
            "MOD_CSC_TAILORS_DOCKMASTER_EFFECT_ANCIENT_NAVAL_MELEE",
            20,
            "LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION",
            "LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION_NEW",
            "LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION_INCREASED",
            "LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION_DECREASED",
            "LOC_CSC_TAILORS_STAGE_2_EFFECT_DESCRIPTION_REMOVED",
        ),
        "Dockmaster resolved MCUIS row",
    )
    _expect(
        failures,
        _scalar(connection, "SELECT COUNT(*) FROM ModifierStrings WHERE ModifierId LIKE 'MOD_CSC_TAILORS_DOCKMASTER_EFFECT_%'"),
        1,
        "Dockmaster aggregate preview string",
    )
    for modifier, amount in (
        ("MOD_CSC_TAILORS_BASE_IMPROV_CULTURE_TO_WORKSHOP", "1"),
        ("MOD_CSC_TAILORS_BASE_INDUSTRY_CULTURE_TO_WORKSHOP", "2"),
        ("MOD_CSC_TAILORS_BASE_CORPORATION_CULTURE_TO_WORKSHOP", "3"),
    ):
        _expect(
            failures,
            str(_scalar(connection, "SELECT Value FROM ModifierArguments WHERE ModifierId=? AND Name='Amount'", (modifier,))),
            amount,
            f"{modifier} amount",
        )
    _expect(
        failures,
        _scalar(connection, "SELECT COUNT(*) FROM BuildingModifiers BM JOIN BuildingReplaces BR ON BR.CivUniqueBuildingType=BM.BuildingType WHERE BR.ReplacesBuildingType='BUILDING_LIGHTHOUSE' AND BM.ModifierId IN ('MOD_CSC_TAILORS_LIGHTHOUSE_ATTACH_QUARTER_PROD','MOD_CSC_TAILORS_LIGHTHOUSE_ATTACH_QUARTER_GOLD')"),
        2 * _scalar(connection, "SELECT COUNT(*) FROM BuildingReplaces WHERE ReplacesBuildingType='BUILDING_LIGHTHOUSE'"),
        "direct Lighthouse replacement BuildingModifiers",
    )
    _expect(
        failures,
        _scalar(connection, "SELECT COUNT(*) FROM Buildings WHERE BuildingType='BUILDING_CSC_TAILORS_FASHION_HOUSE'"),
        1 if _stage4_has_started(root) else 0,
        "Stage 4 building rows follow the approved active scope",
    )
    for modifier, yield_type in (
        ("MOD_CSC_TAILORS_FASHION_HOUSE_PROD_TO_WORKSHOP", "YIELD_PRODUCTION"),
        ("MOD_CSC_TAILORS_FASHION_HOUSE_GOLD_TO_WORKSHOP", "YIELD_GOLD"),
    ):
        _expect(
            failures,
            connection.execute(
                "SELECT ModifierType, OwnerRequirementSetId, SubjectRequirementSetId "
                "FROM Modifiers WHERE ModifierId=?",
                (modifier,),
            ).fetchone(),
            ("MODIFIER_BUILDING_YIELD_CHANGE", None, None),
            f"{modifier} Bakery-style modifier gate",
        )
        _expect(
            failures,
            connection.execute(
                "SELECT Name, Value FROM ModifierArguments WHERE ModifierId=? ORDER BY Name",
                (modifier,),
            ).fetchall(),
            [("Amount", "1"), ("BuildingType", "BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP"), ("YieldType", yield_type)],
            f"{modifier} Workshop target",
        )
        _expect(
            failures,
            connection.execute(
                "SELECT BuildingType FROM BuildingModifiers WHERE ModifierId=?",
                (modifier,),
            ).fetchall(),
            [("BUILDING_CSC_TAILORS_FASHION_HOUSE",)] if _stage4_has_started(root) else [],
            f"{modifier} must wait for the Fashion House Buildings row",
        )
    source = (root / "project/localization/CSC_TAILORS_TEXT.md").read_text(encoding="utf-8")
    monopolies_source = (root / "project/localization/CSC_TAILORS_MC_MODE_TEXT.md").read_text(encoding="utf-8")
    failures.extend(_validate_textile_workshop_pedia(source))
    for exact in (
        "+1 [ICON_Culture] Culture from each adjacent [ICON_CSC_BASE] Base Materials improvement, and +1 [ICON_Production] Production and +1 [ICON_Gold] Gold in return.",
        "+1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each adjacent Lighthouse, and +1 [ICON_Production] Production in return.",
        "+20% [ICON_Production] Production toward Renaissance Era or earlier naval units and +1 [ICON_GreatAdmiral] Great Admiral point from each adjacent supplied Textile Workshop, and +1 [ICON_Citizen] Citizen slot in the Harbor.",
        "The established service and its [ICON_Citizen] Citizen slot remain",
        "## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_CHAPTER_CSCHAIN_TITLE\nSupply Chains",
        "## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_CHAPTER_HISTORY_TITLE\nHistorical Context",
        "The Textile Workshop draws on improved Tailors' [ICON_CSC_BASE] Base Materials nearby, turns their fibres into cloth and sail canvas, and sends that steady flow to the adjacent Lighthouse.",
        "This gives a Citizen the opportunity to take up employment as a Dockmaster in the Harbor, coordinating crews, stores and waterfront traffic so the city can fit out early naval vessels more efficiently and cultivate experienced Great Admirals.",
        "Dockmasters allocated berths, coordinated loading crews, supervised stores and repairs, and kept vessels moving through limited waterfront space.",
    ):
        if exact not in source:
            failures.append(f"Stage 2 localization missing exact pattern: {exact}")
    dockmaster_tags = re.findall(
        r"^## (LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_CHAPTER_[A-Z0-9_]+)$",
        source,
        flags=re.MULTILINE,
    )
    _expect(
        failures,
        dockmaster_tags,
        [
            "LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_CHAPTER_CSCHAIN_TITLE",
            "LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_CHAPTER_CSCHAIN_PARA_1",
            "LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_CHAPTER_HISTORY_TITLE",
            "LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_CHAPTER_HISTORY_PARA_1",
        ],
        "Dockmaster Civilopedia chapter scope and order",
    )
    dockmaster_supply_match = re.search(
        r"## LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_STAGE_2_SERVICE_CHAPTER_CSCHAIN_PARA_1\n(.*?)(?=\n## |\Z)",
        source,
        flags=re.DOTALL,
    )
    if dockmaster_supply_match is None or dockmaster_supply_match.group(1).count("\n\n") != 1:
        failures.append("Dockmaster Supply Chains pedia must have exactly one upstream-to-employment paragraph break")
    forbidden = ("Industry", "Corporation")
    description_match = re.search(
        r"## LOC_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP_DESCRIPTION\n(.*?)(?=\n## |\Z)",
        source,
        flags=re.DOTALL,
    )
    if description_match is None:
        failures.append("Textile Workshop description is missing")
    else:
        description = description_match.group(1)
        if any(term in description for term in forbidden):
            failures.append("Textile Workshop M&C wording must not appear in always-loaded Tailors text")
        failures.extend(_validate_textile_workshop_description(description))
    if not all(term in monopolies_source for term in forbidden):
        failures.append("Monopolies-gated Textile Workshop text must contain Industry and Corporation wording")
    if "Production to the Lighthouse city" in source:
        failures.append("Stage 2 customer text must not use a redundant Lighthouse-city suffix")
    civic_match = re.search(
        r"## LOC_CSC_TAILORS_STAGE_2_CIVIC\n(.*?)(?=\n## |\Z)",
        source,
        flags=re.DOTALL,
    )
    if civic_match is None or "text-prefix:" in civic_match.group(1):
        failures.append("Naval Tradition has no base description, so its Tailors append must have no text-prefix")
    civic_append_match = re.search(
        r"## LOC_CSC_TAILORS_STAGE_2_CIVIC_APPEND\n(.*?)(?=\n## |\Z)",
        source,
        flags=re.DOTALL,
    )
    if civic_append_match is None or "text-prefix: [NEWLINE][NEWLINE]" not in civic_append_match.group(1):
        failures.append("non-empty Civic descriptions must select a two-newline-prefixed Tailors append key")
    core_source = (root / "Civ Supply Chains/Data/CSC_Q_TAILORS.sql").read_text(encoding="utf-8-sig")
    for exact in (
        "WHEN Description IS NULL OR Description = '' THEN 'LOC_CSC_TAILORS_STAGE_2_CIVIC'",
        "ELSE '{' || Description || '}' || '{LOC_CSC_TAILORS_STAGE_2_CIVIC_APPEND}'",
    ):
        if exact not in core_source:
            failures.append(f"Naval Tradition conditional description composition missing: {exact}")
    failures.extend(_validate_dockmaster_mcuis_signs(source))
    notification_text_source = (
        root / "project/localization/CSC_UI_Text.md"
    ).read_text(encoding="utf-8-sig")
    if "Supply interrupted in {1_CityName}. {2_Ability}. " not in notification_text_source:
        failures.append(
            "shared removed-service notification summary must own the single terminal period after {2_Ability}"
        )
    notification_panel = (
        root / "Civ Supply Chains/Lua_UI/Notifications_Suk_MCUIS/NotificationPanel_CSC_UI.lua"
    ).read_text(encoding="utf-8")
    for notification in ("NEW", "INCREASED", "DECREASED", "REMOVED"):
        if f'NOTIFICATION_CSC_TAILORS_EFFECT_{notification}' not in notification_panel:
            failures.append(f"Tailors notification handler missing {notification}")
    for relative in (
        "Civ Supply Chains/Lua_UI/Notifications_Suk_MCUIS/CSC_UI_Notifications_Icons.sql",
        "Civ Supply Chains/Lua_UI/Notifications_Suk_MCUIS/CSC_UI_Notifications_Icons_XP1.sql",
    ):
        icon_source = (root / relative).read_text(encoding="utf-8")
        for notification in ("NEW", "INCREASED", "DECREASED", "REMOVED"):
            if f"ICON_NOTIFICATION_CSC_TAILORS_EFFECT_{notification}" not in icon_source:
                failures.append(f"{relative}: Tailors notification icon missing {notification}")
    failures.extend(
        _validate_tailors_icon_bindings(
            root,
            (
                ("ICON_DISTRICT_CSC_TAILORS_QUARTER", 0),
                ("ICON_DISTRICT_CSC_TAILORS_QUARTER_FOW", 1),
                ("ICON_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP", 4),
                ("ICON_BUILDING_CSC_TAILORS_STAGE_2_SERVICE", 8),
            ),
        )
    )
    return failures


def _validate_trade_route_yield_presentation(
    root: Path,
    connection: sqlite3.Connection,
    implementation: dict[str, Any],
    requirement_id: str,
) -> list[str]:
    failures: list[str] = []
    requirement = next(
        (
            requirement
            for phase in implementation.get("phases", [])
            for requirement in phase.get("requirements", [])
            if requirement.get("id") == requirement_id
        ),
        None,
    )
    if requirement is None:
        return [f"{requirement_id}: trade-route presentation requirement is missing"]
    binding = requirement.get("trade_route_yield_presentation", {})
    entries = binding.get("entries", []) if isinstance(binding, dict) else []
    # A count-bit base entry also owns its four companion presentation rows.
    # Check their exact modifier arguments and property gates with the same
    # assertions below, so a correct +1 row cannot conceal broken route stacking.
    expanded_entries = []
    for entry in entries:
        expanded_entries.append(entry)
        if entry["property_name"].endswith("_BIT_1"):
            for bit in (2, 4, 8, 16):
                expanded_entries.append({
                    **entry,
                    "entry_id": entry["entry_id"][:-1] + str(bit),
                    "modifier_id": entry["modifier_id"] + f"_BIT_{bit}",
                    "property_name": entry["property_name"][:-1] + str(bit),
                    "amount": bit,
                })
    entries = expanded_entries
    for entry in entries:
        expected = (
            entry["entry_id"],
            entry["quarter_key"],
            entry["modifier_id"],
            entry["property_name"],
            entry["property_scope"],
            entry["yield_type"],
            float(entry["amount"]),
            entry["display_bucket"],
        )
        actual = connection.execute(
            "SELECT EntryId, QuarterKey, ModifierId, PropertyName, PropertyScope, "
            "YieldType, Amount, DisplayBucket "
            "FROM CSC_TradeRouteYieldPresentation WHERE EntryId=?",
            (entry["entry_id"],),
        ).fetchone()
        _expect(failures, actual, expected, f"{entry['entry_id']} presentation row")

        modifier_arguments = dict(
            connection.execute(
                "SELECT Name, Value FROM ModifierArguments "
                "WHERE ModifierId=? AND Name IN ('YieldType','Amount')",
                (entry["modifier_id"],),
            ).fetchall()
        )
        _expect(
            failures,
            modifier_arguments.get("YieldType"),
            entry["yield_type"],
            f"{entry['modifier_id']} presentation YieldType",
        )
        try:
            modifier_amount = float(modifier_arguments.get("Amount"))
        except (TypeError, ValueError):
            modifier_amount = None
        _expect(
            failures,
            modifier_amount,
            float(entry["amount"]),
            f"{entry['modifier_id']} presentation Amount",
        )

        property_requirements = connection.execute(
            "SELECT Requirements.RequirementType, RequirementArguments.Value "
            "FROM Modifiers "
            "JOIN RequirementSetRequirements ON "
            "RequirementSetRequirements.RequirementSetId=Modifiers.SubjectRequirementSetId "
            "JOIN Requirements ON Requirements.RequirementId=RequirementSetRequirements.RequirementId "
            "JOIN RequirementArguments ON "
            "RequirementArguments.RequirementId=Requirements.RequirementId "
            "AND RequirementArguments.Name='PropertyName' "
            "WHERE Modifiers.ModifierId=?",
            (entry["modifier_id"],),
        ).fetchall()
        _expect(
            failures,
            property_requirements,
            [("REQUIREMENT_PLOT_PROPERTY_MATCHES", entry["property_name"])],
            f"{entry['modifier_id']} presentation property gate",
        )

    modsupport_sql = (root / "Civ Supply Chains/ModSupport/ModSupport_SUIA.sql").read_text(
        encoding="utf-8-sig"
    )
    for token in (
        "CREATE TABLE IF NOT EXISTS CSC_TradeRouteYieldPresentation",
        "EntryId",
        "ModifierId",
        "PropertyName",
        "PropertyScope",
        "DisplayBucket",
    ):
        if token not in modsupport_sql:
            failures.append(f"SUIA trade-route presentation registry missing {token}")

    for relative in (
        "Civ Supply Chains/Data/CSC_Q_ALL_Common.sql",
        "Civ Supply Chains/Data/CSC_Q_BAKERS.sql",
        "Civ Supply Chains/Data/CSC_Q_TAILORS.sql",
    ):
        core_source = (root / relative).read_text(encoding="utf-8-sig")
        if "CSC_TradeRouteYieldPresentation" in core_source:
            failures.append(
                f"{relative}: SUIA presentation metadata must live in ModSupport_SUIA.sql"
            )

    ui_source = (
        root / "Civ Supply Chains/UI/Common/Additions/Suk_YieldTT.lua"
    ).read_text(encoding="utf-8-sig")
    for token in (
        "GameInfo.CSC_TradeRouteYieldPresentation()",
        "row.PropertyName",
        "row.YieldType",
        "row.Amount",
        "CITY_CENTER_PLOT",
        "OUTGOING_TRADE_ROUTES",
    ):
        if token not in ui_source:
            failures.append(f"Suk_YieldTT registry consumer missing {token}")
    for forbidden in (
        "CSC_BAKERS_IMPORT_CONSUMER_ROUTE",
        "CSC_BAKERS_IMPORT_SPECIALTY_ROUTE",
        "CSC_TAILORS_IMPORT_TAILOR_ROUTE",
    ):
        if forbidden in ui_source:
            failures.append(
                "Suk_YieldTT must consume the registry instead of hardcoding " + forbidden
            )

    # Compare the projection with all loaded native origin payouts, including
    # other Quarters and all counter widths sharing the reader.
    missing = connection.execute("""
        SELECT P.ModifierId FROM CSC_TradeRoutePayouts P
        JOIN CSC_TradeRouteChannels C USING (ChannelId)
        LEFT JOIN CSC_TradeRouteYieldPresentation V ON V.ModifierId = P.ModifierId
          AND V.EntryId = 'CSC_ROUTE_' || P.ChannelId || '_' || P.LegKey || '_BIT_' || P.Bit
          AND V.PropertyName = C.ImportProperty || '_BIT_' || P.Bit
          AND V.Amount = P.Amount AND V.YieldType = P.YieldType
        WHERE P.Recipient = 'ORIGIN' AND P.YieldType <> 'AMENITY' AND V.EntryId IS NULL
    """).fetchall()
    if missing:
        failures.append(f"Missing route presentation for {missing}")
    return failures


def _validate_tailor_description(authored: str) -> list[str]:
    failures: list[str] = []
    # The host Service slot belongs in this paragraph. Only intrinsic stats
    # are duplicated by the native building panel.
    forbidden = ("[ICON_Citizen] Citizen slot", "[ICON_Citizen] Citizens in the Quarter",
                 "[ICON_Amenities] Amenity to the city")
    for line in authored.splitlines():
        if not line.startswith("- At Divine Right,") and any(t in line for t in forbidden):
            failures.append("Tailor description repeats engine-rendered building stats")
    ordered = (
        "from the local Textile Workshop",
        "each adjacent Temple or Market",
        "- At Divine Right, a Temple adjacent to a supplied Tailor establishes a {LOC_BUILDING_CSC_TAILORS_STAGE_3_SERVICE_NAME} service in the Holy Site: +10% [ICON_Faith] Faith and +1 [ICON_GreatProphet] Great Prophet point from each adjacent supplied Tailor, and +1 [ICON_Citizen] Citizen slot in the Holy Site.",
        "- +1 [ICON_Production] Production and +1 [ICON_Gold] Gold from each incoming trade route, and +1 [ICON_Culture] Culture and +1 [ICON_Amenities] Amenity to the origin city in return, if the Tailor is locally supplied and the origin city does not have a Tailors' Quarter.",
    )
    if "Trade Routes and Services require" in authored:
        failures.append("Explain supply in the general Civilopedia only")
    positions = [authored.find(token) for token in ordered]
    if any(position < 0 for position in positions) or positions != sorted(positions):
        failures.append("Tailor description does not contain every authored Stage 3 relationship in contract order")
    return failures


def _stage3_assertions(
    root: Path, connection: sqlite3.Connection, implementation: dict[str, Any]
) -> list[str]:
    failures: list[str] = []
    _expect(
        failures,
        connection.execute(
            "SELECT PrereqCivic, Cost, PrereqDistrict, Maintenance, CitizenSlots, Entertainment "
            "FROM Buildings WHERE BuildingType='BUILDING_CSC_TAILORS_TAILOR'"
        ).fetchone(),
        ("CIVIC_GUILDS", 160, "DISTRICT_CSC_TAILORS_QUARTER", 2, 1, 1),
        "Tailor definition",
    )
    _expect(
        failures,
        connection.execute(
            "SELECT PrereqBuilding FROM BuildingPrereqs WHERE Building='BUILDING_CSC_TAILORS_TAILOR'"
        ).fetchall(),
        [("BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP",)],
        "Tailor prerequisite",
    )
    _expect(
        failures,
        connection.execute(
            "SELECT YieldType, YieldChange FROM Building_CitizenYieldChanges "
            "WHERE BuildingType='BUILDING_CSC_TAILORS_TAILOR' ORDER BY YieldType"
        ).fetchall(),
        [("YIELD_CULTURE", 2), ("YIELD_GOLD", 1)],
        "Tailor specialist yields",
    )
    for modifier, expected in (
        ("MOD_CSC_TAILORS_WORKSHOP_CULTURE_TO_TAILOR", ("BUILDING_CSC_TAILORS_TAILOR", "YIELD_CULTURE", "1")),
        ("MOD_CSC_TAILORS_TAILOR_PROD_TO_WORKSHOP", ("BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP", "YIELD_PRODUCTION", "1")),
        ("MOD_CSC_TAILORS_TAILOR_GOLD_TO_WORKSHOP", ("BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP", "YIELD_GOLD", "1")),
    ):
        row = connection.execute(
            "SELECT MAX(CASE WHEN Name='BuildingType' THEN Value END), "
            "MAX(CASE WHEN Name='YieldType' THEN Value END), MAX(CASE WHEN Name='Amount' THEN Value END) "
            "FROM ModifierArguments WHERE ModifierId=?",
            (modifier,),
        ).fetchone()
        _expect(failures, row, expected, f"{modifier} local exchange")
    for modifier, sender in (
        ("MOD_CSC_TAILORS_WORKSHOP_CULTURE_TO_TAILOR", "BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP"),
        ("MOD_CSC_TAILORS_TAILOR_PROD_TO_WORKSHOP", "BUILDING_CSC_TAILORS_TAILOR"),
        ("MOD_CSC_TAILORS_TAILOR_GOLD_TO_WORKSHOP", "BUILDING_CSC_TAILORS_TAILOR"),
    ):
        _expect(
            failures,
            connection.execute(
                "SELECT BM.BuildingType, M.ModifierType, M.OwnerRequirementSetId, M.SubjectRequirementSetId "
                "FROM BuildingModifiers BM JOIN Modifiers M ON M.ModifierId=BM.ModifierId "
                "WHERE BM.ModifierId=?",
                (modifier,),
            ).fetchall(),
            [(sender, "MODIFIER_BUILDING_YIELD_CHANGE", None, None)],
            f"{modifier} Bakery-style sender attachment",
        )
    from quarter_checks.qa_regressions import validate_customer_delivery
    failures.extend(validate_customer_delivery(connection))
    for requirement_set, expected_requirements in (
        ("REQSET_CSC_TAILORS_ADJ_MARKET", {"REQ_CSC_TAILORS_PLOT_ADJ_TO_OWNER", "REQ_CSC_TAILORS_DISTRICT_IS_COMMERCIAL_HUB", "REQ_CSC_TAILORS_CITY_HAS_MARKET"}),
        ("REQSET_CSC_TAILORS_ADJ_TEMPLE", {"REQ_CSC_TAILORS_PLOT_ADJ_TO_OWNER", "REQ_CSC_TAILORS_DISTRICT_IS_HOLY_SITE", "REQ_CSC_TAILORS_CITY_HAS_TEMPLE"}),
        ("REQSET_CSC_TAILORS_STAGE_3_EFFECT_PREREQ", {"REQ_CSC_TAILORS_PLAYER_HAS_DIVINE_RIGHT", "REQ_CSC_TAILORS_ADJ_PLOT_HAS_IMPROVED_BASE", "REQ_CSC_TAILORS_HAS_ADJ_STAGE_3_SERVICE_CUSTOMER"}),
    ):
        actual = {row[0] for row in connection.execute(
            "SELECT RequirementId FROM RequirementSetRequirements WHERE RequirementSetId=?", (requirement_set,)
        )}
        _expect(failures, actual, expected_requirements, requirement_set)
    _expect(
        failures,
        connection.execute(
            "SELECT PrereqDistrict, Cost, CitizenSlots, MustPurchase FROM Buildings WHERE BuildingType='BUILDING_CSC_TAILORS_STAGE_3_SERVICE'"
        ).fetchone(),
        ("DISTRICT_HOLY_SITE", 0, 1, 1),
        "Sacristan hidden building",
    )
    _expect(
        failures,
        connection.execute(
            "SELECT AbilityEffectModifierId, AbilityArgumentAmount, AbilityDesc, AbilityNewDesc, AbilityIncreasedDesc, AbilityDecreasedDesc, AbilityRemovedDesc, NotificationQuarter "
            "FROM CSC_AbilityAttachModifiers WHERE ModifierId='MOD_CSC_TAILORS_SACRISTAN_FAITH_ATTACH_HOLY_SITE'"
        ).fetchone(),
        (
            "MOD_CSC_TAILORS_SACRISTAN_FAITH", 10,
            "LOC_CSC_TAILORS_STAGE_3_EFFECT_DESCRIPTION",
            "LOC_CSC_TAILORS_STAGE_3_EFFECT_DESCRIPTION_NEW",
            "LOC_CSC_TAILORS_STAGE_3_EFFECT_DESCRIPTION_INCREASED",
            "LOC_CSC_TAILORS_STAGE_3_EFFECT_DESCRIPTION_DECREASED",
            "LOC_CSC_TAILORS_STAGE_3_EFFECT_DESCRIPTION_REMOVED",
            "TAILORS",
        ),
        "Sacristan MCUIS presentation anchor",
    )
    notification_lua = (
        root / "Civ Supply Chains/Lua_UI/Notifications_Suk_MCUIS/CSC_UI_Notifications.lua"
    ).read_text(encoding="utf-8-sig")
    if "row.NotificationQuarter" not in notification_lua or "v.NotificationQuarter" not in notification_lua:
        failures.append("notification Lua must dispatch from explicit CSC_AbilityAttachModifiers.NotificationQuarter")
    if 'string.match(i, "MOD_CSC_([A-Z_]+)_STAGE_%d+")' in notification_lua:
        failures.append("notification Lua must not infer Quarter identity from presentation-anchor names")
    _expect(
        failures,
        connection.execute(
            "SELECT Name, Value FROM ModifierArguments WHERE ModifierId='MOD_CSC_TAILORS_SACRISTAN_FAITH' ORDER BY Name"
        ).fetchall(),
        [("Amount", "10"), ("YieldType", "YIELD_FAITH")],
        "Sacristan Faith effect",
    )
    _expect(
        failures,
        connection.execute(
            "SELECT Name, Value FROM ModifierArguments WHERE ModifierId='MOD_CSC_TAILORS_SACRISTAN_GPP' ORDER BY Name"
        ).fetchall(),
        [("Amount", "1"), ("GreatPersonClassType", "GREAT_PERSON_CLASS_PROPHET")],
        "Sacristan Prophet point",
    )
    for modifier, yield_type in (
        ("MOD_CSC_TAILORS_IMPORT_TAILOR_CULTURE", "YIELD_CULTURE"),
        ("MOD_CSC_TAILORS_EXPORT_TAILOR_PRODUCTION", "YIELD_PRODUCTION"),
    ):
        if _scalar(connection, "SELECT COUNT(*) FROM Modifiers WHERE ModifierId=?", (modifier,)) != 1:
            failures.append(f"Stage 3 trade modifier missing: {modifier}")
        if yield_type not in {row[0] for row in connection.execute("SELECT Value FROM ModifierArguments WHERE ModifierId=? AND Name='YieldType'", (modifier,))}:
            failures.append(f"Stage 3 trade yield missing: {modifier} -> {yield_type}")
    failures.extend(
        _validate_trade_route_yield_presentation(
            root, connection, implementation, "I.STAGE3_TRADE"
        )
    )
    if _scalar(connection, "SELECT COUNT(*) FROM Modifiers WHERE ModifierId='MOD_CSC_TAILORS_IMPORT_TAILOR_AMENITY'") != 1:
        failures.append("Stage 3 trade origin Amenity modifier missing")
    gold_connection = connection
    for token in ("MOD_CSC_TAILORS_CUSTOMER_RETURN_GOLD_AMOUNT_BIT_", "MOD_CSC_TAILORS_EXPORT_TAILOR_GOLD"):
        if _scalar(gold_connection, "SELECT COUNT(*) FROM Modifiers WHERE ModifierId LIKE ?", (token + "%",)) < 1:
            failures.append(f"Tailors Gold companion modifier family missing: {token}")
    _expect(
        failures,
        connection.execute(
            "SELECT TransactionId, SellerDistrictType, SellerBuildingType, CustomerDistrictType, "
            "CustomerBuildingType, SellerPopulationProperty, SellerReturnAmountProperty, "
            "CustomerYieldAmountProperty, EngineAmountPerPopulation "
            "FROM CSC_Stage3CustomerTransactions WHERE TransactionId LIKE 'CSC_TAILORS_%' "
            "ORDER BY TransactionId"
        ).fetchall(),
        [
            (
                "CSC_TAILORS_TAILOR_MARKET", "DISTRICT_CSC_TAILORS_QUARTER", "BUILDING_CSC_TAILORS_TAILOR",
                "DISTRICT_COMMERCIAL_HUB", "BUILDING_MARKET", "CSC_TAILORS_STAGE_3_CUSTOMER_POP",
                "CSC_TAILORS_STAGE_3_CUSTOMER_RETURN_AMOUNT_Q8", "CSC_TAILORS_STAGE_3_MARKET_CULTURE_AMOUNT_Q8", 0.101,
            ),
            (
                "CSC_TAILORS_TAILOR_TEMPLE", "DISTRICT_CSC_TAILORS_QUARTER", "BUILDING_CSC_TAILORS_TAILOR",
                "DISTRICT_HOLY_SITE", "BUILDING_TEMPLE", "CSC_TAILORS_STAGE_3_CUSTOMER_POP",
                "CSC_TAILORS_STAGE_3_CUSTOMER_RETURN_AMOUNT_Q8", "CSC_TAILORS_STAGE_3_TEMPLE_CULTURE_AMOUNT_Q8", 0.101,
            ),
        ],
        "Tailors Stage 3 customer transaction registry",
    )
    customer_lua = (root / "Civ Supply Chains/Lua_UI/CustomerPopulationReturns/CSC_CustomerPopulationReturns.lua").read_text(encoding="utf-8")
    for token in (
        "GameInfo.CSC_Stage3CustomerTransactions()",
        "CSC_CreateDistrictReplacementFamily(row.CustomerDistrictType)",
        "CSC_CreateBuildingReplacementFamily(row.CustomerBuildingType)",
        'local transactionKey = transaction.Id .. ":" .. customerPlotKey;',
        "CSC_ScanStage3CustomerTransactions(cityStates, stage3SellerRecords, stage3CustomerCitiesByTransaction);",
        "sellerState.Stage3PopulationByProperty[populationProperty]",
        "recipient.Stage3TargetYieldByProperty[output.Property]",
        "customerPopulation * transaction.Amount",
    ):
        if token not in customer_lua:
            failures.append(f"Stage 3 registry Lua contract missing {token}")
    if "CSC_ScanBakeryMarketTransactions" in customer_lua or "CSC_ScanTailorCustomerTransactions" in customer_lua:
        failures.append("Stage 3 population sales must use the shared transaction scanner")
    if "while changed do" in customer_lua:
        failures.append("customer-population Lua must use direct one-level replacement expansion")
    route_ui = (root / "Civ Supply Chains/Lua_UI/TradeRoutes/CSC_TradeRouteInteractions.lua").read_text(encoding="utf-8")
    route_gameplay = (root / "Civ Supply Chains/Lua_UI/TradeRoutes/CSC_TradeRouteInteractions_Gameplay.lua").read_text(encoding="utf-8")
    for token in ("R.ReadDefinitions(GameInfo)", "R.Accumulate(", "definitions.channels"):
        if token not in route_ui:
            failures.append(f"Tailors route UI bridge missing {token}")
    for token in ("CSC_TradeRouteCore.Fields(definitions)", "for _, bit in ipairs(field[3]) do"):
        if token not in route_gameplay:
            failures.append(f"Tailors route gameplay bridge missing {token}")
    preview_lua = (root / "Civ Supply Chains/Lua_UI/TradeRoutes/CSC_BTS_TradeRoutePreviewSupport.lua").read_text(encoding="utf-8")
    unit_panel_lua = (root / "Civ Supply Chains/Lua_UI/TradeRoutes/UnitPanel.lua").read_text(encoding="utf-8")
    for token in ("R.ReadDefinitions(GameInfo)", "R.Nominal("):
        if token not in preview_lua:
            failures.append(f"Tailors BTS route preview missing {token}")
    for token in ("CSC_TradeRouteCore.ReadDefinitions(GameInfo)", "CSC_TradeRouteCore.Nominal("):
        if token not in unit_panel_lua:
            failures.append(f"Tailors UnitPanel route display missing {token}")
    source = (root / "project/localization/CSC_TAILORS_TEXT.md").read_text(encoding="utf-8")
    description = re.search(r"## LOC_BUILDING_CSC_TAILORS_TAILOR_DESCRIPTION\n(.*?)(?=\n## |\Z)", source, flags=re.DOTALL)
    if description is None:
        failures.append("Tailor description is missing")
    else:
        from quarter_checks.design_text import resolve_unlocks
        unlocks = dict(re.findall(r"^## (LOC_CSC_\w+_UNLOCK_NAME)\n([^\n]+)", source, re.MULTILINE))
        failures.extend(_validate_tailor_description(resolve_unlocks(description.group(1), unlocks)))
    tailor_tags = re.findall(r"^## (LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TAILOR_CHAPTER_[A-Z0-9_]+)$", source, flags=re.MULTILINE)
    _expect(failures, tailor_tags, [
        "LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TAILOR_CHAPTER_CSCHAIN_TITLE",
        "LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TAILOR_CHAPTER_CSCHAIN_PARA_1",
        "LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TAILOR_CHAPTER_HISTORY_TITLE",
        "LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TAILOR_CHAPTER_HISTORY_PARA_1",
        "LOC_PEDIA_BUILDINGS_PAGE_BUILDING_CSC_TAILORS_TAILOR_CHAPTER_HISTORY_PARA_2",
    ], "Tailor Civilopedia chapter scope and order")
    failures.extend(
        _validate_tailors_icon_bindings(
            root,
            (
                ("ICON_BUILDING_CSC_TAILORS_TAILOR", 5),
                ("ICON_BUILDING_CSC_TAILORS_STAGE_3_SERVICE", 9),
            ),
        )
    )
    return failures


def _shared_service_art_bridge_assertions(root: Path, connection: sqlite3.Connection) -> list[str]:
    failures: list[str] = []
    # Source modifiers share the complete gameplay Service gates. Lua only mirrors
    # their values; it must not duplicate the criteria or create reverse attaches.
    _expect(
        failures,
        {row[0] for row in connection.execute(
            "SELECT RequirementId FROM RequirementSetRequirements WHERE RequirementSetId='REQSET_CSC_TAILORS_STAGE_2_EFFECT_PREREQ'"
        )},
        {
            "REQ_CSC_TAILORS_ADJ_PLOT_HAS_IMPROVED_BASE",
            "REQ_CSC_TAILORS_PLAYER_HAS_NAVAL_TRADITION",
            "REQ_CSC_TAILORS_HAS_ADJ_STAGE_2_SERVICE_CUSTOMER",
        },
        "Tailors Stage 2 shared Service/art activation requirements",
    )
    for stage, building, source in (
        (2, "BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP", "CSC_TAILORS_STAGE_2_EFFECT_PRODUCTION"),
        (3, "BUILDING_CSC_TAILORS_TAILOR", "CSC_TAILORS_STAGE_3_EFFECT_FAITH"),
    ):
        modifier = f"MOD_CSC_TAILORS_STAGE_{stage}_ART_PROPERTY"
        _expect(failures, connection.execute(
            "SELECT ModifierType, OwnerRequirementSetId, SubjectRequirementSetId FROM Modifiers WHERE ModifierId=?",
            (modifier,),
        ).fetchall(), [("MODIFIER_SINGLE_CITY_ADJUST_PROPERTY", f"REQSET_CSC_TAILORS_STAGE_{stage}_EFFECT_PREREQ", None)],
            f"{modifier} shares the Service gate")
        _expect(failures, dict(connection.execute(
            "SELECT Name, Value FROM ModifierArguments WHERE ModifierId=?", (modifier,)
        )), {"Key": source, "Amount": "1"}, f"{modifier} source arguments")
        _expect(failures, connection.execute(
            "SELECT BuildingType FROM BuildingModifiers WHERE ModifierId=?", (modifier,)
        ).fetchall(), [(building,)], f"{modifier} Quarter ownership")
    obsolete = {
        *(f"MOD_CSC_TAILORS_STAGE_{stage}_ART_ATTACH_QUARTER" for stage in (2, 3, 4)),
    }
    for table in ("Modifiers", "BuildingModifiers"):
        _expect(failures, _scalar(connection,
            f"SELECT COUNT(*) FROM {table} WHERE ModifierId IN ({','.join('?' for _ in obsolete)})",
            tuple(sorted(obsolete))), 0, f"{table}: inverse/deferred art modifiers absent")
    _expect(
        failures,
        _scalar(connection, "SELECT COUNT(*) FROM RequirementSets WHERE RequirementSetId IN ('REQSET_CSC_TAILORS_STAGE_2_ART','REQSET_CSC_TAILORS_STAGE_3_ART')"),
        0,
        "Tailors redundant art-only requirement sets removed",
    )
    bakers_sql = (root / "Civ Supply Chains/Data/CSC_Q_BAKERS.sql").read_text(encoding="utf-8-sig")
    for modifier_id, stage in (
        ("MOD_CSC_BAKERS_STAGE_2_PROP", 2),
        ("MOD_CSC_BAKERS_STAGE_3_PROP_HOUSING", 3),
        ("MOD_CSC_BAKERS_STAGE_4_PROP_TOURISM", 4),
    ):
        row = rf"\(\s*'{modifier_id}'\s*,\s*'MODIFIER_SINGLE_CITY_ADJUST_PROPERTY'\s*,\s*'REQSET_CSC_STAGE_{stage}_EFFECT_PREREQ'\s*,\s*NULL\s*\)"
        if not re.search(row, bakers_sql):
            failures.append(f"{modifier_id} must reuse the complete Bakers Service gate")
    if re.search(r"REQSET_CSC_(?:ADJ_BAKERS_STAGE_2_ART|ADJ_BAKERY_STAGE_3_ART|ADJ_CAFE_STAGE_4_ART)", bakers_sql):
        failures.append("Bakers redundant art-only requirement sets remain in active SQL")
    # The ordinary Market sale now lives in the shared population catalogue.
    if not re.search(
        r"'CSC_BAKERS_BAKERY_MARKET',\s*'BAKERS',\s*'BUILDING_CSC_BAKERS_BAKERY',"
        r"\s*'BUILDING_MARKET',\s*'ADJACENT_OWNED',\s*'PARTNER_POPULATION',\s*0\.101,",
        bakers_sql,
    ):
        failures.append("Bakers Stage 3 requires the adjacent Market population transaction")
    return failures


def _stage4_has_started(root: Path) -> bool:
    import yaml
    control = yaml.safe_load((root / "project/specs/tailors/control.yaml").read_text())
    return control["phase_gates"]["stage4"]["status"] in {"implementing", "ready_for_review", "accepted"}


def validate_phase_assertions(
    root: Path,
    phase_id: str,
    implementation: dict[str, Any],
) -> list[str]:
    declared = {
        requirement.get("id")
        for phase in implementation.get("phases", [])
        if phase.get("id") == phase_id
        for requirement in phase.get("requirements", [])
    }
    expected = REQUIREMENTS_BY_PHASE.get(phase_id)
    if expected is None:
        return [f"{phase_id}: no Tailors assertion coverage declaration"]
    failures: list[str] = []
    if declared != expected:
        failures.append(
            f"{phase_id}: assertion coverage drift; missing={sorted(declared - expected)}, "
            f"stale={sorted(expected - declared)}"
        )
    if phase_id not in IMPLEMENTED_ASSERTION_PHASES:
        failures.append(
            f"{phase_id}: executable semantic assertions are still red; implement all "
            "database-row, modifier-graph, replacement, and localization checks before handoff"
        )
        return failures
    if phase_id in {"compatibility", "localization_and_integration"}:
        phase_id = "stage4"  # Foundation also checks optional mappings and City Lights.
    connection, database_failures = _load_phase_database(root)
    failures.extend(database_failures)
    if connection is None:
        return failures
    try:
        failures.extend(_foundation_assertions(root, connection))
        from quarter_checks.qa_regressions import validate_qa_regressions, validate_mechanism_bindings
        failures.extend(validate_qa_regressions(root, connection, phase_id))
        failures.extend(validate_mechanism_bindings(connection, implementation, phase_id))
        if phase_id in {"materials_and_stage2", "stage3", "stage4"}:
            failures.extend(_stage2_assertions(root, connection))
            failures.extend(_shared_service_art_bridge_assertions(root, connection))
        if phase_id in {"stage3", "stage4"}:
            failures.extend(_stage3_assertions(root, connection, implementation))
        if phase_id == "stage4":
            import importlib.util
            path = root / "project/tools/quarter_contracts/quarter_checks/tailors_stage4_assertions.py"
            spec = importlib.util.spec_from_file_location("tailors_stage4_assertions", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            failures.extend(module.validate(root, connection, implementation))
    finally:
        connection.close()
    return failures
