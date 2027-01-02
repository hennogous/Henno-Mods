"""Quarter-owned inputs to the shared governor processors, checked before handoff."""
from contextlib import closing
import re
import sqlite3

from sql_architecture import statements, write_table


# Wholesale sources join the Stage 2 purchase to the Stage 3 physical supply
# modifier. A Stage 2 channel on its own would fail the late route reader.
PHASES = {
    "materials_and_stage2": {"PUTTING_OUT_SYSTEM"},
    "stage3": {"WHOLESALE_TRADE", "REGIONAL_MARKETS"},
    "stage4": {"PUTTING_OUT_SYSTEM", "GREAT_EXHIBITIONS"},
}


def contract_errors(implementation):
    for phase in PHASES:
        requirements = next((p["requirements"] for p in implementation["phases"]
                             if p["id"] == phase), [])
        for promotion in sorted(PHASES[phase]):
            pattern = "GP.GOVERNOR." + promotion
            entries = [r for r in requirements if pattern in r.get("gameplay_patterns", [])]
            if not entries:
                yield f"{phase}: missing {pattern} requirement"
            elif phase == "stage3":
                text_pattern = "LP.GOVERNOR." + promotion
                if not any(text_pattern in r.get("localization_patterns", []) for r in entries):
                    yield f"{phase}: missing {text_pattern} on {pattern}"
    bindings = implementation.get("mechanism_bindings", {}).get("governor_promotions", {})
    for field in ("regional_benefit", "regional_points", "exhibit"):
        if not str(bindings.get(field) or "").strip():
            yield f"missing governor_promotions.{field}"


# Load authored VALUES only. Generated bits, mirrored requirements and live
# stacking are covered by the transaction tests and in-game scenarios.
TABLES = {
    "csc_quarterflowbuildings", "csc_materialtransactions", "csc_materialtransactionyields",
    "csc_materialtransactionbindings", "csc_traderoutechannels", "csc_traderoutepayoutbindings",
    "csc_buildingtransactions", "buildingmodifiers", "csc_regionalroots",
}


def load_rows(db, text, tables):
    for tokens in statements(text):
        if write_table(tokens) in tables and any(t.group().upper() == "VALUES" for t in tokens):
            db.execute(text[tokens[0].start():tokens[-1].end()])


def phase_errors(root, implementation, phase):
    if phase not in PHASES:
        return

    def source(name):
        return (root / implementation["planned_outputs"][name]).read_text(encoding="utf-8-sig")

    key = implementation["quarter"].upper()
    bindings = implementation["mechanism_bindings"]
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript(source("shared_economy_schema"))
        db.execute("CREATE TABLE BuildingModifiers(BuildingType, ModifierId)")
        load_rows(db, source("core"), TABLES - {"csc_regionalroots"})
        core_legs = set(db.execute("SELECT ChannelId, LegKey FROM CSC_TradeRoutePayoutBindings"))
        load_rows(db, source("gold"), {"csc_materialtransactionyields", "csc_materialtransactionbindings",
                                       "csc_traderoutepayoutbindings"})
        if phase == "stage3":
            db.execute("CREATE TABLE CSC_RegionalRoots(Industry, Benefit, Points)")
            db.execute("CREATE TABLE Modifiers(ModifierId, ModifierType, OwnerRequirementSetId, "
                       "SubjectRequirementSetId, RunOnce, Permanent)")
            db.execute("CREATE TABLE RequirementSetRequirements(RequirementSetId, RequirementId)")
            load_rows(db, source("core"), {"modifiers", "requirementsetrequirements"})
            load_rows(db, source("regional_effects"), {"csc_regionalroots"})
        yield from declaration_errors(db, key, phase, bindings, core_legs)
        if phase == "stage4":
            tag = "LOC_CSC_EXHIBIT_" + key
            labels = re.findall(r"^## " + tag + r"[ \t]*\n([^\n]+)", source("exhibit_names_source"), re.M)
            if labels != [bindings["governor_promotions"]["exhibit"]]:
                yield f"Great Exhibitions: expected one matching {tag} in shared text"


