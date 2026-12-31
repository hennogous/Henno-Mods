"""Compile the Apothecaries contract against an isolated XP2 database copy."""

import hashlib
import re
import sqlite3

import yaml

from quarter_checks.tailors_assertions import (
    _clean_quarter_rows,
    _runtime_database,
    _validate_mapped_resource_pedia,
    _validate_trade_route_yield_presentation,
)


QUARTER = "DISTRICT_CSC_APOTHECARIES_QUARTER"
PREFIX = "BUILDING_CSC_APOTHECARIES_"
PRODUCERS = ["HERBALIST", "APOTHECARY", "ALCHEMIST"]
SERVICES = [
    ("INCENSE_BEARER_FAITH", "HOLY_SITE", "SHRINE", "CIVIC_MYSTICISM", "PROPHET"),
    ("SURGEON_HEALING", "ENCAMPMENT", "ARMORY", "TECH_GUNPOWDER", "GENERAL"),
    ("PHARMACOLOGIST_SCIENCE", "CAMPUS", "UNIVERSITY", "TECH_CHEMISTRY", "SCIENTIST"),
]


def replay(root, db, mode, gold):
    """Clear prior Quarter rows only in memory. Keep the other producers as peers."""
    with sqlite3.connect(_runtime_database().as_uri() + "?mode=ro", uri=True) as source:
        source.backup(db)
    db.create_function("Make_Hash", 1, lambda name: int.from_bytes(
        hashlib.sha256(name.encode()).digest()[:7], "big"))
    _clean_quarter_rows(db, "APOTHECARIES")
    scripts = [
        "Lua_UI/Adjacencies/CSC_AdjacencySchema.sql",
        "Lua_UI/Adjacencies/CSC_AdjacencySources.sql",
        "Data/CSC_Q_ALL_Schema.sql",
        "Data/CSC_Q_ALL_Common.sql",
        "Data/CSC_Q_APOTHECARIES.sql",
    ]
    if mode:
        scripts.append("Data/CSC_Q_APOTHECARIES_MC_MODE.sql")
    if gold:
        scripts.append("Data/CSC_Q_APOTHECARIES_GOLD.sql")
        if mode:
            scripts.append("Data/CSC_Q_APOTHECARIES_MC_MODE_GOLD.sql")
    scripts.extend([
        "Data/CSC_Q_ALL_TransactionProcessor.sql",
        "Lua_UI/Adjacencies/CSC_AdjacencyProcessor.sql",
        "Lua_UI/Notifications_Suk_MCUIS/CSC_UI_DB_Dynamic.sql",
        "Data/CSC_Q_ALL_MaterialHosts.sql",
        "Data/CSC_Q_ALL_TradeRouteReader.sql",
        "ModSupport/ModSupport_SUIA.sql",
    ])
    for path in scripts:
        db.executescript((root / "Civ Supply Chains" / path).read_text(encoding="utf-8-sig"))


