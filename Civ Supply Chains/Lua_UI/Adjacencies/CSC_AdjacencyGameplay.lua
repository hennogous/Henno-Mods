-- Gameplay publishes the plot properties consumed by the adjacency modifiers.
-- Keep local events synchronous. UI previews use the same evaluator read-only.
include('CSC_AdjacencyCore');
local A = CSC_Adjacency;
local ready = false;
local refreshing = false;
local previousPlots = {};
local previousOwners = {};
local previousCities = {};
local reconciled = false;

-- Only specialise the sources whose dependencies we know. A future rule using
-- e.g. improvement yields, a distant Wonder or a global building automatically
-- retains the full event behaviour, including events normally irrelevant to CSC.
local localRules = true;
local resourceRules = {};
local stepBuildings = {};
local function classify(rule)
    if rule.ModifierOwner == 'BuildingModifiers' and A.UnitSteps[rule.ID] then
        local building = GameInfo.Buildings[rule.WhoIsTheOwner];
        if building then stepBuildings[building.Index] = true; end
    end
    local source = rule.AdjacencyType;
    local localSource = source == 'FROM_RIVER_CROSSING'
        or (source == 'FROM_RINGS_CAO_TERRAIN_SETS' and rule.CustomAdjacentObject == 'IsHills')
        or source == 'FROM_RINGS_CAO_DISTRICT' or source == 'FROM_RINGS_TYPETAG_DISTRICT'
        or source == 'FROM_RINGS_TYPETAG_RESOURCE';
    if not localSource then localRules = false; return; end
    local first,last = A.Bounds(rule);
    local owner = rule.ModifierOwner or 'DistrictModifiers';
    local localOwner = owner == 'DistrictModifiers' or owner == 'PolicyModifiers'
        or (owner == 'BuildingModifiers' and A.UnitSteps[rule.ID] ~= nil);
    if not localOwner or first < 0 or last > 1 then localRules = false; end
    if source == 'FROM_RINGS_TYPETAG_RESOURCE' then
        local key = rule.DistrictType;
        resourceRules[key] = resourceRules[key] or {};
        table.insert(resourceRules[key],rule);
    end
end

local function publish(sites)
    -- Native collection order is not a mutation-order contract. Local and full
    -- updates use the same plot order and the rule ID order from A.Initialize.
    table.sort(sites,function(a,b) return a.Plot:GetIndex()<b.Plot:GetIndex(); end);
    for _,site in ipairs(sites) do
        for _,rule in ipairs(site.Rules) do
            local count = 0;
            if site.District:IsComplete() and A.Eligible(rule,site.City,site.PlayerID) then
                count = A.Count(rule,site.Plot,site.City,site.PlayerID);
            end
            A.Write(site.Plot,rule,count);
        end
    end
end

