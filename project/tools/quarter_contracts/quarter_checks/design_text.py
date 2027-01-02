"""Compare the effective English mechanics with the public Quarter pages."""
from itertools import chain, product
import json
from pathlib import Path
import re
import sqlite3

# Docs group both Mills together. Only the Garden version of the Café mentions
# a Conservatory. A description must otherwise keep the whole authored sequence.
BUILDINGS = {
    "BAKERS": (("WATER_MILL", "WIND_MILL"), ("BAKERY",), ("CAFE",)),
    "TAILORS": (("TEXTILE_WORKSHOP",), ("TAILOR",), ("FASHION_HOUSE",)),
    "APOTHECARIES": (("HERBALIST",), ("APOTHECARY",), ("ALCHEMIST",)),
}

# Only sites that host a Service need the Civilopedia description split.
CUSTOMERS = {
    "BAKERS": {"GRANARY": "2_EFFECT", "MARKET": "3_EFFECT", "ZOO": "4_EFFECT_ENTER",
               "FERRIS_WHEEL": "4_EFFECT_WATER"},
    "TAILORS": {"LIGHTHOUSE": "2_EFFECT", "TEMPLE": "3_TEMPLE_EFFECT",
                "AMPHITHEATER": "4_AMPHITHEATER_EFFECT", "BOLSHOI_THEATRE": "4_BOLSHOI_EFFECT",
                "BROADWAY": "4_BROADWAY_EFFECT", "SYDNEY_OPERA_HOUSE": "4_SYDNEY_EFFECT"},
    "APOTHECARIES": {"SHRINE": "2_EFFECT", "ARMORY": "3_ARMORY_EFFECT", "UNIVERSITY": "4_UNIVERSITY_EFFECT"},
}
REPLACEMENTS = {
    "SUKIENNICE": "MARKET", "THERMAL_BATH": "ZOO", "MADRASA": "UNIVERSITY",
    "NAVIGATION_SCHOOL": "UNIVERSITY", "STAVE_CHURCH": "TEMPLE", "PRASAT": "TEMPLE",
    "MARAE": "AMPHITHEATER",
    "ALCHEMICAL_SOCIETY": "UNIVERSITY",
}


def service_descriptions(garden):
    tags = {}
    for quarter, stages in BUILDINGS.items():
        for building in chain.from_iterable(stages):
            page = f"CSC_{quarter}_{building}"
            suffix = "_GARDEN" if garden and building == "CAFE" else ""
            tags[page] = f"LOC_BUILDING_{page}_DESCRIPTION{suffix}"
        for page, effect in CUSTOMERS[quarter].items():
            tags[page] = f"LOC_CSC_{quarter}_STAGE_{effect}"
    for page, base in REPLACEMENTS.items():
        tags[page] = tags[base]
    if garden:
        tags["LEU_CONSERVATORY"] = "LOC_CSC_BAKERS_STAGE_4_EFFECT_GARDEN"
    return tags


# Check the game markup independently of Astro's icon renderer. Only the
# mechanical bullets use this vocabulary, never resource tables or history.
def game_icons(line):
    def symbol(match):
        name = match[0]
        key = {"Base": "CSC_BASE", "Specialty": "CSC_SPEC", "Citizens": "Citizen",
               "Amenity": "Amenities"}.get(name, name.replace(" ", ""))
        return f"[ICON_{key}] {name}"

    line = re.sub(r"\b(?:Food|Production|Gold|Science|Culture|Faith|Tourism|Citizens?|Housing|Amenity"
                  r"|Great (?:Engineer|Artist|Merchant|Admiral|General|Prophet|Scientist)"
                  r"|(?:Base|Specialty)(?= (?:or Specialty )?Materials?\b))\b", symbol, line)
    return re.sub(r"(?<=from each adjacent )(Rural Community|Urban Borough|Sales District|City Center"
                  r"|Commercial Hub|Harbor|Entertainment Complex|Holy Site)\b",
                  lambda m: ("[ICON_CSC_GOODS] " if m[0] == "Rural Community" else "[ICON_CSC_SALES] ") + m[0], line)


