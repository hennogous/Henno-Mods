-- Passive endpoint receipt for roadmap Problem 15. The game controller runs
-- this once after saving. The gameplay reader supplies actual routes, city
-- identities and published counts; the census never constructs trade orders.
local reader=ExposedMembers and ExposedMembers.CSC_TradeRoutes
if not reader or not reader.GetFacts or not GameInfo.CSC_TradeRouteChannels then
    print('CSC_TRADE_CENSUS_UNAVAILABLE','route reader')
    return
end
local facts=reader.GetFacts()
if not facts or facts.turn~=Game.GetCurrentGameTurn() then
    print('CSC_TRADE_CENSUS_UNAVAILABLE','current route facts')
    return
end
local keys,channels={},{}
for key in pairs(facts.cities) do keys[#keys+1]=key end
for channel in GameInfo.CSC_TradeRouteChannels() do channels[#channels+1]=channel end
table.sort(keys)
table.sort(channels,function(a,b)return a.ChannelId<b.ChannelId end)
for _,channel in ipairs(channels) do
    local imports,exports=0,0
    for _,key in ipairs(keys) do
        local city=facts.cities[key]
        local imported=city.counts[channel.ImportProperty] or 0
        local exported=city.counts[channel.ExportProperty] or 0
        -- Count imports at the route's origin and exports at its destination.
        -- They may belong to different players. Preserve both seat identities
        -- for the benchmark's original-AI filter and for cross-border trades.
        if imported>0 or exported>0 then
            print('CSC_TRADE_CENSUS_CITY',channel.ChannelId,city.player,city.city,imported,exported)
        end
        imports=imports+imported
        exports=exports+exported
    end
    print('CSC_TRADE_CENSUS_CHANNEL',channel.ChannelId,imports,exports)
end
for _,route in ipairs(facts.routes) do
    print('CSC_TRADE_CENSUS_ROUTE',route.origin,route.destination)
end
print('CSC_TRADE_CENSUS_END',facts.turn,#keys,#channels,#facts.routes)
