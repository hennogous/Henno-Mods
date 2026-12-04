-- Fallback for an ordinary district that can complete a mapped Service.
-- Reuse the stock geometry and priority from city review. The extra pattern
-- gives a safe owned site up to three private adjacency units. It leaves
-- all other sites unboosted and stronger ordinary sites wholly unchanged.
local function solveCustomerPattern(rows, target)
    local clues, negatives={},{}
    for clue in pairs(target.geometry.clues) do clues[#clues+1]=clue end
    local seen={}
    for _,row in ipairs(rows) do
        for clue in pairs(row.geometry.clues) do
            if not target.geometry.clues[clue] and not seen[clue] then
                seen[clue]=true
                negatives[#negatives+1]=clue
            end
        end
    end
    table.sort(clues)
    table.sort(negatives)

    local best
    local function consider(first,second)
        local gain=target.geometry.clues[first]+(second and target.geometry.clues[second] or 0)
        if gain>3 then return end
        local terms={{clue=first,negative=false}}
        if second then terms[#terms+1]={clue=second,negative=false} end
        local scores={}
        for i,row in ipairs(rows) do
            local g=row.geometry
            local firstCount=g.clues[first] or 0
            local secondCount=second and (g.clues[second] or 0) or 0
            -- Treat each unknown neighbor as a possible match to each term.
            -- Positive river access is known on the candidate plot itself.
            local unknownTerms=(first~='RIVER' and 1 or 0)+(second and second~='RIVER' and 1 or 0)
            scores[i]=firstCount+secondCount+g.unknown*unknownTerms
        end
        local selected={}
        for attempt=1,3 do
            local excess=0
            for i,row in ipairs(rows) do
                if row~=target then excess=excess+math.max(0,scores[i]) end
            end
            if excess==0 then
                -- Prefer the fewest attached effects, then the stronger
                -- bounded target. Iteration order settles equal patterns.
                if not best or #terms<#best.terms or (#terms==#best.terms and gain>best.gain) then
                    best={terms=terms,gain=gain}
                end
                return
            end
            if attempt==3 then return end
            local choice,benefit=nil,0
            for _,clue in ipairs(negatives) do
                if not selected[clue] then
                    local sum,safe=0,true
                    for i,row in ipairs(rows) do
                        local count=row.geometry.clues[clue] or 0
                        if row.protect and ((row.geometry.unknown>0 and clue~='RIVER') or scores[i]-count<0) then
                            safe=false;break
                        end
                        if count>0 then
                            sum=sum+math.min(count,math.max(0,scores[i]))
                        end
                    end
                    if safe and sum>benefit then choice,benefit=clue,sum end
                end
            end
            if not choice then return end
            terms[#terms+1]={clue=choice,negative=true}
            selected[choice]=true
            for i,row in ipairs(rows) do scores[i]=scores[i]-(row.geometry.clues[choice] or 0) end
        end
    end
    for i,first in ipairs(clues) do
        consider(first)
        for j=i+1,#clues do consider(first,clues[j]) end
    end
    return best
end

-- Compile the same authored Service recipient gates as the economic model.
-- Compile once per map. A Stage 3 transaction with a Market, for example,
-- gives no new Holy Site signal unless the actual Service names that host.
include('CSC_AI_EconomyFacts')
local serviceHosts={}
for _,service in pairs(CSC_AI_EconomyFacts.ServiceCatalogue().byService) do
    local q=GameInfo.Districts['DISTRICT_CSC_'..service.quarter..'_QUARTER']
    for _,effect in ipairs(service.effects) do
        local buyerType=next(effect.subject.buildings)
        local buyer=buyerType and GameInfo.Buildings[buyerType]
        local host=buyer and GameInfo.Districts[buyer.PrereqDistrict]
        if q and host and host.DistrictType~='DISTRICT_CITY_CENTER' and not effect.subject.wonder then
            serviceHosts[q.Index]=serviceHosts[q.Index] or {}
            local stage=tonumber(service.stage)
            serviceHosts[q.Index][host.Index]=math.min(stage,serviceHosts[q.Index][host.Index] or stage)
        end
    end
end

local patternKey='CSC_AI_LITE_SERVICE_SITE_RULE_'
local patternIds={}
for modifier in GameInfo.Modifiers() do
    local id=modifier.ModifierId
    if id:sub(1,20)=='CSC_AI_SERVICE_SITE_' then patternIds[DB.MakeHash(id)]=id end
end
local function publishCustomerPattern(city,center,pid,host,pattern,target,turn)
    local wanted,hashes,keep={}, {},{}
    if pattern then
        for _,term in ipairs(pattern.terms) do
            local sign=term.negative and 'N_' or 'P_'
            local id='CSC_AI_SERVICE_SITE_'..host.DistrictType..'__'..sign..term.clue
            local hash=DB.MakeHash(id)
            if not patternIds[hash] then return publishCustomerPattern(city,center,pid) end
            wanted[#wanted+1]=id
            hashes[#hashes+1]=hash
            keep[id]=true
        end
    end
    local count=center:GetProperty(patternKey..'COUNT') or 0
    local same=count==#wanted
    for i=1,count do
        local hash=center:GetProperty(patternKey..i)
        if hash~=hashes[i] then same=false end
        local old=patternIds[hash]
        if old and not keep[old] then center:SetProperty(old,0) end
        if i>#wanted then center:SetProperty(patternKey..i,nil) end
    end
    if same then return end
    for i,id in ipairs(wanted) do
        if not city:GetProperty(id..'_BOUND') then
            city:AttachModifierByID(id)
            city:SetProperty(id..'_BOUND',1)
        end
        center:SetProperty(id,1)
        center:SetProperty(patternKey..i,hashes[i])
    end
    center:SetProperty(patternKey..'COUNT',#wanted>0 and #wanted or nil)
    if #wanted>0 then
        center:SetProperty('CSC_AI_LOCAL_CUE_OWNER',pid)
        print('CSC_LITE_SERVICE_SITE_PATTERN',turn,pid,city:GetID(),host.DistrictType,target,
            pattern.gain,table.concat(wanted,','))
    end
end

-- Separate IDs let a signed bundle and a single hint clear independently.
-- Single hints have first refusal; city transfer uses the normal cleanup.
local previousClear=servicePolicy.clear
function servicePolicy.clear(city,center)
    publishCustomerPattern(city,center,city:GetOwner())
    previousClear(city,center)
end

local function customerPatternPlan(city,pid,snapshot,plans)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.GetDistrictAdjacency or not ui.CanProduceItem then return end
    local districts=city:GetDistricts()
    local desired,reserved={},{}
    for _,plot in pairs(plans) do reserved[plot]=true end
    for ix,hosts in pairs(serviceHosts) do
        local profile=profiles[ix]
        local q=districts:GetDistrict(ix)
        local built=q and q:IsComplete() and not q:IsPillaged()
        local site=built and Map.GetPlot(q:GetX(),q:GetY()) or plans[ix] and Map.GetPlotByIndex(plans[ix])
        if site and profile then
            local ring=inspectRing(site,profile,pid,snapshot,false)
            if ring.base>0 then
                for host,stage in pairs(hosts) do
                    if stage<4 or ring.spec>0 then
                        local sites=desired[host] or {}
                        local priority=(built and 4 or 0)+(ring.baseWorking>0 and 2 or 1)
                        for plot in pairs(ring.open) do
                            if not reserved[plot] then sites[plot]=math.max(priority,sites[plot] or 0) end
                        end
                        desired[host]=sites
                    end
                end
            end
        end
    end

    if not next(desired) then return end
    local best
    local cid=city:GetID()
    for host in GameInfo.Districts() do
        local sites=desired[host.Index] or desired[replacements[host.Index]]
        if sites and next(sites) and not districts:HasDistrict(host.Index)
                and canCityProduce(ui,snapshot,pid,cid,host.Hash) then
            local rows={}
            for group,list in ipairs({snapshot.candidates,snapshot.frontier,snapshot.coastalFrontier}) do
                for _,site in ipairs(list) do
                    if canSiteHost(site,host.Index,pid,cid) then
                        local geo=site.geometry or geometry(site,pid,snapshot.visibleResources)
                        site.geometry=geo
                        -- Treat every deposit as protected even when unused.
                        -- Never publish a positive pattern at a material tile
                        -- or at a different future Quarter's planned plot.
                        local safe=group==1 and site.plot:GetResourceType()<0 and not reserved[site.index]
                        local row={geometry=geo,owned=group==1,priority=safe and geo.known and sites[site.index]}
                        rows[#rows+1]=row
                    end
                end
            end
            for _,target in ipairs(rows) do
                if target.priority and (not best or target.priority>=best.rank) then
                    local yields=ordinaryAdjacency(target,ui,pid,cid,host.Index)
                    local competitive=yields~=nil and yields~=false
                    if competitive then
                        for _,row in ipairs(rows) do
                            local other=ordinaryAdjacency(row,ui,pid,cid,host.Index)
                            local dominates,strict=false,false
                            if other then dominates,strict=noWorse(yields,other) end
                            row.protect=not (dominates and strict)
                            -- Leave a truly stronger owned site to its
                            -- ordinary decision. Missing stock data also
                            -- withholds the pattern for that comparison.
                            if row.owned and row~=target then
                                if not other then competitive=false;break end
                                local better,strictly=noWorse(other,yields)
                                if better and strictly then competitive=false;break end
                            end
                        end
                    end
                    local pattern=competitive and solveCustomerPattern(rows,target)
                    if pattern and (not best or target.priority>best.rank or
                            #pattern.terms<#best.pattern.terms or
                            (#pattern.terms==#best.pattern.terms and host.Index<best.host.Index)) then
                        best={host=host,pattern=pattern,target=target.geometry.index,rank=target.priority}
                    end
                end
            end
        end
    end
    return best
end

local previousReview=servicePolicy.review
function servicePolicy.review(city,center,pid,turn,snapshot,plans)
    previousReview(city,center,pid,turn,snapshot,plans)
    local fixture=serviceCustomerTrial
    local eligible=not fixture or (pid==fixture.player and city:GetID()==fixture.city
        and turn>=fixture.first and turn<=fixture.last)
    local best=eligible and not center:GetProperty(key) and customerPatternPlan(city,pid,snapshot,plans)
    if best then publishCustomerPattern(city,center,pid,best.host,best.pattern,best.target,turn)
    else publishCustomerPattern(city,center,pid) end
end
print('CSC_LITE_SERVICE_CUSTOMER_PATTERN_READY')
