-- Kılıç Ali's native missing-building check runs before retirement for both
-- human and AI players. Mirror the ship exclusion into the Harbor's city.
-- Only this Admiral needs a marker, and only while standing on a Harbor.
-- No UI event or visibility filter participates in the gameplay decision.
local person = GameInfo.GreatPersonIndividuals.GREAT_PERSON_INDIVIDUAL_CSC_KILIC_ALI.Index
local marker = GameInfo.Buildings.BUILDING_CSC_KILIC_ALI_NAVAL_PRESENCE.Index
local harbors = {[GameInfo.Districts.DISTRICT_HARBOR.Index] = true}
for row in GameInfo.DistrictReplaces() do
    if row.ReplacesDistrictType == "DISTRICT_HARBOR" then
        harbors[GameInfo.Districts[row.CivUniqueDistrictType].Index] = true
    end
end

local function hasShip(plot)
    -- Native hex offsets handle wrapping. Check all owners. Great Admirals
    -- are civilian sea units and embarked land units keep their land domain.
    for dx = -2, 2 do
        for dy = -2, 2 do
            local tile = Map.GetPlotXYWithRangeCheck(plot:GetX(), plot:GetY(), dx, dy, 2)
            if tile then
                for _, unit in ipairs(Units.GetUnitsInPlot(tile) or {}) do
                    local info = GameInfo.Units[unit:GetType()]
                    if info.Domain == "DOMAIN_SEA" and info.FormationClass ~= "FORMATION_CLASS_CIVILIAN" then
                        return true
                    end
                end
            end
        end
    end
    return false
end

local function setBlocked(city, blocked)
    local buildings = city:GetBuildings()
    if buildings:HasBuilding(marker) == blocked then return end
    if blocked then
        city:GetBuildQueue():CreateBuilding(marker, Map.GetPlot(city:GetX(), city:GetY()):GetIndex())
    else
        buildings:RemoveBuilding(marker)
    end
end

-- Cache identities only. Reacquire the live unit and city after movement,
-- transfer or removal. Use the center plot to find a captured city.
local ownerID, unitID, markedCenter
local function refresh()
    local unit = ownerID and Players[ownerID]:GetUnits():FindID(unitID)
    local tile = unit and unit:GetX() >= 0 and Map.GetPlot(unit:GetX(), unit:GetY())
    local city = tile and harbors[tile:GetDistrictType()] and Cities.GetPlotPurchaseCity(tile)
    local blocked = city and city:GetOwner() == ownerID and hasShip(tile)
    local center = blocked and Map.GetPlot(city:GetX(), city:GetY()):GetIndex() or nil
    if markedCenter and markedCenter ~= center then
        local old = Map.GetPlotByIndex(markedCenter)
        local previous = CityManager.GetCityAt(old:GetX(), old:GetY())
        if previous then setBlocked(previous, false) end
    end
    markedCenter = center
    if blocked then setBlocked(city, true) end
end

local function isAdmiral(unit)
    return unit and unit:GetType() == GameInfo.Units.UNIT_GREAT_ADMIRAL.Index
        and unit:GetGreatPerson():GetIndividual() == person
end

-- Only look for a new identity on creation or map insertion. A normal
-- move before recruitment or after retirement costs no unit lookups.
local function added(playerID, id)
    local player = Players[playerID]
    local unit = player and player:GetUnits():FindID(id)
    if isAdmiral(unit) then ownerID, unitID = playerID, id end
    if ownerID and unit and GameInfo.Units[unit:GetType()].Domain == "DOMAIN_SEA" then refresh() end
end

local function changed(playerID, id)
    if not ownerID then return end
    local unit = Players[playerID]:GetUnits():FindID(id)
    if not unit or GameInfo.Units[unit:GetType()].Domain == "DOMAIN_SEA" then refresh() end
end

local function removed(playerID, id)
    if ownerID == playerID and unitID == id then ownerID, unitID = nil, nil end
    if ownerID or markedCenter then refresh() end
end

-- Reconstruct the cache from saved objects. The initial read never writes
-- during local load. Movement work stays bounded to one 19-hex neighborhood.
local function discover()
    ownerID, unitID = nil, nil
    for _, player in ipairs(PlayerManager.GetAliveMajors()) do
        for _, unit in player:GetUnits():Members() do
            if isAdmiral(unit) then ownerID, unitID = player:GetID(), unit:GetID() end
        end
        for _, city in player:GetCities():Members() do
            if city:GetBuildings():HasBuilding(marker) then
                markedCenter = Map.GetPlot(city:GetX(), city:GetY()):GetIndex()
            end
        end
    end
end

Events.UnitAddedToMap.Add(added)
Events.UnitGreatPersonCreated.Add(added)
-- The Caravel enters the map before the retiring Admiral leaves it. Stop
-- tracking at activation so the reward cannot briefly mark the city.
Events.UnitGreatPersonActivated.Add(function(playerID, id)
    if playerID == ownerID and id == unitID then removed(playerID, id) end
end)
Events.UnitRemovedFromMap.Add(removed)
for _, name in ipairs({"UnitMoved", "UnitTeleported", "UnitMoveComplete", "UnitUpgraded"}) do
    if Events[name] then Events[name].Add(changed) end
end
for _, name in ipairs({"DistrictBuildProgressChanged", "DistrictRemovedFromMap", "CityTransfered"}) do
    if Events[name] then Events[name].Add(refresh) end
end
GameEvents.OnGameTurnStarted.Add(refresh)
discover()
