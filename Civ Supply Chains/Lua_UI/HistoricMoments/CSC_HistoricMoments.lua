-- Extend only the HistoricMoments screen. Leave the stock popup queue,
-- era headings, animation preference, end-game viewer and card layout intact.
include("HistoricMoments");
local stockDisplay = DisplayTimeline;
if not stockDisplay or not GameInfo.Moments then return; end
include("CSC_SplendidTypes");

local function Before(a, b)
    if a.Turn ~= b.Turn then return a.Turn < b.Turn; end
    if a.GameEra ~= b.GameEra then return a.GameEra < b.GameEra; end
    -- Keep native entries first on a shared turn. Order CSC ties by the
    -- shared list so clicks select the same card after a save or reload.
    return a.ID > b.ID;
end

local function Cards(playerID)
    local player = playerID and playerID >= 0 and Players[playerID];
    local cards = {};
    if not player then return cards; end
    for _, quarter in ipairs(CSC_SplendidQuarters) do
        local award = player:GetProperty(quarter.Moment);
        local info = GameInfo.Moments[quarter.Moment];
        if award and info then
            cards[#cards + 1] = {
                ID = quarter.CardID, ActingPlayer = playerID, Type = quarter.Moment, ExtraData = {},
                Turn = award.Turn, GameEra = award.GameEra, EraScore = award.EraScore,
                InstanceDescription = Locale.Lookup(info.InstanceDescription, Locale.Lookup(award.CityName)),
            };
        end
    end
    table.sort(cards, Before);
    return cards;
end

local function WithQuarters(rows, cards, minimum)
    -- Merge the sorted cards into a fresh array. Never sort or edit stock rows.
    local result, i = {}, 1;
    local function AddCard()
        local card = cards[i];
        if GameInfo.Moments[card.Type].InterestLevel >= minimum then
            result[#result + 1] = card;
        end
        i = i + 1;
    end
    for _, row in ipairs(rows) do
        while cards[i] and Before(cards[i], row) do AddCard(); end
        result[#result + 1] = row;
    end
    while cards[i] do AddCard(); end
    return result;
end

function DisplayTimeline(showAnim)
    local playerID = Game.GetLocalPlayer();
    local cards = Cards(playerID);
    if #cards == 0 then return stockDisplay(showAnim); end

    -- Firaxis keeps selection and scroll state local to the included file.
    -- Its display routine reads history exactly once. Shadow the context's
    -- Game binding just until that lookup, without editing any engine method.
    -- Restore even on early hotseat returns or an error before the lookup.
    local original = Game;
    local history = original.GetHistoryManager();
    local reader = {};
    function reader:GetAllMomentsData(owner, minimum)
        local rows = history:GetAllMomentsData(owner, minimum);
        if owner == playerID then
            return WithQuarters(rows, cards, minimum);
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
LuaEvents.CSC_ShowSplendidQuarter.Add(function(moment)
    for _, card in ipairs(Cards(Game.GetLocalPlayer())) do
        if card.Type == moment then
            ShowNewTimelineMoment({ momentID = card.ID, showAnim = true });
            return;
        end
    end
end);
