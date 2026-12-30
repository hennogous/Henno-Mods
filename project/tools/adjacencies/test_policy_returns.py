"""Offline policy-return SQL, gameplay events and merged native/CSC UI regression.

Reads a gameplay database into memory; never changes the cache or live game.
Use the frozen optional-mod database for broad unique-district coverage.
"""
import argparse
import sqlite3
import sys
import zlib
from pathlib import Path

from test_parity import CODE, ROOT, TESTS, lua_value, untype


CARDS = {
    'DISTRICT_CSC_BAKERS_QUARTER': 'POLICY_CSC_ASSIZE_OF_BREAD',
    'DISTRICT_CSC_TAILORS_QUARTER': 'POLICY_CSC_CLOTH_HALLS',
    'DISTRICT_CSC_APOTHECARIES_QUARTER': 'POLICY_CSC_PHARMACOPOEIAS',
}
STANDARD_UNLOCKS = {
    'POLICY_CSC_ASSIZE_OF_BREAD': 'CIVIC_FEUDALISM',
    'POLICY_CSC_CLOTH_HALLS': 'CIVIC_MEDIEVAL_FAIRES',
    'POLICY_CSC_PHARMACOPOEIAS': 'CIVIC_THE_ENLIGHTENMENT',
}


def compile_cards(db):
    db.executescript((CODE / 'CSC_AdjacencyProcessor.sql').read_text(encoding='utf-8-sig'))
    db.executescript((ROOT / 'Civ Supply Chains/Data/CSC_Policies.sql').read_text(encoding='utf-8-sig'))
    db.executescript((CODE / 'CSC_AdjacencyModifiers.sql').read_text(encoding='utf-8-sig'))


def check_cards(db):
    # Follow the same direct policy -> district -> plot property path as
    # Civ. No effect should pay on a reciprocal district or a transaction.
    for district, card in CARDS.items():
        if not db.execute('SELECT 1 FROM Districts WHERE DistrictType=?', (district,)).fetchone():
            assert not db.execute('SELECT 1 FROM Policies WHERE PolicyType=?', (card,)).fetchone()
            continue
        row = db.execute('''SELECT Kind, PrereqCivic, GovernmentSlotType, Name, Description
            FROM Policies JOIN Types ON Type=PolicyType WHERE PolicyType=?''', (card,)).fetchone()
        assert tuple(row) == ('KIND_POLICY', STANDARD_UNLOCKS[card], 'SLOT_ECONOMIC', 'LOC_'+card+'_NAME', 'LOC_'+card+'_DESCRIPTION')
        sources = list(db.execute("SELECT * FROM CSC_AdjacencyRules WHERE DistrictType=? AND ProvideType='SelfBonus'", (district,)))
        assert {r['ID'] for r in sources} == {r[0] for r in db.execute(
            'SELECT RuleId FROM CSC_QuarterAdjacencyCards WHERE PolicyType=?', (card,))}
        steps = list(db.execute('''
            SELECT K.Value, CAST(N.Value AS INT), CAST(A.Value AS INT), Y.Value
            FROM PolicyModifiers P JOIN Modifiers M USING(ModifierId)
            JOIN ModifierArguments A ON A.ModifierId=M.ModifierId AND A.Name='Amount'
            JOIN ModifierArguments Y ON Y.ModifierId=M.ModifierId AND Y.Name='YieldType'
            JOIN RequirementSetRequirements S ON S.RequirementSetId=M.SubjectRequirementSetId
            JOIN RequirementArguments K ON K.RequirementId=S.RequirementId AND K.Name='PropertyName'
            JOIN RequirementArguments N ON N.RequirementId=S.RequirementId AND N.Name='PropertyMinimum'
            WHERE P.PolicyType=? AND M.ModifierType='MODIFIER_CSC_ADJ_ProvideToADJ'
        ''', (card,)))
        assert len(steps) == db.execute('SELECT COUNT(*) FROM PolicyModifiers WHERE PolicyType=?', (card,)).fetchone()[0]
        assert {s[0] for s in steps} == {'CSC_ADJ_'+r['ID']+'_TOTAL' for r in sources}
        for rule in sources:
            payouts = [(n, a, y) for key, n, a, y in steps if key == 'CSC_ADJ_'+rule['ID']+'_TOTAL']
            assert all(y == rule['YieldType'] for _, _, y in payouts)
            for count in range(2 if rule['Rings'] == 0 else 7):
                assert sum(a for n, a, _ in payouts if n <= count) == int(count * rule['YieldChange']), rule['ID']


