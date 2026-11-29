"""Model Civ's descriptor-wide removal while running the actual AI Lite writers."""
from pathlib import Path
import unittest

from lupa.lua51 import LuaRuntime


HERE = Path(__file__).parent


class NativeAdjacencyOwnership(unittest.TestCase):
    def setUp(self):
        lua = LuaRuntime()
        self.lua = lua
        lua.execute("""
            servicePolicy={}; profiles={[36]=true}
            H='DISTRICT_COMMERCIAL_HUB'
            rawHint='CSC_AI_CUSTOMER_HINT_'..H..'__TERRAIN_DESERT'
            hint=rawHint..'_PLUS_3'
            guard='CSC_AI_GUARD_'..H..'__TERRAIN_DESERT'
            quarter='CSC_AI_GUARD_DISTRICT_CSC_BAKERS_QUARTER__TERRAIN_DESERT'
            amounts={[hint]=3,[rawHint]=1,[guard]=-6,[quarter]=-6}
            function rows(t)
                local n=0
                return function() n=n+1;return t[n] end
            end
            GameInfo={
                Modifiers=function() return rows({{ModifierId=hint},{ModifierId=rawHint},
                    {ModifierId=guard},{ModifierId=quarter}}) end,
                Districts=function() return rows({{RequiresPlacement=1,DistrictType=H,Index=1},
                    {RequiresPlacement=1,DistrictType='DISTRICT_CSC_BAKERS_QUARTER',Index=36}}) end
            }
            function flag(v) return v==1 end
            DB={MakeHash=function(s) return s end}
            props={};bound={}; changes=0;native=0;reassertions=0
            local function assign(_,k,v)
                local old=props[k];props[k]=v
                if amounts[k] and old~=v then
                    changes=changes+1
                    -- Real removal clears every entry sharing this descriptor.
                    native=v==1 and native+amounts[k] or 0
                end
            end
            center={GetProperty=function(_,k)return props[k]end,SetProperty=assign}
            city={GetProperty=function(_,k)return bound[k]end,SetProperty=function(_,k,v)bound[k]=v end,
                AttachModifierByID=function()end,GetOwner=function()return 1 end,GetID=function()return 7 end}
            pairPolicy={restoreNativeCues=function() reassertions=reassertions+1 end}
            signal={id=hint,clue='TERRAIN_DESERT',applied='TERRAIN_DESERT_PLUS_3',host=H,
                    plot=100,priority=5,turn=80}
        """)
        customer = (HERE/'service_investments.lua').read_text()
        start = customer.index('local ids={}')
        end = customer.index('local function customerCue',start)
        supply = (HERE/'ai_lite_supply_guard.lua').read_text()
        lua.execute(customer[start:end]+supply+"""
            function publish(guards,request) publishDistrictSignals(city,center,guards,request) end
            function migrate() servicePolicy.reconcileDistrictSignals(city,center,{}) end
            guardedCount=#guardingDistricts
        """)

    def test_transition_priority_and_withdrawal(self):
        self.lua.execute("""
            assert(guardedCount==1)
            publish({},signal);assert(native==3)
            publish({guard},signal);assert(native==-6)
            local stable=changes
            publish({guard},signal);assert(native==-6 and changes==stable)
            publish({},signal);assert(native==3)
            local lower={id=rawHint,clue=signal.clue,applied=signal.clue,host=H,plot=100,priority=5,turn=81}
            publish({},lower);assert(native==1)
            publish({},nil);assert(native==0)
        """)

    def test_saved_experimental_guards_are_cleared_once(self):
        self.lua.execute("""
            props['CSC_AI_LOCAL_CUE_OWNER']=1
            props['CSC_AI_LITE_GUARD_SLOT_COUNT']=1
            props['CSC_AI_LITE_GUARD_SLOT_1']=quarter
            props[quarter]=1; native=-6
            migrate()
            assert(props[quarter]==0 and native==0 and reassertions==1)
            migrate();assert(reassertions==1)
            publish({},signal);assert(native==3)
        """)


if __name__=='__main__':
    unittest.main()
