-- Shared route arithmetic. Gameplay UI supplies observed endpoints/routes,
-- previews supply one candidate, and the AI supplies explicit before/after
-- facts. This kernel reads no game objects, writes no properties and invents
-- neither routes nor workers. Native SQL is the payout authority; its validated
-- read-model supplies every actual bit, including optional Gold companions.
CSC_TradeRouteCore={}
local R=CSC_TradeRouteCore

local function finite(v)return(type(v)=='number'or type(v)=='integer')and v==v and math.abs(v)<math.huge end
function R.CityKey(player,city)
    if not finite(player)or not finite(city)or player<0 or city<0 or player%1~=0 or city%1~=0 then return nil end
    return string.format('%.0f:%.0f',player,city)
end

function R.ReadDefinitions(info)
    for _,name in ipairs({'CSC_TradeRouteChannels','CSC_TradeRouteChannelFacts','CSC_TradeRouteSupplyRequirements',
        'CSC_TradeRoutePayoutBindings','CSC_TradeRoutePayouts'})do
        if not info[name]then return nil,'Route definition table unavailable: '..name end
    end
    local result={channels={},byId={}}
    -- Old fixtures and packages without the economic cards retain their
    -- original snapshot schema. Both contexts read the same loaded policies.
    if info.Policies and info.Policies.POLICY_CSC_EXPORT_BOUNTIES then
        result.exportCard=info.Policies.POLICY_CSC_EXPORT_BOUNTIES.Index
        result.industries={}
    end
    for row in info.CSC_TradeRouteChannels()do
        local channel={id=row.ChannelId,quarter=row.QuarterKey,producer=row.ProducerBuildingType,
            requireProducer=row.RequireProducerBuilding==1 or row.RequireProducerBuilding==true,
            importField=row.ImportField,exportField=row.ExportField,
            domesticProperty=row.DomesticPlayerProperty,bits={},
            importProperty=row.ImportProperty,exportProperty=row.ExportProperty,requirements={},legs={},payouts={}}
        local maxBit=row.MaxBit or 16
        if maxBit~=16 and maxBit~=4096 then return nil,'Unknown route counter width: '..channel.id end
        local bit=1
        while bit<=maxBit do
            channel.bits[#channel.bits+1]=bit
            bit=bit*2
        end
        result.channels[#result.channels+1]=channel;result.byId[channel.id]=channel
    end
    if #result.channels==0 then return nil,'No route channels'end
    table.sort(result.channels,function(a,b)return a.id<b.id end)
    for row in info.CSC_TradeRouteChannelFacts()do
        local channel=result.byId[row.ChannelId]
        if not channel then return nil,'Unknown route facts'end
        channel.supplyProperty=row.SupplyProperty;channel.district=row.OriginDistrictType;channel.stage=row.ProducerStage
    end
    for row in info.CSC_TradeRouteSupplyRequirements()do
        local channel=result.byId[row.ChannelId]
        if not channel then return nil,'Unknown route supply requirement'end
        channel.requirements[#channel.requirements+1]={tag=row.MaterialClass,count=row.MinimumCount}
    end
    for row in info.CSC_TradeRoutePayoutBindings()do
        local channel=result.byId[row.ChannelId]
        if not channel or channel.legs[row.LegKey]then return nil,'Invalid route payout binding'end
        channel.legs[row.LegKey]={recipient=row.Recipient,bits={}}
    end
    for row in info.CSC_TradeRoutePayouts()do
        local channel=result.byId[row.ChannelId]
        local leg=channel and channel.legs[row.LegKey]
        if not leg or leg.bits[row.Bit]or not finite(row.Amount)or not row.YieldType
            or leg.recipient~=row.Recipient then return nil,'Invalid native route payout row'end
        local payout={leg=row.LegKey,recipient=row.Recipient,bit=row.Bit,yield=row.YieldType,
            amount=row.Amount,building=row.BuildingType}
        leg.bits[row.Bit]=payout;channel.payouts[#channel.payouts+1]=payout
    end
    for _,channel in ipairs(result.channels)do
        if not channel.supplyProperty or not channel.district or not channel.stage or #channel.requirements==0 then
            return nil,'Incomplete route channel: '..channel.id
        end
        local count=0
        for _,leg in pairs(channel.legs)do
            count=count+1
            for _,bit in ipairs(channel.bits)do if not leg.bits[bit]then return nil,'Missing native route bit: '..channel.id end end
        end
        if count==0 or #channel.payouts~=#channel.bits*count then return nil,'Incomplete native route payouts: '..channel.id end
        table.sort(channel.payouts,function(a,b)return a.leg<b.leg or a.leg==b.leg and a.bit<b.bit end)
    end
    if result.industries then
        local seen={}
        for _,channel in ipairs(result.channels)do
            if not channel.domesticProperty and not seen[channel.quarter] then
                seen[channel.quarter]=true
                result.industries[#result.industries+1]=channel.quarter
            end
        end
    end
    return result
end

function R.Eligible(channel,origin,destination)
    if not origin or not destination or(origin.quarters or{})[channel.district]then return false end
    -- Check ownership before aggregation. Ordinary medicine and foreign
    -- routes still use their original channels. Forecasts copy this same
    -- observed player flag, so no prospective recruitment is priced.
    if channel.domesticProperty and (origin.player==nil or origin.player~=destination.player or
        (tonumber((origin.properties or{})[channel.domesticProperty])or 0)<=0)then return false end
    local supplied=tonumber((destination.properties or{})[channel.supplyProperty])or 0
    return supplied>0 and(not channel.requireProducer or(destination.buildings or{})[channel.producer]==true)
end

function R.FamilyStates(definitions,origin,destination,quarter)
    local states={}
    for _,channel in ipairs(definitions.channels)do if channel.quarter==quarter then
        states[channel.stage]=R.Eligible(channel,origin,destination)or states[channel.stage]
    end end
    return states[3]==true,states[4]==true
end

-- Only the live scanner and synchronized receiver bind research. Previews
-- and AI projections never register or grant a discovery. Respect other
-- mods replacing a 6T objective, including the Brewery alternative.
function R.BindResearch(definitions,info)
    if not info.Boosts then return end
    for row in info.Boosts()do
        if row.BoostClass=='BOOST_TRIGGER_NONE_LATE_GAME_CRITICAL_TECH' then
            if row.TechnologyType=='TECH_6T_REFRIGERATION' and row.TriggerDescription=='LOC_CSC_6T_REFRIGERATION_TRIGGER' then
                definitions.refrigeration=info.Technologies[row.TechnologyType].Index
            elseif row.CivicType=='CIVIC_6T_CONSUMERISM' and row.TriggerDescription=='LOC_CSC_6T_CONSUMERISM_TRIGGER' then
                definitions.consumerism=info.Civics[row.CivicType].Index
            end
        end
    end
end

-- Protocol fields are generated from the same channel relationships. The one
-- historical Quarter flag remains for existing SQL/save consumers. Sorting is
-- the deterministic mutation/publication order shared by UI and gameplay.
function R.Fields(definitions)
    local result={{'HasBakersQuarter','CSC_HAS_BAKERS_QUARTER'}}
    if definitions.exportCard then
        result[#result+1]={'ArmyGoods','CSC_ARMY_GOODS'}
        -- Keep the attribution for the individual Quarter ledger. Only the
        -- combined count drives native city income.
        for _,key in ipairs(definitions.industries)do
            result[#result+1]={'ForeignSales_'..key,'CSC_FOREIGN_SALES_'..key}
        end
        result[#result+1]={'ForeignSales','CSC_FOREIGN_SALES',{1,2,4,8,16,32,64,128,256,512,1024,2048,4096,8192,16384,32768,65536}}
    end
    if definitions.refrigeration then
        result[#result+1]={'BakersImportingCities','CSC_BAKERS_IMPORTING_CITIES'}
    end
    for _,channel in ipairs(definitions.channels)do
        result[#result+1]={channel.importField,channel.importProperty,channel.bits}
        result[#result+1]={channel.exportField,channel.exportProperty,channel.bits}
    end
    return result
end

-- Only finished goods count for export policies. Flour is an intermediate
-- input and Genroku's medicine bonus accompanies an existing sale.
local function sold(channel,destination)
    return channel.stage ~= 2 and not channel.domesticProperty and (destination.buildings or {})[channel.producer]
end

function R.Accumulate(routes,cities,definitions)
    local counts={}
    local importers=definitions.refrigeration and {}
    for key,city in pairs(cities)do
        if key~=R.CityKey(city.player,city.city)then return nil,'Route endpoint identity mismatch'end
        counts[key]={player=city.player,city=city.city,channels={}}
        if definitions.exportCard then
            local state=counts[key]
            state.goods={};state.foreignSales=0;state.salesByQuarter={}
            for _,channel in ipairs(definitions.channels)do
                if channel.stage==3 and sold(channel,city) and (tonumber(city.properties[channel.supplyProperty]) or 0)>0 then
                    state.goods[channel.quarter]=true
                end
            end
        end
        for _,channel in ipairs(definitions.channels)do counts[key].channels[channel.id]={ORIGIN=0,DESTINATION=0}end
    end
    for _,route in ipairs(routes)do
        local origin,destination=cities[route.origin],cities[route.destination]
        -- The game can expose an obsolete route while its endpoint is removed.
        -- The scanner has always skipped such routes; keep that native UI rule.
        if origin and destination then
            for _,channel in ipairs(definitions.channels)do if R.Eligible(channel,origin,destination)then
                local o=counts[route.origin].channels[channel.id]
                local d=counts[route.destination].channels[channel.id]
                o.ORIGIN=o.ORIGIN+1;d.DESTINATION=d.DESTINATION+1
                if definitions.exportCard and sold(channel,destination) then
                    if origin.player~=destination.player then
                        local supplier=counts[route.destination]
                        supplier.foreignSales=supplier.foreignSales+1
                        d.foreign=(d.foreign or 0)+1
                        local sales=supplier.salesByQuarter
                        sales[channel.quarter]=(sales[channel.quarter] or 0)+1
                    elseif channel.stage==3 then
                        counts[route.origin].goods[channel.quarter]=true
                    end
                end
                -- Food flows back to the Trader's origin. Both buildings can
                -- serve it on one route. Count the (player,city) key once.
                if importers and channel.stage ~= 2 and channel.quarter=='BAKERS' then
                    local seen=importers[route.destination] or {}
                    importers[route.destination]=seen
                    if not seen[route.origin] then
                        seen[route.origin]=true
                        local supplier=counts[route.destination]
                        supplier.bakersImporters=(supplier.bakersImporters or 0)+1
                    end
                end
                if channel.domesticProperty and math.max(o.ORIGIN,d.DESTINATION)>=2*channel.bits[#channel.bits]then
                    return nil,'Domestic route counter overflow: '..channel.id
                end
            end end
        end
    end
    if definitions.exportCard then
        for _,state in pairs(counts)do
            local kinds=0
            for _ in pairs(state.goods)do kinds=kinds+1 end
            state.armyGoods=math.min(3,kinds)
            state.goods=nil
        end
    end
    return counts
end

-- Evaluate the actual payout rows. Legacy counters still wrap at 32.
-- The domestic medicine bonus covers the entire 4096-route scan budget.
-- Destination building yields require an intact receiving building even when
-- a Bakers supplied-property observation alone permits the origin's imports.
function R.EvaluateBits(channel,count,recipient,city)
    if not finite(count)or count<0 or count%1~=0 then return nil,'Invalid route count'end
    local amounts={}
    for _,payout in ipairs(channel.payouts)do
        if payout.recipient==recipient and math.floor(count/payout.bit)%2==1
            and(not payout.building or city and(city.buildings or{})[payout.building])then
            amounts[payout.yield]=(amounts[payout.yield]or 0)+payout.amount
        end
    end
    return amounts
end

-- UI displays this one route's nominal transaction (bit1), separately from AI
-- comparisons of complete city totals. Do not label it an aggregate/marginal.
function R.Nominal(definitions,origin,destination,recipient)
    local amounts={}
    for _,channel in ipairs(definitions.channels)do if R.Eligible(channel,origin,destination)then
        local city=recipient=='ORIGIN'and origin or destination
        if recipient=='DESTINATION' and destination.bounties and origin.player~=destination.player and sold(channel,destination) then
            amounts.YIELD_GOLD=(amounts.YIELD_GOLD or 0)+3
        end
        for yield,amount in pairs(R.EvaluateBits(channel,1,recipient,city))do amounts[yield]=(amounts[yield]or 0)+amount end
    end end
    return amounts
end

function R.Economy(counts,cities,definitions,player)
    local streams={}
    for key,state in pairs(counts)do if state.player==player then
        for _,channel in ipairs(definitions.channels)do
            local values=state.channels[channel.id]
            for _,recipient in ipairs({'ORIGIN','DESTINATION'})do
                local amounts,error=R.EvaluateBits(channel,values[recipient],recipient,cities[key])
                if not amounts then return nil,error end
                -- Keep export Gold in its original goods channel so the
                -- forecast stops at that channel's observation boundary.
                if recipient=='DESTINATION' and cities[key].bounties and values.foreign then
                    amounts.YIELD_GOLD=(amounts.YIELD_GOLD or 0)+3*values.foreign
                end
                for yield,amount in pairs(amounts)do if amount~=0 then
                    streams[#streams+1]={id='route:'..key..':'..channel.id..':'..recipient..':'..yield,
                        player=state.player,city=state.city,channel=channel.id,recipient=recipient,yield=yield,amount=amount}
                end end
            end
        end
    end end
    table.sort(streams,function(a,b)return a.id<b.id end)
    return streams
end

-- Coverage ending is not evidence that a trader has stopped contributing.
-- Once ANY possible contributor is uncertain, stop quoting that entire counter
-- group; removing just that route could invent modulo32 recovery. Explicit
-- removedAt events are a different input, reserved for known scenario removals.
function R.Coverage(world,definitions,player,horizon)
    local groups,amenities={},{}
    for _,route in ipairs(world.routes)do
        local through=route.observedThrough or 1
        local removed=route.removedAt
        if not finite(through)or through<0 or removed~=nil and(not finite(removed)or removed<0)then
            return nil,'Invalid route observation/removal window'
        end
        if removed==nil or removed>through then
            for _,channel in ipairs(definitions.channels)do
                for _,recipient in ipairs({'ORIGIN','DESTINATION'})do
                    local key=recipient=='ORIGIN'and route.origin or route.destination
                    local city=world.cities[key]
                    if city and city.player==player then
                        local group=key..':'..channel.id..':'..recipient
                        groups[group]=math.min(groups[group]or horizon,through)
                        for _,payout in ipairs(channel.payouts)do
                            if payout.recipient==recipient and payout.yield=='AMENITY'then
                                amenities[key]=math.min(amenities[key]or horizon,through)
                            end
                        end
                    end
                end
            end
        end
    end
    return groups,amenities
end

-- Native city happiness already includes the RECEIVED counter properties,
-- which can lag a newly observed route change until the network operation is
-- acknowledged. Use those paid counters as the quote baseline, not a fresh
-- eligibility recomputation. Otherwise a pending refresh is charged twice.
function R.PaidAmenities(cities,definitions,player)
    local baseline={}
    for key,city in pairs(cities)do if city.player==player then
        local total=0
        for _,channel in ipairs(definitions.channels)do
            for _,recipient in ipairs({'ORIGIN','DESTINATION'})do
                local property=recipient=='ORIGIN'and channel.importProperty or channel.exportProperty
                local count=(city.counts or{})[property]
                local amounts,error=R.EvaluateBits(channel,count,recipient,city)
                if not amounts then return nil,error end
                total=total+(amounts.AMENITY or 0)
            end
        end
        baseline[key]=total
    end end
    return baseline
end

-- The native source property requires counts of adjacent owned improvements,
-- independently for each material class. It does not require a worked citizen,
-- a registered material-input host or one of our preferred Builder job types.
-- Facts supplies distinct physical plots/tags and explicit improvement ETAs.
-- Select the kth ready plot for the actual SQL count, then AND all predicates.
function R.SupplyReady(channel,suppliers)
    local ready=0
    for _,requirement in ipairs(channel.requirements)do
        local times,seen={},{}
        for _,supplier in ipairs(suppliers)do
            if supplier.tags[requirement.tag]and not seen[supplier.plot]and finite(supplier.ready)and supplier.ready>=0 then
                times[#times+1]=supplier.ready;seen[supplier.plot]=true
            end
        end
        table.sort(times)
        if #times<requirement.count then return math.huge end
        ready=math.max(ready,times[requirement.count])
    end
    return ready
end

-- Native38f720: speed-adjust the base duration and current global-era change
-- separately, flooring each, then impose at least one turn after operation
-- start. This is current-policy earliest eligibility, not actual route expiry:
-- CheckComplete66bf70 also waits for the trader's return to its origin.
function R.MinimumEnd(start,base,multiplier,eraChange)
    local values={start,base,multiplier,eraChange}
    for i=1,4 do
        local v=values[i]
        if not finite(v)or v%1~=0 then return nil,'Native route duration input unavailable'end
    end
    if start<0 or base<0 or multiplier<=0 then return nil,'Invalid native route duration input'end
    return start+math.max(1,math.floor(base*multiplier/100)+math.floor(eraChange*multiplier/100))
end

-- Plain-record route counterfactual over explicitly observed valuation windows.
-- Callers supply future producer/supply/Quarter changes from the central plan.
-- The kernel neither constructs a route nor assumes renewal. Unknown remaining
-- lifetime supports the current observation only (one turn), not fifty turns
-- of invented trade. Segments merge across irrelevant events, preserving equal
-- before/after pricing and avoiding extra native quote work.
function R.Forecast(world,definitions,player,horizon)
    if not finite(horizon)or horizon<=0 then return nil,'Finite route horizon required'end
    if type(world.cities)~='table'or type(world.routes)~='table'then return nil,'Route observations unavailable'end
    if #world.routes>(world.maxRoutes or 4096)then return nil,'Route forecast budget exceeded'end
    local coverage,error=R.Coverage(world,definitions,player,horizon)
    if not coverage then return nil,error end
    local cities,events,times={}, {},{[0]=true,[horizon]=true}
    for key,source in pairs(world.cities)do
        -- Hold the observed seller policy fixed over the same valuation
        -- window as the other live facts. Never predict a policy switch.
        local city={player=source.player,city=source.city,bounties=source.bounties}
        for _,field in ipairs({'quarters','buildings','properties'})do
            city[field]={};for k,v in pairs(source[field]or{})do city[field][k]=v end
        end
        cities[key]=city
    end
    for _,change in ipairs(world.changes or{})do
        if not finite(change.ready)or change.ready<0 or not cities[change.city]
            or(change.field~='quarters'and change.field~='buildings'and change.field~='properties')then
            return nil,'Invalid route counterfactual event'
        end
        if change.ready<horizon then
            local bucket=events[change.ready]or{};events[change.ready]=bucket;times[change.ready]=true
            local key=change.city..':'..change.field..':'..change.key
            if bucket[key]and bucket[key].value~=change.value then return nil,'Conflicting route counterfactual events'end
            bucket[key]=change
        end
    end
    for _,route in ipairs(world.routes)do
        local through=route.observedThrough or 1
        if not finite(through)or through<0 then return nil,'Invalid route observation window'end
        if through<horizon then times[through]=true end
        if route.removedAt and route.removedAt<horizon then times[route.removedAt]=true end
    end
    local ordered={};for t in pairs(times)do ordered[#ordered+1]=t end;table.sort(ordered)
    if #ordered>(world.maxEvents or 128)then return nil,'Route event budget exceeded'end
    local result,last={},{}
    for i=1,#ordered-1 do
        local ready,finish=ordered[i],ordered[i+1]
        for _,change in pairs(events[ready]or{})do cities[change.city][change.field][change.key]=change.value end
        local active={}
        for _,route in ipairs(world.routes)do
            if not route.removedAt or route.removedAt>ready then active[#active+1]=route end
        end
        local counts,error=R.Accumulate(active,cities,definitions);if not counts then return nil,error end
        local streams,message=R.Economy(counts,cities,definitions,player);if not streams then return nil,message end
        for _,stream in ipairs(streams)do
            local group=R.CityKey(stream.player,stream.city)..':'..stream.channel..':'..stream.recipient
            if ready<(coverage[group]or horizon)then
            local previous=last[stream.id]
            if previous and previous.finish==ready and previous.amount==stream.amount then previous.finish=finish
            else
                local baseId=stream.id;stream.id=baseId..'@'..ready
                stream.ready=ready;stream.finish=finish
                result[#result+1]=stream;last[baseId]=stream
            end
            end
        end
    end
    table.sort(result,function(a,b)return a.id<b.id end)
    return result
end
