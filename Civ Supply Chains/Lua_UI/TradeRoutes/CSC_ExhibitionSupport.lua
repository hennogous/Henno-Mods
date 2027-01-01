-- Purely presentational. Use actual route eligibility for a proposed
-- destination and accepted import totals for the existing collection.
include("CSC_ExhibitionGoods")
include("CSC_TradeRouteCore")
include("CSC_TradeRouteFacts")
local E, R = CSC_ExhibitionGoods, CSC_TradeRouteCore
local definitions = R.ReadDefinitions(GameInfo)
local reader = definitions and CSC_TradeRouteFacts.New(GameInfo,definitions)

function E.Name(row)
    return Locale.Lookup("LOC_CSC_EXHIBIT_" .. row.item.key)
end

local function Supplies(row, origin, destination)
    for _,channel in ipairs(row.item.channels) do
        if R.Eligible(definitions.byId[channel.id], origin, destination) then return true end
    end
    return false
end

-- Only read outgoing routes from the local origin. A duplicate route or a
-- local source must never add another five Tourism to a candidate preview.
local function Destinations(city)
    local list = {}
    local trade = city:GetTrade()
    for _,route in ipairs(trade and trade:GetOutgoingRoutes() or {}) do
        local owner = Players[route.DestinationCityPlayer]
        local dest = owner and owner:GetCities():FindID(route.DestinationCityID)
        if dest then list[#list+1] = {city=dest, facts=reader.City(dest)} end
    end
    return list
end

function E.Preview(city, destination)
    if not reader or not city or not destination or city:GetOwner() ~= Game.GetLocalPlayer()
        or not E.Open(city) then return "", 0 end
    local origin, target = reader.City(city), reader.City(destination)
    local lines, gain, routes = {}, 0, nil
    for _,row in ipairs(E.Read(city)) do
        if Supplies(row,origin,target) then
            local status = "NEW"
            if row.present then
                status = "DUPLICATE"
                if not row.made and row.imports == 1 then
                    routes = routes or Destinations(city)
                    for _,active in ipairs(routes) do
                        if active.facts.key == target.key then status="RETAINED" end
                    end
                end
            else
                gain = gain + 5
            end
            lines[#lines+1] = Locale.Lookup("LOC_CSC_EXHIBIT_" .. status, E.Name(row))
        end
    end
    if #lines == 0 then return "", 0 end
    return Locale.Lookup("LOC_GOVERNOR_PROMOTION_MERCHANT_CURATOR_NAME") .. "[NEWLINE]"
        .. table.concat(lines,"[NEWLINE]"), gain
end

function E.Describe(city, rows)
    local origin, routes = reader.City(city), Destinations(city)
    for _,row in ipairs(rows) do
        local sources, names = {}, {}
        if row.made then sources[#sources+1] = Locale.Lookup("LOC_CSC_EXHIBIT_LOCAL") end
        if row.imports > 0 then
            for _,route in ipairs(routes) do
                if Supplies(row,origin,route.facts) then names[#names+1] = Locale.Lookup(route.city:GetName()) end
            end
            table.sort(names)
            sources[#sources+1] = #names > 0 and Locale.Lookup("LOC_CSC_EXHIBIT_FROM",table.concat(names,", "))
                or Locale.Lookup("LOC_CSC_EXHIBIT_IMPORTED")
        end
        row.source = table.concat(sources,"[NEWLINE]")
        if not row.present then
            local building = GameInfo.Buildings[row.item.channels[1].building]
            row.source = Locale.Lookup("LOC_CSC_EXHIBIT_NEEDED", Locale.Lookup(building.Name))
        end
    end
end
