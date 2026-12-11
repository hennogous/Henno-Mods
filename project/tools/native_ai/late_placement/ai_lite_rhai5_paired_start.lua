-- Workshop cities can finish both districts long before either trading
-- building. Fill the two city forecasts left free by the ordinary closers.
-- A working Market waiting for a Bakery keeps its offer even when the
-- Granary and Mill next door could start a second exchange. Nothing here
-- places districts, queues a building or touches another city's properties.
do
    local prepareBeforeCompletion=servicePolicy.prepareBeforeCompletion==true
    -- Use actual adjacent transactions. The first producer may have
    -- alternatives, and both customer hosts and buildings can be unique.
    local byHost={}
    for quarter,rows in pairs(investments) do
        for _,r in ipairs(rows) do
            if r.role=='customer' and r.stage==2 then
                local b=r.building
                local direct=sellerForBuyer[b.Index] or {}
                local inherited=sellerForBuyer[baseBuilding[b.Index]] or {}
                local family=replacements[r.host] or r.host
                for _,s in ipairs(rows) do
                    local ix=s.building.Index
                    if s.role=='producer' and s.stage==2 and (direct[ix] or inherited[ix]
                            or direct[baseBuilding[ix]] or inherited[baseBuilding[ix]]) then
                        byHost[family]=byHost[family] or {}
                        table.insert(byHost[family],{quarter=quarter,seller=s.building,buyer=b})
                    end
                end
            end
        end
    end

    local function consider(snapshot,city,pid,ui,q,host,source,customer,ring,complete)
        local kind=q:GetDistrictType()
        local hostType=host:GetType()
        local options=byHost[replacements[hostType] or hostType]
        if not options or not profiles[kind] then return end
        local own=source:GetID()==city:GetID()
        local localBuyer=customer:GetID()==city:GetID()
        -- Meroë and Faras built their buyer ahead of the Quarter. Only the
        -- buyer can be offered during this interval. The Quarter itself
        -- must be a real legal foundation, with an improved Base beside it.
        if not complete and (not prepareBeforeCompletion or not localBuyer
                or not canCityProduce(ui,snapshot,pid,source:GetID(),profiles[kind].district.Hash)) then return end
        for _,pair in ipairs(options) do
            local b,s=pair.buyer,pair.seller
            if pair.quarter==kind and not source:GetBuildings():HasBuilding(s.Index)
                    and not customer:GetBuildings():HasBuilding(b.Index)
                    and canCityProduce(ui,snapshot,pid,customer:GetID(),b.Hash) then
                local legalSeller=complete and canCityProduce(ui,snapshot,pid,source:GetID(),s.Hash)
                if legalSeller or (prepareBeforeCompletion and localBuyer) then
                    -- Reuse the city's existing Quarter survey. A neighboring
                    -- city's Quarter needs its own supply check at this plot.
                    ring=ring or inspectRing(q,profiles[kind],pid,snapshot,false)
                    if ring.baseWorking==0 then return end
                    -- Prefer two legal endpoints, then one city, then stable
                    -- building identities. Discard the key after this review.
                    local key=(legalSeller and '0' or '1')..(own and localBuyer and '0' or '1')
                        ..s.BuildingType..'/'..b.BuildingType
                    if not snapshot.startKey or key<snapshot.startKey then
                        snapshot.startKey=key
                        snapshot.startSeller=legalSeller and own and s.BuildingType or nil
                        snapshot.startBuyer=localBuyer and b.BuildingType or nil
                    end
                end
            end
        end
    end

    local advance=servicePolicy.advanceChain
    function servicePolicy.advanceChain(city,player,turn,profile,ring,district,snapshot)
        advance(city,player,turn,profile,ring,district,snapshot)
        if not district or district:IsPillaged() or (not prepareBeforeCompletion and not district:IsComplete())
                or ring.baseWorking==0 or #ring.hosts==0 then return end
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        if not ui or not ui.CanProduceItem then return end
        local pid=player:GetID()
        local q=Map.GetPlot(district:GetX(),district:GetY())
        for _,plot in ipairs(ring.hosts) do
            local buyer=Cities.GetPlotPurchaseCity(plot)
            local host=buyer and buyer:GetOwner()==pid and buyer:GetDistricts():GetDistrict(plot:GetDistrictType())
            if host and host:IsComplete() and not host:IsPillaged()
                    and host:GetX()==plot:GetX() and host:GetY()==plot:GetY() then
                consider(snapshot,city,pid,ui,q,host,city,buyer,ring,district:IsComplete())
            end
        end
    end

    local ready=servicePolicy.readyBuyer
    function servicePolicy.readyBuyer(city,pid,snapshot)
        ready(city,pid,snapshot)
        if snapshot.secondaryBuilding then return end
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        if not ui or not ui.CanProduceItem then return end
        -- The seller review covered all same-city pairs. Only examine
        -- foreign city boundaries when no same-city pair can fill the gap.
        if not (snapshot.startSeller and snapshot.startBuyer) then
            local districts=city:GetDistricts()
            for i=0,districts:GetNumDistricts()-1 do
                local host=districts:GetDistrictByIndex(i)
                local kind=host and host:GetType()
                if kind and byHost[replacements[kind] or kind] and host:IsComplete() and not host:IsPillaged() then
                    for dir=0,5 do
                        local q=Map.GetAdjacentPlot(host:GetX(),host:GetY(),dir)
                        if q and q:GetOwner()==pid and profiles[q:GetDistrictType()] then
                            local source=Cities.GetPlotPurchaseCity(q)
                            local district=source and source:GetOwner()==pid and source:GetID()~=city:GetID()
                                and source:GetDistricts():GetDistrict(q:GetDistrictType())
                            if district and not district:IsPillaged()
                                    and district:GetX()==q:GetX() and district:GetY()==q:GetY() then
                                consider(snapshot,city,pid,ui,q,host,source,city,nil,district:IsComplete())
                            end
                        end
                    end
                end
            end
        end
        local function offer(name)
            if not name then return end
            if not snapshot.readyProducer then
                -- Rank below prerequisite work. The city writer uses the
                -- center plot and the ordinary per-building private amount.
                snapshot.readyProducer={merit=-4,building=name,plot=Map.GetPlot(city:GetX(),city:GetY()):GetIndex()}
            elseif name~=snapshot.readyProducer.building and not snapshot.secondaryBuilding then
                snapshot.secondaryBuilding=name
            end
        end
        offer(snapshot.startSeller)
        offer(snapshot.startBuyer)
    end
end
