--=================================================================================================================
--=================================================================================================================
--	CSC - Art Properties
--=================================================================================================================
--=================================================================================================================
print("CSC Art Properties - Gameplay Script loaded!");

-- Only synchronized city refreshes see the live, SQL-gated Services.
-- The mirror also works in contexts where Era Score is unavailable.
local checkServices;
if Game and Game.GetEras and GameInfo.Moments then
	include("CSC_MomentAwards");
	checkServices = CSC_CheckServiceMoments;
end

local m_CityArtProperties:table = {
	{ Quarter = "BAKERS", Stages = {
		[2] = { Source = "CSC_BAKERS_STAGE_2_EFFECT_GROWTH", Art = "CSC_BAKERS_STAGE_2_EFFECT_GROWTH_ART" },
		[3] = { Source = "CSC_BAKERS_STAGE_3_EFFECT_HOUSING", Art = "CSC_BAKERS_STAGE_3_EFFECT_HOUSING_ART" },
		[4] = { Source = "CSC_BAKERS_STAGE_4_EFFECT_TOURISM", Art = "CSC_BAKERS_STAGE_4_EFFECT_TOURISM_ART" },
	} },
	{ Quarter = "TAILORS", Stages = {
		[2] = { Source = "CSC_TAILORS_STAGE_2_EFFECT_PRODUCTION", Art = "CSC_TAILORS_STAGE_2_EFFECT_PRODUCTION_ART" },
		[3] = { Source = "CSC_TAILORS_STAGE_3_EFFECT_FAITH", Art = "CSC_TAILORS_STAGE_3_EFFECT_FAITH_ART" },
		[4] = { Source = "CSC_TAILORS_STAGE_4_EFFECT_TOURISM", Art = "CSC_TAILORS_STAGE_4_EFFECT_TOURISM_ART" },
	} },
	{ Quarter = "APOTHECARIES", Stages = {
		[2] = { Source = "CSC_APOTHECARIES_STAGE_2_EFFECT_FAITH", Art = "CSC_APOTHECARIES_STAGE_2_EFFECT_FAITH_ART" },
		[3] = { Source = "CSC_APOTHECARIES_STAGE_3_EFFECT_HEALING", Art = "CSC_APOTHECARIES_STAGE_3_EFFECT_HEALING_ART" },
		[4] = { Source = "CSC_APOTHECARIES_STAGE_4_EFFECT_SCIENCE", Art = "CSC_APOTHECARIES_STAGE_4_EFFECT_SCIENCE_ART" },
	} },
};

local m_DeliveryEndpoints:table = {
	"CSC_BAKERS_WIND_MILL",
	"CSC_TAILORS_TEXTILE_WORKSHOP",
	"CSC_APOTHECARIES_HERBALIST",
};

-- Only the definitions are constant. Resolve their native indices and
-- mirror names once, but read damage and Service status from the live city.
local m_DeliveryMirrors:table = {};
for _, endpoint in ipairs(m_DeliveryEndpoints) do
	local producer = GameInfo.Buildings["BUILDING_" .. endpoint];
	if producer then
		table.insert(m_DeliveryMirrors, { Index = producer.Index, Key = endpoint .. "_PILLAGED_ART" });
	end
end

