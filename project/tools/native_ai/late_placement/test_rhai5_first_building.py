"""Exercise the RHAI5 opening cue independently of a live game or CE."""
from pathlib import Path
import sqlite3
import unittest

from lupa.lua51 import LuaRuntime

from rhai5_saved_building_replay import opening_policy


HERE = Path(__file__).parent


class FirstBuildingTest(unittest.TestCase):
    def test_one_first_step_in_the_right_city_then_yield_to_closers(self):
        vm = LuaRuntime()
        vm.execute("""
            servicePolicy={
                advanceChain=function(_,_,_,_,_,_,s) s.readyProducer=previous end,
                readyBuyer=function(_,_,s) s.readyProducer=closer or s.readyProducer end}
            local seller={Index=1,Hash=101,BuildingType='Mill'}
            local other={Index=3,Hash=103,BuildingType='Alternative'}
            local buyer={Index=2,Hash=102,BuildingType='Customer'}
            investments={[10]={{role='producer',stage=2,building=seller},
                {role='producer',stage=2,building=other},{role='customer',stage=2,building=buyer,host=20}}}
            replacements={[21]=20};baseBuilding={[2]=7};sellerForBuyer={[7]={[1]=true}}
            ExposedMembers={CSC_Adjacency={CanProduceItem=true}}
            local source={GetID=function()return 41 end,GetX=function()return 5 end,GetY=function()return 10 end,
                GetBuildings=function()return {HasBuilding=function()return made end}end}
            local host={IsComplete=function()return not unfinished end,IsPillaged=function()return damaged end,
                GetX=function()return 6 end,GetY=function()return 10 end,GetDistrictType=function()return 21 end}
            local partner={GetID=function()return 42 end,GetOwner=function()return owner end,
                GetDistricts=function()return {GetDistrict=function()return host end}end,
                GetBuildings=function()return {HasBuilding=function()return bought end}end}
            Map={GetPlot=function()return {GetIndex=function()return 9 end}end}
            Cities={GetPlotPurchaseCity=function()return partner end}
            canCityProduce=function(_,_,pid,cid,hash)
                assert(pid==4 and ((cid==41 and hash==101) or (cid==42 and hash==102)))
                return hash~=locked
            end
            owner=4
            function offer(working)
                local s={}
                servicePolicy.advanceChain(source,{GetID=function()return 4 end},81,{district={Index=10}},
                    {baseWorking=working,hosts={host}},host,s)
                servicePolicy.readyBuyer(source,4,s)
                return s.readyProducer and s.readyProducer.building
            end
        """)
        vm.execute((HERE/'ai_lite_rhai5_first_building.lua').read_text())
        vm.execute("""
            assert(offer(1)=='Mill' and offer(0)==nil)
            owner=3;assert(offer(1)==nil);owner=4
            locked=101;assert(offer(1)==nil);locked=102;assert(offer(1)==nil);locked=nil
            made=true;assert(offer(1)==nil);made=false
            bought=true;assert(offer(1)==nil);bought=false
            unfinished=true;assert(offer(1)==nil);unfinished=false
            damaged=true;assert(offer(1)==nil);damaged=false
            previous={building='Prerequisite'};assert(offer(1)=='Prerequisite');previous=nil
            closer={building='Customer'};assert(offer(1)=='Customer')
        """)

    def test_control_unchanged_and_trait_deduplicated_across_industries(self):
        sql=b'-- baseline'
        script=(HERE/'ai_lite_city_building_value.lua').read_text().encode()
        self.assertEqual(opening_policy(script,sql,'control'),(script,sql))
        seller,plain=opening_policy(script,sql,'seller')
        untouched,direct=opening_policy(script,sql,'trait')
        self.assertEqual((untouched,plain),(script,sql))
        self.assertEqual(opening_policy(script,sql,'both'),(seller,direct))
        db=sqlite3.connect(':memory:')
        db.executescript("""
            CREATE TABLE AiListTypes(ListType);
            CREATE TABLE AiLists(ListType,LeaderType,System);
            CREATE TABLE AiFavoredItems(ListType,Item,Favored,Value);
            CREATE TABLE CSC_AI_LightInvestments(BuildingType,Role,Stage);
            INSERT INTO CSC_AI_LightInvestments VALUES
                ('Mill','producer',2),('Mill','producer',2),('Workshop','producer',2),
                ('Granary','customer',2),('Bakery','producer',3);
        """)
        db.executescript(direct.decode())
        self.assertEqual(db.execute('SELECT Item FROM AiFavoredItems ORDER BY 1').fetchall(),
                         [('Mill',),('Workshop',)])
