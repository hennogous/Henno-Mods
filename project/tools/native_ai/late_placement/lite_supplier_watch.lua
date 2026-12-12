-- PlotInfo observer only. A city can change hands between the checkpoint
-- and the first AI job. Preserve the supplier's physical owner separately
-- from the city ID, which changes at capture. Policy still runs in gameplay.
local function sampleCity(pid)
    for _,city in Players[pid]:GetCities():Members() do
        if city:GetName()==case.city then
            surveySupplyDistrict(case.district,{{pid,case.city,case.plot}},'CSC_SUPPLY_REPLAY',case.ordinary,true)
            local built=city:GetDistricts():GetDistrict(GameInfo.Districts[case.district].Index)
            local tile=Map.GetPlotByIndex(case.plot)
            local turn=Game.GetCurrentGameTurn()
            print('CSC_SUPPLY_REPLAY_OWNER',turn,pid,city:GetID(),tile:GetOwner())
            print('CSC_SUPPLY_REPLAY_STATE',turn,
                built and Map.GetPlot(built:GetX(),built:GetY()):GetIndex() or -1,
                tile:GetResourceType(),tile:GetImprovementType(),tostring(tile:IsImprovementPillaged()))
            return true
        end
    end
end
local function sample()
    if sampleCity(case.player) or not case.followOwners then return end
    for _,player in ipairs(PlayerManager.GetAliveMajors()) do
        if player:GetID()~=case.player and sampleCity(player:GetID()) then return end
    end
end
sample()
Events.TurnBegin.Add(sample)
