-- Only the causal replay adds these city-local native rules. Before Civ
-- compares Industrial Zone footprints, check both deposits and all legal
-- sites, including the frontier. The private score can discourage consuming
-- a deposit while Civ still chooses whether and where to build its district.
do
    local owner, cityID, centerIndex = 3, 131073, 1785
    local industrial = GameInfo.Districts.DISTRICT_INDUSTRIAL_ZONE.Index
    local bakers = GameInfo.Districts.DISTRICT_CSC_BAKERS_QUARTER.Index
    local tailors = GameInfo.Districts.DISTRICT_CSC_TAILORS_QUARTER.Index
    local terms = {
        {id='CSC_AI_TRIAL_IZ_RICE', plot=1786, profile=bakers, resource='RESOURCE_RICE',
            clue='FEATURE_FLOODPLAINS_GRASSLAND', tiles=3},
        {id='CSC_AI_TRIAL_IZ_FLAX', plot=1861, profile=tailors, resource='RESOURCE_CSC_FLAX',
            clue='TERRAIN_PLAINS_MOUNTAIN', tiles=2},
    }

    local function unchangedFootprints(city)
        local quarter = city:GetDistricts():GetDistrict(bakers)
        if not quarter or not quarter:IsComplete()
                or Map.GetPlot(quarter:GetX(), quarter:GetY()):GetIndex() ~= 1711 then return false end
        for _, term in ipairs(terms) do
            local plot = Map.GetPlotByIndex(term.plot)
            local resource = GameInfo.Resources[term.resource].Index
            if not profiles[term.profile].resources[resource] or plot:GetOwner() ~= owner
                    or plot:GetResourceType() ~= resource then return false end
        end
        local seen, safe = {}, false
        local snapshot = citySites(city, owner)
        for group, sites in ipairs({snapshot.candidates, snapshot.frontier, snapshot.coastalFrontier}) do
            for _, site in ipairs(sites) do
                if canSiteHost(site, industrial, owner, cityID) then
                    local g = geometry(site, owner, snapshot.visibleResources)
                    if not g.known then return false end
                    for _, term in ipairs(terms) do
                        local raw = math.floor((g.clues[term.clue] or 0) / term.tiles)
                        local expected = site.index == term.plot and 1 or 0
                        if raw ~= expected then return false end
                    end
                    seen[site.index] = true
                    if group == 1 and site.index == 1934 and site.plot:GetResourceType() < 0 then safe = true end
                end
            end
        end
        return safe and seen[1786] and seen[1861]
    end

    GameEvents.OnGameTurnStarted.Add(function()
        local turn = Game.GetCurrentGameTurn()
        if turn < 69 or turn > 75 then return end
        local center = Map.GetPlotByIndex(centerIndex)
        local city = CityManager.GetCity(owner, cityID)
        local active = turn < 75 and center:GetOwner() == owner and city
            and city:GetName() == 'LOC_CITY_NAME_TEOTIHUACAN'
            and Game:GetProperty('CSC_AI_OriginalHuman_' .. owner) == 0 and unchangedFootprints(city)
        for _, term in ipairs(terms) do
            if active and not city:GetProperty(term.id .. '_BOUND') then
                city:AttachModifierByID(term.id)
                city:SetProperty(term.id .. '_BOUND', 1)
            end
            if active or center:GetProperty(term.id) == 1 then center:SetProperty(term.id, active and 1 or 0) end
        end
        print('CSC_TEOTIHUACAN_MATERIAL_GUARD', turn, active and 1 or 0)
    end)
end
