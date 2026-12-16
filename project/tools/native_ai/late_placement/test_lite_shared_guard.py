"""Use real Lite publishers to exercise the two-host replay overlay."""
from pathlib import Path
from unittest import TestCase

from lupa.lua51 import LuaRuntime

from lite_shared_guard import variant
from rhai5_delivery import LUA


class SharedGuard(TestCase):
    def test_validate_reuse_reload_and_withdrawal(self):
        project = Path(__file__).resolve().parents[4]/'Civ Supply Chains'
        code = variant({LUA: (project/LUA).read_bytes()}, 1, 7, 75)[LUA].decode()
        vm = LuaRuntime()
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
            assert(calls==1 and props.bundleCOUNT==4 and props[ids[4].ModifierId]==1)
            assert(recheckGuard(city,b).gain==-1 and recheckGuard(city,a).gain==-1)
            assert(not recheckGuard(city,c))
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
