-- Controller-only map survey. The caller prepends AI Lite's ordinary map
-- reader and chooses the recorded cities and dates. Compare plot legality,
-- supply, real adjacency and private incentives before the native district bid.
pairPolicy={guardFrontier=true,vocabulary=true}
servicePolicy={}
local function soleMaterial(p,pid,cache)
    local resource=p:GetResourceType()
    if p:GetOwner()~=pid or not visibleResource(Players[pid],resource,cache) then return false end
    for dir=0,5 do
        local q=Map.GetAdjacentPlot(p:GetX(),p:GetY(),dir)
        local profile=q and profiles[q:GetDistrictType()]
        if profile and q:GetOwner()==pid and (profile.resources[resource] or profile.specialty[resource]) then
            local base,spec=0,0
            for i=0,5 do
                local n=Map.GetAdjacentPlot(q:GetX(),q:GetY(),i)
                if n and n:GetOwner()==pid and n:GetDistrictType()<0
                        and PlayersVisibility[pid]:IsRevealed(n:GetX(),n:GetY())
                        and visibleResource(Players[pid],n:GetResourceType(),cache) then
                    if profile.resources[n:GetResourceType()] then base=base+1 end
                    if profile.specialty[n:GetResourceType()] then spec=spec+1 end
                end
            end
            if (profile.resources[resource] and base==1) or
                    (profile.specialty[resource] and base>0 and spec==1) then return true end
        end
    end
    return false
end

-- Same historical game as the Campus survey. Tenochtitlan used its sole
-- working Maize for Meenakshi Temple. Ask Civ which other plots were legal
-- before the Wonder contract. This only reads the replay and its plot yields.
local function surveyTempleSites()
    local pid=3
    local wonder=GameInfo.Buildings.BUILDING_MEENAKSHI_TEMPLE
    local turn=Game.GetCurrentGameTurn()
    for _,city in Players[pid]:GetCities():Members() do
        if city:GetName()=='LOC_CITY_NAME_TENOCHTITLAN' then
            local snap=citySites(city,pid)
            local alternatives=0
            local targetLegal=false
            for _,site in ipairs(snap.candidates) do
                local plot=site.plot
                if plot:CanHaveWonder(wonder.Index,pid,city:GetID()) then
                    local last=soleMaterial(plot,pid,snap.visibleResources)
                    if site.index==1680 then targetLegal=true end
                    if not last then alternatives=alternatives+1 end
                    print('CSC_TEMPLE_SITE',turn,site.index,tostring(last),
                        plot:GetResourceType(),plot:GetImprovementType(),
                        plot:GetYield(GameInfo.Yields.YIELD_FOOD.Index),
                        plot:GetYield(GameInfo.Yields.YIELD_PRODUCTION.Index))
                end
            end
            print('CSC_TEMPLE_CITY',turn,city:GetID(),tostring(targetLegal),alternatives)
        end
    end
