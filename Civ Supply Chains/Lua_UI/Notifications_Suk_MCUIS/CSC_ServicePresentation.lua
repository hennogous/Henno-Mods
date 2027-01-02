-- UI presentation shared by MCUIS, native tooltips, the Pedia and lens pins.
-- Read active benefit wrappers, never persistent hidden Service grants or art
-- flags. SQL owns all eligibility; this module only counts their live subjects.
if CSC_ServicePresentation ~= nil then return end
CSC_ServicePresentation = {Anchors={}, Effects={}}
local P = CSC_ServicePresentation
if GameInfo.CSC_AbilityAttachModifiers then
    for row in GameInfo.CSC_AbilityAttachModifiers() do
        P.Anchors[row.ModifierId] = row
        if row.AbilityEffectModifierId then
            P.Effects[row.AbilityEffectModifierId] = row
        end
    end
end

function P.IsPlanningYield(key)
    return type(key) == "string" and key:match("^YIELD_CSC_AI_") ~= nil
end

-- ToolTipHelper, CitySupport and the Civilopedia all enumerate native
-- definitions to assemble text. Install this view only in their UI contexts.
-- Keep direct lookups by index and type intact, including for other mods.
-- Gameplay and the AI's city/plot readers continue to see the full cache.
function P.FilterUIYields()
    if not UI or P.filtered or not GameInfo.Yields then return end
    local native = GameInfo
    local view = {}
    local function filter(name, hidden)
        local rows = native[name]
        if not rows then return end
        view[name] = setmetatable({}, {
            __index = function(_, key) return rows[key] end,
            __call = function(_, ...)
                -- Advance the original iterator even for skipped rows.
                local advance, state, row = rows(...)
                return function()
                    repeat
                        row = advance(state, row)
                    until not row or not hidden(row)
                    return row
                end
            end,
        })
    end
    local function privateYield(row) return P.IsPlanningYield(row.YieldType) end
    filter("Yields", privateYield)
    if native.Adjacency_YieldChanges then
        -- Both links and their yield definitions are read by UI mods.
        -- Resolve IDs once so a hover does no extra database lookups.
        local private = {}
        for change in native.Adjacency_YieldChanges() do
            if privateYield(change) then private[change.ID] = true end
        end
        local function privateLink(row) return private[row.YieldChangeId] end
        filter("Adjacency_YieldChanges", privateYield)
        filter("District_Adjacencies", privateLink)
        filter("Improvement_Adjacencies", privateLink)
    end
    GameInfo = setmetatable(view, {__index = function(_, key) return native[key] end})
    P.filtered = true
end

local subsidyName = "LOC_GOVERNOR_PROMOTION_MERCHANT_RENEWABLE_ENERGY_NAME"
local function isSubsidy(kind)
    return type(kind) == "string" and kind:find("^BUILDING_CSC_SUBSIDY_") ~= nil
end

-- CityPanel and Suk's yield table both start with the game's breakdown.
-- Split only a known, round-trippable localized subtotal. If another mod
-- changes its format, leave the original arithmetic and labels intact.
local function separateSpecialists(text, amount)
    -- Firaxis uses a named Value argument that Lua cannot populate.
    local key = "LOC_CSC_WORKED_TILES_TOOLTIP"
    return (text:gsub("[^%[%]]+", function(line)
        local number = line:match("[%+%-]?%d+[.,]?%d*")
        local value = number and tonumber((number:gsub(",", ".")))
        if value and value >= amount and line == Locale.Lookup(key, value) then
            local label = Locale.Lookup("LOC_CSC_SPECIALIST_YIELD_TOOLTIP", amount)
            if value == amount then return label end
            return Locale.Lookup(key, value - amount) .. "[NEWLINE]" .. label
        end
    end))
end

-- Match PlotToolTip's Specialists section. The plot rate already includes
-- all citizen yields (including Food Subsidies). District:GetYield is a
-- separate source. Count each worked district once, even with no buildings.
local cityTooltips = {
    FoodPerTurnToolTip = "FOOD",
    ProductionPerTurnToolTip = "PRODUCTION",
    GoldPerTurnToolTip = "GOLD",
    SciencePerTurnToolTip = "SCIENCE",
    CulturePerTurnToolTip = "CULTURE",
    FaithPerTurnToolTip = "FAITH",
}

