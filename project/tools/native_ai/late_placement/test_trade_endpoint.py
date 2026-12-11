"""Verify that the passive route observation keeps origin and destination identities."""
import unittest
from pathlib import Path

from lupa.lua51 import LuaRuntime

SOURCE=Path(__file__).with_name('trade_endpoint.lua').read_text(encoding='utf8')


class EndpointTrade(unittest.TestCase):
    def test_imports_and_exports_belong_to_different_cities(self):
        vm=LuaRuntime()
        vm.execute("""
            lines={}
            function print(...) lines[#lines+1]=table.concat({...},' ') end
            Game={GetCurrentGameTurn=function()return 250 end}
            local channels={{ChannelId='wool',ImportProperty='i',ExportProperty='e'},
                            {ChannelId='grain',ImportProperty='j',ExportProperty='f'}}
            GameInfo={CSC_TradeRouteChannels=function()
                local i=0;return function()i=i+1;return channels[i] end end}
            local state={turn=250,cities={
                ['1:8']={player=1,city=8,counts={i=1}},
                ['3:8']={player=3,city=8,counts={e=1}}},
                routes={{origin='1:8',destination='3:8'}}}
            ExposedMembers={CSC_TradeRoutes={GetFacts=function()return state end}}
        """)
        vm.execute(SOURCE)
        self.assertEqual(list(vm.globals().lines.values()),[
            'CSC_TRADE_CENSUS_CHANNEL grain 0 0',
            'CSC_TRADE_CENSUS_CITY wool 1 8 1 0','CSC_TRADE_CENSUS_CITY wool 3 8 0 1',
            'CSC_TRADE_CENSUS_CHANNEL wool 1 1','CSC_TRADE_CENSUS_ROUTE 1:8 3:8',
            'CSC_TRADE_CENSUS_END 250 2 2 1'])
        vm.execute('Game.GetCurrentGameTurn=function()return 251 end;lines={}')
        vm.execute(SOURCE)
        self.assertEqual(vm.globals().lines[1],'CSC_TRADE_CENSUS_UNAVAILABLE current route facts')
