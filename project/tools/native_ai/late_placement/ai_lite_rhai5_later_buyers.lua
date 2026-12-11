-- Workshop pilot for Problems 7 and 8. An operating buyer already makes
-- its neighboring Quarter value the matching producer. Start the reverse
-- process while both buildings are missing. Read each buyer's own queue
-- and publish one local forecast only if the regular selector left it free.
do
    local byHost={}
    for row in GameInfo.CSC_AI_RH_CustomerSteps() do
        local host=GameInfo.Districts[row.DistrictType]
        local q=GameInfo.Districts['DISTRICT_CSC_'..row.QuarterKey..'_QUARTER']
        local buyer,step=GameInfo.Buildings[row.Buyer],GameInfo.Buildings[row.Step]
        if host and q and profiles[q.Index] and buyer and step then
            -- A unique district can inherit an ordinary customer building.
            -- Actual eligibility is tested in its city before any offer.
            local family=replacements[host.Index] or host.Index
            byHost[family]=byHost[family] or {}
            table.insert(byHost[family],{quarter=q.Index,buyer=buyer,step=step,depth=row.Depth})
        end
    end

    local earlier=servicePolicy.readyBuyer
    function servicePolicy.readyBuyer(city,pid,snapshot)
        earlier(city,pid,snapshot)
        if snapshot.readyProducer then return end
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        if not ui or not ui.CanProduceItem then return end
        local buildings=city:GetBuildings()
        local districts=city:GetDistricts()
        local best
        local function consider(rows,plot,kind)
            -- Stay on the actual Quarter plot through border changes.
            -- The supplying city may differ from the customer city.
            local matching=false
            for _,r in ipairs(rows) do
                if r.quarter==kind then matching=true;break end
            end
            if not matching then return end
            local partner=Cities.GetPlotPurchaseCity(plot)
            local q=partner and partner:GetOwner()==pid and partner:GetDistricts():GetDistrict(kind)
            if not q or not q:IsComplete() or q:IsPillaged()
                    or q:GetX()~=plot:GetX() or q:GetY()~=plot:GetY() then return end
            if inspectRing(plot,profiles[kind],pid,snapshot,false).baseWorking==0 then return end
            for _,r in ipairs(rows) do
                local step=r.step
                -- Order candidates by remaining depth, then stable type.
                -- A Temple may require a Shrine first. The queue owns
                -- tech, unique replacement and exclusion checks for each.
                local merit=-5-r.depth
                if r.quarter==kind and not buildings:HasBuilding(r.buyer.Index)
                        and not buildings:HasBuilding(step.Index)
                        and (not best or merit>best.merit or
                            (merit==best.merit and step.BuildingType<best.building))
                        and canCityProduce(ui,snapshot,pid,city:GetID(),step.Hash) then
                    best={merit=merit,building=step.BuildingType,plot=plot:GetIndex()}
                end
            end
        end
        for i=0,districts:GetNumDistricts()-1 do
            local host=districts:GetDistrictByIndex(i)
            local kind=host and host:GetType()
            local rows=kind and byHost[replacements[kind] or kind]
            if rows and host:IsComplete() and not host:IsPillaged() then
                for direction=0,5 do
                    local plot=Map.GetAdjacentPlot(host:GetX(),host:GetY(),direction)
                    if plot and plot:GetOwner()==pid and profiles[plot:GetDistrictType()] then
                        consider(rows,plot,plot:GetDistrictType())
                    end
                end
            end
        end
        snapshot.readyProducer=best
    end
end
