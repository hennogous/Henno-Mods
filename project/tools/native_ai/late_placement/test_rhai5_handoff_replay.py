"""Only the original city with one remaining slot can enter a replay hold."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from lupa.lua51 import LuaRuntime

from driver import HERE, lua, read
from rhai5_handoff_replay import matching_starts


class HandoffTest(unittest.TestCase):
    def setUp(self):
        self.case=dict(pid=3,city=5,start=102,kind='DISTRICT_TEST',plot=614)
        self.vm=LuaRuntime()
        self.vm.execute("""
            print=function()end
            calls=0; capacity=3; target=614; active=1; player=3; own=3; cid=5
            RH_DPL={on=true,City=function() calls=calls+1 end,
                CityCap=function() return capacity,6 end}
            Map={GetPlotByIndex=function()return {GetOwner=function()return own end,
                GetDistrictType=function()return -1 end}end,
                GetPlot=function()return {GetProperty=function(_,key)
                    if key:match('_ACTIVE$') then return active end
                    return target end}end}
            function run(turn)
                RH_DPL.City({GetID=function()return player end},
                    {GetID=function()return cid end,GetX=function()end,GetY=function()end},
                    {surveys={[cid]={have={},nPop=2}}},turn)
            end
        """)
        self.vm.execute('local recorded='+lua([self.case])+'\n'+read(HERE/'rhai5_handoff_probe.lua'))

    def test_hold_expires_and_other_cities_keep_planning(self):
        self.vm.execute("""
            run(101);cid=8;run(102);cid=5;player=1;run(102);player=3
            for t=102,111 do run(t) end
            assert(calls==3)
            run(112);run(113);assert(calls==5)
        """)

    def test_growth_or_lost_cue_permanently_releases_slot(self):
        for change in ('capacity=4','active=nil','target=777','own=4'):
            with self.subTest(change=change):
                self.setUp()
                self.vm.execute('run(102);assert(calls==0);'+change+"""
                    run(103);assert(calls==1)
                    capacity=3;active=1;target=614;own=3;run(104);assert(calls==2)
                """)

    def test_require_matching_plot_and_last_slot_in_saved_control(self):
        with TemporaryDirectory() as tmp:
            folder=Path(tmp)
            (folder/'source.json').write_text('{"map_signature":[74,46]}')
            row=dict(player='3',name='TEST',city='5',district='DISTRICT_TEST',plot=614,
                     rhai5_choices=[dict(turn=102,outcome='quarter_on_target')])
            with patch('rhai5_handoff_replay.site_choices',return_value=dict(records=[row])):
                for x,n,expected in [(22,2,1),(23,2,0),(22,1,0)]:
                    (folder/'Lua.log').write_text(f'RH_m028: K243 T102 P3 TEST DISTRICT_TEST~00c~{x},8~1ig~{n}/2\n')
                    self.assertEqual(len(matching_starts(folder,folder,100,125)),expected)
