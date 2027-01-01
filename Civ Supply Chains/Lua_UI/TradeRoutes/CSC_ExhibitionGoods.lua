-- Shared by the Governor and route refreshes, City Details and route previews.
-- Use the database's Stage 4 channels. Two sources of the same craft make
-- one exhibit. A new Quarter only needs a localized name for its goods.
if CSC_ExhibitionGoods then return end
CSC_ExhibitionGoods = {}
local E = CSC_ExhibitionGoods
local catalogue
local function Catalogue()
    if catalogue then return catalogue end
    local supplies, byQuarter = {}, {}
    catalogue = {}
    for row in GameInfo.CSC_TradeRouteChannelFacts() do
        if row.ProducerStage == 4 then supplies[row.ChannelId] = row.SupplyProperty end
    end
    for row in GameInfo.CSC_TradeRouteChannels() do
        local key = row.QuarterKey
        if supplies[row.ChannelId] then
            local item = byQuarter[key]
            if not item then
                item = {key=key, channels={}, icon="ICON_" .. row.ProducerBuildingType}
                byQuarter[key] = item
                table.insert(catalogue, item)
            end
            table.insert(item.channels, {id=row.ChannelId, supply=supplies[row.ChannelId],
                imports=row.ImportProperty, building=GameInfo.Buildings[row.ProducerBuildingType].Index})
        end
    end
    table.sort(catalogue, function(a,b) return a.key < b.key end)
    return catalogue
end

function E.Open(city)
    local center = Map.GetPlot(city:GetX(), city:GetY())
    return center and center:GetProperty("CSC_EXHIBITION_OPEN") == 1
end

function E.Read(city)
    local rows, count = {}, 0
    local buildings = city:GetBuildings()
    for _, item in ipairs(Catalogue()) do
        local made, imports = false, 0
        for _, channel in ipairs(item.channels) do
            if (city:GetProperty(channel.supply) or 0) > 0 and buildings:HasBuilding(channel.building)
                and not buildings:IsPillaged(channel.building) then made = true end
            imports = imports + (city:GetProperty(channel.imports) or 0)
        end
        local present = made or imports > 0
        if present then count = count + 1 end
        rows[#rows+1] = {item=item, made=made, imports=imports, present=present}
    end
    return rows, count
end

-- Gameplay only. Reconcile both after a complete synchronized import update
-- and on local supply / Governor changes, whichever arrives last. Native
-- district modifiers consume these flags only on the receiving City Center.
function E.Publish(city, center)
    local function write(key, n)
        if (center:GetProperty(key) or 0) ~= n then center:SetProperty(key,n) end
    end
    local active = (city:GetProperty("CSC_GREAT_EXHIBITIONS") or 0) > 0
    local count = 0
    if active then
        local _, total = E.Read(city)
        count = total
    end
    write("CSC_EXHIBITION_OPEN", active and 1 or 0)
    if (center:GetProperty("CSC_EXHIBITED_GOODS") or 0) ~= count then
        local bit = 1
        while bit <= 128 do
            write("CSC_EXHIBITED_GOODS_BIT_" .. bit, math.floor(count / bit) % 2)
            bit = bit * 2
        end
        write("CSC_EXHIBITED_GOODS", count)
    end
end