end
local function surveySupplyDistrict(district,cases,marker,nativeYield,recordFootprints)
    local a=GameInfo.Districts[district]
    local ordinary=GameInfo.Yields[nativeYield or 'YIELD_SCIENCE'].Index
    local food=GameInfo.Yields.YIELD_FOOD.Index
    local production=GameInfo.Yields.YIELD_PRODUCTION.Index
    local gold=GameInfo.Yields.YIELD_GOLD.Index
    local dose=GameInfo.Yields.YIELD_CSC_AI_CUSTOMER_DOSE
    local weighted=GameInfo.Yields.YIELD_CSC_AI_CUSTOMER_SITE
    local supplierPenalty=GameInfo.Yields.YIELD_CSC_AI_STAVANGER_SUPPLIER
        or GameInfo.Yields.YIELD_CSC_AI_OPERATING_SUPPLIER
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    for _,case in ipairs(cases) do
        local pid,name,target=case[1],case[2],case[3]
        for _,city in Players[pid]:GetCities():Members() do
            if city:GetName()==name then
                local snap=citySites(city,pid)
                local tile=Map.GetPlotByIndex(target)
                -- A sole Aqueduct footprint can still be a sound investment in
                -- a city short of housing. Record that competing need alongside
                -- the supply loss before considering any city-wide deduction.
                local center=Map.GetPlot(city:GetX(),city:GetY())
                local growth=city:GetGrowth()
                print(marker..'_HOUSING',Game.GetCurrentGameTurn(),name,city:GetPopulation(),
                    growth and growth.GetHousing and growth:GetHousing() or '-',
                    growth and growth.GetHousingFromWater and growth:GetHousingFromWater() or '-',
                    tostring(center:IsFreshWater()))
                print(marker..'_CITY',Game.GetCurrentGameTurn(),pid,city:GetID(),name,target,
                    tostring(ui and ui.CanProduceItem and ui.CanProduceItem(pid,city:GetID(),a.Hash)),
                    tile:GetOwner(),tile:GetDistrictType(),tile:GetResourceType())
                for group,sites in ipairs({snap.candidates,snap.frontier,snap.coastalFrontier}) do
                    for _,s in ipairs(sites) do
                        if s.plot:CanHaveDistrict(a.Index,pid,city:GetID()) then
                            local g=geometry(s,pid,snap.visibleResources)
                            local clues={}
                            for k,n in pairs(g.clues) do clues[#clues+1]=k..'='..n end
                            table.sort(clues)
                            local adjacency,private='-','-'
                            if s.plot.GetAdjacencyYield then
                                adjacency=s.plot:GetAdjacencyYield(pid,city:GetID(),a.Index,ordinary)
                                private=s.plot:GetAdjacencyYield(pid,city:GetID(),a.Index,GameInfo.Yields.YIELD_CSC_AI_PLACEMENT.Index)
                            end
                            print(marker..'_SITE',Game.GetCurrentGameTurn(),name,s.index,group,
                                tostring(soleMaterial(s.plot,pid,snap.visibleResources)),tostring(g.known),
                                table.concat(clues,','),adjacency,private)
                            if dose and s.plot.GetAdjacencyYield and marker=='CSC_DUMBARTON_HOLY_SITE' then
                                print(marker..'_DOSE',Game.GetCurrentGameTurn(),s.index,
                                    s.plot:GetAdjacencyYield(pid,city:GetID(),a.Index,dose.Index))
                            end
                            if weighted and s.plot.GetAdjacencyYield
                                    and (marker=='CSC_TEOTIHUACAN_INDUSTRY' or marker=='CSC_MEROE_CROSS_CITY_HUB'
                                         or marker=='CSC_SUPPLY_REPLAY') then
                                print(marker..'_WEIGHTED',Game.GetCurrentGameTurn(),s.index,
                                    s.plot:GetAdjacencyYield(pid,city:GetID(),a.Index,weighted.Index))
                            end
                            -- The operating guard has its own native yield price.
                            -- The ordinary private preview above cannot show
                            -- the size or footprint of this deduction.
                            if supplierPenalty and s.plot.GetAdjacencyYield
                                    and (marker=='CSC_STAVANGER_CAMPUS' or marker=='CSC_XOCHICALCO_HUB') then
                                print(marker..'_WEIGHTED',Game.GetCurrentGameTurn(),s.index,
                                    s.plot:GetAdjacencyYield(pid,city:GetID(),a.Index,supplierPenalty.Index))
                            end
                            if recordFootprints then
                                -- These are the current tile's yields and workers,
                                -- separate from the district adjacency above. The
                                -- consumed feature or improvement can outweigh a
                                -- better adjacency in the native site comparison.
                                local p=s.plot
                                print(marker..'_FOOTPRINT',Game.GetCurrentGameTurn(),s.index,p:GetOwner(),
                                    p:GetTerrainType(),p:GetFeatureType(),p:GetResourceType(),p:GetImprovementType(),
                                    tostring(p:IsImprovementPillaged()),p:GetWorkerCount(),
                                    p:GetYield(food),p:GetYield(production),p:GetYield(gold))
                            end
                        end
                    end
                end
            end
        end
    end
    print(marker..'_DONE',Game.GetCurrentGameTurn())
end
