-- Replay only. The usual guard wants an isolated clue or an equal
-- customer site alongside the same Quarter. If an operating exchange
-- would lose its only Base, also consider a good independent customer
-- site. Reuse the existing native -6 rule and its ordinary expiry.
do
    local function workingTrade(site,pid,host,snapshot)
        for plot,ix in pairs(site.suppliers or {}) do
            local profile=profiles[ix]
            if partners[ix] and partners[ix][host] and profile.resources[site.plot:GetResourceType()] then
                local q=Map.GetPlotByIndex(plot)
                local owner=Cities.GetPlotPurchaseCity(q)
                local district=owner and owner:GetOwner()==pid and owner:GetDistricts():GetDistrict(ix)
                if district and district:IsComplete() and not district:IsPillaged()
                        and district:GetX()==q:GetX() and district:GetY()==q:GetY() then
                    local ring=inspectRing(q,profile,pid,snapshot,false)
                    if ring.base==1 and ring.baseWorking==1 then
                        local stock=owner:GetBuildings()
                        for seller in pairs(operatingBuyers(investments[ix] or {},ring,pid)) do
                            if stock:HasBuilding(seller) and not stock:IsPillaged(seller)
                                    and stock:GetBuildingLocation(seller)==plot then return true end
                        end
                    end
                end
            end
        end
        return false
    end

    -- Sum only ordinary adjacency. RHAI5 values every adjacency point
    -- in its placement comparison, including the separate private clues.
    -- Those clues must not become evidence of real income in this test.
    local function value(row,ui,pid,cid,host)
        local yields=ordinaryAdjacency(row,ui,pid,cid,host)
        if not yields then return end
        local n=0
        for _,kind in ipairs(ordinaryYields) do n=n+yields[kind] end
        return n
    end

    function servicePolicy.liveGuard(city,pid,host,rows,snapshot)
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        if not ui or not ui.GetDistrictAdjacency then return end
        local cid=city:GetID()
        local targets={}
        for _,r in ipairs(rows) do
            if r.threatened and workingTrade(r.site,pid,host.Index,snapshot) then
                targets[#targets+1]=r
            end
        end
        if #targets==0 then return end
        local scores,stable={},true
        local bestSafe=-1
        for _,r in ipairs(rows) do
            local score=value(r,ui,pid,cid,host.Index)
            if not score or not r.geometry.known then stable=false;break end
            scores[r]=score
            if r.owned and not r.threatened then bestSafe=math.max(bestSafe,score) end
        end

        -- Leave every best safe site and every as-good frontier site
        -- untouched. Reject a clue that would repeat on any legal plot.
        -- A one-point sacrifice is reasonable to protect an actual trade.
        -- Allow two only if the best alternative still earns at least +2.
        local best,fewest
        for _,target in ipairs(targets) do
            if stable and bestSafe>=1 and scores[target]-bestSafe<=(bestSafe>=2 and 2 or 1) then
                for clue,count in pairs(target.geometry.clues) do
                    if count==1 then
                        local safe,spill=true,0
                        for _,r in ipairs(rows) do
                            local n=r.geometry.clues[clue] or 0
                            if n>1 or (n>0 and not r.threatened and scores[r]>=bestSafe) then
                                safe=false;break
                            end
                            if n>0 and not r.threatened then spill=spill+1 end
                        end
                        if safe and (not best or spill<fewest or (spill==fewest and clue<best)) then
                            best,fewest=clue,spill
                        end
                    end
                end
            end
        end
        for _,target in ipairs(targets) do
            print('CSC_LITE_LIVE_GUARD',Game.GetCurrentGameTurn(),pid,cid,host.DistrictType,
                target.site.index,scores[target] or '-',bestSafe,tostring(stable),best or '-',fewest or 0)
        end
        return best
    end
end