EXPECTED = {
    ('BAKERS', 'DISTRICT_COMMERCIAL_HUB', 'POLICY_TOWN_CHARTERS'),
    ('BAKERS', 'DISTRICT_COMMERCIAL_HUB', 'POLICY_ECONOMIC_UNION'),
    ('TAILORS', 'DISTRICT_HARBOR', 'POLICY_NAVAL_INFRASTRUCTURE'),
    ('TAILORS', 'DISTRICT_HARBOR', 'POLICY_ECONOMIC_UNION'),
    ('TAILORS', 'DISTRICT_COMMERCIAL_HUB', 'POLICY_TOWN_CHARTERS'),
    ('TAILORS', 'DISTRICT_COMMERCIAL_HUB', 'POLICY_ECONOMIC_UNION'),
    ('TAILORS', 'DISTRICT_HOLY_SITE', 'POLICY_SCRIPTURE'),
    ('TAILORS', 'DISTRICT_THEATER', 'POLICY_AESTHETICS'),
    ('TAILORS', 'DISTRICT_THEATER', 'POLICY_SPORTS_MEDIA'),
}
APOTHECARIES = {
    ('APOTHECARIES', 'DISTRICT_HOLY_SITE', 'POLICY_SCRIPTURE'),
    ('APOTHECARIES', 'DISTRICT_COMMERCIAL_HUB', 'POLICY_TOWN_CHARTERS'),
    ('APOTHECARIES', 'DISTRICT_COMMERCIAL_HUB', 'POLICY_ECONOMIC_UNION'),
    ('APOTHECARIES', 'DISTRICT_CAMPUS', 'POLICY_NATURAL_PHILOSOPHY'),
    ('APOTHECARIES', 'DISTRICT_CAMPUS', 'POLICY_FIVE_YEAR_PLAN'),
}


def policy_declarations(db):
    for quarter in ('BAKERS', 'TAILORS'):
        pending = ''
        for line in (ROOT / f'Civ Supply Chains/Data/CSC_Q_{quarter}.sql').read_text(encoding='utf-8-sig').splitlines(True):
            pending += line
            if sqlite3.complete_statement(pending):
                if 'INSERT OR IGNORE INTO CSC_QuarterPolicyAdjacencyConfig' in pending:
                    db.executescript(pending)
                pending = ''


