-- Experimental stock-only decision adapters. A normal city review supplies
-- owned deposits, planned Quarter footprints and actual buildings. Native
-- strategy callbacks read short-lived demand and city modifiers add at most
-- one private adjacency unit to an identified customer footprint.
servicePolicy={}
local partners,investments,roleItems={}, {}, {}
local builder='UNIT_BUILDER'
roleItems[builder]=true
for row in GameInfo.CSC_AI_LightInvestments() do
    local q=GameInfo.Districts['DISTRICT_CSC_'..row.QuarterKey..'_QUARTER']
    local b=GameInfo.Buildings[row.BuildingType]
    local host=GameInfo.Districts[row.DistrictType]
    if q and host and b then
        local list=investments[q.Index] or {}
        list[#list+1]={building=b,host=host.Index,stage=row.Stage,role=row.Role}
        investments[q.Index]=list
        roleItems[b.BuildingType]=true
    end
end
for edge in GameInfo.District_Adjacencies() do
    if edge.YieldChangeId:sub(1,16)=='CSC_AI_CUSTOMER_' then
        local rule=GameInfo.Adjacency_YieldChanges[edge.YieldChangeId]
        local q=rule and GameInfo.Districts[rule.AdjacentDistrict]
        local host=GameInfo.Districts[edge.DistrictType]
        if q and host then
            partners[q.Index]=partners[q.Index] or {}
            partners[q.Index][host.Index]=host
        end
    end
end
local function listen(item)
    local key='CSC_AI_WANT_'..item
    local observed={}
    GameEvents[key].Add(function(pid)
        if not servicePolicy.isSinglePlayer or not servicePolicy.isSinglePlayer() then return false end
        local player=Players[pid]
        if not player or player:IsHuman() or Game:GetProperty('CSC_AI_OriginalHuman_'..pid)~=0 then return false end
        local wanted=(player:GetProperty(key) or -1)>=Game.GetCurrentGameTurn()
        if wanted and observed[pid]~=Game.GetCurrentGameTurn() then
            -- The stock AI requested this condition. Selection is recorded
            -- separately in AI_CityBuild and physical building observations.
            observed[pid]=Game.GetCurrentGameTurn()
            print('CSC_LIGHT_STRATEGY_QUERY',Game.GetCurrentGameTurn(),pid,item)
        elseif observed[pid]==nil then
            observed[pid]=-1
            print('CSC_LIGHT_STRATEGY_REGISTERED',Game.GetCurrentGameTurn(),pid,item)
        end
        return wanted
    end)
end
for item in pairs(roleItems) do listen(item) end

local function request(player,city,turn,item)
    -- Strategies apply to a whole player. Let a request lapse after a normal
    -- review interval; another ready chain may independently renew it.
    local key='CSC_AI_WANT_'..item
    local previous=player:GetProperty(key) or -1
    if previous<turn then
        print('CSC_LIGHT_INVESTMENT',turn,player:GetID(),city:GetID(),item)
    end
    if previous~=turn+11 then player:SetProperty(key,turn+11) end
end
function servicePolicy.partnerValue(candidate,profile,g,pid,city,snapshot)
    local mapped=partners[profile.district.Index] or {}
    local credit=0
    for _,d in ipairs(g.districts) do
        if mapped[d] and not profile.customers[d] then credit=4;break end
    end
    -- The older geographic screen includes unowned water and inland lakes.
    -- Distinguish a legal, owned Harbor footprint from longer-term potential.
    -- Keep existing customers worth more than either coastal possibility.
    if profile.coastal and g.clearCoast then
        for i=0,5 do
            local water=Map.GetAdjacentPlot(candidate.plot:GetX(),candidate.plot:GetY(),i)
            if water and water:GetOwner()==pid and water:IsWater() and water:GetDistrictType()<0
                and water:GetFeatureType()<0 and not visibleResource(Players[pid],water:GetResourceType(),snapshot.visibleResources) then
                local owner=Cities.GetPlotPurchaseCity(water)
                if owner and owner:GetID()==city:GetID() then
                    for ix in pairs(profile.customers) do
                        if flag(GameInfo.Districts[ix].Coast) and water:CanHaveDistrict(ix,pid,city:GetID()) then
                            return credit+4
                        end
                    end
                end
            end
        end
    end
    return credit
end
local function hasLocalWorker(player,site)
    local builderIndex=GameInfo.Units[builder].Index
    for _,unit in player:GetUnits():Members() do
        if unit:GetType()==builderIndex and unit:GetBuildCharges()>0
            and Map.GetPlotDistance(site:GetX(),site:GetY(),unit:GetX(),unit:GetY())<=6 then return true end
    end
    return false
end
local validHosts={}
for row in GameInfo.CSC_AI_LightSupply() do
    local res=GameInfo.Resources[row.ResourceType]
    local imp=GameInfo.Improvements[row.ImprovementType]
    local q=GameInfo.Districts['DISTRICT_CSC_'..row.QuarterKey..'_QUARTER']
    if q and res and imp then
        local hosts=validHosts[q.Index] or {}
        hosts[res.Index]=hosts[res.Index] or {}
        hosts[res.Index][imp.Index]=true
        validHosts[q.Index]=hosts
    end
end
local function inspectRing(site,profile,pid,snapshot,needsJobs)
    local ring={base=0,spec=0,baseWorking=0,specWorking=0,baseJob=false,specJob=false,hosts={},open={}}
    for i=0,5 do
        local p=Map.GetAdjacentPlot(site:GetX(),site:GetY(),i)
        if p and PlayersVisibility[pid]:IsRevealed(p:GetX(),p:GetY()) then
            local resource=p:GetResourceType()
            local visible=visibleResource(Players[pid],resource,snapshot.visibleResources)
            local owner=p:GetOwner()
            if p:GetDistrictType()>=0 and owner==pid then
                ring.hosts[#ring.hosts+1]=p
            elseif p:GetDistrictType()<0 and visible and owner==pid then
                local imp=p:GetImprovementType()
                local hosts=validHosts[profile.district.Index] or {}
                local allowed=hosts[resource] or {}
                local working=allowed[imp] and not p:IsImprovementPillaged()
                local actionable=allowed[imp] and p:IsImprovementPillaged()
                if needsJobs and not working and not actionable and imp<0 then
                    for ix in pairs(allowed) do
                        local def=GameInfo.Improvements[ix]
                        local tech=def.PrereqTech and GameInfo.Technologies[def.PrereqTech]
                        local civic=def.PrereqCivic and GameInfo.Civics[def.PrereqCivic]
                        if (not tech or Players[pid]:GetTechs():HasTech(tech.Index))
                            and (not civic or Players[pid]:GetCulture():HasCivic(civic.Index))
                            and ImprovementBuilder.CanHaveImprovement(p,ix,pid) then actionable=true;break end
                    end
                end
                for _,class in ipairs({'base','spec'}) do
                    local catalogue=class=='base' and profile.resources or profile.specialty
                    if catalogue[resource] then
                        ring[class]=ring[class]+1
                        ring[class..'Plot']=p
                        ring[class..'Job']=ring[class..'Job'] or actionable
                        if working then ring[class..'Working']=ring[class..'Working']+1 end
                    end
                end
            elseif p:GetDistrictType()<0 and not visible and (owner<0 or owner==pid) then
                ring.open[p:GetIndex()]=true
            end
        end
    end
    return ring
end
local replacements={}
for r in GameInfo.DistrictReplaces() do
    local d,parent=GameInfo.Districts[r.CivUniqueDistrictType],GameInfo.Districts[r.ReplacesDistrictType]
    if d and parent then replacements[d.Index]=parent.Index end
end
local function buildingOpportunities(city,player,turn,ix,ring,site,snapshot)
    local buildings=city:GetBuildings()
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.CanProduceItem then return end
    -- CanProduce exists on the gameplay queue but throws "Not Implemented".
    -- Read it through the same stock UI bridge as CSC's advanced planner.
    local available={}
    local workerNeed=false
    local readyStage={}
    -- Alternative Mills share a stage; one functioning or available Mill
    -- enables the partner request. Check all producers before all customers.
    for _,r in ipairs(investments[ix] or {}) do
        if r.role=='producer' then
            available[r.building.Index]=canCityProduce(ui,snapshot,player:GetID(),city:GetID(),r.building.Hash)
            if buildings:HasBuilding(r.building.Index) or available[r.building.Index] then readyStage[r.stage]=true end
        end
    end
    for _,r in ipairs(investments[ix] or {}) do
        local supplied=ring.base>0 and (r.stage<4 or ring.spec>0)
        local working=ring.baseWorking>0 and (r.stage<4 or ring.specWorking>0)
        if supplied then
            if r.role=='producer' then
                local exists=buildings:HasBuilding(r.building.Index)
                local canBuild=available[r.building.Index]
                if (exists or canBuild) and ((ring.baseWorking==0 and ring.baseJob)
                    or (r.stage==4 and ring.specWorking==0 and ring.specJob)) then workerNeed=true end
                if canBuild and working then request(player,city,turn,r.building.BuildingType) end
            elseif working and readyStage[r.stage] then
                for _,plot in ipairs(ring.hosts) do
                    local host=plot:GetDistrictType()
                    if host==r.host or replacements[host]==r.host then
                        local buyer=Cities.GetPlotPurchaseCity(plot)
                        if buyer and canCityProduce(ui,snapshot,player:GetID(),buyer:GetID(),r.building.Hash) then
                            request(player,buyer,turn,r.building.BuildingType)
                        end
                    end
                end
            end
        end
    end
    if workerNeed and not hasLocalWorker(player,site) then request(player,city,turn,builder) end
end

-- Keep one active customer switch per reviewed city. Reconstruct its identity
-- from the native modifier's stable hash after a save/load or transfer.
local ids={}
for mod in GameInfo.Modifiers() do
    if mod.ModifierId:sub(1,21)=='CSC_AI_CUSTOMER_HINT_' then ids[DB.MakeHash(mod.ModifierId)]=mod.ModifierId end
end
local key='CSC_AI_LIGHT_CUSTOMER_HASH'
local function clearCustomer(city,center)
    local id=ids[center:GetProperty(key)]
    if id then center:SetProperty(id,0) end
    center:SetProperty(key,nil)
end
-- Transfers and policy shutdown clear every adapter. Switching a customer
-- site during an ordinary review touches only that site's adjacency, so a
-- still-valid producer adjustment stays active throughout the native update.
servicePolicy.clear=clearCustomer
local function customerCue(city,pid,host,desired,snapshot)
    local good,bad,fog={}, {},false
    for group,list in ipairs({snapshot.candidates,snapshot.frontier,snapshot.coastalFrontier}) do
        for _,s in ipairs(list) do
            if canSiteHost(s,host.Index,pid,city:GetID()) then
                local g=s.geometry or geometry(s,pid,snapshot.visibleResources)
                s.geometry=g
                local priority=group==1 and desired[s.index]
                if not g.known then fog=true end
                for clue,n in pairs(g.clues) do
                    if priority and n==1 then
                        local old=good[clue]
                        if not old or priority>old.priority or (priority==old.priority and s.index<old.plot) then
                            good[clue]={clue=clue,plot=s.index,priority=priority}
                        end
                    elseif not priority or n>1 then bad[clue]=true end
                end
            end
        end
    end
    local best
    for clue,row in pairs(good) do
        -- An unknown neighbor could repeat any spatial clue except river
        -- access, which is a property of the visible footprint itself.
        if not bad[clue] and (not fog or clue=='RIVER') and
            (not best or row.priority>best.priority or (row.priority==best.priority and clue<best.clue)) then best=row end
    end
    return best
end
function servicePolicy.review(city,center,pid,turn,snapshot,plans)
    local desired={}
    local reserved={}
    for _,plot in pairs(plans) do reserved[plot]=true end
    for ix,profile in pairs(profiles) do
        local d=city:GetDistricts():GetDistrict(profile.district.Index)
        local site=d and Map.GetPlot(d:GetX(),d:GetY()) or (plans[ix] and Map.GetPlotByIndex(plans[ix]))
        if site then
            local ring=inspectRing(site,profile,pid,snapshot,d~=nil)
            if d then buildingOpportunities(city,Players[pid],turn,ix,ring,site,snapshot) end
            if servicePolicy.advanceChain then
                servicePolicy.advanceChain(city,Players[pid],turn,profile,ring,d,snapshot)
            end
            if not d then
                -- Trace the exact exposed deposits before foundation. Stock
                -- CityBuild supplies the separate city/type submission time.
                print('CSC_LIGHT_PLAN_SUPPLY',turn,pid,city:GetID(),profile.district.DistrictType,
                    site:GetIndex(),ring.base==1 and ring.basePlot:GetIndex() or -1,
                    ring.spec==1 and ring.specPlot:GetIndex() or -1)
            end
            if ring.base>0 then
                for index,host in pairs(partners[ix] or {}) do
                    if not city:GetDistricts():HasDistrict(index) then
                        local sites=desired[index] or {}
                        local priority=(d and 4 or 0)+(profile.customers[index] and 2 or 1)
                        for plot in pairs(ring.open) do
                            if not reserved[plot] then sites[plot]=math.max(priority,sites[plot] or 0) end
                        end
                        desired[index]=sites
                    end
                end
            end
        end
    end
    local best
    local mapped,eligible,previewHosts,previewClues=0,0,0,0
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    for index,sites in pairs(desired) do
        local host=GameInfo.Districts[index]
        if next(sites) then mapped=mapped+1 end
        local available=next(sites) and ui and ui.CanProduceItem and canCityProduce(ui,snapshot,pid,city:GetID(),host.Hash)
        local preview=not available and next(sites) and servicePolicy.earlyCustomer
            and servicePolicy.earlyCustomer(city,pid,host,snapshot)
        if available or preview then
            if available then eligible=eligible+1 end
            -- Preview attaches only a spatial clue. Standing district demand
            -- belongs to a city that can actually start the district.
            snapshot.customerSiteOnly=preview
            local row=customerCue(city,pid,host,sites,snapshot)
            snapshot.customerSiteOnly=nil
            if preview then
                previewHosts=previewHosts+1
                if row then previewClues=previewClues+1 end
            end
            if row then row.siteOnly=preview==true end
            if row and (not best or (best.siteOnly and not row.siteOnly) or
                (best.siteOnly==row.siteOnly and (row.priority>best.priority or
                (row.priority==best.priority and host.DistrictType<best.host)))) then
                best=row;best.host=host.DistrictType
            end
        end
    end
    if servicePolicy.observeSlotCustomers then
        servicePolicy.observeSlotCustomers(city,pid,turn,snapshot,mapped,eligible,previewHosts,previewClues)
    end
    if mapped>0 then print('CSC_LIGHT_CUSTOMER_REVIEW',turn,pid,city:GetID(),mapped,eligible,best and best.host or '-') end
    local appliedClue=best and best.clue
    if best and servicePolicy.customerStrength then
        local amount=servicePolicy.customerStrength(best,city,pid,snapshot)
        if amount==0 then appliedClue=nil
        elseif amount>1 then appliedClue=best.clue..'_PLUS_'..amount end
    end
    local id=appliedClue and 'CSC_AI_CUSTOMER_HINT_'..best.host..'__'..appliedClue
    local hash=id and DB.MakeHash(id)
    if center:GetProperty(key)~=hash then
        -- The short verification replay samples Civ's own plot yield on either
        -- side of a new early clue. Ordinary games leave this reader absent.
        local verify=best and best.siteOnly and id and servicePolicy.previewReadback
        local before=verify and verify(pid,city,best,snapshot)
        clearCustomer(city,center)
        if id then
            if not city:GetProperty(id..'_BOUND') then city:AttachModifierByID(id);city:SetProperty(id..'_BOUND',1) end
            center:SetProperty(id,1);center:SetProperty(key,hash)
            center:SetProperty('CSC_AI_LOCAL_CUE_OWNER',pid)
        end
        if verify then
            local after=verify(pid,city,best,snapshot)
            print('CSC_LITE_EARLY_YIELD',turn,pid,city:GetID(),city:GetName(),city:GetPopulation(),
                best.host,best.plot,before.target or '-',after.target or '-',before.alternative or '-',
                before.comparison or '-',after.comparison or '-')
        end
    end
    if appliedClue then print('CSC_LIGHT_CUSTOMER',turn,pid,city:GetID(),best.host,best.plot,appliedClue,best.priority) end
    -- A supplied, already-founded Quarter has priority >= 5. Only then
    -- may AI Lite also express empire demand for the selected customer.
    if best and best.siteOnly and appliedClue then
        print('CSC_LITE_EARLY_CUSTOMER',turn,pid,city:GetID(),best.host,best.plot,appliedClue)
    end
    if best and not best.siteOnly and best.priority>=5 and servicePolicy.wantDistrict then
        servicePolicy.wantDistrict(Players[pid],city,turn,best.host)
    end
end
