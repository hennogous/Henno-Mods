-- Malinalco regression. The viewer sees another player's improved Honey,
-- Herbalist + Apothecary and two served Armories in different cities.
resetWorld(5, 5)
Map.GetGridSize = function() return width, height end
local viewer, owner = 0, 3
local q, honey, first, second = center, world[14], world[12], world[8]
for _, p in ipairs(world) do
    p.district, p.wonder, p.resource, p.feature, p.owner = -1, -1, -1, -1, -1
end
local function site(p, cityID, district, buildings)
    p.owner, p.district = owner, GameInfo.Districts[district].Index
    local ids = {}
    for _, building in ipairs(buildings) do
        table.insert(ids, GameInfo.Buildings[building].Index)
    end
    p.purchaseCity = {
        GetOwner = function() return p.owner end,
        GetID = function() return cityID end,
        GetDistricts = function() return {
            IsComplete = function() return true end,
            IsPillaged = function() return false end,
        } end,
        GetBuildings = function() return {
            GetBuildingsAtLocation = function(_, i) if i == p.index then return ids end return {} end,
            HasBuilding = function() return true end,
            IsPillaged = function() return false end,
        } end,
    }
end
local service = "BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE"
site(q, 7, "DISTRICT_CSC_APOTHECARIES_QUARTER", {
    "BUILDING_CSC_APOTHECARIES_HERBALIST", "BUILDING_CSC_APOTHECARIES_APOTHECARY"})
site(first, 7, "DISTRICT_ENCAMPMENT", {"BUILDING_ARMORY", service})
site(second, 8, "DISTRICT_ENCAMPMENT", {"BUILDING_ARMORY", service})
honey.owner, honey.resource, honey.improvement = owner, GameInfo.Resources.RESOURCE_HONEY.Index, 0
Cities = {GetPlotPurchaseCity = function(p) return p.purchaseCity end}
PlayersVisibility = {[viewer] = {
    IsRevealed = function() return true end,
    IsVisible = function(_, x, y) return not Map.GetPlot(x, y).fog end,
}}
local scans, active = 0, true
GameEffects = {
    GetModifiers = function() scans = scans + 1; return {1} end,
    GetModifierDefinition = function() return {Id="MOD_CSC_APOTHECARIES_SURGEON_HEALING_ATTACH_ENCAMPMENT"} end,
    GetModifierActive = function() return true end,
    GetModifierSubjectCount = function() return active and 3 or 1 end,
    GetModifierSubjects = function()
        -- A different player's city and district IDs overlap with the first Armory.
        return active and {first, second, q} or {q}
    end,
    GetObjectType = function() return "District" end,
    GetObjectString = function(p)
        local recipient = p == q and first or p
        return string.format("Owner: %d, City: %d, District: %d",
            p == q and viewer or owner, recipient.purchaseCity:GetID(), recipient:GetDistrictID())
    end,
}
Locale = {Lookup = function(text, amount) return amount or text end}
UI = {GetColorValue = function(name) return name == "COLOR_CSC_LENS_FLOW_SCIENCE" and 42 or 1 end}
local flow = {
    ResetAllWaves = function(self) self.waves = {} end,
    CreateLinearWaves = function(self, waves) self.waves = waves end,
    SetVisible = function(self, visible) self.visible = visible end,
}
-- DrawPreparedOverlay requires a tint layer even when only checking flows.
local tint = {
    ClearAll = function() end,
    HighlightColoredHexes = function() end,
    SetChannelOn = function() end,
    SetVisible = function() end,
}
UILens = {
    ClearLayerHexes = function() end,
    CreateLensLayerHash = function() return nil end,
    GetOverlay = function(name)
        if name == "CSC_QuarterLens_Tint" then return tint end
        if name == "CSC_QuarterLens_Flow" then return flow end
    end,
}
ExposedMembers = {}
local s, key = CSC_QuarterLensSupport, "APOTHECARIES"
local function snapshot()
    return s.PrepareOverlay(s.GetPlotEntries(key, false), false)
end
local data = snapshot()
assert(scans == 1, "Service subjects must be collected in one scan")
s.DrawPreparedOverlay("Lens", data)
assert(flow.visible and #flow.waves == 3, "expected Honey input and two Armory sales")
local paths = {}
-- The links carry the economic yield. Unfocused waves use translucent white.
for _, link in ipairs(data.links) do
    assert(link.yieldType == "YIELD_SCIENCE", "expected Science delivery")
end
for _, wave in ipairs(flow.waves) do
    assert(wave.speed > 0 and wave.color == 0x80ffffff, "expected animated delivery")
    paths[wave.pos1 .. ":" .. wave.pos2] = true
end
assert(paths[honey.index .. ":" .. q.index], "missing Honey input")
local pins = ExposedMembers.CSC_QuarterServicePins.Lens.markers
assert(#pins == 3, "expected a Quarter and two Surgeon pins")
for _, armory in ipairs({first, second}) do
    assert(paths[q.index .. ":" .. armory.index], "missing Armory sale")
    local pin = s.FindServiceMarker(pins, {index=armory.index, target=service})
    assert(pin and pin.icon == "ICON_" .. service and pin.tooltip == "+10", "incorrect Surgeon recipient or stack")
    s.DrawPreparedOverlay("Lens", data, false, pin)
    local focus = data.focusByService[armory.index .. ":" .. service]
    assert(focus.producers[q.index] and focus.plots[honey.index], "focused Surgeon lost the Honey feeder")
end
active = false
assert(#snapshot().markers == 0, "inactive buildings or overlapping player IDs produced pins")
active = true
honey.fog = true
assert(#snapshot().links == 2, "foreign material visible under fog")
honey.fog, first.fog = false, true
local fogged = snapshot()
assert(#fogged.links == 2 and #fogged.markers == 1, "foreign customer visible under fog")
first.fog, honey.owner, second.owner = false, viewer, viewer
assert(#snapshot().links == 1, "arrows crossed a border")
honey.owner, second.owner, q.fog = owner, owner, true
assert(#snapshot().links == 0, "foreign producer visible under fog")
