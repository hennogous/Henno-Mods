import sqlite3
import unittest
from pathlib import Path

from lupa.lua51 import LuaRuntime


class WorkshopCustomerChoice(unittest.TestCase):
    def test_controller_only_exchange_adjustment_is_bounded_and_net_of_existing_cues(self):
        from rhai5_saved_building_replay import exchange_observer
        trace=Path(__file__).with_name('observe_workshop_customer_choice.lua').read_text(encoding='utf8')
        for budget in (0,12,24):
            with self.subTest(budget=budget):
                LuaRuntime().execute("""
                    local observeAllTradeCities=true
                    local events=0
                    local function print(key,...)assert(key~='CSC_EXCHANGE_ADJUSTMENT_FAULT')
                        if key=='CSC_EXCHANGE_ADJUSTMENT' then events=events+1 end end
                    local function owner()return 3 end
                    local player={GetID=owner}
                    local saved={owner=3,quarter=2,host=7,source=82,target=83,supplier=81}
                    local city={GetID=function()return 33 end,GetProperty=function(_,k)
                        return saved[k:match('EXCHANGE_(.+)')] end}
                    local paid,pillaged=1,false
                    local plot={GetOwner=owner,GetDistrictType=function()return -1 end,
                        GetAdjacencyYield=function()return paid end,GetResourceType=function()return -1 end,
                        GetImprovementType=function()return -1 end}
                    local choice={index=83,plot=plot}
                    local sv={own={choice}}
                    local ctx={surveys={[33]=sv},cityID=33,adjMult={HUB=1.2}}
                    local row={DistrictType='HUB',Index=7}
                    local facts={[82]={GetOwner=owner,GetDistrictType=function()return 2 end},
                        [81]={GetOwner=owner,GetImprovementType=owner,GetResourceType=owner,
                            IsImprovementPillaged=function()return pillaged end}}
                    local Map={GetPlotByIndex=function(i)return facts[i]end}
                    local GameInfo={Yields={YIELD_CSC_AI_PLACEMENT={Index=55}}}
                    local RH_DPL={BaseOf=function(r)return r.DistrictType end,ADJ_W=6,
                        TileScore=function()return 20,3,0,1,'',2,5 end}
                    RH_DPL.City=function(p,c,w,t)
                        return RH_DPL.TileScore(p,c,w,sv,row,choice)
                    end
                """ + exchange_observer(trace,budget) + """
                    local function offered()
                        local score,adj,aux,extra,tags,cluster,work=RH_DPL.City(player,city,ctx,77)
                        assert(adj==3 and aux==0 and extra==1 and tags=='' and cluster==2 and work==5)
                        return score-20
                    end
                    assert(math.abs(offered()-math.min(exchangeBudget,21.6))<0.0001)
                    paid=3;assert(math.abs(offered()-math.min(exchangeBudget,7.2))<0.0001)
                    paid=5;assert(offered()==0)
                    paid=-1;assert(offered()==0)
                    paid=0;pillaged=true;assert(offered()==0)
                    pillaged=false;sv.own={};assert(offered()==0)
                    assert(events==3)
                """)

    def test_resource_cost_observer_preserves_the_workshop_result_and_logs_once(self):
        source=Path(__file__).with_name('observe_workshop_material_cost.lua').read_text(encoding='utf8')
        LuaRuntime().execute("""
            local observedOwner,observedMaterialPlot=3,71
            local plot={GetIndex=function()return 71 end}
            local Game={GetCurrentGameTurn=function()return 17 end}
            local calls,records=0,0
            local RH_DPL={OverCost=function()calls=calls+1;return 33,'trait cost' end}
            local function print(key,turn,owner,at,res,imp,cost)
                assert(key=='CSC_WORKSHOP_MATERIAL_COST' and turn==17 and owner==3 and at==71)
                assert(res==0 and imp=='-' and cost==33)
                records=records+1
            end
        """ + source + """
            for _,pid in ipairs({1,3,3}) do
                local cost,description=RH_DPL.OverCost({ePlayer=pid},plot,0,nil,nil)
                assert(cost==33 and description=='trait cost')
            end
            assert(calls==3 and records==1)
        """)

    def test_future_partner_trial_redistributes_only_a_matched_service_edge(self):
        trial=Path(__file__).with_name('workshop_future_partner.sql').read_text(encoding='utf8')
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE CSC_AI_LiteProfile(Workshop);
            CREATE TABLE CSC_AbilityAttachModifiers(NotificationQuarter,AbilityIconTarget,ModifierId);
            CREATE TABLE Modifiers(ModifierId,SubjectRequirementSetId);
            CREATE TABLE RequirementSetRequirements(RequirementSetId,RequirementId);
            CREATE TABLE RequirementArguments(RequirementId,Name,Value);
            CREATE TABLE Buildings(BuildingType,PrereqDistrict,IsWonder);
            CREATE TABLE DistrictReplaces(ReplacesDistrictType,CivUniqueDistrictType);
            CREATE TABLE District_Adjacencies(DistrictType,YieldChangeId);
            CREATE TABLE Adjacency_YieldChanges(ID PRIMARY KEY,YieldType,YieldChange,TilesRequired);
            INSERT INTO CSC_AI_LiteProfile VALUES(0);
            INSERT INTO CSC_AbilityAttachModifiers VALUES('TEST','BUILDING_CSC_TEST_STAGE_3_SERVICE','MOD');
            INSERT INTO Modifiers VALUES('MOD','GATE');
            INSERT INTO RequirementSetRequirements VALUES('GATE','NESTED'),('INNER','BUILDING');
            INSERT INTO RequirementArguments VALUES('NESTED','RequirementSetId','INNER'),('BUILDING','BuildingType','MARKET');
            INSERT INTO Buildings VALUES('MARKET','HUB',0);
            INSERT INTO DistrictReplaces VALUES('HUB','UNIQUE_HUB'),('HUB','CUSTOM_HUB');
        """)
        quarter='DISTRICT_CSC_TEST_QUARTER'
        def ids(customer):
            return f'CSC_AI_CUSTOMER_{customer}__{quarter}',f'CSC_AI_QUARTER_{quarter}__{customer}'
        def amounts(customer):
            return tuple(db.execute('SELECT YieldChange FROM Adjacency_YieldChanges WHERE ID=?',(key,)).fetchone()[0]
                         for key in ids(customer))
        for customer in ('HUB','UNIQUE_HUB','TRADE_ONLY','CUSTOM_HUB'):
            for key,host in zip(ids(customer),(customer,quarter)):
                amount=4 if customer=='CUSTOM_HUB' and host==quarter else 1
                db.execute('INSERT INTO District_Adjacencies VALUES(?,?)',(host,key))
                db.execute("INSERT INTO Adjacency_YieldChanges VALUES(?,'YIELD_CSC_AI_PLACEMENT',?,1)",(key,amount))
        db.executescript(trial)
        self.assertEqual(amounts('HUB'),(1,1))
        db.execute('UPDATE CSC_AI_LiteProfile SET Workshop=1')
        db.executescript(trial)
        self.assertEqual(amounts('HUB'),(2,0))
        self.assertEqual(amounts('UNIQUE_HUB'),(2,0))
        self.assertEqual(amounts('TRADE_ONLY'),(1,1))
        self.assertEqual(amounts('CUSTOM_HUB'),(1,4))

    def test_scoring_and_return_values_survive_observation(self):
        source=Path(__file__).with_name('observe_workshop_customer_choice.lua').read_text(encoding='utf8')
        LuaRuntime().execute("""
            local observedOwner,observedCity=1,7
            local observeAllTradeCities=false
            local events={}
            local function print(key,...) events[key]=(events[key] or 0)+1 end
            local player={GetID=function()return 1 end}
            local city={GetID=function()return 7 end}
            local other={GetID=function()return 8 end}
            local row={DistrictType='HUB'}
            local typeCalls,siteCalls=0,0
            local function typeScore()typeCalls=typeCalls+1;return 5 end
            local function tileScore()siteCalls=siteCalls+1;return 14,2,nil,0,nil,1,0 end
            local planner={TypeScore=typeScore,TileScore=tileScore,BaseOf=function()return 'BASE' end}
            local RH_DPL=planner
            local function sampledCity(p,c,ctx)
                assert(planner.TypeScore(ctx,row,{})==5)
                local score,adj,aux,extra,tags,cluster,work=planner.TileScore(p,c,ctx,{},row,{index=19,plot=ctx.plot})
                assert(score==14 and adj==2 and aux==nil and extra==0 and tags==nil and cluster==1 and work==0)
                if ctx.fail then error('original failure') end
                return nil,3,nil
            end
            planner.City=sampledCity
        """ + source + """
            local function check(...) assert(select('#',...)==3 and select(2,...)==3) end
            check(planner.City(player,other,{},11))
            assert(events.CSC_WORKSHOP_CUSTOMER_PASS==nil)
            check(planner.City(player,city,{prof={strong={BASE={
                {giver='DISTRICT_CSC_TEST_QUARTER',gain=2},{giver='DISTRICT_DAM',gain=2}}}}},11))
            local ok,err=pcall(planner.City,player,city,{fail=true,prof={strong={}}},12)
            assert(not ok and string.find(err,'original failure'))
            assert(planner.TypeScore==typeScore and planner.TileScore==tileScore)
            assert(typeCalls==3 and siteCalls==3 and events.CSC_WORKSHOP_CUSTOMER_PASS==2)
            assert(events.CSC_WORKSHOP_CUSTOMER_TYPE==2 and events.CSC_WORKSHOP_CUSTOMER_SITE==2)
            assert(events.CSC_WORKSHOP_QUARTER_PARTNER==2)
            assert(events.CSC_WORKSHOP_SITE_CONTEXT==nil)
            observeAllTradeCities=true
            local function none() return -1 end
            check(planner.City(player,other,{plot={GetOwner=none,GetResourceType=none,
                GetImprovementType=none,GetDistrictType=none}},13))
            assert(events.CSC_WORKSHOP_SITE_CONTEXT==1 and events.CSC_WORKSHOP_CUSTOMER_PASS==3)
            assert(typeCalls==4 and siteCalls==4 and planner.TypeScore==typeScore and planner.TileScore==tileScore)
        """)
