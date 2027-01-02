"""Check reviewed player rules against the merged gameplay actions, offline."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MOD = ROOT / "Civ Supply Chains"
SPECS = ROOT / "project/specs/gameplay"
QUARTERS = ("BAKERS", "TAILORS", "APOTHECARIES")


def read(path):
    return path.read_text(encoding="utf-8-sig")


def expect(label, actual, expected):
    if actual != expected:
        raise ValueError(f"{label}: expected {expected!r}, found {actual!r}")


def plain(text):
    text = re.sub(r"\[ICON_\w+\]", "", text)
    return " ".join(text.replace("**", "").replace("’", "'").split())


def published_row(md, column, name):
    """Compare cell values, allowing optional emphasis and table padding."""
    matches = []
    for line in md.splitlines():
        if "|" not in line:
            continue
        # A wiki link can contain a pipe. Keep the final cell intact.
        cells = line.strip().strip("|").split("|", column + 1)
        if len(cells) > column + 1 and plain(cells[column]).strip("*_") == plain(name):
            matches.append(cells)
    expect(name + " table rows", len(matches), 1)
    return matches[0]


# Compare the facts shared by an objective or ability and its in-game tooltip.
# Ignore prose, punctuation and order. Keep repeated awards and pair each
# amount with its yield so a swap of two different yields still fails.
TERMS = re.compile(
    r"(?<!\w)[+−-]?\d+(?:\.\d+)?%?(?: (?:Food|Gold|Science|Culture|Production|Faith|Tourism))?"
    r"|\b(?:Trade Route capacity|Trade Routes?|international|domestic|origin|destination|Standard speed|Eureka"
    r"|Steam Power|Chemistry|Medicine|Caravel|Naval Melee|Medic|functioning|supplied|adjacent"
    r"|Ancient Walls|Water Mills?|Wind Mills?|Granary|Granaries|Lighthouse|Textile Workshops?"
    r"|Fashion House|Amphitheater|Alchemist|University|Herbalists?|Specialty Material"
    r"|Apothecary|Bakery|Café|Bakers' Quarter|Tailors' Quarter|Apothecaries' Quarter"
    r"|Harbor|Encampment|Commercial Hub|City Center|Campus|supply chains?|cities|Quarters?"
    r"|different|same|improved|not|without|no|food|goods)\b",
    re.I,
)


def facts(text):
    return sorted(term.casefold() for term in TERMS.findall(plain(text)))


def localized():
    entries = {}
    for stem in ("CSC_ALL", "CSC_GreatPeople", "ModSupport_6T", *("CSC_" + q for q in QUARTERS)):
        source = read(ROOT / f"project/localization/{stem}_TEXT.md")
        entries.update(re.findall(r"^## (LOC_\w+)\n+([^\n]+)", source, re.M))
    return entries


def actions():
    manifest = json.loads(read(ROOT / "project/modbuddy/CivSupplyChains.actions.json"))
    criteria = {c["attributes"]["id"]: c["children"] for c in manifest["blocks"]["actionCriteria"]}
    expect("Extended Eras mod", criteria["ModSupport_ExtendedEras"],
           [{"tag": "ModInUse", "text": "9388ec5d-e6c3-4314-95d4-ffa47046947d"}])
    rows = manifest["blocks"]["inGameActions"]
    expect("unique action IDs", len({a["id"] for a in rows}), len(rows))
    by_id = {a["id"]: a for a in rows}
    apothecaries = next(a for a in rows if "Data/CSC_Q_APOTHECARIES.sql" in a.get("files", []))
    for path in ("CSC_EngineeringEureka", "CSC_ResearchBoosts", "CSC_KilicAli", "HistoricMoments/CSC_SplendidQuarters",
                 "TradeRoutes/CSC_TradeRouteInteractions_Gameplay"):
        a = by_id[path.split("/")[-1]]
        expect(path, a["type"], "AddGameplayScripts")
        expect(path, a["files"], [f"Lua_UI/{path}.lua"])
        expect(path, a.get("criteria", []), ["NoGrandEras"] if "Engineering" in path else [])
    order = {k: int(a["properties"]["LoadOrder"]) for k, a in by_id.items()
             if "LoadOrder" in a.get("properties", {})}
    for sequence in [
        ("CSC_BuildingTransactionProcessor", "CSC_Pantheons"),
        ("CSC_AdjacencyProcessor", "CSC_AdjacencyPolicies", "CSC_AdjacencyModifiers"),
        ("CSC_AdjacencyPolicies", "ModSupport_6T", "ModSupport_6T_ExtendedEras", "CSC_ResearchObjectives"),
        (apothecaries["id"], "CSC_GreatPeople", "CSC_BuildingTransactionProcessor", "ModSupport_6T", "CSC_TradeRouteProcessor"),
        ("CSC_StandardResearchObjectives", "CSC_ResearchObjectives"),
    ]:
        for first, last in zip(sequence, sequence[1:]):
            expect(f"{first} loads before {last}", order[first] < order[last], True)
    return sorted(rows, key=lambda a: order.get(a["id"], 0))


def populate(db, grand, rows, extended=False):
    db.executescript(read(HERE / "fixture.sql"))
    if grand:
        db.executescript(read(HERE / "grand_eras.sql"))
    # Exercise fractional rounding, Mill steps and a reciprocal rule which
    # must not be doubled by the receiving Quarter's card.
    for q in QUARTERS:
        district = f"DISTRICT_CSC_{q}_QUARTER"
        db.execute("INSERT INTO Districts VALUES (?)", (district,))
        for key, kind, owner, rings, amount, yield_type in [
            ("BASE", "FROM_RINGS_TYPETAG_RESOURCE", "DistrictModifiers", 1, 1, "PRODUCTION"),
            ("CUSTOMER", "FROM_RINGS_TYPETAG_DISTRICT", "DistrictModifiers", 1, 2, "GOLD"),
            ("RETURN", "FROM_RINGS_TYPETAG_DISTRICT", "DistrictModifiers", 1, 1, "FOOD"),
            ("RIVER", "FROM_RIVER_CROSSING", "DistrictModifiers", 1, 0.5, "PRODUCTION"),
            ("MILL", "LOCAL", "BuildingModifiers", 0, 1, "GOLD"),
        ]:
            if key == "MILL" and q != "BAKERS":
                continue
            rule = q + "_" + key
            if key == "MILL":
                db.execute("INSERT INTO CSC_AdjacencyUnitSteps VALUES (?)", (rule,))
            db.execute("INSERT INTO CSC_AdjacencyRules VALUES (?,?,?,?,?,?,NULL,?,?,?)",
                       (rule, district, "Return" if key == "RETURN" else "SelfBonus", owner,
                        kind, rings, rings, "YIELD_" + yield_type, amount))
    required = {
        "Data/CSC_Eurekas.sql": ["NoGrandEras"],
        "Data/CSC_StandardResearchBoosts.sql": ["NoGrandEras"],
        "Data/CSC_ResearchBoosts.sql": [], "Data/CSC_Policies.sql": [],
        "Data/CSC_IndustryPolicyEffects.sql": [],
        "Data/CSC_GreatPeople.sql": [], "Data/CSC_FirstService.sql": [],
        "Data/CSC_Pantheons.sql": [], "ModSupport/ModSupport_6T.sql": ["ModSupport_6T"],
        "ModSupport/ModSupport_6T_ExtendedEras.sql": ["ModSupport_6T", "ModSupport_ExtendedEras"],
        "Lua_UI/Adjacencies/CSC_AdjacencyModifiers.sql": [],
        **{f"Data/CSC_Q_{q}.sql": [] for q in QUARTERS},
    }
    loaded = set()
    enabled = {"ModSupport_6T" if grand else "NoGrandEras"}
    if extended:
        enabled.add("ModSupport_ExtendedEras")
    # Replay the last external boost update before CSC restores Spinning Wheel.
    # Grand Eras reapplies Extended Eras' percentage after migrating its tree.
    reset_order = 14000 if grand else 999
    pending_reset = extended
    for action in rows:
        if pending_reset and int(action["properties"]["LoadOrder"]) > reset_order:
            db.execute("UPDATE Boosts SET Boost = 25")
            pending_reset = False
        for path in action.get("files", []):
            if path not in required or action["type"] != "UpdateDatabase":
                continue
            expect(path + " criteria", action.get("criteria", []), required[path])
            expect(path + " duplicate", path in loaded, False)
            loaded.add(path)
            if not enabled.issuperset(required[path]):
                continue
            sql = read(MOD / path)
            # Project just the Moment inserts and the final policy payout
            # pass. Full Quarter and adjacency compilation have their own tests.
            if path.startswith("Data/CSC_Q_"):
                sql = "\n".join(re.findall(r"INSERT (?:OR IGNORE )?INTO Moments\s+[^;]*;", sql, re.I))
            elif path.endswith("CSC_AdjacencyModifiers.sql"):
                sql = sql[sql.index("INSERT INTO CSC_AdjacencyPolicyReturns"):]
            try:
                db.executescript(sql)
            except sqlite3.Error as error:
                raise ValueError(f"{path}: {error}") from error
    expect("registered database files", set(required) - loaded, set())


def values(db, query, *params):
    return [row[0] for row in db.execute(query, params)]


def args(db, key):
    return dict(db.execute("SELECT Name,Value FROM ModifierArguments WHERE ModifierId=?", (key,)))


def pantheons(db, spec, md, loc, grand):
    expect("Pantheon Quarters", sorted(spec["beliefs"]), sorted(QUARTERS))
    expect("belief roster", set(values(db, "SELECT BeliefType FROM Beliefs")),
           {"BELIEF_CSC_" + q for q in spec["beliefs"]})
    expect("Faith on page", f"+{spec['faith_per_tile']} Faith" in plain(md), True)
    for q, name in spec["beliefs"].items():
        belief = "BELIEF_CSC_" + q
        expect(name, loc["LOC_" + belief + "_NAME"], name)
        row = published_row(md, 0, name)
        expect(name + " materials", row[-1].strip().startswith(f"[[design/materials#{q.lower()}|"), True)
        [(attach, gate)] = db.execute("""SELECT ModifierId,SubjectRequirementSetId FROM Beliefs
            JOIN BeliefModifiers USING(BeliefType) JOIN Modifiers USING(ModifierId)
            WHERE BeliefType=? AND BeliefClassType='BELIEF_CLASS_PANTHEON'
            AND ModifierType='MODIFIER_ALL_CITIES_ATTACH_MODIFIER'""", (belief,))
        expect(name, gate, "CITY_FOLLOWS_PANTHEON_REQUIREMENTS")
        description = plain(loc["LOC_" + belief + "_DESCRIPTION"])
        expect(name + " localized bonus", description,
               f"+{spec['faith_per_tile']} Faith from tiles with Base or Specialty Materials for the {q.title()}' Quarter.")
        payout = args(db, attach)["ModifierId"]
        expect(name, args(db, payout), {"Amount": spec["faith_per_tile"], "YieldType": "YIELD_FAITH"})
        checks = values(db, """SELECT RequirementId FROM Modifiers
            JOIN RequirementSets ON RequirementSetId=SubjectRequirementSetId
            JOIN RequirementSetRequirements USING(RequirementSetId)
            WHERE ModifierId=? AND RequirementSetType='REQUIREMENTSET_TEST_ANY'
            AND ModifierType='MODIFIER_CITY_PLOT_YIELDS_ADJUST_PLOT_YIELD'""", payout)
        expect(name, sorted(checks), sorted(f"REQ_CSC_{q}_PLOT_HAS_MATERIAL_{m}" for m in spec["materials"]))


def policies(db, spec, md, loc, grand):
    surplus = spec["surplus_logistics"]
    food, growth = surplus["domestic_food"], surplus["growth_percent"]
    promotion = "GOVERNOR_PROMOTION_RESOURCE_MANAGER_SURPLUS_LOGISTICS"
    expect("Surplus Logistics effects", sorted(values(db,
           "SELECT ModifierId FROM GovernorPromotionModifiers WHERE GovernorPromotionType=?", promotion)),
           ["SURPLUS_LOGISTICS_EXTRA_GROWTH", "SURPLUS_LOGISTICS_TRADE_ROUTE_FOOD"])
    expect("Surplus Logistics domestic Food", args(db, "SURPLUS_LOGISTICS_TRADE_ROUTE_FOOD"),
           {"Amount": food, "YieldType": "YIELD_FOOD", "Domestic": 1})
    expect("Surplus Logistics Growth", args(db, "SURPLUS_LOGISTICS_EXTRA_GROWTH"), {"Amount": growth})
    tooltip = plain(loc["LOC_" + promotion + "_DESCRIPTION"])
    for term in (f"+{food} Food", f"+{growth}% Growth", "Domestic Trade Routes"):
        expect("Surplus Logistics tooltip " + term, term in tooltip, True)
    expect("promotion benefits", dict(db.execute("""SELECT GovernorPromotionType,Value
        FROM GovernorPromotionModifiers JOIN ModifierArguments USING(ModifierId) WHERE Name='Key'""")),
        {"GOVERNOR_PROMOTION_" + k: v for k,v in spec["governors"].items()})
    for key, prop in spec["governors"].items():
        promo = "GOVERNOR_PROMOTION_" + key
        expect("replacement " + key, values(db, "SELECT ModifierId FROM GovernorPromotionModifiers WHERE GovernorPromotionType=?", promo), ["MOD_" + prop])
        name = loc["LOC_" + promo + "_NAME"]
        expect(name + " description", bool(loc["LOC_" + promo + "_DESCRIPTION"]), True)
        published_row(md, 1, name)
    for table in ("BuildingModifiers", "ImprovementModifiers"):
        expect("remove Renewable Subsidizer power from " + table, values(db,
               f"SELECT ModifierId FROM {table} WHERE ModifierId GLOB 'MERCHANT_RENEWABLE_ENERGY_*'"), [])
    tourism = list(db.execute("""SELECT P.Value, CAST(A.Value AS INTEGER) FROM TraitModifiers T
        JOIN Modifiers M USING(ModifierId) JOIN ModifierArguments A USING(ModifierId)
        JOIN RequirementSetRequirements R ON R.RequirementSetId=M.SubjectRequirementSetId
        JOIN RequirementArguments P USING(RequirementId)
        WHERE T.TraitType='TRAIT_LEADER_MAJOR_CIV' AND M.ModifierType='MODIFIER_PLAYER_DISTRICTS_ADJUST_TOURISM_CHANGE'
        AND M.ModifierId LIKE 'MOD_CSC_CARD_EXHIBITION_%' AND P.Name='PropertyName' AND A.Name='Amount'"""))
    expect("Great Exhibitions local Tourism", sorted(tourism),
           sorted((f"CSC_EXHIBITED_GOODS_BIT_{1<<i}", 5 * (1<<i)) for i in range(8)))
    expect("no legacy Production multiplier", values(db,
           "SELECT ModifierId FROM Modifiers WHERE ModifierId GLOB 'MOD_CSC_*_CREDIT_BIT_*'"), [])
    expect("Regional Markets reach", "2 tiles" in loc[
           "LOC_GOVERNOR_PROMOTION_MERCHANT_TAX_COLLECTOR_DESCRIPTION"], True)
    expect("policy cards", set(values(db, "SELECT PolicyType FROM Policies")),
           {"POLICY_CSC_" + k for k in spec["industry"]})
    industry = spec["industry"]
    for key, card in industry.items():
        policy = "POLICY_CSC_" + key
        unlock = card.get("grand_eras", card["unlock"]) if grand else card["unlock"]
        slot = "SLOT_" + card.get("slot", "ECONOMIC")
        expect(policy, list(db.execute("""SELECT COALESCE(PrereqCivic,PrereqTech),GovernmentSlotType
            FROM Policies WHERE PolicyType=? AND (PrereqCivic IS NULL) != (PrereqTech IS NULL)""", (policy,))),
            [(unlock, slot)])
        name = loc["LOC_" + policy + "_NAME"]
        row = published_row(md, 0, name)
        published_unlock = plain(row[-1].split("|", 1)[0])
        expect(name, unlock.split("_", 1)[1].removeprefix("6T_").replace("_", " ").title() in published_unlock, True)
        expect(name + " description", bool(loc["LOC_" + policy + "_DESCRIPTION"]), True)
        actual = {}
        for modifier in values(db, "SELECT ModifierId FROM PolicyModifiers WHERE PolicyType=?", policy):
            payout = args(db, modifier)
            if "ModifierId" in payout:
                payout = args(db, payout["ModifierId"])
            actual[modifier.removeprefix("MOD_CSC_CARD_")] = (int(payout["Amount"]), payout.get("YieldType"))
        if key == "RURAL_CRAFTS":
            expected = {}
            for material, buyer in [("GRAIN", "MILL"), ("FIBRE", "WORKSHOP"), ("HERBS", "HERBALIST"), ("SPEC", "CAFE")]:
                for n in range(1, 8):
                    step = f"CRAFT_{material}_{n}"
                    expected[step] = (card["production"], "YIELD_PRODUCTION")
                    gates = values(db, """SELECT RequirementId FROM Modifiers
                        JOIN RequirementSetRequirements ON RequirementSetId=SubjectRequirementSetId
                        WHERE ModifierId=?""", "MOD_CSC_CARD_" + step)
                    expect(step + " seller requirements", set(gates),
                           {material + "_MATERIAL", f"REQ_CSC_CARD_{buyer}_CSC_BUYERS_{n}"})
        elif key == "JOURNEYMEN":
            expected = {f"WORKER_YIELD_{y.upper()}_{1<<i}": (card[y] * (1<<i), "YIELD_" + y.upper())
                        for y in ("production", "gold") for i in range(8)}
        elif key == "MARKET_RIGHTS":
            expected = {f"MARKET_{n+1}": (card["amenities"], None) for n in range(card["cap"])}
        elif key == "GUILD_CHARTERS":
            expected = {f"GUILD_{kind}_DISTRICT_CSC_{q}_QUARTER": (card["percent"], None)
                        for q in QUARTERS for kind in ("BUILDING","DISTRICT")}
        elif key == "INDUSTRIAL_SCHOOLS":
            recipients = dict(db.execute("""SELECT P.ModifierId, B.Value FROM PolicyModifiers P
                JOIN Modifiers R ON R.ModifierId=P.ModifierId
                JOIN ModifierArguments A ON A.ModifierId=R.ModifierId AND A.Name='ModifierId'
                JOIN Modifiers M ON M.ModifierId=A.Value
                JOIN ModifierArguments B ON B.ModifierId=M.ModifierId AND B.Name='BuildingType'
                WHERE P.PolicyType=? AND R.ModifierType='MODIFIER_CSC_PLAYER_DISTRICTS_ATTACH_MODIFIER'
                AND M.ModifierType='MODIFIER_BUILDING_YIELD_CHANGE'""", (policy,)))
            expect("school recipients", recipients, {
                f"MOD_CSC_CARD_SCHOOL_{material}_{1<<i}": building
                for material, building in db.execute("SELECT TransactionId,ProducerBuildingType FROM CSC_MaterialTransactions")
                for i in range(5)})
            expected = {f"SCHOOL_{material}_{1<<i}": (card["main"] * (1<<i), y)
                        for material, y in db.execute("SELECT TransactionId,YieldType FROM CSC_MaterialTransactionYields")
                        for i in range(5)}
        elif key == "NATIONAL_MARKET":
            # Eligibility lives in the common route evaluator. No additive payments.
            expected = {}
        elif key == "MECHANICS_INSTITUTES":
            expected = {f"INSTITUTE_{1<<i}": (card["science"] * (1<<i), "YIELD_SCIENCE") for i in range(8)}
        else:
            raise ValueError(f"Unknown policy {key}")
        expect(policy + " payouts", actual, expected)
    expect("no industry adjacency cards", values(db, "SELECT RuleId FROM CSC_QuarterAdjacencyCards"), [])


def boosts(db, spec, md, loc, grand, extended=False):
    tree = "grand_eras" if grand else "standard"
    expected = spec["both"] | spec[tree]
    actual = list(db.execute("""SELECT COALESCE(TechnologyType,CivicType),TriggerDescription,BoostClass,
          BuildingType,NumItems,Boost FROM Boosts WHERE TriggerDescription LIKE 'LOC_CSC_%'"""))
    expect(tree + " research", sorted(r[0] for r in actual), sorted(expected))
    producers = {}
    objectives = {}
    for line in md.splitlines():
        if line.startswith("|"):
            cells = [plain(c) for c in line.strip().strip("|").split("|")]
            if len(cells) == 2:
                objectives.setdefault(cells[0], []).append(facts(cells[1]))
    for kind, tag, method, building, count, amount in actual:
        suffix = kind.split("_", 1)[1]
        rule = expected[kind]
        expect(kind, tag, "LOC_CSC_" + suffix + "_TRIGGER")
        display = suffix.removeprefix("6T_").replace("_", " ").title().replace("Opera Ballet", "Opera and Ballet")
        expect(kind + " objective", objectives.get(display), [facts(loc[tag])])
        default = 50 if suffix == "6T_ALCHEMY" else 40
        expect(kind + " boost", amount, spec["extended_eras_percent"] if extended else default)
        if "building" in rule:
            trigger = "CONSTRUCT_BUILDING" if suffix == "CONSTRUCTION" else "HAVE_X_BUILDINGS"
            expect(kind, (method, building, count), ("BOOST_TRIGGER_" + trigger, "BUILDING_" + rule["building"], rule["count"]))
        else:
            expect(kind, (method, building, count), ("BOOST_TRIGGER_NONE_LATE_GAME_CRITICAL_TECH", None,
                                                      rule.get("completed_quarters", 1)))
        if "producers" in rule:
            producers[suffix] = rule
        elif "stage_2" in rule:
            for q, buildings in rule["stage_2"].items():
                producers["GUILDS_" + q] = {
                    "producers": [q + "_" + b for b in buildings],
                    "requirements": [q + "_ADJ_PLOT_HAS_IMPROVED_BASE"],
                }
    attached = list(db.execute("SELECT ModifierId,BuildingType FROM BuildingModifiers"))
    expect("active boost producers", sorted(attached), sorted(
        ("MOD_CSC_BOOST_" + k, "BUILDING_CSC_" + b) for k, item in producers.items() for b in item["producers"]))
    for key, rule in producers.items():
        mod = "MOD_CSC_BOOST_" + key
        expect(key, args(db, mod), {"Amount": 1, "Key": "CSC_BOOST_" + key})
        # The 6T Herbalist reuses the Alchemist's complete material set directly.
        if key == "6T_ALCHEMY":
            expect(key, values(db, "SELECT OwnerRequirementSetId FROM Modifiers WHERE ModifierId=?", mod),
                   ["REQSET_CSC_" + rule["requirements"][0]])
            continue
        tests = values(db, """SELECT RequirementId FROM Modifiers
            JOIN RequirementSets ON RequirementSetId=OwnerRequirementSetId
            JOIN RequirementSetRequirements USING(RequirementSetId)
            WHERE ModifierId=? AND RequirementSetType='REQUIREMENTSET_TEST_ALL'""", mod)
        expect(key, sorted(tests), sorted("REQ_CSC_" + r for r in rule["requirements"]))
    expect("Opera and Ballet customer", values(db, """SELECT Value FROM RequirementArguments
        WHERE RequirementId='REQ_CSC_BOOST_ADJ_AMPHITHEATER' AND Name='RequirementSetId'"""),
        ["REQSET_CSC_TAILORS_ADJ_THEATER_AMPHITHEATER"])
    expect("Guilds Stage 2 sources", sorted(spec["both"]["CIVIC_GUILDS"]["stage_2"]), sorted(QUARTERS))
    expect("Guilds distinct industries", spec["both"]["CIVIC_GUILDS"]["distinct_chains"], 2)
    if grand:
        receiver = read(MOD / "Lua_UI/TradeRoutes/CSC_TradeRouteInteractions_Gameplay.lua")
        minimum = expected["TECH_6T_REFRIGERATION"]["distinct_bakers_importers"]
        expect("Refrigeration", f"state.BakersImportingCities >= {minimum} then" in receiver, True)
        expect("Consumerism", expected["CIVIC_6T_CONSUMERISM"]["distinct_imported_chains"], 2)
        expect("Consumerism", "first and first ~= channel.quarter" in receiver, True)


def people(db, spec, md, loc, grand):
    roster = spec["people"]
    prefix = "GREAT_PERSON_INDIVIDUAL_CSC_"
    expect("recruits", sorted(values(db, "SELECT GreatPersonIndividualType FROM GreatPersonIndividuals")),
           sorted(prefix + k for k in roster))
    article = md.split("\n## Supply Chains")[0]
    works = []
    effects = set()
    for key, person in roster.items():
        name = person["name"]
        expect(key, loc["LOC_" + prefix + key + "_NAME"], name)
        expect(name + " biography", all(
            f"LOC_PEDIA_GREATPEOPLE_PAGE_{prefix}{key}_CHAPTER_HISTORY_PARA_{i}" in loc for i in (1, 2)), True)
        expect(name, f"### {name}\n" in md, True)
        role = person["era"].title() + " Great " + person["class"].title()
        expect(name, f"**{name}** *{role}*" in article, True)
        district = person.get("district")
        expect(name, db.execute("""SELECT EraType,GreatPersonClassType,ActionRequiresCompletedDistrictType,
            ActionRequiresOwnedTile,ActionRequiresNoMilitaryUnit,ActionCharges FROM GreatPersonIndividuals
            WHERE GreatPersonIndividualType=?""", (prefix + key,)).fetchone(),
            ("ERA_" + person["era"], "GREAT_PERSON_CLASS_" + person["class"],
             "DISTRICT_" + district if district else None, bool(district and district.startswith("CSC_")),
             person.get("no_military_unit", False), int(bool(district))))
        if district:
            ability = plain(loc[f"LOC_CSC_GP_{key}_ACTIVE"]).replace("(on Standard speed)", "on Standard speed")
            ability = ability.replace("{LOC_CSC_APOTHECARIES_STAGE_4_UNLOCK_NAME}", "Chemistry (Medicine with Grand Eras)")
            entry = article.split(f"**{name}**", 1)[1]
            body = re.split(r"\n(?:[*-] |#|\s*\n)", entry, maxsplit=1)[0]
            expect(name + " ability", facts(body), facts(ability))
            if "clear_naval_radius" in person:
                marker = "BUILDING_CSC_KILIC_ALI_NAVAL_PRESENCE"
                expect(name + " naval exclusion", db.execute("""
                    SELECT BuildingType, PrereqDistrict, Cost, InternalOnly, Pillage
                    FROM GreatPersonIndividuals JOIN Buildings ON BuildingType=ActionRequiresMissingBuildingType
                    JOIN Buildings_XP2 USING(BuildingType) WHERE GreatPersonIndividualType=?""",
                    (prefix + key,)).fetchone(), (marker, "DISTRICT_CITY_CENTER", 0, 1, 0))
                for text in (body, ability):
                    expect(name + " clear waters", bool(re.search(
                        rf"\bno naval units within {person['clear_naval_radius']} tiles\b", plain(text), re.I)), True)
        links = {}
        for effect in person.get("effects", []):
            native = effect.startswith("GREATPERSON_")
            mod = effect if native else "MOD_CSC_GP_" + effect
            details = {} if native else dict(spec["effects"][effect])
            target = details.pop("target", "PLAYER" if native else "DISTRICT_IN_TILE")
            links[mod] = "GREAT_PERSON_ACTION_ATTACHMENT_TARGET_" + target
            if native:
                continue
            effects.add(effect)
            gate = details.pop("requires", None)
            if "building" in details:
                details["BuildingType"] = "BUILDING_" + details.pop("building")
                details["type"] = "PLAYER_CITIES_ADJUST_BUILDING_YIELD_CHANGE"
            kind = "MODIFIER_" + details.pop("type")
            expect(effect, db.execute("SELECT ModifierType,SubjectRequirementSetId FROM Modifiers WHERE ModifierId=?",
                                      (mod,)).fetchone(), (kind, "REQSET_CSC_GP_" + gate if gate else None))
            if grand and effect in spec["grand_eras"]:
                details["TechType"] = spec["grand_eras"][effect]
            expect(mod, args(db, mod), details)
        expect(name + " targets", dict(db.execute("""SELECT ModifierId, AttachmentTargetType FROM
            GreatPersonIndividualActionModifiers WHERE GreatPersonIndividualType=?""", (prefix + key,))), links)
        for i, title in enumerate(person.get("works", []), 1):
            work = f"GREATWORK_CSC_{key}_{i}"
            expect(work, loc["LOC_" + work + "_NAME"], title)
            expect(work, f"*{title}*" in article, True)
            works.append((work, prefix + key, "GREATWORKOBJECT_PORTRAIT", spec["portraits"]["tourism"],
                          "YIELD_CULTURE", spec["portraits"]["culture"]))
    yields = spec["portraits"]
    expect("portrait yields", f"+{yields['culture']} Culture and +{yields['tourism']} Tourism" in plain(md), True)
    expect("unassigned effects", set(spec["effects"]) - effects, set())
    expect("Great Works", sorted(db.execute("""SELECT GreatWorkType,GreatPersonIndividualType,
        GreatWorkObjectType,Tourism,YieldType,YieldChange FROM GreatWorks JOIN GreatWork_YieldChanges USING(GreatWorkType)""")),
        sorted(works))
    for gate in ("BAKERS_CITY", "EVANS_BAKERY", "EVANS_CAFE"):
        condition = {"DistrictType": "DISTRICT_CSC_BAKERS_QUARTER"} if gate == "BAKERS_CITY" else {
            "BuildingType": "BUILDING_CSC_BAKERS_" + gate.split("_")[1], "MustBeFunctioning": 1}
        expect(gate, dict(db.execute("""SELECT Name,Value FROM RequirementSetRequirements
            JOIN RequirementArguments USING(RequirementId) WHERE RequirementSetId=?""", ("REQSET_CSC_GP_" + gate,))), condition)
    medicine = spec["domestic_medicine"]
    expect("domestic medicine", db.execute("""SELECT ProducerBuildingType, SupplyModifierId, DomesticPlayerProperty
        FROM CSC_TradeRouteChannels WHERE ChannelId='GP_GENROKU'""").fetchone(),
        ("BUILDING_CSC_" + medicine["producer"], "MEDICINE_SUPPLY", "CSC_GP_GENROKU_ACTIVE"))
    for end in ("origin", "destination"):
        [mod] = values(db, "SELECT ModifierId FROM CSC_TradeRoutePayoutBindings WHERE Recipient=?", end.upper())
        expect(end, args(db, mod)["YieldType"], "YIELD_" + medicine[end])
        expect(end, args(db, mod)["Amount"], medicine["amount"])


def moments(db, spec, md, loc, grand):
    expect("Moment Quarters", sorted(spec["quarters"]), sorted(QUARTERS))
    expected = {}
    for name in ("first_service", "splendid", "thriving"):
        item = spec[name]
        for q in ([""] if item["scope"] == "civilization" else spec["quarters"]):
            key = "MOMENT_CSC_" + name.upper() + ("_" + q if q else "")
            expected[key] = item["score"]
            expect(key, "LOC_" + key + "_DESCRIPTION" in loc, True)
    for label, key in (("First Service", "first_service"), ("Splendid Quarter", "splendid"), ("Thriving Quarter", "thriving")):
        section = md.split("### " + label + "\n", 1)[1].split("### ", 1)[0]
        expect(label + " published score", f"+{spec[key]['score']} Era Score" in plain(section), True)
    expect("Era Score", dict(db.execute("SELECT MomentType,EraScore FROM Moments")), expected)
    expect("maximum per civilization", sum(expected.values()), spec["maximum_score"])
    expect("maximum published", f"{spec['maximum_score']} Era Score" in plain(md), True)
    script = read(MOD / "Lua_UI/HistoricMoments/CSC_SplendidQuarters.lua")
    threshold = spec["splendid"]["minimum_at_completion"]
    expect("published threshold", f"+{threshold} Production and Gold" in plain(md), True)
    expect("Splendid minimum", f"if total < {threshold} then" in script, True)
    expect("Splendid adjacency", sorted(re.findall(r'rule.YieldType == "YIELD_(\w+)"', script)),
           sorted(spec["splendid"]["yields"]))
    art = read(MOD / "Lua_UI/ArtProperties/CSC_ArtProperties.lua")
    stages = spec["thriving"]["simultaneous_stages"]
    expect("Thriving stages", stages, [2, 3, 4])
    expect("Thriving simultaneous", f"checkServices(group.Quarter, pCity, activeStages == {len(stages)})" in art, True)


CHECKS = {"pantheons": pantheons, "boosts": boosts, "policies": policies,
          "great-people": people, "historic-moments": moments}


def validate(names):
    cases = {}
    for name in names:
        spec = yaml.safe_load(read(SPECS / (name + ".yaml")))
        expect(name, spec["source"], f"design/gameplay/{name}.md")
        md = read(ROOT / spec["source"])
        cases[name] = spec, md
    loc = localized()
    rows = actions()
    for grand in (False, True):
        with closing(sqlite3.connect(":memory:")) as db:
            populate(db, grand, rows)
            tree = "Grand Eras" if grand else "standard"
            for name, (spec, md) in cases.items():
                try:
                    CHECKS[name](db, spec, md, loc, grand)
                except (ValueError, KeyError, TypeError, IndexError, sqlite3.Error, StopIteration) as error:
                    raise ValueError(f"{name} ({tree}): {error}") from error
                print(f"PASS {tree}: {name}")
        if "boosts" in cases:
            with closing(sqlite3.connect(":memory:")) as db:
                populate(db, grand, rows, extended=True)
                boosts(db, *cases["boosts"], loc, grand, extended=True)
                print(f"PASS {tree} + Extended Eras: boosts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feature", nargs="?", choices=CHECKS)
    options = parser.parse_args()
    validate([options.feature] if options.feature else CHECKS)
