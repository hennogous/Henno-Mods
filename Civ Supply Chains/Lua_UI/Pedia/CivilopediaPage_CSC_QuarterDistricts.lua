-- Civilopedia pages enumerate adjacency rules independently of ToolTipHelper.
include("CSC_ServicePresentation")
CSC_ServicePresentation.FilterUIYields()

-- The stock Civilopedia loads CivilopediaPage_* files after its chapter helpers.
-- Keep the native district layout and supply just the two CSC chapter bodies.
local chapterTags = { CSCGOODS = "_GOODS_PROVIDER", CSCSALES = "_SALES" }
local getChapterBody = GetChapterBody

local function GetUnavailableDistricts(config)
    local civilization = config:GetCivilizationTypeName()
    local leaderType = config:GetLeaderTypeName()
    local leaderTypes = {}
    while leaderType and not leaderTypes[leaderType] do
        leaderTypes[leaderType] = true
        local leader = GameInfo.Leaders[leaderType]
        leaderType = leader and leader.InheritFrom
    end

    local traits = {}
    for row in GameInfo.CivilizationTraits() do
        if row.CivilizationType == civilization then traits[row.TraitType] = true end
    end
    for row in GameInfo.LeaderTraits() do
        if leaderTypes[row.LeaderType] then traits[row.TraitType] = true end
    end

    local unavailable = {}
    for district in GameInfo.Districts() do
        if district.TraitType and not traits[district.TraitType] then
            unavailable[district.DistrictType] = true
        end
    end
    for row in GameInfo.ExcludedDistricts() do
        if traits[row.TraitType] then unavailable[row.DistrictType] = true end
    end

    -- Check replacement eligibility before hiding bases so a civ exclusion on
    -- the unique can leave its base available. Tech and city limits are ignored.
    local replaced = {}
    for row in GameInfo.DistrictReplaces() do
        if not unavailable[row.CivUniqueDistrictType] then
            replaced[row.ReplacesDistrictType] = true
        end
    end
    for districtType in pairs(replaced) do unavailable[districtType] = true end
    return unavailable
end

