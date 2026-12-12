"""Verify the active-Quarter probe leaves normal forecasts in control."""
import unittest

from lupa.lua51 import LuaRuntime

from lite_construction_forecast import HERE, observed, read
from test_lite_lifecycle import section


class UnderConstruction(unittest.TestCase):
    fixture = """
                local prefix,primaryKey,secondaryKey='TEST_','first','second'
                local servicePolicy={clear=function() end}
                local current,working,complete,broken,river,tech,online='QUARTER',1,false,false,true,true,true
                local Map={GetPlot=function()return {GetOwner=function()return 1 end,
                    GetDistrictType=function()return 7 end,GetIndex=function()return 41 end,
                    IsRiver=function()return river end}end}
                local player={GetTechs=function()return {HasTech=function()return tech end}end}
                local Players={[1]=player}
                local Game={GetCurrentGameTurn=function()return 139 end}
                local GameInfo={Districts={QUARTER={Index=7}},Technologies={ENGINEERING={Index=1}},
                    Buildings={[8]={BuildingType='BUILDING_CSC_BAKERS_RIVER_ACCESS'}}}
                local profiles={[7]={}}
                local prerequisites={[2]={8}}
                local replacements={}
                local seller={Index=2,PrereqTech='ENGINEERING',BuildingType='WATER_MILL',MustPurchase=0,IsWonder=0}
                local byHost={[3]={[7]={{stage=2,paired=true,seller=seller,buyer={Index=4}}}}}
                local function operating() return online end
                local function object(x)
                    return {GetX=function()return x end,GetY=function()return 3 end,
                        GetIndex=function()return 40+x end,GetDistrictType=function()return 3 end,
                        IsComplete=function()return x==2 or complete end,IsPillaged=function()return broken end}
                end
                local function inspectRing()return {baseWorking=working,hosts={object(2)}}end
                local function get(o,k)return o[k]end
                local function set(o,k,v)o[k]=v end
                local center={GetProperty=get,SetProperty=set}
                local binds=0
                local city={GetOwner=function()return 1 end,GetID=function()return 123 end,
                    GetBuildQueue=function()return {CurrentlyBuilding=function()return current end}end,
                    GetDistricts=function()return {GetDistrict=function(_,i)return object(i==7 and 1 or 2)end}end,
                    GetBuildings=function()return {HasBuilding=function()return false end}end,
                    GetProperty=get,SetProperty=set,AttachModifierByID=function()binds=binds+1 end}
                local Cities={GetPlotPurchaseCity=function()return city end}
                local print=function()end
            """

    def test_only_live_supplied_orders_and_safe_handoff(self):
        trial=read(HERE/'lite_construction_forecast.lua')
        for amount in (0,48):
            LuaRuntime().execute(self.fixture+trial.replace('local amount=0',f'local amount={amount}')+"""
                local function step(active)
                    servicePolicy.constructionTrial(city,center,1)
                    assert((center.CSC_TEST_UNDER_CONSTRUCTION=='WATER_MILL')==active)
                end
                step(true)
                assert(center.TEST_WATER_MILL=="""+str(amount//48)+""")
                current='SETTLER';step(false);assert(center.TEST_WATER_MILL==0)
                current='QUARTER';river=false;step(false)
                river=true;tech=false;step(false)
                tech=true;online=false;step(false)
                online=true;working=0;step(false)
                working=1;broken=true;step(false)
                broken=false;step(true);assert(binds==1)
                complete=true;center.second='WATER_MILL';center.TEST_WATER_MILL=2
                step(false);assert(center.TEST_WATER_MILL==2)
                complete=false;center.second=nil;step(true)
                servicePolicy.clear(city,center);assert(center.TEST_WATER_MILL==0)
            """)

    def test_shared_planner_borrows_a_slot_and_preserves_a_real_closing_offer(self):
        model = section('local function enable(city,center,name,closes)',
                        '    local clear,review=servicePolicy.clear,servicePolicy.review')
        LuaRuntime().execute(self.fixture+"""
            local function flag(x)return x==1 or x==true end
            local plotKey='plot'
            center.GetOwner=city.GetOwner
            center.GetIndex=function()return 100 end
        """+model+"""
            local function step()servicePolicy.prepareConstruction(city,center,1)end
            river=false;step();assert(binds==0)
            river=true;working=0;step();assert(binds==0)
            working=1;online=false;step();assert(binds==0)
            online=true;step();step();assert(binds==1 and center.TEST_WATER_MILL==1)
            publish(city,center,'A','B')
            assert(center.TEST_WATER_MILL==0 and not center.CSC_AI_LITE_CONSTRUCTION_SELLER)
            step();assert(center.TEST_WATER_MILL==0)
            publish(city,center,'A',nil)
            step();assert(center.TEST_WATER_MILL==1)
            current='SETTLER';step();assert(center.TEST_WATER_MILL==0)
            current='QUARTER';step();assert(center.TEST_WATER_MILL==1)
            publish(city,center,'A','WATER_MILL',false,true)
            complete=true;step()
            assert(not center.CSC_AI_LITE_CONSTRUCTION_SELLER and center.TEST_WATER_MILL==2)
            publish(city,center,nil,nil);assert(center.TEST_WATER_MILL==0)
        """)

    def test_prepare_one_local_parent_for_a_waiting_service(self):
        model = section('local function enable(city,center,name,closes)',
                        '    local clear,review=servicePolicy.clear,servicePolicy.review')
        LuaRuntime().execute(self.fixture+"""
            local function flag(x)return x==1 or x==true end
            local plotKey='plot'
            center.GetOwner=city.GetOwner
            center.GetIndex=function()return 100 end
            local links=byHost[3][7]
            local direct=links[1]
            local parent={Index=5,BuildingType='EARLY',PrereqTech='ENGINEERING'}
            local later={Index=6,BuildingType='LATER'}
            prerequisites[6]={8,5}
            local nextStage={stage=3,paired=true,seller=later,buyer={Index=9},
                service=true,producers={[5]=parent}}
            links[1]=nextStage
        """+model+"""
            local function step(expected)
                servicePolicy.prepareConstruction(city,center,1)
                assert(center.CSC_AI_LITE_CONSTRUCTION_SELLER==expected)
            end
            step('EARLY')
            nextStage.service=false;step(nil)
            nextStage.service=true;tech=false;step(nil)
            tech=true;online=false;step(nil)
            online=true;working=0;step(nil)
            working=1;links[2]=direct;step('WATER_MILL')
            links[1],links[2]=links[2],links[1];step('WATER_MILL')
            river=false;step('EARLY')
            city.GetBuildings=function()return {HasBuilding=function(_,id)return id==8 end}end
            step(nil)
            assert(center.TEST_EARLY==0 and center.TEST_WATER_MILL==0)
        """)

    def test_first_selection_and_forecast_in_same_city(self):
        lines=['CSC_SELLER_FOUNDATION\t12\t3\t77\tLAND\t125\tDISTRICT_CSC_Q\tfalse\t33\t40\tDISTRICT_CSC_Q\t3\t7',
               'CSC_TEST_CONSTRUCTION\t12\t3\t77\t125\t124\tBUILDING_MILL\t48',
               'CSC_BUILDING_COMPETITION\t12\t3\t77\tLAND\tBUILDING_MILL\t-\t-\tfalse\t48\tfalse']
        orders=['11,3,LAND,,CONTRACT 5,SUBMITTED,NO_UNIT,BUILDING_X,NO_DISTRICT,VALUE 300',
                '12,3,LAND,,CONTRACT 1,COMPLETED,NO_UNIT,NO_BUILDING,DISTRICT_CSC_Q',
                '12,4,LAND,,,UNIT_ARCHER,Defense,CONTRACT 6',
                '12,3,LAND,,,BUILDING_X,Build City Building,CONTRACT 5',
                '14,3,LAND,,,BUILDING_MILL,Default Specialization,,,Value 100']
        row,=observed(lines,[o.split(',') for o in orders])
        self.assertEqual((row['hint']['target'],row['preview']),(124,'48'))
        self.assertEqual(row['choice']['contract'],dict(turn=11,value='VALUE 300'))
        self.assertIsNone(row['choice']['direct_value'])

    def test_integrated_offer_and_same_turn_selection(self):
        lines=['CSC_LITE_CONSTRUCTION_SELLER\t138\t5\t45\t86\t85\tBUILDING_MILL',
               'CSC_SELLER_FOUNDATION\t138\t5\t45\tFORRES\t86\tDISTRICT_CSC_Q\tfalse\t33\t40\tDISTRICT_CSC_Q\t3\t7']
        orders=['138,5,FORRES,,CONTRACT 5,COMPLETED,NO_UNIT,NO_BUILDING,DISTRICT_CSC_Q',
                '138,5,FORRES,,,BUILDING_MILL,Default Specialization,,,Value 9927.2']
        row,=observed(lines,[o.split(',') for o in orders])
        self.assertEqual(row['hint'],dict(seller='BUILDING_MILL',target=85,amount=48))
        self.assertIsNone(row['preview'])
        self.assertEqual(row['choice']['direct_value'],'Value 9927.2')
