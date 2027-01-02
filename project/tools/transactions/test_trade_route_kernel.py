"""Native route read-model -> shared kernel, using actual production SQL/Lua."""
import sqlite3
import json
import unittest
from lupa.lua51 import LuaRuntime
from population_catalogue_fixture import compile_catalogue,graph,MOD
from route_fixture import bind


class Routes(unittest.TestCase):
    def test_only_destination_bits_require_the_actual_exporting_building(self):
        for gold in (False,True):
            db=compile_catalogue(gold=gold)
            rows=db.execute("""
                SELECT P.Recipient, P.BuildingType, A.Value
                FROM CSC_TradeRoutePayouts P JOIN Modifiers M USING (ModifierId)
                LEFT JOIN RequirementSetRequirements L ON L.RequirementSetId=M.SubjectRequirementSetId
                    AND L.RequirementId GLOB 'REQ_CSC_PAYMENT_HAS_*'
                LEFT JOIN RequirementArguments A ON A.RequirementId=L.RequirementId AND A.Name='BuildingType'
            """).fetchall()
            self.assertEqual(len(rows),125 if gold else 90)
            for recipient,building,required in rows:
                self.assertEqual(required,building if recipient=='DESTINATION' else None)
            for corrupt in (
                "DELETE FROM RequirementSetRequirements WHERE RequirementId='REQ_CSC_PAYMENT_HAS_BUILDING_CSC_BAKERS_WATER_MILL'",
                "UPDATE RequirementArguments SET Value='BUILDING_CSC_BAKERS_BAKERY' WHERE RequirementId='REQ_CSC_PAYMENT_HAS_BUILDING_CSC_BAKERS_WATER_MILL'",
            ):
                bad=compile_catalogue(gold=gold)
                self.assertGreater(bad.execute(corrupt).rowcount,0)
                with self.assertRaises(sqlite3.IntegrityError):
                    bad.executescript((MOD/'Data/CSC_Q_ALL_TradeRouteReader.sql').read_text())
                bad.close()
            db.close()

    def test_route_projection_and_shared_imports_load_after_gameplay_bindings(self):
        path=MOD.parent/'project/modbuddy/CivSupplyChains.actions.json'
        actions={a['id']:a for a in json.loads(path.read_text())['blocks']['inGameActions']}
        order=lambda key:int(actions[key]['properties']['LoadOrder'])
        self.assertIn('Data/CSC_Q_ALL_Schema.sql',actions['CSC_Q_ALL']['files'])
        owners={f:a for a in actions.values()for f in a.get('files',[])}
        for filename in ('CSC_TradeRouteCore.lua','CSC_TradeRouteFacts.lua'):
            self.assertEqual(owners['Lua_UI/TradeRoutes/'+filename]['type'],'ImportFiles')
        self.assertNotIn('criteria',actions['CSC_TradeRouteProcessor'])
        for key in ('CSC_Q_ALL_Definitions','CSC_CoreContent','ModSupport_LGD'):
            self.assertLess(order(key),order('CSC_TradeRouteProcessor'))
        self.assertLess(order('CSC_TradeRouteProcessor'),order('CSC_SUIA_YieldPresentationDatabase'))

    def vm(self,*,gold=True,database=None):
        vm=LuaRuntime(unpack_returned_tuples=True)
        vm.execute('GameInfo={}')
        bind(vm,gold=gold,database=database)
        vm.execute('''
R=CSC_TradeRouteCore;D=assert(R.ReadDefinitions(GameInfo))
function city(player,id)
 local c={player=player,city=id,quarters={},properties={},buildings={}}
 -- Ordinary finished goods without Wholesale Trade.
 for _,channel in ipairs(D.channels)do if channel.stage~=2 then
  c.properties[channel.supplyProperty]=1;c.buildings[channel.producer]=true
 end end
 return c
end
function amount(streams,id,yield)
 local total=0
 for _,s in ipairs(streams)do if s.city==id and s.yield==yield then total=total+s.amount end end
 return total
end
''')
        return vm

    def test_all_bit_rows_and_gold_companion_are_read_without_native_changes(self):
        for gold,expected in ((True,125),(False,90)):
            db=compile_catalogue(gold=gold)
            before=graph(db,'all_csc')
            db.executescript((MOD/'Data/CSC_Q_ALL_TradeRouteReader.sql').read_text())
            self.assertEqual(before,graph(db,'all_csc'))
            self.assertEqual(db.execute('SELECT COUNT(*) FROM CSC_TradeRoutePayouts').fetchone()[0],expected)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM CSC_TradeRouteSupplyRequirements').fetchone()[0],9)
            vm=self.vm(database=db)
            vm.execute('''local a,b=city(1,1),city(1,2)
local income=R.Nominal(D,a,b,'DESTINATION');assert(income.YIELD_PRODUCTION==4)''')
            self.assertEqual(vm.eval("R.Nominal(D,city(1,1),city(1,2),'DESTINATION').YIELD_GOLD or 0"),4 if gold else 0)

    def test_wholesale_requires_adjacent_base_and_its_own_mill(self):
        for mutation in (
            "DELETE FROM RequirementSetRequirements WHERE RequirementSetId='REQSET_CSC_BAKERS_EXPORT_BAKERY_SUPPLY_PREREQ'",
            "UPDATE CSC_TradeRouteChannels SET SupplyModifierId='MOD_CSC_BAKERS_STAGE_2_PROP' WHERE ChannelId='BAKERS_FLOUR_WIND'",
            "UPDATE CSC_TradeRouteChannels SET RequireProducerBuilding=0 WHERE ChannelId='BAKERS_FLOUR_WIND'",
        ):
            with self.subTest(mutation=mutation):
                db = compile_catalogue()
                self.addCleanup(db.close)
                db.execute(mutation)
                with self.assertRaises(sqlite3.IntegrityError):
                    db.executescript((MOD/'Data/CSC_Q_ALL_TradeRouteReader.sql').read_text())

    def test_flour_stacks_but_does_not_count_as_finished_goods(self):
        self.vm().execute('''
local d=D
d.refrigeration=1
local n=0
for _,mill in ipairs({'WATER','WIND'})do
for _,f in ipairs({0,1})do
for _,active in ipairs({0,1})do
for _,intact in ipairs({0,1})do
for _,same in ipairs({0,1})do
for _,bread in ipairs({0,1})do
for _,cafe in ipairs({0,1})do
local a={player=0,city=101,properties={},buildings={},quarters={DISTRICT_CSC_BAKERS_QUARTER=same==1}}
local b={player=f,city=102,properties={CSC_WHOLESALE_TRADE=active,CSC_BAKERS_FLOUR_WIND_SUPPLIED=1,CSC_BAKERS_FLOUR_WATER_SUPPLIED=1,CSC_BAKERS_BAKERY_SUPPLIED=bread,CSC_BAKERS_CAFE_SUPPLIED=cafe},buildings={['BUILDING_CSC_BAKERS_'..mill..'_MILL']=intact==1,BUILDING_CSC_BAKERS_BAKERY=bread==1,BUILDING_CSC_BAKERS_CAFE=cafe==1},quarters={},nationalMarket=true}
local ok=active*intact*(1-same)
local goods=(bread+cafe)*(1-same)
local aa=R.Nominal(d,a,b,'ORIGIN')
local bb=R.Nominal(d,a,b,'DESTINATION')
assert((aa.YIELD_FOOD or 0)==ok+goods and (aa.AMENITY or 0)==goods)
assert((bb.YIELD_PRODUCTION or 0)==ok+goods and (bb.YIELD_GOLD or 0)==ok+goods)
local x,y=R.CityKey(0,101),R.CityKey(f,102)
local routes={}
for i=1,31 do
 routes[i]={origin=x,destination=y}
 local counts=assert(R.Accumulate(routes,{[x]=a,[y]=b},d))
 local imports=0
 for _,channel in ipairs(d.channels)do if channel.stage==2 and channel.quarter=="BAKERS" then
  local c=counts[x].channels[channel.id].ORIGIN
  assert(c==counts[y].channels[channel.id].DESTINATION)
  local p=R.EvaluateBits(channel,c,'ORIGIN',a);local q=R.EvaluateBits(channel,c,'DESTINATION',b)
  assert((p.YIELD_FOOD or 0)==c and (q.YIELD_GOLD or 0)==c and (q.YIELD_PRODUCTION or 0)==c and not p.AMENITY)
  imports=imports+c
 end end
 assert(imports==ok*i)
 assert((counts[y].bakersImporters or 0)==(goods>0 and 1 or 0))
 n=n+1
end
end end end end end end end
assert(n==3968)
''')

    def test_wholesale_follows_supplier_and_ignores_national_market(self):
        for gold in (False, True):
            vm = self.vm(gold=gold)
            vm.globals().gold = gold
            vm.execute('''
for _,owner in ipairs({1,2}) do
 local a,b=city(1,1),city(owner,2)
 a.nationalMarket=true
 a.properties.CSC_WHOLESALE_TRADE=1
 b.properties={CSC_BAKERS_STAGE_2_EFFECT_GROWTH=1}
 for _,ch in ipairs(D.channels) do
  if ch.stage==2 then
   b.properties[ch.supplyProperty]=1
   b.buildings[ch.producer]=ch.id~='BAKERS_FLOUR_WATER'
  end
 end
 for _,active in ipairs({0,1,0}) do
  b.properties.CSC_WHOLESALE_TRADE=active
  local sell=R.Nominal(D,a,b,'DESTINATION')
  assert((sell.YIELD_PRODUCTION or 0)==2*active and (sell.YIELD_GOLD or 0)==(gold and 2*active or 0))
  local buy=R.Nominal(D,a,b,'ORIGIN')
  assert((buy.YIELD_FOOD or 0)==active and (buy.YIELD_CULTURE or 0)==active and not buy.AMENITY)
  a.quarters.DISTRICT_CSC_TAILORS_QUARTER=true
  assert((R.Nominal(D,a,b,'ORIGIN').YIELD_CULTURE or 0)==0)
  a.quarters.DISTRICT_CSC_TAILORS_QUARTER=nil
 end
end
''')

    def test_national_market_is_a_domestic_specialty_exception(self):
        self.vm().execute('''
local buyer,home,foreign=city(1,1),city(1,2),city(2,2)
buyer.properties={}
local cities={['1:1']=buyer,['1:2']=home,['2:2']=foreign}
local domestic={origin='1:1',destination='1:2'}
local international={origin='1:1',destination='2:2'}
buyer.quarters.DISTRICT_CSC_BAKERS_QUARTER=true
buyer.quarters.DISTRICT_CSC_TAILORS_QUARTER=true
for _,enabled in ipairs({false,true,false})do
 buyer.nationalMarket=enabled
 local totals=assert(R.Accumulate({domestic,international},cities,D))
 local expected=enabled and 2 or 0
 assert((R.Nominal(D,buyer,home,'DESTINATION').YIELD_GOLD or 0)==expected)
 assert((R.Nominal(D,buyer,foreign,'DESTINATION').YIELD_GOLD or 0)==0)
 for _,ch in ipairs(D.channels)do
  local n=ch.stage==4 and enabled and 1 or 0
  assert(totals['1:1'].channels[ch.id].ORIGIN==n)
  assert(totals['1:2'].channels[ch.id].DESTINATION==n)
  assert(totals['2:2'].channels[ch.id].DESTINATION==0)
 end
end
buyer.nationalMarket=true
home.properties.CSC_BAKERS_CAFE_SUPPLIED=0
assert(R.Nominal(D,buyer,home,'DESTINATION').YIELD_GOLD==1)
''')

    def test_scanner_source_asymmetry_and_origin_quarter_flags_are_preserved(self):
        self.vm().execute('''
local a,b=city(1,1),city(2,2)
b.buildings.BUILDING_CSC_BAKERS_BAKERY=false
b.buildings.BUILDING_CSC_TAILORS_TAILOR=false
assert(R.Eligible(D.byId.BAKERS_BAKERY,a,b))
assert(not R.Eligible(D.byId.TAILORS_TAILOR,a,b))
assert(R.Nominal(D,a,b,'ORIGIN').YIELD_FOOD==2)
assert(R.Nominal(D,a,b,'DESTINATION').YIELD_PRODUCTION==2)
a.quarters.DISTRICT_CSC_BAKERS_QUARTER=true
assert(not R.Eligible(D.byId.BAKERS_BAKERY,a,b))
assert(R.Eligible(D.byId.TAILORS_FASHION_HOUSE,a,b))
a.quarters.DISTRICT_CSC_BAKERS_QUARTER=false
assert(R.Eligible(D.byId.BAKERS_BAKERY,a,b))
''')

    def test_counts_wrap_and_keep_domestic_foreign_owner_identity(self):
        self.vm().execute('''
local a,b,d=city(1,1),city(2,1),city(1,2)
local cities={['1:1']=a,['2:1']=b,['1:2']=d}
local routes={{origin='1:1',destination='1:2'},{origin='1:1',destination='1:2'},{origin='2:1',destination='1:2'}}
local counts=assert(R.Accumulate(routes,cities,D))
assert(counts['1:1'].channels.BAKERS_BAKERY.ORIGIN==2)
assert(counts['2:1'].channels.BAKERS_BAKERY.ORIGIN==1)
assert(counts['1:2'].channels.BAKERS_BAKERY.DESTINATION==3)
local income=assert(R.Economy(counts,cities,D,1))
assert(amount(income,1,'YIELD_FOOD')==4 and amount(income,2,'YIELD_PRODUCTION')==12)
for _,s in ipairs(income)do assert(s.player==1)end
for _,count in ipairs({0,1,2,31,32,33})do
 local paid=R.EvaluateBits(D.byId.BAKERS_BAKERY,count,'ORIGIN',a)
 assert((paid.YIELD_FOOD or 0)==count%32 and(paid.AMENITY or 0)==count%32)
end
''')

    def test_actual_native_amount_mutation_reaches_preview_and_economy(self):
        db=compile_catalogue()
        db.execute("UPDATE ModifierArguments SET Value='3' WHERE ModifierId='MOD_CSC_BAKERS_IMPORT_CONSUMER_FOOD' AND Name='Amount'")
        db.execute("UPDATE ModifierArguments SET Value='7' WHERE ModifierId='MOD_CSC_BAKERS_IMPORT_CONSUMER_FOOD_BIT_2' AND Name='Amount'")
        db.executescript((MOD/'Data/CSC_Q_ALL_TradeRouteReader.sql').read_text())
        self.vm(database=db).execute('''
local a,b=city(1,1),city(2,2)
assert(R.Nominal(D,a,b,'ORIGIN').YIELD_FOOD==4) -- Bakery3 + Cafe1.
local cities={['1:1']=a,['2:2']=b}
local counts=R.Accumulate({{origin='1:1',destination='2:2'}},cities,D)
assert(amount(R.Economy(counts,cities,D,1),1,'YIELD_FOOD')==4)
assert(R.EvaluateBits(D.byId.BAKERS_BAKERY,2,'ORIGIN',a).YIELD_FOOD==7)
''')

    def test_unknown_native_gate_or_missing_bit_is_rejected(self):
        for sql in (
            "UPDATE RequirementArguments SET Value=2 WHERE RequirementId='REQ_CSC_BAKERS_IMPORT_CONSUMER_ROUTE_BIT_1' AND Name='PropertyMinimum'",
            "DELETE FROM Modifiers WHERE ModifierId='MOD_CSC_BAKERS_IMPORT_CONSUMER_FOOD_BIT_4'",
            "UPDATE RequirementSets SET RequirementSetType='REQUIREMENTSET_TEST_ANY' WHERE RequirementSetId='REQSET_CSC_BAKERS_EXPORT_BAKERY_SUPPLY_PREREQ'",
        ):
            with self.subTest(sql=sql):
                db=compile_catalogue();db.execute(sql)
                with self.assertRaises(sqlite3.IntegrityError):db.executescript((MOD/'Data/CSC_Q_ALL_TradeRouteReader.sql').read_text())

    def test_unsupported_lifecycle_or_dynamic_scope_is_rejected(self):
        for modifier in ('MOD_CSC_BAKERS_IMPORT_CONSUMER_FOOD','MOD_CSC_BAKERS_EXPORT_BAKERY_SUPPLIED_PROP'):
            for flag in ('RunOnce','Permanent','NewOnly','Repeatable'):
                with self.subTest(modifier=modifier,flag=flag):
                    db=compile_catalogue()
                    db.execute('UPDATE Modifiers SET '+flag+'=1 WHERE ModifierId=?',(modifier,))
                    with self.assertRaises(sqlite3.IntegrityError):db.executescript((MOD/'Data/CSC_Q_ALL_TradeRouteReader.sql').read_text())
        db=compile_catalogue()
        db.execute("UPDATE DynamicModifiers SET CollectionType='COLLECTION_PLAYER_CITIES' WHERE ModifierType='MODIFIER_SINGLE_CITY_ADJUST_YIELD_CHANGE'")
        with self.assertRaises(sqlite3.IntegrityError):db.executescript((MOD/'Data/CSC_Q_ALL_TradeRouteReader.sql').read_text())

    def test_timeline_removes_imports_at_foundation_and_never_invents_renewal(self):
        self.vm().execute('''
local a,b=city(1,1),city(2,2)
local world={cities={['1:1']=a,['2:2']=b},routes={{origin='1:1',destination='2:2',observedThrough=4}},
 changes={{ready=2,city='1:1',field='quarters',key='DISTRICT_CSC_BAKERS_QUARTER',value=true}}}
local flows=assert(R.Forecast(world,D,1,10))
local food,culture=0,0
for _,s in ipairs(flows)do
 if s.yield=='YIELD_FOOD'then food=food+s.amount;assert(s.ready==0 and s.finish==2)end
 if s.yield=='YIELD_CULTURE'then culture=culture+s.amount;assert(s.ready==0 and s.finish==4)end
end
assert(food==2 and culture==2 and a.quarters.DISTRICT_CSC_BAKERS_QUARTER==nil)
world.changes={};world.routes[1].observedThrough=nil
for _,s in ipairs(R.Forecast(world,D,1,10))do assert(s.finish==1)end
''')

    def test_wrapped_counter_recovery_requires_known_removal_not_a_coverage_cutoff(self):
        self.vm().execute('''
local routes={}
for i=1,32 do routes[i]={origin='1:1',destination='2:2',observedThrough=i==32 and 4 or 10}end
local w={cities={['1:1']=city(1,1),['2:2']=city(2,2)},routes=routes}
local flows=assert(R.Forecast(w,D,1,10))
assert(#flows==0) -- One uncertain contributor cannot be assumed to have ended.
routes[32].removedAt=4 -- Explicit controlled removal is a different scenario input.
flows=assert(R.Forecast(w,D,1,10))
for _,s in ipairs(flows)do assert(s.ready==4 and s.finish==10)end
assert(amount(flows,1,'YIELD_FOOD')==62)
''')

    def test_native_minimum_duration_rounds_components_separately(self):
        self.vm().execute('''
assert(R.MinimumEnd(10,20,50,10)==25)
assert(R.MinimumEnd(10,20,67,-3)==20) -- floor13.4 + floor-2.01.
assert(R.MinimumEnd(10,0,50,-10)==11)
assert(R.MinimumEnd(nil,20,50,0)==nil)
assert(R.MinimumEnd(10,20,50,nil)==nil)
local w={cities={['1:1']=city(1,1)},routes={},changes={
 {ready=2,city='1:1',field='properties',key='P',value=1},
 {ready=2,city='1:1',field='properties',key='P',value=0}}}
assert(R.Forecast(w,D,1,10)==nil)
''')

    def test_gameplay_start_turn_qualifies_current_policy_window_without_mutating_ui_facts(self):
        self.vm().execute('''
local info={GlobalParameters={TRADE_ROUTE_TURN_DURATION_BASE={Value=20}},
 GameSpeeds={ONLINE={CostMultiplier=50}},Eras={[1]={EraType='ERA_MEDIEVAL'}},
 Eras_XP2={ERA_MEDIEVAL={Index=88,TradeRouteMinimumEndTurnChange=10}}}
local started,operation=5,-2089494188
local unit={GetOperationType=function()return operation end,GetOperationParameter=function()return started end}
local players={[1]={GetUnits=function()return{FindID=function()return unit end}end}}
local game={GetCurrentGameTurn=function()return 10 end,GetEras=function()return{GetCurrentEra=function()return 1 end}end}
local config={GetGameSpeedType=function()return'ONLINE'end}
local enums={MAKE_TRADE_ROUTE=0x8374d954,PARAM_TURN=0xa783eab4}
local facts={version=1,turn=9,cities={},routes={{origin='1:1',destination='2:2',native={TraderUnitPlayer=1,TraderUnitID=9}}}}
local q=CSC_TradeRouteFacts.QualifyWindows(facts,info,game,config,players,enums)
assert(q.durationStats.qualified==1 and q.routes[1].nativeStartTurn==5)
assert(q.routes[1].currentPolicyEarliestEnd==20 and q.routes[1].observedThrough==10)
assert(facts.routes[1].observedThrough==nil and q.turn==9 and q.durationTurn==10)
started=0
q=CSC_TradeRouteFacts.QualifyWindows(facts,info,game,config,players,enums)
assert(q.routes[1].currentPolicyEarliestEnd==15 and q.routes[1].observedThrough==5)
started=50
q=CSC_TradeRouteFacts.QualifyWindows(facts,info,game,config,players,enums)
assert(q.durationStats.unknown==1 and q.routes[1].observedThrough==1)
started=5;operation=0
q=CSC_TradeRouteFacts.QualifyWindows(facts,info,game,config,players,enums)
assert(q.durationStats.unknown==1)
operation=-2089494188;started=10
q=CSC_TradeRouteFacts.QualifyWindows(facts,info,game,config,players,enums)
assert(q.durationStats.unknown==1 and q.routes[1].observedThrough==1) -- New operation after observed endpoints.
started=5;facts.turn=8
q=CSC_TradeRouteFacts.QualifyWindows(facts,info,game,config,players,enums)
assert(q.durationStats.unknown==1) -- Older than the UI/Gameplay phase allowance.
facts.turn=11
q=CSC_TradeRouteFacts.QualifyWindows(facts,info,game,config,players,enums)
assert(q.durationStats.unknown==1) -- Future packet.
facts.turn=9
operation=-2089494188;config.GetGameSpeedType=function()error('No context')end
q=CSC_TradeRouteFacts.QualifyWindows(facts,info,game,config,players,enums)
assert(q.durationStats.unknown==1 and q.routes[1].observedThrough==1)
''')


if __name__=='__main__':unittest.main()