function GetChapterBody(sectionId, pageId, chapterId)
    local suffix = chapterTags[chapterId]
    local quarter = suffix and sectionId == "DISTRICTS" and pageId:match("^DISTRICT_CSC_(%w+)_QUARTER$")
    if not quarter then return getChapterBody(sectionId, pageId, chapterId) end

    -- Resolve the player when drawing the page so hotseat sees the current civ.
    -- Spectators have no civilization to filter by and get the reference list.
    local playerId = Game.GetLocalPlayer()
    local config = playerId >= 0 and PlayerConfigurations[playerId]
    local unavailable = config and GetUnavailableDistricts(config) or {}
    local tag = "CLASS_CSC_" .. quarter .. suffix
    local districts = {}
    for row in GameInfo.TypeTags() do
        if row.Tag == tag and not unavailable[row.Type] then
            local district = GameInfo.Districts[row.Type]
            if district and not district.InternalOnly then
                districts[#districts + 1] = { Type = row.Type, Name = Locale.Lookup(district.Name) }
            end
        end
    end
    if #districts == 0 then return nil end

    table.sort(districts, function(a, b)
        local order = Locale.Compare(a.Name, b.Name)
        if order == 0 then return a.Type < b.Type end
        return order == -1
    end)

    local lines = {}
    for i, district in ipairs(districts) do
        lines[i] = "[ICON_BULLET][ICON_" .. district.Type .. "] " .. district.Name
    end
    return { table.concat(lines, "[NEWLINE]") }
end

-- The stock renderer puts the entire paragraph in one Label. For CSC's
-- framework lists, keep a paragraph-sized container in the native stack and
-- give each bullet a separate label. The game still wraps the text, including
-- its icons, at the width of the corresponding CivilopediaScreen.xml template.
local listGroups, listLabels = nil, {}
local resetPageContent = ResetPageContent
function ResetPageContent()
    for _, pool in pairs(listLabels) do pool:ResetInstances() end
    if listGroups then listGroups:ResetInstances() end
    return resetPageContent()
end

local function DrawList(text, narrow)
    local stack = narrow and Controls.LeftColumnStack or Controls.PageChaptersStack
    local style = narrow and "CivilopediaLeftColumnChapterParagraph" or "CivilopediaChapterParagraph"
    local width = narrow and 420 or 692
    -- Reuse the game's plain container, hiding its built-in heading and body.
    -- Keep our pools separate so an ordinary page never inherits these offsets.
    listGroups = listGroups or InstanceManager:new("CivilopediaLeftColumnHeaderBody", "Root", Controls.PageChaptersStack)
    listLabels[style] = listLabels[style] or InstanceManager:new(style, "Paragraph", stack)
    local group = listGroups:GetInstance(stack)
    group.TextStack:SetHide(true)
    local y = 0
    local function label(str, x)
        local control = listLabels[style]:GetInstance(group.Root).Paragraph
        control:SetOffsetVal(20 + x, y)
        control:SetWrapWidth(width - x)
        control:SetText(str)
        return control:GetSizeY()
    end

    local gap = label(" ", 0)
    for line in (text .. "\n"):gmatch("([^\n]*)\n") do
        if line == "" then
            y = y + gap
        else
            -- The indented bullet already in the localization doubles as
            -- the fallback for UIs that render these chapters themselves.
            local x = 0
            local body = line:match("^%[ICON_Bullet%]%s*(.*)")
            if not body then
                body = line:match("^%[COLOR:DarkBlue%]%s+%[ICON_Bullet%]%[ENDCOLOR%]%s*(.*)")
                if body then x = 14 end
            end
            if body then
                label("[ICON_Bullet]", x)
                x = x + 24
            end
            y = y + label(body or line, x)
        end
    end
    group.Root:SetSizeY(y)
end

local function DrawListChapter(header, paragraphs)
    if type(paragraphs) ~= "table" then return false end
    local section, page = GetCurrentPage()
    local overview = section == "CONCEPTS" and page:match("^CSC_")
    -- The three Quarter district pages reuse the overview's construction text.
    if not overview and not (section == "DISTRICTS" and header == "LOC_CSC_QUARTER_CONSTRUCTION_TITLE") then
        return false
    end
    local lists = {}
    for i, key in ipairs(paragraphs) do
        if key:match("^LOC_PEDIA_CONCEPTS_PAGE_CSC_") then
            local text = Locale.Lookup(key)
            if text:find("[ICON_Bullet]", 1, true) then
                lists[i] = text:gsub("%[NEWLINE%]", "\n")
            end
        end
    end
    if not next(lists) then return false end
    if header then AddHeader(header) end
    for i, key in ipairs(paragraphs) do
        if lists[i] then DrawList(lists[i], not overview) else AddParagraph(key) end
    end
    return true
end

-- Simple pages use AddParagraphs directly when the banner is also the title.
local addParagraphs = AddParagraphs
function AddParagraphs(paragraphs)
    if not DrawListChapter(nil, paragraphs) then return addParagraphs(paragraphs) end
end

-- Only combine a complete set of Market sales. Whichever Quarter loads
-- first can have a bare effect if there was no original description.
local function MarketDescription(text)
    if not Locale.HasTextKey("LOC_CSC_MARKET_EXCHANGES_PEDIA") then return text end
    local combined = text
    for _, quarter in ipairs({"TAILORS", "APOTHECARIES"}) do
        local key = "LOC_CSC_" .. quarter .. "_STAGE_3_MARKET_EFFECT"
        local previous = combined
        combined = combined:gsub("{" .. key .. "_APPEND}", ""):gsub("{" .. key .. "}", "")
        if combined == previous then return text end
    end
    local prefix = combined:match("^{LOC_CSC_BAKERS_STAGE_3_EFFECT}") and "" or "[NEWLINE][NEWLINE]"
    return combined:gsub("{LOC_CSC_BAKERS_STAGE_3_EFFECT}", prefix .. "{LOC_CSC_MARKET_EXCHANGES_PEDIA}")
end

-- The native Building layout (also used by wonders) passes Buildings.Description
-- directly to AddChapter before reading its registered chapters. Substitute
-- just our text keys here, leaving the full production tooltip, the vanilla
-- description and any other mod's additions untouched.
local addChapter = AddChapter
function AddChapter(header, paragraphs)
    if header and DrawListChapter(header, paragraphs) then return end
    if header == "LOC_UI_PEDIA_DESCRIPTION" and type(paragraphs) == "string"
        and paragraphs:find("_CSC_", 1, true) then
        local section, page = GetCurrentPage()
        if (section == "BUILDINGS" or section == "WONDERS")
            and GetChapterHeader(section, page, "CSCSERVICES") then
            if paragraphs:find("{LOC_CSC_BAKERS_STAGE_3_EFFECT}", 1, true) then
                paragraphs = MarketDescription(paragraphs)
            end
            paragraphs = paragraphs:gsub("LOC_[%w_]+", function(tag)
                if (tag:match("^LOC_BUILDING_CSC_") or tag:match("^LOC_CSC_"))
                    and Locale.HasTextKey(tag .. "_PEDIA") then
                    return tag .. "_PEDIA"
                end
                return tag
            end)
        end
    end
    return addChapter(header, paragraphs)
end
