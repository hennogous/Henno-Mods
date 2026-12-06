"""Check the mapped buyer on the actual neighboring district's plot."""
from pathlib import Path
import unittest

from lupa.lua51 import LuaRuntime


class OperatingCustomer(unittest.TestCase):
    def setUp(self):
        self.lua = LuaRuntime()
        self.lua.execute("""
            local function row(stage,b) return {role='customer',stage=stage,host=9,building={Index=b}} end
            investments={[4]={row(2,10),row(3,11),row(3,12)}}
            replacements={[8]=9}
            servicePolicy={partnerValue=function()return 32 end}
            owner=1; local coordinate=function()return 1 end
            plot={GetOwner=function()return owner end, GetDistrictType=function()return 8 end,
                GetIndex=function()return 27 end,GetX=coordinate,GetY=coordinate}
            complete=true; damaged=false; district={GetX=coordinate,GetY=coordinate,
                IsComplete=function()return complete end,IsPillaged=function()return damaged end}
            stored={}; inactive={}; cityReads=0
            local buildings={HasBuilding=function(_,i)return stored[i]~=nil end,
                IsPillaged=function(_,i)return inactive[i]==true end,
                GetBuildingLocation=function(_,i)return stored[i] end}
            Cities={GetPlotPurchaseCity=function()
                cityReads=cityReads+1
                return {GetDistricts=function()return {GetDistrict=function()return district end} end,
                        GetBuildings=function()return buildings end}
            end}
            Map={GetAdjacentPlot=function(_,_,direction)if direction==0 then return plot end end}
            profile={district={Index=4},resources={[1]=true}}
            g={districts={8},materials={{id=1}}};snapshot={}
        """)
        self.lua.execute(Path(__file__).with_name('ai_lite_operating_customer.lua').read_text())
        self.rank = self.lua.eval('function()return servicePolicy.partnerValue({plot=plot},profile,g,1,{},snapshot) end')

    def test_existing_buyer_and_replacements_count_once(self):
        self.lua.execute('stored={[10]=27,[11]=27,[12]=27}')
        self.assertEqual(self.rank(), 44)
        self.assertEqual(self.rank(), 44)
        self.assertEqual(self.lua.globals().cityReads, 1)
        self.lua.execute('inactive[10]=true;snapshot={}')
        self.assertEqual(self.rank(), 40)

    def test_requires_supplied_site_and_operating_adjacent_host(self):
        for state in ('stored={[10]=28}', 'stored={[10]=27};inactive[10]=true',
                      'inactive={};damaged=true', 'damaged=false;complete=false',
                      'complete=true;owner=2', 'owner=1;g.materials={}'):
            self.lua.execute(state + ';snapshot={}')
            self.assertEqual(self.rank(), 32)

    def test_existing_host_and_working_base_can_qualify_before_the_buyer(self):
        from lightweight_guidance import rhai5_ready_cue_modules
        self.lua.execute("""
            servicePolicy.partnerValue=function()return 32 end
            improvement=3; pillaged=false
            validHosts={[4]={[1]={[3]=true}}}
            g.materials[1].plot={GetImprovementType=function()return improvement end,
                IsImprovementPillaged=function()return pillaged end}
        """)
        self.lua.execute(rhai5_ready_cue_modules(prospective_buyers=True)[1])
        self.assertEqual(self.rank(), (32, True))
        self.lua.execute('pillaged=true')
        self.assertEqual(self.rank(), (32, False))
        self.lua.execute('pillaged=false;improvement=7')
        self.assertEqual(self.rank(), (32, False))
        self.lua.execute('stored={[10]=27};snapshot={}')
        self.assertEqual(self.rank(), (44, True))
        self.lua.execute('g.districts={};snapshot={}')
        self.assertEqual(self.rank(), 32)
