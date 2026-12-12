-- Controller-only experiment inside the pinned paired-building module.
-- Inspect the Workshop's original foundation, working Base and exact trading
-- partners. Offer a future building forecast before the district comparison.
-- The no-award arm follows the same selection, property and expiry path.
do
    local enabled=false
    local key='CSC_TEST_FOUNDATION_'
    local function waiting(city,d,row)
        if not d or d:IsComplete() or d:IsPillaged() or d:GetProperty('RH_DPL_OURS')~=1
                or d:GetProperty('RH_DPL_PR')~=nil then return false end
        local queue=city:GetBuildQueue()
        return queue and queue.CurrentlyBuilding and queue:CurrentlyBuilding()~=row.DistrictType
            and not (queue.HasDistrictProductionProgress and queue:HasDistrictProductionProgress(row.Index))
    end

    local function sellerPossible(stock,b,q)
        if stock:HasBuilding(b.Index) then return false end
        local parents=prerequisites[b.Index]
        if not parents then return true end
        for _,id in ipairs(parents) do
            -- CSC grants the hidden river flag only on Quarter completion.
            -- Predict this gate from the foundation itself, as in EconomyFacts.
            if stock:HasBuilding(id) or (GameInfo.Buildings[id].BuildingType==
                    'BUILDING_CSC_BAKERS_RIVER_ACCESS' and q:IsRiver()) then return true end
        end
        return false
    end

    local function offer(city,pid,profile,d,ring,snapshot)
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        local row=profile.district
        if not ui or not ui.CanProduceItem or ring.baseWorking==0 or not waiting(city,d,row)
                or not canCityProduce(ui,snapshot,pid,city:GetID(),row.Hash) then return end
        local q=Map.GetPlot(d:GetX(),d:GetY())
        local best
        for _,plot in ipairs(ring.hosts) do
            local host=plot:GetDistrictType()
            local family=byHost[replacements[host] or host]
            local links=family and family[row.Index]
            local buyer=links and Cities.GetPlotPurchaseCity(plot)
            local hd=buyer and buyer:GetOwner()==pid and buyer:GetDistricts():GetDistrict(host)
            if hd and hd:IsComplete() and not hd:IsPillaged()
                    and hd:GetX()==plot:GetX() and hd:GetY()==plot:GetY() then
                local buildings=buyer:GetBuildings()
                for _,link in ipairs(links) do
                    local b,s=link.buyer,link.seller
                    if link.firstPair and sellerPossible(city:GetBuildings(),s,q) then
                        local ready=operating(buildings,b,plot)
                        if ready or (not buildings:HasBuilding(b.Index)
                                and canCityProduce(ui,snapshot,pid,buyer:GetID(),b.Hash)) then
                            -- An early foundation can precede its producer tech.
                            -- Record that fact separately. Civ still decides if
                            -- a locked building contributes to this comparison.
                            local tech=s.PrereqTech and GameInfo.Technologies[s.PrereqTech]
                            local civic=s.PrereqCivic and GameInfo.Civics[s.PrereqCivic]
                            local unlocked=(not s.PrereqTech or tech and Players[pid]:GetTechs():HasTech(tech.Index))
                                and (not s.PrereqCivic or civic and Players[pid]:GetCulture():HasCivic(civic.Index))
                            local candidate={name=s.BuildingType,rank=(ready and 2 or 0)+(unlocked and 1 or 0),
                                district=row.Index,id=d:GetID(),plot=q:GetIndex()}
                            if better(candidate,best) then best=candidate end
                        end
                    end
                end
            end
        end
        return best
    end

    local function publish(city,center,candidate)
        local old=center:GetProperty(key..'SELLER')
        local name=candidate and candidate.name
        if old==name and (not name or (center:GetProperty(key..'ID')==candidate.id
                and center:GetProperty(key..'PLOT')==candidate.plot)) then return end
        if old then
            center:SetProperty(key..old,0)
            print('CSC_TEST_FOUNDATION_END',Game.GetCurrentGameTurn(),city:GetOwner(),city:GetID(),
                old,center:GetProperty(key..'PLOT'),center:GetProperty(key..'ID'))
        end
        center:SetProperty(key..'SELLER',name)
        center:SetProperty(key..'ID',candidate and candidate.id)
        center:SetProperty(key..'PLOT',candidate and candidate.plot)
        center:SetProperty(key..'DISTRICT',candidate and candidate.district)
        if not name then return end
        local rule=key..name
        if not city:GetProperty(rule..'_BOUND') then
            city:AttachModifierByID(rule)
            city:SetProperty(rule..'_BOUND',1)
        end
        center:SetProperty('CSC_AI_LOCAL_CUE_OWNER',city:GetOwner())
        center:SetProperty(rule,enabled and 1 or 0)
        print('CSC_TEST_FOUNDATION_BEGIN',Game.GetCurrentGameTurn(),city:GetOwner(),city:GetID(),
            name,candidate.plot,candidate.id,candidate.rank,tostring(enabled))
    end

    local advance,clear,review=servicePolicy.advanceChain,servicePolicy.clear,servicePolicy.review
    function servicePolicy.advanceChain(city,player,turn,profile,ring,d,snapshot)
        advance(city,player,turn,profile,ring,d,snapshot)
        if d and workshop==1 then
            local candidate=offer(city,player:GetID(),profile,d,ring,snapshot)
            if candidate and better(candidate,snapshot.testFoundation) then snapshot.testFoundation=candidate end
        end
    end
    function servicePolicy.review(city,center,pid,turn,snapshot,plans)
        review(city,center,pid,turn,snapshot,plans)
        publish(city,center,snapshot.testFoundation)
    end
    function servicePolicy.clear(city,center)
        clear(city,center)
        publish(city,center,nil)
    end

    -- Only recheck outstanding offers between ordinary surveys. A new
    -- district of the same type after a release needs its own fresh survey.
    function servicePolicy.checkFoundation(city,center,pid)
        local ix=center:GetProperty(key..'DISTRICT')
        if not ix then return end
        local d=city:GetDistricts():GetDistrict(ix)
        if d and d:GetID()==center:GetProperty(key..'ID') and waiting(city,d,profiles[ix].district) then
            local q=Map.GetPlot(d:GetX(),d:GetY())
            if q:GetIndex()==center:GetProperty(key..'PLOT') then
                local snapshot={visibleResources={}}
                local ring=inspectRing(q,profiles[ix],pid,snapshot,false)
                local current=offer(city,pid,profiles[ix],d,ring,snapshot)
                if current and current.name==center:GetProperty(key..'SELLER') then return end
            end
        end
        publish(city,center,nil)
    end
    if Events.CityProductionChanged then Events.CityProductionChanged.Add(function(pid,cid)
        if not servicePolicy.isSinglePlayer or not servicePolicy.isSinglePlayer() then return end
        local city=CityManager.GetCity(pid,cid)
        if not city then return end
        local center=Map.GetPlot(city:GetX(),city:GetY())
        local ix=center:GetProperty(key..'DISTRICT')
        if ix and not waiting(city,city:GetDistricts():GetDistrict(ix),profiles[ix].district) then
            publish(city,center,nil)
        end
    end) end
    print('CSC_TEST_FOUNDATION_READY',tostring(enabled))
end