def declaration_errors(db, key, phase, bindings, core_legs):
    flows = {stage: {row[0] for row in db.execute(
        "SELECT BuildingType FROM CSC_QuarterFlowBuildings WHERE QuarterKey=? AND Stage=?", (key, stage)
    )} for stage in (2, 3, 4)}
    stage = {"materials_and_stage2": 2, "stage3": 3, "stage4": 4}[phase]
    if not flows[stage]:
        yield f"{key}: no Stage {stage} flow producer"

    if stage in (2, 4):
        material = "BASE" if stage == 2 else "SPEC"
        for producer in sorted(flows[stage]):
            legs = set(db.execute("""
                SELECT Y.LegKey, Y.Recipient FROM CSC_MaterialTransactions T
                JOIN CSC_MaterialTransactionYields Y USING (TransactionId)
                JOIN CSC_MaterialTransactionBindings B USING (TransactionId, LegKey)
                WHERE T.QuarterKey=? AND T.ProducerBuildingType=? AND T.MaterialClass=?
            """, (key, producer, f"CLASS_CSC_{key}_{material}")))
            required = {("INPUT_ORDINARY", "PRODUCER"), ("RETURN_PRODUCTION_ORDINARY", "IMPROVEMENT"),
                        ("RETURN_GOLD_ORDINARY", "IMPROVEMENT")}
            if required - legs:
                yield f"Putting-Out System: {producer} missing bound {material} legs {sorted(required - legs)}"
        if stage == 2:
            return
        expected = set(bindings["material_producer_returns"]["participants"])
        if flows[2] | flows[4] != expected:
            yield "Putting-Out System: flow producers differ from material participants"

    channels = db.execute("""
        SELECT ChannelId, ProducerBuildingType, RequireProducerBuilding FROM CSC_TradeRouteChannels
        WHERE QuarterKey=? AND DomesticPlayerProperty IS NULL
    """, (key,)).fetchall()
    if stage == 4:
        for producer in sorted(flows[4]):
            if not any(row[1] == producer for row in channels):
                yield f"Great Exhibitions: missing specialty channel for {producer}"
        return

    if sum(row[1] in flows[3] for row in channels) != 1:
        yield "Wholesale Trade: expected one ordinary Stage 3 supply channel"
    for producer in sorted(flows[2]):
        matches = [(channel, required) for channel, building, required in channels if building == producer]
        if len(matches) != 1 or matches[0][1] != 1:
            yield f"Wholesale Trade: expected one producer-required channel for {producer}"
            continue
        channel = matches[0][0]
        legs = {(leg, recipient, (channel, leg) in core_legs) for leg, recipient in db.execute(
            "SELECT LegKey, Recipient FROM CSC_TradeRoutePayoutBindings WHERE ChannelId=?", (channel,))}
        if legs != {("IMPORT_YIELD", "ORIGIN", True), ("EXPORT_PRODUCTION", "DESTINATION", True),
                    ("EXPORT_GOLD", "DESTINATION", False)}:
            yield f"Wholesale Trade: wrong core or Gold companion payouts for {channel}"

    customers = {row[0] for row in db.execute("""
        SELECT TransactionId FROM CSC_BuildingTransactions T JOIN CSC_QuarterFlowBuildings F
        ON F.QuarterKey=T.QuarterKey AND F.BuildingType=T.SourceBuildingType
        WHERE T.QuarterKey=? AND F.Stage=3 AND SpatialRule='ADJACENT_OWNED'
        AND QuantityKind='PARTNER_POPULATION'
    """, (key,))}
    if customers != set(bindings["customer_population_sales"]["participants"]):
        yield "Regional Markets: Stage 3 sales differ from declared population customers"
    gov = bindings["governor_promotions"]
    pair = gov["regional_benefit"], gov["regional_points"]
    rows = db.execute("SELECT Benefit, Points FROM CSC_RegionalRoots WHERE Industry=?", (key,))
    if rows.fetchall() != [pair] or pair[0] == pair[1]:
        yield "Regional Markets: register both Stage 3 reward attachments once in CSC_RegionalRoots"

    # The compiler copies the benefit gates onto both effects and removes
    # the customer test by exact ID. A renamed test would silently block
    # remote sellers that have no adjacent customer of their own.
    gates = db.execute("""
        SELECT BuildingType, OwnerRequirementSetId, SubjectRequirementSetId
        FROM BuildingModifiers JOIN Modifiers USING (ModifierId)
        WHERE ModifierId IN (?, ?)
    """, pair).fetchall()
    if len(gates) != 2 or gates[0] != gates[1] or gates[0][0] not in flows[3]:
        yield "Regional Markets: both rewards must share a Stage 3 producer and gates"
    elif not db.execute("""
        SELECT 1 FROM RequirementSetRequirements WHERE RequirementSetId=? AND RequirementId=?
    """, (gates[0][1], f"REQ_CSC_{key}_HAS_ADJ_STAGE_3_SERVICE_CUSTOMER")).fetchone():
        yield "Regional Markets: missing removable customer requirement on producer"
