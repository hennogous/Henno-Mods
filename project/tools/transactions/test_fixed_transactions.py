"""Fixed catalogue drives native rules and the economic model with the same terms."""
import json
from pathlib import Path
import sqlite3
import unittest
from lupa.lua51 import LuaRuntime

from population_catalogue_fixture import ROOT,MOD,compile_catalogue,graph,legacy_reference_graph
from test_population_catalogue import digest,lua

HERE=Path(__file__).resolve().parent
PROCESSOR=MOD/'Data/CSC_Q_ALL_TransactionProcessor.sql'


def transactions(db):
    result={}
    for r in db.execute("SELECT * FROM CSC_BuildingTransactions WHERE QuantityKind='FIXED'").fetchall():
        legs=[dict(key=l['LegKey'],recipient=l['Recipient'],yield_=l['YieldType'],amount=l['AmountPerUnit'],ownerSide=l['OwnerSide'])
            for l in db.execute('SELECT y.*,b.OwnerSide FROM CSC_BuildingTransactionYields y JOIN CSC_BuildingTransactionFixedBindings b USING(TransactionId,LegKey) WHERE y.TransactionId=?',(r['TransactionId'],))]
        for leg in legs:leg['yield']=leg.pop('yield_')
        result[r['SourceBuildingType']+':'+r['PartnerBuildingType']]=dict(id=r['TransactionId'],kind='FIXED',amount=r['QuantityAmount'],legs=legs)
    return result