local function collect(player, sites, plots, owners, cities)
    local id = player:GetID();
    if cities then cities[id] = {}; end
    for _,city in player:GetCities():Members() do
        local districts = city:GetDistricts();
        local count = districts:GetNumDistricts();
        if cities then cities[id][city:GetID()] = count; end
        for index=0,count-1 do
            local district = districts:GetDistrictByIndex(index);
            local definition = GameInfo.Districts[district:GetType()];
            local rules = definition and A.ByDistrict[definition.DistrictType];
            if rules then
                local plot = Map.GetPlot(district:GetX(),district:GetY());
                if plot then
                    local key = plot:GetIndex();
                    plots[key] = rules;
                    owners[key] = id;
                    sites[#sites+1] = {Plot=plot, Rules=rules, District=district, City=city, PlayerID=id};
                end
            end
        end
    end
end

local function refresh()
    local currentPlots,owners,sites,cities = {},{},{},{}
    for _,player in ipairs(PlayerManager.GetAliveMajors()) do
        collect(player,sites,currentPlots,owners,cities);
    end
    publish(sites);
    -- Remove stale properties after demolition, capture or district replacement.
    local staleIndexes = {};
    for index in pairs(previousPlots) do staleIndexes[#staleIndexes+1]=index; end
    table.sort(staleIndexes);
    for _,index in ipairs(staleIndexes) do
        local rules = previousPlots[index];
        local plot = Map.GetPlotByIndex(index);
        -- Rule lists are immutable for this game. The same list at the same
        -- plot cannot have any stale IDs, including after a change of owner.
        if plot and rules ~= currentPlots[index] then
            local live = {};
            for _,rule in ipairs(currentPlots[index] or {}) do live[rule.ID]=true; end
            for _,rule in ipairs(rules) do if not live[rule.ID] then A.Write(plot,rule,0); end end
        end
    end
    previousPlots = currentPlots;
    previousOwners = owners;
    previousCities = cities;
    reconciled = true;
end

local function coordinate(n)
    return (type(n) == 'number' or type(n) == 'integer') and n >= 0 and n == math.floor(n);
end

-- A player's technology, policies and functioning Mills affect only that
-- player's districts. Re-evaluate the whole empire on that player's events,
-- including both ends of a cross-city exchange. Keep production completion
-- synchronous even when the item type or building location is unavailable.
-- District boundaries can be in flux during a capture or construction.
-- Verify the footprint in both directions before writing any properties.
local function refreshOwner(playerID)
    if not localRules or not reconciled or not coordinate(playerID)
            or not Players[playerID] then return refresh(); end
    local sites,plots,owners = {},{},{}
    for _,player in ipairs(PlayerManager.GetAliveMajors()) do
        if player:GetID() == playerID then
            collect(player,sites,plots,owners);
            break;
        end
    end
    for index,rules in pairs(plots) do
        if previousPlots[index] ~= rules or previousOwners[index] ~= playerID then return refresh(); end
    end
    for index,owner in pairs(previousOwners) do
        if owner == playerID and not plots[index] then return refresh(); end
    end
    publish(sites);
end

local function refreshNear(x,y,byDistrict)
    local center = coordinate(x) and coordinate(y) and Map.GetPlot(x,y);
    if not center or not reconciled or not localRules or not Cities or not Cities.GetPlotPurchaseCity then
        return refresh();
    end

    -- Read live owners and city districts, including across city boundaries.
    -- Never cache a city/district handle or a player's resource visibility.
    -- The previous full pass identifies major-player sites. A newly placed,
    -- removed or transferred district can be mid-transition: fall back before
    -- any partial writes, letting the full pass own stale property cleanup.
    local sites = {};
    for _,plot in ipairs(A.PlotsInBand(center,0,1)) do
        local definition = GameInfo.Districts[plot:GetDistrictType()];
        local key = definition and definition.DistrictType;
        local rules = byDistrict[key];
        local previous = previousPlots[plot:GetIndex()];
        if previous and (previous ~= A.ByDistrict[key] or previousOwners[plot:GetIndex()] ~= plot:GetOwner()) then
            return refresh();
        end
        if rules then
            local owner = plot:GetOwner();
            local major = false;
            for _,player in ipairs(PlayerManager.GetAliveMajors()) do
                if player:GetID() == owner then major = true; break; end
            end
            if major then
                if not previous then return refresh(); end
                local city = Cities.GetPlotPurchaseCity(plot);
                if not city or city:GetOwner() ~= owner then return refresh(); end
                local districts = city:GetDistricts();
                local found;
                for i=0,districts:GetNumDistricts()-1 do
                    local d = districts:GetDistrictByIndex(i);
                    if d and d:GetX() == plot:GetX() and d:GetY() == plot:GetY() and d:GetType() == plot:GetDistrictType() then
                        found = d;
                        break;
                    end
                end
                if not found then return refresh(); end
                sites[#sites+1] = {Plot=plot, Rules=rules, District=found, City=city, PlayerID=owner};
            elseif previous then
                return refresh();
            end
        end
    end
    publish(sites);
end

local function guarded(callback,...)
    -- Property writes can cause nested refresh events. Always release the guard,
    -- including on errors, so one failed pass cannot disable later reconciliation.
    if not ready or refreshing then return; end
    refreshing = true;
    local ok,message = pcall(callback,...);
    refreshing = false;
    if not ok then reconciled = false; error(message,0); end
end

function CSC_RefreshAdjacencies()
    guarded(refresh);
end

local function resourceChanged(x,y)
    guarded(refreshNear,x,y,resourceRules);
end

local function buildingChanged(x,y)
    guarded(refreshNear,x,y,A.ByDistrict);
end

local function ownerChanged(playerID)
    guarded(refreshOwner,playerID);
end

-- DX11 can clear a repaired Mill's pillage flag with only this update.
-- It also fires while production is in progress. Filter by the building
-- index, then let the usual eligibility check read the live damage state.
local function productionUpdated(playerID,cityID,itemIndex)
    if stepBuildings[itemIndex] then ownerChanged(playerID); end
end

local function refreshBorder(playerID,cityID,x,y)
    -- Ownership can arrive before the district event. At T224 a new
    -- Apothecaries' Quarter already existed outside the changed tile's
    -- ring. Check city and district counts across owners before limiting
    -- this update. Leave additions, removals and captures to a full pass.
    if not previousCities[playerID] or not previousCities[playerID][cityID] then
        return refresh();
    end
    local remaining = 0;
    for _,cities in pairs(previousCities) do
        for _ in pairs(cities) do remaining = remaining + 1; end
    end
    for _,player in ipairs(PlayerManager.GetAliveMajors()) do
        local cities = previousCities[player:GetID()];
        if not cities then return refresh(); end
        for _,city in player:GetCities():Members() do
            if cities[city:GetID()] ~= city:GetDistricts():GetNumDistricts() then return refresh(); end
            remaining = remaining - 1;
        end
    end
    if remaining ~= 0 then return refresh(); end
    -- Buying a tile or assigning it to another city can affect either side
    -- of a border. Evaluate all neighbours, regardless of the new owner.
    refreshNear(x,y,A.ByDistrict);
end

local function tileChanged(playerID,cityID,x,y)
    guarded(refreshBorder,playerID,cityID,x,y);
end

local function progressChanged(playerID,districtID,cityID,x,y)
    -- Foundations can already count for their neighbours. Do not rely on
    -- the progress percentage to infer when a district first became real.
    guarded(refreshNear,x,y,A.ByDistrict);
end

local function otherMapChange()
    -- No current rule reads a feature, improvement or route. Resource,
    -- district and ownership changes have their own synchronous events.
    if not localRules or not reconciled then CSC_RefreshAdjacencies(); end
end

local function initialize()
    A.Initialize();
    for _,rule in ipairs(A.Rules) do classify(rule); end
    ready = true;
    print('CSC adjacencies: ' .. #A.Rules .. ' bundled rules initialized');
end

-- A single tile event may arrive hundreds of times in one turn. Restrict its
-- fan-out while retaining a full pass each game turn and on structural changes.
for _,name in ipairs({'ResourceAddedToMap','ResourceRemovedFromMap','ResourceChanged'}) do
    if Events[name] then Events[name].Add(resourceChanged); end
end
for _,name in ipairs({'BuildingAddedToMap','BuildingRemovedFromMap','BuildingChanged'}) do
    if Events[name] then Events[name].Add(buildingChanged); end
end
if Events.DistrictBuildProgressChanged then Events.DistrictBuildProgressChanged.Add(progressChanged); end
for _,name in ipairs({
    'ImprovementAddedToMap','ImprovementRemovedFromMap','ImprovementChanged',
    'ImprovementPillaged','FeatureAddedToMap','FeatureRemovedFromMap','RouteAddedToMap','RouteRemovedFromMap'
}) do
    if Events[name] then Events[name].Add(otherMapChange); end
end
if Events.CityTileOwnershipChanged then Events.CityTileOwnershipChanged.Add(tileChanged); end
if Events.CityProductionUpdated then Events.CityProductionUpdated.Add(productionUpdated); end
for _,name in ipairs({
    'CityProductionCompleted','ResearchCompleted','CivicCompleted','GovernmentPolicyChanged',
    'GovernmentPolicyObsoleted','GovernmentChanged'
}) do
    if Events[name] then Events[name].Add(ownerChanged); end
end
for _,name in ipairs({
    'DistrictAddedToMap','DistrictRemovedFromMap','DistrictPillaged','TerrainChanged',
    'CityAddedToMap','CityRemovedFromMap','CityTransfered'
}) do
    if Events[name] then Events[name].Add(CSC_RefreshAdjacencies); end
end
local function refreshForUnits()
    -- Ordinary Quarter rules do not depend on units. Avoid a district scan on
    -- every unit move unless a loaded rule actually uses unit/aircraft state.
    for _,rule in ipairs(A.Rules) do
        if rule.AdjacencyType:find('UNIT',1,true) or rule.AdjacencyType:find('AIR',1,true) then
            CSC_RefreshAdjacencies(); return;
        end
    end
end
for _,name in ipairs({'UnitMoved','UnitAddedToMap','UnitRemovedFromMap','UnitPromoted','UnitUpgraded'}) do
    if Events[name] then Events[name].Add(refreshForUnits); end
end
-- BuildingConstructed can arrive while a different owner's district is
-- already changing. At T224 the full reader cleared another Commercial
-- Hub's return here, before the next map event. Keep that timing.
if GameEvents and GameEvents.BuildingConstructed then GameEvents.BuildingConstructed.Add(CSC_RefreshAdjacencies); end
-- Loading a view/rejoining is local to one client. Initialize read-only caches
-- here; reconcile saved properties only from synchronized gameplay events.
if GameEvents and GameEvents.PlayerTurnStarted then GameEvents.PlayerTurnStarted.Add(ownerChanged); end
if GameEvents and GameEvents.OnGameTurnStarted then GameEvents.OnGameTurnStarted.Add(CSC_RefreshAdjacencies); end
initialize();
