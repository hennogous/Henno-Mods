-- Extend only the HistoricMoments screen. Leave the stock popup queue,
-- era headings, animation preference, end-game viewer and card layout intact.
include("HistoricMoments");
local stockDisplay = DisplayTimeline;
local key = "MOMENT_CSC_SPLENDID_BAKERS";
local info = GameInfo.Moments and GameInfo.Moments[key];
if not stockDisplay or not info then return; end

-- A display-only selection ID. Stock uses -1 for no selection and nonnegative
-- history IDs for real entries. Never send this value to the history manager.
local cardID = -2;

local function BakersCard(playerID)
    if not playerID or playerID < 0 then return nil; end
    local player = Players[playerID];
    local award = player and player:GetProperty(key);
    if not award then return nil; end
    return {
        ID = cardID, ActingPlayer = playerID, Type = key, ExtraData = {},
        Turn = award.Turn, GameEra = award.GameEra, EraScore = award.EraScore,
        InstanceDescription = Locale.Lookup(info.InstanceDescription, Locale.Lookup(award.CityName)),
    };
end

local function WithBakers(rows, card)
    -- Keep native order and IDs intact, including ties. Place our one card
    -- after other entries from the same turn, before the next era's heading.
    local result = {};
    for _, row in ipairs(rows) do
        if card and (row.Turn > card.Turn or
            (row.Turn == card.Turn and row.GameEra > card.GameEra)) then
            result[#result + 1] = card;
            card = nil;
        end
        result[#result + 1] = row;
    end
    if card then result[#result + 1] = card; end
    return result;
end

function DisplayTimeline(showAnim)
    local playerID = Game.GetLocalPlayer();
    local card = BakersCard(playerID);
    if not card then return stockDisplay(showAnim); end

    -- Firaxis keeps selection and scroll state local to the included file.
    -- Its display routine reads history exactly once. Shadow the context's
    -- Game binding just until that lookup, without editing any engine method.
    -- Restore even on early hotseat returns or an error before the lookup.
    local original = Game;
    local history = original.GetHistoryManager();
    local reader = {};
    function reader:GetAllMomentsData(owner, minimum)
        local rows = history:GetAllMomentsData(owner, minimum);
        if owner == playerID and info.InterestLevel >= minimum then
            return WithBakers(rows, card);
        end
        return rows;
    end
    Game = setmetatable({ GetHistoryManager = function()
        Game = original;
        return reader;
    end }, { __index = original });
    local ok, err = pcall(stockDisplay, showAnim);
    Game = original;
    if not ok then error(err); end
end

-- Interest 2 is click-only. The ordinary notification never pretends that
-- GameCore assigned a MomentID, so stock notification handling stays separate.
LuaEvents.CSC_ShowSplendidBakers.Add(function()
    if BakersCard(Game.GetLocalPlayer()) then
        ShowNewTimelineMoment({ momentID = cardID, showAnim = true });
    end
end);