class FixedTransactions(unittest.TestCase):
    def test_granary_food_requires_service_and_counts_liang_only_up_to_three(self):
        db = compile_catalogue()
        self.addCleanup(db.close)
        def gates(key):
            return {r[0] for r in db.execute('SELECT RequirementId FROM RequirementSetRequirements WHERE RequirementSetId=?', (key,))}
        def args(key):
            return dict(db.execute('SELECT Name,Value FROM RequirementArguments WHERE RequirementId=?', (key,)))
        service = gates('REQSET_CSC_STAGE_2_EFFECT_PREREQ')
        self.assertIn('REQ_CSC_BAKERS_ADJ_PLOT_HAS_IMPROVED_BASE', service)
        self.assertEqual(gates('REQSET_CSC_STOREKEEPER_BASE'), {'REQ_CSC_BAKERS_PLOT_HAS_MATERIAL_BASE', 'REQ_CSC_STOREKEEPER_RANGE'})
        self.assertEqual(int(args('REQ_CSC_STOREKEEPER_RANGE')['MaxDistance']), 2)
        for mill in ('WATER', 'WIND'):
            rows = db.execute('''
                SELECT M.OwnerRequirementSetId, M.SubjectRequirementSetId, A.Value
                FROM BuildingModifiers B JOIN Modifiers M USING (ModifierId)
                JOIN ModifierArguments A USING (ModifierId)
                WHERE B.BuildingType=? AND M.ModifierId GLOB 'MOD_CSC_STOREKEEPER_*' AND A.Name='ModifierId'
            ''', ('BUILDING_CSC_BAKERS_' + mill + '_MILL',)).fetchall()
            self.assertEqual(len(rows), 5)
            for adjacent in range(5):
                for remote in range(5):
                    for liang in (False, True):
                        food = 0
                        for gate, host, leaf in rows:
                            self.assertEqual(host, 'REQSET_CSC_ADJ_CITY_CENTER_GRANARY')
                            self.assertTrue(service <= gates(gate))
                            eligible = adjacent > 0
                            for req in gates(gate) - service:
                                a = args(req)
                                if 'Count' in a:
                                    self.assertEqual(a['CollectionType'], 'COLLECTION_PLAYER_IMPROVEMENTS')
                                    n = adjacent + (remote if a['RequirementSetId'] == 'REQSET_CSC_STOREKEEPER_BASE' else 0)
                                    eligible &= n >= int(a['Count'])
                                else:
                                    self.assertEqual(a['PropertyName'], 'CSC_PUTTING_OUT')
                                    inverse = db.execute('SELECT Inverse FROM Requirements WHERE RequirementId=?', (req,)).fetchone()[0]
                                    eligible &= (int(liang) >= int(a['PropertyMinimum'])) != bool(inverse)
                            payout = dict(db.execute('SELECT Name,Value FROM ModifierArguments WHERE ModifierId=?', (leaf,)))
                            self.assertEqual((payout['BuildingType'], payout['YieldType']), ('BUILDING_GRANARY', 'YIELD_FOOD'))
                            if eligible:
                                food += int(payout['Amount'])
                        expected = min(3, adjacent + (remote if liang else 0)) if adjacent else 0
                        self.assertEqual(food, expected, (mill, adjacent, remote, liang))

    def test_storekeeper_keeps_engineer_point_and_ordinary_granary_exchange(self):
        for mc in (False, True):
            db = compile_catalogue(mc=mc)
            self.addCleanup(db.close)
            for mill in ("WATER", "WIND"):
                with self.subTest(mc=mc, mill=mill):
                    root = "MOD_CSC_BAKERS_STAGE_2_EFFECT_ATTACH_CITY_" + mill
                    leaf, gate, buyer, kind = db.execute("""
                        SELECT a.Value, m.OwnerRequirementSetId, m.SubjectRequirementSetId, c.ModifierType
                        FROM Modifiers m JOIN ModifierArguments a USING (ModifierId)
                        JOIN Modifiers c ON c.ModifierId=a.Value
                        WHERE m.ModifierId=? AND a.Name='ModifierId'""", (root,)).fetchone()
                    self.assertEqual((gate, buyer, kind), ("REQSET_CSC_STAGE_2_EFFECT_PREREQ",
                        "REQSET_CSC_ADJ_CITY_CENTER_GRANARY", "MODIFIER_PLAYER_DISTRICT_ADJUST_GREAT_PERSON_POINTS"))
                    args = dict(db.execute("SELECT Name, Value FROM ModifierArguments WHERE ModifierId=?", (leaf,)))
                    self.assertEqual(args.pop("GreatPersonClassType"), "GREAT_PERSON_CLASS_ENGINEER")
                    self.assertEqual(int(args.pop("Amount")), 1)
                    self.assertFalse(args)
                    exchange = transactions(db)["BUILDING_CSC_BAKERS_" + mill + "_MILL:BUILDING_GRANARY"]
                    self.assertEqual([x["amount"] for x in exchange["legs"]
                                      if x["recipient"] == "PARTNER" and x["yield"] == "YIELD_FOOD"], [1])

    def model(self,db):
        vm=LuaRuntime();vm.execute((MOD/'Lua_UI/AI/CSC_AI_EconomyModel.lua').read_text())
        vm.execute('TX='+lua(transactions(db))+'''
M=CSC_AI_EconomyModel
local water='BUILDING_CSC_BAKERS_WATER_MILL';local wind='BUILDING_CSC_BAKERS_WIND_MILL'
local buyer='BUILDING_GRANARY'
site={city=1,population=10,horizon=30,quarterReady=0,existing=true,materialYield='YIELD_FOOD',
 seconds={{type=water,working=true},{type=wind,working=true}},direct={},suppliers={},
 customers={{type=buyer,building=buyer,city=1,plot=7,stage=2,complete=true,working=true,
   transactions={[water]=TX[water..':'..buyer],[wind]=TX[wind..':'..buyer]}}}}
price=function(s,h)return s.amount*(h-s.ready)*256 end
''')
        return vm

    def test_native_graph_matches_qa_baseline_including_owner_replacements(self):
        reference=json.loads((HERE/'fixed_qa_reference.json').read_text())
        for gold in [False,True]:
            for uniques in [False,True]:
                db=compile_catalogue(gold=gold,uniques=uniques)
                actual=legacy_reference_graph(db,'fixed');key=f'{int(gold)}:{int(uniques)}'
                self.assertEqual(digest(actual),reference[key]['sha256'])
                self.assertEqual(sum(map(len,actual.values())),reference[key]['rows'])
                db.close()

    def test_declared_amount_reaches_native_and_model_once_with_one_mill(self):
        db=compile_catalogue()
        db.execute("UPDATE CSC_BuildingTransactionYields SET AmountPerUnit=2 WHERE LegKey='PARTNER_RETURN' AND TransactionId IN (SELECT TransactionId FROM CSC_BuildingTransactions WHERE QuantityKind='FIXED' AND PartnerBuildingType='BUILDING_GRANARY')")
        db.executescript(PROCESSOR.read_text())
        amount=db.execute("SELECT Value FROM ModifierArguments WHERE ModifierId='MOD_CSC_BAKERS_FLOUR_MILL_FOOD_TO_ADJ_GRANARY' AND Name='Amount'").fetchone()[0]
        self.assertEqual(float(amount),2)
        self.model(db).execute("local r=M.Forecast(site,price);assert(r.valueQ8==4*30*256)")
        db.close()

    def test_shared_native_leaf_rejects_conflicting_terms(self):
        db=compile_catalogue()
        db.execute("UPDATE CSC_BuildingTransactionYields SET AmountPerUnit=2 WHERE LegKey='PARTNER_RETURN' AND TransactionId='CSC_BAKERS_WATER_MILL_GRANARY'")
        with self.assertRaises(sqlite3.IntegrityError):db.executescript(PROCESSOR.read_text())
        db.close()

    def test_local_recipient_and_enabling_investment_are_separate(self):
        db=compile_catalogue();vm=self.model(db)
        vm.execute('''
local bakery='BUILDING_CSC_BAKERS_BAKERY'
site.customers={};site.third={type=bakery,working=true,localTransactions={}}
for _,second in ipairs(site.seconds)do site.third.localTransactions[second.type]=TX[second.type..':'..bakery]end
local r=M.Forecast(site,price);assert(r.valueQ8==3*30*256)
local n=0
for _,s in ipairs(r.streams)do if s.id:find('local:',1,true)==1 then
 n=n+1;assert(s.investmentBuilding==bakery)
 if s.yield=='YIELD_FOOD'then assert(s.recipientBuilding==bakery)
 else assert(s.recipientBuilding==r.alternative)end
end end
assert(n==3)
''');db.close()

    def test_absent_canonical_transaction_does_not_invent_unit_income(self):
        db=compile_catalogue();vm=self.model(db)
        vm.execute('''site.customers[1].transactions={};assert(M.Forecast(site,price).valueQ8==0)''')
        db.close()

    def test_intact_external_owner_and_local_endpoints_keep_their_directions(self):
        db=compile_catalogue();vm=self.model(db)
        vm.execute('''
site.quarterReady=10
for _,s in ipairs(site.seconds)do s.working=false;s.intactOwner=true;s.hostReady=10;s.maintenance=999 end
local r=M.Forecast(site,price)
for _,s in ipairs(r.streams)do
 if s.yield=='YIELD_FOOD'then assert(s.ready==0)else assert(s.ready==10)end
end
assert(#r.streams==3 and #r.investments==0)
local bakery='BUILDING_CSC_BAKERS_BAKERY'
site.customers={};site.third={type=bakery,working=false,intactOwner=true,hostReady=10,localTransactions={}}
for _,second in ipairs(site.seconds)do site.third.localTransactions[second.type]=TX[second.type..':'..bakery]end
r=M.Forecast(site,price)
assert(#r.streams==3 and #r.investments==0)
for _,s in ipairs(r.streams)do assert(s.ready==0)end
''');db.close()


if __name__=='__main__':unittest.main()
