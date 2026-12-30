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

	-- Read each stage once. Several customers for one stage still only
	-- count once. Never combine earlier activations, cities or Quarter types.
	for _, group in ipairs(m_CityArtProperties) do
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
	Events.DistrictRemovedFromMap.Add(CSC_OnDistrictEvent);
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
-- BuildingChanged does not fire for a pillage toggle. This gameplay event
-- supplies player, city, building and damage flag after the modifiers update.
-- A repaired customer can restore a Service in a different city. Refresh
-- all of this player's producers in city ID order, as for construction.
if GameEvents ~= nil and GameEvents.BuildingPillageStateChanged ~= nil then
	GameEvents.BuildingPillageStateChanged.Add(CSC_OnPlayerRefreshEvent);
end
if GameEvents ~= nil and GameEvents.OnImprovementPillaged ~= nil then
	GameEvents.OnImprovementPillaged.Add(CSC_OnImprovementPillaged);
end
-- Do not write persistent properties from client-local loading callbacks.

--=================================================================================================================
--=================================================================================================================
