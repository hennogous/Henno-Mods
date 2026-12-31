"""Check the twelve CSC Great People in a loaded CSC database.

Usage: python project/tools/great_people/check.py path/to/DebugGameplay.sqlite
The source is opened read-only. This checks data and assets, never native effects.
"""
import argparse
import json
from pathlib import Path
import sqlite3
import struct
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[3]
MOD = ROOT / 'Civ Supply Chains'
GP = 'GREAT_PERSON_INDIVIDUAL_CSC_'


def script(path):
    return (MOD / path).read_text(encoding='utf-8-sig')


def load_gameplay(source):
    db = sqlite3.connect(':memory:')
    src = sqlite3.connect(source.resolve().as_uri() + '?mode=ro', uri=True)
    try:
        src.backup(db)
    finally:
        src.close()
    q = db.execute
    loaded = q("SELECT COUNT(*) FROM GreatPersonIndividuals WHERE GreatPersonIndividualType GLOB ?",
               (GP + '*',)).fetchone()[0]
    if loaded:
        # Inspect actual game rows, including their recipient requirements.
        # Replaying the person declarations here would duplicate the people
        # and could hide a missing attachment or a partial native load.
        assert loaded == 12, f'Incomplete CSC Great People load ({loaded}/12)'
        db.execute('PRAGMA foreign_keys = ON')
        db.executescript(script('Data/CSC_Q_ALL_TradeRouteReader.sql'))
        db.executescript(script('ModSupport/ModSupport_SUIA.sql'))
        return db
    # Firaxis provides Make_Hash on insert. Surrogates check the schema only.
    ids = iter(range(10**10, 10**10 + 19))
    db.create_function('Make_Hash', 1, lambda _: next(ids))
    # Older snapshots have a unique supply gate and five-bit-only projection.
    # Recreate the two affected tables in memory with the shipping schema.
    # A real game creates them from scratch before loading the Quarters.
    q('PRAGMA foreign_keys = OFF')
    q('CREATE TEMP TABLE saved_channels AS SELECT * FROM CSC_TradeRouteChannels')
    q('DROP TABLE CSC_TradeRouteChannels')
    q('DROP TABLE CSC_TradeRoutePayouts')
    db.executescript(script('Data/CSC_Q_ALL_Schema.sql'))
    columns = ','.join(r[1] for r in q('PRAGMA table_info(saved_channels)'))
    q(f'INSERT INTO CSC_TradeRouteChannels ({columns}) SELECT * FROM saved_channels')
    db.commit()
    q('PRAGMA foreign_keys = ON')
    db.executescript(script('Data/CSC_GreatPeople.sql'))
    # Match the game's load order. This adds the seller prerequisites
    # for Genroku and the ordinary sales before the late reader runs.
    db.executescript(script('Data/CSC_Q_ALL_TransactionProcessor.sql'))
    db.executescript(script('Data/CSC_Q_ALL_TradeRouteReader.sql'))
    db.executescript(script('ModSupport/ModSupport_SUIA.sql'))
    return db


