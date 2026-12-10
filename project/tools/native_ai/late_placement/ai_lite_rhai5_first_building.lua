-- Lite + RHAI5. A supplied pair can sit empty while the two ordinary
-- closers each wait for a building across the border. Offer one legal
-- producer in that case. The existing city publisher owns the property,
-- private yield and cleanup. Production and purchases remain Civ's choice.
do
    -- Compile the actual Stage 2 transactions once. A host with several
    -- customers or alternative Mills must only match its own partner.
    local starts={}
    for quarter,rows in pairs(investments) do
        local byHost={}
        for _,buyer in ipairs(rows) do
            if buyer.role=='customer' and buyer.stage==2 then
                local ix=buyer.building.Index
                local direct=sellerForBuyer[ix] or {}
                local inherited=sellerForBuyer[baseBuilding[ix]] or {}
                for _,producer in ipairs(rows) do
                    local seller=producer.building.Index
                    if producer.role=='producer' and producer.stage==2 and
                            (direct[seller] or inherited[seller] or direct[baseBuilding[seller]]
                             or inherited[baseBuilding[seller]]) then
                        local pairsForHost=byHost[buyer.host] or {}
                        pairsForHost[#pairsForHost+1]={seller=producer.building,buyer=buyer.building}
                        byHost[buyer.host]=pairsForHost
                    end
                end
            end
        end
        starts[quarter]=byHost
    end

    local advance=servicePolicy.advanceChain
    function servicePolicy.advanceChain(city,player,turn,profile,ring,district,snapshot)
        advance(city,player,turn,profile,ring,district,snapshot)
        if not district or not district:IsComplete() or district:IsPillaged()
                or ring.baseWorking==0 or #ring.hosts==0 then return end
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        if not ui or not ui.CanProduceItem then return end
        local pid=player:GetID()
        local byHost=starts[profile.district.Index]
        if not byHost then return end
        -- Keep this separate until all other selectors have run. Even a
        -- prerequisite for a real exchange beats starting an empty pair.
        -- Never replace or extend the city's existing single signal.
        local own=city:GetBuildings()
        for _,plot in ipairs(ring.hosts) do
            local kind=plot:GetDistrictType()
            local options=byHost[kind] or byHost[replacements[kind]]
            local partner=options and Cities.GetPlotPurchaseCity(plot)
            local host=partner and partner:GetOwner()==pid and partner:GetDistricts():GetDistrict(kind)
            if host and host:IsComplete() and not host:IsPillaged()
                    and host:GetX()==plot:GetX() and host:GetY()==plot:GetY() then
                local other=partner:GetBuildings()
                for _,pair in ipairs(options) do
                    local b=pair.seller
                    -- Only start when both halves are buildable now. Check
                    -- each in its own city, including across city borders.
                    -- A damaged building counts as present and needs repair.
                    if not own:HasBuilding(b.Index) and not other:HasBuilding(pair.buyer.Index)
                            and (not snapshot.firstSeller or b.BuildingType<snapshot.firstSeller)
                            and canCityProduce(ui,snapshot,pid,city:GetID(),b.Hash)
                            and canCityProduce(ui,snapshot,pid,partner:GetID(),pair.buyer.Hash) then
                        snapshot.firstSeller=b.BuildingType
                    end
                end
            end
        end
    end

    local finish=servicePolicy.readyBuyer
    function servicePolicy.readyBuyer(city,pid,snapshot)
        finish(city,pid,snapshot)
        if not snapshot.readyProducer and snapshot.firstSeller then
            -- The city-attached modifier reads the center. The stable
            -- building type above resolves ties across all its Quarters.
            snapshot.readyProducer={building=snapshot.firstSeller,merit=-3,
                plot=Map.GetPlot(city:GetX(),city:GetY()):GetIndex()}
        end
    end
end
