-- Network-operation receiver for the host UI's complete per-city route snapshot.
-- Do not consult local UI/Network state here: this callback executes identically
-- on every peer through PlayerOperations.EXECUTE_SCRIPT, including AI targets.
local REVISION = "CSC_TRADE_ROUTE_REVISION";
-- This shared schema is also the mutation order. Bit flags are derived here rather
-- than trusted as independent UI input. Each channel declares its counter width.
include("CSC_TradeRouteCore");
include("CSC_ExhibitionGoods");
local definitions,problem=CSC_TradeRouteCore.ReadDefinitions(GameInfo);
if not definitions then print('CSC_ROUTE_RECEIVER_UNAVAILABLE '..tostring(problem));return;end
CSC_TradeRouteCore.BindResearch(definitions,GameInfo);
local FIELDS=CSC_TradeRouteCore.Fields(definitions);

-- A modifier-backed player property can be present in Gameplay while the UI
-- copy still returns nil. Read only the declared domestic gate in its owning
-- context. The host still sends the ordinary synchronized route snapshot.
ExposedMembers = ExposedMembers or {};
function ExposedMembers.CSC_ReadDomesticRouteGate(playerID, channelID)
    local channel = definitions.byId[channelID];
    local player = Players[playerID];
    if not channel or not channel.domesticProperty or not player then return 0; end
    return player:GetProperty(channel.domesticProperty) or 0;
end
-- Direct building pillage and repair do not reliably emit BuildingChanged
-- in the UI. Only invalidate its observation here. The host still sends the
-- full revision-checked operation and gameplay never consumes a UI return.
if GameEvents.BuildingPillageStateChanged then
    GameEvents.BuildingPillageStateChanged.Add(function()
        local routes = ExposedMembers.CSC_TradeRoutes
        if routes and routes.RequestPillageRefresh then routes.RequestPillageRefresh() end
    end)
end

local function integer(value)
    return type(value) == "number" and value >= 0 and value <= 2147483647 and value == math.floor(value);
end
local function set(owner, name, value)
    if (owner:GetProperty(name) or 0) ~= value then owner:SetProperty(name, value); end
end

-- Evaluate one complete, accepted city snapshot. Reading counters during
-- individual property writes could combine expired imports with new ones.
-- The supplier owns the Eureka and the importing city owns the Inspiration.
local function checkResearch(state)
    if not definitions.refrigeration and not definitions.consumerism then return; end
    local player = Players[state.CityPlayerID];
    if not player or not player:IsMajor() or not player:IsAlive() then return; end
    local tech = definitions.refrigeration;
    if tech and state.BakersImportingCities >= 2 then
        local techs = player:GetTechs();
        if not techs:HasTech(tech) and not techs:HasBoostBeenTriggered(tech) then
            techs:TriggerBoost(tech, 0);
        end
    end
    local civic = definitions.consumerism;
    if not civic then return; end
    local first;
    for _, channel in ipairs(definitions.channels) do
        -- Consumerism and Refrigeration require finished goods.
        if channel.stage ~= 2 and state[channel.importField] > 0 then
            -- Stage 3 and Stage 4 of the same chain are one trade.
            if first and first ~= channel.quarter then
                local culture = player:GetCulture();
                if not culture:HasCivic(civic) and not culture:HasBoostBeenTriggered(civic) then
                    culture:TriggerBoost(civic, 0);
                end
                return;
            end
            first = channel.quarter;
        end
    end
end

function CSC_SetBakersTradeRouteProperties(senderID, parameters)
    -- Validate the entire snapshot before any property write. Otherwise a bad
    -- later field could leave SQL seeing a mixture of old and new route counts.
    if Players[senderID] == nil or type(parameters) ~= "table" or parameters.Version ~= 2 then return; end
    if parameters.Turn ~= Game.GetCurrentGameTurn() then return; end
    for _, name in ipairs({"CityPlayerID", "CityID", "CityX", "CityY", "Revision"}) do
        if not integer(parameters[name]) then return; end
    end
    local plot = Map.GetPlot(parameters.CityX, parameters.CityY);
    local city = CityManager.GetCityAt(parameters.CityX, parameters.CityY);
    if plot == nil or city == nil or city:GetOwner() ~= parameters.CityPlayerID or city:GetID() ~= parameters.CityID then return; end
    -- A capture/raze/replacement or already accepted newer snapshot invalidates
    -- queued input. Revision is saved with the city, so reloads preserve it.
    if (city:GetProperty(REVISION) or 0) ~= parameters.Revision then return; end
    for _, field in ipairs(FIELDS) do
        local value = parameters[field[1]];
        if not integer(value) or (field[1] == "HasBakersQuarter" and value > 1) then return; end
        if field[3] and #field[3] > 5 and value >= 2 * field[3][#field[3]] then return; end
    end
    if definitions.refrigeration then
        local exports = 0;
        for _, channel in ipairs(definitions.channels) do
            if channel.stage ~= 2 and channel.quarter == "BAKERS" then exports = exports + parameters[channel.exportField]; end
        end
        if parameters.BakersImportingCities > exports then return; end
    end
    for _, field in ipairs(FIELDS) do
        local value, name = parameters[field[1]], field[2];
        set(plot, name, value);
        set(city, name, value);
        if field[3] then
            for _, bit in ipairs(field[3]) do
                local flag = math.floor(value / bit) % 2;
                set(plot, name .. "_BIT_" .. bit, flag);
                set(city, name .. "_BIT_" .. bit, flag);
            end
        end
    end
    if CSC_ExhibitionGoods then CSC_ExhibitionGoods.Publish(city, plot); end
    -- Publish acknowledgement only after all flag writes; duplicates with this
    -- revision become no-ops on every peer, independent of UI event timing.
    set(city, REVISION, parameters.Revision + 1);
    checkResearch(parameters);
end

GameEvents.CSC_SetBakersTradeRouteProperties.Add(CSC_SetBakersTradeRouteProperties);
