-- Controller-only. Reuse exchange2's transaction list and city-local
-- private yield to reach the first comparison after a Quarter finishes.
-- Both arms observe the same cities. Only the property value differs.
-- The earlier firstwork test ends when actual work starts.
do
    local amount=0
    local activeKey='CSC_TEST_UNDER_CONSTRUCTION'
    local function unlocked(player,city,q,item)
        if item.MustPurchase==true or item.MustPurchase==1 or item.IsWonder==true or item.IsWonder==1
                or city:GetBuildings():HasBuilding(item.Index) then return false end
        local tech=item.PrereqTech and GameInfo.Technologies[item.PrereqTech]
        local civic=item.PrereqCivic and GameInfo.Civics[item.PrereqCivic]
        if item.PrereqTech and (not tech or not player:GetTechs():HasTech(tech.Index)) then return false end
        if item.PrereqCivic and (not civic or not player:GetCulture():HasCivic(civic.Index)) then return false end
        -- CanProduce rejects a seller until the district exists. Predict
        -- just the hidden river flag granted at completion on this plot.
        local requirements=prerequisites[item.Index]
        if not requirements then return true end
        for _,id in ipairs(requirements) do
            if GameInfo.Buildings[id].BuildingType=='BUILDING_CSC_BAKERS_RIVER_ACCESS' then
                if q:IsRiver() then return true end
            elseif city:GetBuildings():HasBuilding(id) and not city:GetBuildings():IsPillaged(id) then
                return true
            end
        end
        return false
    end

    local function currentSeller(city,pid)
        local queue=city:GetBuildQueue()
        local kind=queue and queue.CurrentlyBuilding and queue:CurrentlyBuilding()
        local row=kind and GameInfo.Districts[kind]
        local profile=row and profiles[row.Index]
        if not profile then return end
        local d=city:GetDistricts():GetDistrict(row.Index)
        if not d or d:IsComplete() or d:IsPillaged() then return end
        local q=Map.GetPlot(d:GetX(),d:GetY())
        if not q or q:GetOwner()~=pid or q:GetDistrictType()~=row.Index then return end
        local ring=inspectRing(q,profile,pid,{visibleResources={}},false)
        if ring.baseWorking==0 then return end
        local name,target
        for _,p in ipairs(ring.hosts) do
            local host=p:GetDistrictType()
            local family=byHost[replacements[host] or host]
            local links=family and family[row.Index]
            local owner=links and Cities.GetPlotPurchaseCity(p)
            local buyer=owner and owner:GetOwner()==pid and owner:GetDistricts():GetDistrict(host)
            if buyer and buyer:IsComplete() and not buyer:IsPillaged()
                    and buyer:GetX()==p:GetX() and buyer:GetY()==p:GetY() then
                for _,link in ipairs(links) do
                    local offer=link.seller.BuildingType
                    -- A tied alternative (e.g. two Mills) gets no extra
                    -- slot. Use the same lexical tie-break as producerStep.
                    if link.stage==2 and link.paired and operating(owner:GetBuildings(),link.buyer,p)
                            and unlocked(Players[pid],city,q,link.seller)
                            and (not name or offer<name or offer==name and p:GetIndex()<target) then
                        name,target=offer,p:GetIndex()
                    end
                end
            end
        end
        return name,q:GetIndex(),target
    end

    local function managed(center,name)
        return center:GetProperty(primaryKey)==name or center:GetProperty(secondaryKey)==name
    end

    -- Check at the usual turn pass. Do not clear on CityProductionChanged:
    -- the completion transition itself precedes the first choice under test.
    -- At the next pass retire the hint unless ordinary Lite now owns it.
    local function set(city,center,pid,name,plot,target)
        local old=center:GetProperty(activeKey)
        if name and managed(center,name) then name=nil end
        if old and old~=name then
            if not managed(center,old) then center:SetProperty(prefix..old,0) end
            print('CSC_TEST_CONSTRUCTION_END',Game.GetCurrentGameTurn(),pid,city:GetID(),old)
        end
        if old~=name then center:SetProperty(activeKey,name) end
        if not name then return end
        local rule=prefix..name
        if city:GetProperty(rule..'_BOUND')~=1 then
            city:AttachModifierByID(rule)
            city:SetProperty(rule..'_BOUND',1)
        end
        center:SetProperty('CSC_AI_LOCAL_CUE_OWNER',pid)
        local grade=amount==48 and 1 or 0
        if center:GetProperty(rule)~=grade then center:SetProperty(rule,grade) end
        print('CSC_TEST_CONSTRUCTION',Game.GetCurrentGameTurn(),pid,city:GetID(),plot,target,name,amount)
    end
    function servicePolicy.constructionTrial(city,center,pid)
        set(city,center,pid,currentSeller(city,pid))
    end
    local previous=servicePolicy.clear
    function servicePolicy.clear(city,center)
        set(city,center,city:GetOwner(),nil)
        previous(city,center)
    end
    print('CSC_TEST_CONSTRUCTION_READY',amount)
end
