-- Shared AI Lite planner. A city survey reads revealed geography, supply
-- and actual building partners, then publishes private site clues, local
-- building forecasts and expiring player preferences. Civ chooses orders.
-- When the Workshop planner is active it can place foundations directly.
-- The database selects one profile for this map. CE does not alter it.
-- Keep all writes behind positive single-player and original AI seat checks.
--
-- Start at reviewPlayer for timing. reviewCity ranks Quarter sites and
-- checks which layout fits. servicePolicy.review gathers investments
-- before pricing a customer footprint. Both it and the cheaper building
-- review use reviewIndustry below. Only the publisher sees the final
-- building slots, after the existing exchanges have had first choice.
local function enabled(name)
    local query=GameConfiguration and GameConfiguration[name]
    return type(query)=='function' and query()==true
end
if enabled('IsAnyMultiplayer') or enabled('IsHotseat') then
    print('CSC_LITE_SKIP multiplayer')
    return
end
-- ModInUse loads the compatibility marker before the common database.
-- The SQL checks the Workshop's planner option once. An empty catalogue
-- means the user switched the planner off. A missing table on an older
-- install also leaves the ordinary connector alone.
if not GameInfo.CSC_AI_LiteProfile or not GameInfo.CSC_AI_LightInvestments
        or not GameInfo.CSC_AI_LightSupply then return end
local workshop
for row in GameInfo.CSC_AI_LiteProfile() do workshop=tonumber(row.Workshop) end
if workshop~=0 and workshop~=1 then return end
print(workshop==1 and 'CSC_LITE_WORKSHOP_START' or 'CSC_LITE_STANDALONE_START')

-- Keep the benchmark's detailed event stream out of normal Lua.log.
-- This switch only controls messages in this file. Errors stay visible.
local traceLite = false
local logLite = print
local function print(event, ...)
    if traceLite or event == 'CSC_LOCAL_CUE_FAULT' then logLite(event, ...) end
end

