-- Controller-only sample for the two-building replay. Record the city's
-- actual preview even at zero so an inactive modifier is visible in the
-- comparison. Native contracts and the production queue measure follow-through.
for _,player in ipairs(PlayerManager.GetAliveMajors()) do
    for _,city in player:GetCities():Members() do
        local center=Map.GetPlot(city:GetX(),city:GetY())
        local name=center:GetProperty('CSC_AI_LITE_SECOND_READY_BUILDING')
        if name then
            local building=assert(GameInfo.Buildings[name])
            local potential=city:GetBuildingPotentialYield(building.Hash,'YIELD_CSC_AI_PLACEMENT')
            print('CSC_SECOND_READY_YIELD',Game.GetCurrentGameTurn(),player:GetID(),city:GetID(),city:GetName(),
                name,tostring(city:GetBuildings():HasBuilding(building.Index)),tostring(potential))
        end
    end
end
print('CSC_SECOND_READY_YIELDS_END')
