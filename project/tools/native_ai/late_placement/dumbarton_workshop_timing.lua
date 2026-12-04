-- Diagnostic-only timing test. Advance the normal Workshop adjustment when
-- a qualifying Temple is within the measured queue lead. Keep it through the next
-- native queue decision, then let the ordinary ready marker take over.
do
    local owner, cityID, centerIndex = 5, 262147, 1435
    local gate = 'CSC_AI_TRIAL_EARLY_WORKSHOP'
    local temple = GameInfo.Buildings.BUILDING_TEMPLE
    local workshop = GameInfo.Buildings.BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP
    local tailor = GameInfo.Buildings.BUILDING_CSC_TAILORS_TAILOR
    local quarterType = GameInfo.Districts.DISTRICT_CSC_TAILORS_QUARTER.Index
    local cotton = GameInfo.Resources.RESOURCE_COTTON.Index
    local lead = dumbartonWorkshopLead or 1
    local declared = sellerForBuyer[temple.Index] and sellerForBuyer[temple.Index][tailor.Index]
    local parent = false
    for _, index in ipairs(prerequisites[tailor.Index] or {}) do
        if index == workshop.Index then parent = true end
    end

    GameEvents.OnGameTurnStarted.Add(function()
        local turn = Game.GetCurrentGameTurn()
        if turn < 100 or turn > 112 then return end
        local city = CityManager.GetCity(owner, cityID)
        local center = Map.GetPlotByIndex(centerIndex)
        local active, turns, queued, operatingTemple = false, -1, false, false
        local ui = ExposedMembers and ExposedMembers.CSC_Adjacency
        if turn < 112 and declared and parent and center:GetOwner() == owner and city
                and city:GetName() == 'LOC_CITY_NAME_DUMBARTON'
                and Game:GetProperty('CSC_AI_OriginalHuman_' .. owner) == 0
                and servicePolicy.isSinglePlayer and servicePolicy.isSinglePlayer()
                and ui and ui.GetEconomyCityNumber and ui.CanProduceItem then
            local buildings, districts = city:GetBuildings(), city:GetDistricts()
            local quarter = districts:GetDistrict(quarterType)
            local holy = districts:GetDistrict(GameInfo.Districts.DISTRICT_HOLY_SITE.Index)
            local material = Map.GetPlotByIndex(1286)
            local improvement = (validHosts[quarterType] or {})[cotton]
            if quarter and quarter:IsComplete() and not quarter:IsPillaged()
                    and Map.GetPlot(quarter:GetX(), quarter:GetY()):GetIndex() == 1361
                    and holy and holy:IsComplete() and not holy:IsPillaged()
                    and Map.GetPlot(holy:GetX(), holy:GetY()):GetIndex() == 1362
                    and material:GetOwner() == owner and material:GetResourceType() == cotton
                    and improvement and improvement[material:GetImprovementType()]
                    and not material:IsImprovementPillaged() and not buildings:HasBuilding(workshop.Index)
                    and Players[owner]:GetTechs():HasTech(GameInfo.Technologies[workshop.PrereqTech].Index)
                    and Players[owner]:GetCulture():HasCivic(GameInfo.Civics[tailor.PrereqCivic].Index)
                    and ui.CanProduceItem(owner, cityID, workshop.Hash) then
                queued = ui.GetEconomyCityNumber(owner, cityID, 'currentBuilding') == temple.Index
                if queued then turns = ui.GetEconomyCityNumber(owner, cityID, 'currentBuildingTurns', temple.Index) or -1 end
                operatingTemple = buildings:HasBuilding(temple.Index) and not buildings:IsPillaged(temple.Index)
                    and buildings:GetBuildingLocation(temple.Index) == 1362
                -- A completed Temple may carry the last precompletion offer
                -- until the ordinary rule comes on. Civ suppresses overlap
                -- at the yield consumer even if review callbacks interleave.
                active = (queued and turns > 0 and turns <= lead)
                    or (operatingTemple and center:GetProperty(gate) == 1)
            end
        end
        if active and not city:GetProperty(gate .. '_BOUND') then
            city:AttachModifierByID(gate)
            city:SetProperty(gate .. '_BOUND', 1)
        end
        if active or center:GetProperty(gate) == 1 then center:SetProperty(gate, active and 1 or 0) end
        print('CSC_DUMBARTON_EARLY_WORKSHOP', turn, active and 1 or 0, queued, turns, operatingTemple)
    end)
end