def document_lines(section):
    """Skip cost, unlock metadata and stats supplied by Civ VI itself."""
    result = []
    for line in section.splitlines():
        if not line.lstrip().startswith(("* ", "- ", "+ ")):
            continue
        line = line.strip()[2:]
        if line.startswith(("+1 Citizen slot", "+1 Amenity")):
            continue
        if not result and not line.startswith("+"):
            continue
        result.append(game_icons(line))
    return result


def expected_lines(lines, monopolies, garden, city_lights):
    for line in lines:
        if line == "with City Lights:":
            if not city_lights:
                break
            continue
        if not monopolies and line.startswith("All three yields"):
            continue
        if not garden:
            if line.startswith("a Conservatory (Leugi) adjacent"):
                continue
            line = line.replace(", Water Park and Garden (Leugi)", " and Water Park")
            line = line.replace(", Ferris Wheel or Conservatory (Leugi)", " or Ferris Wheel")
        yield line


def sql_actions(root, kind):
    manifest = json.loads((root / "project/modbuddy/CivSupplyChains.actions.json").read_text(encoding="utf-8"))
    actions = (a for a in manifest["blocks"]["inGameActions"] if a["type"] == kind)
    for action in sorted(actions, key=lambda a: int(a.get("properties", {}).get("LoadOrder", 0))):
        for path in action.get("files", []):
            if path.endswith(".sql"):
                yield set(action.get("criteria", [])), root / "Civ Supply Chains" / path


def text_actions(root):
    return [(criteria, path.read_text(encoding="utf-8-sig")) for criteria, path in sql_actions(root, "UpdateText")]


def customer_catalogue(root):
    """Read Market sellers in declaration order and identify every external customer page."""
    data = root / "Civ Supply Chains/Data"
    tables = r"CSC_(?:BuildingTransactions|BuildingTransactionYields|QuarterWonderServices)\b"
    with sqlite3.connect(":memory:") as db:
        schema = (data / "CSC_Q_ALL_Schema.sql").read_text(encoding="utf-8-sig")
        for statement in re.findall(r"CREATE TABLE IF NOT EXISTS " + tables + r"[^;]*;", schema, re.I):
            db.execute(statement)
        for criteria, path in sql_actions(root, "UpdateDatabase"):
            if criteria or not path.name.startswith("CSC_Q_"):
                continue
            sql = path.read_text(encoding="utf-8-sig")
            for statement in re.findall(r"^INSERT INTO " + tables + r"[^;]*;", sql, re.I | re.M):
                db.execute(statement)
        sales = db.execute("""
            SELECT t.SourceBuildingType, y.YieldType
            FROM CSC_BuildingTransactions t
            LEFT JOIN CSC_BuildingTransactionYields y
              ON t.TransactionId=y.TransactionId AND y.Recipient='PARTNER'
            WHERE t.PartnerBuildingType='BUILDING_MARKET'
            ORDER BY t.rowid
        """).fetchall()
        # Native Wonder pages share the Building layout, but not its section ID.
        customers = dict(db.execute("""
            SELECT DISTINCT t.PartnerBuildingType,
                   CASE WHEN w.HostType IS NULL THEN 'BUILDINGS' ELSE 'WONDERS' END
            FROM CSC_BuildingTransactions t
            LEFT JOIN CSC_QuarterWonderServices w ON w.HostType=t.PartnerBuildingType
            WHERE t.SpatialRule='ADJACENT_OWNED'
        """))
        # Unique and game-mode buildings are in the game's BuildingReplaces table,
        # which is unavailable in the separate localization database.
        for replacement, parent in REPLACEMENTS.items():
            if "BUILDING_" + parent in customers:
                customers["BUILDING_" + replacement] = "BUILDINGS"
        return sales, customers


def validate_customer_pages(texts, customers):
    failures = []
    for building, section in customers.items():
        prefix = f"LOC_PEDIA_{section}_PAGE_{building}_CHAPTER_CSCHAIN_"
        if texts.get(prefix + "TITLE") != "Supply Chains" or not texts.get(prefix + "PARA_1", "").strip():
            failures.append(f"Missing Supply Chains title or entry for {section}/{building}")
        story = texts.get(prefix + "PARA_1", "")
        if (" establishes " in story or "_EFFECT}" in story or "_SERVICE_" in story
                or re.search(r"\+\d+(?:\.\d+)?%? \[ICON_", story)):
            failures.append(f"{building} Supply Chains narrative repeats a transaction or Service rule")
        other = "BUILDINGS" if section == "WONDERS" else "WONDERS"
        wrong = f"LOC_PEDIA_{other}_PAGE_{building}_CHAPTER_CSCHAIN_"
        if wrong + "TITLE" in texts or wrong + "PARA_1" in texts:
            failures.append(f"{building} has a Supply Chains entry under the wrong section {other}")
    return failures


