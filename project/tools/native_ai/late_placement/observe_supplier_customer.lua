-- Read-only PlotInfo replay fixture. Stirling in the recorded 101226097
-- game lost its only Rice Farm at plot 1548 when a Hub was founded on
-- turn 90. Track both arms even if the replacement is placed elsewhere.
-- Neither the gameplay policy nor the controller makes production orders.
local rice=Map.GetPlotByIndex(1548)
local hub=GameInfo.Districts.DISTRICT_COMMERCIAL_HUB
local clue=GameInfo.Yields.YIELD_CSC_AI_PLACEMENT.Index
local gold=GameInfo.Yields.YIELD_GOLD.Index
local function inspect()
    local pid=rice:GetOwner()
    local city=Cities.GetPlotPurchaseCity(rice)
    local cid=city and city:GetID() or -1
    local district=city and city:GetDistricts():GetDistrict(hub.Index)
    local at=district and Map.GetPlot(district:GetX(),district:GetY()):GetIndex() or -1
    local legal,eligible,private,ordinary=false,false,'-','-'
    if city and pid>=0 and rice:GetDistrictType()<0 then
        legal=rice:CanHaveDistrict(hub.Index,pid,cid)
        eligible=ExposedMembers.CSC_Adjacency.CanProduceItem(pid,cid,hub.Hash)
        private=rice:GetAdjacencyYield(pid,cid,hub.Index,clue)
        ordinary=rice:GetAdjacencyYield(pid,cid,hub.Index,gold)
    end
    print('CSC_SUPPLIER_CUSTOMER',Game.GetCurrentGameTurn(),pid,cid,rice:GetResourceType(),
        rice:GetImprovementType(),rice:GetDistrictType(),at,tostring(legal),tostring(eligible),
        tostring(private),tostring(ordinary))
end
local function checked()
    local ok,reason=pcall(inspect)
    if not ok then print('CSC_FOUNDATION_SUPPLY_FAULT',tostring(reason)) end
end
checked()
Events.TurnBegin.Add(checked)