def database(source):
    db = sqlite3.connect(':memory:')
    with sqlite3.connect(source.resolve().as_uri() + '?mode=ro', uri=True) as original:
        original.backup(db)
    db.row_factory = sqlite3.Row
    db.create_function('Make_Hash', 1, lambda value: zlib.crc32(value.encode()))
    # A cached Grand Eras game may already have moved Cloth Halls to Estates.
    # Rebuild the three standard definitions in the in-memory copy first.
    db.execute('PRAGMA foreign_keys=OFF')
    db.executemany('DELETE FROM Policies WHERE PolicyType=?', [(card,) for card in CARDS.values()])
    db.commit()
    db.execute('PRAGMA foreign_keys=ON')
    old_violations = {tuple(r) for r in db.execute('PRAGMA foreign_key_check')}
    unrelated = """SELECT * FROM PolicyModifiers WHERE ModifierId NOT GLOB 'ATTACH_MOD_CSC_ADJ_*'
        AND ModifierId NOT GLOB 'MOD_CSC_ADJ_*_NEIGHBOR_*' ORDER BY PolicyType,ModifierId"""
    native = [tuple(r) for r in db.execute(unrelated)]
    for name in ('Schema', 'Sources'):
        db.executescript((CODE / f'CSC_Adjacency{name}.sql').read_text(encoding='utf-8-sig'))
    policy_declarations(db)
    configs = {tuple(r) for r in db.execute('SELECT QuarterKey,DistrictType,PolicyType FROM CSC_QuarterPolicyAdjacencyConfig')}
    expected_configs = set(EXPECTED)
    if db.execute("SELECT 1 FROM Districts WHERE DistrictType='DISTRICT_CSC_APOTHECARIES_QUARTER'").fetchone():
        expected_configs.update(APOTHECARIES)
    assert configs == expected_configs, configs ^ expected_configs
    compile_cards(db)
    check_cards(db)
    new_violations = {tuple(r) for r in db.execute('PRAGMA foreign_key_check')} - old_violations
    assert not new_violations, new_violations
    assert native == [tuple(r) for r in db.execute(unrelated)]
    rules = [dict(r) for r in db.execute("SELECT * FROM CSC_AdjacencyRules WHERE ModifierOwner='PolicyModifiers' ORDER BY ID")]
    expected = set()
    for quarter, district, policy in configs:
        targets = {district} | {r[0] for r in db.execute('SELECT CivUniqueDistrictType FROM DistrictReplaces WHERE ReplacesDistrictType=?', (district,))}
        for target in targets:
            matches = db.execute("SELECT ID FROM CSC_AdjacencyRules WHERE DistrictType=? AND CustomAdjacentObject=? AND ModifierOwner='DistrictModifiers' AND ProvideType='SelfBonus'", (target, f'DISTRICT_CSC_{quarter}_QUARTER')).fetchall()
            assert len(matches) == 1, (quarter, target, matches)
            expected.add(matches[0][0] + '_' + policy)
    assert {r['ID'] for r in rules} == expected
    for rule in rules:
        base_id = rule['ID'].removesuffix('_' + rule['WhoIsTheOwner'])
        base = dict(db.execute('SELECT * FROM CSC_AdjacencyRules WHERE ID=?', (base_id,)).fetchone())
        for key in base:
            if key not in ('ID', 'ModifierOwner', 'WhoIsTheOwner'):
                assert base[key] == rule[key], (rule['ID'], key)
        district_base = db.execute('SELECT ReplacesDistrictType FROM DistrictReplaces WHERE CivUniqueDistrictType=?', (rule['DistrictType'],)).fetchone()
        district_base = district_base[0] if district_base else rule['DistrictType']
        expected_yield = 'YIELD_FOOD' if rule['CustomAdjacentObject'] == 'DISTRICT_CSC_BAKERS_QUARTER' else ('YIELD_PRODUCTION' if district_base == 'DISTRICT_HARBOR' else 'YIELD_CULTURE')
        if rule['CustomAdjacentObject'] == 'DISTRICT_CSC_APOTHECARIES_QUARTER':
            expected_yield = 'YIELD_FAITH' if district_base == 'DISTRICT_HOLY_SITE' else 'YIELD_SCIENCE'
        assert rule['YieldType'] == expected_yield, rule
        assert not db.execute("SELECT 1 FROM PolicyModifiers WHERE ModifierId GLOB ?",
                              ('ATTACH_MOD_CSC_ADJ_'+rule['ID']+'_*',)).fetchone()
        for n in range(1,7):
            modifier = f"MOD_CSC_ADJ_{rule['ID']}_NEIGHBOR_{n}"
            assert db.execute('SELECT 1 FROM PolicyModifiers WHERE PolicyType=? AND ModifierId=?', (rule['WhoIsTheOwner'], modifier)).fetchone()
            action = db.execute('SELECT M.SubjectRequirementSetId,D.CollectionType,D.EffectType FROM Modifiers M JOIN DynamicModifiers D USING(ModifierType) WHERE ModifierId=?', (modifier,)).fetchone()
            assert tuple(action)[1:] == ('COLLECTION_PLAYER_DISTRICTS', 'EFFECT_ADJUST_DISTRICT_BASE_YIELD_CHANGE')
            requirement = db.execute('SELECT RequirementId FROM RequirementSetRequirements WHERE RequirementSetId=?', (action[0],)).fetchone()[0]
            assert dict(db.execute('SELECT Name,Value FROM RequirementArguments WHERE RequirementId=?',(requirement,))) == {
                'PropertyName':f"CSC_ADJ_{base_id}_TOTAL", 'PropertyMinimum':str(n)}
            assert dict(db.execute('SELECT Name,Value FROM ModifierArguments WHERE ModifierId=?',(modifier,))) == {
                'Amount':'1','YieldType':expected_yield}
    counts = tuple(db.execute('SELECT COUNT(*) FROM ' + table).fetchone()[0] for table in ('CSC_AdjacencyRules', 'Modifiers', 'PolicyModifiers'))
    compile_cards(db)
    assert counts == tuple(db.execute('SELECT COUNT(*) FROM ' + table).fetchone()[0] for table in ('CSC_AdjacencyRules', 'Modifiers', 'PolicyModifiers'))
    return db, rules


def check_policy_rates(db, rule):
    """Compile new rules with fresh IDs, then read the actual bound thresholds."""
    rates = (2, 0.5, 1.5, -0.5, -2, 200, 0)
    test_ids = {}
    for i,rate in enumerate(rates):
        source = 'FIXTURE_POLICY_RATE_' + str(i)
        card = source + '_' + rule['WhoIsTheOwner']
        test_ids[card] = rate
        for key in (source,card):
            entry = dict(rule, ID=key, YieldChange=rate)
            if key == source:
                entry.update(ModifierOwner='DistrictModifiers', WhoIsTheOwner=None)
            db.execute('INSERT INTO CSC_AdjacencyRules (' + ','.join(entry) + ') VALUES ('
                       + ','.join('?' for _ in entry) + ')',tuple(entry.values()))
    db.executescript((CODE / 'CSC_AdjacencyModifiers.sql').read_text(encoding='utf-8-sig'))
    for card, rate in test_ids.items():
        steps = db.execute("""
            SELECT CAST(R.Value AS INT), CAST(A.Value AS INT)
            FROM PolicyModifiers P JOIN Modifiers M USING(ModifierId)
            JOIN ModifierArguments A ON A.ModifierId=M.ModifierId AND A.Name='Amount'
            JOIN RequirementSetRequirements S ON S.RequirementSetId=M.SubjectRequirementSetId
            JOIN RequirementArguments R ON R.RequirementId=S.RequirementId AND R.Name='PropertyMinimum'
            WHERE P.ModifierId GLOB ?""",('MOD_CSC_ADJ_'+card+'_NEIGHBOR_*',)).fetchall()
        for n in range(7):
            actual=sum(value for threshold,value in steps if threshold<=n)
            assert actual == max(-1023,min(1023,int(rate*n))), (card,rate,n,actual)


