-- Workshop replay. An existing foundation can be a worthwhile investment
-- while its buyer is still in the queue. Keep the same +6 private adjacency
-- per district as the narrower experiment. The optional second test lets
-- the buyer's own city prepare its building in parallel, using the existing
-- +12 preview only when no immediately useful building needs that slot.
do
    -- Index transactions once. A shared host or a similarly named building
    -- alone cannot make an exchange. Replacements inherit either endpoint.
    local customers={}
    for quarter,rows in pairs(investments) do
        for _,row in ipairs(rows) do
            if row.role=='customer' and row.stage==2 then
                local buyer=row.building.Index
                local direct=sellerForBuyer[buyer] or {}
                local parent=sellerForBuyer[baseBuilding[buyer]] or {}
                for _,source in ipairs(rows) do
                    local seller=source.building.Index
                    if source.role=='producer' and source.stage==2 and
                            (direct[seller] or parent[seller] or direct[baseBuilding[seller]]
                             or parent[baseBuilding[seller]]) then
                        customers[row.host]=customers[row.host] or {}
                        table.insert(customers[row.host],{quarter=quarter,building=row.building})
                        break
                    end
                end
            end
        end
    end

    local function missingBuyer(plot,pid,quarter,ui,snapshot)
        local kind=plot:GetDistrictType()
        local city=Cities.GetPlotPurchaseCity(plot)
        local host=city and city:GetOwner()==pid and city:GetDistricts():GetDistrict(kind)
        if not host or not host:IsComplete() or host:IsPillaged()
                or host:GetX()~=plot:GetX() or host:GetY()~=plot:GetY() then return false end
        local function legal(options)
            for _,link in ipairs(options or {}) do
                local b=link.building
                if link.quarter==quarter and not city:GetBuildings():HasBuilding(b.Index)
                        and canCityProduce(ui,snapshot,pid,city:GetID(),b.Hash) then return true end
            end
            return false
        end
        return legal(customers[kind]) or legal(customers[replacements[kind]])
    end

    local advance=servicePolicy.advanceChain
    function servicePolicy.advanceChain(city,player,turn,profile,ring,district,snapshot)
        advance(city,player,turn,profile,ring,district,snapshot)
        if not district or district:IsComplete() or district:IsPillaged()
                or ring.baseWorking==0 or #ring.hosts==0 then return end
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        local pid,q=player:GetID(),profile.district
        if not ui or not ui.CanProduceItem or not canCityProduce(ui,snapshot,pid,city:GetID(),q.Hash) then return end
        local rows=investments[q.Index] or {}
        local sellers=operatingBuyers(rows,ring,pid)
        local reason
        for _,r in ipairs(rows) do
            if r.role=='producer' and r.stage==2 and sellers[r.building.Index] then reason='built';break end
        end
        if not reason then
            for _,plot in ipairs(ring.hosts) do
                if missingBuyer(plot,pid,q.Index,ui,snapshot) then reason='legal';break end
            end
        end
        if reason then
            -- reviewCity clears old site clues on a founded Quarter before
            -- advanceChain. Republish only for this review's valid pair.
            local center=Map.GetPlot(city:GetX(),city:GetY())
            pairPolicy.update(city,center,pid,profile,{rules={'P_ANY_DISTRICT'}},turn,'CSC_AI_LOCAL_CUE_OWNER')
            print('CSC_LITE_FOUNDATION_CUE',turn,pid,city:GetID(),q.DistrictType,reason)
        end
    end

    if prepareLocalBuyer then
        -- Review from the buyer's side so a cross-city pair always checks
        -- the correct queue. Never write a neighbor's properties. Recheck
        -- deposits on the six adjacent tiles only for a legal mapped buyer.
        local ready=servicePolicy.readyBuyer
        function servicePolicy.readyBuyer(city,pid,snapshot)
            ready(city,pid,snapshot)
            if snapshot.readyProducer then return end
            local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
            if not ui or not ui.CanProduceItem then return end
            local districts=city:GetDistricts()
            local best
            local function consider(host,options)
                for _,link in ipairs(options or {}) do
                    local b=link.building
                    if (not best or b.BuildingType<best.building) and not city:GetBuildings():HasBuilding(b.Index)
                            and canCityProduce(ui,snapshot,pid,city:GetID(),b.Hash) then
                        for direction=0,5 do
                            local plot=Map.GetAdjacentPlot(host:GetX(),host:GetY(),direction)
                            if plot and plot:GetOwner()==pid and plot:GetDistrictType()==link.quarter then
                                local partner=Cities.GetPlotPurchaseCity(plot)
                                local q=partner and partner:GetOwner()==pid and partner:GetDistricts():GetDistrict(link.quarter)
                                if q and not q:IsPillaged() and q:GetX()==plot:GetX() and q:GetY()==plot:GetY()
                                        and (q:IsComplete() or canCityProduce(ui,snapshot,pid,partner:GetID(),profiles[link.quarter].district.Hash))
                                        and inspectRing(plot,profiles[link.quarter],pid,snapshot,false).baseWorking>0 then
                                    -- Continue through Quarter completion until the ordinary
                                    -- producer or buyer closer takes over on a later review.
                                    best={merit=-4,building=b.BuildingType,plot=plot:GetIndex()}
                                    break
                                end
                            end
                        end
                    end
                end
            end
            for i=0,districts:GetNumDistricts()-1 do
                local host=districts:GetDistrictByIndex(i)
                if host and host:IsComplete() and not host:IsPillaged() then
                    local kind=host:GetType()
                    consider(host,customers[kind])
                    if replacements[kind] then consider(host,customers[replacements[kind]]) end
                end
            end
            snapshot.readyProducer=best
        end
    end
end
