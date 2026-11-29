"""Run the stock-only early-slot policy against successive city snapshots."""
from pathlib import Path
import unittest

from lupa.lua51 import LuaRuntime


class EarlySlot(unittest.TestCase):
    def setUp(self):
        self.lua = LuaRuntime()
        self.lua.execute("""
            GameInfo={GlobalParameters={DISTRICT_POPULATION_REQUIRED_PER={Value=3}},
                Technologies={sailing={Index=3}},Civics={}}
            city={GetProperty=function(c,k)return c[k] end,SetProperty=function(c,k,v)c[k]=v end,
                GetID=function()return 42 end,GetOwner=function()return 2 end}
            servicePolicy={}; reasons={}; count=0; reads=0; enabled=true
            flag=function(v)return v==true or v==1 end
            CSC_AI_FutureDistrictTypes=function(p,c,ordinary)
                assert(p==2 and c==city and ordinary);count=count+1;return {[10]=true} end
            Players={[2]={GetTechs=function()return {HasTech=function()return enabled end}end}}
            c={used=2,allowed=2,population=5,turnsToGrowth=2}
            ExposedMembers={CSC_Adjacency={GetDistrictCapacity=function()reads=reads+1;return c end}}
            host={Index=10,RequiresPopulation=1,PrereqTech='sailing'}
            function wake(city,reason) table.insert(reasons,reason) end
            function assess() servicePolicy.slotPopulationChange(city,c,wake) end
            function preview(snapshot) return servicePolicy.earlyCustomer(city,2,host,snapshot) end
        """)
        self.lua.execute(Path(__file__).with_name('ai_lite_early_slots.lua').read_text())

    def test_full_city_prepares_once_then_rechecks_admission_at_seven(self):
        self.lua.execute('assess(); c.population=6; assess(); assess(); c.population=7; c.allowed=3; assess(); assess()')
        self.assertEqual(self.lua.eval("table.concat(reasons,',')"), 'one_citizen_before_slot,district_slot_open')

    def test_shrink_withdraws_preview_and_nonstandard_capacity_uses_actual_opening(self):
        self.lua.execute('c.population=6; assess(); c.population=5; assess(); c.population=6; c.used=3; c.allowed=3; assess()')
        self.assertEqual(self.lua.eval("table.concat(reasons,',')"), 'one_citizen_before_slot,district_slot_forecast_changed')
        self.lua.execute('c.allowed=4; assess()')
        self.assertEqual(self.lua.eval('reasons[3]'), 'district_slot_open')

    def test_native_type_and_research_gate_early_customer(self):
        self.assertFalse(self.lua.eval('preview({})'))
        self.lua.execute('c.population=6;s={}')
        self.assertTrue(self.lua.eval('preview(s)'))
        self.assertTrue(self.lua.eval('preview(s)'))
        self.assertEqual((self.lua.eval('reads'),self.lua.eval('count')),(2,1))
        self.lua.execute('enabled=false')
        self.assertFalse(self.lua.eval('preview({})'))
        self.lua.execute('enabled=true;host.Index=99')
        self.assertFalse(self.lua.eval('preview({})'))

    def test_no_growth_and_existing_room_use_the_normal_production_path(self):
        self.lua.execute('c.population=6;c.turnsToGrowth=-1')
        self.assertFalse(self.lua.eval('preview({})'))
        self.lua.execute('c.turnsToGrowth=0')
        self.assertTrue(self.lua.eval('preview({})'))
        self.lua.execute('c.turnsToGrowth=1;c.used=1')
        self.assertFalse(self.lua.eval('preview({})'))


if __name__=='__main__':
    unittest.main()
