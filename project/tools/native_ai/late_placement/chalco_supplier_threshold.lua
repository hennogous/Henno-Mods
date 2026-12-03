-- Diagnostic fixture for the Chalco Hub contract, not general tuning.
-- Activate the stock threshold just before the historical submission and
-- retain it through placement. Check the original owner, city and Flax so
-- a different opening or a captured city cannot receive this test signal.
do
    local gate = 'CSC_AI_TRIAL_CHALCO_FLAX'
    local owner, cityID, supplier = 3, 131073, 1458
    GameEvents.OnGameTurnStarted.Add(function()
        local turn = Game.GetCurrentGameTurn()
        if turn < 174 or turn > 200 then return end
        if Game:GetProperty('CSC_AI_OriginalHuman_' .. owner) ~= 0 then return end
        local city = CityManager.GetCity(owner, cityID)
        if not city or city:GetName() ~= 'LOC_CITY_NAME_CHALCO' then return end
        local center = Map.GetPlot(city:GetX(), city:GetY())
        local flax = Map.GetPlotByIndex(supplier)
        local applies = turn < 191 and flax:GetOwner() == owner and flax:GetDistrictType() < 0
            and flax:GetResourceType() == GameInfo.Resources.RESOURCE_CSC_FLAX.Index
        if applies and center:GetProperty(gate) ~= 1 then
            if not city:GetProperty(gate .. '_BOUND') then
                city:AttachModifierByID(gate)
                city:SetProperty(gate .. '_BOUND', 1)
            end
            center:SetProperty(gate, 1)
            print('CSC_CHALCO_HUB_THRESHOLD', turn, cityID, 1)
        elseif not applies and center:GetProperty(gate) == 1 then
            center:SetProperty(gate, 0)
            print('CSC_CHALCO_HUB_THRESHOLD', turn, cityID, 0)
        end
    end)
end
