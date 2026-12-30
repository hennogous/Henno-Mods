-- Network-operation receiver for the host UI's complete per-city route snapshot.
-- Do not consult local UI/Network state here: this callback executes identically
-- on every peer through PlayerOperations.EXECUTE_SCRIPT, including AI targets.
local REVISION = "CSC_TRADE_ROUTE_REVISION";
-- This shared schema is also the mutation order. Bit flags are derived here rather
-- than trusted as independent UI input. Each channel declares its counter width.
include("CSC_TradeRouteCore");
local definitions,problem=CSC_TradeRouteCore.ReadDefinitions(GameInfo);
if not definitions then print('CSC_ROUTE_RECEIVER_UNAVAILABLE '..tostring(problem));return;end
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
local function integer(value)
    return type(value) == "number" and value >= 0 and value <= 2147483647 and value == math.floor(value);
end
local function set(owner, name, value)
    if (owner:GetProperty(name) or 0) ~= value then owner:SetProperty(name, value); end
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
    -- Publish acknowledgement only after all flag writes; duplicates with this
    -- revision become no-ops on every peer, independent of UI event timing.
    set(city, REVISION, parameters.Revision + 1);
end

GameEvents.CSC_SetBakersTradeRouteProperties.Add(CSC_SetBakersTradeRouteProperties);
