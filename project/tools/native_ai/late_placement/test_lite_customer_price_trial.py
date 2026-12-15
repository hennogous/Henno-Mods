"""Keep calibration overlays separate from live Lite and preserve pair thresholds."""
from pathlib import Path
import sqlite3
import unittest

from lupa.lua51 import LuaRuntime

from lite_customer_price_trial import variant
from rhai5_delivery import LUA, SQL
from test_lite_lifecycle import section


class PriceTrial(unittest.TestCase):
    def trial(self,weighted):
        base=Path(__file__).resolve().parents[4]/'Civ Supply Chains'
        data={LUA:(base/LUA).read_bytes(),SQL:b''}
        out=variant(data,3,111,'DISTRICT_TEST',90,12,weighted=weighted)
        self.assertNotIn(b'CSC_CUSTOMER_TRIAL',data[LUA])
        LuaRuntime().compile(out[LUA].decode('utf-8-sig'))
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE Types(Type PRIMARY KEY,Kind);
            CREATE TABLE Yields(YieldType,Name,IconString,OccupiedCityChange,DefaultValue);
            CREATE TABLE AiFavoredItems(ListType,Item,Favored,Value);
            CREATE TABLE Modifiers(ModifierId PRIMARY KEY,ModifierType,SubjectRequirementSetId);
            CREATE TABLE ModifierArguments(ModifierId,Name,Value);
            CREATE TABLE Requirements(RequirementId PRIMARY KEY,RequirementType);
            CREATE TABLE RequirementArguments(RequirementId,Name,Value);
            CREATE TABLE RequirementSets(RequirementSetId PRIMARY KEY,RequirementSetType);
            CREATE TABLE RequirementSetRequirements(RequirementSetId,RequirementId);
            INSERT INTO Yields VALUES ('YIELD_CSC_AI_PLACEMENT','PRIVATE','',0,1);
            INSERT INTO AiFavoredItems VALUES ('DefaultYieldBias','YIELD_CSC_AI_PLACEMENT',0,25);
        """)
        for host in ('TEST','OTHER'):
            for term,amount in [('P_ANY_DISTRICT_AT_2',1),('N_FEATURE_FOREST',-1)]:
                key='CSC_AI_SERVICE_SITE_DISTRICT_'+host+'__'+term
                db.execute("INSERT INTO Modifiers VALUES (?,'T',?)",(key,key))
                db.executemany('INSERT INTO ModifierArguments VALUES (?,?,?)',
                    [(key,'Amount',amount),(key,'YieldType','YIELD_CSC_AI_PLACEMENT'),
                     (key,'TilesRequired',2 if amount==1 else 1)])
        db.executescript(out[SQL].decode())
        return db.execute("""SELECT a.Value,t.Value,y.DefaultValue
            FROM ModifierArguments a JOIN ModifierArguments t USING(ModifierId)
            JOIN ModifierArguments u USING(ModifierId) JOIN Yields y ON y.YieldType=u.Value
            WHERE a.ModifierId GLOB '*_TRIAL' AND a.Name='Amount'
            AND t.Name='TilesRequired' AND u.Name='YieldType' ORDER BY a.Value""").fetchall()

    def test_change_only_the_weight_after_counting_whole_pairs(self):
        self.assertEqual(self.trial(False),[(-12,1,1),(12,2,1)])
        self.assertEqual(self.trial(True),[(-1,1,12),(1,2,12)])

    def test_both_signs_change_together_and_existing_guard_is_untouched(self):
        LuaRuntime().execute("""
            local servicePolicy={}
            local DB={MakeHash=function(id)return id end}
            local patternIds={}
        """ + section('function servicePolicy.priceCustomerSite(', '-- Clear the previous bundle') + """
            for _,gain in ipairs({1,2,3}) do
                local prefix='CSC_AI_SERVICE_SITE_'..(gain==1 and 'PRIORITY_' or 'WEIGHTED_')..'HUB__'
                local positive=prefix..'P_ANY_DISTRICT_AT_2'
                local negative=prefix..'N_FEATURE_FOREST'..(gain==1 and '' or '_AT_1')
                local p={gain=gain,terms={{clue='ANY_DISTRICT',tiles=2},
                    {clue='FEATURE_FOREST',tiles=1,negative=true}}}
                patternIds[positive]=positive
                patternIds[negative]=nil
                servicePolicy.priceCustomerSite(p,'HUB')
                assert(not p.terms[1].id and not p.terms[2].id and not p.weight)
                patternIds[negative]=negative
                servicePolicy.priceCustomerSite(p,'HUB')
                assert(p.terms[1].id==positive and p.terms[2].id==negative)
                assert(p.weight*gain==(gain==2 and 12 or 18))
            end
            local guard={gain=-1,terms={{id='old'}}}
            servicePolicy.priceCustomerSite(guard,'HUB')
            assert(guard.terms[1].id=='old' and not guard.weight)
        """)
