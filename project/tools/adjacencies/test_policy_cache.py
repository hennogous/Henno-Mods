"""Verify the policy UI cache through Civ-style database and GameInfo readers."""
from pathlib import Path
import sqlite3
import unittest

from lupa.lua51 import LuaRuntime

SCRIPT = (Path(__file__).resolve().parents[3] /
          'Civ Supply Chains/Lua_UI/Adjacencies/CSC_StockAdjacencyBonusSupport.lua')


def read_cache(db,query=True,source=None):
    """Run only the policy cache initializer, independent of the UI renderer."""
    code = source or SCRIPT.read_text(encoding='utf-8-sig')
    block = code[code.index('local m_AdjacencyPolicyBonuses'):code.index('local function PolicyAdjustedAdjacency')]
    vm = LuaRuntime()
    db.row_factory = sqlite3.Row
    seen = []
    def fetch(sql):
        rows = [vm.table_from(dict(r)) for r in db.execute(sql)]
        seen.append(len(rows))
        return vm.table_from(rows)
    def lookup(name,key,value):
        row = db.execute(f'SELECT * FROM {name} WHERE {key}=?',(value,)).fetchone()
        if row:
            return vm.table_from(dict(row))
    cache = vm.execute("""
        local fetch,lookup,query=...
        local DB=query and {Query=fetch} or nil
        local GameInfo={}
        for name,key in pairs({PolicyModifiers='PolicyType',Modifiers='ModifierId',
                Requirements='RequirementId',RequirementSets='RequirementSetId',
                RequirementSetRequirements='RequirementSetId',RequirementArguments='RequirementId',
                ModifierArguments='ModifierId',DynamicModifiers='ModifierType',Policies='PolicyType'}) do
            GameInfo[name]=setmetatable({},{
                __call=function()
                    local rows=fetch('SELECT * FROM '..name)
                    local i=0
                    return function() i=i+1;return rows[i] end
                end,
                __index=function(_,id)
                    if id==nil then return nil end
                    local row=lookup(name,key,id)
                    if name=='Policies' and row then row.Index=id end
                    return row
                end})
        end
    """ + block + """
        return m_AdjacencyPolicyBonuses
    """, fetch,lookup,query)
    return sorted(tuple(str(row[k]) for k in ('PolicyIndex','DistrictType','YieldType','Amount'))
                  for row in cache.values()),sum(seen)


class AdjacencyPolicyCache(unittest.TestCase):
    def test_only_direct_policy_rows_cross_into_ui(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE PolicyModifiers(PolicyType,ModifierId);
            CREATE TABLE Policies(PolicyType);
            CREATE TABLE Modifiers(ModifierId,ModifierType,SubjectRequirementSetId,OwnerRequirementSetId);
            CREATE TABLE DynamicModifiers(ModifierType,EffectType,CollectionType);
            CREATE TABLE ModifierArguments(ModifierId,Name,Value);
            CREATE TABLE RequirementSets(RequirementSetId);
            CREATE TABLE RequirementSetRequirements(RequirementSetId,RequirementId);
            CREATE TABLE Requirements(RequirementId,RequirementType,Inverse);
            CREATE TABLE RequirementArguments(RequirementId,Name,Value);
            INSERT INTO DynamicModifiers VALUES
              ('M','EFFECT_ADJUST_DISTRICT_YIELD_MODIFIER','COLLECTION_PLAYER_DISTRICTS');
            INSERT INTO Modifiers VALUES ('A','M','S',NULL),('B','M',NULL,NULL),
              ('C','M','MULTI',NULL),('D','M','S','OWNER'),('E','M','INVERSE',NULL);
            INSERT INTO Policies VALUES ('P1'),('P2');
            INSERT INTO PolicyModifiers SELECT 'P1',ModifierId FROM Modifiers;
            INSERT INTO PolicyModifiers VALUES ('P2','A');
            INSERT INTO ModifierArguments SELECT ModifierId,'YieldType','GOLD' FROM Modifiers;
            INSERT INTO ModifierArguments SELECT ModifierId,'Amount',100 FROM Modifiers;
            INSERT INTO RequirementSets VALUES ('S'),('MULTI'),('INVERSE');
            INSERT INTO RequirementSetRequirements VALUES
              ('S','DIST'),('MULTI','DIST'),('MULTI','OTHER'),('INVERSE','EXCLUDE');
            INSERT INTO Requirements VALUES
              ('DIST','REQUIREMENT_DISTRICT_TYPE_MATCHES',0),
              ('EXCLUDE','REQUIREMENT_DISTRICT_TYPE_MATCHES',1);
            INSERT INTO RequirementArguments VALUES
              ('DIST','DistrictType','HUB'),('EXCLUDE','DistrictType','HUB');
        """)
        before = read_cache(db)
        for table in ('ModifierArguments','RequirementSetRequirements','RequirementArguments'):
            db.executemany(f'INSERT INTO {table} VALUES ('+
                           ('?,?)' if table=='RequirementSetRequirements' else "?,'Amount',?)"),
                           ((f'AI_{i}',i) for i in range(1000)))
        self.assertEqual(read_cache(db),before)
        all_rows, count = read_cache(db,query=False)
        self.assertEqual(all_rows,before[0])
        self.assertEqual(count,before[1]+3000)
        self.assertEqual(all_rows,[('P1','HUB','GOLD','100'),('P1','None','GOLD','100'),
                                   ('P2','HUB','GOLD','100')])