def check_kelp(root, db, expect):
    # A disposable feature plus Fish reproduces Oceans without installing a pack.
    # This runs last, after ordinary resource-only checks, on the in-memory copy.
    db.execute("INSERT OR IGNORE INTO Features(FeatureType,Name) VALUES ('FEATURE_SUK_KELP','Kelp')")
    db.execute("INSERT OR IGNORE INTO Resource_ValidFeatures VALUES ('RESOURCE_FISH','FEATURE_SUK_KELP')")
    def projection():
        return {table: set(db.execute("SELECT * FROM " + table)) for table in (
            "CSC_TradeRouteSupplyRequirements", "CSC_TradeRoutePayouts")}

    before = projection()
    patch = root / "Civ Supply Chains/ModSupport/ModSupport_SO_APOTHECARIES.sql"
    db.executescript(patch.read_text(encoding="utf-8-sig"))
    # In game this reader runs after compatibility patches. An unrecognised
    # material gate aborts all channels before any payout rows are written.
    reader = (root / "Civ Supply Chains/Data/CSC_Q_ALL_TradeRouteReader.sql").read_text(encoding="utf-8-sig")
    db.executescript(reader)
    expect("Oceans trade supply and payouts", projection(), before)
    for mutation in (
        "UPDATE Requirements SET Inverse=1 WHERE RequirementId='REQ_CSC_APOTHECARIES_KELP'",
        "UPDATE RequirementSets SET RequirementSetType='REQUIREMENTSET_TEST_ALL' "
        "WHERE RequirementSetId='REQSET_CSC_APOTHECARIES_BASE_OR_KELP'",
        "INSERT INTO RequirementSetRequirements VALUES "
        "('REQSET_CSC_APOTHECARIES_BASE_OR_KELP','REQ_CSC_APOTHECARIES_PLOT_HAS_MATERIAL_SPEC')",
        "INSERT INTO RequirementArguments (RequirementId,Name,Value) VALUES "
        "('REQ_CSC_APOTHECARIES_BASE_RESOURCE','Extra',1)",
    ):
        try:
            db.executescript("BEGIN; " + mutation + ";\n" + reader)
        except sqlite3.IntegrityError as error:
            if str(error) not in ("CHECK constraint failed: Valid = 1", "CHECK constraint failed: CSC_TradeReadChecks"):
                raise
        else:
            expect("Oceans reader rejected " + mutation, False, True)
        finally:
            db.rollback()
    expect("Oceans feature adjacency", db.execute("""
        SELECT YieldChange, MustOwn FROM CSC_AdjacencyRules WHERE DistrictType=?
        AND AdjacencyType='FROM_RINGS_CAO_FEATURE' AND CustomAdjacentObject='FEATURE_SUK_KELP'
        """, (QUARTER,)).fetchall(), [(1, 1)])
    expect("Oceans material alternatives", set(db.execute("""
        SELECT r.RequirementType, a.Value FROM Requirements gate
        JOIN RequirementArguments g ON g.RequirementId=gate.RequirementId AND g.Name='RequirementSetId'
        JOIN RequirementSets s ON s.RequirementSetId=g.Value AND s.RequirementSetType='REQUIREMENTSET_TEST_ANY'
        JOIN RequirementSetRequirements links ON links.RequirementSetId=s.RequirementSetId
        JOIN Requirements r ON r.RequirementId=links.RequirementId
        JOIN RequirementArguments a ON a.RequirementId=r.RequirementId
        WHERE gate.RequirementId='REQ_CSC_APOTHECARIES_PLOT_HAS_MATERIAL_BASE'
        AND gate.RequirementType='REQUIREMENT_REQUIREMENTSET_IS_MET'
        """)), {("REQUIREMENT_PLOT_RESOURCE_TAG_MATCHES", "CLASS_CSC_APOTHECARIES_BASE"),
                ("REQUIREMENT_PLOT_FEATURE_TYPE_MATCHES", "FEATURE_SUK_KELP")})
    expect("Oceans material host", db.execute("""
        SELECT count(*) FROM ImprovementModifiers WHERE ImprovementType='IMPROVEMENT_FISHING_BOATS'
        AND ModifierId='MOD_CSC_APOTHECARIES_BASE_IMPROVEMENT_ATTACH_QUARTER'""").fetchone(), (1,))


