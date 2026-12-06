-- Read the city's own Workshop forecast during the turn-145 foundation trial.
-- The associated district contract and queue logs supply the production result.
local workshop=assert(GameInfo.Buildings.BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP)
local quarter=assert(GameInfo.Districts.DISTRICT_CSC_TAILORS_QUARTER)
local function inspect()
    local plot=Map.GetPlotByIndex(1328)
    local city=Cities.GetPlotPurchaseCity(plot)
    if not city or city:GetOwner()~=3 or city:GetName()~='LOC_CITY_NAME_ATZCAPOTZALCO' then return end
    local district=city:GetDistricts():GetDistrict(quarter.Index)
    local potential=city:GetBuildingPotentialYield(workshop.Hash,'YIELD_CSC_AI_PLACEMENT')
    print('CSC_RHAI_UNFINISHED_PREVIEW',Game.GetCurrentGameTurn(),tostring(district and district:IsComplete()),
        tostring(potential),tostring(city:GetBuildings():HasBuilding(workshop.Index)))
end
inspect()
Events.TurnBegin.Add(inspect)
print('CSC_RHAI_UNFINISHED_PREVIEW_READY')
