-- Diagnostic fixture for the recorded Xochicalco match. Isolate whether a
-- small clue in place before district preparation changes the Campus bid.
-- The normal planner, district competition and game economy keep running.
-- This file is excluded from qualification and all player-facing packages.
do
    local gate = 'CSC_AI_TRIAL_CAMPUS_ENABLED'
    GameEvents.OnGameTurnStarted.Add(function()
        local turn = Game.GetCurrentGameTurn()
        if turn ~= 50 and turn ~= 62 then return end
        local owner = 3
        if Game:GetProperty('CSC_AI_OriginalHuman_' .. owner) ~= 0 then return end
        local city = CityManager.GetCity(owner, 131073)
        if not city or city:GetName() ~= 'LOC_CITY_NAME_XOCHICALCO' then return end
        local center = Map.GetPlot(city:GetX(), city:GetY())
        if turn == 50 then
            local flax = Map.GetPlotByIndex(1458)
            local quarter = Map.GetPlotByIndex(1457)
            if flax:GetOwner() ~= owner or flax:GetDistrictType() >= 0
                    or flax:GetResourceType() ~= GameInfo.Resources.RESOURCE_CSC_FLAX.Index
                    or quarter:GetOwner() ~= owner
                    or quarter:GetDistrictType() ~= GameInfo.Districts.DISTRICT_CSC_BAKERS_QUARTER.Index then return end
            if center:GetProperty(gate) == 1 then return end
            city:AttachModifierByID('CSC_AI_TRIAL_CAMPUS_PLAINS_FIRST')
            city:AttachModifierByID('CSC_AI_TRIAL_CAMPUS_PLAINS_SECOND')
            center:SetProperty(gate, 1)
        else
            center:SetProperty(gate, 0)
        end
        print('CSC_CAMPUS_THRESHOLD_SWITCH', turn, city:GetID(), center:GetProperty(gate))
    end)
end
