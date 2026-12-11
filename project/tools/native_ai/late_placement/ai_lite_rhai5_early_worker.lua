-- Workshop experiment. RHAI5 places Quarters before the producer is
-- available. Allow a real job beside an unfinished Quarter to open the
-- existing 12-turn Builder preference during that wait. The signal is
-- player-wide and can expire or lose in Civ's normal production contest.
do
    local advance=servicePolicy.advanceChain
    function servicePolicy.advanceChain(city,player,turn,profile,ring,district,snapshot)
        advance(city,player,turn,profile,ring,district,snapshot)
        if not district or district:IsComplete() or district:IsPillaged()
                or ring.baseWorking>0 or not ring.baseJob or #ring.hosts==0 then return end
        -- inspectRing checked the mapped improvement, unlock and legal
        -- placement, or found that exact improvement in need of repair.
        -- A charged Builder within six tiles suppresses extra recruitment.
        local site=Map.GetPlot(district:GetX(),district:GetY())
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        local pid,q=player:GetID(),profile.district
        if not ui or not ui.CanProduceItem or hasLocalWorker(player,site)
                or not canCityProduce(ui,snapshot,pid,city:GetID(),q.Hash) then return end
        for _,plot in ipairs(ring.hosts) do
            local kind=plot:GetDistrictType()
            local partner=Cities.GetPlotPurchaseCity(plot)
            local host=partner and partner:GetOwner()==pid and partner:GetDistricts():GetDistrict(kind)
            if host and host:IsComplete() and not host:IsPillaged()
                    and host:GetX()==plot:GetX() and host:GetY()==plot:GetY() then
                local stock=partner:GetBuildings()
                for _,r in ipairs(investments[q.Index] or {}) do
                    if r.role=='customer' and r.stage<=3 and (r.host==kind or r.host==replacements[kind]) then
                        local b=r.building
                        local active=stock:HasBuilding(b.Index) and not stock:IsPillaged(b.Index)
                            and stock:GetBuildingLocation(b.Index)==plot:GetIndex()
                        if active or (not stock:HasBuilding(b.Index) and
                                canCityProduce(ui,snapshot,pid,partner:GetID(),b.Hash)) then
                            request(player,city,turn,builder)
                            print('CSC_LITE_FOUNDATION_WORKER',turn,pid,city:GetID(),site:GetIndex())
                            return
                        end
                    end
                end
            end
        end
    end
end