local function splitSpecialistYields(data, city)
    local totals = {}
    for _, district in city:GetDistricts():Members() do
        local row = GameInfo.Districts[district:GetType()]
        local kind = row and row.DistrictType
        if kind and kind ~= "DISTRICT_CITY_CENTER" and kind ~= "DISTRICT_WONDER" and district:IsComplete() then
            local plot = Map.GetPlot(district:GetX(), district:GetY())
            local workers = plot and plot:GetWorkerCount() or 0
            if workers > 0 then
                for field, yield in pairs(cityTooltips) do
                    if data[field] then
                        totals[field] = (totals[field] or 0) + workers * plot:GetYield(YieldTypes[yield])
                    end
                end
            end
        end
    end
    for field, amount in pairs(totals) do
        if amount > 0 then data[field] = separateSpecialists(data[field], amount) end
    end
end

-- InternalOnly still appears in both of CitySupport's building lists.
-- Strip the entries only from the snapshot, retaining all native yields.
local function visibleCityData(data, city)
    if not data then return data end
    if city then splitSpecialistYields(data, city) end
    if not data.Buildings or not data.BuildingsAndDistricts then return data end
    local found = false
    for i = #data.Buildings, 1, -1 do
        if data.Buildings[i].Name == subsidyName then
            table.remove(data.Buildings, i)
            found = true
        end
    end
    if not found then return data end
    for _, district in ipairs(data.BuildingsAndDistricts) do
        local list = district.Buildings or {}
        for i = #list, 1, -1 do
            if isSubsidy(list[i].Type) then
                table.remove(list, i)
                data.BuildingsNum = data.BuildingsNum - 1
            end
        end
    end
    return data
end

-- Pillage can remove a tier without refreshing an open city panel.
-- Removal sends coordinates only. Coalesce changes for the selected city
-- until the game has published the final buildings and specialist rates.
local function watchSubsidies()
    if ContextPtr:GetID() ~= "CityPanel" or type(RefreshIfMatch) ~= "function" then return end
    local dirty
    local function schedule(x, y)
        local city = UI.GetHeadSelectedCity()
        if dirty or not city then return end
        local plot = Map.GetPlot(x, y)
        local host = plot and Cities.GetPlotPurchaseCity(plot)
        if host and host:GetOwner() == city:GetOwner() and host:GetID() == city:GetID() then
            dirty = true
        end
    end
    Events.BuildingRemovedFromMap.Add(schedule)
    Events.BuildingAddedToMap.Add(function(x, y, index)
        local row = GameInfo.Buildings[index]
        if row and isSubsidy(row.BuildingType) then schedule(x, y) end
    end)
    Events.GameCoreEventPublishComplete.Add(function()
        if not dirty then return end
        dirty = false
        local city = UI.GetHeadSelectedCity()
        if city then RefreshIfMatch(city:GetOwner(), city:GetID()) end
    end)
end

-- ToolTipLoader can run before CitySupport defines GetCityData. Install
-- once per UI context after other mods have supplied their city readers.
if UI and Events and Events.LoadGameViewStateDone then
    Events.LoadGameViewStateDone.Add(function()
        if type(GetCityData) ~= "function" or P.cityReader then return end
        P.cityReader = GetCityData
        GetCityData = function(city, ...) return visibleCityData(P.cityReader(city, ...), city) end
        watchSubsidies()
    end)
end

local function copyFields(source)
    local copy = {}
    for k, v in pairs(source) do copy[k] = v end
    return copy
end

local function visibleYields(values)
    if not values then return nil end
    local visible = values
    for key in pairs(values) do
        if P.IsPlanningYield(key) then
            if visible == values then visible = copyFields(values) end
            visible[key] = nil
        end
    end
    return visible
end

