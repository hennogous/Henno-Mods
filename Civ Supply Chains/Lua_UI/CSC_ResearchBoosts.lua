-- SQL evaluates each producer against its live inputs and customers. Only
-- Guilds combines cities. These are one-time discoveries, independent of the
-- Service buildings, which the player can earn after finishing the research.
local objectives = {};
local function register(name, isTech)
    local kind = (isTech and "TECH_" or "CIVIC_") .. name;
    for row in GameInfo.Boosts() do
        -- A later mod can replace an objective without leaving a second way
        -- to earn it through our gameplay events.
        if (row.TechnologyType or row.CivicType) == kind
            and row.TriggerDescription == "LOC_CSC_" .. name .. "_TRIGGER"
            and row.BoostClass == "BOOST_TRIGGER_NONE_LATE_GAME_CRITICAL_TECH" then
            local research = isTech and GameInfo.Technologies or GameInfo.Civics;
            table.insert(objectives, { Name = name, Index = research[kind].Index, Tech = isTech });
            return;
        end
    end
end

-- Fixed grant order if a single improvement completes several objectives.
register("FEUDALISM");
register("NAVAL_TRADITION");
register("GUILDS");
register("OPERA_BALLET");
register("CHEMISTRY", true);
register("6T_ALCHEMY", true);
-- Route objectives are checked when the synchronized city snapshot is accepted.
if #objectives == 0 then return; end

local function qualifies(cities, name)
    if name == "GUILDS" then
        -- Both Mills represent one trade. Recompute from current supply so
        -- repeat events, pillage and repair cannot accumulate partial credit.
        local milling, weaving, herbalism = false, false, false;
        for _, city in cities:Members() do
            milling = milling or (city:GetProperty("CSC_BOOST_GUILDS_BAKERS") or 0) > 0;
            weaving = weaving or (city:GetProperty("CSC_BOOST_GUILDS_TAILORS") or 0) > 0;
            herbalism = herbalism or (city:GetProperty("CSC_BOOST_GUILDS_APOTHECARIES") or 0) > 0;
            if (milling and weaving) or (herbalism and (milling or weaving)) then return true; end
        end
    else
        local key = "CSC_BOOST_" .. name;
        for _, city in cities:Members() do
            if (city:GetProperty(key) or 0) > 0 then return true; end
        end
    end
    return false;
end

-- Source 0 displays the objective's own story. The native research state
-- handles boost amounts, other sources of boosts and save persistence.
local BOOST_SOURCE_TRIGGER = 0;
local function checkPlayer(playerID)
    local player = Players[playerID];
    if not player or not player:IsMajor() or not player:IsAlive() then return; end
    for _, objective in ipairs(objectives) do
        local research = objective.Tech and player:GetTechs() or player:GetCulture();
        local index = objective.Index;
        local hasResearch = objective.Tech and research.HasTech or research.HasCivic;
        if not research:HasBoostBeenTriggered(index) and not hasResearch(research, index)
            and qualifies(player:GetCities(), objective.Name) then
            research:TriggerBoost(index, BOOST_SOURCE_TRIGGER);
        end
    end
end

-- A neighbouring city's customer or material can complete the chain. Check
-- the owner even when the last piece was purchased, improved or repaired.
local function onMapChange(x, y, item, playerID)
    local plot = Map.GetPlot(x, y);
    checkPlayer(plot and plot:GetOwner() or playerID);
end

Events.BuildingAddedToMap.Add(onMapChange);
if Events.ImprovementAddedToMap then Events.ImprovementAddedToMap.Add(onMapChange); end
if Events.ImprovementChanged then Events.ImprovementChanged.Add(onMapChange); end
if Events.CityTransfered then Events.CityTransfered.Add(checkPlayer); end
if Events.CityTileOwnershipChanged then Events.CityTileOwnershipChanged.Add(checkPlayer); end
if GameEvents.BuildingConstructed then GameEvents.BuildingConstructed.Add(checkPlayer); end
if GameEvents.BuildingPillageStateChanged then GameEvents.BuildingPillageStateChanged.Add(checkPlayer); end
-- Catch restored games, ownership changes and modifiers that settle after
-- the construction callback. No UI events or local-player checks are used.
GameEvents.PlayerTurnStarted.Add(checkPlayer);