def check_materials(root, db, design, expect):
    classes = {"base": "CLASS_CSC_APOTHECARIES_BASE", "specialty": "CLASS_CSC_APOTHECARIES_SPEC"}
    for kind, tag in classes.items():
        required = {r["resource"] for r in design["materials"][kind]["standard"] if not r.get("separate_input")}
        expect(tag, {r[0] for r in db.execute("SELECT Type FROM TypeTags WHERE Tag=?", (tag,))}, required)
    expect("material adjacency", set(db.execute("""
        SELECT SourceTag, SourceFilter, YieldType, YieldChange, AdjacencyType
        FROM CSC_QuarterMaterialAdjacencyConfig WHERE QuarterKey='APOTHECARIES'""")),
        {(tag, "", "YIELD_PRODUCTION", 1, "FROM_RINGS_TYPETAG_RESOURCE") for tag in classes.values()})
    # Replay the optional district tags separately so an active mod in the
    # source database cannot hide a missing compatibility declaration.
    with sqlite3.connect(":memory:") as cl:
        cl.executescript("""
            CREATE TABLE Tags(Tag PRIMARY KEY, Vocabulary);
            CREATE TABLE TypeTags(Type, Tag, PRIMARY KEY(Type,Tag));
            CREATE TABLE ImprovementModifiers(ImprovementType,ModifierId);
        """)
        cl.executescript((root / "Civ Supply Chains/ModSupport/ModSupport_CL.sql").read_text(encoding="utf-8-sig"))
        for district, role in (("DISTRICT_RURALCOMMUNITY", "GOODS_PROVIDER"), ("DISTRICT_COREEXPANSION", "SALES")):
            for tier in "ABC":
                expect(district + tier, {t[0] for t in cl.execute("""
                    SELECT Tag FROM TypeTags WHERE Type=? AND Tag LIKE 'CLASS_CSC_APOTHECARIES_%'
                    """, (district + tier,))}, {"CLASS_CSC_APOTHECARIES_" + role, "CLASS_CSC_APOTHECARIES_SALES_SCIENCE"})


def check_economy(db, mode, gold, expect):
    # Industry and Corporation replace the input but add to the ordinary return.
    for source, role in (("HERBALIST", "BASE"), ("ALCHEMIST", "SPEC")):
        identity = f"CSC_APOTHECARIES_{source}_{role}"
        expected = set()
        tiers = [("ORDINARY", 1)]
        if mode:
            tiers.extend([("INDUSTRY", 2), ("CORPORATION", 3)])
        for tier, amount in tiers:
            expected.add(("INPUT_" + tier, "PRODUCER", "YIELD_SCIENCE", amount))
            for currency in ["PRODUCTION", "GOLD"] if gold else ["PRODUCTION"]:
                expected.add((f"RETURN_{currency}_{tier}", "IMPROVEMENT",
                              "YIELD_" + currency, max(1, amount - 1)))
        expect(identity, set(db.execute("""
            SELECT LegKey,Recipient,YieldType,Amount FROM CSC_MaterialTransactionYields
            WHERE TransactionId=?""", (identity,))), expected)

    expected_pairs = {
        ("HERBALIST", "BUILDING_SHRINE", "ADJACENT_OWNED", "FIXED", 1, None),
        ("HERBALIST", PREFIX + "APOTHECARY", "SAME_CITY", "FIXED", 1, None),
        ("HERBALIST", PREFIX + "ALCHEMIST", "SAME_CITY", "FIXED", 1, None),
        ("APOTHECARY", "BUILDING_MARKET", "ADJACENT_OWNED", "PARTNER_POPULATION", 0.101, None),
        ("APOTHECARY", "BUILDING_ARMORY", "ADJACENT_OWNED", "PARTNER_POPULATION", 0.101, None),
        ("ALCHEMIST", "BUILDING_UNIVERSITY", "ADJACENT_OWNED", "PARTNER_POPULATION_STEPS", 1, 5),
    }
    pairs = set()
    for identity, source, partner, spatial, kind, amount, step in db.execute("""
        SELECT TransactionId,SourceBuildingType,PartnerBuildingType,SpatialRule,
               QuantityKind,QuantityAmount,PopulationStep
        FROM CSC_BuildingTransactions WHERE QuarterKey='APOTHECARIES'"""):
        pairs.add((source.removeprefix(PREFIX), partner, spatial, kind, amount, step))
        expected = {("SOURCE", "YIELD_PRODUCTION", 1),
                    ("PARTNER", "YIELD_FAITH" if partner == "BUILDING_SHRINE" else "YIELD_SCIENCE", 1)}
        if gold:
            expected.add(("SOURCE", "YIELD_GOLD", 1))
        expect(identity, set(db.execute("""
            SELECT Recipient,YieldType,AmountPerUnit FROM CSC_BuildingTransactionYields
            WHERE TransactionId=?""", (identity,))), expected)
    expect("building exchanges", pairs, expected_pairs)
    expect("population customers", set(db.execute("""
        SELECT CustomerBuildingType,EngineAmountPerPopulation FROM CSC_Stage3CustomerTransactions
        WHERE SellerDistrictType=?""", (QUARTER,))), {("BUILDING_MARKET", 0.101), ("BUILDING_ARMORY", 0.101)})
    expect("fixed and stepped customers", set(db.execute("""
        SELECT BuildingType,ProducerStage FROM CSC_QuarterCustomerBuildings
        WHERE QuarterKey='APOTHECARIES'""")), {("BUILDING_SHRINE", 2), ("BUILDING_UNIVERSITY", 4)})
    for stage, name in enumerate(PRODUCERS[1:], 3):
        channel = "APOTHECARIES_" + name
        expect(channel, db.execute("""
            SELECT ProducerStage,OriginDistrictType,SupplyProperty FROM CSC_TradeRouteChannelFacts
            WHERE ChannelId=?""", (channel,)).fetchall(), [(stage, QUARTER, "CSC_" + channel + "_SUPPLIED")])
        roles = ["BASE"] if stage == 3 else ["BASE", "SPEC"]
        expect(channel + " supply", set(db.execute("""
            SELECT MaterialClass,MinimumCount FROM CSC_TradeRouteSupplyRequirements
            WHERE ChannelId=?""", (channel,))), {("CLASS_CSC_APOTHECARIES_" + role, 1) for role in roles})
        legs = [("ORIGIN", "YIELD_SCIENCE"), ("ORIGIN", "AMENITY"), ("DESTINATION", "YIELD_PRODUCTION")]
        if gold:
            legs.append(("DESTINATION", "YIELD_GOLD"))
        expect(channel + " payouts", set(db.execute("""
            SELECT Recipient,YieldType,Bit,Amount FROM CSC_TradeRoutePayouts WHERE ChannelId=?""", (channel,))),
            {(who, currency, bit, bit) for who, currency in legs for bit in (1, 2, 4, 8, 16)})


