"""Keep calibration overlays separate from live Lite and preserve pair thresholds."""
from pathlib import Path
import sqlite3
import unittest

from lupa.lua51 import LuaRuntime

from lite_customer_price_trial import (ceiling_variant, closing_seller_variant, exact_variant,
                                       peer_variant, variant)
from rhai5_delivery import LUA, SQL
from test_lite_lifecycle import section


class PriceTrial(unittest.TestCase):
    def test_customer_first_uses_existing_six_weight_only_for_the_served_equal_site(self):
        from lite_customer_price_trial import opening_price_trial
        source=Path(__file__).resolve().parents[4]/'Civ Supply Chains'/LUA
        pin=opening_price_trial({LUA:source.read_bytes(),SQL:b'fixed'},1,9,'DISTRICT_TEST')
        self.assertEqual(pin[SQL],b'fixed')
        text=pin[LUA].decode('utf-8-sig')
        vm=LuaRuntime()
        vm.compile(text)
        price=text[text.index('function servicePolicy.priceCustomerSite('):text.index('-- Clear the previous bundle')]
        opening=text[text.index('                    if pattern and pattern.gain==1 and not pattern.weight'):
                     text.index('                    if pattern and (not best or target.priority>best.rank or')]
        vm.execute("""
            local servicePolicy,DB={}, {MakeHash=function(id)return id end}
            local p='CSC_AI_SERVICE_SITE_WEIGHTED_DISTRICT_TEST__P_ANY_DISTRICT_AT_2'
            local n='CSC_AI_SERVICE_SITE_WEIGHTED_DISTRICT_TEST__N_FEATURE_FOREST_AT_1'
            local patternIds={[p]=p,[n]=n}
            local Game={GetCurrentGameTurn=function()return 22 end}
            local print=function()end
            local workshop,pid,cid=0,1,9
            local focus={step='layout',quarter=3,host=1,target=15,source=11,seller=9}
            local ring={baseWorking=1}
            local snapshot={supplierRings={[3]={[11]=ring}}}
            local target={priority=4,site={index=15}}
            local rival={owned=true,value=2}
            local rows={target,rival}
            local host={Index=1,DistrictType='DISTRICT_TEST'}
            local yields=2
            local function ordinaryAdjacency(row)return row.value end
            local function noWorse(a,b)return a>=b end
        """ + price + """
            local function check()
                local pattern={gain=1,terms={{clue='ANY_DISTRICT',tiles=2},
                    {clue='FEATURE_FOREST',tiles=1,negative=true}}}
        """ + opening + """
                if pattern.weight then
                    assert(pattern.terms[1].id==p and pattern.terms[2].id==n)
                end
                return pattern.weight
            end
            assert(check()==6)
            for _,case in ipairs({{rival,'value',3},{rival,'value',false},
                    {rival,'sharedPoint',true},{ring,'baseWorking',0},{focus,'seller',8},
                    {focus,'target',14},{focus,'host',2},{target,'priority',6},{focus,'step','customer'}}) do
                local old=case[1][case[2]]
                case[1][case[2]]=case[3];assert(not check());case[1][case[2]]=old
            end
            workshop=1;assert(not check());workshop=0
            patternIds[n]=nil;assert(not check())
        """)

    def test_available_producer_only_primes_spare_buyer_slot(self):
        source=Path(__file__).resolve().parents[4]/'Civ Supply Chains'/LUA
        text=source.read_text(encoding='utf-8-sig')
        vm=LuaRuntime()
        vm.compile(text)
        vm.execute("""
            local workshop,buildable,damaged,built=0,true,false,false
            local servicePolicy={nativeBuyer=function()return true end}
            local link={paired=true,service=true,stage=3,seller={Index=17,Hash=101},
                buyer={BuildingType='CUSTOMER'},parents={{BuildingType='PARENT'}}}
            local replacements,byHost={},{[1]={[38]={link}}}
            local city={GetID=function()return 7 end}
            local stock={HasBuilding=function()return built end}
            local district={GetX=function()return 1 end,GetY=function()return 2 end,
                IsComplete=function()return true end,IsPillaged=function()return damaged end}
            local source={GetID=function()return 8 end,GetOwner=function()return 5 end,
                GetBuildings=function()return stock end,
                GetDistricts=function()return {GetDistrict=function()return district end} end}
            local Cities={GetPlotPurchaseCity=function()return source end}
            local Map={GetPlotByIndex=function()return district end}
            local Players={[5]={}}
            local ExposedMembers={CSC_Adjacency={CanProduceItem=true}}
            local function canCityProduce(ui,snapshot,pid,cid,hash)
                assert(pid==5 and cid==8 and hash==101)
                return buildable
            end
            local function producerUnlocked(_,_,_,item)return item.BuildingType=='PARENT' end
            local function operating()return false end
            local plan={quarter=38,source=10,seller=8,step='customer',working=true}
            local site={host=1,admitted=true,confident=true,plot=11}
            local s={actualCustomer=site,links={[1]={[11]=plan}}}
        """ + text[text.index('    local function futureBuyer('):text.index('    function servicePolicy.finishBuildings(')] + """
            local function test()return futureBuyer(city,5,s,true) end
            assert(test()=='PARENT' and not futureBuyer(city,5,s))
            link.buyer.BuildingType='PARENT'
            link.sale={id='EARLY'}
            local name,deal,early=test()
            assert(name=='PARENT' and not deal and early)
            link.buyer.BuildingType='CUSTOMER'
            for _,pair in ipairs({{site,'admitted'},{site,'confident'},{plan,'working'}}) do
                pair[1][pair[2]]=false;assert(not test());pair[1][pair[2]]=true
            end
            damaged=true;assert(not test());damaged=false
            built=true;assert(not test());built=false
            buildable=false;assert(not test());buildable=true
            plan.seller=9;assert(not test());plan.seller=8
            local ui=ExposedMembers.CSC_Adjacency
            ExposedMembers.CSC_Adjacency=nil;assert(not test());ExposedMembers.CSC_Adjacency=ui
            workshop=1;assert(not test());workshop=0
            link.stage=4;plan.specialty=true;assert(not test())
            plan.queuedSeller=17;plan.ready=true;assert(test()=='PARENT')
        """)

    def test_real_trade_can_prime_only_its_own_sellers_other_buyer(self):
        for with_parent in (False,True):
            with self.subTest(with_parent=with_parent):
                self.check_closing_seller(with_parent)

    def check_closing_seller(self, with_parent):
        source=Path(__file__).resolve().parents[4]/'Civ Supply Chains'/LUA
        pinned={LUA:source.read_bytes(),SQL:b'unmodified'}
        payload=closing_seller_variant(pinned,5,7,125,include_parent=with_parent)
        self.assertEqual(payload[SQL],pinned[SQL])
        text=payload[LUA].decode('utf-8-sig')
        vm=LuaRuntime()
        vm.compile(text)
        vm.execute("""
            local servicePolicy={nativeBuyer=function()return true end}
            local buyer={BuildingType='CUSTOMER'}
            local seller={Index=17,BuildingType='PRODUCER'}
            local GameInfo={Buildings={[88]={BuildingType='EARLIER'}}}
            local prerequisites={[17]={88}}
            local link={paired=true,service=true,stage=3,seller=seller,buyer=buyer,producers={[88]=true}}
            local replacements,byHost={},{[1]={[38]={link}}}
            local city={GetID=function()return 7 end,GetOwner=function()return 5 end,
                        GetBuildings=function()return {} end}
            local Cities={GetPlotPurchaseCity=function()return city end}
            local Map={GetPlotByIndex=function()return {} end}
            local Players={[5]={}}
            local turn=125
            local Game={GetCurrentGameTurn=function()return turn end}
            local function producerUnlocked()return true end
            local function operating()return false end
            local lead={source=10,target=12,band=4,side='seller',name='PRODUCER'}
            local plan={quarter=38,source=10,seller=7,step='customer',working=true}
            local site={host=1,admitted=true,confident=true,plot=11}
            local s={firstBuilding=lead,actualCustomer=site,links={[1]={[11]=plan}}}
        """ + text[text.index('    local function futureBuyer('):text.index('    function servicePolicy.finishBuildings(')] + """
            local function test()return futureBuyer(city,5,s,true) end
            assert(test()=='CUSTOMER')
            for key,other in pairs({name='OTHER',source=14,target=11,band=3,side='buyer'}) do
                local old=lead[key]; lead[key]=other; assert(not test()); lead[key]=old
            end
            site.confident=false;assert(not test());site.confident=true
            plan.working=false;assert(not test());plan.working=true
            plan.seller=2;assert(not test());plan.seller=7
            lead.name='EARLIER'
            assert((test()=='CUSTOMER')==""" + str(with_parent).lower() + """)
            link.stage=4;assert(not test());link.stage=3
            link.producers[88]=nil;assert(not test());link.producers[88]=true
            s.firstBuilding=nil;assert(not test());s.firstBuilding=lead
            lead.name='PRODUCER'
            turn=124;assert(not test())
            plan.ready=true;plan.queuedSeller=17;assert(test()=='CUSTOMER')
        """)

    def test_ceiling_reuses_priority_only_for_the_isolated_two_unit_case(self):
        source = Path(__file__).resolve().parents[4]/'Civ Supply Chains'/LUA
        pinned = {LUA:source.read_bytes(),SQL:b'unmodified'}
        payload = ceiling_variant(pinned,2,7,'DISTRICT_TEST',175)
        self.assertEqual(payload[SQL],pinned[SQL])
        self.assertNotIn(b'CSC_CEILING_TRIAL',pinned[LUA])
        text=payload[LUA].decode('utf-8-sig')
        vm=LuaRuntime()
        vm.compile(text)
        check=vm.execute("""
            local servicePolicy={}
            local patternIds={}
            local DB={MakeHash=function(id)return id end}
            local function print()end
        """ + text[text.index('function servicePolicy.priceCustomerSite('):text.index('-- Clear the previous bundle')] + """
            return function(when,cid,available,gain,precise)
                local host={DistrictType='DISTRICT_TEST'}
                local pid,target=2,{site={index=22}}
                local Game={GetCurrentGameTurn=function()return when end}
                local pattern={gain=gain,terms={{clue='A',tiles=2},{clue='B',negative=true,tiles=1}}}
                for _,name in ipairs({'PRIORITY','WEIGHTED'}) do
                    local key='CSC_AI_SERVICE_SITE_'..name..'_DISTRICT_TEST__'
                    local p,n=key..'P_A_AT_2',key..(name=='PRIORITY' and 'N_B' or 'N_B_AT_1')
                    patternIds[p]=p
                    patternIds[n]=(available or name=='WEIGHTED') and n or nil
                end
        """ + text[text.index('                    if pattern and precise then'):
                   text.index('                    elseif pattern and workshop==0 then')] + """
                end
                return (pattern.weight or 0)*pattern.gain
            end
        """)
        self.assertEqual(check(175,7,True,2,True),36)
        self.assertEqual(check(175,7,False,2,True),12)
        self.assertEqual(check(174,7,True,2,True),12)
        self.assertEqual(check(175,6,True,2,True),12)
        self.assertEqual(check(175,7,True,2,False),0)
        self.assertEqual(check(175,7,True,3,True),18)

    def test_release_accepts_one_equivalent_neighbor_of_the_same_supplied_quarter(self):
        LuaRuntime().execute("""
            local workshop=0
            local servicePolicy={}
            local ordinaryYields={'GOLD','FAITH'}
        """ + section('local function noWorse(', 'local function ordinaryAdjacency(') +
            section('function servicePolicy.sharedCustomerSite(', '-- Price the complete signed expression') + """
            local function row(i,gold,share)
                return {owned=true,site={index=i},priority=6,sharedPoint=share,
                        ordinaryAdjacency={GOLD=gold,FAITH=0}}
            end
            local a,b,c=row(1,1,false),row(2,1,true),row(3,0,false)
            local links={{working=true,source=10},{working=true,source=10},{working=true,source=10}}
            local function price()
                return servicePolicy.sharedCustomerSite({gain=2},{Index=7},{a,b,c},a,{links={[7]=links}})
            end
            assert(price()==2)
            workshop=1;assert(not price());workshop=0
            links[2].source=11;assert(not price());links[2].source=10
            links[1].working=false;assert(not price());links[1].working=true
            links[2].working=false;assert(not price());links[2].working=true
            b.sharedPoint=false;assert(not price());b.sharedPoint=true
            a.ordinaryAdjacency.GOLD=0;b.ordinaryAdjacency.GOLD=0;assert(not price())
            a.ordinaryAdjacency.GOLD=1;b.ordinaryAdjacency.GOLD=1
            c.ordinaryAdjacency.FAITH=1;assert(not price());c.ordinaryAdjacency.FAITH=0
            c.ordinaryAdjacency.GOLD=1;c.sharedPoint=true;assert(not price())
            c.ordinaryAdjacency=nil;c.sharedPoint=false;assert(not price())
            c.owned=false;assert(price()==2) -- solver independently checks spill onto frontier
            a.priority=5;assert(not price())
        """)

    def test_lite_requires_matching_actual_returns_and_preserves_superior_alternatives(self):
        source = Path(__file__).resolve().parents[4]/'Civ Supply Chains'/LUA
        text=source.read_text(encoding='utf-8-sig')
        vm=LuaRuntime()
        vm.compile(text)
        helper=text[text.index('    function servicePolicy.saleCoversGap('):text.index('    function servicePolicy.finishBuildings(')]
        check=vm.execute("""
            local servicePolicy={}
            local ordinaryYields={'GOLD','FAITH'}
            local Game={GetCurrentGameTurn=function()return 7 end}
            local Map={GetPlotByIndex=function()return {}end}
            local function print()end
            local deal={id='DEAL',rate=0.101}
            local function futureBuyer()return 'BUYER',deal end
        """ + helper + """
            return function(pop,improvement,tar,rival,hasGold,otherReturn,ready)
                local city={GetID=function()return 1 end,GetPopulation=function()return pop end}
                deal.legs={{yield=hasGold and 'GOLD' or 'SCIENCE',amount=1},{yield='FOOD',amount=1}}
                if otherReturn then deal.legs[3]={yield='PRODUCTION',amount=1} end
                local plan={seller=1,source=2}
                local target={ready=ready,site={index=3,plot={GetImprovementType=function()return improvement end}}}
                local row={owned=true,site={index=4}}
                return servicePolicy.saleCoversGap(city,5,{Index=9},{links={[9]={[3]=plan}}},target,row,
                    {GOLD=tar,FAITH=0},{GOLD=rival,FAITH=0})
            end
        """)
        self.assertTrue(check(10,1,1,2,True,True,True))
        for args in [(9,1,1,2,True,True,True),(10,1,0,2,True,True,True),
                     (10,1,3,4,True,True,True),(10,1,1,2,False,True,True),
                     (10,1,1,2,True,False,True),(10,1,1,2,True,True,False)]:
            self.assertFalse(check(*args))

    def test_exact_fallback_adds_only_missing_thresholds_for_the_pinned_host(self):
        source = Path(__file__).resolve().parents[4]/'Civ Supply Chains'
        data = {p:(source/p).read_bytes() for p in (LUA,SQL)}
        payload = exact_variant(data,1,7,'DISTRICT_TEST',100)
        LuaRuntime().compile(payload[LUA].decode('utf-8-sig'))
        sql=payload[SQL].decode()
        extra=sql[sql.index('INSERT INTO CSC_AI_WeightedServiceSiteRules (Source, Rule,'):
                  sql.index('DROP TABLE CSC_AI_LiteServiceSiteRules;')]
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE CSC_AI_LiteProfile(Workshop);
            INSERT INTO CSC_AI_LiteProfile VALUES(1);
            CREATE TABLE CSC_AI_WeightedServiceSiteRules(
                Source,Rule TEXT PRIMARY KEY,ModifierType,Amount,TilesRequired,SiteYield);
        """)
        for district in ('TEST','OTHER'):
            for n in range(1,7):
                for sign,value in [('P',1),('N',-1)]:
                    name=f'CSC_AI_SERVICE_SITE_WEIGHTED_DISTRICT_{district}__{sign}_TERRAIN_GRASS_AT_{n}'
                    db.execute("INSERT INTO CSC_AI_WeightedServiceSiteRules VALUES('T',?,'MODIFIER_CSC_VOC_TERRAIN',?,?,'Y')",
                               (name,value,n))
        priority="""SELECT TilesRequired,Amount FROM CSC_AI_WeightedServiceSiteRules
            WHERE SiteYield='YIELD_CSC_AI_SITE_PRIORITY' ORDER BY 1,2"""
        db.executescript(extra)
        self.assertEqual(list(db.execute(priority)),[])
        db.execute("UPDATE CSC_AI_LiteProfile SET Workshop=0")
        db.executescript(extra)
        self.assertEqual(list(db.execute(priority)),[(2,-1),(3,-1),(3,1),(4,-1),(4,1)])
        self.assertEqual(db.execute("SELECT COUNT(*) FROM CSC_AI_WeightedServiceSiteRules WHERE SiteYield='Y'").fetchone()[0],24)

    def test_shared_peer_replay_preserves_other_signals(self):
        source = Path(__file__).resolve().parents[4]/'Civ Supply Chains'/LUA
        pinned = {LUA:source.read_bytes(),SQL:b'unmodified'}
        payload = peer_variant(pinned,1,7,'DISTRICT_TEST',175)
        self.assertEqual(payload[SQL],pinned[SQL])
        self.assertNotIn(b'CSC_PEER_TRIAL',pinned[LUA])
        vm = LuaRuntime()
        text = payload[LUA].decode('utf-8-sig')
        vm.compile(text)
        block = text[text.index('-- Replay only. Test a valid tie'):text.index('if pattern and precise then')]
        check = vm.execute("""
            return function(when,city,source,better,points,shared)
                local workshop,precise,pid,cid=0,false,1,city
                local Game={GetCurrentGameTurn=function()return when end}
                local host={Index=5,DistrictType='DISTRICT_TEST'}
                local pattern={gain=points}
                local target={priority=6,site={index=44}}
                local rows={target,{owned=true,site={index=45},sharedPoint=shared}}
                local snapshot={links={[5]={[44]={source=8,working=true},[45]={source=source,working=true}}}}
                local servicePolicy={priceCustomerSite=function(p)p.weight=6 end}
                local function ordinaryAdjacency()return {}end
                local function noWorse()return not better end
                local function print()end
        """ + block + """
                return pattern.weight or 0
            end
        """)
        self.assertEqual(check(175,7,8,False,2,True),6)
        for args in [(174,7,8,False,2,True),(175,1,8,False,2,True),(175,7,9,False,2,True),
                     (175,7,8,True,2,True),(175,7,8,False,1,True),(175,7,8,False,2,False)]:
            self.assertEqual(check(*args),0)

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
