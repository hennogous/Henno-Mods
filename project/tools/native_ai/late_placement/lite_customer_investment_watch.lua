-- Diagnostic only. Follow one saved customer opportunity alongside the
-- native city contract log. A legal site and a strong adjacency preview
-- can coexist with a different district or an occupied production queue.
local ui=assert(ExposedMembers.CSC_Adjacency)
local def=assert(GameInfo.Districts[kind])
local function sample()
    local city=CityManager.GetCity(pid,cid)
    if not city then return end
    local capacity=ui.GetDistrictCapacity(pid,cid)
    local p=Map.GetPlotByIndex(plot)
    local allowed=ui.CanProduceItem(pid,cid,def.Hash)
    local preview=ui.GetDistrictAdjacency(pid,cid,plot,def.Index)
    local signal=preview.yields or {}
    local legal=p.CanHaveDistrict and p:CanHaveDistrict(def.Index,pid,cid)
    print('CSC_CUSTOMER_WINDOW',Game.GetCurrentGameTurn(),pid,cid,plot,kind,
        capacity.population,capacity.used,capacity.allowed,tostring(allowed),
        p:GetOwner(),p:GetDistrictType(),tostring(legal),
        signal.YIELD_CSC_AI_CUSTOMER_SITE or 0,signal.YIELD_CSC_AI_PLACEMENT or 0)
    if signal.YIELD_CSC_AI_SITE_PRIORITY then
        print('CSC_CUSTOMER_PRIORITY_READBACK',Game.GetCurrentGameTurn(),pid,cid,plot,
            signal.YIELD_CSC_AI_SITE_PRIORITY,signal.YIELD_CSC_AI_CUSTOMER_SITE or 0)
    end
    if signal.YIELD_CSC_AI_SITE_TRIAL then
        print('CSC_CUSTOMER_TRIAL_READBACK',Game.GetCurrentGameTurn(),pid,cid,plot,
            signal.YIELD_CSC_AI_SITE_TRIAL,signal.YIELD_CSC_AI_PLACEMENT or 0)
    end
    if buyer then
        local b=GameInfo.Buildings[buyer]
        for _,other in Players[pid]:GetCities():Members() do
            print('CSC_BUYER_PREVIEW',Game.GetCurrentGameTurn(),pid,other:GetID(),buyer,
                other:GetBuildingPotentialYield(b.Hash,'YIELD_CSC_AI_PLACEMENT'),
                tostring(other:GetBuildings():HasBuilding(b.Index)))
        end
    end
end
local function report()
    local ok,err=pcall(sample)
    if not ok then print('CSC_CUSTOMER_WINDOW_FAULT',Game.GetCurrentGameTurn(),err) end
end
report()
Events.TurnBegin.Add(report)
print('CSC_CUSTOMER_WINDOW_READY')