def check_services(db, expect):
    for stage, (effect, district, customer, unlock, person) in enumerate(SERVICES, 2):
        building = PREFIX + f"STAGE_{stage}_SERVICE"
        producer = PREFIX + PRODUCERS[stage - 2]
        gate = f"REQSET_CSC_APOTHECARIES_STAGE_{stage}_EFFECT_PREREQ"
        leaf = "MOD_CSC_APOTHECARIES_" + effect
        expect(building, db.execute("""
            SELECT PrereqDistrict,CitizenSlots,MustPurchase,Pillage FROM Buildings
            JOIN Buildings_XP2 USING(BuildingType) WHERE BuildingType=?""", (building,)).fetchall(),
            [("DISTRICT_" + district, 1, 1, 0)])
        expect(effect, db.execute("""
            SELECT AbilityEffectModifierId,AbilityArgumentAmount,AbilityIconTarget
            FROM CSC_AbilityAttachModifiers WHERE AbilityIconTarget=? AND NotificationQuarter='APOTHECARIES'
            """, (building,)).fetchall(), [(leaf, 10, building)])
        subject = f"REQSET_CSC_APOTHECARIES_ADJ_{district}_{customer}"
        children = dict(db.execute("""
            SELECT A.Value,M.SubjectRequirementSetId FROM BuildingModifiers B JOIN Modifiers M USING(ModifierId)
            JOIN ModifierArguments A USING(ModifierId) WHERE B.BuildingType=? AND M.OwnerRequirementSetId=?
            AND A.Name='ModifierId'""", (producer, gate)))
        gpp = leaf.rsplit("_", 1)[0] + "_GPP"
        grant = f"MOD_CSC_APOTHECARIES_STAGE_{stage}_SERVICE_GRANT"
        expect(effect + " wrappers", children, {child: subject for child in (leaf, gpp, grant)})
        def arguments(modifier):
            return dict(db.execute("SELECT Name,Value FROM ModifierArguments WHERE ModifierId=?", (modifier,)))
        expect(grant, arguments(grant), {"BuildingType": building})
        expect(gpp, arguments(gpp), {"GreatPersonClassType": "GREAT_PERSON_CLASS_" + person, "Amount": "1"})
        expected = {"Key": "CSC_APOTHECARIES_SURGEON_HEALING"} if stage == 3 else {
            "YieldType": "YIELD_" + effect.rsplit("_", 1)[1]}
        expect(effect + " benefit", arguments(leaf), dict(expected, Amount="10"))
        # Follow nested owner predicates to the actual unlock and supply tests.
        required = {unlock, subject, "REQSET_CSC_APOTHECARIES_ADJ_PLOT_HAS_BASE"}
        if stage == 4:
            required.add("REQSET_CSC_APOTHECARIES_ADJ_PLOT_HAS_SPEC")
        targets = {row[0] for row in db.execute("""
            WITH RECURSIVE gates(id) AS (
                SELECT ? UNION SELECT A.Value FROM gates G
                JOIN RequirementSetRequirements R ON R.RequirementSetId=G.id
                JOIN RequirementArguments A USING(RequirementId)
                WHERE A.Name='RequirementSetId')
            SELECT A.Value FROM gates G JOIN RequirementSetRequirements R ON G.id=R.RequirementSetId
            JOIN RequirementArguments A USING(RequirementId)""", (gate,))}
        expect(effect + " missing requirements", required - targets, set())
        expect(effect + " art", db.execute("""
            SELECT OwnerRequirementSetId FROM Modifiers JOIN BuildingModifiers USING(ModifierId)
            WHERE ModifierId=? AND BuildingType=?""",
            (f"MOD_CSC_APOTHECARIES_STAGE_{stage}_ART_PROPERTY", producer)).fetchall(), [(gate,)])


