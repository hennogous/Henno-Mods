-- Controller-only study of supplier losses and missed customer placements.
-- Read stock plot previews, cue flags and actual foundations around the
-- native decision. The replay driver chooses the pinned control or adds a
-- separate policy trial. This observer never writes gameplay properties.
local cases={
    {player=5,first=79,last=87,city='LOC_CITY_NAME_DUMBARTON',plot=1362,
        district='DISTRICT_HOLY_SITE',yield='YIELD_FAITH',marker='CSC_DUMBARTON_HOLY_SITE'},
    {first=124,last=145,city='LOC_CITY_NAME_TEOTIHUACAN',plot=1786,
        district='DISTRICT_AQUEDUCT',yield='YIELD_FOOD',marker='CSC_TEOTIHUACAN_AQUEDUCT'},
    {first=165,last=177,city='LOC_CITY_NAME_XOCHICALCO',plot=1929,
        district='DISTRICT_COMMERCIAL_HUB',yield='YIELD_GOLD',marker='CSC_XOCHICALCO_HUB'},
}
if diagnosticStavangerCampus then
    cases={{player=2,first=179,last=189,city='LOC_CITY_NAME_STAVANGER',plot=1461,
        district='DISTRICT_CAMPUS',yield='YIELD_SCIENCE',marker='CSC_STAVANGER_CAMPUS'}}
elseif diagnosticIndustrialZone then
    -- This non-customer district took the last Rice while the adjacent
    -- Entertainment Complex remained intact. Read the original decision.
    cases={{player=3,first=68,last=75,city='LOC_CITY_NAME_TEOTIHUACAN',plot=1786,
        district='DISTRICT_INDUSTRIAL_ZONE',yield='YIELD_PRODUCTION',marker='CSC_TEOTIHUACAN_INDUSTRY'}}
elseif diagnosticOperatingService then
    cases={{player=3,first=125,last=136,city='LOC_CITY_NAME_IXTAPALUCA',plot=1350,
        district='DISTRICT_CSC_TAILORS_QUARTER',yield='YIELD_PRODUCTION',marker='CSC_IXTAPALUCA_TAILORS'}}
elseif diagnosticNeighboringQuarters then
    cases={{player=1,first=96,last=108,city='LOC_CITY_NAME_MEROE',plot=2600,
        district='DISTRICT_COMMERCIAL_HUB',yield='YIELD_GOLD',marker='CSC_MEROE_CROSS_CITY_HUB'}}
elseif diagnosticSeed==31226089 then
    cases={{player=5,first=119,last=133,city='LOC_CITY_NAME_STIRLING',plot=718,
        district='DISTRICT_COMMERCIAL_HUB',yield='YIELD_GOLD',marker='CSC_STIRLING_HUB'}}
