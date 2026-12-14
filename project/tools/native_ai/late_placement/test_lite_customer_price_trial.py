"""Keep calibration overlays separate from live Lite and preserve pair thresholds."""
from pathlib import Path
import sqlite3
import unittest

from lupa.lua51 import LuaRuntime

from lite_customer_price_trial import variant
from rhai5_delivery import LUA, SQL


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
