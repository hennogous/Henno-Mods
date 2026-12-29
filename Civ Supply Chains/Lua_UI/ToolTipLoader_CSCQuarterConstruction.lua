-- ProductionPanel requests the type-specific tooltip with the local player.
-- Leave the general district and purchase handlers intact. The game appends
-- cost and turns separately, so report only CSC's contribution to the rate.
local rules = GameInfo.CSC_QuarterConstructionPenalties
if not rules or not g_ToolTipGenerators then return end

local penalties = {}
for rule in rules() do
    local district = GameInfo.Districts[rule.DistrictType]
    if district then
        local entries = penalties[district.Index] or {}
        entries[#entries + 1] = rule
        penalties[district.Index] = entries
    end
end

local function AddConstructionTip(target, previous)
    return function(key, playerID, baseValues)
        local handler = previous or g_ToolTipGenerators.KIND_DISTRICT
        local text = handler(key, playerID, baseValues)
        if baseValues or playerID == nil or playerID ~= Game.GetLocalPlayer() then return text end
        local city = UI.GetHeadSelectedCity()
        if not city or city:GetOwner() ~= playerID then return text end

        -- Re-read this city's districts on each request. A placed foundation
        -- can resume construction, but an existing district's repair is not
        -- a new Quarter. Only count other working sources of the modifiers.
        local districts = city:GetDistricts()
        if districts:HasDistrict(target) and districts:IsComplete(target) then return text end
        local count = 0
        for index in pairs(penalties) do
            if index ~= target and districts:HasDistrict(index)
                and districts:IsComplete(index) and not districts:IsPillaged(index) then
                count = count + 1
            end
        end

        local rate = 0
        for _, rule in ipairs(penalties[target]) do
            rate = rate + math.min(count, rule.SubjectStackLimit) * rule.Amount
        end
        local line = count == 0 and Locale.Lookup("LOC_CSC_QUARTER_FIRST_CONSTRUCTION")
            or Locale.Lookup("LOC_CSC_QUARTER_CONSTRUCTION_PENALTY", rate, count)
        return text .. "[NEWLINE][NEWLINE]" .. line
    end
end

for index in pairs(penalties) do
    local key = GameInfo.Districts[index].DistrictType
    g_ToolTipGenerators[key] = AddConstructionTip(index, g_ToolTipGenerators[key])
end
