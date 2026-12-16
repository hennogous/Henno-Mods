"""Use real Lite publishers to exercise the two-host replay overlay."""
from pathlib import Path
from unittest import TestCase

from lupa.lua51 import LuaRuntime

from lite_shared_guard import review_on_load, variant
from rhai5_delivery import LUA


class SharedGuard(TestCase):
    def test_matched_review_runs_once_on_saved_turn_for_original_ai(self):
        project = Path(__file__).resolve().parents[4]/'Civ Supply Chains'
        payload = {LUA: (project/LUA).read_bytes()}
        for data in (payload,variant(payload,3,7,200)):
            code = review_on_load(data,3,7,200)[LUA].decode()
            vm=LuaRuntime()
            vm.compile(code)
            vm.execute("""
                local turn,ordinary,extra,eligible,checked,owner,workshop=199,0,0,true,0,3,0
                local player={}
                local Players={[3]=player}
                local city={GetOwner=function()return owner end,GetX=function()return 3 end,
                    GetY=function()return 6 end, GetProperty=function()return checked end}
                local CityManager={GetCity=function(p,c)assert(p==3 and c==7);return city end}
                local Map={GetPlot=function(x,y)return x+y end}
                local Game={GetCurrentGameTurn=function()return turn end}
                local PlayerManager={GetAliveMajors=function()return {player}end}
                local function print()end
                local function singlePlayer()return true end
                local function originalComputer()return eligible end
                local function reviewPlayer()ordinary=ordinary+1 end
                local function reviewCity(c,i,p,t)
                    assert(c==city and i==9 and p==3 and t==200)
                    extra=extra+1;checked=t
                end
            """ + code[code.index('local disabled = false'):code.index('GameEvents.OnGameTurnStarted.Add(advance)')] + """
                advance();turn=200
                eligible=false;advance();eligible=true
                owner=4;advance();owner=3
                workshop=1;advance();workshop=0
                assert(extra==0)
                advance();advance();turn=201;advance()
                assert(extra==1 and ordinary==7)
            """)

    def test_validate_reuse_reload_and_withdrawal(self):
        self.check_publication(share_six=False)

    def test_share_one_solve_among_three_competing_districts(self):
        self.check_publication(share_six=True)

    def check_publication(self,share_six):
        project = Path(__file__).resolve().parents[4]/'Civ Supply Chains'
        code = variant({LUA: (project/LUA).read_bytes()}, 1, 7, 75, share_six=share_six)[LUA].decode()
        vm = LuaRuntime()
        vm.globals().shareSix = share_six
        vm.execute("assert(loadstring(...))", code)
        publisher = code[code.index('local patternIds={}'):code.index('local previousClear=servicePolicy.clear')]
        vm.execute("""
            local servicePolicy,DB,patternKey={},{MakeHash=function(k)return k end},'bundle'
            local props,ids={},{}
            local function id(host,part)
                return 'CSC_AI_SERVICE_SITE_WEIGHTED_'..host..'__'..part
            end
            for _,host in ipairs({'COMPLEX','HUB','THEATER'}) do
                for _,part in ipairs({'P_TERRAIN_DESERT_AT_1','N_TERRAIN_PLAINS_AT_2'}) do
                    ids[#ids+1]={ModifierId=id(host,part)}
                end
            end
            local GameInfo={Modifiers=function()
                local i=0
                return function() i=i+1;return ids[i] end
            end}
            local city={GetID=function()return 7 end,GetProperty=function(_,k)return props[k] end,
                SetProperty=function(_,k,v)props[k]=v end,AttachModifierByID=function()end}
            local function print()end
            local calls=0
            local function makeWeightedCustomerSolver()
                calls=calls+1
                return function()
                    return {gain=-1,terms={
                        {clue='TERRAIN_DESERT',tiles=1,id=ids[1].ModifierId},
                        {clue='TERRAIN_PLAINS',tiles=2,negative=true,id=ids[2].ModifierId}}}
                end
            end
            function servicePolicy.reserveCustomerClue()end
        """ + publisher + """
            local function row(i,d,p)
                return {site={index=i},geometry={known=true,clues={TERRAIN_DESERT=d,TERRAIN_PLAINS=p}}}
            end
            local function case(host,i,gap)
                local target=row(41,0,3)
                return {host={DistrictType=host,Index=i},target=target,gap=gap,rows={target,row(42,1,2)}}
            end
            local a,b,c=case('COMPLEX',7,0),case('HUB',6,0),case('THEATER',8,1)
            local s={exactGuard=a,guardCandidates={c,b,a}}
            assert(servicePolicy.finishGuard(city,city,1,80,s))
            assert(calls==1 and props.bundleCOUNT==(shareSix and 6 or 4) and props[ids[4].ModifierId]==1)
            assert(recheckGuard(city,b).gain==-1 and recheckGuard(city,a).gain==-1)
            assert((recheckGuard(city,c)~=nil)==shareSix)
            b.rows[2].geometry.known=false
            assert(servicePolicy.finishGuard(city,city,1,81,s))
            assert(props[ids[4].ModifierId]==0 and props[ids[6].ModifierId]==1)
            b.rows[2].geometry.known=true
            b.rows[#b.rows+1]=row(43,0,3) -- New legal frontier site repeats the risky clue.
            c.target.site.index=50
            assert(servicePolicy.finishGuard(city,city,1,82,s))
            assert(props.bundleCOUNT==2 and props[ids[6].ModifierId]==0 and calls==3)
            b.rows[3]=nil
            b.host.DistrictType='UNKNOWN'
            assert(servicePolicy.finishGuard(city,city,1,83,s) and props.bundleCOUNT==2)
            s.exactGuard=nil
            servicePolicy.finishGuard(city,city,1,84,s)
            assert(not props.bundleCOUNT and props[ids[1].ModifierId]==0)
        """)