def check_surgeon(root):
    """Run the shipped turn callback with two city territories and a reload."""
    from lupa.lua51 import LuaRuntime

    lua = LuaRuntime()
    lua.execute("""
        local turn, last = 9, nil
        local player = {}
        Players = {[0] = player}
        Game = {GetCurrentGameTurn = function() return turn end}
        GameEvents = {PlayerTurnStarted = {Add = function(fn) heal = fn end}}
        function player:GetProperty() return last end
        function player:SetProperty(_, value) last = value end
        local units = {}
        local function patient(id, damage)
            local unit = {damage = damage, x = id}
            function unit:GetID() return id end
            function unit:GetX() return self.x end
            function unit:GetY() return 1 end
            function unit:GetDamage() return self.damage end
            function unit:ChangeDamage(value) self.damage = self.damage + value end
            units[id] = unit
        end
        patient(1, 25)
        patient(2, 8)
        patient(3, 30)
        patient(4, 40)
        function player:GetUnits() return {Members = function() return ipairs(units) end} end
        Map = {GetPlot = function(x) return {
            x=x, GetOwner=function() return x == 4 and 1 or 0 end
        } end}
        Cities = {GetPlotPurchaseCity = function(plot) return {
            GetOwner = function() return 0 end,
            GetProperty = function(_, key)
                assert(key == 'CSC_APOTHECARIES_SURGEON_HEALING')
                if plot.x < 3 then return 20 end
            end
        } end}
        function damages() return units[1].damage, units[2].damage, units[3].damage, units[4].damage end
        function move() units[3].x = 1 end
        function nextTurn() turn = turn + 1 end
    """)
    source = (root / "Civ Supply Chains/Lua_UI/Surgeon/CSC_Surgeon.lua").read_text()
    lua.execute(source)
    lua.execute("heal(0); move()")
    lua.execute(source)
    lua.execute("heal(0)")
    if lua.eval("damages()") != (5, 0, 30, 40):
        return ["Surgeon territorial scope, damage cap or reload guard failed"]
    lua.execute("nextTurn(); heal(0)")
    if lua.eval("damages()") != (0, 0, 10, 40):
        return ["Surgeon did not resolve current territory on the next turn"]
    return []


