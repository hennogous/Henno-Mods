-- Candidate-only extension of the native single-cue planner. The same
-- gameplay catalogue drives both directions. A supplied Quarter can leave
-- room for a later customer, and a customer can discover a built Quarter
-- across its purchase-city boundary. All data is local to one city review.

local buyerReplacements={}
if GameInfo.BuildingReplaces then
    for row in GameInfo.BuildingReplaces() do
        local building=GameInfo.Buildings[row.CivUniqueBuildingType]
        if building then
            local variants=buyerReplacements[row.ReplacesBuildingType] or {}
            variants[#variants+1]=building
            buyerReplacements[row.ReplacesBuildingType]=variants
        end
    end
end
local customerHostDefinitions,linkedHosts,linkedHostOrder,seenHosts={},{},{},{}
for quarter,hosts in pairs(serviceBuyers) do
    local choices={}
    for kind,services in pairs(hosts) do
        if next(services) then
            choices[kind]=services
            for _,service in pairs(services) do
                local buyers={{building=service.building,stage=service.stage}}
                for _,replacement in ipairs(buyerReplacements[service.building.BuildingType] or {}) do
                    buyers[#buyers+1]={building=replacement,stage=service.stage}
                end
                service.buyers=buyers
            end
        end
    end
    for replacement,parent in pairs(replacements) do
        if choices[parent] then choices[replacement]=choices[parent] end
    end
    local order={}
    linkedHosts[quarter]=choices
    for kind in pairs(choices) do
        order[#order+1]=kind
        if not seenHosts[kind] then
            seenHosts[kind]=true
            customerHostDefinitions[#customerHostDefinitions+1]=GameInfo.Districts[kind]
        end
    end
    table.sort(order)
    linkedHostOrder[quarter]=order
end
table.sort(customerHostDefinitions,function(a,b)return a.Index<b.Index end)

local function safeFootprint(plot,pid,reserved)
    return plot:GetOwner()==pid and plot:GetResourceType()<0 and plot:GetDistrictType()<0
        and not (reserved and reserved[plot:GetIndex()])
end

local function hasServiceInputs(entries,base,spec,era)
    for _,row in pairs(entries) do
        if base>=row.base and spec>=row.spec and (not row.expiry or era<=row.expiry) then return true end
    end
    return false
end

local function hasWorkingRecipient(candidate,profile,geo,hosts,pid,snapshot,era)
    local relevant=false
    for _,kind in ipairs(geo.districts) do if hosts[kind] then relevant=true;break end end
    if not relevant then return false end
    local ring=inspectRing(candidate.plot,profile,pid,snapshot,false)
    if ring.baseWorking==0 then return false end
    snapshot.operatingCustomerPlots=snapshot.operatingCustomerPlots or {}
    local typeIndex=profile.district.Index
    local buyers=snapshot.operatingCustomerPlots[typeIndex] or {}
    snapshot.operatingCustomerPlots[typeIndex]=buyers
    for _,plot in ipairs(ring.hosts) do
        local known=hosts[plot:GetDistrictType()]
        if known then
            -- Neighboring Quarter candidates can share one customer plot.
            -- Cache its actually working buildings during this review only.
            local index=plot:GetIndex()
            local working=buyers[index]
            if not working then
                working={}
                buyers[index]=working
                for _,row in pairs(known) do
                    if operatingBuyer(plot,row.buyers)>0 then working[#working+1]=row end
                end
            end
            if hasServiceInputs(working,ring.baseWorking,ring.specWorking,era) then return index end
        end
    end
    return false
end

local ordinaryPartnerValue=servicePolicy.partnerValue
function servicePolicy.partnerValue(candidate,profile,geo,pid,city,snapshot)
    local prior=ordinaryPartnerValue(candidate,profile,geo,pid,city,snapshot)
    local hosts=linkedHosts[profile.district.Index]
    if not hosts or not safeFootprint(candidate.plot,pid) then return prior end
    local base,spec=0,0
    for _,deposit in ipairs(geo.materials) do
        if profile.resources[deposit.id] then base=base+1 end
        if profile.specialty[deposit.id] then spec=spec+1 end
    end
    if base==0 then return prior end
    local era=Players[pid]:GetEra()
    local working=hasWorkingRecipient(candidate,profile,geo,hosts,pid,snapshot,era)
    if working then
        snapshot.workingCustomerByQuarter=snapshot.workingCustomerByQuarter or {}
        local choices=snapshot.workingCustomerByQuarter[profile.district.Index] or {}
        choices[candidate.plot:GetIndex()]=working
        snapshot.workingCustomerByQuarter[profile.district.Index]=choices
        prior=prior+24
    end

    -- Check an owned future land site with the native placement rule. This
    -- is a small tie-break in Quarter layout rank. It changes no current
    -- adjacency and places no customer type request before its time.
    if not snapshot.ownedByIndex then
        local owned={}
        for _,site in ipairs(snapshot.candidates) do owned[site.index]=site end
        snapshot.ownedByIndex=owned
    end
    local districts=city:GetDistricts()
    if not snapshot.builtServiceHosts then
        local built={}
        for _,host in ipairs(customerHostDefinitions) do
            if districts:HasDistrict(host.Index) then built[replacements[host.Index] or host.Index]=true end
        end
        snapshot.builtServiceHosts=built
    end
    local x,y=candidate.plot:GetX(),candidate.plot:GetY()
    local cid=city:GetID()
    for direction=0,5 do
        local plot=Map.GetAdjacentPlot(x,y,direction)
        local entry=plot and snapshot.ownedByIndex[plot:GetIndex()]
        if entry and not plot:IsWater() and safeFootprint(plot,pid) then
            for _,kind in ipairs(linkedHostOrder[profile.district.Index]) do
                if servicePolicy.nativeDistrictType(pid,GameInfo.Districts[kind])
                        and not snapshot.builtServiceHosts[replacements[kind] or kind] and hasServiceInputs(hosts[kind],base,spec,era)
                        and canSiteHost(entry,kind,pid,cid) then
                    snapshot.futureCustomerByQuarter=snapshot.futureCustomerByQuarter or {}
                    local suggestions=snapshot.futureCustomerByQuarter[profile.district.Index] or {}
                    suggestions[candidate.plot:GetIndex()]={host=kind,plot=plot:GetIndex()}
                    snapshot.futureCustomerByQuarter[profile.district.Index]=suggestions
                    return prior+4
                end
            end
        end
    end
    return prior
end

function servicePolicy.discoverNeighborCustomerSites(city,pid,snapshot,reserved,ui)
    local cid=city:GetID()
    local districts=city:GetDistricts()
    -- The controlled replay supplies this observation record for one city.
    -- It follows existing reads and never adds a target or writes a game property.
    local trace=snapshot.boundedCustomerTrace
    local available={}
    for _,host in ipairs(customerHostDefinitions) do
        if servicePolicy.nativeDistrictType(pid,host) and not districts:HasDistrict(host.Index)
                and canCityProduce(ui,snapshot,pid,cid,host.Hash) then
            available[host.Index]=true
        end
    end
    if trace then trace.hostAvailable=available[trace.host]==true end
    local desired={}
    if not next(available) or not ui.GetDistrictAdjacency then return desired end

    -- The ordinary review has tried its own Quarters first. Inspect only
    -- safe owned footprints and their six neighbors. Each neighboring
    -- Quarter supplies a cached set of viable customer types in this review.
    local quarters={}
    local era=Players[pid]:GetEra()
    for _,site in ipairs(snapshot.candidates) do
        local plot=site.plot
        if safeFootprint(plot,pid,reserved) then
            for direction=0,5 do
                local q=Map.GetAdjacentPlot(plot:GetX(),plot:GetY(),direction)
                local kind=q and q:GetDistrictType()
                local hosts=linkedHosts[kind]
                if hosts and q:GetOwner()==pid then
                    local index=q:GetIndex()
                    local viable=quarters[index]
                    if not viable then
                        viable={}
                        quarters[index]=viable
                        local seller=Cities.GetPlotPurchaseCity(q)
                        local building=seller and seller:GetID()~=cid and seller:GetDistricts():GetDistrict(kind)
                        if trace and trace.quarter==index then trace.neighborCity=seller and seller:GetID() end
                        if building and building:IsComplete() and not building:IsPillaged()
                                and building:GetX()==q:GetX() and building:GetY()==q:GetY() then
                            local ring=inspectRing(q,profiles[kind],pid,snapshot,false)
                            if trace and trace.quarter==index then
                                trace.base,trace.spec=ring.baseWorking,ring.specWorking
                            end
                            if ring.baseWorking>0 then
                                for host,services in pairs(hosts) do
                                    if available[host] and hasServiceInputs(services,ring.baseWorking,ring.specWorking,era) then
                                        viable[#viable+1]=host
                                    end
                                end
                            end
                        end
                    end
                    for _,host in ipairs(viable) do
                        if canSiteHost(site,host,pid,cid) then
                            local targets=desired[host] or {}
                            targets[site.index]=6
                            desired[host]=targets
                        end
                    end
                end
            end
        end
    end
    if trace then trace.legalLink=desired[trace.host] and desired[trace.host][trace.plot]~=nil end

    -- This runs only for a host with a linked, safe, legal target. Read
    -- ordinary values once, then leave stronger owned sites to stock. The
    -- regular cue search separately rules out spill onto frontier land.
    for host,targets in pairs(desired) do
        local alternatives={}
        local complete=true
        for _,site in ipairs(snapshot.candidates) do
            if canSiteHost(site,host,pid,cid) then
                local read=ordinaryAdjacency({geometry={index=site.index}},ui,pid,cid,host)
                if not read then complete=false;break end
                alternatives[site.index]=read
            end
        end
        if not complete then
            desired[host]=nil
        else
            for index in pairs(targets) do
                for other,value in pairs(alternatives) do
                    if other~=index then
                        local dominates,stronger=noWorse(value,alternatives[index])
                        if dominates and stronger then targets[index]=nil;break end
                    end
                end
            end
        end
    end
    if trace then trace.comparableLink=desired[trace.host] and desired[trace.host][trace.plot]~=nil end
    return desired
end

print('CSC_LITE_BOUNDED_SERVICE_PLACEMENT_READY',#customerHostDefinitions)