end
local guarded={}
for _,case in ipairs(cases) do
    case.prefix='CSC_AI_GUARD_'..case.district..'__'
    for modifier in GameInfo.Modifiers() do
        local id=modifier.ModifierId
        if id:sub(1,#case.prefix)==case.prefix then guarded[DB.MakeHash(id)]=id end
    end
end

local bakers=GameInfo.Districts.DISTRICT_CSC_BAKERS_QUARTER
local bakersProfile=profiles[bakers.Index]
local baseHosts={}
for row in GameInfo.CSC_AI_LightSupply() do
    local resource=GameInfo.Resources[row.ResourceType]
    local improvement=GameInfo.Improvements[row.ImprovementType]
    if resource and improvement and bakersProfile.resources[resource.Index] and row.QuarterKey=='BAKERS' then
        baseHosts[resource.Index]=baseHosts[resource.Index] or {}
        baseHosts[resource.Index][improvement.Index]=true
    end
end

local function surveyNapata(turn)
    for _,city in Players[1]:GetCities():Members() do
        if city:GetName()=='LOC_CITY_NAME_NAPATA' then
            local snap=citySites(city,1)
            for _,site in ipairs(snap.candidates) do
                if canSiteHost(site,bakers.Index,1,city:GetID()) then
                    local known=geometry(site,1,snap.visibleResources)
                    local base,working,hasHost=0,0,false
                    for _,kind in ipairs(known.districts) do
                        if bakersProfile.customers[kind] then hasHost=true end
                    end
                    for _,deposit in ipairs(known.materials) do
                        if bakersProfile.resources[deposit.id] then
                            base=base+1
                            local valid=baseHosts[deposit.id]
                            if valid and valid[deposit.plot:GetImprovementType()] and not deposit.plot:IsImprovementPillaged() then
                                working=working+1
                            end
                        end
                    end
                    print('CSC_NAPATA_BAKERS_SITE',turn,city:GetID(),site.index,base,working,tostring(hasHost),tostring(known.known))
                end
            end
        end
    end
end

-- Dumbarton and Stirling competed for a paired Tailors/Holy Site layout
-- around the same Cotton. Track exact plot ownership and queue eligibility
-- in both cities before the early Quarter bid and after each foundation.
local tailors=GameInfo.Districts.DISTRICT_CSC_TAILORS_QUARTER
local holy=GameInfo.Districts.DISTRICT_HOLY_SITE
local function surveyCottonPair(turn)
    local pid=5
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    local names={LOC_CITY_NAME_DUMBARTON=true,LOC_CITY_NAME_STIRLING=true}
    for _,index in ipairs({1286,1360,1361,1433}) do
        local plot=Map.GetPlotByIndex(index)
        if PlayersVisibility[pid]:IsRevealed(plot:GetX(),plot:GetY()) then
            local owner=Cities.GetPlotPurchaseCity(plot)
            print('CSC_COTTON_PAIR_PLOT',turn,index,plot:GetOwner(),owner and owner:GetName() or '-',
                plot:GetDistrictType(),plot:GetResourceType(),plot:GetImprovementType(),tostring(plot:IsImprovementPillaged()))
        end
    end
    for _,city in Players[pid]:GetCities():Members() do
        local name,cid=city:GetName(),city:GetID()
        if names[name] then
            local snap=citySites(city,pid)
            local capacity=ui and ui.GetDistrictCapacity and ui.GetDistrictCapacity(pid,cid)
            local qReady=ui and ui.CanProduceItem and canCityProduce(ui,snap,pid,cid,tailors.Hash)
            local hReady=ui and ui.CanProduceItem and canCityProduce(ui,snap,pid,cid,holy.Hash)
            print('CSC_COTTON_PAIR_CITY',turn,name,cid,capacity and capacity.used or '-',
                capacity and capacity.allowed or '-',tostring(qReady),tostring(hReady))
            for _,district in ipairs({tailors,holy}) do
                local built=city:GetDistricts():GetDistrict(district.Index)
                if built then
                    print('CSC_COTTON_PAIR_ACTUAL',turn,name,district.DistrictType,
                        Map.GetPlot(built:GetX(),built:GetY()):GetIndex(),tostring(built:IsComplete()))
                end
            end
            for _,list in ipairs({snap.candidates,snap.frontier}) do
                for _,site in ipairs(list) do
                    local qOK=canSiteHost(site,tailors.Index,pid,cid)
                    local hOK=canSiteHost(site,holy.Index,pid,cid)
                    if qOK or hOK then
                        local near={}
                        for direction=0,5 do
                            local plot=Map.GetAdjacentPlot(site.plot:GetX(),site.plot:GetY(),direction)
                            if plot and PlayersVisibility[pid]:IsRevealed(plot:GetX(),plot:GetY()) then
                                near[#near+1]=plot:GetIndex()
                            end
                        end
                        print('CSC_COTTON_PAIR_SITE',turn,name,site.index,site.plot:GetOwner(),
                            tostring(qOK),tostring(hOK),table.concat(near,','))
                    end
                end
            end
        end
    end
end

local lastTurn,stavangerFootprint
function CSC_OBSERVE_SUPPLIER_RESERVATIONS()
    local turn=Game.GetCurrentGameTurn()
    if turn==lastTurn then return end
    lastTurn=turn
    if diagnosticStavangerCampus and turn>=190 then
        -- The stronger guard may defer the original bid. Follow any later
        -- foundation without reopening the full map or effects survey.
        local city=CityManager.GetCity(2,262147)
        if city and city:GetName()=='LOC_CITY_NAME_STAVANGER' then
            local campus=city:GetDistricts():GetDistrict(GameInfo.Districts.DISTRICT_CAMPUS.Index)
            if campus then
                local index=Map.GetPlot(campus:GetX(),campus:GetY()):GetIndex()
                if index~=stavangerFootprint then
                    stavangerFootprint=index
                    print('CSC_STAVANGER_CAMPUS_LATER_FOUNDATION',turn,index,tostring(campus:IsComplete()))
                end
            end
        end
    end
    if diagnosticDumbartonProducer and turn>=100 and turn<=112 then
        local city = CityManager.GetCity(5, 262147)
        if city and city:GetName() == 'LOC_CITY_NAME_DUMBARTON' then
            local workshop = GameInfo.Buildings.BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP
            local temple = GameInfo.Buildings.BUILDING_TEMPLE
            local queue = city:GetBuildQueue()
            local hash = queue:GetCurrentProductionTypeHash()
            local item = hash and GameInfo.Buildings[hash]
            local turns = item and queue:GetTurnsLeft(item.BuildingType) or -1
            local center = Map.GetPlot(city:GetX(), city:GetY())
            print('CSC_DUMBARTON_WORKSHOP_TIMING', turn, item and item.BuildingType or '-', turns,
                city:GetBuildings():HasBuilding(temple.Index), city:GetBuildings():HasBuilding(workshop.Index),
                city:GetBuildingPotentialYield(workshop.Hash, 'YIELD_CSC_AI_PLACEMENT'),
                center:GetProperty('CSC_AI_TRIAL_EARLY_WORKSHOP') or 0,
                center:GetProperty('CSC_AI_READY_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP') or 0)
            local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
            if ui and ui.CanProduceItem then
                print('CSC_DUMBARTON_WORKSHOP_ELIGIBLE',turn,ui.CanProduceItem(5,262147,workshop.Hash))
            end
            -- The strictly local trial has one attachment. A potential-yield
            -- preview can still lag this read of the actual modifier state.
            for _, id in ipairs(GameEffects.GetModifiers()) do
                local definition = GameEffects.GetModifierDefinition(id)
                if definition and definition.Id == 'CSC_AI_TRIAL_EARLY_WORKSHOP' then
                    print('CSC_DUMBARTON_WORKSHOP_EFFECT', turn, GameEffects.GetModifierActive(id))
                    break
                end
            end
        end
    end
    if not diagnosticIndustrialZone and diagnosticSeed~=31226089 and
            ((turn>=44 and turn<=49) or (turn>=61 and turn<=66) or (turn>=79 and turn<=85)) then
        surveyCottonPair(turn)
    end
    if diagnosticSeed~=31226089 and turn>=146 and turn<=151 then surveyNapata(turn) end
    for _,case in ipairs(cases) do
        if turn>=case.first and turn<=case.last then
            local pid=case.player or 3
            local recordFootprints=case.player~=nil or case.marker=='CSC_XOCHICALCO_HUB'
            surveySupplyDistrict(case.district,{{pid,case.city,case.plot}},case.marker,case.yield,recordFootprints)
            if diagnosticStavangerCampus then
                -- Read the tile even after a Campus foundation removes it
                -- from the list of legal alternatives.
                local rice=Map.GetPlotByIndex(case.plot)
                print('CSC_STAVANGER_CAMPUS_RICE',turn,rice:GetOwner(),rice:GetDistrictType(),
                    rice:GetResourceType(),rice:GetImprovementType(),tostring(rice:IsImprovementPillaged()))
                -- The gameplay marker records the request. The effect and
                -- plot preview show when the native modifier takes effect.
                for _,id in ipairs(GameEffects.GetModifiers()) do
                    local definition=GameEffects.GetModifierDefinition(id)
                    if definition and definition.Id=='CSC_AI_TRIAL_STAVANGER_RICE' then
                        print('CSC_STAVANGER_CAMPUS_RICE_EFFECT',turn,GameEffects.GetModifierActive(id))
                        break
                    end
                    if definition and (definition.Id=='CSC_AI_GUARD_DISTRICT_CAMPUS__FEATURE_JUNGLE_AT_2'
                            or definition.Id=='CSC_AI_GUARD_DISTRICT_OBSERVATORY__FEATURE_JUNGLE_AT_2') then
                        print('CSC_STAVANGER_CAMPUS_FAMILY_EFFECT',turn,definition.Id,id,
                            GameEffects.GetModifierOwner(id),GameEffects.GetModifierActive(id))
                    end
                end
            end
            if diagnosticOperatingService and not diagnosticIndustrialZone then
                -- Published rank is a gameplay receipt. These are passive
                -- facts about the alternative's purchase city, the other
                -- city's exact Temple and the specific Sheep deposit.
                local target=Map.GetPlotByIndex(case.plot)
                local owner=Cities.GetPlotPurchaseCity(target)
                local host=Map.GetPlotByIndex(1424)
                local buyer=Cities.GetPlotPurchaseCity(host)
                local buildings=buyer and buyer:GetBuildings()
                local temple=GameInfo.Buildings.BUILDING_TEMPLE.Index
                local sheep=Map.GetPlotByIndex(1276)
                print('CSC_IXTAPALUCA_CUSTOMER_FIRST',turn,target:GetOwner(),owner and owner:GetID() or -1,
                    host:GetOwner(),buyer and buyer:GetID() or -1,host:GetDistrictType(),
                    tostring(buildings and buildings:HasBuilding(temple) and not buildings:IsPillaged(temple)
                        and buildings:GetBuildingLocation(temple)==1424),
                    sheep:GetOwner(),sheep:GetResourceType(),sheep:GetImprovementType(),tostring(sheep:IsImprovementPillaged()))
            end
            for _,city in Players[pid]:GetCities():Members() do
                if city:GetName()==case.city then
                    local center=Map.GetPlot(city:GetX(),city:GetY())
                    local district=city:GetDistricts():GetDistrict(GameInfo.Districts[case.district].Index)
                    if district then
                        local plot=Map.GetPlot(district:GetX(),district:GetY())
                        print(case.marker..'_ACTUAL',turn,plot:GetIndex(),tostring(district:IsComplete()))
                    end
                    if case.player then
                        local prefix='CSC_AI_LITE_SERVICE_SITE_RULE_'
                        local terms={}
                        for i=1,center:GetProperty(prefix..'COUNT') or 0 do
                            terms[#terms+1]=tostring(center:GetProperty(prefix..i))
                        end
                        print(case.marker..'_PATTERN',turn,table.concat(terms,','))
                    end
                    local slots='CSC_AI_LITE_GUARD_SLOT_'
                    local flags={}
                    for i=1,center:GetProperty(slots..'COUNT') or 0 do
                        local id=guarded[center:GetProperty(slots..i)]
                        if id and id:sub(1,#case.prefix)==case.prefix and center:GetProperty(id)==1 then
                            flags[#flags+1]=id
                        end
                    end
                    table.sort(flags)
                    print(case.marker..'_GUARD',turn,#flags,table.concat(flags,','))
                end
            end
        end
    end
end
Events.TurnBegin.Add(CSC_OBSERVE_SUPPLIER_RESERVATIONS)
print('CSC_SUPPLIER_RESERVATIONS_READY')