-- PlotToolTip collects terrain and specialist output in Yields, and the
-- district's own output in DistrictYields. Filter before either UI formats
-- the amounts, so private AI scores cannot create lines or empty headings.
-- Copy only when a hidden value exists. Other readers keep the full snapshot.
function P.VisiblePlotData(data)
    local plot = visibleYields(data.Yields)
    local district = visibleYields(data.DistrictYields)
    local visible
    for i = #(data.BuildingTypes or {}), 1, -1 do
        local row = GameInfo.Buildings[data.BuildingTypes[i]]
        if row and isSubsidy(row.BuildingType) then
            if not visible then
                visible = copyFields(data)
                for _, key in ipairs({"BuildingTypes", "BuildingNames", "BuildingsPillaged"}) do
                    if data[key] then visible[key] = copyFields(data[key]) end
                end
            end
            table.remove(visible.BuildingTypes, i)
            if visible.BuildingNames then table.remove(visible.BuildingNames, i) end
            if visible.BuildingsPillaged then table.remove(visible.BuildingsPillaged, i) end
        end
    end
    if not visible and plot == data.Yields and district == data.DistrictYields then return data end
    visible = visible or copyFields(data)
    visible.Yields, visible.DistrictYields = plot, district
    return visible
end

-- The tooltip, City Details and the lens all identify a Wonder Service by
-- the building stored on its exact host plot. They decide activity separately.
function P.FindServiceOnPlot(buildingsAtPlot, serviceType)
    local service = GameInfo.Buildings[serviceType]
    if service == nil then return nil end
    for _, index in ipairs(buildingsAtPlot or {}) do
        if index == service.Index then return service end
    end
    return nil
end

-- A lens refresh can cover several civilizations. Index one modifier scan
-- by owner before city and district, since their IDs are only player-local.
-- MCUIS still requests just one owner's city through Collect below.
function P.CollectByOwner(playerID, cityID)
    local byOwner = {}
    if playerID == -1 or GameEffects == nil then return byOwner end
    for _, modifier in pairs(GameEffects.GetModifiers() or {}) do
        local definition = GameEffects.GetModifierDefinition(modifier)
        local row = definition and P.Anchors[definition.Id]
        if row and GameEffects.GetModifierActive(modifier)
            and GameEffects.GetModifierSubjectCount(modifier) > 0 then
            for _, subject in pairs(GameEffects.GetModifierSubjects(modifier) or {}) do
                if Locale.Lookup(GameEffects.GetObjectType(subject) or "") == "District" then
                    local info = {}
                    for name, value in (GameEffects.GetObjectString(subject) or ""):gmatch("(%w+):%s*(-?%d+)") do
                        info[name] = tonumber(value)
                    end
                    if info.Owner and (playerID == nil or info.Owner == playerID) and info.City and info.District
                        and (cityID == nil or cityID == info.City) then
                        -- Keep unresolved anchors observable for diagnostics,
                        -- but only resolved effects can produce icons/tooltips.
                        local effectID = row.AbilityEffectModifierId or row.ModifierId
                        byOwner[info.Owner] = byOwner[info.Owner] or {}
                        local cities = byOwner[info.Owner]
                        cities[info.City] = cities[info.City] or {}
                        local city = cities[info.City]
                        city[effectID] = city[effectID] or {count=0, districts={}, row=row}
                        local effect = city[effectID]
                        effect.count = effect.count + 1
                        effect.districts[info.District] = true
                    end
                end
            end
        end
    end
    return byOwner
end

function P.Collect(playerID, cityID)
    return P.CollectByOwner(playerID, cityID)[playerID] or {}
end

local function Signed(amount)
    return amount > 0 and "+" .. tostring(amount) or tostring(amount)
end

function P.Format(effectID, count, playerID)
    local row = P.Effects[effectID]
    if row == nil or count == nil or count <= 0 then return nil end
    -- Same localization parameters as MCUIS: total effect, signed stack count,
    -- numeric count for plurals and the existing supporting Supply Chain line.
    local tooltip = Locale.Lookup(row.AbilityDesc or "",
        Signed((tonumber(row.AbilityArgumentAmount) or 0) * count), Signed(count), count)
    local icon = row.AbilityIcon
    if icon == nil then
        local config = PlayerConfigurations and PlayerConfigurations[playerID]
        local civilization = config and config:GetCivilizationTypeName()
        icon = civilization and "ICON_" .. civilization or "ICON_BUILDING_MONUMENT"
    end
    return {tooltip=tooltip, icon=icon, target=row.AbilityIconTarget}
end
