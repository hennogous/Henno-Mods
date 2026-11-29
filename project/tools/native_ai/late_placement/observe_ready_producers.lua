-- Controller-only readback, sampled in matched zero/four producer trials.
-- The UI reports potential yield by hash and realized yield by building index.
-- A saved preview can lag the native scorer, so preserve both and use following
-- production choices for the outcome. No property or selection is changed.
local types,marked={},{}
for r in GameInfo.CSC_AI_LightInvestments() do
    if (r.Role=='producer' and r.Stage<=3) or (r.Role=='customer' and r.Stage==2
            and GameInfo.Modifiers['CSC_AI_READY_'..r.BuildingType]) then
        types[r.BuildingType]=GameInfo.Buildings[r.BuildingType]
    end
end
for _,player in ipairs(PlayerManager.GetAliveMajors()) do
    for _,city in player:GetCities():Members() do
        local center=Map.GetPlot(city:GetX(),city:GetY())
        local picked=center:GetProperty('CSC_AI_LITE_READY_BUILDING')
        local source=center:GetProperty('CSC_AI_LITE_READY_PLOT')
        if source and picked then marked[source]='CSC_AI_READY_'..picked end
        for name,b in pairs(types) do
            local built=city:GetBuildings():HasBuilding(b.Index)
            local potential=city:GetBuildingPotentialYield(b.Hash,'YIELD_CSC_AI_PLACEMENT')
            local actual=built and city:GetBuildingYield(b.Index,'YIELD_CSC_AI_PLACEMENT') or 0
            if picked==name or potential~=0 or actual~=0 then
                print('CSC_READY_YIELD',Game.GetCurrentGameTurn(),player:GetID(),city:GetID(),city:GetName(),name,
                    tostring(picked==name),tostring(built),tostring(potential),tostring(actual))
            end
        end
    end
end
-- This independent stock effect read distinguishes a marked plot from an
-- active adjustment. Sample outside the normal planner, four times by T100.
local rules={}
for name in pairs(types) do rules['CSC_AI_READY_'..name]=true end
local seen,active=0,0
for _,id in ipairs(GameEffects.GetModifiers()) do
    local def=GameEffects.GetModifierDefinition(id)
    if def and rules[def.Id] then
        seen=seen+1
        local on=GameEffects.GetModifierActive(id)
        local owner=GameEffects.GetModifierOwner(id)
        local location=owner and GameEffects.GetObjectString(owner) or ''
        local plot=tonumber(location:match('PlotIndex: (%d+)'))
        if on then active=active+1 end
        if on or (plot and marked[plot]==def.Id) then
            print('CSC_READY_NATIVE',Game.GetCurrentGameTurn(),def.Id,tostring(on),
                GameEffects.GetModifierSubjectCount(id),location)
        end
    end
end
print('CSC_READY_NATIVE_COUNT',seen,active)
print('CSC_READY_YIELDS_END',Game.GetCurrentGameTurn())
