-- PlotInfo observer only. Preserve the physical tile even if a city is
-- missing from all major players' lists while a capture resolves. In that
-- interval -1 means no city observation. Never infer ownership of the city
-- from the supplier, which can belong to a neighbour.
local function recordTile(pid,cid,site)
    local tile=Map.GetPlotByIndex(case.plot)
    local turn=Game.GetCurrentGameTurn()
    print('CSC_SUPPLY_REPLAY_OWNER',turn,pid,cid,tile:GetOwner())
    print('CSC_SUPPLY_REPLAY_STATE',turn,site,
        tile:GetResourceType(),tile:GetImprovementType(),tostring(tile:IsImprovementPillaged()))
end
local function sampleCity(pid)
    for _,city in Players[pid]:GetCities():Members() do
        -- A city can have a temporary display name on the transfer turn.
        -- For a known capture the original City Center is the stable key.
        local match=city:GetName()==case.city
        if case.center then match=Map.GetPlot(city:GetX(),city:GetY()):GetIndex()==case.center end
        if match then
            surveySupplyDistrict(case.district,{{pid,city:GetName(),case.plot}},'CSC_SUPPLY_REPLAY',case.ordinary,true)
            -- Record alternatives before either district occupies the
            -- footprint. Keep both previews separate from queue decisions.
            if case.secondary then
                surveySupplyDistrict(case.secondary,{{pid,city:GetName(),case.plot}},'CSC_SECONDARY',case.ordinary,true)
            end
            local built=city:GetDistricts():GetDistrict(GameInfo.Districts[case.district].Index)
            recordTile(pid,city:GetID(),built and Map.GetPlot(built:GetX(),built:GetY()):GetIndex() or -1)
            return true
        end
    end
end
local function sample()
    if sampleCity(case.player) or not case.followOwners then return end
    for _,player in ipairs(PlayerManager.GetAliveMajors()) do
        if player:GetID()~=case.player and sampleCity(player:GetID()) then return end
    end
    print('CSC_SUPPLY_REPLAY_PENDING',Game.GetCurrentGameTurn(),case.city,case.plot)
    recordTile(-1,-1,-1)
end
sample()
Events.TurnBegin.Add(sample)
