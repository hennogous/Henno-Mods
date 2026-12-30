"""Offline CSC regression using Lupa, a CSC debug DB and the installed Gathering Storm UI."""
import argparse
from pathlib import Path
import re
import sqlite3
import zlib

from lupa.lua51 import LuaRuntime

MOD = Path(__file__).resolve().parents[3] / "Civ Supply Chains"
SCRIPTS = MOD / "Lua_UI/HistoricMoments"
QUARTERS = ("BAKERS", "TAILORS", "APOTHECARIES")


def read(path):
    return path.read_text(encoding="utf-8-sig")


def definitions(db):
    # Use the installed schema and type trigger, without modifying a running game or its cache.
    scratch = sqlite3.connect(":memory:")
    scratch.row_factory = sqlite3.Row
    scratch.create_function("Make_Hash", 1, lambda text: zlib.crc32(text.encode()))
    for name in ("Types", "Moments", "Notifications", "OnTypeInsert"):
        scratch.execute(db.execute("SELECT sql FROM sqlite_master WHERE name=?", (name,)).fetchone()[0])
    scratch.execute("CREATE TABLE LocalizedText(Language TEXT,Tag TEXT,Text TEXT,PRIMARY KEY(Language,Tag))")
    moments = {}
    for quarter in (*QUARTERS, "ALL"):
        if quarter == "ALL":
            files = ("CSC_FirstService", "CSC_ALL_TEXT")
            cards = [("FIRST_SERVICE", "FirstService", 2, "FIRST_SERVICE")]
        else:
            files = (f"CSC_Q_{quarter}", f"CSC_{quarter}_TEXT")
            cards = [
                (f"SPLENDID_{quarter}", f"Splendid{quarter.title()}", 2, quarter),
                (f"THRIVING_{quarter}", f"Thriving{quarter.title()}", 3, f"THRIVING_{quarter}"),
            ]
        sql = read(MOD / f"Data/{files[0]}.sql")
        for stmt in re.findall(r"INSERT (?:OR IGNORE )?INTO (?:Types|Moments|Notifications)\s+[^;]*;", sql):
            if any(f"CSC_{card[0]}" in stmt for card in cards):
                scratch.execute(stmt)
        scratch.executescript(read(MOD / f"Text/{files[1]}.sql"))
        for suffix, texture, score, label in cards:
            key, alert = f"MOMENT_CSC_{suffix}", f"NOTIFICATION_CSC_{suffix}"
            row = dict(scratch.execute("SELECT * FROM Moments WHERE MomentType=?", (key,)).fetchone())
            assert (row["EraScore"], row["InterestLevel"]) == (score, 2)
            assert row["BackgroundTexture"] == f"Moment_CSC_{texture}.dds"
            assert (MOD / "Textures" / row["BackgroundTexture"]).is_file()
            assert scratch.execute("SELECT 1 FROM Notifications WHERE NotificationType=?", (alert,)).fetchone()
            types = dict(scratch.execute("SELECT Type,Kind FROM Types WHERE Type IN (?, ?)", (key, alert)))
            assert types == {key: "KIND_MOMENT", alert: "KIND_NOTIFICATION"}
            for kind in types.values():
                assert db.execute("SELECT 1 FROM Kinds WHERE Kind=?", (kind,)).fetchone()
            for tag in [row[k] for k in ("Name", "Description", "InstanceDescription")] + [f"LOC_{alert}_SUMMARY"]:
                assert scratch.execute("SELECT Text FROM LocalizedText WHERE Tag=?", (tag,)).fetchone()[0]
            moments[label] = row
    return moments


def service_keys(db):
    """Read the real gated producer properties, independently of Lua's art table."""
    groups = []
    for quarter in QUARTERS:
        prefix = "" if quarter == "BAKERS" else quarter + "_"
        keys = []
        for stage in range(2, 5):
            rows = db.execute("""
                SELECT DISTINCT a.Value FROM ModifierArguments a
                JOIN Modifiers m USING (ModifierId)
                JOIN BuildingModifiers b USING (ModifierId)
                WHERE m.ModifierType = 'MODIFIER_SINGLE_CITY_ADJUST_PROPERTY'
                  AND m.OwnerRequirementSetId = ? AND a.Name = 'Key'
                  AND a.Value GLOB ? AND b.BuildingType GLOB ?
            """, (f"REQSET_CSC_{prefix}STAGE_{stage}_EFFECT_PREREQ",
                  f"CSC_{quarter}_STAGE_{stage}_EFFECT_*", f"BUILDING_CSC_{quarter}_*")).fetchall()
            assert len(rows) == 1, (quarter, stage, rows)
            keys.append(rows[0][0])
        groups.append(keys)
    return groups


def run(db, stock):
    lua = LuaRuntime()
    db.row_factory = sqlite3.Row
    lua.globals().definitions = lua.table_from(definitions(db), recursive=True)
    for name, query in {
        "rules": "SELECT * FROM CSC_AdjacencyRules WHERE DistrictType IN "
                 "('DISTRICT_CSC_BAKERS_QUARTER','DISTRICT_CSC_TAILORS_QUARTER','DISTRICT_CSC_APOTHECARIES_QUARTER')",
        "tags": "SELECT Type,Tag FROM TypeTags WHERE Tag LIKE 'CLASS_CSC_%'",
        "providers": "SELECT ProvideType FROM CSC_AdjacencyProviders",
    }.items():
        lua.globals()[name] = lua.table_from([lua.table_from(dict(r)) for r in db.execute(query)])
    lua.globals().serviceKeys = lua.table_from(service_keys(db), recursive=True)
    print("PASS SQL, localization, illustrations and nine Service gates")
    lua.execute(read(Path(__file__).with_name("fixture.lua")))
    lua.execute(read(MOD / "Lua_UI/Adjacencies/CSC_AdjacencyCore.lua"))
    lua.execute(read(SCRIPTS / "CSC_MomentTypes.lua"))
    lua.execute(read(SCRIPTS / "CSC_MomentAwards.lua"))
    gameplay = read(SCRIPTS / "CSC_SplendidQuarters.lua")
    lua.execute(gameplay)
    lua.execute("checkConstruction()")
    lua.execute(gameplay)
    lua.execute("checkReload()")
    refresh = read(MOD / "Lua_UI/ArtProperties/CSC_ArtProperties.lua")
    refresh = re.sub(r":\s*(?:table|number|string|boolean)\b", "", refresh)
    lua.execute(refresh)
    lua.execute("checkServices()")
    lua.execute(refresh)
    lua.execute("checkServiceReload()")
    # Firaxis extends Lua 5.1 with optional type annotations.
    lua.execute(re.sub(r":\s*(?:table|number|string|boolean)\b", "", read(stock)))
    lua.execute(read(SCRIPTS / "CSC_HistoricMoments.lua"))
    lua.execute(read(SCRIPTS / "NotificationPanel_CSC_Moments.lua"))
    lua.execute("checkTimeline()")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path, help="DebugGameplay.sqlite from a CSC game")
    parser.add_argument("timeline", type=Path, help="DLC/Expansion2/UI/Additions/HistoricMoments.lua")
    args = parser.parse_args()
    with sqlite3.connect(args.database.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        run(db, args.timeline)