def lua_checks(db, policy_rules):
    from lupa.lua51 import LuaRuntime
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute((TESTS / 'world.lua').read_text(encoding='utf-8'))
    g = lua.globals()

    def include(name):
        if name not in ('Civ6Common', 'MapEnums'):
            lua.execute(untype((CODE / f'{name}.lua').read_text(encoding='utf-8-sig')))

    g.include = include
    for table in ('Districts', 'Policies', 'TypeTags', 'CSC_AdjacencyRules', 'CSC_AdjacencyProviders', 'CSC_AdjacencySources', 'CSC_AdjacencyObjects', 'District_Adjacencies', 'AppealHousingChanges', 'DistrictReplaces', 'PolicyModifiers', 'Modifiers', 'DynamicModifiers', 'ModifierArguments', 'RequirementSets', 'RequirementSetRequirements', 'Requirements', 'RequirementArguments'):
        records = [dict(r) for r in db.execute('SELECT * FROM ' + table)]
        for index, record in enumerate(records):
            record['Index'] = index
        # A full Lite database has more distinct modifier strings than one
        # Lua 5.1 chunk can compile. Transfer rows without compiling literals.
        lua.globals().GameInfo[table] = g.info(lua.table_from(records, recursive=True))
    # The generic world helper indexes Type keys; real GameInfo also indexes
    # the primary IDs used by modifier and requirement definitions.
    lua.execute('''
        for _,entry in ipairs({{'Modifiers','ModifierId'},{'Requirements','RequirementId'}}) do
            for row in GameInfo[entry[1]]() do GameInfo[entry[1]][row[entry[2]]]=row end
        end
    ''')
    # Standard native yield ordering; wrapper executes the real Firaxis formatter.
    yields = [{'Index': i, 'YieldType': 'YIELD_' + kind.upper(), 'Name': kind, 'IconString': '[ICON_' + kind + ']'} for i,kind in enumerate(('Food','Production','Gold','Science','Culture','Faith'))]
    lua.execute('GameInfo.Yields=info(' + lua_value(yields) + ')')
    lua.execute('''
        activePolicies={};
        for id=0,1 do
            local pid=id;
            local culture={IsPolicyActive=function(_,index) return activePolicies[pid..':'..index]==true end,
                HasCivic=function() return discoveredCivic end};
            Players[id].GetCulture=function() return culture end;
        end
        -- Real event names; no synthetic PolicyChanged fallback can hide a typo.
        Events={}; GameEvents={};
        for _,name in ipairs({'GovernmentPolicyChanged','GovernmentPolicyObsoleted','GovernmentChanged'}) do
            local callbacks={};
            Events[name]={Add=function(fn) callbacks[#callbacks+1]=fn end,
                Fire=function() for _,fn in ipairs(callbacks) do fn(0) end end};
        end
        function GetYieldString(kind,amount) return GameInfo.Yields[kind].IconString..'+'..string.format('%g',amount) end;
        function prepare(districtType, quarterType, count)
            resetWorld(); activePolicies={};
            for _,p in ipairs(world) do p.district=-1; p.owner=0; end;
            center.district=GameInfo.Districts[districtType].Index; center.complete=true;
            for direction=0,count-1 do
                local p=Map.GetAdjacentPlot(center.x,center.y,direction);
                p.district=GameInfo.Districts[quarterType].Index; p.owner=0;
                p.complete=true;
            end
            center.GetAdjacencyYield=function(_,playerID,cityID,districtIndex,yieldIndex)
                assert(playerID==0 and cityID==city:GetID() and districtIndex==center.district);
                return nativeYields[yieldIndex] or 0;
            end;
            center.GetAdjacencyBonusTooltip=function(_,_,_,_,yieldIndex)
                return 'Native '..yieldIndex,nil;
            end;
            nativeYields={};
        end
        function setPolicy(policyType,playerID)
            activePolicies[(playerID or 0)..':'..GameInfo.Policies[policyType].Index]=true;
        end
        Locale.ToNumber=function(value,pattern)
            if pattern=='#,###' then return '1,000' end;
            return string.format(pattern:sub(1,1)=='+' and '%+g' or '%g',value);
        end
    ''')
    for table in ('Tags', 'Buildings', 'CSC_AdjacencyUnitSteps', 'CSC_QuarterAdjacencyCards'):
        rows = [dict(row, Index=i) for i, row in enumerate(db.execute('SELECT * FROM ' + table))]
        g.GameInfo[table] = g.info(lua.table_from(rows, recursive=True))
    include('CSC_AdjacencyGameplay')
    cases = 0
    # Every base and unique district, each policy, and all possible ring-1 counts.
    for rule in policy_rules:
        base_id = rule['ID'].removesuffix('_' + rule['WhoIsTheOwner'])
        for count in range(7):
            g.prepare(rule['DistrictType'], rule['CustomAdjacentObject'], count)
            legacy = 'CSC_ADJ_' + rule['ID'] + '_1'
            if count == 3:
                # The old writer set this key on every participating plot,
                # including when the amount was zero.
                g.center.SetProperty(g.center, legacy, 0)
            g.CSC_RefreshAdjacencies()
            assert g.center.GetProperty(g.center, 'CSC_ADJ_' + rule['ID'] + '_ENCODED_AMOUNT') == 0
            g.setPolicy('POLICY_URBAN_PLANNING', 0)
            g.Events.GovernmentPolicyChanged.Fire()
            assert g.center.GetProperty(g.center, 'CSC_ADJ_' + rule['ID'] + '_ENCODED_AMOUNT') == 0
            g.setPolicy(rule['WhoIsTheOwner'], 1)
            g.Events.GovernmentPolicyChanged.Fire()
            assert g.center.GetProperty(g.center, 'CSC_ADJ_' + rule['ID'] + '_ENCODED_AMOUNT') == 0
            g.setPolicy(rule['WhoIsTheOwner'], 0)
            g.Events.GovernmentPolicyChanged.Fire()
            for identity in (base_id, rule['ID']):
                assert g.center.GetProperty(g.center, 'CSC_ADJ_' + identity + '_ENCODED_AMOUNT') == count, (identity, count)
            assert g.center.GetProperty(g.center,'CSC_ADJ_'+base_id+'_TOTAL') == count
            assert g.center.GetProperty(g.center,legacy) == (1 if count == 3 else None)
            # Ownership changes remove only the foreign Quarter contribution.
            if count:
                neighbor = g.Map.GetAdjacentPlot(g.center.x, g.center.y, 0)
                neighbor.owner = 1
                g.CSC_RefreshAdjacencies()
                assert g.center.GetProperty(g.center, 'CSC_ADJ_' + rule['ID'] + '_ENCODED_AMOUNT') == count - 1
                neighbor.owner = 0
                neighbor.district = -1
                g.CSC_RefreshAdjacencies()
                assert g.center.GetProperty(g.center, 'CSC_ADJ_' + rule['ID'] + '_ENCODED_AMOUNT') == count - 1
            lua.execute('activePolicies={}'); g.Events.GovernmentPolicyObsoleted.Fire()
            assert g.center.GetProperty(g.center, 'CSC_ADJ_' + rule['ID'] + '_ENCODED_AMOUNT') == 0
            cases += 1
    include('AdjacencyBonusSupport')
    materials = {'BAKERS': 'RESOURCE_WHEAT', 'TAILORS': 'RESOURCE_COTTON', 'APOTHECARIES': 'RESOURCE_COCOA'}
    for district, card in CARDS.items():
        if not g.GameInfo.Districts[district]:
            continue
        g.prepare(district, 'DISTRICT_COMMERCIAL_HUB', 2)
        lua.execute('for _,p in ipairs(world) do p.resource=-1; p.complete=true end; center.riverCount=3')
        quarter = district.split('_')[2]
        g.GameInfo.Resources[3] = lua.table_from({'ResourceType': materials[quarter]})
        g.Map.GetAdjacentPlot(g.center.x, g.center.y, 2).resource = 3
        for policy, owner, multiplier in ((card, 1, 1), ('POLICY_TOWN_CHARTERS', 0, 1), (card, 0, 2), (None, 0, 1)):
            lua.execute('activePolicies={}')
            if policy:
                g.setPolicy(policy, owner)
            g.Events.GovernmentPolicyChanged.Fire()
            _, _, totals = g.CSC_Adjacency.Preview(district, g.center, g.city)
            assert totals['SelfBonus:YIELD_GOLD'].Amount == 2 * multiplier
            # One material plus one river pair. Bakers need a Mill for the pair.
            assert totals['SelfBonus:YIELD_PRODUCTION'].Amount == (1 if quarter == 'BAKERS' else 2) * multiplier
            key = 'CSC_ADJ_CSC_CITY_ALL_SALES_GOLD_TO_' + quarter
            assert g.center.properties[key+'_ENCODED_AMOUNT'] == 2
            cases += 1
    for rule in policy_rules:
        for count in (0,1,2,6):
            g.prepare(rule['DistrictType'], rule['CustomAdjacentObject'], count)
            # Native query returns base adjacency. Theater Culture shares its yield
            # with the Tailors return; multiply native and CSC contributions once each.
            yield_index = g.GameInfo.Yields[rule['YieldType']].Index
            g.nativeYields[yield_index] = 8
            g.setPolicy(rule['WhoIsTheOwner'], 0)
            icons, tooltip, required = g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)
            native_kind = db.execute('SELECT ReplacesDistrictType FROM DistrictReplaces WHERE CivUniqueDistrictType=?',
                                     (rule['DistrictType'],)).fetchone()
            native_kind = native_kind[0] if native_kind else rule['DistrictType']
            same_yield = {'DISTRICT_HOLY_SITE':'YIELD_FAITH', 'DISTRICT_CAMPUS':'YIELD_SCIENCE',
                          'DISTRICT_THEATER':'YIELD_CULTURE'}.get(native_kind) == rule['YieldType']
            native_total = 16 if same_yield else 8
            native_tooltip = 'Native ' + str(yield_index)
            assert icons == g.GetYieldString(rule['YieldType'], native_total + 2 * count), (rule['ID'], icons, count)
            assert required is None
            if count:
                sentence = g.CSC_Adjacency.PreviewLine(lua.table_from(rule), 2 * count, count)
                assert tooltip.count(sentence) == 1, (tooltip, sentence)
                assert tooltip == native_tooltip + '[NEWLINE]' + sentence, (rule['ID'], tooltip)
            else:
                assert tooltip == native_tooltip
            lua.execute('activePolicies={}')
            icons, _, _ = g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)
            assert icons == g.GetYieldString(rule['YieldType'], 8 + count)
            cases += 1
    # Different Quarters contribute different yields to the same Commercial Hub.
    g.prepare('DISTRICT_COMMERCIAL_HUB', 'DISTRICT_CSC_BAKERS_QUARTER', 2)
    lua.execute("Map.GetAdjacentPlot(center.x,center.y,2).district=GameInfo.Districts.DISTRICT_CSC_TAILORS_QUARTER.Index; nativeYields[2]=10; setPolicy('POLICY_ECONOMIC_UNION')")
    icons, _, _ = g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)
    assert icons == '[ICON_Food]+4[NEWLINE][ICON_Gold]+20[NEWLINE][ICON_Culture]+2', icons
    # Exercise every direct vanilla policy effect from the real database. These
    # cases include native-only Campus/Industrial Zone and combined late cards.
    native_cases = [
        ('POLICY_TOWN_CHARTERS', 'DISTRICT_COMMERCIAL_HUB', 'YIELD_GOLD'),
        ('POLICY_ECONOMIC_UNION', 'DISTRICT_COMMERCIAL_HUB', 'YIELD_GOLD'),
        ('POLICY_ECONOMIC_UNION', 'DISTRICT_HARBOR', 'YIELD_GOLD'),
        ('POLICY_NAVAL_INFRASTRUCTURE', 'DISTRICT_HARBOR', 'YIELD_GOLD'),
        ('POLICY_SCRIPTURE', 'DISTRICT_HOLY_SITE', 'YIELD_FAITH'),
        ('POLICY_AESTHETICS', 'DISTRICT_THEATER', 'YIELD_CULTURE'),
        ('POLICY_SPORTS_MEDIA', 'DISTRICT_THEATER', 'YIELD_CULTURE'),
        ('POLICY_NATURAL_PHILOSOPHY', 'DISTRICT_CAMPUS', 'YIELD_SCIENCE'),
        ('POLICY_FIVE_YEAR_PLAN', 'DISTRICT_CAMPUS', 'YIELD_SCIENCE'),
        ('POLICY_FIVE_YEAR_PLAN', 'DISTRICT_INDUSTRIAL_ZONE', 'YIELD_PRODUCTION'),
        ('POLICY_CRAFTSMEN', 'DISTRICT_INDUSTRIAL_ZONE', 'YIELD_PRODUCTION'),
        ('POLICY_COLLECTIVISM', 'DISTRICT_INDUSTRIAL_ZONE', 'YIELD_PRODUCTION'),
    ]
    for policy, district, kind in native_cases:
        replacements = [r[0] for r in db.execute('SELECT CivUniqueDistrictType FROM DistrictReplaces WHERE ReplacesDistrictType=?', (district,))]
        for target in [district] + replacements:
            g.prepare(target, 'DISTRICT_CSC_BAKERS_QUARTER', 0)
            g.nativeYields[g.GameInfo.Yields[kind].Index] = 3
            yield_name = g.GameInfo.Yields[kind].Name
            yield_icon = g.GameInfo.Yields[kind].IconString
            native_tooltip = f'+3 {yield_icon} {yield_name} from source 7.'
            adjusted_tooltip = f'+6 {yield_icon} {yield_name} from source 7.'
            g.center.GetAdjacencyBonusTooltip = lambda *_: (native_tooltip, None)
            icons, tooltip, _ = g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)
            assert icons == g.GetYieldString(kind, 3) and tooltip == native_tooltip
            g.setPolicy(policy, 1)  # A foreign player's policy must not affect this badge.
            icons, tooltip, _ = g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)
            assert icons == g.GetYieldString(kind, 3) and tooltip == native_tooltip
            g.setPolicy(policy, 0)
            icons, tooltip, _ = g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)
            assert icons == g.GetYieldString(kind, 6), (policy, target)
            assert tooltip == adjusted_tooltip, (policy, target, tooltip)
            lua.execute('activePolicies={}')
            icons, tooltip, _ = g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)
            assert icons == g.GetYieldString(kind, 3) and tooltip == native_tooltip
            cases += 1
    # Harbor screenshot regression: native Gold and the CSC Production return
    # must both be accounted for in their existing source categories.
    g.prepare('DISTRICT_HARBOR', 'DISTRICT_CSC_TAILORS_QUARTER', 1)
    lua.execute("nativeYields[2]=2; setPolicy('POLICY_NAVAL_INFRASTRUCTURE')")
    g.center.GetAdjacencyBonusTooltip = lambda *_: ('+2 [ICON_Gold] Gold from the adjacent sea resources.', 'Required')
    icons, tooltip, required = g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)
    assert icons == '[ICON_Production]+2[NEWLINE][ICON_Gold]+4', icons
    assert tooltip.startswith('+4 [ICON_Gold] Gold from the adjacent sea resources.[NEWLINE]'), tooltip
    assert '[ICON_Production]' in tooltip and tooltip.count('[NEWLINE]') == 1, tooltip
    assert required == 'Required'
    # Native localized numbers may use grouping and decimal separators. Only
    # amounts beside this yield's icon change, including fractional sources.
    g.prepare('DISTRICT_HARBOR', 'DISTRICT_CSC_TAILORS_QUARTER', 0)
    lua.execute("nativeYields[2]=1234.75; setPolicy('POLICY_NAVAL_INFRASTRUCTURE')")
    g.center.GetAdjacencyBonusTooltip = lambda *_: (
        '+1,234.5 [ICON_Gold] Gold from source 7.[NEWLINE]+0.25 [ICON_Gold] Gold from source 2.', None)
    icons, tooltip, _ = g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)
    assert icons == '[ICON_Gold]+2469.5', icons
    assert tooltip == '+2469 [ICON_Gold] Gold from source 7.[NEWLINE]+0.5 [ICON_Gold] Gold from source 2.', tooltip
    number_formatter = g.Locale.ToNumber
    lua.execute("""
        Locale.ToNumber=function(value,pattern)
            if pattern=='0.0' then return '1,5' end;
            if pattern=='#,###' then return '1.000' end;
            return (string.format('%+g',value):gsub('%.',','));
        end;
    """)
    g.center.GetAdjacencyBonusTooltip = lambda *_: (
        '+1.234,5 [ICON_Gold] Gold from source 7.[NEWLINE]+0,25 [ICON_Gold] Gold from source 2.', None)
    _, tooltip, _ = g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)
    assert tooltip == '+2469 [ICON_Gold] Gold from source 7.[NEWLINE]+0,5 [ICON_Gold] Gold from source 2.', tooltip
    g.Locale.ToNumber = number_formatter
    g.prepare('DISTRICT_INDUSTRIAL_ZONE', 'DISTRICT_CSC_BAKERS_QUARTER', 0)
    lua.execute("nativeYields[1]=3; nativeYields[2]=2; setPolicy('POLICY_FIVE_YEAR_PLAN'); setPolicy('POLICY_COLLECTIVISM')")
    lua.execute("""
        center.GetAdjacencyBonusTooltip=function(_,_,_,_,yieldIndex)
            if yieldIndex==1 then
                return '+2 [ICON_Production] Production from Mines 1 and 2.[NEWLINE]+1 [ICON_Production] Production from districts.',nil;
            end;
            return '+2 [ICON_Gold] Gold from a separate source.',nil;
        end;
    """)
    icons, tooltip, _ = g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)
    assert icons == '[ICON_Production]+9[NEWLINE][ICON_Gold]+2'
    assert tooltip == '+6 [ICON_Production] Production from Mines 1 and 2.[NEWLINE]+3 [ICON_Production] Production from districts.[NEWLINE]+2 [ICON_Gold] Gold from a separate source.', tooltip
    # Restore the mixed CSC fixture for the checks below.
    g.prepare('DISTRICT_COMMERCIAL_HUB', 'DISTRICT_CSC_BAKERS_QUARTER', 2)
    lua.execute("Map.GetAdjacentPlot(center.x,center.y,2).district=GameInfo.Districts.DISTRICT_CSC_TAILORS_QUARTER.Index; setPolicy('POLICY_ECONOMIC_UNION')")
    # Pure custom yield with no native adjacency still gets its numeric label.
    lua.execute('nativeYields={}')
    icons, _, _ = g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)
    assert icons == '[ICON_Food]+4[NEWLINE][ICON_Culture]+2', icons
    # Native-only districts and their Housing/required-text behavior pass through.
    g.prepare('DISTRICT_CAMPUS', 'DISTRICT_CSC_BAKERS_QUARTER', 0)
    lua.execute('nativeYields[3]=6')
    assert g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)[0] == '[ICON_Science]+6'
    g.prepare('DISTRICT_NEIGHBORHOOD', 'DISTRICT_CSC_BAKERS_QUARTER', 0)
    assert '[ICON_Housing]+' in g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)[0]
    # City Lights has both repeatable towns and one-per-city boroughs with Housing.
    for district_type, housing in (('DISTRICT_RURALCOMMUNITYA', 1), ('DISTRICT_COREEXPANSIONA', 3)):
        if g.GameInfo.Districts[district_type] is None:
            continue
        is_rural = district_type == 'DISTRICT_RURALCOMMUNITYA'
        if is_rural:
            g.GameInfo.Districts[district_type].OnePerCity = False
        g.prepare(district_type, 'DISTRICT_CSC_BAKERS_QUARTER', 1)
        g.center.appeal = 2
        if is_rural:
            g.center.GetAdjacencyBonusTooltip = lambda *_: ('', None)
        icons, tooltip, _ = g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)
        assert icons == f'[ICON_Housing]+{housing}[NEWLINE][ICON_Food]+1', (district_type, icons)
        assert '[ICON_Food]' in tooltip, (district_type, tooltip)
        if is_rural:
            assert tooltip.startswith('LOC_TYPE_TRAIT_HOUSING 1[NEWLINE]'), tooltip
        else:
            g.nativeYields[1] = 3
            icons, tooltip, _ = g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)
            assert icons == '[ICON_Housing]+3[NEWLINE][ICON_Food]+1[NEWLINE][ICON_Production]+3', icons
            housing_line, native_line, csc_line = tooltip.split('[NEWLINE]')
            assert housing_line.startswith('LOC_DISTRICT_ZONE_NEIGHBORHOOD_TOOLTIP 3 '), housing_line
            assert native_line == 'Native 1', native_line
            assert '[ICON_Food]' in csc_line, csc_line
        g.prepare(district_type, 'DISTRICT_CSC_BAKERS_QUARTER', 0)
        g.center.appeal = 2
        if is_rural:
            g.center.GetAdjacencyBonusTooltip = lambda *_: ('', None)
        else:
            g.nativeYields[1] = 3
        icons, tooltip, _ = g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)
        assert icons == f'[ICON_Housing]+{housing}', icons
        assert 'Native 1' not in tooltip, tooltip
        if is_rural:
            assert tooltip == 'LOC_TYPE_TRAIT_HOUSING 1', tooltip
    # Signed custom additions are summed before formatting, including zero.
    g.prepare('DISTRICT_COMMERCIAL_HUB', 'DISTRICT_CSC_BAKERS_QUARTER', 0)
    lua.execute("CSC_Adjacency.ByDistrict.DISTRICT_COMMERCIAL_HUB={{ID='NEGATIVE',DistrictType='DISTRICT_COMMERCIAL_HUB',ProvideType='SelfBonus',YieldType='YIELD_GOLD',YieldChange=-2,AdjacencyType='FROM_UNCONDITIONAL_BONUS',CustomAdjacentObject='NONE'}}; nativeYields[2]=3")
    assert g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)[0] == '[ICON_Gold]+1'
    lua.execute('nativeYields[2]=2')
    assert g.GetAdjacentYieldBonusString(g.center.district, g.city, g.center)[0] == ''
    for file in CODE.glob('*.lua'):
        lua.compile(untype(file.read_text(encoding='utf-8-sig')))
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database', type=Path, required=True)
    parser.add_argument('--dependencies', type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.dependencies))
    db, rules = database(args.database)
    cases = lua_checks(db, rules)
    check_policy_rates(db, rules[0])
    print(f'PASS: {len(rules)} base/unique rules, {len(rules)*6} policy steps; {cases} gameplay/UI cases plus mixed returns, ownership, events, native totals and Housing')


if __name__ == '__main__':
    main()
