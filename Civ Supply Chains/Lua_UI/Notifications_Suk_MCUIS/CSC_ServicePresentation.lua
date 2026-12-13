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
    if plot == data.Yields and district == data.DistrictYields then return data end
    local visible = copyFields(data)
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
