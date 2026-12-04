-- Paired diagnostic only. A complete Bakery and Market use the city's
-- last working Rice. Place a city-local deduction before Civ submits a
-- Campus, if the same ordinary Science is available on an owned site.
do
    local owner, cityID, supplier, safe, quarterPlot, buyerPlot = 2, 262147, 1461, 1684, 1536, 1535
    local gate = 'CSC_AI_TRIAL_STAVANGER_RICE'
    local campus = GameInfo.Districts.DISTRICT_CAMPUS.Index
    local bakers = GameInfo.Districts.DISTRICT_CSC_BAKERS_QUARTER.Index
    local bakery = GameInfo.Buildings.BUILDING_CSC_BAKERS_BAKERY.Index
    local hub = GameInfo.Districts.DISTRICT_COMMERCIAL_HUB.Index
    local market = GameInfo.Buildings.BUILDING_MARKET.Index
    local center

    local function workingBuilding(city, kind, building, footprint)
        local district = city and city:GetOwner()==owner and city:GetDistricts():GetDistrict(kind)
        if not district or not district:IsComplete() or district:IsPillaged()
                or Map.GetPlot(district:GetX(),district:GetY()):GetIndex()~=footprint then return false end
        local buildings = city:GetBuildings()
        return buildings:HasBuilding(building) and not buildings:IsPillaged(building)
            and buildings:GetBuildingLocation(building)==footprint
    end

    local function eligible(city)
        local q = Map.GetPlotByIndex(quarterPlot)
        local input = Map.GetPlotByIndex(supplier)
        local buyer = Cities.GetPlotPurchaseCity(Map.GetPlotByIndex(buyerPlot))
        if input:GetOwner()~=owner or input:GetResourceType()~=GameInfo.Resources.RESOURCE_RICE.Index
                or not workingBuilding(city,bakers,bakery,quarterPlot)
                or not workingBuilding(buyer,hub,market,buyerPlot) then return false end
        local snapshot = citySites(city,owner)
        local ring = inspectRing(q,profiles[bakers],owner,snapshot,false)
        if ring.base~=1 or ring.baseWorking~=1 or ring.basePlot:GetIndex()~=supplier then return false end
        local owned, hits = {}, {}
        for group, sites in ipairs({snapshot.candidates,snapshot.frontier,snapshot.coastalFrontier}) do
            for _, site in ipairs(sites) do
                if canSiteHost(site,campus,owner,cityID) then
                    local g = geometry(site,owner,snapshot.visibleResources)
                    local units = math.floor((g.clues.FEATURE_JUNGLE or 0)/2)
                    if not g.known or units~=(site.index==supplier and 1 or 0) then return false end
                    hits[site.index] = true
                    if group==1 then owned[site.index] = site.plot end
                end
            end
        end
        if not hits[supplier] or not owned[safe] or owned[safe]:GetResourceType()>=0 then return false end
        local ui = ExposedMembers and ExposedMembers.CSC_Adjacency
        if not ui or not ui.GetDistrictAdjacency then return false end
        local original = ui.GetDistrictAdjacency(owner,cityID,supplier,campus)
        local other = ui.GetDistrictAdjacency(owner,cityID,safe,campus)
        return original and other and original.available and other.available and original.yields and other.yields
            and original.yields.YIELD_SCIENCE==2 and other.yields.YIELD_SCIENCE==2
    end

    GameEvents.OnGameTurnStarted.Add(function()
        local turn = Game.GetCurrentGameTurn()
        if turn<180 or turn>187 then return end
        local city = CityManager.GetCity(owner,cityID)
        local active = false
        if city and city:GetName()=='LOC_CITY_NAME_STAVANGER' then
            center = Map.GetPlot(city:GetX(),city:GetY())
            active = turn<187 and servicePolicy.isSinglePlayer and servicePolicy.isSinglePlayer()
                and Game:GetProperty('CSC_AI_OriginalHuman_'..owner)==0 and eligible(city)
            if active and not city:GetProperty(gate..'_BOUND') then
                city:AttachModifierByID(gate)
                city:SetProperty(gate..'_BOUND',1)
            end
        end
        if center and (active or center:GetProperty(gate)==1) then center:SetProperty(gate,active and 1 or 0) end
        print('CSC_STAVANGER_CAMPUS_RICE_GUARD',turn,active and 1 or 0)
    end)
    print('CSC_STAVANGER_CAMPUS_RICE_GUARD_READY')
end
