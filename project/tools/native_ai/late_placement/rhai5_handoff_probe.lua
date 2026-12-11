-- Game controller experiment in the Workshop's own context. Never ship
-- this file. The recorded control already chose the type and the plot.
-- Simulate a short opt-in wait for Civ's ordinary production decision.
-- Do not write a plan, take land, grant yields, or order construction.
local original=assert(RH_DPL.City)
assert(RH_DPL.on and RH_DPL.CityCap)
local function deferred(player,city,ctx,turn)
    local pid,cid=player:GetID(),city:GetID()
    for _,r in ipairs(recorded) do
        if r.pid==pid and r.city==cid and not r.closed and turn>=r.start then
            -- A missing first opportunity or a change of plan ends the
            -- comparison. Never resume a hold after a competitor wins.
            local sv=ctx.surveys[cid]
            local target=Map.GetPlotByIndex(r.plot)
            local center=Map.GetPlot(city:GetX(),city:GetY())
            local key='CSC_AI_VOC_'..r.kind
            local why
            if turn>=r.start+10 then why='expired'
            elseif not r.live and turn~=r.start then why='missed'
            elseif not sv or sv.have[r.kind] then why='present'
            elseif RH_DPL.CityCap(city,ctx.prof)-sv.nPop~=1 then why='capacity'
            elseif not target or target:GetOwner()~=pid or target:GetDistrictType()>=0 then why='land'
            elseif center:GetProperty(key..'_TARGET')~=r.plot or center:GetProperty(key..'_ACTIVE')~=1 then why='cue'
            end
            if why then
                r.closed=true
                print('CSC_HANDOFF_END',turn,pid,cid,r.kind,r.plot,why)
            else
                r.live=true
                print('CSC_HANDOFF_WAIT',turn,pid,cid,r.kind,r.plot)
                return true
            end
        end
    end
    return false
end
function RH_DPL.City(player,city,ctx,turn)
    local ok,hold=pcall(deferred,player,city,ctx,turn)
    if not ok then print('CSC_HANDOFF_FAULT',turn,tostring(hold)) end
    -- The caller runs the other Workshop passes independently, including
    -- non-specialty districts. Only defer the ordinary single vacant slot.
    if ok and hold then return end
    return original(player,city,ctx,turn)
end
print('CSC_HANDOFF_INSTALLED',#recorded)