-- The same synchronized refresh sees the exact Stage 4 activation and
-- damaged producers. Publish these on the Quarter tile for native policies.
-- The policy flags never depend on the cosmetic variant or a local UI.
local quarterPlots, inputs, hosts, regionalHosts = {}, {}, {}, {};
local subsidies = {};
if GameInfo.CSC_MaterialTransactions then
    include("CSC_AdjacencyCore");
    for row in GameInfo.CSC_MaterialTransactions() do
        inputs[row.ProducerBuildingType] = row.TransactionId .. "_INPUT";
    end
    for row in GameInfo.Buildings() do
        if row.BuildingType:find("^BUILDING_CSC_.*SERVICE") and row.PrereqDistrict and row.PrereqDistrict ~= "DISTRICT_WONDER" then
            local host = { key = "CSC_HOST_" .. row.BuildingType, district = row.PrereqDistrict, index = row.Index };
            hosts[#hosts+1] = host;
            local industry = row.BuildingType:match("^BUILDING_CSC_(.+)_STAGE_3_SERVICE$");
            if industry and GameInfo.Districts[host.district] then
                host.industry = industry;
                host.open = "CSC_REGIONAL_" .. industry .. "_OPEN";
                host.supply = "CSC_REGIONAL_" .. industry .. "_SUPPLIED";
                host.sites = { GameInfo.Districts[host.district].Index };
                for replacement in GameInfo.DistrictReplaces() do
                    if replacement.ReplacesDistrictType == host.district then
                        local unique = GameInfo.Districts[replacement.CivUniqueDistrictType];
                        if unique then host.sites[#host.sites+1] = unique.Index; end
                    end
                end
                table.sort(host.sites);
                regionalHosts[#regionalHosts+1] = host;
            end
        elseif row.BuildingType:find("^BUILDING_CSC_SUBSIDY_") then
            subsidies[#subsidies+1] = {
                index = row.Index, district = row.PrereqDistrict,
                level = tonumber(row.BuildingType:match("_(%d+)$"))
            };
        end
    end
    table.sort(subsidies, function(a,b) return a.index < b.index; end);
    for row in GameInfo.CSC_QuarterWonderServices() do
        hosts[#hosts+1] = { key = row.ActivationProperty };
    end
end
if GameInfo.CSC_QuarterFlowBuildings then
	for row in GameInfo.CSC_QuarterFlowBuildings() do
		if row.Stage >= 2 then
			local building = GameInfo.Buildings[row.BuildingType];
			local district = GameInfo.Districts[building.PrereqDistrict];
			local entry = quarterPlots[row.QuarterKey] or { district = district.Index, producers = {} };
			if row.Stage == 2 or row.Stage == 4 then
                entry.producers[#entry.producers+1] = { index = building.Index, key = row.BuildingType .. "_CSC_ACTIVE",
                    stage = row.Stage, input = inputs[row.BuildingType], buyers = row.BuildingType .. "_CSC_BUYERS" };
            end
			quarterPlots[row.QuarterKey] = entry;
		end
	end
	for _, entry in pairs(quarterPlots) do
		table.sort(entry.producers, function(a,b) return a.index < b.index; end);
	end
end

local function setFact(plot, key, value)
	if (plot:GetProperty(key) or 0) ~= value then plot:SetProperty(key, value); end
end

-- Count distinct occupations at their customer. A second supplier can
-- increment a native property without adding another Service of that type.
local function bits(plot, key, amount, upper)
    if (plot:GetProperty(key) or 0) == amount then return; end
    local bit = 1;
    while bit <= upper do
        setFact(plot, key .. "_BIT_" .. bit, math.floor(amount / bit) % 2);
        bit = bit * 2;
    end
    setFact(plot, key, amount);
end

include("CSC_ExhibitionGoods");
-- A venue repair can fire before its Service grant observer updates. Check
-- the six adjacent tiles against the independent producer supply requirement
-- instead. The native subject gate still requires the working customer. A
-- distant supplier can never supply the adjacency needed for its own bonus.
local function hasLocalSupplier(plot, owner, host)
    local quarter = quarterPlots[host.industry];
    if not quarter or not plot then return false; end
    for direction = 0, 5 do
        local neighbor = Map.GetAdjacentPlot(plot:GetX(), plot:GetY(), direction);
        if neighbor and neighbor:GetOwner() == owner and neighbor:GetDistrictType() == quarter.district then
            local source = Cities.GetPlotPurchaseCity(neighbor);
            if source and source:GetOwner() == owner and (source:GetProperty(host.supply) or 0) > 0 then
                return true;
            end
        end
    end
    return false;
end

-- Publish on the receiving district for native plot requirements, clearing
-- the former city too when Reyna moves, including across a save/load.
local function publishRegionalHosts(city, center)
    if #regionalHosts == 0 then return; end
    local active = (city:GetProperty("CSC_REGIONAL_MARKETS") or 0) > 0;
    if not active and center:GetProperty("CSC_REGIONAL_CITY") ~= 1 then return; end
    local districts = city:GetDistricts();
    for _, host in ipairs(regionalHosts) do
        for _, index in ipairs(host.sites) do
            if districts:HasDistrict(index) then
                local x,y = districts:GetDistrictLocation(index);
                local plot = Map.GetPlot(x,y);
                local district = districts:GetDistrictByType(index);
                local open = active and district and district:IsComplete() and not district:IsPillaged()
                    and hasLocalSupplier(plot, city:GetOwner(), host);
                if plot then setFact(plot, host.open, open and 1 or 0); end
            end
        end
    end
    setFact(center, "CSC_REGIONAL_CITY", active and 1 or 0);
end

-- Each internal building adds one Food to the native specialist rate.
-- The Service grant can outlive supply, so require its live observer too.
-- Use the grant's actual plot (including unique district replacements).
-- Adding/removing a building can synchronously trigger another refresh.
local applyingSubsidies = false;
local function syncSubsidies(city)
    if applyingSubsidies or #subsidies == 0 then return; end
    local buildings = city:GetBuildings();
    local counts, locations = {}, {};
    if (city:GetProperty("CSC_FOOD_SUBSIDIES") or 0) > 0 then
        for _, host in ipairs(hosts) do
            if host.index and host.district ~= "DISTRICT_CITY_CENTER"
                and (city:GetProperty(host.key) or 0) > 0 and buildings:HasBuilding(host.index)
                and not buildings:IsPillaged(host.index) then
                local location = buildings:GetBuildingLocation(host.index);
                local plot = Map.GetPlotByIndex(location);
                local district = plot and plot:GetDistrictType() >= 0
                    and city:GetDistricts():GetDistrictByType(plot:GetDistrictType());
                if district and district:IsComplete() and not district:IsPillaged() then
                    counts[host.district] = (counts[host.district] or 0) + 1;
                    locations[host.district] = location;
                end
            end
        end
    end
    applyingSubsidies = true;
    for _, tier in ipairs(subsidies) do
        local needed = (counts[tier.district] or 0) >= tier.level;
        if buildings:HasBuilding(tier.index) then
            if not needed then buildings:RemoveBuilding(tier.index); end
        elseif needed then
            city:GetBuildQueue():CreateBuilding(tier.index, locations[tier.district]);
        end
    end
    applyingSubsidies = false;
end

local function publishServices(city)
    local center = Map.GetPlot(city:GetX(), city:GetY());
    if center and CSC_ExhibitionGoods then CSC_ExhibitionGoods.Publish(city, center); end
    if #hosts == 0 then return; end
    syncSubsidies(city);
    local seen, services, districts = {}, 0, 0;
    for _, host in ipairs(hosts) do
        if (city:GetProperty(host.key) or 0) > 0 then
            services = services + 1;
            if host.district and not seen[host.district] then
                seen[host.district] = true;
                districts = districts + 1;
            end
        end
    end
    if center then
        publishRegionalHosts(city, center);
        setFact(center, "CSC_ACTIVE_SERVICES", services);
        bits(center, "CSC_SERVICE_HOSTS", districts, 128);
    end
end

-- Keep the distant buyer separate. At most one city per player has Liang.
-- Remove her old contribution before publishing a different purchasing city.
local function refreshSeller(plot, entry, distant, remove)
    if not plot then return; end
    local owner = plot:GetOwner();
    for _, producer in ipairs(entry.producers) do
        local count = 0;
        local key = producer.buyers .. "_REMOTE";
        if distant then
            if remove then
                if plot:GetProperty(key) == distant:GetIndex() then setFact(plot, key, -1); end
            else
                setFact(plot, key, distant:GetIndex());
            end
        end
        if owner >= 0 and plot:GetImprovementType() >= 0 and not plot:IsImprovementPillaged() then
            for direction = 0, 5 do
                local site = Map.GetAdjacentPlot(plot:GetX(), plot:GetY(), direction);
                if site and site:GetOwner() == owner and site:GetDistrictType() == entry.district
                    and site:GetProperty(producer.key) == 1 then count = count + 1; end
            end
            local index = plot:GetProperty(key);
            local remote = index and index >= 0 and Map.GetPlotByIndex(index);
            if remote and remote:GetOwner() == owner and remote:GetDistrictType() == entry.district
                and remote:GetProperty("CSC_PUTTING_OUT") == 1 and remote:GetProperty(producer.key) == 1 then count = count + 1; end
        end
        setFact(plot, producer.buyers, count);
    end
end

local function refreshSuppliers(plot, entry, extended, wasExtended)
    for direction = 0, 5 do
        refreshSeller(Map.GetAdjacentPlot(plot:GetX(), plot:GetY(), direction), entry);
    end
    local before = wasExtended or plot:GetProperty("CSC_PUTTING_OUT") == 1;
    if before or extended then
        setFact(plot, "CSC_PUTTING_OUT", extended and 1 or 0);
        for _, seller in ipairs(CSC_Adjacency.PlotsInBand(plot, 2, 2)) do
            if seller:GetOwner() == plot:GetOwner() or before then
                refreshSeller(seller, entry, plot, not extended or seller:GetOwner() ~= plot:GetOwner());
            end
        end
    end
end

local function publishQuarter(city, group, workersOnly)
	local entry = quarterPlots[group.Quarter];
	if not entry then return; end
	local districts = city:GetDistricts();
	if not districts:HasDistrict(entry.district) then return; end
	local x,y = districts:GetDistrictLocation(entry.district);
	local plot = Map.GetPlot(x,y);
	if not plot then return; end
	-- Gameplay exposes damage on the district instance. The UI collection's
	-- IsPillaged(index) method does not exist in this context.
	local district = districts:GetDistrictByType(entry.district);
	local intact = district and district:IsComplete() and not district:IsPillaged();
	local count = intact and plot:GetWorkerCount() or 0;
	if (plot:GetProperty("CSC_QUARTER_WORKERS") or 0) ~= count then
		for _, bit in ipairs({1,2,4,8,16,32,64,128}) do
			setFact(plot, "CSC_QUARTER_WORKERS_BIT_" .. bit, math.floor(count / bit) % 2);
		end
		setFact(plot, "CSC_QUARTER_WORKERS", count);
	end
	if workersOnly then return; end
	local buildings = city:GetBuildings();
    local extended = intact and (city:GetProperty("CSC_PUTTING_OUT") or 0) > 0;
    -- The plot gate changes both sides of the distance-two exchange.
    -- Read the resulting buyer counters only after native modifiers settle.
    for _, producer in ipairs(entry.producers) do
        local active = intact and buildings:HasBuilding(producer.index) and not buildings:IsPillaged(producer.index);
        setFact(plot, producer.key, active and 1 or 0);
    end
    refreshSuppliers(plot, entry, extended);
    for _, producer in ipairs(entry.producers) do
        if producer.input then
            local purchases = plot:GetProperty(producer.key) == 1 and city:GetProperty(producer.input) or 0;
            bits(plot, producer.input, purchases, 16);
        end
    end
end

if Events.CityWorkerChanged then
	Events.CityWorkerChanged.Add(function(playerID, cityID)
		local player = Players[playerID];
		local city = player and player:GetCities():FindID(cityID);
		if city then
			for _, group in ipairs(m_CityArtProperties) do publishQuarter(city, group, true); end
		end
	end);
end

-- Mirror modifier-adjusted gameplay properties into direct city properties for GamePropertyRanges/CITYPROP.
-- Gameplay modifiers can increment/decrement the Source property, but art
-- selection rules only need a stable binary "show the variant" flag. Keeping
-- that conversion here avoids baking effect quantities into ArtDefs.
function CSC_RefreshCityArtProperties(pCity)
	if pCity == nil then return; end

	-- Worked state covers the storage end. Check producer damage separately
	-- even when no Service is active. Water Mill layouts never run a route.
	local buildings = pCity:GetBuildings();
	for _, mirror in ipairs(m_DeliveryMirrors) do
		local stopped = buildings:HasBuilding(mirror.Index) and buildings:IsPillaged(mirror.Index) and 1 or 0;
		if (pCity:GetProperty(mirror.Key) or 0) ~= stopped then
			pCity:SetProperty(mirror.Key, stopped);
		end
	end

	publishServices(pCity);
	-- Read each stage once. Several customers for one stage still only
	-- count once. Never combine earlier activations, cities or Quarter types.
	for _, group in ipairs(m_CityArtProperties) do
		publishQuarter(pCity, group, false);
		local activeStages = 0;
		for stage = 2, 4 do
			local property = group.Stages[stage];
			local active = (pCity:GetProperty(property.Source) or 0) > 0;
			local artValue = active and 1 or 0;
			if active then activeStages = activeStages + 1; end
			if (pCity:GetProperty(property.Art) or 0) ~= artValue then
				pCity:SetProperty(property.Art, artValue);
			end
		end
		if activeStages > 0 and checkServices then
			checkServices(group.Quarter, pCity, activeStages == 3);
		end
	end
end

function CSC_RefreshPlayerArtProperties(iPlayerID:number)
	if iPlayerID == nil or iPlayerID < 0 then return; end

	local pPlayer = Players[iPlayerID];
	if pPlayer == nil then return; end

	local pCities = pPlayer:GetCities();
	if pCities == nil then return; end

	local cities = {};
	for _, pCity in pCities:Members() do cities[#cities+1] = pCity; end
	table.sort(cities, function(a,b) return a:GetID() < b:GetID(); end);
	for _, pCity in ipairs(cities) do
		CSC_RefreshCityArtProperties(pCity);
	end
end

function CSC_RefreshCityArtPropertiesByID(iPlayerID:number, iCityID:number)
	if iPlayerID == nil or iPlayerID < 0 then return; end

	local pPlayer = Players[iPlayerID];
	if pPlayer == nil then return; end

	local pCities = pPlayer:GetCities();
	if pCities == nil then return; end

	local pCity = pCities:FindID(iCityID);
	CSC_RefreshCityArtProperties(pCity);
end

function CSC_RefreshAllArtProperties()
	-- City-property writes must visit the same players/cities in the same order
	-- on every peer, even when native collections enumerate them differently.
	local players = {};
	for _, player in ipairs(PlayerManager.GetAlive()) do players[#players+1] = player; end
	table.sort(players, function(a,b) return a:GetID() < b:GetID(); end);
	for _, player in ipairs(players) do
		CSC_RefreshPlayerArtProperties(player:GetID());
	end
end

function CSC_OnPlayerTurnActivated(iPlayerID, bIsFirstTimeThisTurn)
	CSC_RefreshPlayerArtProperties(iPlayerID);
end

function CSC_OnCityRefreshEvent(iPlayerID, iCityID)
	if iPlayerID == nil then return; end

	if iCityID ~= nil then
		CSC_RefreshCityArtPropertiesByID(iPlayerID, iCityID);
	else
		CSC_RefreshPlayerArtProperties(iPlayerID);
	end
end

function CSC_OnPlayerRefreshEvent(iPlayerID)
	if iPlayerID == nil then return; end

	CSC_RefreshPlayerArtProperties(iPlayerID);
end

function CSC_OnPlotOwnerRefreshEvent(iX, iY, iFallbackPlayerID)
	-- Some map events only provide a plot coordinate. Resolve the current owner
	-- from the plot when possible so removed/changed improvements refresh the
	-- correct city art without requiring the event to carry a city ID.
	if iX ~= nil and iY ~= nil then
		local pPlot = Map.GetPlot(iX, iY);
		if pPlot ~= nil then
			local iOwner = pPlot:GetOwner();
			if iOwner ~= nil and iOwner >= 0 then
				CSC_OnPlayerRefreshEvent(iOwner);
				return;
			end
		end
	end

	CSC_OnPlayerRefreshEvent(iFallbackPlayerID);
end

function CSC_OnBuildingAddedToMap(iX, iY, iBuildingIndex, iPlayerID, iCityID)
	CSC_OnPlayerRefreshEvent(iPlayerID);
end

function CSC_OnBuildingChanged(iX, iY, iBuildingIndex, iPlayerID, iCityID)
	CSC_OnPlayerRefreshEvent(iPlayerID);
end

function CSC_OnBuildingRemovedFromMap(iX, iY)
	CSC_OnPlotOwnerRefreshEvent(iX, iY, nil);
end

function CSC_OnBuildingConstructed(iPlayerID, iCityID, iBuildingID, iPlotID, bOriginalConstruction)
	CSC_OnPlayerRefreshEvent(iPlayerID);
end

function CSC_OnCityProductionEvent(iPlayerID, iCityID)
	CSC_OnPlayerRefreshEvent(iPlayerID);
end

function CSC_OnDistrictEvent(iPlayerID, iDistrictID, iCityID, iX, iY)
	CSC_OnPlayerRefreshEvent(iPlayerID);
end

function CSC_OnDistrictPillaged(iPlayerID, iDistrictID, iCityID, iX, iY)
	CSC_OnPlayerRefreshEvent(iPlayerID);
end

function CSC_OnImprovementAddedToMap(iX, iY, iImprovementIndex, iPlayerID)
	CSC_OnPlotOwnerRefreshEvent(iX, iY, iPlayerID);
end

function CSC_OnImprovementChanged(iX, iY, iImprovementIndex, iPlayerID, iResourceIndex, bIsPillaged, bIsWorked)
	CSC_OnPlotOwnerRefreshEvent(iX, iY, iPlayerID);
end

function CSC_OnImprovementRemovedFromMap(iX, iY, iPlayerID)
	CSC_OnPlotOwnerRefreshEvent(iX, iY, iPlayerID);
end

function CSC_OnImprovementPillaged(iPlotIndex, iImprovementIndex)
	if iPlotIndex == nil then return; end

	local pPlot = Map.GetPlotByIndex(iPlotIndex);
	if pPlot == nil then return; end

	CSC_OnPlayerRefreshEvent(pPlot:GetOwner());
end

function CSC_OnResourceMapEvent(iX, iY, iResourceIndex)
	CSC_OnPlotOwnerRefreshEvent(iX, iY, nil);
end

function CSC_OnCityTileOwnershipChanged(iPlayerID, iCityID, iX, iY)
	CSC_OnPlayerRefreshEvent(iPlayerID);
end

function CSC_OnCityTransfered(iNewOwnerID, iCityID, iOldOwnerID)
	CSC_OnPlayerRefreshEvent(iNewOwnerID);
	CSC_OnPlayerRefreshEvent(iOldOwnerID);
end

function CSC_OnCityAddedToMap(iPlayerID, iCityID, iX, iY)
	CSC_OnPlayerRefreshEvent(iPlayerID);
end

function CSC_OnCityRemovedFromMap(iPlayerID, iCityID)
	CSC_OnPlayerRefreshEvent(iPlayerID);
end

function CSC_OnCivicCompleted(iPlayerID, iCivicIndex, bCancelled)
	CSC_OnPlayerRefreshEvent(iPlayerID);
end

if GameEvents and GameEvents.PlayerTurnStarted then
	GameEvents.PlayerTurnStarted.Add(CSC_OnPlayerTurnActivated);
end
if GameEvents and GameEvents.OnGameTurnStarted then
	GameEvents.OnGameTurnStarted.Add(CSC_RefreshAllArtProperties);
end
if Events.BuildingAddedToMap ~= nil then
	Events.BuildingAddedToMap.Add(CSC_OnBuildingAddedToMap);
end
if Events.BuildingChanged ~= nil then
	Events.BuildingChanged.Add(CSC_OnBuildingChanged);
end
if Events.BuildingRemovedFromMap ~= nil then
	Events.BuildingRemovedFromMap.Add(CSC_OnBuildingRemovedFromMap);
end
if Events.CityProductionCompleted ~= nil then
	Events.CityProductionCompleted.Add(CSC_OnCityProductionEvent);
end
if Events.CityProductionUpdated ~= nil then
	Events.CityProductionUpdated.Add(CSC_OnCityProductionEvent);
end
if Events.DistrictAddedToMap ~= nil then
	Events.DistrictAddedToMap.Add(CSC_OnDistrictEvent);
end
if Events.DistrictRemovedFromMap ~= nil then
	Events.DistrictRemovedFromMap.Add(function(owner, districtID, cityID, x, y)
		local plot = x and y and Map.GetPlot(x, y);
		if plot then
			-- Removal has already lost the district type. Keep the old reach
			-- for every industry, even after the first clears the shared flag.
			local wasExtended = plot:GetProperty("CSC_PUTTING_OUT") == 1;
			for _, group in ipairs(m_CityArtProperties) do
				local entry = quarterPlots[group.Quarter];
				if entry then
					for _, producer in ipairs(entry.producers) do
                        setFact(plot, producer.key, 0);
                        if producer.input then bits(plot, producer.input, 0, 16); end
                    end
					refreshSuppliers(plot, entry, false, wasExtended);
				end
			end
			-- A city center can be removed and its plot reused for another
			-- district. Clear its local Tourism and host count before reuse.
			for _, host in ipairs(regionalHosts) do setFact(plot, host.open, 0); end
            setFact(plot, "CSC_REGIONAL_CITY", 0);
            setFact(plot, "CSC_ACTIVE_SERVICES", 0);
			setFact(plot, "CSC_EXHIBITION_OPEN", 0);
			bits(plot, "CSC_EXHIBITED_GOODS", 0, 128);
			bits(plot, "CSC_SERVICE_HOSTS", 0, 128);
			for _, bit in ipairs({1,2,4,8,16,32,64,128}) do setFact(plot, "CSC_QUARTER_WORKERS_BIT_" .. bit, 0); end
			setFact(plot, "CSC_QUARTER_WORKERS", 0);
		end
		CSC_OnDistrictEvent(owner, districtID, cityID, x, y);
	end);
end
if Events.DistrictPillaged ~= nil then
	Events.DistrictPillaged.Add(CSC_OnDistrictPillaged);
end
if Events.ImprovementAddedToMap ~= nil then
	Events.ImprovementAddedToMap.Add(CSC_OnImprovementAddedToMap);
end
if Events.ImprovementChanged ~= nil then
	Events.ImprovementChanged.Add(CSC_OnImprovementChanged);
end
if Events.ImprovementRemovedFromMap ~= nil then
	Events.ImprovementRemovedFromMap.Add(CSC_OnImprovementRemovedFromMap);
end
if Events.ResourceAddedToMap ~= nil then
	Events.ResourceAddedToMap.Add(CSC_OnResourceMapEvent);
end
if Events.ResourceChanged ~= nil then
	Events.ResourceChanged.Add(CSC_OnResourceMapEvent);
end
if Events.ResourceRemovedFromMap ~= nil then
	Events.ResourceRemovedFromMap.Add(CSC_OnResourceMapEvent);
end
if Events.CityTileOwnershipChanged ~= nil then
	Events.CityTileOwnershipChanged.Add(CSC_OnCityTileOwnershipChanged);
end
if Events.CityTransfered ~= nil then
	Events.CityTransfered.Add(CSC_OnCityTransfered);
end
if Events.CityAddedToMap ~= nil then
	Events.CityAddedToMap.Add(CSC_OnCityAddedToMap);
end
if Events.CityRemovedFromMap ~= nil then
	Events.CityRemovedFromMap.Add(CSC_OnCityRemovedFromMap);
end
if Events.CivicCompleted ~= nil then
	Events.CivicCompleted.Add(CSC_OnCivicCompleted);
end
-- Research can unlock Apothecaries mid-turn. A completed Wonder can serve
-- a Fashion House across a city boundary. Register after Wonder placement
-- (504) so its ready properties are available on shared events.
if Events.ResearchCompleted then
	Events.ResearchCompleted.Add(CSC_OnPlayerRefreshEvent);
end
if Events.WonderCompleted then
	Events.WonderCompleted.Add(CSC_RefreshAllArtProperties);
end
-- Moving a unit does not change any art input. A Builder or raider can
-- change a supplier, but its improvement and damage events identify the
-- affected owner directly. Keep both turn checks for delayed SQL effects.
-- GameEvents are guarded because their availability differs between frontend,
-- gameplay, and expansion contexts. When present, they catch completed builds
-- sooner than the broader city/plot refresh events.
if GameEvents ~= nil and GameEvents.BuildingConstructed ~= nil then
	GameEvents.BuildingConstructed.Add(CSC_OnBuildingConstructed);
end
-- Keep the early damage refresh for building state. Queued repairs also
-- refresh on CityProductionUpdated after Service modifiers have settled.
if GameEvents ~= nil and GameEvents.BuildingPillageStateChanged ~= nil then
	GameEvents.BuildingPillageStateChanged.Add(CSC_OnPlayerRefreshEvent);
end

-- The pillage callback sees the damaged building before SQL has removed
-- its Service. The subsequent synchronized operation event sees the final
-- modifiers. A customer can serve producers in other cities of its owner.
local function refreshAfterPillage(playerID, unitID, operation)
	if operation ~= UnitOperationTypes.PILLAGE then return; end
	local unit = UnitManager.GetUnit(playerID, unitID);
	if not unit then return; end
	local plot = Map.GetPlot(unit:GetX(), unit:GetY());
	if plot then CSC_RefreshPlayerArtProperties(plot:GetOwner()); end
end

if Events.UnitOperationStarted and UnitOperationTypes and UnitOperationTypes.PILLAGE then
	Events.UnitOperationStarted.Add(refreshAfterPillage);
end

if GameEvents ~= nil and GameEvents.OnImprovementPillaged ~= nil then
	GameEvents.OnImprovementPillaged.Add(CSC_OnImprovementPillaged);
end
-- Do not write persistent properties from client-local loading callbacks.

-- A repair or governor change can settle after the initial building event.
-- Retain the regular refreshes for changes that emit no property event.
if Events.CityPropertyChanged then
    -- GS supplies owner and city ID only, including for unrelated properties.
    -- Outside Reyna's city the regular governor/transfer refresh handles removal.
    Events.CityPropertyChanged.Add(function(owner, cityID)
        local player = Players[owner];
        local city = player and player:GetCities():FindID(cityID);
        if city and (city:GetProperty("CSC_FOOD_SUBSIDIES") or 0) > 0 then syncSubsidies(city); end
    end);
end

for _, name in ipairs({"GovernorAssigned", "GovernorChanged", "GovernorPromoted", "GovernorEstablished", "GovernorEjected"}) do
    if Events[name] then Events[name].Add(CSC_RefreshAllArtProperties); end
end

--=================================================================================================================
--=================================================================================================================