def validate_service_pages(texts, customers, garden=False):
    """Compare final Civilopedia sections with the full, unsplit tooltip.

    The native Building layout also draws Wonder pages. Only the narrative
    uses the section-specific key. Services use the common page key.
    """
    failures = []
    pages = service_descriptions(garden)
    expected = {"BUILDING_" + page for page in pages}
    actual = {key.removeprefix("LOC_PEDIA_PAGE_").removesuffix("_CHAPTER_CSCSERVICES_TITLE")
              for key in texts if key.endswith("_CHAPTER_CSCSERVICES_TITLE")}
    if expected != actual:
        failures.append(f"Services pages missing={sorted(expected-actual)}, extra={sorted(actual-expected)}")

    for page, tag in pages.items():
        building = "BUILDING_" + page
        if page.startswith("CSC_"):
            failures.extend(validate_customer_pages(texts, {building: "BUILDINGS"}))
        elif building not in customers:
            failures.append(f"{building} has no registered customer site")
        # A single host has "At <unlock>, <rule>". Producers with several
        # venues have a shared heading and one line per establishment rule.
        lines = texts.get(tag, "").split("[NEWLINE]")
        rules = []
        regular = []
        heading = ""
        for line in lines:
            if " establishes " in line:
                if line.startswith("At "):
                    unlock, _, line = line.partition(", ")
                    heading = unlock + ":"
                if page in REPLACEMENTS:
                    base = REPLACEMENTS[page].title()
                    article = "an " if page == "ALCHEMICAL_SOCIETY" else "a "
                    venue = article + page.replace("_", " ").title()
                    line = re.sub(r"^an? " + base + r"(?= adjacent)", venue, line, flags=re.I)
                rules.append(line[:1].upper() + line[1:])
            elif line.startswith("At ") and line.endswith(":"):
                heading = line
            elif line:
                regular.append(line)

        description = texts.get(tag + "_PEDIA", "")
        if not regular or description.removeprefix("[NEWLINE][NEWLINE]") != "[NEWLINE]".join(regular):
            failures.append(f"{building} Description must retain exactly the non-Service tooltip lines")
        if tag + "_APPEND" in texts and texts.get(tag + "_APPEND_PEDIA") != "[NEWLINE][NEWLINE]" + description:
            failures.append(f"{building} appended Description differs from its bare exchange")
        prefix = f"LOC_PEDIA_PAGE_{building}_CHAPTER_CSCSERVICES_"
        body = heading + "[NEWLINE]" + "[NEWLINE][NEWLINE]".join(rules)
        if (not heading or not rules or texts.get(prefix + "TITLE") != "Services"
                or texts.get(prefix + "PARA_1") != body):
            failures.append(f"{building} Services must match its unlock and establishment rules")
    return failures