-- Customer and guard modifiers stay attached when a city changes plans.
-- Preserve the planner's named flags and saved slot hashes. Civ reads the
-- much smaller shared property dictionary generated in CSC_Q_ALL_AI_Lite.
-- The two paths meet here so an old save can still identify every clue.
local siteGates = {}
do
    local codes = {}
    if GameInfo.CSC_AI_LiteGateCodes then
        for row in GameInfo.CSC_AI_LiteGateCodes() do codes[row.Rule] = row.Code end
    end

    local function changeGates(center,code,delta)
        if code < 0 then
            -- One guard per district. A district owns its blocks of 1,000
            -- clues. All three digits have to agree, including leading zeroes.
            local n = -1-code
            local prefix = 'CSC_AL_G'..math.floor(n/1000)..'_'
            for position=0,2 do
                center:SetProperty(prefix..position..'_'..(n%10),delta>0 and 1 or 0)
                n = math.floor(n/10)
            end
        else
            -- Each line has eight points, any two share at most one. Even
            -- seven simultaneous clues cannot turn on an eighth by accident.
            -- Count users of a point so withdrawing a term never disables
            -- another term that shares that point. All eight checks in each
            -- native set test PropertyMinimum=1.
            local prefix = 'CSC_AL_C'..math.floor(code/94249)..'_'
            local intercept,slope = code%307, math.floor(code/307)%307
            for x=0,7 do
                local point = prefix..x..'_'..((intercept+slope*x)%307)
                local users = (center:GetProperty(point) or 0)+delta
                center:SetProperty(point,math.max(0,users))
            end
        end
    end

    -- The saved code lets us undo a previous catalogue's coordinates even
    -- when a mod update removes a clue or changes its position in SQL order.
    -- The caller withdraws losing terms before publishing replacements.
    function siteGates.set(center,id,value)
        -- Even the saved bookkeeping shares the City Center's property
        -- channel with native modifiers. A retained term already owns all
        -- its points. Only a transition should publish the named flag.
        if center:GetProperty(id)==value then return end
        local code = codes[id]
        if code then
            local key = 'CSC_AL_CODE_'..DB.MakeHash(id)
            changeGates(center,code,value==1 and 1 or -1)
            center:SetProperty(key,value==1 and code or nil)
        end
        center:SetProperty(id,value)
    end

    function siteGates.restore(center,saved)
        -- Visit only the saved hint, pattern and guard slots once at load.
        -- Retire every changed code first. A normal reload writes nothing.
        local pending = {}
        for _,entry in ipairs(saved) do
            local key = 'CSC_AL_CODE_'..entry.hash
            local old = center:GetProperty(key)
            local current = entry.id and center:GetProperty(entry.id)==1 and codes[entry.id] or nil
            if old~=current then
                if old then changeGates(center,old,-1) end
                center:SetProperty(key,current)
                if current then pending[#pending+1]=current end
            end
        end
        for _,code in ipairs(pending) do changeGates(center,code,1) end
    end
end

do
-- The map supplies sites. The loaded material tags include mapped
-- resources contributed by other mods as well as CSC's own deposits.
local pairPolicy -- City-specific Quarter siting and supplier protection.
local servicePolicy -- Production preferences and customer siting.
local profiles, tags = {}, {}
for row in GameInfo.CSC_QuarterMaterialAdjacencyConfig() do
    local district = GameInfo.Districts["DISTRICT_CSC_" .. row.QuarterKey .. "_QUARTER"]
    local tag = "CLASS_CSC_" .. row.QuarterKey .. "_BASE"
    if district and row.SourceTag == tag and row.SourceFilter == ''
            and row.AdjacencyType == 'FROM_RINGS_TYPETAG_RESOURCE' and not profiles[district.Index] then
        local profile = {district=district, resources={}, specialty={}, customers={}, coastal=false}
        profiles[district.Index] = profile
        tags[tag] = profile.resources
        tags["CLASS_CSC_" .. row.QuarterKey .. "_SPEC"] = profile.specialty
    end
end
for row in GameInfo.TypeTags() do
    local class, resource = tags[row.Tag], GameInfo.Resources[row.Type]
    if class and resource then class[resource.Index] = resource end
end
local function flag(value) return value == true or tonumber(value) == 1 end

-- CanHaveDistrict accepts shallow lake water. The stock AI then values a
-- Coast district there at -9,999 before reading adjacency (AI-N201).
-- Filter new plans at both ends of a layout, including unique districts.
-- Leave existing lake customers and the Workshop foundation path alone.
local seaOnly={}
if workshop==0 then
    for d in GameInfo.Districts() do
        if flag(d.Coast) then seaOnly[d.Index]=true end
    end
end
local function canPlanPlot(plot,district,pid,cid)
    if not plot:CanHaveDistrict(district,pid,cid) then return false end
    return not seaOnly[district] or not plot:IsLake()
end

-- Candidate records belong to one synchronous review of one city's sites.
-- Quarter, customer and protection passes can ask about the same footprint.
-- Neither district legality nor production eligibility needs a second native
-- read during that review. Discard both caches before the next city or turn.
local function canSiteHost(site,district,pid,cid)
    site.legal=site.legal or {}
    if site.legal[district]==nil then
        site.legal[district]=canPlanPlot(site.plot,district,pid,cid)
    end
    return site.legal[district]
end
local function canCityProduce(ui,snapshot,pid,cid,item)
    -- A neighboring customer can belong to a different city of this player.
    -- Include the actual queue owner so its result cannot leak to this city.
    snapshot.queues=snapshot.queues or {}
    local byItem=snapshot.queues[cid] or {}
    snapshot.queues[cid]=byItem
    if byItem[item]==nil then byItem[item]=ui.CanProduceItem(pid,cid,item)==true end
    return byItem[item]
end
for row in GameInfo.CSC_QuarterCustomerBuildings() do
    local quarter = GameInfo.Districts["DISTRICT_CSC_" .. row.QuarterKey .. "_QUARTER"]
    local customer = GameInfo.Districts[row.DistrictType]
    local profile = quarter and profiles[quarter.Index]
    if profile and customer and row.ProducerStage == 2 then
        profile.customers[customer.Index] = true
        profile.coastal = profile.coastal or flag(customer.Coast)
    end
end
for row in GameInfo.DistrictReplaces() do
    local parent = GameInfo.Districts[row.ReplacesDistrictType]
    local replacement = GameInfo.Districts[row.CivUniqueDistrictType]
    if parent and replacement then
        for _, profile in pairs(profiles) do
            if profile.customers[parent.Index] then profile.customers[replacement.Index] = true end
        end
    end
end

-- Each review has one snapshot shared by every missing Quarter type. Query
-- legal placement per district; read a candidate's six neighbors only once.
-- Discard the snapshot after the pass so an ownership or supplier change is
-- visible on the next review without a separate map-invalidation system.
local function citySites(city, player)
    local snapshot = {candidates={}, frontier={}, coastalFrontier={}, visibleResources={}}
    local x, y, id = city:GetX(), city:GetY(), city:GetID()
    for dy = -3, 3 do
        for dx = -3, 3 do
            local p = Map.GetPlotXYWithRangeCheck(x, y, dx, dy, 3)
            if p and p:GetOwner() == player and p:GetDistrictType() < 0 then
                local owner = Cities.GetPlotPurchaseCity(p)
                if owner and owner:GetID() == id then
                    snapshot.candidates[#snapshot.candidates+1] = {plot=p, index=p:GetIndex()}
                end
            elseif pairPolicy and pairPolicy.guardFrontier and p and p:GetOwner()<0
                    and PlayersVisibility[player]:IsRevealed(p:GetX(),p:GetY())
                    and p:GetDistrictType()<0 and not p:IsImpassable() then
                -- A deposit on this land does not yet supply a Quarter. The
                -- footprint itself can, however, compete before the next review.
                if not p:IsWater() then
                    snapshot.frontier[#snapshot.frontier+1] = {plot=p,index=p:GetIndex()}
                elseif servicePolicy then
                    snapshot.coastalFrontier[#snapshot.coastalFrontier+1] = {plot=p,index=p:GetIndex()}
                end
            end
        end
    end
    table.sort(snapshot.candidates,function(a,b) return a.index < b.index end)
    return snapshot
end

local function visibleResource(player, id, cache)
    if id < 0 then return false end
    if cache[id] == nil then
        local resource = GameInfo.Resources[id]
        local tech = resource.PrereqTech and GameInfo.Technologies[resource.PrereqTech]
        local civic = resource.PrereqCivic and GameInfo.Civics[resource.PrereqCivic]
        cache[id] = (not tech or player:GetTechs():HasTech(tech.Index))
            and (not civic or player:GetCulture():HasCivic(civic.Index))
    end
    return cache[id]
end

-- AI-N204. Plot:GetDistrictType sees a foundation. The generic native
-- adjacency counts it only after completion, for the same owner, and
-- excludes InternalOnly districts. Keep both bounds for signed clues.
-- A pure deduction can be ready before completion. Cancellation on a
-- rival site needs a contribution that is available now.
-- Share one read per district plot in this city survey. The resource
-- cache uses numeric resource indices, so the named field is separate.
local function districtClue(g,near,district,owner,player,cache)
    if workshop==0 then
        if owner~=player then return end
        local def=GameInfo.Districts[district]
        if def and flag(def.InternalOnly) then return end
        local known=cache.completedDistricts
        if not known then known={};cache.completedDistricts=known end
        local index=near:GetIndex()
        if known[index]==nil then
            local districts=Players[player]:GetDistricts()
            local d=districts and districts:FindID(near:GetDistrictID())
            known[index]=d and d:IsComplete() or false
        end
        if not known[index] then g.pendingDistricts=(g.pendingDistricts or 0)+1 end
    end
    g.clues.ANY_DISTRICT=(g.clues.ANY_DISTRICT or 0)+1
end

local function geometry(site, player, cache)
    local g = {count={}, materials={}, districts={}, openOwned={}, clearCoast=false, known=true, unknown=0, neighbors=0}
    local x, y = site.plot:GetX(), site.plot:GetY()
    if pairPolicy and pairPolicy.vocabulary then
        g.clues={}
        if site.plot:IsRiver() then g.clues.RIVER=1 end
        g.index=site.index
    end
    local actor, vision = Players[player], PlayersVisibility[player]
    for direction = 0, 5 do
        local near = Map.GetAdjacentPlot(x,y,direction)
        if near then g.neighbors=g.neighbors+1 end
        if near and not vision:IsRevealed(near:GetX(),near:GetY()) then
            g.known = false
            g.unknown=g.unknown+1
        elseif near then
            local key = GameInfo.Terrains[near:GetTerrainType()].TerrainType
            g.count[key] = (g.count[key] or 0) + 1
            local owner, district, resource = near:GetOwner(), near:GetDistrictType(), near:GetResourceType()
            if g.clues then
                g.clues[key]=g.count[key]
                local feature=GameInfo.Features[near:GetFeatureType()]
                local imp=GameInfo.Improvements[near:GetImprovementType()]
                if feature then
                    local f=feature.FeatureType
                    g.clues[f]=(g.clues[f] or 0)+1
                end
                if imp then
                    local i=imp.ImprovementType
                    g.clues[i]=(g.clues[i] or 0)+1
                end
                if district>=0 then districtClue(g,near,district,owner,player,cache) end
            end
            if owner == player and district >= 0 then
                g.districts[#g.districts+1] = district
            elseif owner == player then
                if visibleResource(actor,resource,cache) then
                    g.materials[#g.materials+1] = {id=resource,terrain=key,plot=near}
                else
                    g.openOwned[#g.openOwned+1]=near
                end
            end
            -- A visible frontier input can arrive through border growth.
            -- Keep it separate from current supply: it earns no adjacency,
            -- Builder demand, exchange or buyer forecast until acquired.
            if workshop==0 and owner<0 and district<0 and resource>=0
                    and not near:IsImpassable() and visibleResource(actor,resource,cache) then
                g.unclaimed=g.unclaimed or {}
                g.unclaimed[#g.unclaimed+1]={id=resource,plot=near}
            end
            if key == 'TERRAIN_COAST' and district < 0 and (owner == player or owner < 0)
                    and near:GetFeatureType() < 0 and not visibleResource(actor,resource,cache)
                    and (workshop==1 or not near:IsLake()) then
                g.clearCoast = true
            end
        end
    end
    return g
end

local function ownedSites(city, player, profile, snapshot)
    local plots = {}
    for _, candidate in ipairs(snapshot.candidates) do
        if canSiteHost(candidate,profile.district.Index,player,city:GetID()) then
            local g = candidate.geometry or geometry(candidate,player,snapshot.visibleResources)
            candidate.geometry = g
            -- An unseen neighbor could make a material-free competitor reach
            -- the terrain cutoff. Defer this city's cue until the ring is known.
            -- Keep an incomplete survey distinct from a complete survey with
            -- zero Base sites. The citywide floor needs positive evidence
            -- that no owned footprint can use a Base material.
            if not g.known then return {incomplete=true} end
            local item = {plot=candidate.plot,count=g.count,geometry=g,materialTerrain={},baseCount=0,
                protected=snapshot.threats[candidate.index]~=nil,
                customerRank=profile.coastal and g.clearCoast and 1 or 0}
            for _, deposit in ipairs(g.materials) do
                if profile.resources[deposit.id] then
                    item.materialTerrain[deposit.terrain] = true
                    item.baseCount = item.baseCount + 1
                end
                if profile.specialty[deposit.id] then item.hasSpecialty = true end
            end
            for _, district in ipairs(g.districts) do
                if profile.customers[district] then item.customerRank = 2; break end
            end
            -- A free, revealed deposit on the city's workable frontier
            -- exempts this city from the harshest no-Base price. Still
            -- require owned supply for a positive proposal. A purchase
            -- or border change makes the city due for a new survey.
            if not plots.futureBase and not item.protected and g.unclaimed then
                for _,input in ipairs(g.unclaimed) do
                    if profile.resources[input.id] and Map.GetPlotDistance(city:GetX(),city:GetY(),
                            input.plot:GetX(),input.plot:GetY())<=3 then
                        plots.futureBase=true
                        break
                    end
                end
            end
            if servicePolicy then
                item.partnerValue=servicePolicy.partnerValue(candidate,profile,g,player,city,snapshot)
                if item.baseCount>0 and not item.protected then
                    servicePolicy.gradeQuarterLayout(item,profile,player,city,snapshot)
                end
            end
            plots[#plots+1] = item
        end
    end
    if pairPolicy and pairPolicy.guardFrontier then
        -- Unowned footprints only veto an unsafe terrain cue. They never
        -- nominate a target or trigger a land purchase. Include every revealed
        -- legal footprint within three even if acquiring it would take time.
        plots.frontierWeak={}
        if pairPolicy.vocabulary then plots.frontierAll={} end
        for _,candidate in ipairs(snapshot.frontier) do
            if canSiteHost(candidate,profile.district.Index,player,city:GetID()) then
                local g=candidate.geometry or geometry(candidate,player,snapshot.visibleResources)
                candidate.geometry=g
                local supplied=false
                for _,deposit in ipairs(g.materials) do
                    if profile.resources[deposit.id] then supplied=true; break end
                end
                if not supplied then plots.frontierWeak[#plots.frontierWeak+1]=g end
                if plots.frontierAll then
                    -- A second Quarter's cue must also be safe before any
                    -- land purchase. Its future customer has no secured
                    -- footprint on unowned land. Keep these rivals at zero.
                    plots.frontierAll[#plots.frontierAll+1]={geometry=g,supplied=supplied and not snapshot.hasQuarter}
                end
            end
        end
    end
    return plots
end

-- One vocabulary handles both profiles. Owned sites can earn a positive
-- cue. Unowned competitors can veto a clue that would also reward them.
pairPolicy = {guardFrontier=true, vocabulary=true}
local landscape = {}
for rule in GameInfo.CSC_AdjacencyRules() do
    local district = GameInfo.Districts[rule.DistrictType]
    if district and rule.YieldType == 'YIELD_PRODUCTION' then
        local spec = landscape[district.Index] or {}
        landscape[district.Index] = spec
        if rule.AdjacencyType == 'FROM_RIVER_CROSSING' then spec.river = rule.YieldChange end
        if rule.CustomAdjacentObject == 'IsHills' and rule.Rings == 0 then spec.hills = rule.YieldChange end
    end
end

local function rank(site, spec)
    if not next(site.materialTerrain) then return 0 end
    -- Prefer existing customers and workable later stages. Among comparable
    -- sites, compare the better river or hill payout because Mills exclude
    -- each other. These scores only order valid supplier layouts locally.
    local terrainValue = math.max(math.floor((spec.river or 0)*site.plot:GetRiverCrossingCount()),
                                 site.plot:IsHills() and spec.hills or 0)
    return 1 + 32*site.customerRank + 8*(site.hasSpecialty and 1 or 0)
           + 4*math.min(site.baseCount-1,1) + math.min(3,terrainValue) + (site.partnerValue or 0)
end

-- Each clue is a native adjacency rule on the city. Compose a signed
-- pattern that isolates a supplied footprint and leaves weak rivals at
-- zero or below. The city-wide floor is folded into the terrain weights.
local function family(key)
    return key:match('^[^_]+')
end

local function patternQuality(gain,flags,unique)
    return (unique and 10000 or 0)+100*math.min(12,gain)-4*flags-gain
end

-- A rival must remain safe even if no pending neighbor finishes before
-- the next nomination. A border purchase can only increase this count.
local function usableDeduction(row,clue,n)
    if clue~='ANY_DISTRICT' then return n end
    if row.frontier then return 0 end
    return n-(row.g.pendingDistricts or 0)
end

local function patternFor(rows,keys,target,positive,floor,hits,incumbent)
    local wanted=rows[target]
    local gain=6*hits-(floor and wanted.g.neighbors or 0)
    if gain<6 or gain>18 then return end
    -- On a revealed target the allowed deductions never change its gain.
    -- Even a unique match with zero deductions cannot beat this upper bound.
    -- Equal quality keeps the earlier pattern in the normal sorted search.
    if incumbent and wanted.g.unknown==0 then
        local minimumFlags=#positive+(floor and 1 or 0)
        local ceiling=patternQuality(gain,minimumFlags,true)
        if ceiling<=incumbent then return end
    end
    local scores,negative={},{}
    local used,families,missingFamilies={},{},0
    for _,k in ipairs(positive) do
        used[k]=true
        local f=family(k)
        if k~='RIVER' and not families[f] then families[f]=true;missingFamilies=missingFamilies+1 end
    end
    for i,s in ipairs(rows) do
        local counts=s.g.clues
        -- An unseen hex could have both a feature and an improvement, but
        -- cannot have two different terrains. River access is known on the
        -- candidate itself; it never contributes an unknown neighbor.
        local total=s.g.unknown*missingFamilies
        for _,k in ipairs(positive) do total=total+(counts[k] or 0) end
        scores[i]=6*total-(floor and s.g.neighbors or 0)
    end
    -- Add deductions only when they remove a specific rival's excess.
    -- The number of active flags follows the layout. Stop once all weak
    -- plots are safe and supplied rivals are below the intended site's gain.
    while true do
        local bad,margin,rival=0,100,-1
        for i,s in ipairs(rows) do
            if i~=target then
                if not s.supplied then bad=math.max(bad,scores[i]) end
                local lead=scores[target]-scores[i]
                if lead<margin then margin,rival=lead,s.g.index end
            end
        end
        if bad==0 and margin>0 then
            return {gain=scores[target],margin=margin,negative=negative,rival=rival}
        end
        -- Only a rival above its allowed score can benefit from a deduction.
        -- Visit that rival's actual clues once. Counts are small integers, so
        -- summing through the sparse table preserves each benefit exactly.
        local benefits={}
        for i,s in ipairs(rows) do
            if i~=target then
                local limit=s.supplied and scores[target]-1 or 0
                local excess=scores[i]-limit
                if excess>0 then
                    for k,n in pairs(s.g.clues) do
                        if not used[k] and not wanted.g.clues[k] then
                            local available=usableDeduction(s,k,n)
                            benefits[k]=(benefits[k] or 0)+math.min(6*available,excess)
                        end
                    end
                end
            end
        end
        -- Several clues can remove the same excess. Retain the original
        -- alphabetical tie-break independently of the table iteration order.
        local choice,most=nil,0
        for _,k in ipairs(keys) do
            local benefit=benefits[k] or 0
            if benefit>most then choice,most=k,benefit end
        end
        if not choice then
            if bad==0 and margin==0 then return {gain=scores[target],margin=margin,negative=negative,rival=rival} end
            return
        end
        used[choice]=true
        negative[#negative+1]=choice
        for i,s in ipairs(rows) do
            -- An owned rival may have justified this flag. A different,
            -- unowned rival still has to pass without the same deduction.
            scores[i]=scores[i]-6*usableDeduction(s,choice,s.g.clues[choice] or 0)
        end
    end
end

local function findCue(sites,profile)
    local rows,targets,seen,keys={},{},{},{}
    local function row(g,supplied)
        rows[#rows+1]={g=g,supplied=supplied}
        for k in pairs(g.clues) do seen[k]=true end
    end
    for _,s in ipairs(sites) do
        -- Keep protected sites in the rival set. Dropping one here could
        -- give it the same positive native clue as our preferred site.
        local supplied=s.baseCount>0 and not s.protected and not s.skipLayoutCue
        row(s.geometry,supplied)
        if supplied then
            targets[#targets+1]={index=#rows,value=rank(s,landscape[profile.district.Index] or {})}
        end
    end
    for _,s in ipairs(sites.frontierAll or {}) do
        row(s.geometry,s.supplied)
        -- AI-N176. Civ counts generic district adjacency only after this
        -- footprint belongs to the player. The higher rival score is the
        -- one after purchase for a reward and before purchase for a penalty.
        -- Keep the positive count, but never rely on a frontier deduction.
        -- The memo key already includes the owned/frontier boundary.
        rows[#rows].frontier=true
    end
    if #targets==0 then
        -- A site may have Base itself yet consume another Quarter's last
        -- supplier. With no safe supplied choice, leave the native bid
        -- alone. Reserve the general penalty for cities lacking Base.
        for _,s in ipairs(sites) do
            if s.baseCount>0 then return {floor=false},0 end
        end
        return {floor=true},0
    end
    for k in pairs(seen) do keys[#keys+1]=k end
    table.sort(keys)
    table.sort(targets,function(a,b)
        if a.value~=b.value then return a.value>b.value end
        return a.index<b.index
    end)
    local best
    for _,t in ipairs(targets) do
        if best and t.value<best.rank then break end
        local g=rows[t.index].g
        local candidates,positive={},{}
        -- Avoid quoting a different price before and after completion.
        for _,k in ipairs(keys) do
            if g.clues[k] and not (k=='ANY_DISTRICT' and g.pendingDistricts) then
                candidates[#candidates+1]=k
            end
        end
        -- Enumerate smaller combinations first. Four positive contributions
        -- already yield +18 even with the six-hex floor. More positive terms
        -- exceed the bid band; the number of useful deductions remains open.
        local function enumerate(start,remaining,hits)
            if remaining>0 then
                for j=start,#candidates-remaining+1 do
                    local k=candidates[j]
                    local nextHits=hits+g.clues[k]
                    if nextHits+remaining-1<=4 then
                        positive[#positive+1]=k
                        enumerate(j+1,remaining-1,nextHits)
                        positive[#positive]=nil
                    end
                end
            else
                for _,floor in ipairs({false,true}) do
                    local p=patternFor(rows,keys,t.index,positive,floor,hits,best and best.quality)
                    if p then
                        -- Prefer isolating the site, then reaching +12. Beyond
                        -- that use fewer flags and the smaller sufficient lift.
                        local n=#positive+#p.negative+(floor and 1 or 0)
                        local quality=patternQuality(p.gain,n,p.margin>0)
                        if not best or quality>best.quality then
                            local rules={}
                            for _,k in ipairs(positive) do rules[#rules+1]='P_'..k end
                            for _,k in ipairs(p.negative) do rules[#rules+1]='N_'..k end
                            best={floor=floor,rules=rules,target=g.index,gain=p.gain,margin=p.margin,rival=p.rival,
                                  rank=t.value,quality=quality}
                        end
                    end
                end
            end
        end
        for width=1,math.min(4,#candidates) do
            enumerate(1,width,0)
            if best and best.margin>0 and best.gain>=12 and #best.rules<=width then break end
        end
    end
    return best or {floor=false},#targets
end

-- City survey cache. Reuse an exhaustive vocabulary search only when its
-- ordered input rows are identical. The caller still surveys the city and
-- publishes the same native plot flags on the ordinary review schedule.
local vocabularyMemo = {}
local vocabularyHits, vocabularySearches, vocabularyReportedTurn = 0, 0, -1

local function searchRows(sites, profile)
    local rows = {}
    local function add(geometry, supplied, score)
        -- Keep only the facts read by findCue and its pattern scorer. The
        -- clue counts are immutable within the surveyed geometry. Retain
        -- no Plot or City objects across reviews, nor any live legality.
        rows[#rows+1] = {
            index=geometry.index, unknown=geometry.unknown, neighbors=geometry.neighbors,
            clues=geometry.clues, pendingDistricts=geometry.pendingDistricts, supplied=supplied, rank=score
        }
    end
    local quarterLandscape = landscape[profile.district.Index] or {}
    for _, site in ipairs(sites) do
        local supplied = site.baseCount > 0 and not site.protected and not site.skipLayoutCue
        -- A protected supplied site has a different no-target fallback
        -- from a barren site. A negative sentinel is never a target rank.
        add(site.geometry, supplied, supplied and rank(site,quarterLandscape)
            or (site.baseCount>0 and -1 or nil))
    end
    for _, site in ipairs(sites.frontierAll or {}) do
        add(site.geometry, site.supplied, nil)
    end
    return rows
end

local function sameSearchRows(left, right)
    if #left ~= #right then return false end
    for i, a in ipairs(left) do
        local b = right[i]
        if a.index ~= b.index or a.unknown ~= b.unknown or a.neighbors ~= b.neighbors
                or a.supplied ~= b.supplied or a.rank ~= b.rank or a.pendingDistricts~=b.pendingDistricts then return false end
        -- Presence matters in the selector. Check both directions so an
        -- added or removed clue invalidates the search even at equal counts.
        for key, count in pairs(a.clues) do
            if b.clues[key] ~= count then return false end
        end
        for key in pairs(b.clues) do
            if a.clues[key] == nil then return false end
        end
    end
    return true
end

local function memoizedCue(sites, city, player, profile, turn)
    local key = table.concat({player,city:GetID(),profile.district.Index},':')
    local previous = vocabularyMemo[key]
    local rows = searchRows(sites,profile)
    -- Owned rows can nominate a target. Frontier rows can veto one. Keep
    -- that boundary, even when both sets contain the same physical plots.
    if previous and previous.owned == #sites and sameSearchRows(rows,previous.rows) then
        vocabularyHits = vocabularyHits + 1
    else
        vocabularySearches = vocabularySearches + 1
        local cue, good = findCue(sites,profile)
        previous = {owned=#sites,rows=rows,cue=cue,good=good}
        vocabularyMemo[key] = previous
    end
    if turn % 25 == 0 and turn ~= vocabularyReportedTurn then
        vocabularyReportedTurn = turn
        print('CSC_VOCAB_MEMO',turn,vocabularyHits,vocabularySearches)
    end
    return previous.cue,previous.good
end

-- Civ retains each terrain binding after the price is withdrawn. A Quarter
-- can occupy any of the first three rings, so the fourth includes every
-- neighbor that could contribute a deduction. Cover even today's illegal
-- and foreign land. An unlock or tile transfer can make it eligible before
-- the next review. Only land Quarters use this shortlist.
-- Share the scan across Quarters in this review only (terrain can change).
local function floorTerrains(city,player,snapshot)
    if not snapshot then return end
    if snapshot.floorTerrains~=nil then return snapshot.floorTerrains end
    snapshot.floorTerrains=false
    local x,y=city:GetX(),city:GetY()
    local vision=PlayersVisibility[player]
    local present={}
    -- One unknown neighbor of a possible Quarter requires the full set.
    -- On coasts, the fourth ring often reaches beyond the water. A hidden
    -- hex out there cannot affect a land Quarter if every neighbor back
    -- towards the city is revealed water. Never inspect the hidden terrain
    -- itself. A single unseen or landward route cancels this shortcut.
    local function beyondWater(px,py)
        if Map.GetPlotDistance(x,y,px,py)~=4 then return false end
        local water=false
        for dir=0,5 do
            local near=Map.GetAdjacentPlot(px,py,dir)
            if near and Map.GetPlotDistance(x,y,near:GetX(),near:GetY())<=3 then
                if not vision:IsRevealed(near:GetX(),near:GetY()) or not near:IsWater() then return false end
                water=true
            end
        end
        return water
    end
    local offshore=0
    for dy=-4,4 do
        for dx=-4,4 do
            local p=Map.GetPlotXYWithRangeCheck(x,y,dx,dy,4)
            if p then
                if vision:IsRevealed(p:GetX(),p:GetY()) then
                    local terrain=GameInfo.Terrains[p:GetTerrainType()]
                    if not terrain then return end
                    present[terrain.TerrainType]=true
                elseif beyondWater(p:GetX(),p:GetY()) then
                    offshore=offshore+1
                else return end
            end
        end
    end
    if traceLite and offshore>0 then
        print('CSC_LITE_OFFSHORE',Game.GetCurrentGameTurn(),player,city:GetID(),offshore)
    end
    if next(present) then snapshot.floorTerrains=present end
    return snapshot.floorTerrains
end

function pairPolicy.choose(sites,city,player,profile,turn,snapshot)
    local cue,good
    if sites.incomplete then
        -- Withdrawal also closes any previously active target or citywide
        -- floor. The normal bounded review will try again after exploration.
        print('CSC_VOCAB_FOG_DEFERRED',turn,player,city:GetID(),profile.district.DistrictType)
        cue,good={floor=false},0
    else
        cue,good=memoizedCue(sites,city,player,profile,turn)
    end
    -- In standalone, use -4 per adjacent terrain only when every known
    -- option lacks Base. At -2, Roxburgh still started an unsupplied
    -- Quarter. The stronger rule changed its nomination. Preserve the
    -- original price if a border purchase could unlock a supplied site
    -- or its ring is partly hidden. The memo stores the spatial solution
    -- alone. Never change it when this review's frontier is different.
    if workshop==0 and cue.floor and not cue.target and not sites.futureBase and #sites>0 and sites.frontierAll
            and #sites.frontierAll==#sites.frontierWeak then
        local known=true
        for _,r in ipairs(sites.frontierAll) do
            if not r.geometry.known then known=false;break end
        end
        if known then
            cue={floor=true,noBase=true}
            print('CSC_LITE_NO_BASE',turn,player,city:GetID(),profile.district.DistrictType)
        end
    end
    local district=profile.district.DistrictType
    print('CSC_FLOOR_REVIEW',turn,player,city:GetID(),district,#sites,good,cue.floor,cue.target or -1,
          cue.rules and cue.rules[1] or '-')
    if sites.frontierWeak then
        print('CSC_FRONTIER_REVIEW',turn,player,city:GetID(),district,#sites.frontierWeak,0,cue.target or -1)
    end
    if cue.target then
        print('CSC_VOCAB_SITE',turn,player,city:GetID(),city:GetName(),district,cue.target,
              cue.gain,cue.margin,cue.floor,table.concat(cue.rules,','),cue.rival)
    end
    local coast=profile.district.Coast
    if workshop==0 and cue.floor and (coast==false or coast==0) then
        local present=floorTerrains(city,player,snapshot)
        if present then
            -- The solver memo may be shared across a later border change.
            -- Only this publication belongs to the current terrain set.
            local current={terrains=present}
            for k,v in pairs(cue) do current[k]=v end
            return current
        end
    end
    return cue
end

local allTerrains={}
for terrain in GameInfo.Terrains() do allTerrains[#allTerrains+1]=terrain.TerrainType end
table.sort(allTerrains)
local function effectiveRules(cue)
    if not cue then return {} end
    if not cue.floor then return cue.rules or {} end
    -- Native readback showed that retiring a signed terrain effect while an
    -- independent -1 effect on the same terrain was active changed the floor.
    -- Express their sum as ONE record per terrain. F=-1, U=+5, D=-7.
    local terrainSigns,result={},{}
    for _,rule in ipairs(cue.rules or {}) do
        local sign,terrain=rule:match('^([PN])_(TERRAIN_.+)$')
        if sign then terrainSigns[terrain]=sign=='P' and 'U_' or 'D_'
        else result[#result+1]=rule end
    end
    local present=cue.terrains
    for _,terrain in ipairs(allTerrains) do
        if not present or present[terrain] or terrainSigns[terrain] then
            result[#result+1]=(terrainSigns[terrain] or (cue.noBase and 'X_' or 'F_'))..terrain
        end
    end
    return result
end
local activeByPlot, catalogueByQuarter={},{}
local function activeRules(center,key)
    local plot=center:GetIndex()
    activeByPlot[plot]=activeByPlot[plot] or {}
    local slot=activeByPlot[plot]
    if slot[key] then return slot end
    slot[key]={}
    if not center:GetProperty(key..'_ACTIVE') then return slot end
    -- Plot properties reliably round-trip integers. Rebuild the narrow live
    -- list once after reload from the numeric flags the engine itself reads.
    -- The generated modifier catalogue is shared across cities of this type.
    if not catalogueByQuarter[key] then
        local prefix=key..'__'
        local catalogue={}
        for mod in GameInfo.Modifiers() do
            if mod.ModifierId:sub(1,#prefix)==prefix then
                catalogue[#catalogue+1]=mod.ModifierId:sub(#prefix+1)
            end
        end
        table.sort(catalogue)
        catalogueByQuarter[key]=catalogue
    end
    for _,rule in ipairs(catalogueByQuarter[key]) do
        if center:GetProperty(key..'__'..rule)==1 then table.insert(slot[key],rule) end
    end
    return slot
end
function pairPolicy.update(city,center,player,profile,cue,turn,ownerKey)
    local key='CSC_AI_VOC_'..profile.district.DistrictType
    -- The saved list lets capture, foundation, reload and fallback withdraw
    -- exactly the flags this city owns without walking the global catalogue.
    local nextRules=effectiveRules(cue)
    local slot=activeRules(center,key)
    local current=slot[key]
    -- The stock UI observer reads these two plot IDs and the review turn.
    -- Neither property participates in the AI decision.
    if (traceLite or workshop==1) and cue and cue.target then
        center:SetProperty(key..'_TARGET',cue.target)
        center:SetProperty(key..'_RIVAL',cue.rival)
        center:SetProperty(key..'_REVIEW',turn)
    elseif #current>0 and center:GetProperty(key..'_TARGET') then
        center:SetProperty(key..'_TARGET',nil)
        center:SetProperty(key..'_RIVAL',nil)
        center:SetProperty(key..'_REVIEW',nil)
    end
    if #current==#nextRules and table.concat(current,',')==table.concat(nextRules,',') then return end
    -- Standalone centre flags persist across reviews. Retire changed
    -- signs first, then write just the new ones. This avoids resending
    -- every retained flag whenever one terrain changes sign.
    -- Keep the Workshop profile's original publication order intact.
    local keep,previous={},{}
    for _,rule in ipairs(nextRules) do keep[rule]=true end
    for _,rule in ipairs(current) do
        previous[rule]=true
        if not keep[rule] then center:SetProperty(key..'__'..rule,0) end
    end
    for _,rule in ipairs(nextRules) do
        local id=key..'__'..rule
        if city:GetProperty(id..'_BOUND')~=1 then
            city:AttachModifierByID(id)
            city:SetProperty(id..'_BOUND',1)
        end
        if workshop==1 then
            center:SetProperty(id,1)
            center:SetProperty(ownerKey,player)
        elseif not previous[rule] then
            center:SetProperty(id,1)
        end
    end
    if workshop==0 and #nextRules>0 and center:GetProperty(ownerKey)~=player then
        center:SetProperty(ownerKey,player)
    end
    slot[key]=nextRules
    -- Check the saved marker too so a plan change still repairs old saves.
    local active=#nextRules>0 and 1 or nil
    if center:GetProperty(key..'_ACTIVE')~=active then center:SetProperty(key..'_ACTIVE',active) end
end

-- Native production preferences. A normal city review supplies
-- owned deposits, planned Quarter footprints and actual buildings. Native
-- strategy callbacks read short-lived demand. Signed city modifiers then
-- price a customer site separately, including the stronger standalone
-- signal when the native yield and rival checks agree on one footprint.
servicePolicy={}
local partners,investments,roleItems={}, {}, {}
local builder='UNIT_BUILDER'
roleItems[builder]=true
for row in GameInfo.CSC_AI_LightInvestments() do
    local q=GameInfo.Districts['DISTRICT_CSC_'..row.QuarterKey..'_QUARTER']
    local b=GameInfo.Buildings[row.BuildingType]
    local host=GameInfo.Districts[row.DistrictType]
    if q and host and b then
        local list=investments[q.Index] or {}
        list[#list+1]={building=b,host=host.Index,stage=row.Stage,role=row.Role}
        investments[q.Index]=list
        roleItems[b.BuildingType]=true
    end
end
for edge in GameInfo.District_Adjacencies() do
    if edge.YieldChangeId:sub(1,16)=='CSC_AI_CUSTOMER_' then
        local rule=GameInfo.Adjacency_YieldChanges[edge.YieldChangeId]
        local q=rule and GameInfo.Districts[rule.AdjacentDistrict]
        local host=GameInfo.Districts[edge.DistrictType]
        if q and host then
            partners[q.Index]=partners[q.Index] or {}
            partners[q.Index][host.Index]=host
        end
    end
end
local function listen(item)
    local key='CSC_AI_WANT_'..item
    local observed={}
    GameEvents[key].Add(function(pid)
        if not servicePolicy.isSinglePlayer or not servicePolicy.isSinglePlayer() then return false end
        local player=Players[pid]
        if not player or player:IsHuman() or Game:GetProperty('CSC_AI_OriginalHuman_'..pid)~=0 then return false end
        local wanted=(player:GetProperty(key) or -1)>=Game.GetCurrentGameTurn()
        if wanted and observed[pid]~=Game.GetCurrentGameTurn() then
            -- The stock AI requested this condition. Selection is recorded
            -- separately in AI_CityBuild and physical building observations.
            observed[pid]=Game.GetCurrentGameTurn()
            print('CSC_LIGHT_STRATEGY_QUERY',Game.GetCurrentGameTurn(),pid,item)
        elseif observed[pid]==nil then
            observed[pid]=-1
            print('CSC_LIGHT_STRATEGY_REGISTERED',Game.GetCurrentGameTurn(),pid,item)
        end
        return wanted
    end)
end
for item in pairs(roleItems) do listen(item) end

local function request(player,city,turn,item)
    -- Strategies apply to a whole player. Let a request lapse after a normal
    -- review interval; another ready chain may independently renew it.
    local key='CSC_AI_WANT_'..item
    if servicePolicy.noteDemand then servicePolicy.noteDemand(city,turn) end
    local previous=player:GetProperty(key) or -1
    if previous<turn then
        print('CSC_LIGHT_INVESTMENT',turn,player:GetID(),city:GetID(),item)
    end
    if previous~=turn+11 then player:SetProperty(key,turn+11) end
end
local function geographyValue(candidate,profile,g,pid,city,snapshot)
    local mapped=partners[profile.district.Index] or {}
    local credit=0
    for _,d in ipairs(g.districts) do
        if mapped[d] and not profile.customers[d] then credit=4;break end
    end
    -- Distinguish an owned Harbor site from a longer-term coastal prospect.
    -- A different sea tile can set clearCoast even if this one is a lake.
    -- Keep existing customers worth more than either coastal possibility.
    if profile.coastal and g.clearCoast then
        for i=0,5 do
            local water=Map.GetAdjacentPlot(candidate.plot:GetX(),candidate.plot:GetY(),i)
            if water and water:GetOwner()==pid and water:IsWater() and water:GetDistrictType()<0
                and water:GetFeatureType()<0 and not visibleResource(Players[pid],water:GetResourceType(),snapshot.visibleResources) then
                local owner=Cities.GetPlotPurchaseCity(water)
                if owner and owner:GetID()==city:GetID() then
                    for ix in pairs(profile.customers) do
                        if flag(GameInfo.Districts[ix].Coast) and canPlanPlot(water,ix,pid,city:GetID()) then
                            return credit+4
                        end
                    end
                end
            end
        end
    end
    return credit
end
local function hasLocalWorker(player,site)
    local builderIndex=GameInfo.Units[builder].Index
    for _,unit in player:GetUnits():Members() do
        if unit:GetType()==builderIndex and unit:GetBuildCharges()>0
            and Map.GetPlotDistance(site:GetX(),site:GetY(),unit:GetX(),unit:GetY())<=6 then return true end
    end
    return false
end
local validHosts={}
for row in GameInfo.CSC_AI_LightSupply() do
    local res=GameInfo.Resources[row.ResourceType]
    local imp=GameInfo.Improvements[row.ImprovementType]
    local q=GameInfo.Districts['DISTRICT_CSC_'..row.QuarterKey..'_QUARTER']
    if q and res and imp then
        local hosts=validHosts[q.Index] or {}
        hosts[res.Index]=hosts[res.Index] or {}
        hosts[res.Index][imp.Index]=true
        validHosts[q.Index]=hosts
    end
end
local function inspectRing(site,profile,pid,snapshot,needsJobs)
    -- One city review can visit the same founded seller from its building,
    -- supplier and customer decisions. Reuse its job-aware ring until the
    -- review ends. Planned Quarters can share a tile, so key by type as well.
    local bySite=snapshot.supplierRings and snapshot.supplierRings[profile.district.Index]
    local plotIndex=site:GetIndex()
    if bySite and bySite[plotIndex] then return bySite[plotIndex] end
    local ring={base=0,spec=0,baseWorking=0,specWorking=0,baseJob=false,specJob=false,
        baseJobs=0,specJobs=0,hosts={},open={}}
    for i=0,5 do
        local p=Map.GetAdjacentPlot(site:GetX(),site:GetY(),i)
        if p and PlayersVisibility[pid]:IsRevealed(p:GetX(),p:GetY()) then
            local resource=p:GetResourceType()
            local visible=visibleResource(Players[pid],resource,snapshot.visibleResources)
            local owner=p:GetOwner()
            if p:GetDistrictType()>=0 and owner==pid then
                ring.hosts[#ring.hosts+1]=p
            elseif p:GetDistrictType()<0 and visible and owner==pid then
                local imp=p:GetImprovementType()
                local hosts=validHosts[profile.district.Index] or {}
                local allowed=hosts[resource] or {}
                local working=allowed[imp] and not p:IsImprovementPillaged()
                local actionable=allowed[imp] and p:IsImprovementPillaged()
                local job=actionable and imp
                if needsJobs and not working and not actionable and imp<0 then
                    for ix in pairs(allowed) do
                        local def=GameInfo.Improvements[ix]
                        local tech=def.PrereqTech and GameInfo.Technologies[def.PrereqTech]
                        local civic=def.PrereqCivic and GameInfo.Civics[def.PrereqCivic]
                        if (not tech or Players[pid]:GetTechs():HasTech(tech.Index))
                            and (not civic or Players[pid]:GetCulture():HasCivic(civic.Index))
                            and ImprovementBuilder.CanHaveImprovement(p,ix,pid) then
                            actionable=true
                            if not snapshot.recovery then break end
                            -- In a recovery snapshot the improvement identity
                            -- selects a strategy. Prefer a stable loaded ID
                            -- when several legal hosts supply the same input.
                            if not job or ix<job then job=ix end
                        end
                    end
                end
                for _,class in ipairs({'base','spec'}) do
                    local catalogue=class=='base' and profile.resources or profile.specialty
                    if catalogue[resource] then
                        ring[class]=ring[class]+1
                        -- The exchange saves this plot and checks it again
                        -- between surveys. When a job makes a layout viable,
                        -- remember the deposit we can improve or repair,
                        -- even if an unusable copy appeared first. A working
                        -- supplier always wins. Direction order breaks ties.
                        local firstJob=actionable and not ring[class..'Job']
                        if not ring[class..'Plot'] or (ring[class..'Working']==0 and (working or firstJob)) then
                            ring[class..'Plot']=p
                        end
                        -- Count each usable tile once even if two different
                        -- improvements can legally supply the same resource.
                        if actionable then
                            ring[class..'Job']=true
                            ring[class..'Jobs']=ring[class..'Jobs']+1
                            if snapshot.recovery then
                                -- Repair before rebuilding. Direction order
                                -- breaks ties even if a separate copy works.
                                local old=ring[class..'Recovery']
                                if not old or (imp>=0 and not old.repair) then
                                    ring[class..'Recovery']={plot=p:GetIndex(),job=job,repair=imp>=0}
                                end
                            end
                        end
                        if working then ring[class..'Working']=ring[class..'Working']+1 end
                    end
                end
            elseif p:GetDistrictType()<0 and not visible and (owner<0 or owner==pid) then
                ring.open[p:GetIndex()]=true
            end
        end
    end
    if needsJobs then
        snapshot.supplierRings=snapshot.supplierRings or {}
        bySite=bySite or {}
        snapshot.supplierRings[profile.district.Index]=bySite
        bySite[plotIndex]=ring
    end
    return ring
end
local replacements={}
for r in GameInfo.DistrictReplaces() do
    local d,parent=GameInfo.Districts[r.CivUniqueDistrictType],GameInfo.Districts[r.ReplacesDistrictType]
    if d and parent then replacements[d.Index]=parent.Index end
end

-- Keep one active customer switch per reviewed city. Reconstruct its identity
-- from the native modifier's stable hash after a save/load or transfer.
local ids={}
for mod in GameInfo.Modifiers() do
    if mod.ModifierId:sub(1,21)=='CSC_AI_CUSTOMER_HINT_' then ids[DB.MakeHash(mod.ModifierId)]=mod.ModifierId end
end
local key='CSC_AI_LIGHT_CUSTOMER_HASH'
local function clearCustomer(city,center)
    local saved=center:GetProperty(key)
    if saved==nil then return end
    local id=ids[saved]
    if id then siteGates.set(center,id,0) end
    center:SetProperty(key,nil)
end
local function customerCue(city,pid,host,desired,snapshot)
    local good,bad,fog={}, {},false
    for group,list in ipairs({snapshot.candidates,snapshot.frontier,snapshot.coastalFrontier}) do
        for _,s in ipairs(list) do
            if canSiteHost(s,host.Index,pid,city:GetID()) then
                local g=s.geometry or geometry(s,pid,snapshot.visibleResources)
                s.geometry=g
                local priority=group==1 and desired[s.index]
                if not g.known then fog=true end
                for clue,n in pairs(g.clues) do
                    if priority and n==1 and not (clue=='ANY_DISTRICT' and g.pendingDistricts) then
                        local old=good[clue]
                        if not old or priority>old.priority or (priority==old.priority and s.index<old.plot) then
                            good[clue]={clue=clue,plot=s.index,priority=priority}
                        end
                    elseif not priority or n>1 then bad[clue]=true end
                end
            end
        end
    end
    local best
    for clue,row in pairs(good) do
        -- An unknown neighbor could repeat any spatial clue except river
        -- access, which is a property of the visible footprint itself.
        if not bad[clue] and (not fog or clue=='RIVER') and
            (not best or row.priority>best.priority or (row.priority==best.priority and clue<best.clue)) then best=row end
    end
    return best
end
-- Existing links do not need a map search. Both the normal survey and
-- a building-only refresh use this same path for producers and repairs.
local function reviewIndustry(city,pid,turn,ix,profile,snapshot,proposed)
    local d=city:GetDistricts():GetDistrict(ix)
    local site=d and Map.GetPlot(d:GetX(),d:GetY()) or (proposed and Map.GetPlotByIndex(proposed))
    if not site then return end
    local ring=inspectRing(site,profile,pid,snapshot,d~=nil)
    -- One ring per industry and site for the duration of this review.
    -- A proposal can earn player-wide interest. Only a physical Quarter
    -- can request a Builder, prepare a local trade or renew a foundation.
    local player=Players[pid]
    servicePolicy.requestInvestments(city,player,turn,profile,ring,d,snapshot,site)
    if d and ring.baseWorking>0 then
        servicePolicy.offerLocalTrades(city,pid,profile,ring,d,snapshot)
        if workshop==1 then servicePolicy.renewFoundation(city,player,turn,profile,ring,d,snapshot) end
    end
    return site,d,ring
end

local function reviewCustomerSites(city,center,pid,turn,snapshot,plans)
    local desired={}
    local reserved={}
    for _,plot in pairs(plans) do reserved[plot]=true end
    for ix,profile in pairs(profiles) do
        local site,d,ring=reviewIndustry(city,pid,turn,ix,profile,snapshot,plans[ix])
        if site then
            if not d then
                -- Trace the exact exposed deposits before foundation. Stock
                -- CityBuild supplies the separate city/type submission time.
                print('CSC_LIGHT_PLAN_SUPPLY',turn,pid,city:GetID(),profile.district.DistrictType,
                    site:GetIndex(),ring.base==1 and ring.basePlot:GetIndex() or -1,
                    ring.spec==1 and ring.specPlot:GetIndex() or -1)
            end
            if ring.base>0 then
                for index,host in pairs(partners[ix] or {}) do
                    if not city:GetDistricts():HasDistrict(index) then
                        local sites=desired[index] or {}
                        local priority=(d and 4 or 0)+(profile.customers[index] and 2 or 1)
                        for plot in pairs(ring.open) do
                            if not reserved[plot] then sites[plot]=math.max(priority,sites[plot] or 0) end
                        end
                        desired[index]=sites
                    end
                end
            end
        end
    end
    local best
    local mapped,eligible=0,0
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    for index,sites in pairs(desired) do
        local host=GameInfo.Districts[index]
        if next(sites) then mapped=mapped+1 end
        -- A focused project goes through the signed solver alone. It can
        -- publish a single clue too, after testing ordinary adjacency on
        -- all rivals. A separate hint could steal the same district slot.
        if next(sites) and not snapshot.focus and not snapshot.preferQuarter
                and ui and ui.CanProduceItem and canCityProduce(ui,snapshot,pid,city:GetID(),host.Hash) then
            eligible=eligible+1
            local row=customerCue(city,pid,host,sites,snapshot)
            if row and (not best or row.priority>best.priority or
                (row.priority==best.priority and host.DistrictType<best.host)) then
                best=row;best.host=host.DistrictType
            end
        end
    end
    if mapped>0 then print('CSC_LIGHT_CUSTOMER_REVIEW',turn,pid,city:GetID(),mapped,eligible,best and best.host or '-') end
    local appliedClue=best and best.clue
    if best and servicePolicy.customerStrength then
        local amount=servicePolicy.customerStrength(best,city,pid,snapshot)
        if amount==0 then appliedClue=nil
        elseif amount>1 then appliedClue=best.clue..'_PLUS_'..amount end
    end
    local id=appliedClue and 'CSC_AI_CUSTOMER_HINT_'..best.host..'__'..appliedClue
    local hash=id and DB.MakeHash(id)
    if id and servicePolicy.reserveCustomerClue then
        servicePolicy.reserveCustomerClue(center,snapshot,best.host,best.clue)
    end
    if center:GetProperty(key)~=hash then
        -- A planned site can borrow the graded single-clue modifier.
        -- Retire that bundle before its rule changes hands. Reversing
        -- this order can switch off the newly selected city hint.
        if id and servicePolicy.retirePattern then servicePolicy.retirePattern(city,center,pid) end
        clearCustomer(city,center)
        if id then
            if not city:GetProperty(id..'_BOUND') then city:AttachModifierByID(id);city:SetProperty(id..'_BOUND',1) end
            siteGates.set(center,id,1);center:SetProperty(key,hash)
            center:SetProperty('CSC_AI_LOCAL_CUE_OWNER',pid)
        end
    end
    if appliedClue then snapshot.singleCustomerSite={host=best.host,plot=best.plot} end
    if appliedClue then print('CSC_LIGHT_CUSTOMER',turn,pid,city:GetID(),best.host,best.plot,appliedClue,best.priority) end
    -- A supplied, already-founded Quarter has priority >= 5. Only then
    -- may AI Lite also express empire demand for the selected customer.
    if best and best.priority>=5 and servicePolicy.wantDistrict then
        servicePolicy.wantDistrict(Players[pid],city,turn,best.host)
    end
end

-- AI Lite gives a customer site extra weight when a neighboring supplier can
-- trade as soon as the buyer is built. The district scorer consumes spatial
-- bonuses. A separate stock strategy can express interest in the district
-- type when its standing adjacency already marks a real trading opportunity.
local sellers,stageByBuilding,standing={},{},{}
for row in GameInfo.CSC_QuarterFlowBuildings() do stageByBuilding[row.BuildingType]=row.Stage end
for row in GameInfo.CSC_BuildingTransactions() do
    local source=GameInfo.Buildings[row.SourceBuildingType]
    local buyer=GameInfo.Buildings[row.PartnerBuildingType]
    local stage=stageByBuilding[row.SourceBuildingType]
    if row.SpatialRule=='ADJACENT_OWNED' and stage and source and buyer then
        local quarter=GameInfo.Districts[source.PrereqDistrict]
        local host=GameInfo.Districts[buyer.PrereqDistrict]
        if quarter and host then
            sellers[quarter.Index]=sellers[quarter.Index] or {}
            local rows=sellers[quarter.Index][host.Index] or {}
            rows[source.Index]=stage
            sellers[quarter.Index][host.Index]=rows
        end
    end
end
for row in GameInfo.District_Adjacencies() do
    if row.YieldChangeId:sub(1,16)=='CSC_AI_CUSTOMER_' then
        local rule=GameInfo.Adjacency_YieldChanges[row.YieldChangeId]
        local q=GameInfo.Districts[rule.AdjacentDistrict]
        local h=GameInfo.Districts[row.DistrictType]
        if q and h then
            standing[h.Index]=standing[h.Index] or {}
            standing[h.Index][q.Index]=rule.YieldChange
        end
    end
end

local function readySeller(plot,profile,pid,snapshot,sources)
    local city=Cities.GetPlotPurchaseCity(plot)
    if not city then return false end
    local district=city:GetDistricts():GetDistrict(profile.district.Index)
    if not district or not district:IsComplete() or district:IsPillaged()
            or district:GetX()~=plot:GetX() or district:GetY()~=plot:GetY() then return false end
    local ring=inspectRing(plot,profile,pid,snapshot,false)
    if ring.baseWorking==0 then return false end
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    local queued=ui and ui.GetEconomyCityNumber and ui.GetEconomyCityNumber(pid,city:GetID(),'currentBuilding')
    -- The district comparison may run before this producer finishes.
    -- Return its ID only when the queue head is an actual seller for this
    -- customer. Checking first keeps the answer independent of table order
    -- when one eligible producer is built and another is under construction.
    local stage=queued and sources[queued]
    if stage and (stage<4 or ring.specWorking>0) then return true,queued end
    local buildings=city:GetBuildings()
    for ix,stage in pairs(sources) do
        if stage<4 or ring.specWorking>0 then
            local operating=buildings:HasBuilding(ix) and not buildings:IsPillaged(ix)
                and buildings:GetBuildingLocation(ix)==plot:GetIndex()
            if operating then return true end
        end
    end
    return false
end

local function siteAllowance(plot,host,pid,snapshot,cache)
    local paid,ready,readyStanding=0,false,false
    for direction=0,5 do
        local q=Map.GetAdjacentPlot(plot:GetX(),plot:GetY(),direction)
        if q then
            -- Fog can hide a standing edge. Keep ordinary guidance until the
            -- potential premium and its headroom can be evaluated together.
            if not PlayersVisibility[pid]:IsRevealed(q:GetX(),q:GetY()) then return 1 end
            local ix=q:GetDistrictType()
            local edge=(standing[host] or {})[ix] or 0
            paid=paid+edge
            local choices=sellers[ix]
            local sources=choices and (choices[host] or choices[replacements[host]])
            -- A tied alternative needs room for one point at most. When
            -- called without a seller cache, skip all premium eligibility
            -- work and only count the standing edges on this tile.
            if cache and sources and profiles[ix] and q:GetOwner()==pid then
                local at=q:GetIndex()
                if cache[at]==nil then cache[at]=readySeller(q,profiles[ix],pid,snapshot,sources) end
                ready=ready or cache[at]
                readyStanding=readyStanding or (cache[at] and edge>0)
            end
        end
    end
    return math.max(0,math.min(4-paid,ready and 3 or 1)),readyStanding,4-paid
end

function servicePolicy.customerStrength(best,city,pid,snapshot)
    local host=GameInfo.Districts[best.host].Index
    local amount,seen,cache=3,false,{}
    -- The single spatial clue can match several suitable sites. All of them
    -- must justify the premium. customerCue has already excluded spill onto
    -- other legal owned or frontier sites, including uncertain frontier clues.
    for _,site in ipairs(snapshot.candidates) do
        local g=site.geometry
        if g and g.clues[best.clue] and canSiteHost(site,host,pid,city:GetID()) then
            seen=true
            local allowance=siteAllowance(site.plot,host,pid,snapshot,cache)
            amount=math.min(amount,allowance)
        end
    end
    return seen and amount or 1
end

-- The ordinary clue search already checks city and plot legality. On a
-- crowded map it can find a good trading site but no clue that singles it
-- out. Keep one such opportunity for this review. The existing SQL edge
-- still steers placement, and the city pays the normal district slot cost.
local chooseCustomerClue=customerCue
customerCue=function(city,pid,host,desired,snapshot)
    local row=chooseCustomerClue(city,pid,host,desired,snapshot)
    if row then
        if row.priority>=5 then snapshot.hasFoundedCustomerClue=true end
        return row
    end
    local cache={}
    for _,site in ipairs(snapshot.candidates) do
        local priority=desired[site.index]
        -- Priority five begins the existing founded-Quarter band. Desired
        -- plots already exclude deposits, planned Quarters and frontier land.
        -- The preceding clue search filled the legal-site cache for this host.
        if priority and priority>=5 and site.legal and site.legal[host.Index] then
            local _,ready=siteAllowance(site.plot,host.Index,pid,snapshot,cache)
            local best=snapshot.standingCustomer
            if ready and (not best or priority>best.priority or
                    (priority==best.priority and (host.DistrictType<best.host or
                    (host.DistrictType==best.host and site.index<best.plot)))) then
                snapshot.standingCustomer={priority=priority,host=host.DistrictType,plot=site.index}
            end
        end
    end
end

local function requestStandingCustomer(city,pid,turn,snapshot)
    local best=snapshot.standingCustomer
    if best and not snapshot.hasFoundedCustomerClue and servicePolicy.wantDistrict then
        -- Reuse the same expiring player preference and its next native
        -- strategy callback. No extra tile value or production order is issued.
        servicePolicy.wantDistrict(Players[pid],city,turn,best.host)
        print('CSC_LITE_STANDING_CUSTOMER',turn,pid,city:GetID(),best.host,best.plot)
    end
end
-- The following receipt is for diagnostics. Only native properties and
-- the gameplay catalogue feed the next AI decision.
print('CSC_LITE_CUSTOMER_STRENGTH_READY')

-- AI Lite translates a supplied city's opportunities into ordinary Firaxis
-- preferences. Both profiles use the stock strategy listeners and spatial
-- cues. A preference can benefit another city of the same player.
local investmentTypes={}
for row in GameInfo.CSC_AI_LiteInvestmentTypes() do
    investmentTypes[row.Item]=row.System
    listen(row.Item)
end
function servicePolicy.wantDistrict(player,city,turn,item)
    if investmentTypes[item]=='Districts' then request(player,city,turn,item) end
end

-- Reuse the search's revealed map and resource tags. An existing second
-- supplier helps a city survive a lost deposit. An already working input
-- can start paying as soon as the producer opens. These are relative ranks
-- among supplied sites; the native private-yield bid band stays the same.
-- Build the host lookup once. An ordinary Stage 3 sale earns the existing
-- 40 local ranking points. The Service catalogue below adds 16 when the same
-- district can also host the actual Service recipient. That breaks a close
-- choice between two trading sites while keeping a working Base worth 24.
-- These points order supplied Quarter footprints before the native cue is
-- selected. They do not increase its private yield or its district bid.
local stageThreeHostRank={}
for quarter,rows in pairs(investments) do
    local ranks={}
    for _,r in ipairs(rows) do
        if r.role=='customer' and r.stage==3 then ranks[r.host]=40 end
    end
    stageThreeHostRank[quarter]=ranks
end
local function supplyValue(candidate,profile,g,pid,snapshot)
    local supplied,working=0,false
    local hosts=validHosts[profile.district.Index] or {}
    for _,deposit in ipairs(g.materials) do
        if profile.resources[deposit.id] then
            supplied=supplied+1
            local allowed=hosts[deposit.id]
            if allowed and allowed[deposit.plot:GetImprovementType()] and not deposit.plot:IsImprovementPillaged() then
                working=true
            end
        end
    end
    -- Owned foundations already fix the future buyer's position. Use the
    -- strongest host once, including civilization-specific replacements.
    local hostRank=0
    local ranks=stageThreeHostRank[profile.district.Index]
    for _,host in ipairs(g.districts) do
        if ranks then hostRank=math.max(hostRank,ranks[host] or 0,ranks[replacements[host]] or 0) end
    end
    -- The second raw Base already earns 16 local points including rank().
    -- If two different deposits can deliver or take a Builder job now,
    -- lift that backup to the 24-point band of one working input. A
    -- locked or occupied spare still gets the original geographic credit.
    -- Only multi-Base contenders need a job check. The exchange planner
    -- can reuse the resulting ring until this city review ends.
    local backup=0
    if workshop==0 and supplied>1 then
        local ring=inspectRing(candidate.plot,profile,pid,snapshot,true)
        if ring.baseWorking+ring.baseJobs>=2 then backup=8 end
    end
    return (working and 24 or 0)+12*math.min(2,math.max(0,supplied-1))+hostRank+backup,supplied
end

local prerequisites={}
for row in GameInfo.BuildingPrereqs() do
    local child,parent=GameInfo.Buildings[row.Building],GameInfo.Buildings[row.PrereqBuilding]
    if child and parent then
        prerequisites[child.Index]=prerequisites[child.Index] or {}
        table.insert(prerequisites[child.Index],parent.Index)
    end
end
local function unlockProducer(player,city,turn,building)
    if prerequisites[building.Index] then
        local present=false
        for _,ix in ipairs(prerequisites[building.Index]) do
            if city:GetBuildings():HasBuilding(ix) then present=true;break end
        end
        if not present then return end
    end
    local tech=building.PrereqTech and GameInfo.Technologies[building.PrereqTech]
    if tech and not player:GetTechs():HasTech(tech.Index) then request(player,city,turn,tech.TechnologyType) end
    local civic=building.PrereqCivic and GameInfo.Civics[building.PrereqCivic]
    if civic and not player:GetCulture():HasCivic(civic.Index) then request(player,city,turn,civic.CivicType) end
end

-- These are player-wide preferences. The signed site price and up to
-- two building forecasts are separate, city-local decisions. Never
-- request a building from this pass for a Quarter that is still a plan.
function servicePolicy.requestInvestments(city,player,turn,profile,ring,district,snapshot,site)
    if ring.base==0 then return end
    -- Gameplay CanProduce throws "Not Implemented". The UI bridge asks
    -- the real queue, cached by city and item for this one review.
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.CanProduceItem then return end
    local ix,pid=profile.district.Index,player:GetID()
    local rows=investments[ix]
    if not rows then return end
    local nearStage={}
    local workingBase=ring.baseWorking>0
    local workingBoth=workingBase and ring.specWorking>0
    local buildings=district and city:GetBuildings()
    local builtStage,missing,available={},{},{}
    local workerNeed,specialtySeller=false,false
    if district then
        -- Either Mill covers its stage, including when it needs repair.
        -- Check each producer once before considering its customers.
        for _,r in ipairs(rows) do
            if r.role=='producer' and (r.stage<4 or ring.spec>0) then
                local item=r.building
                local exists=buildings:HasBuilding(item.Index)
                missing[item.Index]=not exists
                if exists then builtStage[r.stage]=true end
                local canBuild=canCityProduce(ui,snapshot,pid,city:GetID(),item.Hash)
                available[item.Index]=canBuild
                if exists or canBuild then
                    if r.stage==4 then specialtySeller=true end
                    if (not workingBase and ring.baseJob)
                            or (r.stage==4 and ring.specWorking==0 and ring.specJob) then
                        workerNeed=true
                    end
                end
            end
        end
    end

    -- Regional Markets can justify ordinary building requests on a founded
    -- Quarter. Never feed these venues into Service planning, placement or
    -- adjacency scores. The Governor can move before the next city review.
    -- Inspect the second ring once in fixed map order, not once per building.
    -- A missing range or city property API leaves the normal survey intact.
    local regional={}
    if district and Map and Map.GetPlotXYWithRangeCheck and Map.GetPlotDistance then
        local x,y=site:GetX(),site:GetY()
        for dy=-2,2 do
            for dx=-2,2 do
                local plot=Map.GetPlotXYWithRangeCheck(x,y,dx,dy,2)
                if plot and plot:GetOwner()==pid and plot:GetDistrictType()>=0
                        and Map.GetPlotDistance(x,y,plot:GetX(),plot:GetY())==2
                        and PlayersVisibility[pid]:IsRevealed(plot:GetX(),plot:GetY()) then
                    local host=Cities.GetPlotPurchaseCity(plot)
                    if host and host:GetOwner()==pid and host.GetProperty
                            and (host:GetProperty('CSC_REGIONAL_MARKETS') or 0)>0 then
                        regional[#regional+1]=plot
                    end
                end
            end
        end
    end

    -- Stage 2 and 3 customers can prepare while the producer or its
    -- supplier is still on the way. Stage 4 needs a producer and both
    -- kinds of working supply. Always use the actual buyer city's queue.
    for _,r in ipairs(rows) do
        if r.role=='customer' and (r.stage<=3 or (r.stage==4 and workingBoth and specialtySeller)) then
            local adjacent=#ring.hosts
            for i=1,adjacent+(r.stage==3 and #regional or 0) do
                local plot=ring.hosts[i] or regional[i-adjacent]
                local kind=plot:GetDistrictType()
                if kind==r.host or replacements[kind]==r.host then
                    nearStage[r.stage]=true
                    if district then
                        local host=Cities.GetPlotPurchaseCity(plot)
                        if host and canCityProduce(ui,snapshot,pid,host:GetID(),r.building.Hash) then
                            request(player,host,turn,r.building.BuildingType)
                        end
                    end
                end
            end
        end
    end
    if not district then
        local choice=snapshot.chosenExchange
        if (not choice or (choice.step~='customer' and choice.quarter==ix))
                and (nearStage[2] or nearStage[3]) and canCityProduce(ui,snapshot,pid,city:GetID(),profile.district.Hash) then
            servicePolicy.wantDistrict(player,city,turn,profile.district.DistrictType)
        end
        return
    end

    for _,r in ipairs(rows) do
        if r.role=='producer' and (r.stage<4 or ring.spec>0) then
            local item=r.building
            local working=workingBase and (r.stage<4 or ring.specWorking>0)
            -- A nearby Stage 3 buyer can also justify the Stage 2
            -- prerequisite before the first improvement is finished.
            local prepare=missing[item.Index] and ((r.stage==2 and (nearStage[2] or nearStage[3]))
                or (r.stage==3 and nearStage[3]))
            if available[item.Index] and (working or prepare) then
                request(player,city,turn,item.BuildingType)
            elseif prepare and workingBase and not builtStage[r.stage] then
                unlockProducer(player,city,turn,item)
            end
        end
    end
    if workerNeed and not hasLocalWorker(player,site) then request(player,city,turn,builder) end
end

-- AI Lite can describe several supplied Quarter sites to the district AI.
-- Rank a footprint a little higher if a mapped buyer already operates next
-- door. Only the local site ordering changes. The normal adjacency selector
-- still determines whether it can safely express that choice to Civ.
local buyerByHost={}
for quarter,rows in pairs(investments) do
    local hosts={}
    buyerByHost[quarter]=hosts
    for _,r in ipairs(rows) do
        if r.role=='customer' and r.stage<=3 then
            hosts[r.host]=hosts[r.host] or {}
            table.insert(hosts[r.host],r)
        end
    end
end

local function operatingBuyer(plot,rows)
    local city=Cities.GetPlotPurchaseCity(plot)
    if not city then return 0 end
    local district=city:GetDistricts():GetDistrict(plot:GetDistrictType())
    if not district or not district:IsComplete() or district:IsPillaged() then return 0 end
    if district:GetX()~=plot:GetX() or district:GetY()~=plot:GetY() then return 0 end
    local buildings=city:GetBuildings()
    local best=0
    for _,row in ipairs(rows or {}) do
        local ix=row.building.Index
        if buildings:HasBuilding(ix) and not buildings:IsPillaged(ix)
                and buildings:GetBuildingLocation(ix)==plot:GetIndex() then
            -- A functioning buyer breaks close layout ties. Both bands are
            -- below the existing 24 points for an already working Base.
            -- Multiple replacements or hosts sharing one layout count once.
            best=math.max(best,row.stage==2 and 12 or 8)
        end
    end
    return best
end

function servicePolicy.partnerValue(candidate,profile,g,pid,city,snapshot)
    -- Score the same map facts once. An active buyer only contributes
    -- when this footprint also has the industry's own Base deposit.
    local supply,supplied=supplyValue(candidate,profile,g,pid,snapshot)
    local prior=geographyValue(candidate,profile,g,pid,city,snapshot)+supply
    if supplied==0 or #g.districts==0 then return prior end
    local quarter=profile.district.Index
    local hosts=buyerByHost[quarter]
    if not hosts then return prior end
    local matches=false
    for _,d in ipairs(g.districts) do
        if hosts[d] or hosts[replacements[d]] then matches=true;break end
    end
    if not matches then return prior end
    -- Several candidate sites can border the same district. Cache positive
    -- and zero values for one city survey, keyed by Quarter and plot. A new
    -- review reads new buildings, pillage and owners.
    snapshot.operatingBuyers=snapshot.operatingBuyers or {}
    local cache=snapshot.operatingBuyers[quarter] or {}
    snapshot.operatingBuyers[quarter]=cache
    local best=0
    for i=0,5 do
        local plot=Map.GetAdjacentPlot(candidate.plot:GetX(),candidate.plot:GetY(),i)
        if plot and plot:GetOwner()==pid then
            local kind=plot:GetDistrictType()
            local normal=replacements[kind]
            if hosts[kind] or hosts[normal] then
                local index=plot:GetIndex()
                if cache[index]==nil then
                    cache[index]=operatingBuyer(plot,hosts[kind] or hosts[normal])
                    if hosts[kind] and normal and normal~=kind and hosts[normal] then
                        cache[index]=math.max(cache[index],operatingBuyer(plot,hosts[normal]))
                    end
                end
                best=math.max(best,cache[index])
            end
        end
    end
    return prior+best
end

-- AI Lite uses a city-specific negative native adjacency to price the loss
-- of a last supplier. This includes raw deposits and suppliers owned by a
-- different city from their Quarter. The stock AI still rules on the bid.
local guardingDistricts,guardIds={},{}
local registered=0
for d in GameInfo.Districts() do
    -- The Quarter vocabulary already accounts for every threatened rival.
    -- Its signed rules share the engine's adjustment key with a guard.
    -- Removing either could erase both, leaving the other property's
    -- saved state out of sync. One publisher owns all Quarter clues.
    if not profiles[d.Index] and flag(d.RequiresPlacement)
            and d.DistrictType~='DISTRICT_CITY_CENTER' and d.DistrictType~='DISTRICT_WONDER' then
        guardingDistricts[#guardingDistricts+1]=d
    end
end
table.sort(guardingDistricts,function(a,b) return a.DistrictType<b.DistrictType end)
for m in GameInfo.Modifiers() do
    if m.ModifierId:sub(1,13)=='CSC_AI_GUARD_' then
        guardIds[DB.MakeHash(m.ModifierId)]=m.ModifierId
        registered=registered+1
    end
end
local slot='CSC_AI_LITE_GUARD_SLOT_'
local function setGuards(city,center,wanted)
    local count=center:GetProperty(slot..'COUNT') or 0
    local keep,hosts={},{}
    for _,rule in ipairs(wanted) do
        -- The publisher relies on one digit combination per host. Never
        -- combine two if a future planner emits competing deductions.
        local host=rule:match('^CSC_AI_GUARD_(.-)__')
        if not host or hosts[host] then
            print('CSC_LOCAL_CUE_FAULT','Invalid supplier guard group',rule)
            return setGuards(city,center,{})
        end
        hosts[host]=true
        keep[rule]=true
    end
    for i=1,count do
        local old=guardIds[center:GetProperty(slot..i)]
        if old and not keep[old] and center:GetProperty(old)==1 then siteGates.set(center,old,0) end
        if i>#wanted then center:SetProperty(slot..i,nil) end
    end
    for i,rule in ipairs(wanted) do
        if not city:GetProperty(rule..'_BOUND') then
            city:AttachModifierByID(rule)
            city:SetProperty(rule..'_BOUND',1)
        end
        if center:GetProperty(rule)~=1 then siteGates.set(center,rule,1) end
        local hash=DB.MakeHash(rule)
        if center:GetProperty(slot..i)~=hash then center:SetProperty(slot..i,hash) end
    end
    if #wanted>0 and center:GetProperty('CSC_AI_LOCAL_CUE_OWNER')~=city:GetOwner() then
        center:SetProperty('CSC_AI_LOCAL_CUE_OWNER',city:GetOwner())
    end
    if count~=#wanted then center:SetProperty(slot..'COUNT',#wanted) end
end
function servicePolicy.clearProtection(city,center) setGuards(city,center,{}) end

-- The native adjustment key can be shared by different modifier IDs.
-- Removing an old deduction after installing the matching customer cue
-- can erase the new cue (Stirling). Retire that deduction first. Leave
-- other guard slots alone until the normal end-of-review reconciliation.
function servicePolicy.reserveCustomerClue(center,snapshot,host,clue)
    local prefix='CSC_AI_GUARD_'..host..'__'..clue
    snapshot.customerKeys=snapshot.customerKeys or {}
    snapshot.customerKeys[prefix]=true
    for i=1,center:GetProperty(slot..'COUNT') or 0 do
        local id=guardIds[center:GetProperty(slot..i)]
        if id and id:gsub('_AT_%d+$','')==prefix and center:GetProperty(id)==1 then
            siteGates.set(center,id,0)
        end
    end
end

-- A temporary production hold need not expose land we were protecting.
-- Reconstruct only the district names from this city's previous publication.
-- A name permits a fresh check, never a blind renewal of an old map clue.
function servicePolicy.previousGuards(center)
    local previous={}
    for i=1,center:GetProperty(slot..'COUNT') or 0 do
        local id=guardIds[center:GetProperty(slot..i)]
        local district=id and id:match('^CSC_AI_GUARD_(.-)__')
        if district and center:GetProperty(id)==1 then previous[district]=true end
    end
    return previous
end

-- A deposit is at risk when it is the last copy or the only functioning
-- supplier. A spare raw deposit cannot deliver today. Use the same ring
-- for every dependent decision in this review, including a neighboring
-- city's Quarter. Discard the inventory before another city or turn.
local function threatened(city,pid,snapshot)
    if snapshot.threats then return snapshot.threats end
    local targets,checked={},{}
    snapshot.threats=targets
    for _,site in ipairs(snapshot.candidates) do
        local plot=site.plot
        local resource=plot:GetResourceType()
        if visibleResource(Players[pid],resource,snapshot.visibleResources) then
            for direction=0,5 do
                local q=Map.GetAdjacentPlot(plot:GetX(),plot:GetY(),direction)
                local profile=q and profiles[q:GetDistrictType()]
                if profile and q:GetOwner()==pid and (profile.resources[resource] or profile.specialty[resource]) then
                    local key=q:GetIndex()
                    local ring=checked[key]
                    -- Standalone protects the same sole legal Builder job
                    -- here as it does between two proposed exchanges. Ask
                    -- once per neighboring Quarter. Later customer and
                    -- building reviews reuse this city's job-aware ring.
                    if not ring then
                        ring=inspectRing(q,profile,pid,snapshot,workshop==0)
                        checked[key]=ring
                    end
                    local hosts=validHosts[profile.district.Index]
                    local allowed=hosts and hosts[resource]
                    local working=allowed and allowed[plot:GetImprovementType()] and not plot:IsImprovementPillaged()
                    local baseOnly=profile.resources[resource] and (ring.base==1 or working and ring.baseWorking==1)
                    local specOnly=profile.specialty[resource] and ring.base>0
                            and (ring.spec==1 or working and ring.specWorking==1)
                    -- A second deposit behind an unlock cannot substitute
                    -- for a repair or improvement the Builder can do today.
                    -- Reserve no extra land when two jobs are possible.
                    -- Keep this distinct from working supply and from the
                    -- final physical Base, which permits a larger trade-off.
                    local soleJob=workshop==0 and (
                        (ring.baseWorking==0 and ring.baseJobs==1 and ring.basePlot:GetIndex()==site.index)
                        or (ring.base>0 and ring.specWorking==0 and ring.specJobs==1 and ring.specPlot:GetIndex()==site.index))
                    if traceLite and soleJob and not (baseOnly or specOnly) then
                        print('CSC_LITE_ONLY_SUPPLY_JOB',Game.GetCurrentGameTurn(),pid,city:GetID(),key,site.index)
                    end
                    if baseOnly or specOnly or soleJob then
                        targets[site.index]=site
                        site.suppliers=site.suppliers or {}
                        if working and not site.suppliers[key] then
                            site.workingDependents=(site.workingDependents or 0)+1
                        end
                        site.suppliers[key]=profile.district.Index
                        -- A last working copy may have a raw substitute.
                        -- Only a true last deposit qualifies for the
                        -- one-point trade-off on customer placement.
                        if baseOnly and ring.base==1 then
                            site.lastBase=site.lastBase or {}
                            site.lastBase[key]=profile.district.Index
                        end
                        if working then site.workingSupplierRisk=true end
                    end
                end
            end
        end
    end
    return targets
end

-- All affected non-supplier alternatives must retain their original
-- private score. Unknown neighboring terrain could repeat an apparent
-- signature; a river edge is known directly on the rival footprint.
-- A clue with multiple adjacent matches would exceed the -6 deduction.
local function guardClue(rows,requireWorking)
    local hit,working,unsafe={},{},{}
    local alternatives,fog=0,false
    for _,r in ipairs(rows) do
        local g=r.geometry
        if not r.threatened then
            alternatives=alternatives+1
            if not g.known then fog=true end
        end
        for clue,count in pairs(g.clues) do
            if r.threatened and g.known and count==1 then
                hit[clue]=(hit[clue] or 0)+1
                -- Count distinct dependent Quarters per plot. Two sellers
                -- sharing one working Farm can both lose their last input.
                -- This ranks equally safe clues only. Each still deducts
                -- six private units once on a matching plot.
                working[clue]=(working[clue] or 0)+(r.site.workingDependents or 0)
            else unsafe[clue]=true end
        end
    end
    if alternatives==0 then return end
    local best,coverage,dependents=nil,0,0
    for clue,n in pairs(hit) do
        if not unsafe[clue] and (not requireWorking or working[clue]>0) and (not fog or clue=='RIVER') and
            (working[clue]>dependents or (working[clue]==dependents and
                (n>coverage or (n==coverage and clue<best)))) then
            best,coverage,dependents=clue,n,working[clue]
        end
    end
    return best
end

function servicePolicy.guardSupply(city,center,pid,turn,snapshot)
    local targets=threatened(city,pid,snapshot)
    local wanted={}
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if next(targets) and ui and ui.CanProduceItem then
        local cid=city:GetID()
        local previous=servicePolicy.previousGuards(center)
        for _,d in ipairs(guardingDistricts) do
            local atRisk,working,mappedRaw=false,false,false
            for _,site in pairs(targets) do
                if canSiteHost(site,d.Index,pid,cid) then
                    atRisk=true
                    if site.workingSupplierRisk then
                        working=true
                    else
                        for _,quarter in pairs(site.suppliers) do
                            if partners[quarter] and partners[quarter][d.Index] then mappedRaw=true;break end
                        end
                    end
                    if working and mappedRaw then break end
                end
            end
            local available=atRisk and canCityProduce(ui,snapshot,pid,cid,d.Hash)
            -- A working supplier can disappear on the first placement after
            -- growth. Standalone uses the imminent capacity window from the
            -- customer survey. Workshop can also reserve earlier than that.
            -- A mapped customer can also cover its own last raw input on
            -- the first foundation. Look ahead for that district only. Its
            -- alternative must still serve the same Quarter (checked below).
            local early=(working or mappedRaw) and not available and
                (workshop==1 and servicePolicy.canPlanDistrict(city,pid,d)
                    or workshop~=1 and servicePolicy.prepareDistrictSite(city,pid,d,ui,snapshot))
            -- A closed queue can reopen between reviews. During a longer
            -- hold recheck only previously guarded, unlocked types with a
            -- working input at stake. Never pay for the ordinary adjacency
            -- comparisons in this extra path, or carry a deduction onto
            -- an unrelated tile after ownership or geometry changes.
            local hold=working and not (available or early) and previous[d.DistrictType]
                and servicePolicy.canPlanDistrict(city,pid,d)
            if available or early or hold then
                local rows={}
                local ownedAlternative=false
                for group,sites in ipairs({snapshot.candidates,snapshot.frontier,snapshot.coastalFrontier}) do
                    for _,site in ipairs(sites) do
                        if canSiteHost(site,d.Index,pid,cid) then
                            site.geometry=site.geometry or geometry(site,pid,snapshot.visibleResources)
                            rows[#rows+1]={geometry=site.geometry,threatened=targets[site.index],site=site,owned=group==1}
                            if group==1 and not targets[site.index] then ownedAlternative=true end
                        end
                    end
                end
                local clue=ownedAlternative and (available or working) and guardClue(rows,not available)
                if not clue and ownedAlternative and available then
                    clue=servicePolicy.guardThreshold(city,pid,d,rows)
                end
                if not clue and ownedAlternative and working and not hold then
                    local target,alternative
                    clue,target,alternative=servicePolicy.guardWithAlternative(city,pid,d,rows,snapshot)
                    if clue then print('CSC_LITE_WORKING_SUPPLY_GUARD',turn,pid,cid,d.DistrictType,clue,target,alternative,available) end
                end
                -- A customer can cover its Quarter's last raw deposit on
                -- the turn a population slot opens. Keep evaluating the
                -- same supplier and adjacent alternative after admission.
                -- A clean general guard, if available, already won above.
                if not clue and ownedAlternative and mappedRaw and not hold then
                    local target,alternative
                    clue,target,alternative=servicePolicy.guardWithAlternative(city,pid,d,rows,snapshot,true)
                    if clue and center:GetProperty('CSC_AI_GUARD_'..d.DistrictType..'__'..clue)~=1 then
                        print('CSC_LITE_RAW_SUPPLY_GUARD',turn,pid,cid,d.DistrictType,clue,target,alternative)
                    end
                end
                if not clue and ownedAlternative and not hold and servicePolicy.guardLastBase then
                    local target,alternative,deficit,spill
                    clue,target,alternative,deficit,spill=servicePolicy.guardLastBase(city,pid,d,rows,snapshot)
                    if clue and traceLite then
                        print('CSC_LITE_LAST_BASE',turn,pid,cid,d.DistrictType,clue,target,alternative,deficit,spill)
                    end
                end
                -- A signed deduction shares the customer's search budget.
                -- After a failed search, only the same host can revalidate
                -- a previously published bundle, without a second search.
                if not clue and ownedAlternative and not hold
                        and (snapshot.canProtect or snapshot.retryGuardHost==d.Index)
                        and servicePolicy.weightedHosts[replacements[d.Index] or d.Index] then
                    servicePolicy.considerExactGuard(city,pid,d,rows,snapshot)
                end
                if clue and snapshot.customerKeys and snapshot.customerKeys[
                        'CSC_AI_GUARD_'..d.DistrictType..'__'..clue:gsub('_AT_%d+$','')] then
                    clue=nil
                end
                if clue then
                    local rule='CSC_AI_GUARD_'..d.DistrictType..'__'..clue
                    wanted[#wanted+1]=rule
                    if traceLite and hold then
                        print('CSC_LITE_HELD_SUPPLY_GUARD',turn,pid,cid,d.DistrictType,clue)
                    end
                    if center:GetProperty(rule)~=1 then
                        print('CSC_LITE_SUPPLY_GUARD',turn,pid,cid,d.DistrictType,clue)
                    end
                end
            end
        end
    end
    setGuards(city,center,wanted)
    if servicePolicy.finishGuard then servicePolicy.finishGuard(city,center,pid,turn,snapshot) end
end
-- Startup receipt distinguishes an installed policy from an eligible city
-- actually activating a deduction during the game.
print('CSC_LITE_SUPPLY_READY',registered,#guardingDistricts)

-- Optional stock fallback for an ordinary customer about to consume a
-- mapped supplier. Reuse the guard survey. Compare real adjacency only
-- when the original one-match clue cannot protect that choice.
local ordinaryYields={'YIELD_FOOD','YIELD_PRODUCTION','YIELD_GOLD','YIELD_SCIENCE','YIELD_CULTURE','YIELD_FAITH'}

local function noWorse(left,right)
    local stronger=false
    for _,yieldType in ipairs(ordinaryYields) do
        local a,b=left[yieldType],right[yieldType]
        if a<b then return false,false end
        if a>b then stronger=true end
    end
    return true,stronger
end

local function ordinaryAdjacency(row,ui,pid,cid,district)
    -- One site belongs to this city's current survey. The customer and
    -- supplier passes may both read it. Only the six ordinary components
    -- are compared here, so changes to private cues do not invalidate it.
    local site=row.site
    if site and site.exchangeYields and row.ordinaryAdjacency==nil then
        row.ordinaryAdjacency=site.exchangeYields[district]
    end
    if row.ordinaryAdjacency==nil then
        -- Request the six comparison values directly. An older UI ignores
        -- the optional argument and returns the complete preview instead.
        local read=ui.GetDistrictAdjacency(pid,cid,row.geometry.index,district,workshop==0)
        row.ordinaryAdjacency=false
        if read and read.available and read.plotDistrict and read.plotDistrict<0 and read.yields then
            local projected=read.yields
            for _,yieldType in ipairs(ordinaryYields) do
                if type(projected[yieldType])~='number' then return end
            end
            row.ordinaryAdjacency=projected
        end
        if site and (workshop==0 or row.cachePreview) then
            site.exchangeYields=site.exchangeYields or {}
            site.exchangeYields[district]=row.ordinaryAdjacency
        end
    end
    return row.ordinaryAdjacency
end

local function joinsPreservedQuarter(site,suppliers,host)
    local x,y=site.plot:GetX(),site.plot:GetY()
    for direction=0,5 do
        local q=Map.GetAdjacentPlot(x,y,direction)
        local quarter=q and suppliers[q:GetIndex()]
        if quarter and partners[quarter] and partners[quarter][host] then return true end
    end
    return false
end

local function weaknessAgainst(target,rows,ui,pid,cid,district)
    local yields=ordinaryAdjacency(target,ui,pid,cid,district)
    if not yields then return end
    local weaker,anchor={},false
    for _,row in ipairs(rows) do
        if not row.threatened then
            local alternative=ordinaryAdjacency(row,ui,pid,cid,district)
            if alternative then
                local dominates,strict=noWorse(yields,alternative)
                weaker[row.geometry.index]=dominates and strict
                if row.owned and noWorse(alternative,yields)
                        and joinsPreservedQuarter(row.site,target.site.suppliers,district) then
                    anchor=true
                end
            end
        end
    end
    if anchor then return weaker end
end

local function thresholdCollateral(rows,clue,threshold,weaker)
    local collateral=0
    for _,row in ipairs(rows) do
        local count=row.geometry.clues[clue] or 0
        -- With Amount -1 stock uses signed integer division. Cap the
        -- effect at one on every surveyed plot, including weaker rivals.
        if count>=2*threshold then return end
        if not row.threatened and count>=threshold then
            if not weaker[row.geometry.index] then return end
            collateral=collateral+1
        end
    end
    return collateral
end

function servicePolicy.guardThreshold(city,pid,host,rows)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.GetDistrictAdjacency then return end
    for _,row in ipairs(rows) do
        -- A hidden neighbor could make a rival reach any terrain threshold.
        if not row.geometry.known then return end
    end
    local best,fewest=nil,nil
    local cid=city:GetID()
    for _,target in ipairs(rows) do
        local mapped=false
        for _,quarter in pairs(target.site.suppliers or {}) do
            if partners[quarter] and partners[quarter][host.Index] then mapped=true;break end
        end
        if target.threatened and mapped then
            local weaker=weaknessAgainst(target,rows,ui,pid,cid,host.Index)
            if weaker then
                for clue,threshold in pairs(target.geometry.clues) do
                    if threshold>=2 and clue:sub(1,8)=='TERRAIN_' then
                        local collateral=thresholdCollateral(rows,clue,threshold,weaker)
                        local rule=clue..'_AT_'..threshold
                        if collateral and (not best or collateral<fewest or (collateral==fewest and rule<best)) then
                            best,fewest=rule,collateral
                        end
                    end
                end
            end
        end
    end
    return best
end

do
-- Native plot placement can admit a rival civilization's replacement before
-- the stock queue checks its faction. Resolve the real district family for
-- site guidance without requiring the district to be producible this turn.
local availableByPlayer={}
function servicePolicy.nativeDistrictType(pid,district)
    local types=availableByPlayer[pid]
    if not types then
        -- Civilization and inherited leader traits are fixed for the seat.
        -- Cache the selected family types for this loaded game only.
        local traits,unique={},{}
        local config=PlayerConfigurations and PlayerConfigurations[pid]
        if config then
            local civ,leader=config:GetCivilizationTypeName(),config:GetLeaderTypeName()
            for row in GameInfo.CivilizationTraits() do
                if row.CivilizationType==civ then traits[row.TraitType]=true end
            end
            local visited={}
            while leader and not visited[leader] do
                visited[leader]=true
                for row in GameInfo.LeaderTraits() do
                    if row.LeaderType==leader then traits[row.TraitType]=true end
                end
                local def=GameInfo.Leaders[leader]
                leader=def and def.InheritFrom
            end
            for def in GameInfo.Districts() do
                local parent=replacements[def.Index]
                if parent and (not def.TraitType or def.TraitType=='' or traits[def.TraitType]) then
                    -- Multiple replacements for one seat leave the early
                    -- policy without a unique native type to protect.
                    if unique[parent]~=nil then unique[parent]=false else unique[parent]=def.Index end
                end
            end
        end
        types={traits=traits,unique=unique}
        availableByPlayer[pid]=types
    end
    if district.TraitType and district.TraitType~='' and not types.traits[district.TraitType] then return false end
    local family=replacements[district.Index] or district.Index
    local chosen=types.unique[family]
    return chosen==nil or chosen==district.Index
end

-- Before its host exists the queue rejects every building, including the
-- right one. Use the same fixed seat traits as the district check to avoid
-- forecasting another civilization's unique or its replaced parent.
function servicePolicy.nativeBuyer(pid,item)
    local types=availableByPlayer[pid]
    if not types then return false end
    if not types.buyers then
        types.buyers={}
        for row in GameInfo.BuildingReplaces() do
            local b=GameInfo.Buildings[row.CivUniqueBuildingType]
            if b and b.TraitType and types.traits[b.TraitType] then
                types.buyers[row.ReplacesBuildingType]=true
            end
        end
    end
    return not types.buyers[item.BuildingType]
        and (not item.TraitType or item.TraitType=='' or types.traits[item.TraitType])
end

-- A Quarter can leave space for a district before its technology arrives.
-- Only compare that future footprint when the city lacks the player's
-- actual district variant. The spatial preview still checks the plot.
function servicePolicy.missingDistrict(city,pid,district)
    return servicePolicy.nativeDistrictType(pid,district)
        and not city:GetDistricts():HasDistrict(district.Index)
end

-- A customer bid or a supplier guard changes the current decision. For
-- those two uses, wait for the real unlock even when a slot is imminent.
function servicePolicy.canPlanDistrict(city,pid,district)
    if not servicePolicy.missingDistrict(city,pid,district) then return false end
    local player=Players[pid]
    local tech=district.PrereqTech and GameInfo.Technologies[district.PrereqTech]
    local civic=district.PrereqCivic and GameInfo.Civics[district.PrereqCivic]
    return (not district.PrereqTech or tech and player:GetTechs():HasTech(tech.Index))
        and (not district.PrereqCivic or civic and player:GetCulture():HasCivic(civic.Index))
end

-- The SQL single-count guard deducts six private placement units. The
-- counted terrain variant deducts one at its threshold. A matching
-- inferior alternative can take the same deduction as the supplier.
-- The district must still have clear, owned land
-- at least as good in every ordinary yield as the supplier it would take.
-- Compare previews lazily; each row caches one read for this district.
local function protectedAlternative(target,rows,ui,pid,cid,district,snapshot,clue,step,requirePartner)
    local anchor,spill=nil,0
    for _,row in ipairs(rows) do
        local count=row.geometry.clues[clue] or 0
        if count>=2*step then return end -- A larger deduction exceeds the tested band.
        if not row.threatened then
            if count>=step then
                local ordinary=ordinaryAdjacency(row,ui,pid,cid,district)
                local current=ordinaryAdjacency(target,ui,pid,cid,district)
                if not ordinary or not current then return end
                local dominates,strict=noWorse(current,ordinary)
                if not dominates or not strict then return end
                spill=spill+1
            elseif row.owned and (not anchor or row.geometry.index<anchor)
                    and not visibleResource(Players[pid],row.site.plot:GetResourceType(),snapshot.visibleResources)
                    and (not requirePartner or joinsPreservedQuarter(row.site,target.site.suppliers,district)) then
                local ordinary=ordinaryAdjacency(row,ui,pid,cid,district)
                local current=ordinaryAdjacency(target,ui,pid,cid,district)
                if ordinary and current and noWorse(ordinary,current) then anchor=row.geometry.index end
            end
        end
    end
    return anchor,spill
end

function servicePolicy.guardWithAlternative(city,pid,district,rows,snapshot,requireRawPartner)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.GetDistrictAdjacency then return end
    -- Include frontier alternatives. An unseen ring could change which
    -- sites match. Only use rules registered by the loaded SQL catalogue.
    for _,row in ipairs(rows) do if not row.geometry.known then return end end
    local best,bestSpill,supplier,alternative
    for _,target in ipairs(rows) do
        if target.threatened and (requireRawPartner and not target.site.workingSupplierRisk or
                not requireRawPartner and target.site.workingSupplierRisk) then
            local cid=city:GetID()
            for clue,count in pairs(target.geometry.clues) do
                if count==1 or (count>=2 and clue:sub(1,8)=='TERRAIN_') then
                    local suffix=count==1 and clue or clue..'_AT_'..count
                    local rule='CSC_AI_GUARD_'..district.DistrictType..'__'..suffix
                    if guardIds[DB.MakeHash(rule)] then
                        local anchor,spill=protectedAlternative(target,rows,ui,pid,cid,district.Index,snapshot,clue,count,requireRawPartner)
                        -- Prefer less spill. Stable rule and plot IDs settle
                        -- ties independently of Lua table iteration order.
                        if anchor and (not best or spill<bestSpill or (spill==bestSpill and
                                (suffix<best or (suffix==best and target.geometry.index<supplier)))) then
                            best,bestSpill,supplier,alternative=suffix,spill,target.geometry.index,anchor
                        end
                    end
                end
            end
        end
    end
    return best,supplier,alternative
end

-- A mapped customer can get its own standing adjacency point by
-- consuming the last input. Seven of eight direct Workshop losses in
-- the Stage 3 audit also received the +4 breakpoint award. In five
-- cases the site was exactly at four. Let a viable pair concede one
-- ordinary point if a -1 private threshold can preserve the input.
-- Keep this terrain trade-off separate from the district-pair fallback.
local function ordinaryDeficit(original,alternative)
    local missing=0
    for _,yieldType in ipairs(ordinaryYields) do
        missing=missing+math.max(0,original[yieldType]-alternative[yieldType])
    end
    return missing
end

local function safeThreshold(rows,target,anchor,clue,threshold,ui,pid,cid,district)
    local spill=0
    for _,row in ipairs(rows) do
        local count=row.geometry.clues[clue] or 0
        -- Unknown neighbors only matter when they can reach the threshold.
        if not row.geometry.known and count+(row.geometry.unknown or 6)>=threshold then return end
        if count>=2*threshold then return end
        if row~=target and count>=threshold then
            if row==anchor or row.threatened then return end
            local other=ordinaryAdjacency(row,ui,pid,cid,district)
            if not other then return end
            local _,belowTarget=noWorse(target.ordinaryAdjacency,other)
            local _,belowAnchor=noWorse(anchor.ordinaryAdjacency,other)
            if not belowTarget or not belowAnchor then return end
            spill=spill+1
        end
    end
    return spill
end

-- When protecting the last deposit, a viable fallback can be elsewhere
-- in the city. Never count either end of the current exchange as free.
-- A fallback establishes that the loss is avoidable. It earns no bonus.
local function freeGuardAlternative(row,pid,snapshot)
    if not row.owned or row.threatened then return false end
    local plan=snapshot.chosenExchange
    if plan and (row.site.index==plan.source or row.site.index==plan.target) then return false end
    return not visibleResource(Players[pid],row.site.plot:GetResourceType(),snapshot.visibleResources)
end

function servicePolicy.guardLastBase(city,pid,host,rows,snapshot)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    -- Single and signed clues can have several beneficiaries. Preserve
    -- them all, even if the trace only names the preferred plot.
    if not ui or not ui.GetDistrictAdjacency
            or snapshot.actualCustomer and snapshot.actualCustomer.host==host.Index
            or snapshot.singleCustomerSite and snapshot.singleCustomerSite.host==host.DistrictType then return end
    local cid=city:GetID()
    local best
    local function consider(target,anchor,clue,threshold,deficit)
        local rule=clue..'_AT_'..threshold
        if not guardIds[DB.MakeHash('CSC_AI_GUARD_'..host.DistrictType..'__'..rule)] then return end
        local spill=safeThreshold(rows,target,anchor,clue,threshold,ui,pid,cid,host.Index)
        if not spill then return end
        local dependents=target.site.workingDependents or 0
        -- Stable ties across reviews, independently of Lua table order.
        local use=not best
        if best then
            if dependents~=best.dependents then use=dependents>best.dependents
            elseif deficit~=best.deficit then use=deficit<best.deficit
            elseif spill~=best.spill then use=spill<best.spill
            elseif target.site.index~=best.target then use=target.site.index<best.target
            elseif anchor.site.index~=best.anchor then use=anchor.site.index<best.anchor
            else use=rule<best.rule end
        end
        if not use then return end
        best={rule=rule,target=target.site.index,anchor=anchor.site.index,
            dependents=dependents,deficit=deficit,spill=spill}
    end
    local function compare(target,anchor,pair)
        if not anchor.owned or anchor.threatened or not anchor.geometry.known then return end
        if pair then
            if (anchor.geometry.clues.ANY_DISTRICT or 0)>=2 or not freeGuardAlternative(anchor,pid,snapshot) then return end
        elseif visibleResource(Players[pid],anchor.site.plot:GetResourceType(),snapshot.visibleResources)
                or not joinsPreservedQuarter(anchor.site,target.site.lastBase,host.Index) then return end
        local wanted=ordinaryAdjacency(target,ui,pid,cid,host.Index)
        local alternative=ordinaryAdjacency(anchor,ui,pid,cid,host.Index)
        if not wanted or not alternative then return end
        local deficit=ordinaryDeficit(wanted,alternative)
        if deficit>1 then return end
        if pair then
            consider(target,anchor,'ANY_DISTRICT',2,deficit)
            return
        end
        for clue,count in pairs(target.geometry.clues) do
            if count>=2 and clue:sub(1,8)=='TERRAIN_' and (anchor.geometry.clues[clue] or 0)<count then
                consider(target,anchor,clue,count,deficit)
            end
        end
    end
    local function scan(pair)
        for _,target in ipairs(rows) do
            if target.site.lastBase and target.geometry.known and
                    (not pair or target.owned and (target.geometry.clues.ANY_DISTRICT or 0)>=2) then
                for _,quarter in pairs(target.site.lastBase) do
                    if partners[quarter] and partners[quarter][host.Index] then
                        for _,anchor in ipairs(rows) do compare(target,anchor,pair) end
                        break
                    end
                end
            end
        end
    end
    scan(false)
    -- In Haddington and Tenayuca, the Hub's +3 site consumed the only
    -- Base beside a Quarter. The clear +2 alternative had fewer than two
    -- district neighbors. At weight six, a single -1 per pair spared both
    -- deposits through T97. Keep the lighter terrain guard if possible.
    -- AI-N176: the district count can switch on at purchase. safeThreshold
    -- checks that larger count even on the frontier. Until purchase a
    -- zero deduction is safe because this rule has no positive component.
    if workshop==0 and not best then scan(true) end
    if best then return best.rule,best.target,best.anchor,best.deficit,best.spill end
end

-- A district that would erase its own last input can still have a
-- competitive site elsewhere in the city. That site is evidence the
-- loss is avoidable. It earns no preference and need not serve the
-- same Quarter. Leave all the alternatives to the normal comparison.
function servicePolicy.considerExactGuard(city,pid,host,rows,snapshot)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.GetDistrictAdjacency then return end
    local cid=city:GetID()
    local function consider(target,anchor)
        if not freeGuardAlternative(anchor,pid,snapshot) then return end
        local before=ordinaryAdjacency(target,ui,pid,cid,host.Index)
        local after=ordinaryAdjacency(anchor,ui,pid,cid,host.Index)
        if not before or not after then return end
        local gap=ordinaryDeficit(before,after)
        if gap>1 then return end
        local working=target.site.workingDependents or 0
        -- Keep at most one witness per deposit and host during this
        -- survey. A single exact expression may protect the same input
        -- from several independently eligible customer districts. Never
        -- add candidates during a retry of one saved host.
        if workshop==0 and snapshot.canProtect then
            snapshot.guardCandidates=snapshot.guardCandidates or {}
            local plot=target.site.index
            local hosts=snapshot.guardCandidates[plot] or {}
            snapshot.guardCandidates[plot]=hosts
            if not hosts[host.Index] or gap<hosts[host.Index].gap then
                hosts[host.Index]={host=host,rows=rows,target=target,gap=gap}
            end
        end
        local best=snapshot.exactGuard
        -- Protect working inputs first. Prefer the least sacrifice, then
        -- stable district and plot indices regardless of iteration order.
        local use=not best
        if best then
            if working~=best.working then use=working>best.working
            elseif gap~=best.gap then use=gap<best.gap
            elseif host.Index~=best.host.Index then use=host.Index<best.host.Index
            elseif target.site.index~=best.target.site.index then use=target.site.index<best.target.site.index
            else use=anchor.site.index<best.anchor end
        end
        if not use then return end
        snapshot.exactGuard={host=host,rows=rows,target=target,working=working,gap=gap,anchor=anchor.site.index}
    end
    for _,row in ipairs(rows) do if not row.geometry.known then return end end
    for _,row in ipairs(rows) do
        if row.owned and row.site.lastBase then
            for _,quarter in pairs(row.site.lastBase) do
                if partners[quarter] and partners[quarter][host.Index] then
                    for _,anchor in ipairs(rows) do consider(row,anchor) end
                    break
                end
            end
        end
    end
end
end

-- Compile the Service definitions once for this gameplay context. The
-- investment, customer and research passes below share the same reader.
-- This is the catalogue from the retired planner, scoped here so no other
-- gameplay module, native extension or player-specific cache is needed.
local CSC_AI_EconomyFacts={}
do
    local F=CSC_AI_EconomyFacts
    local serviceCatalogue

    function F.ServiceCatalogue()
        -- Compile only definitions, once per loaded game. Follow the SAME producer
        -- attachments, child effects and requirements as gameplay: no second list
        -- of Service amounts, customer buildings or civic names lives in AI policy.
        -- Display-building grants, slots and properties are not recurring benefits.
        if serviceCatalogue then return serviceCatalogue end
        local result={byProducer={},byService={},omissions={},replacements={}}
        if not GameInfo.BuildingModifiers or not GameInfo.Modifiers or not GameInfo.DynamicModifiers
            or not GameInfo.Requirements or not GameInfo.RequirementArguments
            or not GameInfo.RequirementSetRequirements then return result end
        if GameInfo.BuildingReplaces then for row in GameInfo.BuildingReplaces()do
            result.replacements[row.CivUniqueBuildingType]=row.ReplacesBuildingType
        end end
        local kinds={EFFECT_ADJUST_CITY_GROWTH='GROWTH',
            EFFECT_ADJUST_DISTRICT_GREAT_PERSON_POINTS='PSEUDOYIELD',
            EFFECT_ADJUST_DISTRICT_TOURISM_CHANGE='TOURISM',
            EFFECT_ADJUST_CITY_YIELD_MODIFIER='YIELD_PERCENT',
            EFFECT_ADJUST_UNIT_TAG_ERA_PRODUCTION='NAVAL_PRODUCTION_PERCENT',
            EFFECT_ADJUST_BUILDING_HOUSING='HOUSING'}
        local stages,roots,children,wanted,args={},{},{},{},{}
        for row in GameInfo.CSC_QuarterFlowBuildings()do stages[row.BuildingType]=row end
        local wonderByProperty,serviceByGate={},{}
        if GameInfo.CSC_QuarterWonderServices then
            for row in GameInfo.CSC_QuarterWonderServices()do wonderByProperty[row.ActivationProperty]=row end
        end
        local function serviceGate(quarter,modifier)
            return table.concat({quarter,modifier.OwnerRequirementSetId or '',modifier.SubjectRequirementSetId or ''},':')
        end
        -- Gameplay's Service presentation anchors name the logical Service.
        -- Its other benefit wrappers share the exact owner/recipient gate pair.
        if GameInfo.CSC_AbilityAttachModifiers then
            for anchor in GameInfo.CSC_AbilityAttachModifiers()do
                local modifier=GameInfo.Modifiers[anchor.ModifierId]
                if modifier and anchor.AbilityIconTarget then
                    local key=serviceGate(anchor.NotificationQuarter,modifier)
                    local previous=serviceByGate[key]
                    if previous==nil then serviceByGate[key]=anchor.AbilityIconTarget
                    elseif previous~=anchor.AbilityIconTarget then serviceByGate[key]=false end
                end
            end
        end
        for row in GameInfo.BuildingModifiers()do if stages[row.BuildingType]then
            roots[#roots+1]=row;wanted[row.ModifierId]=true
        end end
        for row in GameInfo.ModifierArguments()do if row.Name=='ModifierId'then children[row.ModifierId]=row.Value end end
        local paths={}
        for _,root in ipairs(roots)do
            local id=root.ModifierId;local path={}
            for depth=1,8 do
                local modifier=GameInfo.Modifiers[id]
                local definition=modifier and GameInfo.DynamicModifiers[modifier.ModifierType]
                if not definition then break end
                path[#path+1]=modifier;wanted[id]=true
                if kinds[definition.EffectType]then
                    paths[#paths+1]={root=root,path=path,kind=kinds[definition.EffectType],leaf=id};break
                elseif definition.EffectType=='EFFECT_ATTACH_MODIFIER'and children[id]then id=children[id]
                else break end
            end
        end
        for row in GameInfo.ModifierArguments()do if wanted[row.ModifierId]then
            args[row.ModifierId]=args[row.ModifierId]or{};args[row.ModifierId][row.Name]=row.Value
        end end
        -- These temporary indices are discarded after compilation. They make the
        -- bounded recursive gate walk linear in loaded rows, not a database scan
        -- for every candidate. Property aliases can expand their producer-owned
        -- setter's requirements; unrecognized property gates remain omissions.
        local members,reqArgs,propertyOwners={},{},{}
        for row in GameInfo.RequirementSetRequirements()do
            local list=members[row.RequirementSetId]or{};members[row.RequirementSetId]=list;list[#list+1]=row.RequirementId
        end
        for row in GameInfo.RequirementArguments()do
            local a=reqArgs[row.RequirementId]or{};reqArgs[row.RequirementId]=a;a[row.Name]=row.Value
        end
        for _,root in ipairs(roots)do
            local a=args[root.ModifierId]or{};local m=GameInfo.Modifiers[root.ModifierId]
            if a.Key and tonumber(a.Amount)==1 and m then propertyOwners[a.Key]=m.OwnerRequirementSetId end
        end
        local requirementKinds={REQUIREMENT_PLAYER_HAS_CIVIC=true,REQUIREMENT_PLAYER_HAS_TECHNOLOGY=true,
            REQUIREMENT_COLLECTION_COUNT_ATLEAST=true,REQUIREMENT_REQUIREMENTSET_IS_MET=true,
            REQUIREMENT_PLOT_RESOURCE_TAG_MATCHES=true,REQUIREMENT_PLOT_ADJACENT_TO_OWNER=true,
            REQUIREMENT_PLOT_DISTRICT_TYPE_MATCHES=true,REQUIREMENT_CITY_HAS_BUILDING=true,
            REQUIREMENT_PLOT_PROPERTY_MATCHES=true,REQUIREMENT_CITY_HAS_X_POPULATION=true}
        local function wonderGate(requirement,args)
            if requirement and requirement.RequirementType=='REQUIREMENT_PLOT_PROPERTY_MATCHES'
                and (args.PropertyMinimum==1 or args.PropertyMinimum=='1') and not args.PropertyMaximum
                and not args.PropertyValue then return wonderByProperty[args.PropertyName] end
        end
        local function witnessed(set,witness,wonder,visiting)
            -- Partial Boolean evaluation: this exact receiving host proves its own
            -- subject set. It can therefore prove one branch of a customer ANY,
            -- without satisfying unrelated Wonder branches or discarding extra
            -- gates from an ALL. No amount/research/material gate is skipped here.
            if set==witness then return true end
            if not set or not members[set]then return false end
            visiting=visiting or{};if visiting[set]then return false end
            visiting[set]=true
            local d=GameInfo.RequirementSets and GameInfo.RequirementSets[set]
            local any=d and d.RequirementSetType=='REQUIREMENTSET_TEST_ANY'
            local passed=not any
            for _,id in ipairs(members[set])do
                local r,a=GameInfo.Requirements[id],reqArgs[id]or{}
                local nested=r and r.RequirementType=='REQUIREMENT_REQUIREMENTSET_IS_MET'
                    or r and r.RequirementType=='REQUIREMENT_COLLECTION_COUNT_ATLEAST'
                        and a.CollectionType=='COLLECTION_PLAYER_DISTRICTS'and(tonumber(a.Count)or 1)<=1
                local ok=r and not(r.Inverse==1 or r.Inverse==true)
                    and(r.RequirementType=='REQUIREMENT_PLOT_ADJACENT_TO_OWNER'
                        or wonder and wonderGate(r,a)==wonder
                        or nested and witnessed(a.RequirementSetId,witness,wonder,visiting))
                if any then passed=passed or ok else passed=passed and ok end
            end
            visiting[set]=nil;return passed==true
        end
        local function gates(set,output,visiting,minimumCount)
            if not set then return end
            visiting=visiting or{}
            if visiting[set]then output.unknown=true;return end
            local definition=GameInfo.RequirementSets and GameInfo.RequirementSets[set]
            if output.owner and definition and definition.RequirementSetType=='REQUIREMENTSET_TEST_ANY'
                and witnessed(set,output.witness,output.witnessWonder)then return end
            if not members[set]or definition and definition.RequirementSetType~='REQUIREMENTSET_TEST_ALL'then
                output.unknown=true;return
            end
            visiting[set]=true
            for _,id in ipairs(members[set]or{})do
                local r=GameInfo.Requirements[id];local a=reqArgs[id]or{}
                if not r or not requirementKinds[r.RequirementType]then output.unknown=true end
                if r and(r.Inverse==1 or r.Inverse==true)then output.unknown=true end
                if a.CivicType then output.civics[a.CivicType]=true end
                if a.TechnologyType then output.techs[a.TechnologyType]=true end
                if a.TechType then output.techs[a.TechType]=true end
                if a.BuildingType then output.buildings[a.BuildingType]=true end
                if a.DistrictType then output.districts[a.DistrictType]=true end
                for _,name in ipairs({'Tag','ResourceClassType','ResourceClass'})do
                    if a[name]then output.tags[a[name]]=math.max(output.tags[a[name]]or 0,minimumCount or 1)end
                end
                if r and r.RequirementType=='REQUIREMENT_CITY_HAS_X_POPULATION'then
                    local count=tonumber(a.Amount or a.Population)
                    if count then output.population=math.max(output.population or 0,count)else output.unknown=true end
                end
                if a.RequirementSetId then
                    if output.owner and a.CollectionType=='COLLECTION_PLAYER_DISTRICTS'then
                        -- The root's "some customer exists" gate is satisfied by
                        -- this contribution's own admitted recipient. Expanding an
                        -- ANY of other venues/Wonders would wrongly require all of
                        -- them, or let an unrelated unknown Wonder disable Theater.
                        if(tonumber(a.Count)or 1)>1
                            or not witnessed(a.RequirementSetId,output.witness,output.witnessWonder)then output.unknown=true end
                    elseif a.CollectionType and a.CollectionType~='COLLECTION_PLAYER_IMPROVEMENTS'then output.unknown=true
                    else gates(a.RequirementSetId,output,visiting,tonumber(a.Count)or minimumCount)end
                end
                if a.PropertyName then
                    local host=not output.owner and wonderGate(r,a)
                    if host then
                        -- This marker is derived by gameplay from supply, producer
                        -- and the exact completed Wonder. Forecast that same link
                        -- without requiring the before-world's marker to be set.
                        if output.wonder and output.wonder~=host then output.unknown=true end
                        output.wonder=host
                    else
                        local owner=propertyOwners[a.PropertyName]
                        if owner then gates(owner,output,visiting)else output.unknown=true end
                    end
                end
            end
            visiting[set]=nil
        end
        local function gate(set,owner,witness,wonder)
            local g={civics={},techs={},tags={},buildings={},districts={},owner=owner,witness=witness,witnessWonder=wonder}
            gates(set,g);return g
        end
        for _,p in ipairs(paths)do
            local root=p.path[1];local a=args[p.leaf]or{};local stage=stages[p.root.BuildingType]
            local subject=gate(root.SubjectRequirementSetId,false)
            local owner=gate(root.OwnerRequirementSetId,true,root.SubjectRequirementSetId,subject.wonder)
            local leaf=p.path[#p.path];local amount=tonumber(a.Amount)
            local rootType=GameInfo.DynamicModifiers[root.ModifierType]
            local leafType=GameInfo.DynamicModifiers[leaf.ModifierType]
            local buyerCount=0;for _ in pairs(subject.buildings)do buyerCount=buyerCount+1 end
            local shape=#p.path==2 and rootType.CollectionType=='COLLECTION_PLAYER_DISTRICTS'
                and leafType.CollectionType=='COLLECTION_OWNER'and not leaf.OwnerRequirementSetId
            if next(owner.buildings)or next(subject.civics)or next(subject.techs)or next(subject.tags)then shape=false end
            local recipient=(buyerCount==1 and not subject.wonder)or(buyerCount==0 and subject.wonder)
            if shape and amount and amount>0 and root.OwnerRequirementSetId and not owner.unknown and not subject.unknown
                and recipient and leaf.SubjectRequirementSetId==nil then
                local row={id=root.ModifierId..'/'..p.leaf,root=root.ModifierId,leaf=p.leaf,
                    source=p.root.BuildingType,quarter=stage.QuarterKey,stage=stage.Stage,kind=p.kind,
                    amount=amount,owner=owner,subject=subject,yield=a.YieldType,
                    unitClass=a.UnitPromotionClass,era=a.EraType}
                if p.kind=='PSEUDOYIELD'then
                    local gp=GameInfo.GreatPersonClasses and GameInfo.GreatPersonClasses[a.GreatPersonClassType]
                    row.pseudoYield=gp and gp.PseudoYieldType
                elseif p.kind=='TOURISM'then row.kind='PSEUDOYIELD';row.pseudoYield='PSEUDOYIELD_TOURISM'end
                local service=subject.wonder and subject.wonder.ServiceType or serviceByGate[serviceGate(row.quarter,root)]
                if service then
                    local building=GameInfo.Buildings and GameInfo.Buildings[service]
                    local entry=result.byService[service]or{quarter=row.quarter,stage=row.stage,
                        citizenSlots=building and building.CitizenSlots or 0,effects={}}
                    row.service=service
                    entry.effects[#entry.effects+1]=row
                    result.byService[service]=entry
                end
                local list=result.byProducer[row.source]or{};result.byProducer[row.source]=list;list[#list+1]=row
            else result.omissions[#result.omissions+1]=p.root.ModifierId..': unmodeled Service gate'end
        end
        for _,list in pairs(result.byProducer)do table.sort(list,function(a,b)return a.id<b.id end)end
        serviceCatalogue=result;return result
    end
end

-- Local building forecasts for both Lite profiles. Keep the normal
-- player-wide requests above. Here the signal belongs to just one city,
-- where the private yield can affect the next building comparison.
-- RHAI5 may found a Quarter well before Civ invests Production in it.
-- A neighboring buyer can start during that interval.
do
    local prefix='CSC_AI_READY_'
    local primaryKey='CSC_AI_LITE_READY_BUILDING'
    local secondaryKey='CSC_AI_LITE_SECOND_READY_BUILDING'
    local plotKey='CSC_AI_LITE_READY_PLOT'
    local sourceKey='CSC_AI_LITE_BUILDING_SOURCE'
    local targetKey='CSC_AI_LITE_BUILDING_TARGET'

    -- Compile authored trades once. A district or stage by itself cannot
    -- establish who sells to whom. A unique building can inherit its
    -- parent's mapping, but must pass the actual city's eligibility check.
    local sellers,baseBuilding={},{}
    -- Compile the population-scaled sale once for the same seller/buyer
    -- lookup used by building selection. A native district comparison can
    -- have dozens of rivals. Never walk the transaction tables per plot.
    local saleLegs={}
    if workshop==0 and GameInfo.CSC_BuildingTransactionYields then
        for leg in GameInfo.CSC_BuildingTransactionYields() do
            local list=saleLegs[leg.TransactionId] or {}
            list[#list+1]={yield=leg.YieldType,amount=leg.AmountPerUnit}
            saleLegs[leg.TransactionId]=list
        end
    end
    for row in GameInfo.CSC_BuildingTransactions() do
        if row.SpatialRule=='ADJACENT_OWNED' then
            local source=GameInfo.Buildings[row.SourceBuildingType]
            local buyer=GameInfo.Buildings[row.PartnerBuildingType]
            if source and buyer then
                sellers[buyer.Index]=sellers[buyer.Index] or {}
                -- Other quantity rules remain valid trades for investment.
                -- They give no terrain concession under the current model.
                local legs=row.QuantityKind=='PARTNER_POPULATION' and saleLegs[row.TransactionId]
                sellers[buyer.Index][source.Index]=legs and
                    {id=row.TransactionId,rate=row.QuantityAmount,legs=legs} or true
            end
        end
    end
    for row in GameInfo.BuildingReplaces() do
        local parent=GameInfo.Buildings[row.ReplacesBuildingType]
        local child=GameInfo.Buildings[row.CivUniqueBuildingType]
        if parent and child then baseBuilding[child.Index]=parent.Index end
    end
    local function trades(source,buyer)
        local original=baseBuilding[source]
        local direct=sellers[buyer]
        local inherited=sellers[baseBuilding[buyer]]
        return (direct and (direct[source] or direct[original]))
            or (inherited and (inherited[source] or inherited[original]))
    end

    -- Only a mapped transaction can be a candidate. The Service catalogue
    -- distinguishes a Temple that can host Sacristan from a Market which
    -- buys the same output but cannot host that Service. Count each physical
    -- link once, irrespective of how many modifiers grant the benefit.
    local catalogue=CSC_AI_EconomyFacts.ServiceCatalogue()
    -- Standalone can also identify Services whose benefits are scripted
    -- instead of expressed as an ordinary yield. Reuse the activation
    -- reader for the exact producer and customer, including Wonder hosts.
    local recipients,venues={},{}
    servicePolicy.venueBuildings={}
    if workshop==0 and GameInfo.CSC_AI_ServiceResearch then
        for rule in GameInfo.CSC_AI_ServiceResearch() do
            local producer=GameInfo.Buildings[rule.Producer]
            local buyer=GameInfo.Buildings[rule.Customer]
            if producer and buyer then
                recipients[rule.Producer]=recipients[rule.Producer] or {}
                recipients[rule.Producer][rule.Customer]=true
                if buyer.IsWonder==true or buyer.IsWonder==1 then
                    local district=GameInfo.Districts[producer.PrereqDistrict]
                    if district and trades(producer.Index,buyer.Index) then
                        venues[district.Index]=venues[district.Index] or {}
                        venues[district.Index][buyer.Index]=producer
                        servicePolicy.venueBuildings[buyer.Index]=buyer
                    end
                end
            end
        end
    end
    local function serviceLink(seller,buyer)
        local sources=catalogue.byProducer
        local s=catalogue.replacements[seller.BuildingType] or seller.BuildingType
        local b=catalogue.replacements[buyer.BuildingType] or buyer.BuildingType
        if recipients[s] and recipients[s][b] then return true end
        for _,effect in ipairs(sources[s] or {}) do
            if effect.service and effect.subject.buildings[b] then return true end
        end
        return false
    end
    local parents={}
    if GameInfo.CSC_AI_LiteBuyerSteps then
        for row in GameInfo.CSC_AI_LiteBuyerSteps() do
            local buyer,item=GameInfo.Buildings[row.Buyer],GameInfo.Buildings[row.Parent]
            if buyer and item then
                parents[buyer.Index]=parents[buyer.Index] or {}
                table.insert(parents[buyer.Index],item)
            end
        end
    end

    -- Index both directions with one list. Check only the six neighbors
    -- of a real Quarter or a mapped customer host, including City Centers.
    local byHost,pairedHosts,producerChoices={},{},{}
    local maxStage=workshop==0 and 4 or 3
    servicePolicy.pairedStage=maxStage
    for quarter,rows in pairs(investments) do
        local producers={}
        producerChoices[quarter]=producers
        for _,row in ipairs(rows) do
            if row.role=='producer' and row.stage<=maxStage then producers[row.building.Index]=row.building end
        end
        for _,b in ipairs(rows) do
            if b.role=='customer' and b.stage<=maxStage then
                local family=replacements[b.host] or b.host
                for _,s in ipairs(rows) do
                    local deal=s.role=='producer' and s.stage<=maxStage and trades(s.building.Index,b.building.Index)
                    if deal then
                        byHost[family]=byHost[family] or {}
                        local list=byHost[family]
                        list[quarter]=list[quarter] or {}
                        -- Stage-matched ordinary exchanges can forecast either
                        -- side. Keep the actual trade check for every buyer.
                        local paired=s.stage==b.stage
                        if paired then pairedHosts[family]=true end
                        table.insert(list[quarter],{seller=s.building,buyer=b.building,
                            stage=s.stage,paired=paired,producers=producers,sale=type(deal)=='table' and deal or nil,
                            service=serviceLink(s.building,b.building),parents=parents[b.building.Index]})
                    end
                end
            end
        end
    end

    local function operating(stock,item,plot)
        return stock:HasBuilding(item.Index) and not stock:IsPillaged(item.Index)
            and stock:GetBuildingLocation(item.Index)==plot:GetIndex()
    end
    -- The city can pursue another spatial layout while its last two
    -- districts develop. Remember only real plots. Eligibility, supply,
    -- ownership and the actual next building are rebuilt on every review.
    -- The saved pair breaks ties. It cannot keep an invalid offer alive.
    local function remember(center,source,target)
        if center:GetProperty(sourceKey)~=source then center:SetProperty(sourceKey,source) end
        if center:GetProperty(targetKey)~=target then center:SetProperty(targetKey,target) end
    end

    local function buyerStep(link,stock,ui,snapshot,pid,cid)
        local buyer=link.buyer
        if canCityProduce(ui,snapshot,pid,cid,buyer.Hash) then return buyer,true end
        local choice
        for _,parent in ipairs(link.parents or {}) do
            -- Alternative prerequisites form a single gate. Another copy
            -- that already satisfies it makes a second parent speculative.
            if stock:HasBuilding(parent.Index) then return end
            if (not choice or parent.BuildingType<choice.BuildingType)
                    and canCityProduce(ui,snapshot,pid,cid,parent.Hash) then choice=parent end
        end
        return choice,false
    end

    -- Priority bands order the two local slots, never the game's score.
    -- 4 closes an actual trade. 3 prepares a parent for a working partner.
    -- 2 prepares both legal steps. 1 invests beside a supplied foundation.
    -- A shared building can serve multiple districts. Deduplicate their
    -- physical plots before ranking, including mutually exclusive Mills.
    local function offer(snapshot,item,band,link,source,target,other)
        if not item then return end
        local name=item.BuildingType
        local offers=snapshot.buildingOffers
        if not offers then offers={};snapshot.buildingOffers=offers end
        local row=offers[name]
        if row and row.band>band then return end
        if not row or row.band<band then
            row={name=name,band=band,sites={},partners=0,services=0}
            offers[name]=row
        end
        local old=row.sites[other]
        if old==nil then row.partners=row.partners+1 end
        if link.service and not old then row.services=row.services+1 end
        row.sites[other]=old or link.service or false

        local prior=snapshot.priorExchange
        local follows=(snapshot.buildingSource==source and snapshot.buildingTarget==target)
            or (prior and prior.source==source and prior.target==target)
        local rank=(link.service and 4 or 0)+(follows and 2 or 0)+(link.stage==2 and 1 or 0)
        if not row.rank or rank>row.rank or rank==row.rank and
                (source<row.source or source==row.source and target<row.target) then
            row.rank,row.source,row.target=rank,source,target
            row.side=other==target and 'seller' or 'buyer'
        end
    end

    local function better(a,b)
        if not b then return true end
        if a.band~=b.band then return a.band>b.band end
        if a.services~=b.services then return a.services>b.services end
        if a.partners~=b.partners then return a.partners>b.partners end
        if a.rank~=b.rank then return a.rank>b.rank end
        if a.side~=b.side and a.band<4 then return a.side=='seller' end
        return a.name<b.name
    end

    local function buildingSlots(snapshot)
        local offers=snapshot.buildingOffers
        if not offers then return end
        local first,second
        for _,row in pairs(offers) do
            if better(row,first) then first=row end
        end
        -- A second preparation advances the opposite side of this pair.
        -- With an operating partner the spare slot can serve an independent
        -- project while the city finishes the prerequisite or final seller.
        -- Do not promote both mutually exclusive Mills for one Quarter.
        for _,row in pairs(offers) do
            local partner=row.side~=first.side and row.source==first.source and row.target==first.target
            local samePath=row.side==first.side and (row.side=='seller' and row.source==first.source
                or row.side=='buyer' and row.target==first.target)
            if (partner or first.band>=3 and not samePath) and better(row,second) then second=row end
        end
        return first,second
    end

    -- For a supplied exchange, forecast the final seller when legal. If
    -- it requires an earlier Quarter building, propose one eligible parent
    -- from the same industry. Alternative Mills share a prerequisite slot.
    local function producerStep(link,stock,ui,snapshot,pid,cid)
        local seller=link.seller
        if canCityProduce(ui,snapshot,pid,cid,seller.Hash) then return seller,true end
        local parents=prerequisites[seller.Index]
        if not parents then return end
        for _,ix in ipairs(parents) do if stock:HasBuilding(ix) then return end end
        local choice
        for _,ix in ipairs(parents) do
            local item=link.producers[ix]
            if item and (not choice or item.BuildingType<choice.BuildingType)
                    and canCityProduce(ui,snapshot,pid,cid,item.Hash) then choice=item end
        end
        return choice,false
    end

    -- Each owner evaluates the same pair from its own side. A foundation
    -- permits a small head start on the completed side, never a closing
    -- grade. The caller has already checked working Base supply and the
    -- two district locations. A repair can restore a Service when the
    -- partner is still operating. Ask only the damaged building's city.
    local function inspectPair(city,pid,ui,snapshot,source,q,complete,buyerCity,host,links,hostComplete,ring)
        local localSeller=source:GetID()==city:GetID()
        local localBuyer=buyerCity:GetID()==city:GetID()
        local stock=source:GetBuildings()
        local customer=buyerCity:GetBuildings()
        local a,b=q:GetIndex(),host:GetIndex()
        local function quote(link)
            local seller,buyer=link.seller,link.buyer
            local hasSeller=stock:HasBuilding(seller.Index)
            local hasBuyer=customer:HasBuilding(buyer.Index)
            -- The same private +48 and +96 switches that close a new trade
            -- can also price a legal repair. At Roxburgh this recovered
            -- Storekeeper two turns after the offer. SQL retires both
            -- amounts on restoration, even if the next review is later.
            if complete and hostComplete and hasSeller and hasBuyer and link.service and link.paired then
                local item,other
                if localSeller and stock:IsPillaged(seller.Index)
                        and stock:GetBuildingLocation(seller.Index)==a and operating(customer,buyer,host) then
                    item,other=seller,b
                elseif localBuyer and customer:IsPillaged(buyer.Index)
                        and customer:GetBuildingLocation(buyer.Index)==b and operating(stock,seller,q) then
                    item,other=buyer,a
                end
                if item and canCityProduce(ui,snapshot,pid,city:GetID(),item.Hash) then
                    offer(snapshot,item,4,link,a,b,other)
                    if traceLite then
                        print('CSC_LITE_REPAIR_CANDIDATE',Game.GetCurrentGameTurn(),pid,city:GetID(),
                            a,b,item.BuildingType)
                    end
                end
            end
            if localSeller and complete and not hasSeller and hostComplete and operating(customer,buyer,host) then
                local step,direct=producerStep(link,stock,ui,snapshot,pid,source:GetID())
                offer(snapshot,step,direct and 4 or 3,link,a,b,b)
            elseif link.paired and not hasBuyer then
                local nextBuyer,direct
                if hostComplete then
                    nextBuyer,direct=buyerStep(link,customer,ui,snapshot,pid,buyerCity:GetID())
                end
                if localBuyer and complete and operating(stock,seller,q) then
                    offer(snapshot,nextBuyer,direct and 4 or 3,link,a,b,a)
                elseif not hasSeller then
                    local nextSeller
                    if complete then nextSeller=producerStep(link,stock,ui,snapshot,pid,source:GetID()) end
                    if nextSeller and nextBuyer then
                        if localSeller then offer(snapshot,nextSeller,2,link,a,b,b) end
                        if localBuyer then offer(snapshot,nextBuyer,2,link,a,b,a) end
                    elseif localBuyer and nextBuyer and (link.stage==2 or link.service and not complete) then
                        offer(snapshot,nextBuyer,1,link,a,b,a)
                    elseif localSeller and nextSeller and link.service and not hostComplete then
                        offer(snapshot,nextSeller,1,link,a,b,b)
                    end
                end
            end
        end
        -- Both directions already checked working Base. Only let late
        -- investments use a slot if their Specialty input also works.
        -- Earlier customers remain eligible if the Specialty is pillaged.
        for _,link in ipairs(links) do
            if link.stage<4 or (ring and ring.specWorking>0) then quote(link) end
        end
    end

    -- A completed Wonder already supplies the receiving end. Its building
    -- is unique, so only the Quarter city can advance this transaction.
    -- Reuse the two ordinary slots and the real prerequisites, including
    -- when the producer itself needs repairs.
    local function inspectVenues(city,pid,ui,snapshot,q,kind)
        local stock=city:GetBuildings()
        for dir=0,5 do
            local p=Map.GetAdjacentPlot(q:GetX(),q:GetY(),dir)
            local seller=p and p:GetOwner()==pid and venues[kind][p:GetWonderType()]
            if seller and p:IsWonderComplete() and not operating(stock,seller,q) then
                local link={service=true,stage=4,seller=seller,producers=producerChoices[kind]}
                local step,direct=producerStep(link,stock,ui,snapshot,pid,city:GetID())
                offer(snapshot,step,direct and 4 or 3,link,q:GetIndex(),p:GetIndex(),p:GetIndex())
            end
        end
    end

    local function sourceReady(ui,snapshot,pid,city,district,profile)
        return not district:IsPillaged() and (district:IsComplete()
            or canCityProduce(ui,snapshot,pid,city:GetID(),profile.district.Hash))
    end

    -- The caller verified a founded Quarter with a working Base. The site
    -- can be unfinished, so test the actual queue before valuing a buyer.
    function servicePolicy.offerLocalTrades(city,pid,profile,ring,district,snapshot)
        local kind=profile.district.Index
        local checkVenues=venues[kind] and district:IsComplete() and ring.specWorking>0
        if #ring.hosts==0 and not checkVenues then return end
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        if not ui or not ui.CanProduceItem or not sourceReady(ui,snapshot,pid,city,district,profile) then return end
        local q=Map.GetPlot(district:GetX(),district:GetY())
        if checkVenues then inspectVenues(city,pid,ui,snapshot,q,kind) end
        for _,plot in ipairs(ring.hosts) do
            local host=plot:GetDistrictType()
            local family=byHost[replacements[host] or host]
            local partner=family and family[kind] and Cities.GetPlotPurchaseCity(plot)
            local d=partner and partner:GetOwner()==pid and partner:GetDistricts():GetDistrict(host)
            if d and not d:IsPillaged() and d:GetX()==plot:GetX() and d:GetY()==plot:GetY() then
                inspectPair(city,pid,ui,snapshot,city,q,district:IsComplete(),partner,plot,family[kind],d:IsComplete(),ring)
            end
        end
    end

    local function neighboringSellers(city,pid,snapshot)
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        if not ui or not ui.CanProduceItem then return end
        local districts=city:GetDistricts()
        for i=0,districts:GetNumDistricts()-1 do
            local host=districts:GetDistrictByIndex(i)
            local kind=host and host:GetType()
            local key=kind and (replacements[kind] or kind)
            local family=pairedHosts[key] and byHost[key]
            if family and host:IsComplete() and not host:IsPillaged() then
                for dir=0,5 do
                    local q=Map.GetAdjacentPlot(host:GetX(),host:GetY(),dir)
                    local ix=q and q:GetDistrictType()
                    local links=family[ix]
                    local source=links and profiles[ix] and q:GetOwner()==pid and Cities.GetPlotPurchaseCity(q)
                    local d=source and source:GetOwner()==pid and source:GetID()~=city:GetID()
                        and source:GetDistricts():GetDistrict(ix)
                    local ring=d and d:GetX()==q:GetX() and d:GetY()==q:GetY()
                            and sourceReady(ui,snapshot,pid,source,d,profiles[ix])
                            and inspectRing(q,profiles[ix],pid,snapshot,false)
                    if ring and ring.baseWorking>0 then
                        -- GetDistrictByIndex returns a district. The pair
                        -- stores plot IDs and checks GetBuildingLocation
                        -- against them, just like the seller-side pass.
                        local buyerPlot=Map.GetPlot(host:GetX(),host:GetY())
                        if buyerPlot then
                            inspectPair(city,pid,ui,snapshot,source,q,d:IsComplete(),city,buyerPlot,links,true,ring)
                        end
                    end
                end
            end
        end
    end

    -- Saved attachments stay bound once per city. Their switches live on
    -- the City Center. Turn off a retired item only after checking both
    -- new slots so moving between them does not briefly disable a trade.
    local function enable(city,center,name,closes)
        if not name then return end
        local rule=prefix..name
        if city:GetProperty(rule..'_BOUND')~=1 then
            city:AttachModifierByID(rule)
            city:SetProperty(rule..'_BOUND',1)
        end
        -- A preparation gets the ordinary +48 forecast. Give an
        -- additional +96 only to an immediately usable trading
        -- building with its other side already operating. Both
        -- rules read the same property. Move directly between
        -- grades to avoid a detach/reattach on unchanged reviews.
        if closes then
            local closing='CSC_AI_CLOSE_'..name
            if city:GetProperty(closing..'_BOUND')~=1 then
                city:AttachModifierByID(closing)
                city:SetProperty(closing..'_BOUND',1)
            end
        end
        local grade=closes and 2 or 1
        if center:GetProperty(rule)~=grade then
            center:SetProperty(rule,grade)
            -- Construction checks run outside the ordinary city review.
            -- Identify the actual queue here so an observer never assigns
            -- this forecast to whichever city happens to be reviewed next.
            print('CSC_LITE_TRADE_GRADE',Game.GetCurrentGameTurn(),center:GetIndex(),name,grade,
                city:GetOwner(),city:GetID())
        end
    end

    -- Civ can select the next item in the same transition that completes
    -- a district. At Forres the ordinary +48 offer during construction
    -- brought Storekeeper online four turns earlier. Predict only Stage 2
    -- with a working input and an operating, adjacent transaction partner.
    -- The stock queue still controls eligibility and all production.
    local constructionKey='CSC_AI_LITE_CONSTRUCTION_SELLER'
    local function producerUnlocked(player,city,q,item)
        if flag(item.MustPurchase) or flag(item.IsWonder)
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

    -- A working Stage 3 customer can be waiting on the Quarter's first
    -- building. Forecast only an unlocked prerequisite in this industry's
    -- producer list. The ordinary review takes over after the Quarter
    -- finishes and checks the actual build queue for the next legal step.
    local function constructionStep(player,city,q,link)
        if link.stage==2 then
            if producerUnlocked(player,city,q,link.seller) then return link.seller.BuildingType,2 end
        elseif link.stage==3 and link.service then
            local parents=prerequisites[link.seller.Index]
            if not parents then return end
            local stock=city:GetBuildings()
            local choice
            for _,id in ipairs(parents) do
                -- Either Mill satisfies the gate. Never propose its
                -- alternative when one has already been constructed.
                if stock:HasBuilding(id) then return end
                local item=link.producers[id]
                if item and (not choice or item.BuildingType<choice)
                        and producerUnlocked(player,city,q,item) then choice=item.BuildingType end
            end
            if choice then return choice,1 end
        end
    end

    local function currentSeller(city,pid)
        -- One queue lookup per eligible city. Only an active Quarter
        -- warrants inspecting its six neighbours between regular reviews.
        local queue=city.GetBuildQueue and city:GetBuildQueue()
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
        local name,target,priority
        for _,p in ipairs(ring.hosts) do
            local host=p:GetDistrictType()
            local family=byHost[replacements[host] or host]
            local links=family and family[row.Index]
            local owner=links and Cities.GetPlotPurchaseCity(p)
            local buyer=owner and owner:GetOwner()==pid and owner:GetDistricts():GetDistrict(host)
            if buyer and buyer:IsComplete() and not buyer:IsPillaged()
                    and buyer:GetX()==p:GetX() and buyer:GetY()==p:GetY() then
                for _,link in ipairs(links) do
                    if link.paired and operating(owner:GetBuildings(),link.buyer,p) then
                        local offer,rank=constructionStep(Players[pid],city,q,link)
                        -- One spare slot. A direct exchange wins over a
                        -- prerequisite. Ties use stable building and plot IDs.
                        if offer and (not name or rank>priority or rank==priority and
                                (offer<name or offer==name and p:GetIndex()<target)) then
                            name,target,priority=offer,p:GetIndex(),rank
                        end
                    end
                end
            end
        end
        return name,q:GetIndex(),target
    end

    -- Borrow a spare building slot until the next turn pass. An ordinary
    -- review can take over this same offer at a higher grade, or use both
    -- slots elsewhere. The marker survives reload. Clearing on a production
    -- event would remove the value before Civ's completion comparison.
    local function clearConstruction(center)
        local old=center:GetProperty(constructionKey)
        if old then
            center:SetProperty(prefix..old,0)
            center:SetProperty(constructionKey,nil)
        end
    end

    function servicePolicy.prepareConstruction(city,center,pid)
        local name,source,target=currentSeller(city,pid)
        local old=center:GetProperty(constructionKey)
        if not (old or name) then return end
        local first,second=center:GetProperty(primaryKey),center:GetProperty(secondaryKey)
        if name==first or name==second or (first and second) then name=nil end
        if name==old then return end
        clearConstruction(center)
        if name then
            enable(city,center,name,false)
            center:SetProperty(constructionKey,name)
            center:SetProperty('CSC_AI_LOCAL_CUE_OWNER',pid)
            if traceLite then
                print('CSC_LITE_CONSTRUCTION_SELLER',Game.GetCurrentGameTurn(),pid,city:GetID(),source,target,name)
            end
        end
    end

    local function publish(city,center,first,second,closeFirst,closeSecond)
        local prepared=center:GetProperty(constructionKey)
        if prepared and (prepared==first or prepared==second) then
            center:SetProperty(constructionKey,nil) -- ordinary forecast inherits this rule
        elseif prepared and first and second then
            clearConstruction(center)
        end
        local oldFirst=center:GetProperty(primaryKey)
        local oldSecond=center:GetProperty(secondaryKey)
        if not (first or second or oldFirst or oldSecond) then return end
        local function retire(name)
            if name and name~=first and name~=second then center:SetProperty(prefix..name,0) end
        end
        retire(oldFirst)
        retire(oldSecond)
        enable(city,center,first,closeFirst)
        enable(city,center,second,closeSecond)
        if oldFirst~=first then
            center:SetProperty(primaryKey,first)
            center:SetProperty(plotKey,first and center:GetIndex() or nil)
            print('CSC_LITE_READY_PRODUCER',Game.GetCurrentGameTurn(),center:GetIndex(),
                first and center:GetIndex() or -1,first or '-')
        end
        if oldSecond~=second then
            center:SetProperty(secondaryKey,second)
            print('CSC_LITE_SECOND_READY_BUILDING',Game.GetCurrentGameTurn(),center:GetIndex(),second or '-')
        end
        if first and center:GetProperty('CSC_AI_LOCAL_CUE_OWNER')~=center:GetOwner() then
            center:SetProperty('CSC_AI_LOCAL_CUE_OWNER',center:GetOwner())
        end
    end

    -- Sarpsborg's same-save test moved the native nomination from Campus
    -- to Holy Site with +48 on its potential Shrine. The forecast raises
    -- the value of the district type throughout this city. Only consider
    -- it after the signed site solver has protected stronger ordinary
    -- alternatives (including terrain Faith) and found a viable target.
    local function futureBuyer(city,pid,snapshot,prepare)
        local site=snapshot.actualCustomer
        local choices=site and site.admitted and site.confident and snapshot.links[site.host]
        local plan=choices and choices[site.plot]
        if not plan or plan.step~='customer' or not plan.working then return end
        -- Madrid's +48 Shrine forecast added about 272.5 points to each
        -- Holy Site. Only the spare building slot can anticipate a producer.
        -- The terrain comparison still needs an operating or queued seller
        -- before it can count a sale against lost ordinary adjacency.
        local preparing=prepare and workshop==0 and not plan.ready
        if not (plan.ready or preparing) then return end
        local family=byHost[replacements[site.host] or site.host]
        local links=family and family[plan.quarter]
        if not links then return end
        local q=Map.GetPlotByIndex(plan.source)
        local source=Cities.GetPlotPurchaseCity(q)
        if not source or source:GetOwner()~=pid then return end
        local stock=source:GetBuildings()
        local ui
        if preparing then
            -- The supplying Quarter can be across the city boundary. Use
            -- its owner's queue, and reject a stale or damaged placement.
            -- The queue cache belongs to this review and expires with it.
            if source:GetID()~=plan.seller then return end
            local d=source:GetDistricts():GetDistrict(plan.quarter)
            if not d or not d:IsComplete() or d:IsPillaged()
                    or d:GetX()~=q:GetX() or d:GetY()~=q:GetY() then return end
            ui=ExposedMembers and ExposedMembers.CSC_Adjacency
            if not ui or not ui.CanProduceItem then return end
        end
        local best,priority,sale
        local function consider(item,rank,deal)
            if servicePolicy.nativeBuyer(pid,item) and producerUnlocked(Players[pid],city,q,item)
                    and (not best or rank>priority or rank==priority and item.BuildingType<best) then
                best,priority,sale=item.BuildingType,rank,deal
            end
        end
        for _,link in ipairs(links) do
            -- In Texcoco the Bakery was building one turn before the
            -- district comparison. Waiting for completion missed that
            -- comparison. Preserve that path at all stages. Only Stages
            -- 2 and 3 may anticipate a buildable producer. Specialty
            -- exchanges still require the stronger commitment.
            if link.paired and link.service and (link.stage<4 or plan.specialty)
                    and (operating(stock,link.seller,q) or
                         plan.queuedSeller and plan.queuedSeller==link.seller.Index or
                         preparing and link.stage<=3 and not stock:HasBuilding(link.seller.Index)
                            and canCityProduce(ui,snapshot,pid,plan.seller,link.seller.Hash)) then
                -- A direct first building outranks preparation. With no
                -- host, propose only an unlocked first step, e.g. a Shrine
                -- for a later Temple. Never add both to the same district.
                consider(link.buyer,2,not preparing and link.sale or nil)
                for _,parent in ipairs(link.parents or {}) do consider(parent,1) end
            end
        end
        return best,sale,preparing
    end

    -- Roxburgh completed the +1 Hub and its Market, then ran an Innkeeper
    -- for all 23 remaining observations. Only trade one ordinary point on
    -- +1 versus +2. Keep +3 sites, other feasible customer pairs, mixed
    -- yield trade-offs and ordinary terrain spill checks intact.
    function servicePolicy.saleCoversGap(city,pid,host,snapshot,target,row,yields,other)
        if not target.ready or not row.owned or not other or row.priority then return false end
        local total,loss,kind=0,0
        for _,id in ipairs(ordinaryYields) do
            local delta=other[id]-yields[id]
            if delta<0 then return false end
            if delta>0 then kind=id;loss=loss+delta end
            total=total+other[id]
        end
        if total~=2 or loss~=1 then return false end
        -- Reuse the real buyer forecast. A queued seller, prerequisite
        -- building or remote sale cannot repay this city's lost yield.
        -- The row belongs to this one host search, so later rivals can
        -- share the result without extending its lifetime into a new turn.
        if target.sale==nil then
            target.sale=false
            local links=snapshot.links and snapshot.links[host.Index]
            local plan=links and links[target.site.index]
            if plan and plan.seller==city:GetID() and not plan.queuedSeller then
                local site={host=host.Index,plot=target.site.index,admitted=true,confident=true}
                local _,deal=futureBuyer(city,pid,{actualCustomer=site,links=snapshot.links})
                if deal then
                    local quantity=city:GetPopulation()*deal.rate
                    local credit={total=0,id=deal.id}
                    -- Count whole units of each declared leg conservatively.
                    -- The two parties share a city. No assumed Service value.
                    for _,leg in ipairs(deal.legs) do
                        local n=math.floor(quantity*leg.amount)
                        credit[leg.yield]=(credit[leg.yield] or 0)+n
                        credit.total=credit.total+n
                    end
                    target.sale=credit
                end
            end
        end
        -- Require one extra unit on bare land or two over an improvement.
        -- Civ still values the displaced tile and chooses production.
        local sale=target.sale
        local buffer=target.site.plot:GetImprovementType()>=0 and 2 or 1
        if not sale or (sale[kind] or 0)<loss or sale.total<loss+buffer then return false end
        if traceLite then print('CSC_LITE_SALE_GAP',Game.GetCurrentGameTurn(),pid,city:GetID(),
            sale.id,kind,target.site.index,row.site.index,city:GetPopulation()) end
        return true
    end

    function servicePolicy.finishBuildings(city,pid,turn,snapshot)
        local center=Map.GetPlot(city:GetX(),city:GetY())
        local first,second=snapshot.firstBuilding,snapshot.secondBuilding
        -- Use one spare slot. A real trade, repair or preparation for a
        -- Quarter under construction keeps its place. The normal publisher
        -- clears the previous forecast when a site, input or seller is lost,
        -- and hands it to ordinary building selection after foundation.
        if not second and not (first and center:GetProperty(constructionKey)) then
            local name,_,preparing=futureBuyer(city,pid,snapshot,true)
            if name and (not first or name~=first.name) then
                local offer={name=name,band=1}
                if first then second=offer else first=offer end
                if traceLite then
                    print('CSC_LITE_FUTURE_BUYER',turn,pid,city:GetID(),snapshot.actualCustomer.plot,name)
                    if preparing then
                        print('CSC_LITE_BUYER_BEFORE_SELLER',turn,pid,city:GetID(),snapshot.actualCustomer.plot,name)
                    end
                end
            end
        end
        publish(city,center,first and first.name,second and second.name,
            first and first.band==4,second and second.band==4)
    end

    function servicePolicy.clearBuildings(city,center)
        clearConstruction(center)
        publish(city,center,nil,nil)
        remember(center,nil,nil)
    end
    function servicePolicy.readBuildingPlan(center,pid,snapshot)
        if center:GetProperty('CSC_AI_LOCAL_CUE_OWNER')==pid then
            snapshot.buildingSource=center:GetProperty(sourceKey)
            snapshot.buildingTarget=center:GetProperty(targetKey)
        end
    end

    function servicePolicy.selectBuildings(city,center,pid,turn,snapshot)
        neighboringSellers(city,pid,snapshot)
        local first,second=buildingSlots(snapshot)
        remember(center,first and first.source,first and first.target)
        -- Standalone finishes once the site's ordinary adjacency comparison
        -- is known. A single publication keeps the saved slot grades stable.
        if workshop==0 and snapshot.links then
            snapshot.firstBuilding,snapshot.secondBuilding=first,second
        else
            publish(city,center,first and first.name,second and second.name,
                first and first.band==4,second and second.band==4)
        end
        if traceLite and first then
            print('CSC_LITE_BUILDING_PLAN',turn,pid,city:GetID(),first.source,first.target,
                first.name,first.band,first.partners,first.services,second and second.name or '-',
                second and second.band or 0)
        end
    end
end

-- RHAI5's own aged-foundation preference covers a fixed list of districts.
-- A viable, unfinished Quarter can renew the same player-wide interest used
-- for new sites. Another city can act on it, so require a working supplier
-- and a nearby customer before renewing.
if workshop==1 then
    function servicePolicy.renewFoundation(city,player,turn,profile,ring,district,snapshot)
        if district:IsComplete() or district:IsPillaged() then return end
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        if not ui or not ui.CanProduceItem then return end
        local pid=player:GetID()
        local q=profile.district
        for _,plot in ipairs(ring.hosts) do
            local kind=plot:GetDistrictType()
            for _,row in ipairs(investments[q.Index] or {}) do
                if row.role=='customer' and row.stage<=3
                        and (row.host==kind or row.host==replacements[kind]) then
                    local partner=Cities.GetPlotPurchaseCity(plot)
                    local host=partner and partner:GetOwner()==pid and partner:GetDistricts():GetDistrict(kind)
                    if host and host:IsComplete() and not host:IsPillaged()
                            and host:GetX()==plot:GetX() and host:GetY()==plot:GetY()
                            and canCityProduce(ui,snapshot,pid,city:GetID(),q.Hash) then
                        -- One matching host suffices. The shared request
                        -- expires after 12 turns unless another ordinary
                        -- review renews it. No order or new plot bid here.
                        servicePolicy.wantDistrict(player,city,turn,q.DistrictType)
                        print('CSC_LITE_RESUME_INTEREST',turn,pid,city:GetID(),q.DistrictType)
                        return
                    end
                end
            end
        end
    end
end

-- Find up to three native adjacency clues for a competitive customer site.
-- A tied site serving a working supply chain may share one point. Every
-- other alternative must still finish at zero or below, including frontier
-- sites in both ownership states. The target's own +1 to +3 band is unchanged.
local function solveCustomerPattern(sites,target)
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
    -- Require a stable price before promising a buyer. On rival sites
    -- test the maximum reward if a neighbor completes between reviews.
    for clue in pairs(target.geometry.clues) do
        if not (clue=='ANY_DISTRICT' and target.geometry.pendingDistricts) then clues[#clues+1]=clue end
    end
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
        if clue=='ANY_DISTRICT' and not includeUnknown then
            return known-(row.geometry.pendingDistricts or 0)
        end
        -- Each descriptor truncates its contribution on its own. Unknown
        -- neighbors can match anything other than the footprint's river flag.
        local unknown=includeUnknown and clue~='RIVER' and row.geometry.unknown or 0
        return known+unknown
    end

    local function positiveScore(row,term,includeUnknown)
        if not term then return 0 end
        return math.floor(clueCount(row,term.clue,includeUnknown)/term.tiles)
    end

    -- One genuinely unique descriptor can carry the full +3 instead
    -- of using two +1 switches. No tied or unseen rival may collect
    -- any of it, even after buying a frontier plot. Stop here only
    -- when the exact graded modifier exists in the loaded database.
    if target.premium then
        for _,clue in ipairs(clues) do
            if clueCount(target,clue,true)==1 then
                local unique=true
                for _,other in ipairs(rows) do
                    if other~=target and clueCount(other,clue,true)>0 then unique=false;break end
                end
                if unique then
                    local id='CSC_AI_CUSTOMER_HINT_'..target.premium..'__'..clue..'_PLUS_3'
                    if ids[DB.MakeHash(id)]==id then
                        return {terms={{id=id,clue=clue,tiles=1}},gain=3,band=3}
                    end
                end
            end
        end
    end
    local function excess(row,score)
        if row==target then return 0 end
        return math.max(0,score-(row.sharedPoint and 1 or 0))
    end

    local best
    local function consider(first,second)
        local gain=positiveScore(target,first)+positiveScore(target,second)
        if gain>(target.headroom or 3) then return end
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
                -- A ready seller can use the third point alongside a +1
                -- standing edge. Workshop values the +4 breakpoint for
                -- certain customers. Keep ordinary plans in the old band.
                local band=math.min(gain,target.ready and 3 or 2)
                if not best or band>best.band or (band==best.band and
                        (#terms<#best.terms or (#terms==#best.terms and gain<best.gain))) then
                    best={terms=terms,gain=gain,band=band}
                    -- Keep a trace of the other actual beneficiaries, not
                    -- just sites that could have shared a positive clue.
                    if traceLite then
                        for i,row in ipairs(rows) do
                            if row.sharedPoint and scores[i]>0 then
                                best.peers=best.peers or {}
                                best.peers[#best.peers+1]=row.geometry.index
                            end
                        end
                    end
                end
                return
            end
            if attempt==3 or #terms>=3 then return end
            local choice,benefit=nil,0
            for _,clue in ipairs(negatives) do
                if not selected[clue] then
                    local sum,safe=0,true
                    for i,row in ipairs(rows) do
                        local count=clueCount(row,clue)
                        if row.protect and minimum[i]-clueCount(row,clue,true)<0 then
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

-- The exact fallback compares already-rounded private yields. A miss can
-- repeat for many reviews (21 searches for the same Hub in one Workshop
-- game). Cache only mathematical impossibility for this ordered set of
-- vectors and target, never legality, plot objects or publication state.
-- Losing the cache on load just repeats the calculation.
local weightedMissMemo={size=0}
local function makeWeightedCustomerSolver(rows,host,protect)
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
        local cap=protect and clue:sub(1,8)=='TERRAIN_' and 6 or 4
        for tiles=1,math.min(cap,maxMatches[clue]) do
            for i,row in ipairs(rows) do bytes[i]=math.floor((row.geometry.clues[clue] or 0)/tiles) end
            local vector=string.char(unpack(bytes))
            if not seen[vector] then
                seen[vector]=true
                terms[#terms+1]={clue=clue,tiles=tiles,vector=vector}
                -- With up to 30 unique terms, even the rescue search examines
                -- at most 4,526 subsets including the empty one.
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
    -- Singletons and pairs cover the ordinary three-term search. Each byte
    -- stores an already rounded integer contribution, <=18. Ascending size
    -- and clue order retain a stable shortest representative.
    save(string.rep(string.char(0),#rows))
    for _,one in ipairs(terms) do save(one.vector,one) end
    for i,one in ipairs(terms) do
        for j=i+1,#terms do
            local two=terms[j]
            save(add(one.vector,two.vector),one,two)
        end
    end

    local rowIndex={}
    for i,row in ipairs(rows) do rowIndex[row]=i end
    return function(target)
        local offset=rowIndex[target]
        local positive,negative,amount
        local function match(lift,limit)
            local count=limit+1
            for _,combo in ipairs(choices) do
                if #combo>=count then break end
                local gain=combo.vector:byte(offset)
                if gain>=lift then
                    local required=combo.vector:sub(1,offset-1)..string.char(gain-lift)..combo.vector:sub(offset+1)
                    local subtract=byVector[required]
                    if subtract and #combo+#subtract<count then
                        positive,negative,count,amount=combo,subtract,#combo+#subtract,lift
                    end
                end
            end
            return positive~=nil
        end
        -- Preserve the short pattern and its strength whenever it exists.
        for lift=(not protect and target.ready and target.headroom or 1),1,-1 do
            if match(lift,3) then break end
        end
        if not positive then
            -- A customer beside a real Quarter or a planned one can be
            -- hard to distinguish from many inland rivals. On a miss only,
            -- allow up to three positive and three negative terms to buy
            -- ONE point on this tile. The sums must still match exactly on
            -- every other owned and frontier tile, including resources.
            -- Both signs use the same private yield. Never cancel across
            -- differently priced yields.
            local parts={string.char(#rows,offset)}
            for _,term in ipairs(terms) do parts[#parts+1]=term.vector end
            local key=table.concat(parts)
            if weightedMissMemo[key] then return nil,attempts end
            -- A two-against-two match is already in the table. Defer the
            -- cost of growing it until this cheaper test fails as well.
            if not match(1,4) then
                for i,one in ipairs(terms) do
                    for j=i+1,#terms-1 do
                        local two=terms[j]
                        local pair=add(one.vector,two.vector)
                        for k=j+1,#terms do
                            save(add(pair,terms[k].vector),one,two,terms[k])
                        end
                    end
                end
                match(1,6)
            end
            if not positive then
                if weightedMissMemo.size>=64 then weightedMissMemo={size=0} end
                weightedMissMemo[key]=true
                weightedMissMemo.size=weightedMissMemo.size+1
                return nil,attempts
            end
        end
        -- Negating both halves keeps every rival at exactly zero. The
        -- native customer yield has weight six. Cap this at one raw unit
        -- even when the destructive site would unlock multiple bonuses.
        if protect then positive,negative,amount=negative,positive,-amount end
        local rules={}
        for _,sign in ipairs({'P_','N_'}) do
            local combo=sign=='P_' and positive or negative
            for _,term in ipairs(combo) do
                local id='CSC_AI_SERVICE_SITE_WEIGHTED_'..host..'__'..sign..term.clue..'_AT_'..term.tiles
                rules[#rules+1]={id=id,clue=term.clue,negative=sign=='N_',tiles=term.tiles}
            end
        end
        return {terms=rules,gain=amount},attempts
    end,#terms,attempts
end

-- Compile the same authored Service recipient gates as the economic model.
-- Compile once per map. A Stage 3 transaction with a Market, for example,
-- gives no new Holy Site signal unless the actual Service names that host.
local serviceHosts={}
-- The SQL only registers the weighted vocabulary for Service hosts.
-- Transaction-only districts can still use the ordinary guard rules.
servicePolicy.weightedHosts={}
for _,service in pairs(CSC_AI_EconomyFacts.ServiceCatalogue().byService) do
    local q=GameInfo.Districts['DISTRICT_CSC_'..service.quarter..'_QUARTER']
    for _,effect in ipairs(service.effects) do
        local buyerType=next(effect.subject.buildings)
        local buyer=buyerType and GameInfo.Buildings[buyerType]
        local host=buyer and GameInfo.Districts[buyer.PrereqDistrict]
        if q and host and host.DistrictType~='DISTRICT_CITY_CENTER' and not effect.subject.wonder then
            serviceHosts[q.Index]=serviceHosts[q.Index] or {}
            servicePolicy.weightedHosts[host.Index]=true
            local stage=tonumber(service.stage)
            serviceHosts[q.Index][host.Index]=math.min(stage,serviceHosts[q.Index][host.Index] or stage)
            local ranks=stageThreeHostRank[q.Index]
            if stage==3 and ranks and ranks[host.Index] then ranks[host.Index]=56 end
        end
    end
end

local patternKey='CSC_AI_LITE_SERVICE_SITE_RULE_'

-- Before founding a Quarter, ask whether one of its ordinary Stage 2/3
-- Service customers could actually occupy neighboring land. Only a
-- revealed, owned, deposit-free footprint of the player's native district
-- variant earns planning credit. The purchase city may be a neighboring
-- city. Growth and research can still arrive later; Civ decides when the
-- district becomes available for construction.
do
    local options={}
    for quarter,hosts in pairs(serviceHosts) do
        local list={}
        for district in GameInfo.Districts() do
            local stage=hosts[district.Index] or hosts[replacements[district.Index]]
            if stage and stage<=3 then list[#list+1]=district end
        end
        options[quarter]=list
    end

    local function futureCustomer(plot,quarter,pid,snapshot)
        -- Nearby Quarter candidates often share a customer tile. Each city
        -- survey tests a plot once per industry and discards both outcomes.
        local cache=snapshot.customerFootprints[quarter]
        local index=plot:GetIndex()
        if cache[index]~=nil then return cache[index] end
        local owner=Cities.GetPlotPurchaseCity(plot)
        local suitable=false
        if owner and owner:GetOwner()==pid and Map.GetPlotDistance(owner:GetX(),owner:GetY(),
                plot:GetX(),plot:GetY())<=3 then
            for _,host in ipairs(options[quarter] or {}) do
                if servicePolicy.missingDistrict(owner,pid,host)
                        and canPlanPlot(plot,host.Index,pid,owner:GetID()) then
                    suitable=host.Index;break
                end
            end
        end
        cache[index]=suitable
        return suitable
    end

    function servicePolicy.gradeQuarterLayout(item,profile,pid,city,snapshot)
        local quarter=profile.district.Index
        local prior=snapshot.priorExchange
        if prior and prior.quarter==quarter and prior.source==item.geometry.index
                and prior.seller==city:GetID() then
            -- Break close ties locally. Ownership, Base and legality were just
            -- checked by ownedSites. A stronger actual partner still wins.
            item.partnerValue=item.partnerValue+2
        end
        if snapshot.hasQuarter==nil then
            snapshot.hasQuarter=false
            for ix in pairs(profiles) do
                if city:GetDistricts():HasDistrict(ix) then snapshot.hasQuarter=true;break end
            end
        end
        -- Even a second industry with a partner should not get a CSC cue
        -- on the very plot assigned to a ready seller's customer. Civ
        -- still compares the site at its ordinary value.
        local focus=snapshot.focus
        if focus and focus.ready and item.geometry.index==focus.target then
            item.skipLayoutCue=true
            return
        end
        -- One genuinely usable customer footprint earns 16 local points.
        -- With Base and Specialty, add eight once: together with the eight
        -- raw Specialty points in rank(), this matches a second Base (16)
        -- and remains below working supply (24). Never reward a deposit
        -- without a buyer option here, or increase the native cue amount.
        local partnerCredit=workshop==0 and item.hasSpecialty and 24 or 16
        local connected=false
        for _,district in ipairs(item.geometry.districts) do
            -- Includes the Bakers' City Center, trading-only customers and
            -- unique replacements. Give them the same layout credit as a
            -- future footprint, on top of the existing partner rank.
            local family=replacements[district] or district
            if profile.customers[district] or (partners[quarter] or {})[family]
                    or (serviceHosts[quarter] or {})[family] then
                item.partnerValue=item.partnerValue+partnerCredit
                connected=true
                break
            end
        end
        -- A working producer with a matching customer site gets first
        -- refusal over a speculative second industry. Preserve alternatives
        -- with real partners, multiple deposits, Specialty or strong terrain.
        -- The customer tile itself remains in the rival set for every cue.
        if not connected and focus and focus.ready and snapshot.hasQuarter and item.baseCount==1
                and not item.hasSpecialty and not item.plot:IsRiver()
                and not (landscape[quarter] and landscape[quarter].hills and item.plot:IsHills()) then
            item.skipLayoutCue=true
            return
        end
        -- A City Center can already buy from Bakers. Still look for a
        -- future Hub so the next customer is visible to the shared plan.
        if connected and (not snapshot.projected or not item.geometry.openOwned) then return end
        snapshot.customerFootprints=snapshot.customerFootprints or {}
        snapshot.customerFootprints[quarter]=snapshot.customerFootprints[quarter] or {}
        for _,plot in ipairs(item.geometry.openOwned) do
            local host=futureCustomer(plot,quarter,pid,snapshot)
            if host then
                -- A real partner and an empty footprint share one credit.
                if not connected then item.partnerValue=item.partnerValue+partnerCredit end
                -- This first legal footprint proves the site has room. The
                -- shortlist can replace it with a stronger local host before
                -- the Quarter cue is chosen. It remains useful when the
                -- customer belongs to a neighbor or is still locked.
                if snapshot.projected then
                    local byPlot=snapshot.projected[quarter] or {}
                    snapshot.projected[quarter]=byPlot
                    byPlot[item.geometry.index]={host=host,target=plot:GetIndex()}
                end
                return
            end
        end
        -- A first industry, redundant Base or Specialty can justify a site
        -- independently. For a second, single-Base Quarter without a
        -- partner, retire the *extra* bid. Keep the plot in the rival set
        -- so a cue for another Quarter site cannot reward it accidentally.
        item.skipLayoutCue=not connected and snapshot.hasQuarter and item.baseCount==1 and not item.hasSpecialty
    end
end

local patternIds={}
for modifier in GameInfo.Modifiers() do
    local id=modifier.ModifierId
    if id:sub(1,20)=='CSC_AI_SERVICE_SITE_' or
            id:sub(1,21)=='CSC_AI_CUSTOMER_HINT_' and id:sub(-7)=='_PLUS_3' then
        patternIds[DB.MakeHash(id)]=id
    end
end

local function publishCustomerPattern(city,center,pid,host,pattern,target,turn)
    local wanted,hashes,keep={}, {},{}
    if pattern then
        -- Six exact guard terms plus the single customer slot are the
        -- maximum permitted by the eight shared checks per modifier.
        if #pattern.terms>6 then
            print('CSC_LOCAL_CUE_FAULT','Too many simultaneous customer terms')
            return publishCustomerPattern(city,center,pid)
        end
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
        if old and not keep[old] then siteGates.set(center,old,0) end
        if i>#wanted then center:SetProperty(patternKey..i,nil) end
    end
    if same then return #wanted>0 end
    for i,id in ipairs(wanted) do
        if not city:GetProperty(id..'_BOUND') then
            city:AttachModifierByID(id)
            city:SetProperty(id..'_BOUND',1)
        end
        siteGates.set(center,id,1)
        if center:GetProperty(patternKey..i)~=hashes[i] then center:SetProperty(patternKey..i,hashes[i]) end
    end
    if count~=#wanted then center:SetProperty(patternKey..'COUNT',#wanted>0 and #wanted or nil) end
    if #wanted>0 then
        if center:GetProperty('CSC_AI_LOCAL_CUE_OWNER')~=pid then center:SetProperty('CSC_AI_LOCAL_CUE_OWNER',pid) end
        print(pattern.gain<0 and 'CSC_LITE_EXACT_SUPPLIER_GUARD' or 'CSC_LITE_SERVICE_SITE_PATTERN',
            turn,pid,city:GetID(),host.DistrictType,target,
            pattern.gain,table.concat(wanted,','))
    end
    return #wanted>0
end

-- Two equivalent plots can serve one working supplier. In Sedeinga, two
-- units at weight six on the preferred plot and one on the alternative
-- moved the same Hub order beside the seller. Keep this a local site price.
-- The empire preference and buyer forecast still require a unique target.
-- Use the solver's eligibility and cached previews, never its trace list.
function servicePolicy.sharedCustomerSite(pattern,host,rows,target,snapshot)
    if workshop~=0 or target.priority~=6 or (pattern.gain~=2 and pattern.gain~=3) then return end
    local links=snapshot.links and snapshot.links[host.Index]
    local plan=links and links[target.site.index]
    if not plan or not plan.working or not plan.source then return end
    -- Require some ordinary return too. Two zero-yield sites can have very
    -- different strategic value, for example as defensive positions.
    local yields=target.ordinaryAdjacency
    if not yields then return end
    local total=0
    for _,kind in ipairs(ordinaryYields) do total=total+yields[kind] end
    if total<1 then return end
    local peer
    for _,row in ipairs(rows) do
        if row~=target and row.owned then
            if not row.ordinaryAdjacency or not noWorse(yields,row.ordinaryAdjacency) then return end
            if row.sharedPoint then
                -- sharedPoint already requires equal ordinary yields, safe
                -- land and rank 6. The solver limits its gain to one unit.
                -- Both plots must retain the same supplier this review.
                local other=links[row.site.index]
                if peer or not other or not other.working or other.source~=plan.source then return end
                peer=row.site.index
            end
        end
    end
    return peer
end

-- Price the complete signed expression, never its raw amounts. The engine
-- divides each amount by TilesRequired before summing the private yield.
-- One point at weight 18 moved Texcoco's +3 Hub. Two or three at weight
-- six stay in the same 12–18 range. Existing exact terrain solutions and
-- negative supplier guards already own their yield and keep their prices.
-- Resolve every ID before changing any term so older catalogues can still
-- publish the ordinary expression without mixing two cancellation rates.
function servicePolicy.priceCustomerSite(pattern,host)
    if not pattern.gain or pattern.gain<1 or pattern.gain>3 then return end
    local single=pattern.gain==1
    local prefix=single and 'CSC_AI_SERVICE_SITE_PRIORITY_' or 'CSC_AI_SERVICE_SITE_WEIGHTED_'
    local names={}
    for i,term in ipairs(pattern.terms) do
        if term.id then return end
        local suffix=(single and term.tiles==1) and '' or '_AT_'..term.tiles
        local id=prefix..host..'__'..(term.negative and 'N_' or 'P_')..term.clue..suffix
        if patternIds[DB.MakeHash(id)]~=id then return end
        names[i]=id
    end
    for i,id in ipairs(names) do pattern.terms[i].id=id end
    pattern.weight=single and 18 or 6
end

-- Clear the previous bundle before publishing an ordinary single hint.
-- A graded hint has one owner even if the publisher changes on reload.
servicePolicy.retirePattern=publishCustomerPattern

-- Exact guards use only terrain and feature counts. Verify every rounded
-- term on the new host's own legal plots, including its frontier.
local function exactDeduction(guard,terms)
    for _,row in ipairs(guard.rows) do
        if not row.geometry.known then return false end
        local value=0
        for _,term in ipairs(terms) do
            local amount=math.floor((row.geometry.clues[term.clue] or 0)/term.tiles)
            value=value+(term.negative and -amount or amount)
        end
        if value~=(row==guard.target and -1 or 0) then return false end
    end
    return true
end

-- A failed customer search can renew one previously published guard.
-- Recover only that host's terms from the plot properties after reload.
-- Publication drops all other hosts unless the survey qualifies them.
local function recheckGuard(center,guard)
    local count=center:GetProperty(patternKey..'COUNT') or 0
    if count<1 or count>6 then return end
    local terms={}
    local prefix='CSC_AI_SERVICE_SITE_WEIGHTED_'..guard.host.DistrictType..'__'
    for i=1,count do
        local id=patternIds[center:GetProperty(patternKey..i)]
        if not id or center:GetProperty(id)~=1 then return end
        if id:sub(1,#prefix)==prefix then
            local sign,clue,tiles=id:sub(#prefix+1):match('^([PN])_(.+)_AT_([1-6])$')
            if not sign or not (clue:match('^TERRAIN_') or clue:match('^FEATURE_')) then return end
            terms[#terms+1]={id=id,clue=clue,tiles=tonumber(tiles),negative=sign=='N'}
        end
    end
    if #terms>0 and exactDeduction(guard,terms) then return {terms=terms,gain=-1} end
end

-- In Atzcapotzalco a Holy Site and a Hub used four terms between
-- them. A Theater took the Flax until it received the same two terms.
-- Spend the unused part of the six-term budget, never a second search.
-- Stable ordering favors the hosts with the closest clear alternative.
local function shareDeduction(center,snapshot,guard,pattern)
    local width=#pattern.terms
    if not snapshot.guardCandidates or width==0 or width>3 or pattern.gain~=-1 then return end
    local hosts=snapshot.guardCandidates[guard.target.site.index]
    if not hosts then return end
    local choices={}
    for index,other in pairs(hosts) do
        if index~=guard.host.Index then choices[#choices+1]=other end
    end
    if #choices==0 then return end
    table.sort(choices,function(a,b)
        if a.gap~=b.gap then return a.gap<b.gap end
        return a.host.Index<b.host.Index
    end)
    for _,other in ipairs(choices) do
        if #pattern.terms+width>6 then break end
        local name=other.host.DistrictType
        local terms={}
        for i=1,width do
            local term=pattern.terms[i]
            local id='CSC_AI_SERVICE_SITE_WEIGHTED_'..name..'__'..(term.negative and 'N_' or 'P_')
                ..term.clue..'_AT_'..term.tiles
            if patternIds[DB.MakeHash(id)]~=id then break end
            terms[i]={id=id,clue=term.clue,tiles=term.tiles,negative=term.negative}
        end
        -- Never publish only half a cancellation, even on a modded host.
        if #terms==width and exactDeduction(other,terms) then
            for _,term in ipairs(terms) do
                servicePolicy.reserveCustomerClue(center,snapshot,name,term.clue)
                pattern.terms[#pattern.terms+1]=term
            end
        end
    end
end

-- Defer clearing a previous signed pattern until both passes have had
-- their turn. An unchanged guard can then survive a review without
-- detaching and reattaching five native adjustments.
function servicePolicy.finishGuard(city,center,pid,turn,snapshot)
    if snapshot.actualCustomer then return end
    local guard=snapshot.exactGuard
    if guard then
        local host=guard.host
        local pattern
        if snapshot.retryGuardHost==host.Index then
            pattern=recheckGuard(center,guard)
            if traceLite then
                print('CSC_LITE_GUARD_RECHECK',turn,pid,city:GetID(),host.DistrictType,
                    guard.target.site.index,pattern and #pattern.terms or 0)
            end
        else
            local solve,terms,attempts=makeWeightedCustomerSolver(guard.rows,host.DistrictType,true)
            if solve then pattern,attempts=solve(guard.target) end
            if traceLite then
                print('CSC_LITE_GUARD_SEARCH',turn,pid,city:GetID(),host.DistrictType,
                    guard.target.site.index,guard.anchor,guard.gap,terms,attempts,pattern and #pattern.terms or 0)
            end
        end
        if pattern then
            for _,term in ipairs(pattern.terms) do
                servicePolicy.reserveCustomerClue(center,snapshot,host.DistrictType,term.clue)
            end
            shareDeduction(center,snapshot,guard,pattern)
            return publishCustomerPattern(city,center,pid,host,pattern,guard.target.site.index,turn)
        end
    end
    return publishCustomerPattern(city,center,pid)
end
function servicePolicy.clear(city,center)
    -- On transfer retire both types of customer cue and the building
    -- forecasts together. Ordinary site changes clear just their own
    -- cue so a valid producer forecast stays active through the update.
    publishCustomerPattern(city,center,city:GetOwner())
    clearCustomer(city,center)
    servicePolicy.clearBuildings(city,center)
end

local function addCustomerSites(workingSites,earlySites,ix,quarterSite,pid,snapshot,reserved)
    local profile=profiles[ix]
    if not quarterSite or not profile then return end
    local ring=inspectRing(quarterSite,profile,pid,snapshot,true)
    -- A founded seller fixes the geometry before production finishes. If a
    -- mapped improvement can be built or repaired now, the next district
    -- choice can preserve that layout while a Builder catches up.
    if ring.baseWorking==0 and not ring.baseJob then return end
    for host,stage in pairs(serviceHosts[ix]) do
        if stage<4 or ring.specWorking>0 or ring.specJob then
            local working=ring.baseWorking>0 and (stage<4 or ring.specWorking>0)
            local desired=working and workingSites or earlySites
            local sites=desired[host] or {}
            for plot in pairs(ring.open) do
                -- These are local ranks for choosing a cue. The published
                -- pattern keeps the existing native adjacency magnitude.
                if not reserved[plot] then sites[plot]=working and 6 or 5 end
            end
            desired[host]=sites
        end
    end
end

-- The city can only plan around a resource after the player sees it.
-- Keep the same visibility test for both local and cross-city customers.
local function openCustomerSite(site,pid,snapshot,reserved)
    return not reserved[site.index] and not visibleResource(Players[pid],
        site.plot:GetResourceType(),snapshot.visibleResources)
end

local function visitNeighboringQuarters(snapshot,pid,buyerID,reserved,visit)
    local checked={}
    for _,site in ipairs(snapshot.candidates) do
        local plot=site.plot
        if openCustomerSite(site,pid,snapshot,reserved) then
            for direction=0,5 do
                local q=Map.GetAdjacentPlot(plot:GetX(),plot:GetY(),direction)
                local ix=q and q:GetDistrictType()
                if serviceHosts[ix] and q:GetOwner()==pid then
                    local index=q:GetIndex()
                    if not checked[index] then
                        checked[index]=true
                        local seller=Cities.GetPlotPurchaseCity(q)
                        local district=seller and seller:GetID()~=buyerID and seller:GetDistricts():GetDistrict(ix)
                        if district and not district:IsPillaged()
                                and district:GetX()==q:GetX() and district:GetY()==q:GetY() then
                            visit(ix,q)
                        end
                    end
                end
            end
        end
    end
end

-- The native queue can reject every specialty district while the current
-- population slots are occupied. RHAI5 can claim the next slot before a
-- later CSC review. Prepare the local footprint in advance for a founded
-- Quarter with working supply or an available supplier job. Civ still
-- decides when it can start a district.
local reviewInterval = 12
local function prepareCustomerSite(city,pid,host,ui,snapshot)
    if not servicePolicy.canPlanDistrict(city,pid,host) then return false end
    if snapshot.customerCapacity==nil then
        snapshot.customerCapacity=ui.GetDistrictCapacity and ui.GetDistrictCapacity(pid,city:GetID()) or false
    end
    local cap=snapshot.customerCapacity
    if not cap or not cap.allowed or not cap.used or cap.used>cap.allowed then return false end
    -- RH_m028.City checks its own free slots and CanHaveDistrict, without
    -- waiting for the stock production queue to accept a new item. Keep
    -- testing the footprint as that slot opens. The site still has to pass
    -- the normal ownership, supply, legality and rival checks below. Only
    -- the placement cue crosses this gap, never a production preference.
    if workshop==1 then return true end
    if cap.used~=cap.allowed then return false end
    -- Standalone's stock planner can also read a clue as growth opens a slot.
    -- Forecast only the next ordinary threshold; exceptions use actual admission.
    local rule=GameInfo.GlobalParameters.DISTRICT_POPULATION_REQUIRED_PER
    local step=rule and tonumber(rule.Value)
    return step and step>0 and cap.population and cap.population>0 and cap.population%step==0
        and cap.allowed==math.ceil(cap.population/step) and cap.turnsToGrowth
        and cap.turnsToGrowth>0 and cap.turnsToGrowth<=reviewInterval
end

servicePolicy.prepareDistrictSite=prepareCustomerSite

-- Remember where the last clue search failed. Rotate to the next district
-- first and the next plot when this district comes around again. The keys
-- belong to the city and owner, so a save/reload preserves the next choice
-- and a conqueror starts fresh. Success leaves the search order in place:
-- a city can keep a working cue while its layout remains competitive.
local function followsCursor(left,right,cursor)
    if (left>cursor)~=(right>cursor) then return left>cursor end
    return left<right
end

local function searchCustomerSites(city,pid,snapshot,desired,reserved,ui)
    if not next(desired) then return end
    local districts=city:GetDistricts()
    local cid=city:GetID()
    local incumbent=snapshot.singleCustomerSite
    local best,searched
    local cursorKey='CSC_AI_LITE_CUSTOMER_RETRY_'..pid..'_'
    local lastHost=city:GetProperty(cursorKey..'HOST')
    local hosts={}
    for host in GameInfo.Districts() do
        if desired[host.Index] or desired[replacements[host.Index]] then hosts[#hosts+1]=host end
    end
    if lastHost then
        table.sort(hosts,function(a,b)return followsCursor(a.Index,b.Index,lastHost) end)
    end
    local focus=snapshot.focus
    -- Retain the exchange through a lost slot. A failed encoding still
    -- rotates the search once so an impossible clue cannot monopolise it.
    -- Consume that deferral even when the alternative search succeeds.
    -- Keep the unfocused round-robin cursor for cities without a plan.
    if focus and focus.host==lastHost then
        city:SetProperty(cursorKey..'HOST',nil)
    end
    if focus and focus.host~=lastHost then
        for i,host in ipairs(hosts) do
            if host.Index==focus.host then table.insert(hosts,1,table.remove(hosts,i));break end
        end
    end
    for _,host in ipairs(hosts) do
        local sites=desired[host.Index] or desired[replacements[host.Index]]
        if not searched and (not incumbent or incumbent.host==host.DistrictType)
                and sites and next(sites) and not districts:HasDistrict(host.Index)
                and (canCityProduce(ui,snapshot,pid,cid,host.Hash)
                     or prepareCustomerSite(city,pid,host,ui,snapshot)) then
            local rows,targets={},{}
            -- Diagnostic pins explain only the intended site. Record the
            -- first rejection in the existing pass, without extra previews
            -- or changing which alternative gets the one solver attempt.
            local tracing=traceLite and focus and focus.step=='customer'
                and focus.host==host.Index and sites[focus.target]
            if tracing then snapshot.customerBlock='ineligible_site' end
            for group,list in ipairs({snapshot.candidates,snapshot.frontier,snapshot.coastalFrontier}) do
                for _,site in ipairs(list) do
                    if canSiteHost(site,host.Index,pid,cid) then
                        local geo=site.geometry or geometry(site,pid,snapshot.visibleResources)
                        site.geometry=geo
                        -- Treat every revealed deposit as protected even when unused.
                        -- Never publish a positive pattern at a material tile
                        -- or at a different future Quarter's planned plot.
                        local safe=group==1 and openCustomerSite(site,pid,snapshot,reserved)
                        if tracing and site.index==focus.target then
                            snapshot.customerBlock=group~=1 and 'frontier'
                                or reserved[site.index] and 'reserved'
                                or not safe and 'resource' or not geo.known and 'fog' or 'deferred'
                        end
                        local row={geometry=geo,site=site,owned=group==1,frontier=group~=1,cachePreview=true,
                            priority=safe and geo.known and sites[site.index]}
                        rows[#rows+1]=row
                        if row.priority then targets[#targets+1]=row end
                    end
                end
            end
            -- The same legal host and city can compare several Quarter links.
            local plotKey=cursorKey..host.Index
            local lastPlot=city:GetProperty(plotKey)
            if focus and focus.host==host.Index and focus.target==lastPlot then
                city:SetProperty(plotKey,nil)
            end
            if lastPlot then
                table.sort(targets,function(a,b)return followsCursor(a.site.index,b.site.index,lastPlot) end)
            end
            if focus and focus.host==host.Index and focus.target~=lastPlot then
                for i,row in ipairs(targets) do
                    if row.site.index==focus.target then table.insert(targets,1,table.remove(targets,i));break end
                end
            end
            for _,target in ipairs(targets) do
                local incumbentRank=incumbent and sites[incumbent.plot] or 0
                if not searched and target.priority and target.priority>incumbentRank then
                    local yields=ordinaryAdjacency(target,ui,pid,cid,host.Index)
                    local competitive=yields~=nil and yields~=false
                    local tracking=tracing and target.site.index==focus.target
                    if tracking and not competitive then snapshot.customerBlock='missing_preview' end
                    if focus and focus.step=='layout' then
                        -- Neither end exists yet. Offer at most one point,
                        -- including when the solver tries another footprint.
                        target.headroom=siteAllowance(target.site.plot,host.Index,pid,snapshot,nil)
                        competitive=competitive and target.headroom>0
                    elseif focus and focus.host==host.Index and focus.target==target.site.index then
                        if focus.ready then
                            target.ready=true
                            target.headroom=siteAllowance(target.site.plot,host.Index,pid,snapshot,{})
                            if tracking and competitive and target.headroom<=0 then
                                snapshot.customerBlock='no_headroom'
                            end
                            competitive=competitive and target.headroom>0
                        end
                        if competitive and workshop==1 and focus.working and target.priority==6
                                and (focus.ready or servicePolicy.investedSeller(focus,pid,ui,snapshot)) then
                            local _,_,room=siteAllowance(target.site.plot,host.Index,pid,snapshot,nil)
                            if room and room>=3 then target.premium=host.DistrictType end
                        end
                    end
                    -- Ask for production only when the pairing is credible.
                    -- Use the same previews as the ordinary search, including
                    -- natural Faith, river bonuses and unique replacements.
                    -- Rank 6 requires a real Quarter with working supply.
                    local precise=workshop==0 and target.priority==6
                    if competitive then
                        for _,row in ipairs(rows) do
                            local other=ordinaryAdjacency(row,ui,pid,cid,host.Index)
                            local dominates,strict=false,false
                            if other then dominates,strict=noWorse(yields,other) end
                            row.protect=not (dominates and strict)
                            -- Only the working-supply list assigns rank 6.
                            -- Both sites have passed the same Service, land,
                            -- visibility and reservation tests. An exact tie
                            -- in all six ordinary yields buys one point of
                            -- tolerance within the standing SQL bonus cap.
                            -- Recompute per target, even after an earlier
                            -- candidate was rejected by a stronger rival.
                            row.sharedPoint=row~=target and target.priority==6
                                and row.priority==6 and dominates and not strict
                                and siteAllowance(row.site.plot,host.Index,pid,snapshot,nil)>0
                            local repaid=workshop==0 and row~=target and not dominates
                                and servicePolicy.saleCoversGap(city,pid,host,snapshot,target,row,yields,other)
                            if row~=target and (row.sharedPoint or (row.owned and not dominates and not repaid)) then
                                precise=false
                            end
                            -- Leave a truly stronger owned site to its
                            -- ordinary decision. Missing stock data also
                            -- withholds the pattern for that comparison.
                            if row.owned and row~=target then
                                if not other then
                                    if tracking then
                                        snapshot.customerBlock='missing_rival_preview'
                                        snapshot.customerRival=row.site.index
                                    end
                                    competitive=false;break
                                end
                                local better,strictly=noWorse(other,yields)
                                -- A stronger site that destroys the last
                                -- supplier cannot deliver this exchange.
                                -- It still participates in all spill checks.
                                local destroys=target.ready and snapshot.threats and snapshot.threats[row.site.index]
                                destroys=destroys and destroys.suppliers and destroys.suppliers[focus.source]
                                if better and strictly and not destroys and not repaid then
                                    if tracking then
                                        snapshot.customerBlock='stronger_site'
                                        snapshot.customerRival=row.site.index
                                        -- Diagnostic only. Log the two six-yield
                                        -- previews already compared. No extra
                                        -- UI reads or change to the veto.
                                        local offered,rival=0,0
                                        for _,kind in ipairs(ordinaryYields) do
                                            offered=offered+yields[kind]
                                            rival=rival+other[kind]
                                        end
                                        print('CSC_LITE_NATURAL_RIVAL',Game.GetCurrentGameTurn(),pid,cid,
                                            host.DistrictType,target.site.index,row.site.index,offered,rival,
                                            target.priority,tostring(target.ready==true))
                                    end
                                    competitive=false;break
                                end
                            end
                        end
                    end
                    local pattern
                    if competitive then
                        searched=true
                        if tracking then snapshot.customerBlock='searched' end
                        pattern=solveCustomerPattern(rows,target)
                        if not pattern then
                            -- The first competitive site gets one bounded search.
                            -- Include frontier alternatives in the spill check.
                            local solve,terms,attempts=makeWeightedCustomerSolver(rows,host.DistrictType)
                            if solve then pattern,attempts=solve(target) end
                            print('CSC_LITE_WEIGHTED_SITE_SEARCH',Game.GetCurrentGameTurn(),pid,cid,
                                host.DistrictType,terms,attempts)
                        end
                        if not pattern then
                            snapshot.missedCustomerHost=host.Index
                            city:SetProperty(cursorKey..'HOST',host.Index)
                            city:SetProperty(plotKey,target.site.index)
                            print('CSC_LITE_CUSTOMER_SEARCH_MISS',Game.GetCurrentGameTurn(),pid,cid,
                                host.DistrictType,target.site.index,#targets)
                        end
                    end
                    if pattern and precise then
                        servicePolicy.priceCustomerSite(pattern,host.DistrictType)
                    elseif pattern and workshop==0 then
                        local peer=servicePolicy.sharedCustomerSite(pattern,host,rows,target,snapshot)
                        if peer then
                            servicePolicy.priceCustomerSite(pattern,host.DistrictType)
                            if pattern.weight==6 then pattern.sharedSite=peer end
                        end
                    end
                    if pattern and (not best or target.priority>best.rank or
                            #pattern.terms<#best.pattern.terms or
                            (#pattern.terms==#best.pattern.terms and host.Index<best.host.Index)) then
                        best={host=host,pattern=pattern,target=target.geometry.index,rank=target.priority,
                            confident=precise}
                    end
                end
            end
        end
    end
    return best,searched
end

local function customerPatternPlan(city,pid,snapshot,plans)
    if snapshot.preferQuarter then return end
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.GetDistrictAdjacency or not ui.CanProduceItem then return end
    local working,early,reserved={},{},{}
    for _,plot in pairs(plans) do reserved[plot]=true end
    local focus=snapshot.focus
    if focus and focus.step=='layout' then
        -- Both promoters now refer to the same pair. Rank four is below
        -- either founded-seller band (five and six). Pass all qualified
        -- alternatives to the same one-search cursor used for real sellers.
        if plans[focus.quarter]~=focus.source or reserved[focus.target] then return end
        local desired={}
        for host,links in pairs(snapshot.links) do
            for plot,link in pairs(links) do
                -- Production interest is already tied to this Quarter.
                -- A retry may change the buyer, never the seller.
                if link.step=='layout' and link.quarter==focus.quarter and link.source==focus.source then
                    desired[host]=desired[host] or {}
                    desired[host][plot]=4
                end
            end
        end
        return searchCustomerSites(city,pid,snapshot,desired,reserved,ui)
    end
    local function collect(ix,site)
        addCustomerSites(working,early,ix,site,pid,snapshot,reserved)
    end
    if snapshot.sellers then
        for _,seller in ipairs(snapshot.sellers) do collect(seller.ix,seller.plot) end
    else
        local districts=city:GetDistricts()
        for ix in pairs(serviceHosts) do
            local q=districts:GetDistrict(ix)
            if q and not q:IsPillaged() then collect(ix,Map.GetPlot(q:GetX(),q:GetY())) end
        end
        visitNeighboringQuarters(snapshot,pid,city:GetID(),reserved,collect)
    end
    local best,searched=searchCustomerSites(city,pid,snapshot,working,reserved,ui)
    -- Keep the one-search budget and all established customer clues. Early
    -- supply can fill a quiet review only when no working site got a search.
    if best or searched or snapshot.singleCustomerSite then return best,searched end
    return searchCustomerSites(city,pid,snapshot,early,reserved,ui)
end

-- The city has one investment review. First collect existing exchanges
-- and simple placement hints. Then reserve building slots for real pairs
-- before the signed site search can ask for its prospective buyer.
-- finishBuildings publishes once, after the final site is known.
function servicePolicy.review(city,center,pid,turn,snapshot,plans)
    servicePolicy.readBuildingPlan(center,pid,snapshot)
    reviewCustomerSites(city,center,pid,turn,snapshot,plans)
    requestStandingCustomer(city,pid,turn,snapshot)
    servicePolicy.selectBuildings(city,center,pid,turn,snapshot)
    local best,searched=customerPatternPlan(city,pid,snapshot,plans)
    snapshot.canProtect=not (best or searched or snapshot.singleCustomerSite)
    if searched and not best and not snapshot.singleCustomerSite
            and snapshot.missedCustomerHost and center:GetProperty(patternKey..'COUNT') then
        snapshot.retryGuardHost=snapshot.missedCustomerHost
    end
    if best then
        clearCustomer(city,center)
        if servicePolicy.reserveCustomerClue then
            for _,term in ipairs(best.pattern.terms) do
                servicePolicy.reserveCustomerClue(center,snapshot,best.host.DistrictType,term.clue)
            end
        end
        local active=publishCustomerPattern(city,center,pid,best.host,best.pattern,best.target,turn)
        -- The site cue is city-local. Stock Civ reads the district-type
        -- preference at player level and can choose production between city
        -- reviews. A prepared standalone site has already passed the unlock,
        -- placement and next-slot growth test in prepareCustomerSite: the
        -- slot is expected within the preference's 12-turn lifetime. Ask
        -- ahead of growth only for a published site with working supply.
        -- RHAI5's foundation comparison reads the site's adjacency directly.
        -- It can prepare far ahead of growth, so keep its stock production
        -- preference on the existing admission schedule.
        if active then
            snapshot.actualCustomer={host=best.host.Index,plot=best.target,confident=best.confident}
            if traceLite and workshop==0 then
                print('CSC_LITE_SITE_PRICE',turn,pid,city:GetID(),best.host.DistrictType,best.target,
                    best.pattern.gain,best.pattern.weight or 0,tostring(best.confident))
                if best.pattern.sharedSite then
                    print('CSC_LITE_SHARED_PRICE',turn,pid,city:GetID(),best.host.DistrictType,best.target,
                        best.pattern.sharedSite,best.pattern.gain)
                end
            end
            if traceLite and best.pattern.peers then
                print('CSC_LITE_SHARED_CUSTOMER_SITES',turn,pid,city:GetID(),best.host.DistrictType,
                    best.target,table.concat(best.pattern.peers,','))
            end
            local admitted=canCityProduce(ExposedMembers.CSC_Adjacency,snapshot,pid,city:GetID(),best.host.Hash)
            snapshot.actualCustomer.admitted=admitted
            if traceLite and workshop==1 and not admitted and snapshot.customerCapacity
                    and snapshot.customerCapacity.used<snapshot.customerCapacity.allowed then
                print('CSC_LITE_OPEN_SLOT_SITE',turn,pid,city:GetID(),best.host.DistrictType,
                    best.target,snapshot.customerCapacity.used,snapshot.customerCapacity.allowed)
            end
            local basis=best.rank==6 and 'working_supply' or best.rank==5 and 'supplier_job' or 'layout'
            print('CSC_LITE_CUSTOMER_INVESTMENT',turn,pid,city:GetID(),best.host.DistrictType,
                  best.target,admitted and 'available' or 'prepared',basis)
            if best.rank==6 and (workshop==1 and admitted or best.confident) then
                servicePolicy.wantDistrict(Players[pid],city,turn,best.host.DistrictType)
                if not admitted then
                    print('CSC_LITE_NEXT_SLOT_INTEREST',turn,pid,city:GetID(),best.host.DistrictType,best.target)
                end
            end
        end
    elseif not servicePolicy.guardSupply then publishCustomerPattern(city,center,pid) end
end
print('CSC_LITE_SERVICE_CUSTOMER_PATTERN_READY')

servicePolicy.deferFirstReview=true
-- Preserve the existing save format. The three publishers already keep
-- the active native IDs by hash. No search of every possible clue is needed.
function servicePolicy.restoreSiteGates(center)
    local saved,seen={},{}
    local function remember(hash,catalogue)
        if hash and not seen[hash] then
            seen[hash]=true
            saved[#saved+1]={hash=hash,id=catalogue[hash]}
        end
    end
    remember(center:GetProperty(key),ids)
    for i=1,center:GetProperty(patternKey..'COUNT') or 0 do
        remember(center:GetProperty(patternKey..i),patternIds)
    end
    for i=1,center:GetProperty(slot..'COUNT') or 0 do
        remember(center:GetProperty(slot..i),guardIds)
    end
    siteGates.restore(center,saved)
end
-- Exchange planning. Store one spatial intention per city. The city owns
-- the missing district and may trade with a Quarter across its boundary.
-- Reconstruct economics from today's map before spending a cue. No saved
-- value is a reservation, a game order or evidence of construction.
do
    local prefix='CSC_AI_LITE_EXCHANGE_'
    local fields={'owner','seller','quarter','source','host','target','supplier','since'}
    local function loadPlan(city,pid)
        if city:GetProperty(prefix..'owner')~=pid then return end
        local old={}
        for _,k in ipairs(fields) do
            old[k]=city:GetProperty(prefix..k)
            if old[k]==nil then return end
        end
        return old
    end

    -- A harvest can leave a customer offer pointing at an empty deposit
    -- until the next regular review (Cempoala, T203–207). A neighbouring
    -- city's district event can also wake only the city that placed it.
    -- During the existing city rotation check just the three saved plots.
    -- All came from revealed land owned by this player. Only the normal
    -- budgeted review may choose a new supplier, withdraw or replace cues.
    function servicePolicy.exchangeDisplaced(city,pid)
        if city:GetProperty(prefix..'owner')~=pid then return false end
        local supplier=city:GetProperty(prefix..'supplier')
        local source=city:GetProperty(prefix..'source')
        local target=city:GetProperty(prefix..'target')
        if not supplier or not source or not target then return true end
        local base=Map.GetPlotByIndex(supplier)
        local quarter=city:GetProperty(prefix..'quarter')
        local profile=profiles[quarter]
        if not base or base:GetOwner()~=pid or base:GetDistrictType()>=0
                or not profile or not profile.resources[base:GetResourceType()] then return true end
        local q=Map.GetPlotByIndex(source)
        if not q or q:GetOwner()~=pid then return true end
        local district=q:GetDistrictType()
        if district>=0 and district~=quarter then return true end
        local h=Map.GetPlotByIndex(target)
        if not h or h:GetOwner()~=pid then return true end
        local host=h:GetDistrictType()
        return host>=0 and host~=city:GetProperty(prefix..'host')
    end

    local function sameLink(a,b)
        return a and b and a.seller==b.seller and a.quarter==b.quarter and a.source==b.source
            and a.host==b.host and a.target==b.target
    end

    local function savePlan(city,pid,turn,old,plan)
        if plan then
            plan.owner=pid
            plan.since=sameLink(plan,old) and old.since or turn
        elseif not old and city:GetProperty(prefix..'owner')==nil then return end
        -- Properties survive reload. A replacement supplier keeps the
        -- original layout's age and never inherits an old score.
        for _,k in ipairs(fields) do
            local value=plan and plan[k]
            if city:GetProperty(prefix..k)~=value then city:SetProperty(prefix..k,value) end
        end
        if plan then
            print('CSC_LITE_EXCHANGE',turn,pid,city:GetID(),plan.since,plan.seller,plan.quarter,
                plan.source,plan.host,plan.target,plan.supplier,plan.score,plan.step)
        elseif old then
            print('CSC_LITE_EXCHANGE_END',turn,pid,city:GetID(),old.source,old.target)
        end
    end

    local function prefer(a,b)
        if not b or a.score~=b.score then return not b or a.score>b.score end
        if a.source~=b.source then return a.source<b.source end
        if a.quarter~=b.quarter then return a.quarter<b.quarter end
        if a.host~=b.host then return a.host<b.host end
        return a.target<b.target
    end

    -- Different district variants share the same economic family. Resolve
    -- once from the loaded rules, then check the actual player's variant.
    local hosts={}
    for ix,links in pairs(serviceHosts) do
        local list={}
        for host in GameInfo.Districts() do
            local family=replacements[host.Index] or host.Index
            local stage=links[family] or links[host.Index]
            if stage then
                local producers={}
                for building,level in pairs((sellers[ix] or {})[family] or {}) do
                    if level==stage then producers[building]=level end
                end
                list[#list+1]={row=host,stage=stage,producers=producers}
            end
        end
        hosts[ix]=list
    end

    -- Napata's Holy Site missed the Workshop comparison by less than
    -- one private adjacency point. Its supplying city already had the
    -- Textile Workshop and could start the Tailor. Treat that one-step
    -- investment as grounds for an isolated site hint only. The seller
    -- still needs its own production decision and does not count as ready.
    function servicePolicy.investedSeller(plan,pid,ui,snapshot)
        if not ui or not ui.CanProduceItem or plan.step~='customer' or not plan.working then return false end
        local plot=Map.GetPlotByIndex(plan.source)
        local city=plot and Cities.GetPlotPurchaseCity(plot)
        if not city or city:GetOwner()~=pid or city:GetID()~=plan.seller then return false end
        local stock=city:GetBuildings()
        for _,link in ipairs(hosts[plan.quarter] or {}) do
            if link.row.Index==plan.host then
                for ix in pairs(link.producers) do
                    if not stock:HasBuilding(ix) and prerequisites[ix] and
                            canCityProduce(ui,snapshot,pid,plan.seller,GameInfo.Buildings[ix].Hash) then
                        for _,parent in ipairs(prerequisites[ix]) do
                            if stageByBuilding[GameInfo.Buildings[parent].BuildingType]
                                    and stock:HasBuilding(parent) and not stock:IsPillaged(parent)
                                    and stock:GetBuildingLocation(parent)==plan.source then return true end
                        end
                    end
                end
                break
            end
        end
        return false
    end

    -- Collect only actual, supplied sellers. The ordinary signed solver
    -- below still verifies the footprint against all its legal competitors.
    -- Local points rank feasible projects, never Civ production scores.
    -- A ready seller saves a whole building step (24). Earlier trading
    -- stages, redundancy and continuity break closer calls. A temporary
    -- slot hold need not destroy a plan. The publishing pass checks slots.
    local function ordinaryValue(site,host,ui,pid,cid)
        if not ui or not ui.GetDistrictAdjacency then return 0 end
        -- Only adjacent, legal, deposit-free candidates reach this lookup.
        -- Reuse it in the safety comparison and across shared recipients.
        site.exchangeYields=site.exchangeYields or {}
        if site.exchangeYields[host]==nil then
            site.exchangeYields[host]=ordinaryAdjacency({geometry=site},ui,pid,cid,host) or false
        end
        local yields=site.exchangeYields[host]
        if not yields then return 0 end
        local total=0
        for _,id in ipairs(ordinaryYields) do total=total+yields[id] end
        return math.min(6,total)
    end

    -- Each host preview is shared with the later pattern solver. If the
    -- city budget runs out, tell the caller to discard *all* extra credits
    -- for this industry. A failed native preview earns no extra points.
    local function previewOpening(row,choices,ui,pid,cid,snapshot)
        for _,plot in ipairs(row.site.geometry.openOwned) do
            local site=snapshot.openingSites[plot:GetIndex()]
            if site and not snapshot.threats[site.index] then
                for _,host in ipairs(choices) do
                    if canSiteHost(site,host,pid,cid) then
                        if not site.exchangeYields or site.exchangeYields[host]==nil then
                            if snapshot.openingReads>=24 then return false end
                            snapshot.openingReads=snapshot.openingReads+1
                        end
                        local value=ordinaryValue(site,host,ui,pid,cid)
                        -- Several hosts may share one tile. Credit only
                        -- the best option and resolve ties by stable IDs.
                        if value>0 and (not row.best or value>row.best
                                or value==row.best and (host<row.host
                                    or host==row.host and site.index<row.target)) then
                            row.best,row.host,row.target=value,host,site.index
                        end
                    end
                end
            end
        end
        return true
    end

    -- Two equally supplied Quarter sites can leave very different options
    -- for a Holy Site, Hub or Harbor. Compare the customer's own ordinary
    -- yields before the signed Quarter search commits to one footprint.
    -- These are local ranking points only. Leave the actual site bonus,
    -- spill checks and competition with other districts to the usual paths.
    function servicePolicy.compareOpenings(city,pid,profile,sites,snapshot,turn)
        local ix=profile.district.Index
        local projected=snapshot.projected and snapshot.projected[ix]
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        if not projected or not ui or not ui.GetDistrictAdjacency or #sites<2 then return end
        local contenders,leader={},nil
        local terrain=landscape[ix] or {}
        for _,item in ipairs(sites) do
            if item.baseCount>0 and not item.protected and not item.skipLayoutCue then
                local index=item.geometry.index
                local row={site=item,index=index,value=rank(item,terrain)}
                contenders[#contenders+1]=row
                if not leader or row.value>leader.value or row.value==leader.value and index<leader.index then
                    leader=row
                end
            end
        end
        -- Four points per ordinary yield, capped at three. A future host
        -- cannot pay for losing a second Base (16–24) or a working input (24).
        -- Skip the lookup when no alternative can reach the leading site.
        local challenge=false
        for _,row in ipairs(contenders) do
            if row~=leader and row.value+12>=leader.value and projected[row.index] then
                challenge=true;break
            end
        end
        if not challenge then return end
        local cid=city:GetID()
        -- Founding can precede Currency, Celestial Navigation or another
        -- host unlock. Rank future terrain while the Quarter can still move.
        -- Only this bounded comparison sees locked hosts. planOpening and
        -- the customer publisher still require canPlanDistrict before an
        -- actual buyer or a district preference can reach Civ.
        local choices={}
        local eligible=workshop==0 and servicePolicy.missingDistrict or servicePolicy.canPlanDistrict
        for _,link in ipairs(hosts[ix] or {}) do
            if link.stage<=3 and eligible(city,pid,link.row) then
                choices[#choices+1]=link.row.Index
            end
        end
        if #choices==0 then return end
        if not snapshot.openingSites then
            snapshot.openingSites={}
            for _,site in ipairs(snapshot.candidates) do snapshot.openingSites[site.index]=site end
        end
        -- At most four complete six-hex rings of new previews per city,
        -- shared across all industries. Repeated sites cost no extra reads.
        -- Discard the whole comparison on overflow, so iteration order
        -- cannot award a bonus just to the first plot in a crowded city.
        snapshot.openingReads=snapshot.openingReads or 0
        local start=snapshot.openingReads
        for _,row in ipairs(contenders) do
            if row.value+12>=leader.value and projected[row.index]
                    and not previewOpening(row,choices,ui,pid,cid,snapshot) then
                if traceLite then print('CSC_LITE_OPENING_LIMIT',turn,pid,cid,ix,start) end
                return
            end
        end
        local best,highest=leader,leader.value
        for _,row in ipairs(contenders) do
            if row.best then
                local credit=4*math.min(3,row.best)
                row.site.partnerValue=row.site.partnerValue+credit
                projected[row.index]={host=row.host,target=row.target}
                local value=row.value+credit
                if value>highest or value==highest and row.index<best.index then
                    best,highest=row,value
                end
            end
        end
        if traceLite then
            print('CSC_LITE_OPENING_RANK',turn,pid,cid,ix,leader.index,best.index,
                best.host or -1,best.target or -1,best.best or 0,snapshot.openingReads-start)
            if best.host and workshop==0 and not servicePolicy.canPlanDistrict(city,pid,GameInfo.Districts[best.host]) then
                print('CSC_LITE_FUTURE_TERRAIN',turn,pid,cid,ix,leader.index,best.index,
                    best.host,best.target,best.best)
            end
        end
    end

    local function consider(city,pid,snapshot,ix,q)
        local ring=inspectRing(q,profiles[ix],pid,snapshot,true)
        if ring.baseWorking==0 and not ring.baseJob then return end
        local source=Cities.GetPlotPurchaseCity(q)
        if not source or source:GetOwner()~=pid then return end
        local district=source:GetDistricts():GetDistrict(ix)
        if not district or district:IsPillaged() then return end
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        for _,link in ipairs(hosts[ix]) do
            local host,stage=link.row,link.stage
            if (stage<4 or ring.specWorking>0 or ring.specJob)
                    and servicePolicy.canPlanDistrict(city,pid,host) then
                local working=ring.baseWorking>0 and (stage<4 or ring.specWorking>0)
                local ready,queuedSeller
                if working then ready,queuedSeller=readySeller(q,profiles[ix],pid,snapshot,link.producers) end
                local score=(working and 40 or 0)+(ready and 24 or 0)+(district:IsComplete() and 8 or 0)
                    +4*math.min(2,ring.base-1)+4*(4-stage)
                for _,site in ipairs(snapshot.candidates) do
                    if ring.open[site.index] and canSiteHost(site,host.Index,pid,city:GetID()) then
                        local plan={quarter=ix,source=q:GetIndex(),seller=source:GetID(),
                            host=host.Index,target=site.index,supplier=ring.basePlot:GetIndex(),
                            queuedSeller=queuedSeller,specialty=ring.specWorking>0,
                            step='customer',working=working,ready=ready,score=score}
                        -- The two-point tie preference is smaller than one
                        -- ordinary yield (four). Never retain an inferior
                        -- site that the signed solver will reject anyway.
                        plan.score=score+4*ordinaryValue(site,host.Index,ui,pid,city:GetID())
                        if sameLink(plan,snapshot.priorExchange) then plan.score=plan.score+2 end
                        local links=snapshot.links[host.Index] or {}
                        snapshot.links[host.Index]=links
                        if prefer(plan,links[site.index]) then links[site.index]=plan end
                        if prefer(plan,snapshot.focus) then snapshot.focus=plan end
                    end
                end
            end
        end
    end

    function servicePolicy.beginExchange(city,pid,snapshot)
        snapshot.projected={}
        snapshot.links={}
        local old=loadPlan(city,pid)
        if old then
            local plot=Map.GetPlotByIndex(old.target)
            local kind=plot and plot:GetDistrictType()
            if plot and plot:GetOwner()==pid and (kind<0 or kind==old.host) then
                snapshot.priorExchange=old
            end
            snapshot.savedExchange=old
        end
        snapshot.sellers={}
        local function collect(ix,q)
            snapshot.sellers[#snapshot.sellers+1]={ix=ix,plot=q}
            consider(city,pid,snapshot,ix,q)
        end
        local districts=city:GetDistricts()
        for ix in pairs(serviceHosts) do
            local d=districts:GetDistrict(ix)
            if d and not d:IsPillaged() then collect(ix,Map.GetPlot(d:GetX(),d:GetY())) end
        end
        visitNeighboringQuarters(snapshot,pid,city:GetID(),{},collect)
        local focus=snapshot.focus
        if focus then
            local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
            local host=GameInfo.Districts[focus.host]
            -- A saved intention can remain through a full city. Only let
            -- it compete for the next slot when a cue is actually timely.
            if not ui or not ui.CanProduceItem or not ui.GetDistrictAdjacency
                    or not (canCityProduce(ui,snapshot,pid,city:GetID(),host.Hash)
                        or prepareCustomerSite(city,pid,host,ui,snapshot)) then
                snapshot.waitingExchange=focus
                snapshot.focus=nil
            end
        end
    end

    -- Preview only unlocked or near-slot hosts. A missing preview is
    -- different from a valid zero-yield site. The latter can still earn
    -- a cue when its alternatives also have no ordinary adjacency.
    local function openingCandidate(site,link,layout,ui,pid,cid,snapshot)
        local host=link.row.Index
        if not canSiteHost(site,host,pid,cid) then return end
        local ordinary=ordinaryValue(site,host,ui,pid,cid)
        if not site.exchangeYields[host] then return end
        local plan={seller=cid,quarter=layout.quarter,source=layout.source,host=host,
            target=site.index,supplier=layout.supplier,step='layout',
            score=layout.score+4*(3-link.stage)+4*ordinary}
        if sameLink(plan,snapshot.priorExchange) then plan.score=plan.score+2 end
        -- One site can serve two proposed Quarters. Remember the stronger
        -- link if a retry publishes this site instead of the first choice.
        local links=snapshot.links[host] or {}
        snapshot.links[host]=links
        if prefer(plan,links[site.index]) then links[site.index]=plan end
        return plan
    end

    -- A city can put down the customer before the Quarter. Start with the
    -- selected Quarter footprints only. For each, compare up to six local
    -- plots for its actual Stage 2/3 Service hosts. The early geometry
    -- pass may also have seen a neighboring city's land. Remember that
    -- option without trying to publish a rule in another city's name.
    local function planOpening(city,pid,snapshot,plans)
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        local cid=city:GetID()
        local best,fallback
        local prior=snapshot.priorExchange
        for ix,index in pairs(plans) do
            local footprint=snapshot.projected[ix] and snapshot.projected[ix][index]
            if footprint then
                local ring=inspectRing(Map.GetPlotByIndex(index),profiles[ix],pid,snapshot,true)
                if ring.base>0 and ring.open[footprint.target] then
                    local working=ring.baseWorking>0
                    -- Keep a working input worth more than a speculative
                    -- customer's entire terrain premium. One extra input
                    -- or an earlier stage is worth one ordinary yield.
                    local value=(working and 40 or 0)+4*math.min(2,ring.base-1)
                        +((ring.spec or 0)>0 and 4 or 0)
                    local provisional={seller=cid,quarter=ix,source=index,host=footprint.host,
                        target=footprint.target,supplier=ring.basePlot:GetIndex(),step='layout',score=value}
                    if ui and ui.GetDistrictAdjacency and ui.CanProduceItem and (working or ring.baseJob) then
                        for _,link in ipairs(hosts[ix] or {}) do
                            local host=link.row
                            if link.stage<=3 and servicePolicy.canPlanDistrict(city,pid,host) then
                                local timely=canCityProduce(ui,snapshot,pid,cid,host.Hash)
                                    or prepareCustomerSite(city,pid,host,ui,snapshot)
                                local previous=prior and prior.seller==cid and prior.source==index
                                    and prior.quarter==ix and prior.host==host.Index
                                for _,site in ipairs(snapshot.candidates) do
                                    -- Competing Quarter proposals are still provisional.
                                    -- reviewCity withdraws the losing proposal before
                                    -- publishing. Only the seller's own tile is taken.
                                    if site.index~=index and ring.open[site.index] and timely then
                                        local plan=openingCandidate(site,link,provisional,ui,pid,cid,snapshot)
                                        if plan and prefer(plan,best) then best=plan end
                                    elseif previous and site.index==prior.target and ring.open[site.index]
                                            and canSiteHost(site,host.Index,pid,cid) then
                                        -- Temporary lack of a slot should not replace
                                        -- the chosen tile with the first in map order.
                                        provisional.host=host.Index
                                        provisional.target=site.index
                                    end
                                end
                            end
                        end
                    end
                    if sameLink(provisional,snapshot.priorExchange) then provisional.score=value+2 end
                    if prefer(provisional,fallback) then fallback=provisional end
                end
            end
        end
        return best,fallback
    end

    -- Both orders share a comparison before any district flags are written.
    -- Existing supply earns 40 on either side. An operating buyer receives
    -- the same 24 as a ready seller. The 8/12-point head start for a founded
    -- partner is worth less than the first functioning improvement.
    function servicePolicy.selectExchange(city,pid,snapshot,plans)
        local best=snapshot.focus
        for ix,index in pairs(plans) do
            local q=Map.GetPlotByIndex(index)
            local ring=inspectRing(q,profiles[ix],pid,snapshot,true)
            local buyers=snapshot.operatingBuyers and snapshot.operatingBuyers[ix]
            for _,p in ipairs(ring.hosts) do
                local host=p:GetDistrictType()
                local stage=(serviceHosts[ix] or {})[replacements[host] or host]
                if stage and ring.base>0 and (stage<4 or ring.spec>0) then
                    local working=ring.baseWorking>0 and (stage<4 or ring.specWorking>0)
                    local ready=buyers and (buyers[p:GetIndex()] or 0)>0
                    local plan={seller=city:GetID(),quarter=ix,source=index,host=host,target=p:GetIndex(),
                        supplier=ring.basePlot:GetIndex(),step='quarter',working=working,ready=ready,
                        score=12+(working and 40 or 0)+(ready and 24 or 0)+4*(4-stage)+4*math.min(2,ring.base-1)}
                    if sameLink(plan,snapshot.priorExchange) then plan.score=plan.score+2 end
                    if prefer(plan,best) then best=plan end
                end
            end
        end
        if best and best.step=='quarter' then
            snapshot.preferQuarter=true
            snapshot.focus=nil
        elseif not best and not snapshot.waitingExchange then
            -- A real anchor takes precedence even while its next district
            -- waits for population. Only an uncommitted city starts a pair.
            local opening,fallback=planOpening(city,pid,snapshot,plans)
            snapshot.focus=opening
            best=opening or fallback
        end
        snapshot.chosenExchange=best
    end

    -- RHAI5 can lay several foundations before another review. In Madrid
    -- the offered Bakers site was also the only Sheep for a Tailors plan.
    -- The normal map guard cannot see an unfounded Quarter. Use the same
    -- rings selectExchange just evaluated, with no second map survey.
    local function criticalInput(snapshot,ix,source,other)
        local cached=snapshot.supplierRings and snapshot.supplierRings[ix]
        local ring=cached and cached[source]
        if not ring then return end
        -- inspectRing records a working copy first. With none working,
        -- a sole legal job is the only immediate path to supply. Do not
        -- encourage a second Quarter to consume that plot just because
        -- another deposit exists behind an unlock or incompatible use.
        if ring.basePlot and ring.basePlot:GetIndex()==other then
            if ring.base==1 or ring.baseWorking==1 then return 'base' end
            if ring.baseWorking==0 and ring.baseJobs==1 then return 'base_job' end
        end
        if ring.specPlot and ring.specPlot:GetIndex()==other then
            if ring.spec==1 or ring.specWorking==1 then return 'specialty' end
            if ring.specWorking==0 and ring.specJobs==1 then return 'specialty_job' end
        end
    end

    function servicePolicy.exchangeConflict(snapshot,ix,plot)
        local choice=snapshot.chosenExchange or snapshot.waitingExchange
        if not choice then return end
        if plot==choice.target then return 'customer' end
        if ix==choice.quarter and plot==choice.source then return end
        if plot==choice.source then return 'quarter' end
        -- One city can safely develop two industries off a shared input.
        -- Withhold a competing proposal only when a planned district would
        -- consume a critical tile, including the competing plan's own input.
        local loss=criticalInput(snapshot,choice.quarter,choice.source,plot)
        if loss then return loss end
        if criticalInput(snapshot,ix,plot,choice.source)
                or criticalInput(snapshot,ix,plot,choice.target) then return 'dependent' end
    end

    function servicePolicy.finishExchange(city,pid,turn,snapshot)
        local best=snapshot.chosenExchange or snapshot.waitingExchange
        -- A failed geometry search can hand off to another supported
        -- customer. Remember the link we actually published, including
        -- its matching seller and supplier, rather than a rejected target.
        local actual=snapshot.actualCustomer
        -- Log the reason once per quiet review. Search misses have their
        -- own receipt and the offline reader gives that event precedence.
        -- Keep diagnostic fields off city properties and out of save data.
        if traceLite and best and best.step=='customer' and not actual and not snapshot.singleCustomerSite then
            local reason=best==snapshot.waitingExchange and 'awaiting_admission'
                or snapshot.customerBlock or 'outside_search'
            print('CSC_LITE_CUSTOMER_WITHHELD',turn,pid,city:GetID(),best.host,best.target,
                reason,snapshot.customerRival or -1)
        end
        if actual and snapshot.links[actual.host] then
            best=snapshot.links[actual.host][actual.plot] or best
        end
        savePlan(city,pid,turn,snapshot.savedExchange,best)
    end
end

-- The ordinary turn pass rotates through due cities. Each survey can
-- replace stale placement clues, review supply and renew investment interest.
-- Civ reads the plot properties at its next native district comparison.
local ordered = {}
for _, profile in pairs(profiles) do ordered[#ordered+1] = profile end
table.sort(ordered,function(a,b) return a.district.DistrictType < b.district.DistrictType end)
local lastReview = 'CSC_AI_LOCAL_REVIEW_TURN'
local ownerKey = 'CSC_AI_LOCAL_CUE_OWNER'

-- A buyer completion can change which building should be prepared even
-- if the map is unchanged. Never reuse a pending district comparison here:
-- it needs live supply, queue head, capacity and a fresh check of rivals.
-- Leave the spatial timestamp untouched so repeated construction events
-- cannot postpone the ordinary survey. A fresh snapshot also avoids
-- retaining plot handles or eligibility results across reloads.
local function reviewBuildings(city,center,pid,turn)
    if city:GetProperty('CSC_AI_LITE_EXCHANGE_owner')==pid
            or center:GetProperty(patternKey..'COUNT')
            or center:GetProperty('CSC_AI_LIGHT_CUSTOMER_HASH') then return false end
    local snapshot={visibleResources={},links={}}
    servicePolicy.readBuildingPlan(center,pid,snapshot)
    for _,profile in ipairs(ordered) do
        reviewIndustry(city,pid,turn,profile.district.Index,profile,snapshot)
    end
    servicePolicy.selectBuildings(city,center,pid,turn,snapshot)
    servicePolicy.finishBuildings(city,pid,turn,snapshot)
    print('CSC_LITE_BUILDING_REVIEW',turn,pid,city:GetID())
    return true
end

local function singlePlayer()
    if GameConfiguration and type(GameConfiguration.IsAnyMultiplayer) == 'function' and type(GameConfiguration.IsHotseat) == 'function' then
        return GameConfiguration.IsAnyMultiplayer() == false and GameConfiguration.IsHotseat() == false
    end
    local ui = ExposedMembers and ExposedMembers.CSC_Adjacency
    return ui and type(ui.IsSinglePlayer) == 'function' and ui.IsSinglePlayer() == true
end

servicePolicy.isSinglePlayer=singlePlayer

local function update(city,center,player,profile,cue,turn)
    pairPolicy.update(city,center,player,profile,cue,turn,ownerKey)
end

local function reviewCity(chosen,chosenCenter,id,turn)
    local evaluated, matched = 0, 0
    local snapshot=citySites(chosen,id)
    -- Never pay for destroying the supply we are also trying to defend.
    -- Establish protection before scoring a second Quarter, even if the
    -- supplying Quarter is still a foundation. No site is made illegal.
    threatened(chosen,id,snapshot)
    if servicePolicy.beginExchange then servicePolicy.beginExchange(chosen,id,snapshot) end
    local proposals={}
    local plans={}
    for _, profile in ipairs(ordered) do
        local cue
        if not chosen:GetDistricts():HasDistrict(profile.district.Index) then
            local sites = ownedSites(chosen,id,profile,snapshot)
            if servicePolicy.compareOpenings then
                servicePolicy.compareOpenings(chosen,id,profile,sites,snapshot,turn)
            end
            evaluated = evaluated + #sites
            cue = pairPolicy.choose(sites,chosen,id,profile,turn,snapshot)
            if cue then matched = matched + 1 end
            if servicePolicy and cue and cue.target then plans[profile.district.Index]=cue.target end
        end
        proposals[profile.district.Index]=cue
    end
    if servicePolicy.selectExchange then servicePolicy.selectExchange(chosen,id,snapshot,plans) end
    for _,profile in ipairs(ordered) do
        local ix=profile.district.Index
        local cue=proposals[ix]
        local conflict=cue and cue.target and servicePolicy.exchangeConflict
            and servicePolicy.exchangeConflict(snapshot,ix,cue.target)
        -- Leave standalone negative floors intact. Withdraw the whole
        -- bundle for a conflicting positive proposal. Leaving only its
        -- negative terms on would penalize every tile for this Quarter.
        if conflict then
            plans[ix]=nil
            cue={floor=false}
            print('CSC_LITE_EXCHANGE_WITHHELD',turn,id,chosen:GetID(),profile.district.DistrictType,
                proposals[ix].target)
            if traceLite then
                local plan=snapshot.chosenExchange or snapshot.waitingExchange
                print('CSC_LITE_EXCHANGE_CONFLICT',turn,id,chosen:GetID(),ix,proposals[ix].target,
                    conflict,plan.quarter,plan.source,plan.target)
            end
        end
        update(chosen,chosenCenter,id,profile,cue,turn)
    end
    if servicePolicy then
        servicePolicy.review(chosen,chosenCenter,id,turn,snapshot,plans)
        if servicePolicy.finishExchange then servicePolicy.finishExchange(chosen,id,turn,snapshot) end
        if workshop==0 and snapshot.links then servicePolicy.finishBuildings(chosen,id,turn,snapshot) end
        if servicePolicy.guardSupply then servicePolicy.guardSupply(chosen,chosenCenter,id,turn,snapshot) end
    end
    chosen:SetProperty(lastReview,turn)
    print('CSC_LOCAL_CUE_REVIEW',turn,id,chosen:GetID(),evaluated,matched)
end

-- Later-era starts can begin well past absolute turn one. Use the same
-- opening window as CSC's material placement. Autoplay can later report
-- the human observer as AI, so never infer its identity from an old save.
local openingTurn = GameConfiguration and GameConfiguration.GetStartTurn
    and GameConfiguration.GetStartTurn() or 0
local function originalComputer(player, id, turn)
    local seatKey = 'CSC_AI_OriginalHuman_' .. id
    local original = Game:GetProperty(seatKey)
    if original == nil and turn <= openingTurn + 1 then
        original = player:IsHuman() and 1 or 0
        Game:SetProperty(seatKey,original)
    end
    return original == 0 and not player:IsHuman()
end

local function reviewPlayer(player, turn)
    local id = player:GetID()
    local eligible = originalComputer(player,id,turn)
    if player:GetProperty('CSC_AI_LOCAL_PASS_TURN') == turn then return end
    player:SetProperty('CSC_AI_LOCAL_PASS_TURN',turn)

    local chosen, chosenCenter, oldest, pending
    for _, city in player:GetCities():Members() do
        local center = Map.GetPlot(city:GetX(),city:GetY())
        local previousOwner = center:GetProperty(ownerKey)
        if previousOwner ~= nil and (previousOwner ~= id or not eligible) then
            -- Plot properties remain after conquest. Withdraw the old plan
            -- before the new owner's normal decisions, including human seats.
            for _, profile in ipairs(ordered) do update(city,center,id,profile,nil,turn) end
            if servicePolicy then servicePolicy.clear(city,center) end
            if servicePolicy and servicePolicy.clearProtection then servicePolicy.clearProtection(city,center) end
            center:SetProperty(ownerKey,nil)
        end
        if eligible then
            if servicePolicy and servicePolicy.prepareConstruction then
                servicePolicy.prepareConstruction(city,center,id)
            end
            -- Coalesce with ordinary events and respect the same per-player
            -- review limit. Unchanged plans never reset their review age.
            if servicePolicy and servicePolicy.wakeDisplacedExchange then
                servicePolicy.wakeDisplacedExchange(city,id)
            end
            local reviewed = city:GetProperty(lastReview) or -reviewInterval
            if workshop==0 and not pending then pending=city:GetProperty('CSC_AI_LITE_URGENT_'..id) end
            if turn-reviewed >= reviewInterval and
                    (not chosen or reviewed < oldest or (reviewed == oldest and center:GetIndex() < chosenCenter:GetIndex())) then
                chosen,chosenCenter,oldest = city,center,reviewed
            end
        end
    end
    if not chosen and not pending then return end
    -- The ordinary pass always serves the oldest due city. A consequential
    -- change can justify one additional scan in the responsive review.
    if chosen then reviewCity(chosen,chosenCenter,id,turn) end
    if servicePolicy and servicePolicy.reviewUrgentCity then
        servicePolicy.reviewUrgentCity(player,turn,chosen)
    end
end

local disabled = false
local restoreSites = true
local function advance()
    if disabled or not singlePlayer() then return end
    local turn = Game.GetCurrentGameTurn()
    local clock = os and os.clock
    local started = clock and clock()
    local ok, message = pcall(function()
        -- A save can resume after this turn's regular review. Rebind its
        -- active signals before the once-per-turn guard skips that player.
        if restoreSites then
            for _,player in ipairs(PlayerManager.GetAliveMajors()) do
                for _,city in player:GetCities():Members() do
                    local center=Map.GetPlot(city:GetX(),city:GetY())
                    if center:GetProperty(ownerKey)==player:GetID() and not player:IsHuman() then
                        servicePolicy.restoreSiteGates(center)
                    end
                end
            end
            restoreSites=false
        end
        for _, player in ipairs(PlayerManager.GetAliveMajors()) do reviewPlayer(player,turn) end
    end)
    if started then print('CSC_LOCAL_CUE_LUA_MICROS',turn,math.floor((clock()-started)*1000000+0.5)) end
    if not ok then
        disabled = true
        print('CSC_LOCAL_CUE_FAULT',turn,message)
        -- A partial review can leave an old terrain gate active. Withdraw
        -- existing gates before handing these cities back to database guidance.
        for _, player in ipairs(PlayerManager.GetAliveMajors()) do
            for _, city in player:GetCities():Members() do
                local center = Map.GetPlot(city:GetX(),city:GetY())
                for _, profile in ipairs(ordered) do
                    pcall(update,city,center,player:GetID(),profile,nil,turn)
                end
                if servicePolicy then pcall(servicePolicy.clear,city,center) end
                if servicePolicy and servicePolicy.clearProtection then pcall(servicePolicy.clearProtection,city,center) end
            end
        end
    end
end
GameEvents.OnGameTurnStarted.Add(advance)
if pairPolicy and pairPolicy.guardFrontier and Events and Events.CityTileOwnershipChanged then
    Events.CityTileOwnershipChanged.Add(function(pid,cid)
        if disabled or not singlePlayer() or Game:GetProperty('CSC_AI_OriginalHuman_'..pid)~=0 then return end
        local city=CityManager.GetCity(pid,cid)
        if not city then return end
        -- Make this city eligible on the next planning pass. Coalesce several
        -- acquisitions and preserve the one-city-per-player scan budget.
        local due=Game.GetCurrentGameTurn()-reviewInterval
        local reviewed=city:GetProperty(lastReview)
        if reviewed and reviewed>due then city:SetProperty(lastReview,due) end
    end)
end
if pairPolicy and Events then
    -- City-center properties can outlive the owner. Retire the previous
    -- city's clues before another owner can reuse its site.
    if Events.CityTransfered then Events.CityTransfered.Add(function(pid,cid)
        if not singlePlayer() then return end
        local city = CityManager.GetCity(pid,cid)
        if not city then return end
        local center = Map.GetPlot(city:GetX(),city:GetY())
        for _,profile in ipairs(ordered) do update(city,center,pid,profile,nil,Game.GetCurrentGameTurn()) end
        if servicePolicy then servicePolicy.clear(city,center) end
        if servicePolicy and servicePolicy.clearProtection then servicePolicy.clearProtection(city,center) end
        center:SetProperty(ownerKey,nil)
    end) end
end
if Events and Events.LoadScreenClose then Events.LoadScreenClose.Add(advance) end
-- Register on load and at turn start. The saved pass turn prevents a
-- second review when both callbacks fire on the same turn.
if not (servicePolicy and servicePolicy.deferFirstReview) then advance() end
print('CSC_LOCAL_CUE_INSTALLED',#ordered)

-- AI Lite. City and map events mark a city's existing review as due.
-- All scans and bid updates still run through reviewPlayer on a game turn.
-- The oldest due city keeps its normal scan. A second slot handles urgent
-- changes first, then an expiring request in another due city.
local function eligibleSeat(pid)
    return pid and pid>=0 and not disabled and singlePlayer()
        and Game:GetProperty('CSC_AI_OriginalHuman_'..pid)==0
        and Players[pid] and not Players[pid]:IsHuman()
end

local function wakeCity(city,reason)
    if not city then return end
    local due=Game.GetCurrentGameTurn()-reviewInterval
    local old=city:GetProperty(lastReview)
    -- Only a building change may leave the map current. A concurrent
    -- ownership, slot, queue or supplier event always wins by making the
    -- survey due. Keep Workshop's original schedule and saved keys intact.
    local buildings=workshop==0 and (reason=='mapped_building' or reason=='neighbor_building')
    if not buildings and old and old>due then city:SetProperty(lastReview,due) end
    local key='CSC_AI_LITE_URGENT_'..city:GetOwner()
    if city:GetProperty(key)==nil then
        city:SetProperty(key,Game.GetCurrentGameTurn())
        print('CSC_LITE_REVIEW_DUE',Game.GetCurrentGameTurn(),city:GetOwner(),city:GetID(),reason)
    end
end

function servicePolicy.wakeDisplacedExchange(city,pid)
    if servicePolicy.exchangeDisplaced(city,pid) then wakeCity(city,'exchange_displaced') end
end

-- An empire strategy lives for 12 turns. Mark the requesting city even
-- when another city has already requested the same item. This allows a
-- timely recheck without extending a preference after its reason vanished.
local lastDemand='CSC_AI_LITE_LAST_DEMAND'
function servicePolicy.noteDemand(city,turn)
    if city:GetProperty(lastDemand)~=turn then city:SetProperty(lastDemand,turn) end
end

function servicePolicy.reviewUrgentCity(player,turn,ordinary)
    local pid=player:GetID()
    local key='CSC_AI_LITE_URGENT_'..pid
    if ordinary and ordinary:GetProperty(key) then ordinary:SetProperty(key,nil) end
    local chosen,oldest,due,prior
    for _,city in player:GetCities():Members() do
        local since=city:GetProperty(key)
        if since and (not chosen or since<oldest or (since==oldest and city:GetID()<chosen:GetID())) then
            chosen,oldest=city,since
        elseif not chosen and ordinary and city:GetID()~=ordinary:GetID() then
            local reviewed=city:GetProperty(lastReview)
            if reviewed and turn-reviewed>=reviewInterval then
                local demand=city:GetProperty(lastDemand)
                if demand and demand>=reviewed and
                        (not due or reviewed<prior or (reviewed==prior and city:GetID()<due:GetID())) then
                    due,prior=city,reviewed
                end
            end
        end
    end
    if not chosen and due then
        chosen,oldest=due,prior
        print('CSC_LITE_DEMAND_REVIEW',turn,pid,chosen:GetID(),prior)
    end
    if chosen then
        chosen:SetProperty(key,nil)
        local center=Map.GetPlot(chosen:GetX(),chosen:GetY())
        local reviewed=chosen:GetProperty(lastReview)
        if workshop==0 and reviewed and turn-reviewed<reviewInterval
                and reviewBuildings(chosen,center,pid,turn) then return end
        reviewCity(chosen,center,pid,turn)
        print('CSC_LITE_EXTRA_REVIEW',turn,pid,chosen:GetID(),oldest)
    end
end

-- Compare the native allowance rather than assuming every third citizen
-- creates a slot. Keep the one-citizen preparation window for a full city.
-- Store the previous allowance per owner so reloads and conquests are safe.
local function populationChanged(pid,cid)
    if not eligibleSeat(pid) then return end
    local city=CityManager.GetCity(pid,cid)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if city and ui and ui.GetDistrictCapacity then
        local capacity=ui.GetDistrictCapacity(pid,cid)
        if not capacity or not capacity.allowed or not capacity.used then return end
        if workshop==0 then
            local key='CSC_AI_LITE_SLOT_LIMIT_'..pid
            local prior=city:GetProperty(key)
            if prior~=capacity.allowed then city:SetProperty(key,capacity.allowed) end
            if capacity.allowed==capacity.used then
                local rule=GameInfo.GlobalParameters.DISTRICT_POPULATION_REQUIRED_PER
                local step=rule and tonumber(rule.Value)
                if step and step>0 and capacity.population and capacity.population>0
                        and capacity.population==capacity.allowed*step then
                    wakeCity(city,'before_slot')
                end
                return
            end
            if prior==capacity.allowed then return end
        end
        if capacity.allowed>capacity.used then wakeCity(city,'population_with_open_slot') end
    end
end

-- Firaxis supplies the selected item's index or hash. The loaded gameplay
-- catalogue includes mapped replacements. Improving a buyer in another
-- city can change the producer's opportunity across the city boundary.
local relevant={}
local sourceResources={}
-- Wonders do not enter the ordinary production list. A completion beside
-- another city's Quarter still wakes its seller through buildingChanged.
for ix,b in pairs(servicePolicy.venueBuildings or {}) do
    relevant[ix]=ix
    relevant[b.Hash]=ix
end
for _,resources in pairs(validHosts) do
    for resource in pairs(resources) do sourceResources[resource]=true end
end
for _,rows in pairs(investments) do
    for _,r in ipairs(rows) do
        relevant[r.building.Index]=r.building.Index
        relevant[r.building.Hash]=r.building.Index
    end
end
-- A prerequisite can make the final buyer eligible between reviews.
-- Reuse the same bounded reviews as other building and neighbor events.
if GameInfo.CSC_AI_LiteBuyerSteps then
    for row in GameInfo.CSC_AI_LiteBuyerSteps() do
        local b=GameInfo.Buildings[row.Parent]
        if b then relevant[b.Index]=b.Index;relevant[b.Hash]=b.Index end
    end
end
local function productionChanged(pid,cid,kind,item)
    if kind==1 and relevant[item] and eligibleSeat(pid) then
        wakeCity(CityManager.GetCity(pid,cid),'mapped_building_queue')
    end
end
-- A buyer can belong to a neighboring city. Its local building valuation
-- depends on the producer and supply on this side of the border. Mark only
-- mapped hosts for review. The normal turn pass still owns all scoring, and
-- wakeCity coalesces repeated events without spending another review slot.
local buyerHosts={}
for quarter,rows in pairs(investments) do
    local hosts={}
    for _,r in ipairs(rows) do
        if r.role=='customer' and r.stage<=servicePolicy.pairedStage then hosts[r.host]=true end
    end
    if next(hosts) then buyerHosts[quarter]=hosts end
end
local function wakePartners(q,pid,includeSupply)
    local hosts=q and buyerHosts[q:GetDistrictType()]
    local supply=includeSupply and q and validHosts[q:GetDistrictType()]
    if not (hosts or supply) or q:GetOwner()~=pid then return end
    local own=Cities.GetPlotPurchaseCity(q)
    if not own then return end
    local visible={}
    for dir=0,5 do
        local plot=Map.GetAdjacentPlot(q:GetX(),q:GetY(),dir)
        if plot and plot:GetOwner()==pid then
            local kind=plot:GetDistrictType()
            local buyer=hosts and (hosts[kind] or hosts[replacements[kind]])
            -- The city that can build over a deposit may be neither the
            -- producer nor the buyer. If one copy is lost, the surviving
            -- one can suddenly need protection in a third city.
            local resource=supply and kind<0 and plot:GetResourceType()
            local material=resource and supply[resource] and visibleResource(Players[pid],resource,visible)
            if buyer or material then
                local other=Cities.GetPlotPurchaseCity(plot)
                if other and other:GetOwner()==pid and other:GetID()~=own:GetID() then
                    wakeCity(other,material and 'supplier_custody' or 'neighbor_producer')
                end
            end
        end
    end
end

-- A customer can arrive before its Quarter, including across a city
-- boundary. Wake the owners of the adjacent possible seller plots. This
-- event only schedules work. The bounded turn pass resolves actual supply,
-- district access and demand. Replayed load events share the saved ID.
local function wakeCustomerNeighbors(city,plot,pid)
    local seen={[city:GetID()]=true}
    wakeCity(city,'customer_founded')
    for direction=0,5 do
        local site=Map.GetAdjacentPlot(plot:GetX(),plot:GetY(),direction)
        if site and site:GetOwner()==pid and (site:GetDistrictType()<0 or profiles[site:GetDistrictType()]) then
            local other=Cities.GetPlotPurchaseCity(site)
            if other and other:GetOwner()==pid and not seen[other:GetID()] then
                seen[other:GetID()]=true
                wakeCity(other,'neighbor_customer')
            end
        end
    end
end

-- A foundation fixes the position even before Production starts. Drop
-- its Quarter cue immediately. Reassess the remaining Quarter types and
-- neighboring buyers and suppliers on the next budgeted turn pass. The
-- saved district identity coalesces map replays on loading a save.
local function districtAdded(pid,did,cid,x,y,kind)
    if not eligibleSeat(pid) then return end
    local plot=Map.GetPlot(x,y)
    if not plot or plot:GetOwner()~=pid then return end
    local actual=plot:GetDistrictType()
    local profile=profiles[actual]
    local city=CityManager.GetCity(pid,cid)
    if not city then return end
    local mapped=false
    if not profile then
        for _,list in pairs(buyerHosts) do
            if list[actual] or list[replacements[actual]] then mapped=true;break end
        end
        if not mapped and city:GetProperty('CSC_AI_LITE_EXCHANGE_target')~=plot:GetIndex()
                and city:GetProperty('CSC_AI_LITE_EXCHANGE_source')~=plot:GetIndex() then return end
    end
    local key='CSC_AI_LITE_FOUNDATION_'..pid
    if did~=nil and plot:GetProperty(key)==did then return end
    if did~=nil then plot:SetProperty(key,did) end
    if not profile then
        if mapped then wakeCustomerNeighbors(city,plot,pid)
        else wakeCity(city,'exchange_displaced') end
        return
    end
    update(city,Map.GetPlot(city:GetX(),city:GetY()),pid,profile,nil,Game.GetCurrentGameTurn())
    wakeCity(city,'quarter_founded')
    wakePartners(plot,pid,true)
end

local function buildingChanged(x,y,item,pid,cid)
    local ix=relevant[item]
    if not ix or not eligibleSeat(pid) then return end
    local city=CityManager.GetCity(pid,cid)
    if not city then return end
    local buildings=city:GetBuildings()
    local state=buildings:HasBuilding(ix) and not buildings:IsPillaged(ix) and 1 or 0
    local key='CSC_AI_LITE_BUILDING_STATE_'..ix
    if city:GetProperty(key)==state then return end
    city:SetProperty(key,state)
    wakeCity(city,'mapped_building')
    wakePartners(Map.GetPlot(x,y),pid,false)
    for dir=0,5 do
        local q=Map.GetAdjacentPlot(x,y,dir)
        if q and q:GetOwner()==pid and profiles[q:GetDistrictType()] then
            wakeCity(Cities.GetPlotPurchaseCity(q),'neighbor_building')
        end
    end
end

-- ImprovementChanged can also mean a citizen began working the plot.
-- Wake the Quarter city only when the actual mapped supplier changes
-- between working and down. Track the last observed state on its plot so
-- repeated notifications and a save/reload do not cause extra reviews.
local function supplierChanged(x,y,removed)
    local p=Map.GetPlot(x,y)
    if not p then return end
    local current=p:GetResourceType()
    -- The removal event supplies the former resource after a harvest.
    -- An improvement event then sees an empty plot. A visibility refresh
    -- can report removal while the deposit is still physically present.
    if removed~=nil and current==removed then return end
    local resource=removed or current
    if not sourceResources[resource] then return end
    local pid=p:GetOwner()
    if not eligibleSeat(pid) or not visibleResource(Players[pid],resource,{}) then return end
    for dir=0,5 do
        local q=Map.GetAdjacentPlot(x,y,dir)
        local ix=q and q:GetDistrictType()
        local hosts=validHosts[ix] and validHosts[ix][resource]
        if hosts and q:GetOwner()==pid then
            -- Distinguish a lost deposit from a surviving, unimproved one:
            -- the latter can still support a legal Builder job.
            local state=0
            if removed~=nil then
                state=-1
            elseif hosts[p:GetImprovementType()] and not p:IsImprovementPillaged() then
                state=1
            end
            local key='CSC_AI_LITE_SUPPLIER_STATE_'..q:GetIndex()
            if p:GetProperty(key)~=state then
                p:SetProperty(key,state)
                wakeCity(Cities.GetPlotPurchaseCity(q),removed~=nil and 'supplier_removed' or 'supplier_state')
                wakePartners(q,pid,true)
            end
        end
    end
end
local function improvementChanged(x,y) supplierChanged(x,y,nil) end
if Events.DistrictAddedToMap then Events.DistrictAddedToMap.Add(districtAdded) end
if Events.CityPopulationChanged then Events.CityPopulationChanged.Add(populationChanged) end
if Events.CityProductionChanged then Events.CityProductionChanged.Add(productionChanged) end
if Events.BuildingAddedToMap then Events.BuildingAddedToMap.Add(buildingChanged) end
if Events.BuildingChanged then Events.BuildingChanged.Add(buildingChanged) end
if Events.ImprovementAddedToMap then Events.ImprovementAddedToMap.Add(improvementChanged) end
if Events.ImprovementChanged then Events.ImprovementChanged.Add(improvementChanged) end
if Events.ImprovementRemovedFromMap then Events.ImprovementRemovedFromMap.Add(improvementChanged) end
if Events.ResourceRemovedFromMap then
    Events.ResourceRemovedFromMap.Add(function(x,y,resource)
        if resource~=nil then supplierChanged(x,y,resource) end
    end)
end
if GameEvents and GameEvents.OnImprovementPillaged then
    GameEvents.OnImprovementPillaged.Add(function(index)
        local plot=Map.GetPlotByIndex(index)
        if plot then improvementChanged(plot:GetX(),plot:GetY()) end
    end)
end
-- Service research. At the native strategy check, value a technology
-- or civic only if learning it would switch on a real exchange now.
-- The SQL reader supplies both ends and the material tests independently
-- of the effect's shape (growth, tourism, healing, etc.).
if workshop==0 and GameInfo.CSC_AI_ServiceResearch then
    local topics,byQuarter,alternatives,cache={},{},{},{}
    for row in GameInfo.BuildingReplaces() do
        local parent=row.ReplacesBuildingType
        alternatives[parent]=alternatives[parent] or {}
        table.insert(alternatives[parent],GameInfo.Buildings[row.CivUniqueBuildingType])
    end

    -- A naval production Service loses its strategic value once its last
    -- supported unit era has passed. Derive that cutoff from its effects.
    local lastEra={}
    for name,service in pairs(CSC_AI_EconomyFacts.ServiceCatalogue().byService) do
        for _,effect in ipairs(service.effects) do
            local era=effect.kind=='NAVAL_PRODUCTION_PERCENT' and effect.era and GameInfo.Eras[effect.era]
            if era then lastEra[name]=math.max(lastEra[name] or 0,era.Index) end
        end
    end
    for row in GameInfo.CSC_AI_ServiceResearch() do
        local producer,customer=GameInfo.Buildings[row.Producer],GameInfo.Buildings[row.Customer]
        local district=producer and producer.PrereqDistrict and GameInfo.Districts[producer.PrereqDistrict]
        local civic=GameInfo.Civics[row.Topic]
        local def=civic or GameInfo.Technologies[row.Topic]
        if def and district and profiles[district.Index] and customer then
            topics[row.Topic]={civic=civic~=nil,index=def.Index}
            local links=byQuarter[district.Index] or {}
            byQuarter[district.Index]=links
            links[#links+1]={producer=producer,customer=customer,service=row.Service,topic=row.Topic,
                base=tonumber(row.BaseCount),spec=tonumber(row.SpecCount),lastEra=lastEra[row.Service]}
        end
    end

    local function present(stock,plot,item)
        return stock:HasBuilding(item.Index) and not stock:IsPillaged(item.Index)
            and stock:GetBuildingLocation(item.Index)==plot:GetIndex()
    end
    local function working(city,plot,item)
        local stock=city:GetBuildings()
        if present(stock,plot,item) then return true end
        for _,unique in ipairs(alternatives[item.BuildingType] or {}) do
            if present(stock,plot,unique) then return true end
        end
        return false
    end
    local function recipient(p,pid,item)
        if not p or p:GetOwner()~=pid then return false end
        if item.IsWonder==true or item.IsWonder==1 then
            return p:GetWonderType()==item.Index and p:IsWonderComplete()
        end
        -- Adjacent districts can belong to a different city. Test the
        -- building's location in that city's stock, including replacements.
        local ix=p:GetDistrictType()
        local city=ix>=0 and Cities.GetPlotPurchaseCity(p)
        local d=city and city:GetOwner()==pid and city:GetDistricts():GetDistrict(ix)
        return d and d:IsComplete() and not d:IsPillaged() and working(city,p,item)
    end

    -- This is a strategy weight, not a Builder order. The extra four
    -- private points apply to the player's matching jobs until the next
    -- strategy review. In Buhen the Farm won on T201, was repaired on
    -- T203, then disappeared T209. Also recognize an empty, still legal
    -- supply plot. Never ask for a different use of an occupied tile.
    local recovery={}
    local recoverySignals,requests={},{}
    if GameInfo.CSC_AI_RecoverJobs then
        for row in GameInfo.CSC_AI_RecoverJobs() do
            local host,job=GameInfo.Districts[row.Host],GameInfo.Improvements[row.Job]
            if host and job then
                recovery[host.Index]=recovery[host.Index] or {}
                recovery[host.Index][job.Index]=row.Strategy
                -- Several mapped Quarters may request the same job. The
                -- strategy owns one callback even when its sites differ.
                if not recoverySignals[row.Strategy] then
                    requests[#requests+1]=row.Strategy
                    recoverySignals[row.Strategy]=row.Signal or row.Strategy
                end
            end
        end
        table.sort(requests)
    end
    -- Multiple +125 preferences on one yield would stack. Give exchanges
    -- with both buildings first choice of the shared signal. Break ties
    -- in stable strategy order, independent of the order cities were read.
    -- The engine still controls readoption after a stop (and cooldown).
    local function limitSignals(state,preparing)
        local used
        for _,strategy in ipairs(requests) do
            if state[strategy] then
                local signal=recoverySignals[strategy]
                if used and used[signal] then
                    state[strategy]=nil
                else
                    used=used or {}
                    used[signal]=true
                end
            end
        end
        if preparing then
            used=used or {}
            for _,strategy in ipairs(requests) do
                local signal=recoverySignals[strategy]
                if preparing[strategy] and not used[signal] then
                    state[strategy]=1
                    used[signal]=true
                end
            end
        end
    end
    local function restoreInput(q,pid,ix,link,ring,state,snapshot,pendingCity)
        local class
        if ring.baseWorking+1==link.base and ring.specWorking>=link.spec then class='base'
        elseif ring.specWorking+1==link.spec and ring.baseWorking>=link.base then class='spec'
        else return end
        if ring[class]==0 then return end
        for dir=0,5 do
            if recipient(Map.GetAdjacentPlot(q:GetX(),q:GetY(),dir),pid,link.customer) then
                -- Only check job legality beside a working buyer. Reuse
                -- the job-aware ring across all recipients of this Quarter.
                local job=inspectRing(q,profiles[ix],pid,snapshot,true)[class..'Recovery']
                local strategy=job and recovery[ix][job.job]
                if strategy and not state[strategy] then
                    -- In Sarpsborg the Plantation reservation moved from
                    -- T117 to T107 when the Mill could enter production.
                    -- Query the seller's real queue only for a legal job.
                    -- If unavailable, keep ordinary recovery independent.
                    if pendingCity then
                        if snapshot.preparing and snapshot.preparing[strategy] then return end
                        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
                        if not (ui and ui.CanProduceItem and link.producer.Hash
                                and canCityProduce(ui,snapshot,pid,pendingCity:GetID(),link.producer.Hash)) then return end
                        snapshot.preparing=snapshot.preparing or {}
                        snapshot.preparing[strategy]=1
                    else
                        state[strategy]=1
                    end
                    if traceLite then
                        print(pendingCity and 'CSC_PREPARE_INPUT' or 'CSC_RECOVERY_READY',Game.GetCurrentGameTurn(),pid,q:GetIndex(),
                            job.plot,strategy,link.service,job.repair and 'repair' or 'build')
                    end
                end
                return
            end
        end
    end

    local function countLinks(city,pid,ix,d,links,state,snapshot)
        local q=Map.GetPlot(d:GetX(),d:GetY())
        local ring
        for _,link in ipairs(links) do
            local count=state[link.topic]
            -- A known topic has no research count. Prepare one missing
            -- Base only for an unlocked, Base-only exchange. A pillaged
            -- producer still exists and follows the ordinary repair path.
            -- Never count a possible future sale towards research.
            if ((count and count<2) or (not count and recovery[ix]))
                    and (not link.lastEra or Players[pid]:GetEra()<=link.lastEra) then
                local seller=working(city,q,link.producer)
                local prepare=not seller and not count and link.base==1 and link.spec==0
                    and not city:GetBuildings():HasBuilding(link.producer.Index)
                if seller or prepare then ring=ring or inspectRing(q,profiles[ix],pid,snapshot,false) end
                if prepare then
                    restoreInput(q,pid,ix,link,ring,state,snapshot,city)
                elseif seller and not count then
                    restoreInput(q,pid,ix,link,ring,state,snapshot)
                elseif seller and ring.baseWorking>=link.base and ring.specWorking>=link.spec then
                    for direction=0,5 do
                        local p=Map.GetAdjacentPlot(q:GetX(),q:GetY(),direction)
                        if recipient(p,pid,link.customer) then
                            -- Count separate theaters even when they share a
                            -- seller. Multiple effects on one link count once.
                            local key=link.service..':'..q:GetIndex()..':'..p:GetIndex()
                            if not snapshot.seen[key] then
                                snapshot.seen[key]=true
                                count=count+1
                                state[link.topic]=count
                                if count==2 then break end
                            end
                        end
                    end
                end
            end
        end
    end
    local function readiness(pid,turn)
        local player=Players[pid]
        local state={}
        local culture,science=player:GetCulture(),player:GetTechs()
        for topic,def in pairs(topics) do
            local owned
            if def.civic then owned=culture:HasCivic(def.index)
            else owned=science:HasTech(def.index) end
            if not owned then state[topic]=0 end
        end
        if next(state) or next(recovery) then
            local snapshot={visibleResources={},seen={},recovery=true}
            for _,city in player:GetCities():Members() do
                local districts=city:GetDistricts()
                for ix,links in pairs(byQuarter) do
                    local d=districts:GetDistrict(ix)
                    if d and d:IsComplete() and not d:IsPillaged() then
                        countLinks(city,pid,ix,d,links,state,snapshot)
                    end
                end
            end
            limitSignals(state,snapshot.preparing)
        end
        if traceLite then
            for topic,count in pairs(state) do
                if topics[topic] and count>0 then print('CSC_LITE_UNLOCK_READY',turn,pid,topic,count) end
            end
        end
        return state
    end

    local function register(topic,event)
        GameEvents[event].Add(function(pid,threshold)
            -- The two tiers and their release tests share one snapshot per
            -- AI turn. A reload rebuilds it. No persistent plan, queue edits
            -- or dependence on which strategy the engine asks about first.
            local inverse=threshold>100
            local minimum=inverse and threshold-100 or threshold
            local active=false
            if eligibleSeat(pid) and Players[pid]:IsAlive() and Players[pid]:IsMajor() then
                local turn=Game.GetCurrentGameTurn()
                local entry=cache[pid]
                if not entry or entry.turn~=turn then
                    local ok,state=pcall(readiness,pid,turn)
                    if not ok then logLite('CSC_LITE_UNLOCK_FAULT',turn,pid,state) end
                    entry={turn=turn,counts=ok and state or {}}
                    cache[pid]=entry
                end
                active=(entry.counts[topic] or 0)>=minimum
            end
            if inverse then return not active end
            return active
        end)
    end
    for topic in pairs(topics) do register(topic,'CSC_LiteResearch_'..topic) end
    for _,strategy in ipairs(requests) do register(strategy,strategy) end
end

-- On load, process any saved urgent cities only after installing the same
-- dispatcher that handles the following turns. The pass stamp deduplicates
-- the subsequent LoadScreenClose callback.
advance()
print('CSC_LITE_RESPONSIVE_REVIEWS_READY')

end
