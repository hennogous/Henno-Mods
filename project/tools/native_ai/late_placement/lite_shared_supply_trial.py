"""Replay only. Reuse an existing strategy before a shared supplier is lost.

The active strategy prices the improvement type around the matching
industry across the player. A protected input gets no immunity. Compare
the Builder's actual reservations and completed exchanges before considering
a release change. No new yield types, persistent flags or additional scans.
"""
from driver import require
from rhai5_delivery import LUA


KEEP = """
    -- Test whether the same improvement preference that restores a lost
    -- job also protects a working one. Require two complete exchanges
    -- supported by the SAME sole working input. Repeated benefits on one
    -- exchange count once. Multiple affected industries retain their own
    -- existing strategy keys and share only this turn's physical tally.
    local function keepSharedInput(q,pid,ix,link,ring,state,snapshot)
        if ring.baseWorking<link.base or ring.specWorking<link.spec then return end
        local base=link.base==1 and ring.baseWorking==1 and ring.basePlot
        local spec=link.spec==1 and ring.specWorking==1 and ring.specPlot
        if not (base or spec) then return end
        snapshot.liveInputs=snapshot.liveInputs or {}
        local function mark(plot,key)
            if not plot then return end
            local id=plot:GetIndex()
            local strategy=recovery[ix][plot:GetImprovementType()]
            if not strategy then return end
            local old=snapshot.liveInputs[id]
            if not old then
                snapshot.liveInputs[id]={key=key,strategy=strategy}
            elseif old.key~=key then
                if traceLite and (not state[old.strategy] or not state[strategy]) then
                    print('CSC_TEST_KEEP_INPUT',Game.GetCurrentGameTurn(),pid,id,old.strategy,strategy)
                end
                state[old.strategy]=1
                state[strategy]=1
            end
        end
        for dir=0,5 do
            local p=Map.GetAdjacentPlot(q:GetX(),q:GetY(),dir)
            if recipient(p,pid,link.customer) then
                local key=link.service..':'..q:GetIndex()..':'..p:GetIndex()
                mark(base,key)
                mark(spec,key)
            end
        end
    end
"""


def keep_shared(payload):
    """Use only the actual Service reader, after its existing prerequisite gates."""
    data=payload[LUA].decode().replace('\r\n','\n')
    point='    local function countLinks(city,pid,ix,d,links,state,snapshot)'
    check='                    restoreInput(q,pid,ix,link,ring,state,snapshot)'
    require(data.count(point)==data.count(check)==1,'Unknown standalone research reader')
    data=data.replace(point,KEEP+point).replace(check,check+'\n'+check.replace('restoreInput','keepSharedInput'))
    return {**payload,LUA:data.encode()}
