-- Read-only UI observer for the saved two-building comparison. Sample
-- both roles in a city with a published cue, including a zero forecast
-- on the other building. Continue following that city after its cue clears
-- so a completed building or an interrupted chain remains visible.
local types,seen,followed={},{},{}
local quarters,tradeHosts={},{}
for row in GameInfo.CSC_AI_LightInvestments() do
    if row.Role=='producer' then
        quarters[GameInfo.Districts[row.DistrictType].Index]=true
    elseif CSC_OBSERVE_PAIRED_BUILDINGS and row.Stage<=3 then
        tradeHosts[GameInfo.Districts[row.DistrictType].Index]=true
    end
    local name=row.BuildingType
    -- In matched Stage 3 tests, a buyer without a local rule still has a
    -- native preview and can still be selected. Observe it in both arms.
    if not seen[name] and (GameInfo.Modifiers['CSC_AI_READY_'..name]
            or CSC_OBSERVE_PAIRED_BUILDINGS and row.Stage<=3) then
        seen[name]=true
        types[#types+1]=assert(GameInfo.Buildings[name])
    end
end
-- Some buyers have a prerequisite outside the transaction catalogue.
-- Sample the same steps in the dormant and active arms of this replay.
if CSC_OBSERVE_CUSTOMER_STEPS then
    for row in GameInfo.CSC_AI_RH_CustomerSteps() do
        if not seen[row.Step] then
            seen[row.Step]=true
            types[#types+1]=assert(GameInfo.Buildings[row.Step])
        end
    end
end
table.sort(types,function(a,b)return a.Index<b.Index end)
local itemName={}
for _,kind in ipairs({'Building','Unit','District','Project'}) do
    for row in GameInfo[kind..'s']() do itemName[row.Hash]=row[kind..'Type'] end
end
local canProduce=assert(ExposedMembers.CSC_Adjacency.CanProduceItem)
-- The producer and adjacent customer can belong to different cities. Keep
-- observing both cities after a building finishes or a supplier disappears.
local function followTradeCities(player,cities)
    for _,source in player:GetCities():Members() do
        for kind in pairs(quarters) do
            local quarter=source:GetDistricts():GetDistrict(kind)
            if quarter then
                cities[source:GetID()]=true
                for dir=0,5 do
                    local site=Map.GetAdjacentPlot(quarter:GetX(),quarter:GetY(),dir)
                    if site and site:GetOwner()==player:GetID() and tradeHosts[site:GetDistrictType()] then
                        local buyer=Cities.GetPlotPurchaseCity(site)
                        if buyer and buyer:GetOwner()==player:GetID() then cities[buyer:GetID()]=true end
                    end
                end
            end
        end
    end
end
local function inspect()
    local turn=Game.GetCurrentGameTurn()
    for _,p in ipairs(PlayerManager.GetAliveMajors()) do
        local pid=p:GetID()
        followed[pid]=followed[pid] or {}
        if CSC_OBSERVE_PAIRED_BUILDINGS then followTradeCities(p,followed[pid]) end
        for _,city in p:GetCities():Members() do
            local cid=city:GetID()
            local center=Map.GetPlot(city:GetX(),city:GetY())
            local primary=center:GetProperty('CSC_AI_LITE_READY_BUILDING')
            local secondary=center:GetProperty('CSC_AI_LITE_SECOND_READY_BUILDING')
            if primary or secondary then followed[pid][cid]=true end
            -- A city with neither partner building has no local closer in
            -- the control. Include it in both arms before a cue appears.
            if CSC_OBSERVE_EMPTY_PAIRS and not followed[pid][cid] then
                for kind in pairs(quarters) do
                    if city:GetDistricts():GetDistrict(kind) then followed[pid][cid]=true;break end
                end
            end
            if followed[pid][cid] then
                local buildings=city:GetBuildings()
                -- In the unfinished-Quarter experiment the future seller
                -- cannot be nominated yet. Read actual district progress
                -- and the city queue beside its preview on each turn.
                if CSC_OBSERVE_FOUNDATIONS then
                    local queue=city:GetBuildQueue()
                    local current=queue:GetCurrentProductionTypeHash()
                    for ix in pairs(quarters) do
                        local district=city:GetDistricts():GetDistrict(ix)
                        if district then
                            local plot=Map.GetPlot(district:GetX(),district:GetY())
                            local yield=GameInfo.Yields.YIELD_CSC_AI_PLACEMENT
                            print('CSC_SELLER_FOUNDATION',turn,pid,cid,city:GetName(),plot:GetIndex(),
                                GameInfo.Districts[ix].DistrictType,tostring(district:IsComplete()),
                                queue:GetDistrictProgress(ix),queue:GetDistrictCost(ix),itemName[current] or tostring(current),
                                tostring(plot:GetAdjacencyYield(pid,cid,ix,yield.Index)),district:GetID())
                        end
                    end
                end
                -- The production panel reads up to three legal options from
                -- the city AI cache. This read leaves the current order in
                -- place. Each entry has its own native recommendation score.
                local tips=city:GetCityAI():GetBuildRecommendations() or {}
                print('CSC_BUILD_TIPS',turn,pid,cid,#tips)
                for rank,tip in ipairs(tips) do
                    print('CSC_BUILD_TIP',turn,pid,cid,rank,itemName[tip.BuildItemHash] or tip.BuildItemHash,tip.BuildItemScore)
                end
                for _,b in ipairs(types) do
                    local value=city:GetBuildingPotentialYield(b.Hash,'YIELD_CSC_AI_PLACEMENT')
                    local built=buildings:HasBuilding(b.Index)
                    -- Separate a damaged building from an empty slot without
                    -- changing the shared production sample's field order.
                    if CSC_OBSERVE_REPAIRS and built and buildings:IsPillaged(b.Index) then
                        -- PlotInfo can read damage but lacks Gameplay's
                        -- GetBuildingLocation on XP2. Keep the exact city
                        -- and building with -1 for an unavailable plot.
                        local plot=-1
                        if type(buildings.GetBuildingLocation)=='function' then
                            plot=buildings:GetBuildingLocation(b.Index) or -1
                        end
                        print('CSC_DAMAGED_BUILDING',turn,pid,cid,city:GetName(),b.BuildingType,
                            plot)
                    end
                    print('CSC_BUILDING_COMPETITION',turn,pid,cid,city:GetName(),b.BuildingType,
                        primary or '-',secondary or '-',tostring(canProduce(pid,cid,b.Hash)),
                        tostring(value),tostring(built and not buildings:IsPillaged(b.Index)))
                end
            end
        end
    end
    print('CSC_BUILDING_COMPETITION_SAMPLE',turn)
end
local function checked()
    local ok,reason=pcall(inspect)
    if not ok then print('CSC_BUILDING_COMPETITION_FAULT',Game.GetCurrentGameTurn(),tostring(reason)) end
end
checked()
Events.TurnBegin.Add(checked)
print('CSC_BUILDING_COMPETITION_READY')
