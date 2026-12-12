-- Diagnostic only, loaded by the short replay controller into RH_m028.
-- Emulate an optional district planner extension at a legal owned plot.
-- Nothing here ships in CSC, writes to the Workshop or places a district.
-- The neutral arm runs all checks and records the same offers at zero cost.
local function exchangeAdjustment(player,city,ctx,sv,row,site,turn)
    local pid,cid=player:GetID(),city:GetID()
    local function plan(k)return city:GetProperty('CSC_AI_LITE_EXCHANGE_'..k)end
    if plan('owner')~=pid or ctx.cityID~=cid or ctx.surveys[cid]~=sv then return 0 end
    local source,target=plan('source'),plan('target')
    local quarter,host=plan('quarter'),plan('host')
    local wantsHost=site.index==target and row.Index==host
    local wantsQuarter=site.index==source and row.Index==quarter
    if not wantsHost and not wantsQuarter then return 0 end
    -- RH also checks sister-city sites and temporary entries during moves
    -- and tile purchases. Only the original owned survey can earn credit.
    local owned=false
    for _,candidate in ipairs(sv.own) do
        if candidate==site then owned=true;break end
    end
    if not owned or site.plot:GetOwner()~=pid or site.plot:GetDistrictType()>=0 then return 0 end
    local opposite=Map.GetPlotByIndex(wantsHost and source or target)
    if not opposite or opposite:GetOwner()~=pid
            or opposite:GetDistrictType()~=(wantsHost and quarter or host) then return 0 end
    local supplier=Map.GetPlotByIndex(plan('supplier'))
    if not supplier or supplier:GetOwner()~=pid or supplier:GetResourceType()<0
            or supplier:GetImprovementType()<0 or supplier:IsImprovementPillaged() then return 0 end
    -- RH_DPL.Adj includes the private placement yield in real adjacency
    -- on this Workshop build. Credit only the gap to four units. Preserve
    -- existing negative protection, the real yield and all reservation
    -- classes. Do not duplicate the separate +4 threshold reward.
    local yield=GameInfo.Yields.YIELD_CSC_AI_PLACEMENT
    local paid=yield and site.plot:GetAdjacencyYield(pid,cid,row.Index,yield.Index)
    if type(paid)~='number' or paid<0 then return 0 end
    local perUnit=RH_DPL.ADJ_W*(ctx.adjMult[RH_DPL.BaseOf(row)] or 1)
    local gap=math.max(0,4-paid)*perUnit
    local applied=exchangeBudget and math.min(exchangeBudget,gap) or 0
    print('CSC_EXCHANGE_ADJUSTMENT',turn,pid,cid,row.DistrictType,site.index,
        source,target,paid,gap,applied)
    return applied
end