def check_lens(root, db):
    """Feed compiled gameplay rows to the real lens and its native wave/pin calls."""
    from lupa.lua51 import LuaError, LuaRuntime

    mod = root / "Civ Supply Chains"
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute((root / "project/tests/adjacencies/world.lua").read_text(encoding="utf-8"))
    lua.execute("CSC_Adjacency = {ResourceVisible = function(_, index) return index >= 0 end}")
    # Reuse the in-memory copy only after core mapping checks have finished.
    db.executescript((mod / "Data/CSC_A_RESOURCES.sql").read_text(encoding="utf-8-sig"))
    db.executescript((mod / "Lua_UI/Lenses/CSC_Lens_Colors.sql").read_text(encoding="utf-8-sig"))
    for table in ("Districts", "Buildings", "Resources", "TypeTags", "CSC_QuarterMaterialAdjacencyConfig",
                  "CSC_QuarterFlowBuildings", "CSC_QuarterCustomerBuildings", "CSC_Stage3CustomerTransactions",
                  "CSC_AbilityAttachModifiers", "CSC_LensQuarterColors", "CSC_LensFlowYieldColors"):
        columns = {"Districts": "DistrictType", "Buildings": "BuildingType", "Resources": "ResourceType"}
        query = db.execute(f"SELECT {columns.get(table, '*')} FROM {table}")
        names = [col[0] for col in query.description]
        rows = [dict(zip(names, row)) for row in query]
        if table in columns:
            for index, row in enumerate(rows):
                row["Index"] = index
        lua.globals().GameInfo[table] = lua.globals().info(lua.table_from(rows, recursive=True))

    def include(name):
        folder = "Notifications_Suk_MCUIS" if name == "CSC_ServicePresentation" else "Lenses"
        lua.execute((mod / "Lua_UI" / folder / (name + ".lua")).read_text(encoding="utf-8-sig"))

    lua.globals().include = include
    try:
        include("CSC_QuarterLensSupport")
        lua.execute((root / "project/tests/qa/apothecaries_lens.lua").read_text(encoding="utf-8"))
    except LuaError as error:
        return [f"Apothecaries lens: {error}"]
    return []


