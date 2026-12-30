"""Check the nine CSC Great People against a loaded, pre-change CSC database.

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


def check(source):
    db = sqlite3.connect(':memory:')
    src = sqlite3.connect(source.resolve().as_uri() + '?mode=ro', uri=True)
    try:
        src.backup(db)
    finally:
        src.close()
    # Firaxis provides Make_Hash on insert. Surrogates check the schema only.
    ids = iter(range(10**10, 10**10 + 15))
    db.create_function('Make_Hash', 1, lambda _: next(ids))
    q = db.execute
    q('PRAGMA foreign_keys = ON')
    assert not q("SELECT 1 FROM GreatPersonIndividuals WHERE GreatPersonIndividualType GLOB ?", (GP + '*',)).fetchone(), 'Use a pre-change snapshot'
    db.executescript(script('Data/CSC_GreatPeople.sql'))
    people = list(q("SELECT GreatPersonIndividualType, Name, ActionEffectTextOverride, ActionRequiresCompletedDistrictType, ActionCharges FROM GreatPersonIndividuals WHERE GreatPersonIndividualType GLOB ?", (GP + '*',)))
    assert len(people) == 9
    targets = {p[len(GP):]: d for p, _, _, d, charges in people if charges == 1}
    assert targets == dict(WANG_ZHEN='DISTRICT_CITY_CENTER', HARRY_BAILLY='DISTRICT_COMMERCIAL_HUB',
                           KILIC_ALI='DISTRICT_HARBOR', CATERINA_SFORZA='DISTRICT_ENCAMPMENT', LI_SHIZHEN='DISTRICT_CAMPUS')
    for kind, count in [('Action', 11), ('Birth', 4)]:
        rows = list(q(f"""SELECT m.ModifierId, d.EffectType FROM GreatPersonIndividual{kind}Modifiers a
                         LEFT JOIN Modifiers m USING(ModifierId) LEFT JOIN DynamicModifiers d USING(ModifierType)
                         WHERE a.GreatPersonIndividualType GLOB ?""", (GP + '*',)))
        assert len(rows) == count and all(effect for _, effect in rows)
    for name, table, column in [('BuildingType', 'Buildings', 'BuildingType'), ('UnitType', 'Units', 'UnitType'),
                                ('PromotionClass', 'UnitPromotionClasses', 'PromotionClassType'),
                                ('YieldType', 'Yields', 'YieldType'), ('TechType', 'Technologies', 'TechnologyType')]:
        for value, in q("SELECT Value FROM ModifierArguments WHERE ModifierId GLOB 'MOD_CSC_GP_*' AND Name=?", (name,)):
            assert q(f'SELECT 1 FROM {table} WHERE {column}=?', (value,)).fetchone(), value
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
    assert len(tags) == 38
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
    registered('ModSupport/ModSupport_RGP.sql', 'UpdateIcons', True)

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
    for obj, *_ in people + works:
        atlas = icons['ICON_' + obj]
        sizes = set()
        for size, x, y, filename in ui.execute('SELECT IconSize,IconsPerRow,IconsPerColumn,Filename FROM IconTextureAtlases WHERE Name=?', (atlas,)):
            assert dimensions(filename) == (size*x, size*y)
            indices = {r[0] for r in ui.execute('SELECT "Index" FROM IconDefinitions WHERE Atlas=?', (atlas,))}
            assert indices == set(range(x*y))
            sizes.add(size)
        assert sizes == ({160} if obj.startswith(GP) else {45,64,256})
    print('PASS: 9 recruits, 11 actions, 4 aura links, 6 portraits, 38 text entries, 10 DDS files, RGP and 6T wiring')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('database', type=Path)
    check(parser.parse_args().database)
