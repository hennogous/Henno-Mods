-- Controller-only readback, sampled in matched zero/four producer trials.
-- The UI reports potential yield by hash and realized yield by building index.
-- A saved preview can lag the native scorer, so preserve both and use following
-- production choices for the outcome. No property or selection is changed.
local types={}
for r in GameInfo.CSC_AI_LightInvestments() do
    if r.Role=='producer' and r.Stage<=3 then types[r.BuildingType]=GameInfo.Buildings[r.BuildingType] end
end
for _,player in ipairs(PlayerManager.GetAliveMajors()) do
    for _,city in player:GetCities():Members() do
        local center=Map.GetPlot(city:GetX(),city:GetY())
        local picked=center:GetProperty('CSC_AI_LITE_READY_BUILDING')
        for name,b in pairs(types) do
            local built=city:GetBuildings():HasBuilding(b.Index)
            local potential=city:GetBuildingPotentialYield(b.Hash,'YIELD_CSC_AI_PLACEMENT')
            local actual=built and city:GetBuildingYield(b.Index,'YIELD_CSC_AI_PLACEMENT') or 0
            if picked==name or potential~=0 or actual~=0 then
                print('CSC_READY_YIELD',Game.GetCurrentGameTurn(),player:GetID(),city:GetID(),name,
                    tostring(picked==name),tostring(built),tostring(potential),tostring(actual))
            end
        end
    end
end
print('CSC_READY_YIELDS_END',Game.GetCurrentGameTurn())