def check_presentation(root, expect):
    import xml.etree.ElementTree as ET
    from PIL import Image

    mod = root / "Civ Supply Chains"
    icons = mod / "Icons/CSC_APOTHECARIES_ICONS.sql"
    atlas = "ICON_ATLAS_CSC_APOTHECARIES"
    with sqlite3.connect(":memory:") as ui:
        ui.executescript("""
            CREATE TABLE IconTextureAtlases(Name,IconSize,IconsPerRow,IconsPerColumn,Filename,Baseline);
            CREATE TABLE IconDefinitions(Name PRIMARY KEY,Atlas,"Index");
            INSERT INTO IconDefinitions VALUES ('ICON_BUILDING_GRANARY','Native',1),
                ('ICON_BUILDING_LIBRARY','Native',2), ('ICON_BUILDING_RESEARCH_LAB','Native',3);
        """)
        ui.executescript(icons.read_text(encoding="utf-8-sig"))
        rows = ui.execute("SELECT IconSize,IconsPerRow,IconsPerColumn,Filename FROM IconTextureAtlases WHERE Name=?",
                          (atlas,)).fetchall()
        sizes = (256, 128, 80, 70, 50, 38, 32, 22)
        expect("atlas sizes", sorted(rows), sorted((n, 4, 4, f"CSC_APOTHECARIES_{n}") for n in sizes))
        definitions = dict(ui.execute('SELECT Name,"Index" FROM IconDefinitions WHERE Atlas=?', (atlas,)))
        for i, suffix in enumerate(("", "_FOW", "_GRAY")):
            expect("district icon " + suffix, definitions.get("ICON_" + QUARTER + suffix), i)
        expect("Herbalist building icon", definitions.get("ICON_" + PREFIX + "HERBALIST"), 4)
        for stage in range(2, 5):
            expect(f"service icon {stage}", definitions.get(f"ICON_{PREFIX}STAGE_{stage}_SERVICE"), stage + 6)
        package = ET.parse(mod / "XLPs/CSC_Icons.xlp")
        objects = {e.find("m_EntryID").get("text"): e.find("m_ObjectName").get("text")
                   for e in package.findall("m_Entries/Element")}
        for size, _, _, name in rows:
            expect("XLP " + name, objects.get(name), name)
            texture = ET.parse(mod / "Textures" / (name + ".tex"))
            expect("texture " + name, texture.find("m_Name").get("text"), name)
            with Image.open(mod / "Textures" / (name + ".dds")) as image:
                expect(name, image.size, (4 * size, 4 * size))
                for i in (0, 1, 2, 4, 8, 9, 10):
                    x, y = size * (i % 4), size * (i // 4)
                    cell = image.crop((x, y, x + size, y + size))
                    expect(f"{name} cell {i}", cell.getchannel("A").getbbox() is not None, True)
        lenses = mod / "Lua_UI/Lenses"
        ui.execute("CREATE TABLE Colors(Type PRIMARY KEY, Color, Red, Green, Blue, Alpha)")
        ui.executescript((lenses / "CSC_Lens_Colors.sql").read_text(encoding="utf-8-sig"))
        expect("lens palette", ui.execute("""SELECT ColorType,MaterialYieldType FROM CSC_LensQuarterColors
            WHERE QuarterKey='APOTHECARIES'""").fetchall(),
            [("COLOR_CSC_LENS_APOTHECARIES_QUARTER", "YIELD_SCIENCE")])
        panel = (lenses / "CSC_SupplyChainsLensPanel.lua").read_text(encoding="utf-8-sig")
        expect("Q+3", '[tonumber(Keys["3"])] = "APOTHECARIES"' in panel, True)


def check_text(root, db, expect):
    with sqlite3.connect(":memory:") as text:
        text.execute("""CREATE TABLE LocalizedText(Language TEXT,Tag TEXT,Text TEXT,
                       PRIMARY KEY(Language,Tag))""")
        for suffix in ("", "_MC_MODE"):
            source = root / f"Civ Supply Chains/Text/CSC_APOTHECARIES{suffix}_TEXT.sql"
            text.executescript(source.read_text(encoding="utf-8-sig"))
        rows = dict(text.execute("SELECT Tag,Text FROM LocalizedText WHERE Language='en_US'"))
    core = (root / "Civ Supply Chains/Data/CSC_Q_APOTHECARIES.sql").read_text()
    required = set(re.findall(r"LOC_\w*APOTHECARIES_\w+", core))
    for row in db.execute("""SELECT AbilityDesc,AbilityNewDesc,AbilityIncreasedDesc,
            AbilityDecreasedDesc,AbilityRemovedDesc FROM CSC_AbilityAttachModifiers
            WHERE NotificationQuarter='APOTHECARIES'"""):
        required.update(row)
    expect("missing localized gameplay or notification keys", required - rows.keys(), set())
    # Markdown list markers disappear during localization generation. Check
    # the actual Civilopedia lines, including the first item of each chapter.
    for role in ("BASE", "SPEC"):
        tag = f"LOC_PEDIA_DISTRICTS_PAGE_{QUARTER}_CHAPTER_CSC{role}_PARA_1"
        materials = [row[0] for row in db.execute(
            "SELECT Type FROM TypeTags WHERE Tag=? ORDER BY Type", ("CLASS_CSC_APOTHECARIES_" + role,))]
        lines = rows.get(tag, "").split("[NEWLINE]")
        icons = [re.fullmatch(r"\[ICON_BULLET\] \[ICON_(RESOURCE_\w+)\] .+", line) for line in lines]
        expect(tag + " material bullets", sorted(m[1] if m else "" for m in icons), materials)

    for producer in ("HERBALIST", "ALCHEMIST"):
        desc = rows.get("LOC_" + PREFIX + producer + "_DESCRIPTION", "")
        for tier in ("Industry", "Corporation"):
            expect(producer + " mode text " + tier, desc.count(tier), 1)


def validate_phase_assertions(root, phase_id, implementation):
    failures = []
    def expect(label, actual, expected):
        if actual != expected:
            failures.append(f"{label}: expected {expected}, found {actual}")

    design = yaml.safe_load((root / implementation["design_contract"]).read_text(encoding="utf-8"))
    for mode, gold in [(False, False), (False, True), (True, False), (True, True)]:
        db = sqlite3.connect(":memory:")
        try:
            replay(root, db, mode, gold)
            check_economy(db, mode, gold, expect)
            if not (mode and gold):
                continue
            check_materials(root, db, design, expect)
            check_services(db, expect)
            check_text(root, db, expect)
            policies = set(db.execute("""
                SELECT DistrictType,WhoIsTheOwner FROM CSC_AdjacencyRules
                WHERE CustomAdjacentObject=? AND ModifierOwner='PolicyModifiers'""", (QUARTER,)))
            base_policies = {
                ("DISTRICT_HOLY_SITE", "POLICY_SCRIPTURE"),
                ("DISTRICT_COMMERCIAL_HUB", "POLICY_TOWN_CHARTERS"),
                ("DISTRICT_COMMERCIAL_HUB", "POLICY_ECONOMIC_UNION"),
                ("DISTRICT_CAMPUS", "POLICY_NATURAL_PHILOSOPHY"),
                ("DISTRICT_CAMPUS", "POLICY_FIVE_YEAR_PLAN"),
            }
            replacements = db.execute("SELECT CivUniqueDistrictType,ReplacesDistrictType FROM DistrictReplaces")
            expected_policies = base_policies | {
                (unique, policy) for unique, base in replacements
                for district, policy in base_policies if base == district
            }
            expect("policy returns", policies, expected_policies)
            expect("district", db.execute("""
                SELECT PrereqCivic,Cost,Maintenance,RequiresPopulation,OnePerCity FROM Districts
                WHERE DistrictType=?""", (QUARTER,)).fetchall(), [("CIVIC_CRAFTSMANSHIP", 60, 1, 1, 1)])
            expect("flow", set(db.execute("""
                SELECT Stage,BuildingType FROM CSC_QuarterFlowBuildings WHERE QuarterKey='APOTHECARIES'""")),
                set(enumerate((PREFIX + name for name in PRODUCERS), 2)))
            for building in design["buildings"]:
                key = building["type"]
                stage = building["stage"]
                expect(key, db.execute("""
                    SELECT COALESCE(PrereqTech,PrereqCivic),Cost,Maintenance,CitizenSlots,Entertainment,RegionalRange
                    FROM Buildings WHERE BuildingType=?""", (key,)).fetchall(),
                    [(building["prerequisite"], building["cost"], building["maintenance_gold"],
                      int(stage > 2), int(stage > 2), 6 if stage == 4 else 0)])
                if stage > 2:
                    expect(key + " prerequisite", db.execute("SELECT PrereqBuilding FROM BuildingPrereqs WHERE Building=?",
                        (key,)).fetchall(), [(PREFIX + "HERBALIST",)])
                    expect(key + " specialists", dict(db.execute("""
                        SELECT YieldType,YieldChange FROM Building_CitizenYieldChanges WHERE BuildingType=?""", (key,))),
                        next(e["citizen_yields"] for e in building["effects"] if "citizen_yields" in e))
                    failures.extend(_validate_trade_route_yield_presentation(
                        root, db, implementation, f"I.STAGE{stage}_TRADE"))
            expect("river", db.execute("""
                SELECT YieldChange FROM CSC_AdjacencyRules WHERE DistrictType=? AND AdjacencyType='FROM_RIVER_CROSSING'
                """, (QUARTER,)).fetchall(), [(0.5,)])
            for district in ["HOLY_SITE", "COMMERCIAL_HUB", "ENCAMPMENT", "CAMPUS"]:
                expect(district, db.execute("""
                    SELECT YieldType,YieldChange FROM CSC_AdjacencyRules WHERE DistrictType=? AND CustomAdjacentObject=? AND ModifierOwner='DistrictModifiers'
                    """, ("DISTRICT_" + district, QUARTER)).fetchall(),
                    [("YIELD_FAITH" if district == "HOLY_SITE" else "YIELD_SCIENCE", 1)])
            failures.extend(check_lens(root, db))
            check_kelp(root, db, expect)
        except sqlite3.Error as error:
            failures.append(f"mode={mode}, gold={gold}: {error}")
        finally:
            db.close()
    check_presentation(root, expect)
    failures.extend(check_surgeon(root))
    failures.extend(_validate_mapped_resource_pedia(root))
    return failures