def validate_market(texts, sales):
    """A single receipt list and common payment keep shared customer pages readable."""
    failures = []
    receipts = []
    for building, yield_type in sales:
        name = texts.get(f"LOC_{building}_NAME")
        if not name or not yield_type:
            return [f"Missing Market seller name or yield for {building}"]
        goods = yield_type.removeprefix("YIELD_").title()
        receipts.append(f"+0.1 [ICON_{goods}] {goods} from each adjacent {name}")
    if len(receipts) < 3:
        return ["Incomplete Market transaction catalogue"]
    expected = ("For each [ICON_Citizen] Citizen in this city, the Market receives "
                + ", ".join(receipts[:-1]) + " and " + receipts[-1]
                + ", providing +0.1 [ICON_Production] Production and +0.1 [ICON_Gold] Gold to each in return.")
    service = texts.get("LOC_BUILDING_CSC_BAKERS_STAGE_3_SERVICE_DESCRIPTION", "")
    base = "LOC_PEDIA_BUILDINGS_PAGE_BUILDING_MARKET_CHAPTER_CSCHAIN_"
    page = texts.get(base + "PARA_1", "")
    if ("[NEWLINE]" in page or "Bakery's supply chain ends at the Market" not in page
            or "city's meeting place" not in page or texts.get("LOC_CSC_MARKET_EXCHANGES_PEDIA") != expected):
        failures.append("Market needs one introduction and one shared transaction")
    for building in ("MARKET", "SUKIENNICE"):
        prefix = f"LOC_PEDIA_BUILDINGS_PAGE_BUILDING_{building}_CHAPTER_CSCHAIN_"
        chapter = {key[len(prefix):]: value for key, value in texts.items() if key.startswith(prefix)}
        if chapter != {"TITLE": "Supply Chains", "PARA_1": page}:
            failures.append(f"{building} must have exactly the shared Market chapter")
        prefix = f"LOC_PEDIA_PAGE_BUILDING_{building}_CHAPTER_CSCSERVICES_"
        rule = service.replace("At Medieval Faires, a Market adjacent",
                               f"At Medieval Faires:[NEWLINE]A {building.title()} adjacent")
        if ("{LOC_BUILDING_CSC_BAKERS_STAGE_3_SERVICE_NAME}" not in rule
                or texts.get(prefix + "TITLE") != "Services" or texts.get(prefix + "PARA_1") != rule):
            failures.append(f"{building} needs its own Innkeeper Service rule")
    return failures


def effective_text(actions, enabled):
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE LocalizedText(Language TEXT,Tag TEXT,Text TEXT,PRIMARY KEY(Language,Tag))")
        for criteria, sql in actions:
            if criteria <= enabled:
                db.executescript(sql)
        texts = dict(db.execute("SELECT Tag,Text FROM LocalizedText WHERE Language='en_US'"))
    # Resolve only the five movable Service names. Leave other tag references
    # intact for the customer, building and notification contract checks.
    return {tag: resolve_unlocks(text, texts) for tag, text in texts.items()}


def resolve_unlocks(text, texts):
    return re.sub(r"\{(LOC_CSC_\w+_UNLOCK_NAME)\}", lambda m: texts.get(m[1], m[0]), text)


def validate_civilopedia(texts, sales, customers, garden=False):
    sites = dict(customers)
    if garden:
        sites["BUILDING_LEU_CONSERVATORY"] = "BUILDINGS"
    return (validate_market(texts, sales) + validate_customer_pages(texts, sites)
            + validate_service_pages(texts, sites, garden))


def validate_design_text(root: Path):
    actions = text_actions(root)
    sales, customers = customer_catalogue(root)
    pages = {}
    for quarter in BUILDINGS:
        page = (root / "design/quarters" / (quarter.lower() + ".md")).read_text(encoding="utf-8")
        sections = re.split(r"(?m)^## [1-4]\. ", page)
        pages[quarter] = [document_lines(section) for section in sections]

    failures = []
    for flags in product((False, True), repeat=3):
        mc, garden, cl = flags
        enabled = {k for k, on in zip(("Monopolies_Mode", "ModSupport_LGD", "ModSupport_CL"), flags) if on}
        texts = effective_text(actions, enabled)
        failures.extend(validate_civilopedia(texts, sales, customers, garden))
        for quarter, stages in BUILDINGS.items():
            targets = [(f"LOC_DISTRICT_CSC_{quarter}_QUARTER_DESCRIPTION", 0)]
            for stage, keys in enumerate(stages, start=2):
                for key in keys:
                    suffix = "_GARDEN" if key == "CAFE" and garden else ""
                    targets.append((f"LOC_BUILDING_CSC_{quarter}_{key}_DESCRIPTION{suffix}", stage))
            for tag, stage in targets:
                expected = list(expected_lines(pages[quarter][stage], mc, garden, cl))
                actual = texts.get(tag, "")
                if not stage:
                    # District summaries are original prose above the gameplay list.
                    actual = actual.partition("[NEWLINE][NEWLINE]")[2]
                actual = re.sub(r"\{(LOC_BUILDING_CSC_\w+_NAME)\}", lambda m: texts.get(m[1], m[0]), actual)
                if not expected or actual.split("[NEWLINE]") != expected:
                    failures.append(f"{tag} differs from {quarter.lower()}.md in {sorted(enabled)}")
    return failures