def check(source):
    db = load_gameplay(source)
    q = db.execute
    people = list(q("SELECT GreatPersonIndividualType, Name, ActionEffectTextOverride, ActionRequiresCompletedDistrictType, ActionCharges FROM GreatPersonIndividuals WHERE GreatPersonIndividualType GLOB ?", (GP + '*',)))
    assert len(people) == 12
    targets = {p[len(GP):]: d for p, _, _, d, charges in people if charges == 1}
    assert targets == dict(WANG_ZHEN='DISTRICT_CITY_CENTER', HARRY_BAILLY='DISTRICT_COMMERCIAL_HUB',
                           KILIC_ALI='DISTRICT_HARBOR', CATERINA_SFORZA='DISTRICT_ENCAMPMENT', LI_SHIZHEN='DISTRICT_CAMPUS',
                           FRANCESCO_DATINI='DISTRICT_CSC_TAILORS_QUARTER', YAEZAKIYA_GENROKU='DISTRICT_CSC_APOTHECARIES_QUARTER',
                           OLIVER_EVANS='DISTRICT_CSC_BAKERS_QUARTER')
    for kind, count in [('Action', 20), ('Birth', 4)]:
        rows = list(q(f"""SELECT m.ModifierId, d.EffectType FROM GreatPersonIndividual{kind}Modifiers a
                         LEFT JOIN Modifiers m USING(ModifierId) LEFT JOIN DynamicModifiers d USING(ModifierType)
                         WHERE a.GreatPersonIndividualType GLOB ?""", (GP + '*',)))
        assert len(rows) == count and all(effect for _, effect in rows)
    for name, table, column in [('BuildingType', 'Buildings', 'BuildingType'), ('UnitType', 'Units', 'UnitType'),
                                ('PromotionClass', 'UnitPromotionClasses', 'PromotionClassType'),
                                ('YieldType', 'Yields', 'YieldType'), ('TechType', 'Technologies', 'TechnologyType')]:
        for value, in q("SELECT Value FROM ModifierArguments WHERE ModifierId GLOB 'MOD_CSC_GP_*' AND Name=?", (name,)):
            assert q(f'SELECT 1 FROM {table} WHERE {column}=?', (value,)).fetchone(), value
    # Resolve each target and reward from the actual links. Both downstream
    # buildings can exist independently, including a Café without a Bakery.
    def args(modifier):
        return dict(q('SELECT Name,Value FROM ModifierArguments WHERE ModifierId=?', (modifier,)))

    for person, role, era, effects in (
        ('FRANCESCO_DATINI', 'MERCHANT', 'MEDIEVAL',
         {'GREATPERSON_EXTRA_TRADE_ROUTE_CAPACITY', 'MOD_CSC_GP_DATINI_PRODUCTION'}),
        ('YAEZAKIYA_GENROKU', 'MERCHANT', 'RENAISSANCE',
         {'GREATPERSON_GOLD_SMALL', 'MOD_CSC_GP_GENROKU_ACTIVE'}),
        ('OLIVER_EVANS', 'ENGINEER', 'INDUSTRIAL',
         {'MOD_CSC_GP_EVANS_STEAM'} | {'MOD_CSC_GP_EVANS_'+mill+'_'+partner
                                       for mill in ('WATER','WIND') for partner in ('BAKERY','CAFE')}),
    ):
        assert q("""SELECT GreatPersonClassType,EraType,ActionRequiresOwnedTile
                    FROM GreatPersonIndividuals WHERE GreatPersonIndividualType=?""", (GP+person,)).fetchone() == (
            'GREAT_PERSON_CLASS_'+role, 'ERA_'+era, 1)
        assert set(q("""SELECT a.ModifierId, a.AttachmentTargetType, m.Permanent
                        FROM GreatPersonIndividualActionModifiers a JOIN Modifiers m USING(ModifierId)
                        WHERE GreatPersonIndividualType=?""", (GP+person,))) == {
            (mid, 'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_' + ('CITY' if mid=='MOD_CSC_GP_DATINI_PRODUCTION' else 'PLAYER'), 1)
            for mid in effects}
    assert args('GREATPERSON_EXTRA_TRADE_ROUTE_CAPACITY') == {'Amount':'1'}
    assert args('MOD_CSC_GP_DATINI_PRODUCTION') == {'Amount':'1','YieldType':'YIELD_PRODUCTION'}
    assert q("SELECT ModifierType FROM Modifiers WHERE ModifierId='MOD_CSC_GP_DATINI_PRODUCTION'").fetchone()[0] == (
        'MODIFIER_SINGLE_CITY_ADJUST_TRADE_ROUTE_YIELD_FOR_INTERNATIONAL')
    assert args('GREATPERSON_GOLD_SMALL') == {'Amount':'200','YieldType':'YIELD_GOLD'}
    assert q("SELECT Type FROM ModifierArguments WHERE ModifierId='GREATPERSON_GOLD_SMALL' AND Name='Amount'").fetchone()[0] == 'ScaleByGameSpeed'
    assert args('MOD_CSC_GP_EVANS_STEAM') == {'TechType':'TECH_STEAM_POWER'}
    for mill in ('WATER','WIND'):
        for partner in ('BAKERY','CAFE'):
            mid = f'MOD_CSC_GP_EVANS_{mill}_{partner}'
            assert args(mid) == {'BuildingType':f'BUILDING_CSC_BAKERS_{mill}_MILL','YieldType':'YIELD_PRODUCTION','Amount':'1'}
            assert dict(q("""SELECT a.Name,a.Value FROM Modifiers m
                    JOIN RequirementSetRequirements s ON s.RequirementSetId=m.SubjectRequirementSetId
                    JOIN Requirements r USING(RequirementId) JOIN RequirementArguments a USING(RequirementId)
                    WHERE m.ModifierId=? AND m.RunOnce=0 AND r.RequirementType='REQUIREMENT_CITY_HAS_BUILDING'
                    AND m.ModifierType='MODIFIER_PLAYER_CITIES_ADJUST_BUILDING_YIELD_CHANGE'""",(mid,))) == {
                        'BuildingType':'BUILDING_CSC_BAKERS_'+partner, 'MustBeFunctioning':'1'}
    # A modifier attached to the retiring Admiral vanishes with the unit.
    assert dict(q('''SELECT ModifierId, AttachmentTargetType
                     FROM GreatPersonIndividualActionModifiers
                     WHERE GreatPersonIndividualType=?''',(GP+'KILIC_ALI',))) == {
        'MOD_CSC_GP_CARAVEL':'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_UNIT_GREATPERSON',
        'MOD_CSC_GP_NAVAL_MELEE':'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_PLAYER'}
    # Radius must gate the native command itself. An effect-only condition
    # would still let a player retire the unit for no reward.
    blocker = 'BUILDING_CSC_KILIC_ALI_NAVAL_PRESENCE'
    assert q('''SELECT ActionRequiresNoMilitaryUnit, ActionRequiresMissingBuildingType
                FROM GreatPersonIndividuals WHERE GreatPersonIndividualType=?''',
             (GP+'KILIC_ALI',)).fetchone() == (1, blocker)
    assert q('''SELECT InternalOnly, Cost, Maintenance, Pillage FROM Buildings
                JOIN Buildings_XP2 USING(BuildingType) WHERE BuildingType=?''',
             (blocker,)).fetchone() == (1, 0, 0, 0)
    assert q("SELECT 1 FROM CivilopediaPageExcludes WHERE SectionId='BUILDINGS' AND PageId=?",
             (blocker,)).fetchone()
    flag = args('MOD_CSC_GP_GENROKU_ACTIVE')
    assert flag == {'Key':'CSC_GP_GENROKU_ACTIVE', 'Amount':'1'}
    assert q("""SELECT a.DomesticPlayerProperty FROM CSC_TradeRouteChannels a JOIN CSC_TradeRouteChannels b
                USING (SupplyModifierId,ProducerBuildingType,RequireProducerBuilding,QuarterKey)
                WHERE a.ChannelId='GP_GENROKU' AND b.ChannelId='APOTHECARIES_APOTHECARY'""").fetchone() == (flag['Key'],)
    assert set(q("""SELECT Recipient,Bit,YieldType,Amount FROM CSC_TradeRoutePayouts WHERE ChannelId='GP_GENROKU'""")) == {
        (side, 2**i, 'YIELD_'+kind, 2**i) for side,kind in [('ORIGIN','SCIENCE'),('DESTINATION','GOLD')] for i in range(13)}
    assert q("""SELECT COUNT(*) FROM CSC_TradeRouteYieldPresentation WHERE EntryId GLOB 'CSC_ROUTE_GP_GENROKU_*'
                AND YieldType='YIELD_SCIENCE' AND DisplayBucket='OUTGOING_TRADE_ROUTES'""").fetchone()[0] == 13
    for side, direction, yield_type in [('HOST', 'FROM', 'CULTURE'), ('GUEST', 'TO', 'FOOD')]:
        mod = 'MOD_CSC_GP_BAILLY_' + side
        assert q('SELECT ModifierType FROM Modifiers WHERE ModifierId=?', (mod,)).fetchone()[0].endswith(direction + '_OTHERS')
        assert dict(q('SELECT Name,Value FROM ModifierArguments WHERE ModifierId=?', (mod,))) == {'YieldType':'YIELD_' + yield_type, 'Amount':'1'}
    assert q("""SELECT a.Value FROM Modifiers m JOIN RequirementSetRequirements r ON r.RequirementSetId=m.SubjectRequirementSetId
                JOIN RequirementArguments a USING(RequirementId) WHERE m.ModifierId='MOD_CSC_GP_GRANARY'""").fetchone()[0] == 'DISTRICT_CSC_BAKERS_QUARTER'
    eureka = "SELECT Value FROM ModifierArguments WHERE ModifierId='MOD_CSC_GP_LI_EUREKA'"
    assert q(eureka).fetchone()[0] == 'TECH_CHEMISTRY'
    # Existing optional content is already loaded in a modded snapshot. Replay
    # only the changed statement to avoid duplicating unrelated unlocks.
    support = script('ModSupport/ModSupport_6T.sql')
    stmt, = [s for s in support.split(';') if 'MOD_CSC_GP_LI_EUREKA' in s]
    q(stmt)
    assert q(eureka).fetchone()[0] == 'TECH_6T_MEDICINE'
    works = list(q("""SELECT GreatWorkType, GreatPersonIndividualType, Name FROM GreatWorks JOIN GreatWork_YieldChanges USING(GreatWorkType)
                       WHERE GreatWorkType GLOB 'GREATWORK_CSC_*' AND Tourism=2 AND GreatWorkObjectType='GREATWORKOBJECT_PORTRAIT'
                       AND YieldType='YIELD_CULTURE' AND YieldChange=3"""))
    assert len(works) == 6 and all(sum(p == GP + artist for _, p, _ in works) == 3 for artist in ['SHARAKU', 'ARCIMBOLDO'])
    pages = {row[0] for row in q(q("SELECT * FROM CivilopediaPageQueries WHERE SectionId='GREATPEOPLE'").fetchone()[2])}
    assert all(p in pages for p, *_ in people)

    ui = sqlite3.connect(':memory:')
    ui.executescript("""
        CREATE TABLE LocalizedText(Language,Tag,Text,PRIMARY KEY(Language,Tag));
        CREATE TABLE IconTextureAtlases(Name,IconSize,IconsPerRow,IconsPerColumn,Filename,PRIMARY KEY(Name,IconSize));
        CREATE TABLE IconDefinitions(Name PRIMARY KEY,Atlas,"Index");
    """)
    ui.executescript(script('Text/CSC_GreatPeople_TEXT.sql'))
    tags = dict(ui.execute("SELECT Tag,Text FROM LocalizedText WHERE Language='en_US'"))
    assert len(tags) == 55
    # This shared Firaxis reason also takes real building names (James of St George).
    reason = tags['LOC_UNITCOMMAND_ACTIVATE_GREAT_PERSON_REQUIRES_ON_MISSING_BUILDING']
    assert reason.replace('{1_BuildingName}', tags['LOC_' + blocker + '_NAME']) == (
        'Must be in a city with no naval units in the Harbor or within 2 tiles of it.')
    assert {tags[key] for key, in q("""SELECT ActionNameTextOverride FROM GreatPersonIndividuals
            WHERE GreatPersonIndividualType GLOB 'GREAT_PERSON_INDIVIDUAL_CSC_*'
              AND ActionRequiresCompletedDistrictType GLOB 'DISTRICT_CSC_*'""")} == {
        'Use First, Pay Later', 'The Automated Mill', 'The Prato Ledger'}
    for p, name, desc, _, charges in people:
        assert tags[name] and (charges == 0 or tags[desc])
        for i in [1, 2]:
            assert tags[f'LOC_PEDIA_GREATPEOPLE_PAGE_{p}_CHAPTER_HISTORY_PARA_{i}']
    for path in ['Icons/CSC_GreatWorks.sql', 'ModSupport/ModSupport_RGP.sql']:
        ui.executescript(script(path))
    actions = json.loads((ROOT / 'project/modbuddy/CivSupplyChains.actions.json').read_text())['blocks']['inGameActions']
    items = {f:a for a in actions for f in a.get('files', []) if isinstance(f, str)}
    content = {e.attrib['Include'].replace(chr(92), '/') for e in ElementTree.parse(MOD/'CivSupplyChains.civ6proj').iterfind('.//{*}Content')}

    def registered(file, action, optional=False):
        assert file in content and items[file]['type'] == action, file
        assert items[file].get('criteria', []) == (['ModSupport_RGP'] if optional else [])
        assert (MOD/file).is_file()
    registered('Data/CSC_GreatPeople.sql', 'UpdateDatabase')
    registered('Text/CSC_GreatPeople_TEXT.sql', 'UpdateText')
    registered('Icons/CSC_GreatWorks.sql', 'UpdateIcons')
    registered('Lua_UI/CSC_KilicAli.lua', 'AddGameplayScripts')
    registered('ModSupport/ModSupport_RGP.sql', 'UpdateIcons', True)

    def order(file):
        return int(items[file]['properties']['LoadOrder'])

    assert (order('Data/CSC_Q_ALL_Schema.sql') < order('Data/CSC_Q_APOTHECARIES.sql')
            < order('Data/CSC_GreatPeople.sql') < order('Data/CSC_Q_ALL_TransactionProcessor.sql')
            < order('Data/CSC_Q_ALL_TradeRouteReader.sql')
            < order('ModSupport/ModSupport_SUIA.sql'))

    def dimensions(filename):
        file = 'Textures/' + filename
        registered(file, 'ImportFiles', filename == 'CSC_RGP160.dds')
        data = (MOD/file).read_bytes()
        assert data[:4] == b'DDS '
        h, w = struct.unpack_from('<II', data, 12)
        assert len(data) == 128 + w*h*4
        return w, h

    for work, _, name in works:
        assert tags[name]
        w, h = dimensions(work.removeprefix('GREATWORK_') + '.dds')
        assert 0 < w < h <= 467
    icons = dict(ui.execute('SELECT Name,Atlas FROM IconDefinitions'))
    for index, person in enumerate(('FRANCESCO_DATINI','YAEZAKIYA_GENROKU','OLIVER_EVANS'),9):
        assert ui.execute('SELECT Atlas,"Index" FROM IconDefinitions WHERE Name=?',('ICON_'+GP+person,)).fetchone() == (
            'ICON_ATLAS_CSC_RGP', index)
    for obj, *_ in people + works:
        atlas = icons['ICON_' + obj]
        sizes = set()
        for size, x, y, filename in ui.execute('SELECT IconSize,IconsPerRow,IconsPerColumn,Filename FROM IconTextureAtlases WHERE Name=?', (atlas,)):
            assert dimensions(filename) == (size*x, size*y)
            indices = {r[0] for r in ui.execute('SELECT "Index" FROM IconDefinitions WHERE Atlas=?', (atlas,))}
            assert indices == set(range(x*y))
            sizes.add(size)
        assert sizes == ({160} if obj.startswith(GP) else {45,64,256})
    print('PASS: 12 recruits, 20 actions, 4 aura links, 6 works, 55 text entries, 10 DDS files, RGP and 6T wiring')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('database', type=Path)
    check(parser.parse_args().database)
