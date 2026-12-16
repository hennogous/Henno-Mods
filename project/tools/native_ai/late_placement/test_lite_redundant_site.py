"""Reproduce the two-Base placement experiment with the real solver."""
from pathlib import Path
from unittest import TestCase

from lupa.lua51 import LuaRuntime

from lite_redundant_site import variant, LUA


class RedundantSite(TestCase):
    def test_isolation_and_cache_changes(self):
        for seat in (None,(1,7)):
            with self.subTest(seat=seat):
                self.check_solver(seat)

    def check_solver(self,seat):
        project=Path(__file__).resolve().parents[4]/'Civ Supply Chains'
        data=variant({LUA:(project/LUA).read_bytes()},seat)[LUA].decode()
        vm=LuaRuntime()
        vm.globals().limited=seat is not None
        vm.execute('assert(loadstring(...))',data)
        vm.execute("""
            local workshop=0
            local landscape={}
            local function rank()return 4 end
            local city={GetID=function()return 7 end}
            local profile={district={Index=1}}
        """ + data[data.index('local function family(key)'):data.index('local function floorTerrains(')] + """
            local function site(i,n,a,b)
                return {baseCount=n,geometry={index=i,unknown=0,neighbors=6,clues={FEATURE_A=a,FEATURE_B=b}}}
            end
            local s={site(4,1,2,1),site(5,0)}
            local function choose()return memoizedCue(s,city,1,profile,3) end
            assert(choose().gain==12)
            s[1].baseCount=2
            assert(choose().gain==18 and choose().target==4)
            assert(memoizedCue(s,city,2,profile,3).gain==(limited and 12 or 18))
            -- A weak rival sharing the second clue must remain at zero.
            s[2]=site(5,0,nil,1)
            assert(choose().gain==12)
            s[2]=site(5,0)
            workshop=1
            assert(choose().gain==12)
            workshop=0
            s[1].protected=true
            assert(not choose().target)
        """)
