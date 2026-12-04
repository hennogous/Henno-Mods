-- Fallback for an ordinary district that can complete a mapped Service.
-- Reuse the stock geometry and priority from city review. The extra pattern
-- can give a safe owned site up to three private adjacency units. The optional
-- group search can reward several linked sites, subject to their own caps.
-- Ordinary alternatives outside the linked set receive no positive change.
local function solveCustomerPattern(sites,target,allowed)
    allowed=allowed or {}
    local rows={}
    for _,row in ipairs(sites) do
        rows[#rows+1]=row
        -- Native generic district adjacency only counts for a plot the
        -- evaluated player owns. Check frontier plots both before and after
        -- acquisition so a cancellation stays safe in either state.
        if row.frontier then
            rows[#rows+1]={geometry=row.geometry,protect=row.protect,districtGateClosed=true}
        end
    end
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
    local positives={}
    for _,clue in ipairs(clues) do
        positives[#positives+1]={clue=clue,negative=false,tiles=1}
        if target.geometry.clues[clue]>=2 and clue~='RIVER' then
            positives[#positives+1]={clue=clue,negative=false,tiles=2}
        end
    end

    local function clueCount(row,clue,includeUnknown)
        if row.districtGateClosed and clue=='ANY_DISTRICT' then return 0 end
        local known=row.geometry.clues[clue] or 0
        -- Each descriptor truncates its contribution on its own. Unknown
        -- neighbors can match anything other than the footprint's river flag.
        local unknown=includeUnknown and clue~='RIVER' and row.geometry.unknown or 0
        return known+unknown
    end

    local function positiveScore(row,term,includeUnknown)
        if not term then return 0 end
        return math.floor(clueCount(row,term.clue,includeUnknown)/term.tiles)
    end

    local function excess(row,score)
        if row==target then return 0 end
        return math.max(0,score-(allowed[row] or 0))
    end

    local best
    local function consider(first,second)
        local gain=positiveScore(target,first)+positiveScore(target,second)
        if gain>(allowed[target] or 3) then return end
        local terms={first}
        if second then terms[#terms+1]=second end
        local scores,minimum={},{}
        for i,row in ipairs(rows) do
            scores[i]=positiveScore(row,first,true)+positiveScore(row,second,true)
            minimum[i]=positiveScore(row,first)+positiveScore(row,second)
        end
        local selected={}
        for attempt=1,3 do
            local spill=0
            for i,row in ipairs(rows) do
                spill=spill+excess(row,scores[i])
            end
            if spill==0 then
                -- A two-point signal is meaningful next to the standing
                -- one-point private bonus. Use fewer records within that
                -- band, then the smaller lift on an exact tie.
                local band=math.min(gain,2)
                if not best or band>best.band or (band==best.band and
                        (#terms<#best.terms or (#terms==#best.terms and gain<best.gain))) then
                    best={terms=terms,gain=gain,band=band}
                end
                return
            end
            if attempt==3 then return end
            local choice,benefit=nil,0
            for _,clue in ipairs(negatives) do
                if not selected[clue] then
                    local sum,safe=0,true
                    for i,row in ipairs(rows) do
                        local count=clueCount(row,clue)
                        if (row.protect or allowed[row]) and minimum[i]-clueCount(row,clue,true)<0 then
                            safe=false;break
                        end
                        if count>0 then
                            sum=sum+math.min(count,excess(row,scores[i]))
                        end
                    end
                    if safe and sum>benefit then choice,benefit=clue,sum end
                end
            end
            if not choice then return end
            terms[#terms+1]={clue=choice,negative=true,tiles=1}
            selected[choice]=true
            for i,row in ipairs(rows) do
                scores[i]=scores[i]-clueCount(row,choice)
                minimum[i]=minimum[i]-clueCount(row,choice,true)
            end
        end
    end
    for i,first in ipairs(positives) do
        consider(first)
        for j=i+1,#positives do
            local second=positives[j]
            if first.clue~=second.clue then consider(first,second) end
        end
    end
    return best
end

local function solveLinkedCustomerSites(rows,target,host,pid,snapshot,cache)
    local allowed={}
    local alternatives=0
    for _,row in ipairs(rows) do
        -- Priority comes from this host's own Service-compatible neighboring
        -- Quarter and supply. Site selection has already excluded deposits,
        -- reserved Quarter footprints, unowned plots and fog from this set.
        if row.priority and row.priority>=target.priority then
            local cap=siteAllowance(row.site.plot,host.Index,pid,snapshot,cache)
            if cap>0 then
                allowed[row]=cap
                if row~=target then alternatives=alternatives+1 end
            end
        end
    end
    if allowed[target] and alternatives>0 then return solveCustomerPattern(rows,target,allowed) end
end

local function makeWeightedCustomerSolver(rows,host)
    local seen,maxMatches={},{}
    for _,row in ipairs(rows) do
        if not row.geometry.known then return nil,0,0 end
        for clue,n in pairs(row.geometry.clues) do
            -- Terrain and feature counts retain the same meaning after a
            -- frontier purchase. Generic district counts do not (AI-N176).
            if clue:sub(1,8)=='TERRAIN_' or clue:sub(1,8)=='FEATURE_' then
                maxMatches[clue]=math.max(maxMatches[clue] or 0,n)
            end
        end
    end
    local clues,terms,bytes={},{},{}
    for clue in pairs(maxMatches) do clues[#clues+1]=clue end
    table.sort(clues)
    for _,clue in ipairs(clues) do
        for tiles=1,math.min(4,maxMatches[clue]) do
            for i,row in ipairs(rows) do bytes[i]=math.floor((row.geometry.clues[clue] or 0)/tiles) end
            local vector=string.char(unpack(bytes))
            if not seen[vector] then
                seen[vector]=true
                terms[#terms+1]={clue=clue,tiles=tiles,vector=vector}
                -- With up to 30 unique terms, the lookup examines at most
                -- 4,526 subsets including the empty one. Decline denser reviews.
                if #terms>30 then return nil,#terms,0 end
            end
        end
    end

    local function add(left,right)
        for i=1,#rows do bytes[i]=left:byte(i)+right:byte(i) end
        return string.char(unpack(bytes))
    end
    local choices,byVector={},{}
    local attempts=0
    local function save(vector,first,second,third)
        attempts=attempts+1
        if byVector[vector] then return end
        local combo={first,second,third,vector=vector}
        byVector[vector]=combo
        choices[#choices+1]=combo
    end
    -- Search a pair of small sums rather than all six-term signed patterns.
    -- Each byte stores an already rounded integer contribution, <=18.
    -- Ascending size and clue order retain a stable shortest representative.
    save(string.rep(string.char(0),#rows))
    for _,one in ipairs(terms) do save(one.vector,one) end
    for i,one in ipairs(terms) do
        for j=i+1,#terms do
            local two=terms[j]
            save(add(one.vector,two.vector),one,two)
        end
    end
    for i,one in ipairs(terms) do
        for j=i+1,#terms do
            local two=terms[j]
            local pair=add(one.vector,two.vector)
            for k=j+1,#terms do
                local three=terms[k]
                save(add(pair,three.vector),one,two,three)
            end
        end
    end

    local rowIndex={}
    for i,row in ipairs(rows) do rowIndex[row]=i end
    return function(target)
        local offset=rowIndex[target]
        local positive,negative,count=nil,nil,7
        for _,combo in ipairs(choices) do
            if #combo>=count then break end
            local gain=combo.vector:byte(offset)
            if gain>0 then
                local required=combo.vector:sub(1,offset-1)..string.char(gain-1)..combo.vector:sub(offset+1)
                local subtract=byVector[required]
                if subtract and #combo+#subtract<count then
                    positive,negative,count=combo,subtract,#combo+#subtract
                end
            end
        end
        if not positive then return end
        local rules={}
        for _,sign in ipairs({'P_','N_'}) do
            local combo=sign=='P_' and positive or negative
            for _,term in ipairs(combo) do
                local id='CSC_AI_SERVICE_SITE_WEIGHTED_'..host..'__'..sign..term.clue..'_AT_'..term.tiles
                rules[#rules+1]={id=id,clue=term.clue,negative=sign=='N_',tiles=term.tiles}
            end
        end
        return {terms=rules,gain=1}
    end,#terms,attempts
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

local doseTerms={}
if serviceCustomerDose then
    -- Read the diagnostic rules from the loaded DB. Keeping the simulation
    -- on the same Amount and TilesRequired as the native rules lets this
    -- probe withdraw if an improvement, adjacency or ownership changed.
    local arguments={}
    for row in GameInfo.ModifierArguments() do
        if row.ModifierId:sub(1,25)=='CSC_AI_SERVICE_SITE_DOSE_' then
            local values=arguments[row.ModifierId] or {}
            values[row.Name]=row.Value
            arguments[row.ModifierId]=values
        end
    end
    for id,values in pairs(arguments) do
        local clue=values.TerrainType or values.FeatureType
        local amount=tonumber(values.Amount)
        if clue and (amount==1 or amount==-1) then
            doseTerms[#doseTerms+1]={id=id,clue=clue,negative=amount==-1,
                tiles=tonumber(values.TilesRequired) or 1}
        end
    end
    table.sort(doseTerms,function(left,right) return left.id<right.id end)
end

local function solveDumbartonDose(rows,target,host)
    if host.DistrictType~='DISTRICT_HOLY_SITE' or target.geometry.index~=1362 or #doseTerms~=6 then return end
    -- The diagnostic uses only terrain and feature counts, whose explicit
    -- preview has no generic-district ownership gate. Require a zero net
    -- effect on every known alternative and abstain on any unseen ring.
    for _,row in ipairs(rows) do
        if not row.geometry.known then return end
        local raw=0
        for _,term in ipairs(doseTerms) do
            local units=math.floor((row.geometry.clues[term.clue] or 0)/term.tiles)
            raw=raw+(term.negative and -units or units)
        end
        if raw~=(row==target and 1 or 0) then return end
    end
    -- One raw diagnostic yield has DefaultValue 6. The native AI scales it
    -- after rounding each geometry descriptor, then applies strategy weight.
    return {terms=doseTerms,gain=1}
end

local function publishCustomerPattern(city,center,pid,host,pattern,target,turn)
    local wanted,hashes,keep={}, {},{}
    if pattern then
        for _,term in ipairs(pattern.terms) do
            local sign=term.negative and 'N_' or 'P_'
            local id=term.id or ('CSC_AI_SERVICE_SITE_'..host.DistrictType..'__'..sign..term.clue
                       ..(term.tiles>1 and '_AT_'..term.tiles or ''))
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

local function addCustomerSites(desired,ix,quarterSite,built,pid,snapshot,reserved)
    local profile=profiles[ix]
    if not quarterSite or not profile then return end
    local ring=inspectRing(quarterSite,profile,pid,snapshot,false)
    if ring.base==0 then return end
    for host,stage in pairs(serviceHosts[ix]) do
        if stage<4 or ring.spec>0 then
            local working=ring.baseWorking>0 and (stage<4 or ring.specWorking>0)
            local priority=(built and 4 or 0)+(working and 2 or 1)
            local sites=desired[host] or {}
            for plot in pairs(ring.open) do
                if not reserved[plot] then sites[plot]=math.max(priority,sites[plot] or 0) end
            end
            desired[host]=sites
        end
    end
end

local function visitNeighboringQuarters(sites,pid,buyerID,reserved,visit)
    local checked={}
    for _,site in ipairs(sites) do
        local plot=site.plot
        if plot:GetResourceType()<0 and not reserved[site.index] then
            for direction=0,5 do
                local q=Map.GetAdjacentPlot(plot:GetX(),plot:GetY(),direction)
                local ix=q and q:GetDistrictType()
                if serviceHosts[ix] and q:GetOwner()==pid then
                    local index=q:GetIndex()
                    if not checked[index] then
                        checked[index]=true
                        local seller=Cities.GetPlotPurchaseCity(q)
                        local district=seller and seller:GetID()~=buyerID and seller:GetDistricts():GetDistrict(ix)
                        if district and district:IsComplete() and not district:IsPillaged()
                                and district:GetX()==q:GetX() and district:GetY()==q:GetY() then
                            visit(ix,q)
                        end
                    end
                end
            end
        end
    end
end

local function customerPatternPlan(city,pid,snapshot,plans)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.GetDistrictAdjacency or not ui.CanProduceItem then return end
    local districts=city:GetDistricts()
    local desired,reserved={},{}
    for _,plot in pairs(plans) do reserved[plot]=true end
    for ix in pairs(serviceHosts) do
        local q=districts:GetDistrict(ix)
        local built=q and q:IsComplete() and not q:IsPillaged()
        local site=built and Map.GetPlot(q:GetX(),q:GetY()) or plans[ix] and Map.GetPlotByIndex(plans[ix])
        addCustomerSites(desired,ix,site,built,pid,snapshot,reserved)
    end

    -- A customer can buy from the same owner's Quarter across a city boundary.
    -- Look from this city's safe footprints; each can only touch six plots.
    -- Material checks and legal-site screening still run before publication.
    -- The review holds no cross-city plan or cache beyond this observation.
    local cid=city:GetID()
    if serviceCustomerNeighboringQuarters then
        visitNeighboringQuarters(snapshot.candidates,pid,cid,reserved,function(ix,q)
            addCustomerSites(desired,ix,q,true,pid,snapshot,reserved)
            if serviceCustomerTrial then
                print('CSC_LITE_SERVICE_SITE_NEIGHBOR',Game.GetCurrentGameTurn(),pid,cid,q:GetIndex())
            end
        end)
    end
    if not next(desired) then return end
    local best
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
                        local row={geometry=geo,site=site,owned=group==1,frontier=group~=1,
                            priority=safe and geo.known and sites[site.index]}
                        rows[#rows+1]=row
                    end
                end
            end
            -- The same legal host and city can compare several Quarter links.
            -- Share the ready-seller facts only inside this host's review.
            local readySellers=serviceCustomerLinkedGroup and {}
            local weightedSolver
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
                    local pattern
                    if competitive then
                        if serviceCustomerDose then pattern=solveDumbartonDose(rows,target,host)
                        else
                            pattern=solveCustomerPattern(rows,target)
                            if not pattern and serviceCustomerLinkedGroup then
                                -- Keep the verified single-site preference.
                                -- Relax only the target set, with the original
                                -- local private cap and stock comparison intact.
                                pattern=solveLinkedCustomerSites(rows,target,host,pid,snapshot,readySellers)
                            end
                            if not pattern and serviceCustomerWeighted and target.priority>=6 then
                                -- This higher weight is for a completed and
                                -- working supplier. Search once per host using
                                -- every surveyed alternative, including frontier.
                                if weightedSolver==nil then
                                    local solve,terms,attempts=makeWeightedCustomerSolver(rows,host.DistrictType)
                                    weightedSolver=solve or false
                                    print('CSC_LITE_WEIGHTED_SITE_SEARCH',Game.GetCurrentGameTurn(),pid,cid,
                                        host.DistrictType,terms,attempts)
                                end
                                pattern=weightedSolver and weightedSolver(target)
                            end
                        end
                    end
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
if serviceCustomerTrial then
    local pairsFound={}
    for quarter,hosts in pairs(serviceHosts) do
        for host,stage in pairs(hosts) do
            pairsFound[#pairsFound+1]=GameInfo.Districts[quarter].DistrictType..':'
                ..GameInfo.Districts[host].DistrictType..':'..stage
        end
    end
    table.sort(pairsFound)
    print('CSC_LITE_SERVICE_SITE_CATALOGUE',table.concat(pairsFound,','))
end
