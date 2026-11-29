do
local reliefWeight=6
-- Shared by the controlled preview and the lightweight candidate. The map
-- supplies the candidate sites and CSC's loaded gameplay tags identify Base.
local pairPolicy -- Optional signed-cue adapter installed only in the paired experiment.
local servicePolicy -- Optional downstream investment and customer experiment.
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

-- Candidate records belong to one synchronous review of one city's sites.
-- Quarter, customer and protection passes can ask about the same footprint.
-- Neither district legality nor production eligibility needs a second native
-- read during that review. Discard both caches before the next city or turn.
local function canSiteHost(site,district,pid,cid)
    site.legal=site.legal or {}
    if site.legal[district]==nil then
        site.legal[district]=site.plot:CanHaveDistrict(district,pid,cid) or false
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

local function geometry(site, player, cache)
    local g = {count={}, materials={}, districts={}, clearCoast=false, known=true, unknown=0, neighbors=0}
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
                if district>=0 then g.clues.ANY_DISTRICT=(g.clues.ANY_DISTRICT or 0)+1 end
            end
            if owner == player and district >= 0 then
                g.districts[#g.districts+1] = district
            elseif owner == player and visibleResource(actor,resource,cache) then
                g.materials[#g.materials+1] = {id=resource,terrain=key,plot=near}
            end
            if key == 'TERRAIN_COAST' and district < 0 and (owner == player or owner < 0)
                    and near:GetFeatureType() < 0 and not visibleResource(actor,resource,cache) then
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
            if servicePolicy then
                item.partnerValue=servicePolicy.partnerValue(candidate,profile,g,player,city,snapshot)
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
                    plots.frontierAll[#plots.frontierAll+1]={geometry=g,supplied=supplied}
                end
            end
        end
    end
    return plots
end

local terrainKeys = {}
for terrain in GameInfo.Terrains() do
    if not flag(terrain.Water) and not flag(terrain.Impassable) then
        terrainKeys[#terrainKeys+1] = terrain.TerrainType
    end
end
table.sort(terrainKeys)

-- City-specific no-CE experiment. Legal owned footprints and visible Base
-- come from the shared geometry reader. Pick the smallest signed terrain
-- pattern that puts the target layout ahead of every material-free site.
-- Stock district and production comparisons still decide whether to build.
pairPolicy = {}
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

function pairPolicy.choose(sites, city, player, profile, turn)
    local ranks, keys, seen = {}, {}, {}
    local highest, bad = 0, 0
    for i,site in ipairs(sites) do
        ranks[i] = rank(site,landscape[profile.district.Index] or {})
        highest = math.max(highest,ranks[i])
        if ranks[i]==0 then bad=bad+1 end
        for terrain in pairs(site.count) do
            if not seen[terrain] then seen[terrain]=true; keys[#keys+1]=terrain end
        end
    end
    if highest==0 or bad==0 then
        print('CSC_PAIR_REVIEW',turn,player,city:GetID(),profile.district.DistrictType,#sites,bad,-1,-1,0)
        return
    end
    table.sort(keys)
    local terms={}
    for _,terrain in ipairs(keys) do
        local values,low,high={},6,0
        for i,site in ipairs(sites) do
            local count=site.count[terrain] or 0
            values[i]=count
            low,high=math.min(low,count),math.max(high,count)
        end
        -- Constant columns change the district bid everywhere in the city
        -- without helping the AI to distinguish sites. Leave them dormant.
        if low<high then
            for _,sign in ipairs({1,-1}) do
                terms[#terms+1]={terrain=terrain,sign=sign,values=values,
                    rule='CSC_AI_PAIR_'..profile.district.DistrictType..'__'..
                         (sign==1 and 'P_' or 'N_')..terrain}
            end
        end
    end
    local best
    local function consider(a,b)
        local goodScore,badScore,otherScore=-100,-100,-100
        local target,rival
        for i,site in ipairs(sites) do
            local v=a.sign*a.values[i]
            if b then v=v+b.sign*b.values[i] end
            if ranks[i]==0 and v>badScore then badScore,rival=v,site end
            if ranks[i]~=highest then otherScore=math.max(otherScore,v)
            elseif v>goodScore then goodScore,target=v,site end
        end
        local margin=goodScore-badScore
        if goodScore<otherScore or margin<=0 then return end
        -- Prefer a larger separation, then the lower boost to unsuitable
        -- sites. Stable terrain and plot order settle exact ties.
        if not best or margin>best.margin or (margin==best.margin and badScore<best.badScore) then
            best={a=a.rule,b=b and b.rule,margin=margin,badScore=badScore,goodScore=goodScore,
                  target=target.plot:GetIndex(),rival=rival.plot:GetIndex()}
        end
    end
    for _,a in ipairs(terms) do consider(a) end
    if not best then
        for i,a in ipairs(terms) do
            for j=i+1,#terms do
                if terms[j].terrain~=a.terrain then consider(a,terms[j]) end
            end
        end
    end
    print('CSC_PAIR_REVIEW',turn,player,city:GetID(),profile.district.DistrictType,#sites,bad,
          best and best.target or -1,best and best.rival or -1,best and best.margin or 0)
    return best
end

function pairPolicy.update(city,center,player,profile,cue,turn,ownerKey)
    local key='CSC_AI_PAIR_ACTIVE_'..profile.district.DistrictType
    local wanted={cue and cue.a,cue and cue.b,cue and cue.c}
    local old={center:GetProperty(key..1),center:GetProperty(key..2),center:GetProperty(key..3)}
    if old[1]==wanted[1] and old[2]==wanted[2] and old[3]==wanted[3] then return end
    -- Also clear a third saved switch when resuming in the simpler policy.
    -- Retain rules moving between slots so the same city keeps one attachment.
    local slots=(wanted[3] or old[3]) and 3 or 2
    for slot=1,slots do
        local id=old[slot]
        if id and id~=wanted[1] and id~=wanted[2] and id~=wanted[3] then center:SetProperty(id,0) end
    end
    for slot=1,slots do
        local id=wanted[slot]
        if id then
            if city:GetProperty(id..'_BOUND')~=1 then
                city:AttachModifierByID(id)
                city:SetProperty(id..'_BOUND',1)
            end
            center:SetProperty(id,1)
            center:SetProperty(ownerKey,player)
        end
        center:SetProperty(key..slot,id)
    end
    print('CSC_PAIR_SWITCH',turn,player,city:GetID(),profile.district.DistrictType,
          old[1] or '-',old[2] or '-',wanted[1] or '-',wanted[2] or '-')
    if old[3]~=wanted[3] then
        print('CSC_PAIR_THIRD_SWITCH',turn,player,city:GetID(),profile.district.DistrictType,
              old[3] or '-',center:GetProperty(key..3) or '-')
    end
end

-- Stock-only trial. Each missing Quarter costs one private placement unit
-- per neighboring terrain hex. An owned Base can earn that back when a
-- terrain cue distinguishes its site from all currently legal weak sites.
-- Firaxis consumes these private yields in its ordinary district comparison.
local signedUpdate = pairPolicy.update
function pairPolicy.choose(sites, city, player, profile, turn)
    local cue = {floor=not sites.incomplete}
    local good = 0
    for _, site in ipairs(sites) do
        if site.baseCount > 0 then good = good + 1 end
    end
    local frontier=sites.frontierWeak or {}
    local vetoes=0
    if reliefWeight > 0 and good > 0 then
        if good == #sites and #frontier==0 then
            cue.floor = false
        else
            local bestRank, bestDelta = -1, -1
            for _, key in ipairs(terrainKeys) do
                local safe, target, targetRank, delta = true, nil, -1, -1
                for _, site in ipairs(sites) do
                    local neighbors = 0
                    for _, n in pairs(site.count) do neighbors = neighbors + n end
                    local change = reliefWeight * (site.count[key] or 0) - neighbors
                    if site.baseCount == 0 and change >= 0 then safe = false; break end
                    local value = rank(site, landscape[profile.district.Index] or {})
                    if value > 0 and change >= 0 and
                            (value > targetRank or (value == targetRank and change > delta)) then
                        target, targetRank, delta = site.plot:GetIndex(), value, change
                    end
                end
                if safe and target then
                    for _, rival in ipairs(frontier) do
                        -- A hidden neighbor could also match the rewarded
                        -- terrain. Use its worst possible contribution without
                        -- reading through fog. The floor counts actual hexes.
                        local matches=(rival.count[key] or 0)+rival.unknown
                        if reliefWeight*matches>=rival.neighbors then
                            safe=false
                            vetoes=vetoes+1
                            break
                        end
                    end
                end
                -- Stable terrain/plot order breaks exact ties. Limit the
                -- award to one terrain signal even when several distinguish it.
                if safe and target and (targetRank > bestRank or
                        (targetRank == bestRank and delta > bestDelta)) then
                    bestRank, bestDelta = targetRank, delta
                    cue.a = 'CSC_AI_PAIR_'..profile.district.DistrictType..'__R_'..key
                    cue.target = target
                end
            end
            -- With a known supplied footprint, an ambiguous terrain cue can
            -- leave every site penalised, including the one the city should
            -- consider. Let Civ compare these sites at their ordinary values.
            -- A safe cue still needs the floor under its competing footprints.
            if not cue.target and pairPolicy.splitRelief then
                cue=pairPolicy.splitRelief(sites,profile) or cue
                if cue.target then
                    -- CityBuild.csv identifies a submission by city name;
                    -- the foundation observer identifies it by player/city
                    -- ID and plot. Store both identities on the new signal.
                    print('CSC_SPLIT_SIGNAL',turn,player,city:GetID(),city:GetName(),
                          profile.district.DistrictType,cue.target,cue.a,cue.b,cue.delta,cue.c or '-')
                end
            end
            if pairPolicy.releaseAmbiguousFloor and not cue.target then
                cue.floor=false
            end
        end
    end
    print('CSC_FLOOR_REVIEW',turn,player,city:GetID(),profile.district.DistrictType,
          #sites,good,cue.floor,cue.target or -1,cue.a or '-')
    if sites.frontierWeak then
        print('CSC_FRONTIER_REVIEW',turn,player,city:GetID(),profile.district.DistrictType,#frontier,vetoes,cue.target or -1)
    end
    return cue
end

function pairPolicy.update(city,center,player,profile,cue,turn,ownerKey)
    local gate = 'CSC_AI_NO_BASE_'..profile.district.DistrictType
    local wanted = cue and cue.floor or false
    if wanted and city:GetProperty(gate..'_BOUND') ~= 1 then
        for row in GameInfo.Terrains() do city:AttachModifierByID(gate..'__'..row.TerrainType) end
        city:SetProperty(gate..'_BOUND',1)
    end
    if wanted then center:SetProperty(ownerKey,player) end
    if (center:GetProperty(gate)==1) ~= wanted then center:SetProperty(gate,wanted and 1 or 0) end
    signedUpdate(city,center,player,profile,cue,turn,ownerKey)
end

pairPolicy.guardFrontier=true
pairPolicy.releaseAmbiguousFloor=true
-- Stock-only city guidance: map a supplied footprint to native adjacency
-- effects that distinguish it from competing plots. Lua chooses the flags.
-- Civ reads their private yield at its next district comparison.
pairPolicy.vocabulary=true
local function family(key)
    return key:match('^[^_]+')
end

local function patternQuality(gain,flags,unique)
    return (unique and 10000 or 0)+100*math.min(12,gain)-4*flags-gain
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
                            benefits[k]=(benefits[k] or 0)+math.min(6*n,excess)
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
        for i,s in ipairs(rows) do scores[i]=scores[i]-6*(s.g.clues[choice] or 0) end
    end
end

local function findCue(sites,profile)
    local rows,targets,seen,keys={},{},{},{}
    local function row(g,supplied)
        rows[#rows+1]={g=g,supplied=supplied}
        for k in pairs(g.clues) do seen[k]=true end
    end
    for _,s in ipairs(sites) do
        row(s.geometry,s.baseCount>0)
        if s.baseCount>0 then
            targets[#targets+1]={index=#rows,value=rank(s,landscape[profile.district.Index] or {})}
        end
    end
    for _,s in ipairs(sites.frontierAll or {}) do row(s.geometry,s.supplied) end
    if #targets==0 then return {floor=true},0 end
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
        for _,k in ipairs(keys) do if g.clues[k] then candidates[#candidates+1]=k end end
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

function pairPolicy.choose(sites,city,player,profile,turn)
    local cue,good
    if sites.incomplete then
        -- Withdrawal also closes any previously active target or citywide
        -- floor. The normal bounded review will try again after exploration.
        print('CSC_VOCAB_FOG_DEFERRED',turn,player,city:GetID(),profile.district.DistrictType)
        cue,good={floor=false},0
    else
        cue,good=findCue(sites,profile)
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
    for _,terrain in ipairs(allTerrains) do
        result[#result+1]=(terrainSigns[terrain] or 'F_')..terrain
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
    if cue and cue.target then
        center:SetProperty(key..'_TARGET',cue.target)
        center:SetProperty(key..'_RIVAL',cue.rival)
        center:SetProperty(key..'_REVIEW',turn)
    elseif #current>0 then
        center:SetProperty(key..'_TARGET',nil)
        center:SetProperty(key..'_RIVAL',nil)
        center:SetProperty(key..'_REVIEW',nil)
    end
    if #current==#nextRules and table.concat(current,',')==table.concat(nextRules,',') then return end
    local keep={}
    for _,rule in ipairs(nextRules) do keep[rule]=true end
    for _,rule in ipairs(current) do
        if not keep[rule] then center:SetProperty(key..'__'..rule,0) end
    end
    for _,rule in ipairs(nextRules) do
        local id=key..'__'..rule
        if city:GetProperty(id..'_BOUND')~=1 then
            city:AttachModifierByID(id)
            city:SetProperty(id..'_BOUND',1)
        end
        center:SetProperty(id,1)
        center:SetProperty(ownerKey,player)
    end
    slot[key]=nextRules
    center:SetProperty(key..'_ACTIVE',#nextRules>0 and 1 or nil)
end

-- Experimental stock-only decision adapters. A normal city review supplies
-- owned deposits, planned Quarter footprints and actual buildings. Native
-- strategy callbacks read short-lived demand and city modifiers add at most
-- one private adjacency unit to an identified customer footprint.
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
    local previous=player:GetProperty(key) or -1
    if previous<turn then
        print('CSC_LIGHT_INVESTMENT',turn,player:GetID(),city:GetID(),item)
    end
    if previous~=turn+11 then player:SetProperty(key,turn+11) end
end
function servicePolicy.partnerValue(candidate,profile,g,pid,city,snapshot)
    local mapped=partners[profile.district.Index] or {}
    local credit=0
    for _,d in ipairs(g.districts) do
        if mapped[d] and not profile.customers[d] then credit=4;break end
    end
    -- The older geographic screen includes unowned water and inland lakes.
    -- Distinguish a legal, owned Harbor footprint from longer-term potential.
    -- Keep existing customers worth more than either coastal possibility.
    if profile.coastal and g.clearCoast then
        for i=0,5 do
            local water=Map.GetAdjacentPlot(candidate.plot:GetX(),candidate.plot:GetY(),i)
            if water and water:GetOwner()==pid and water:IsWater() and water:GetDistrictType()<0
                and water:GetFeatureType()<0 and not visibleResource(Players[pid],water:GetResourceType(),snapshot.visibleResources) then
                local owner=Cities.GetPlotPurchaseCity(water)
                if owner and owner:GetID()==city:GetID() then
                    for ix in pairs(profile.customers) do
                        if flag(GameInfo.Districts[ix].Coast) and water:CanHaveDistrict(ix,pid,city:GetID()) then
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
    local ring={base=0,spec=0,baseWorking=0,specWorking=0,baseJob=false,specJob=false,hosts={},open={}}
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
                if needsJobs and not working and not actionable and imp<0 then
                    for ix in pairs(allowed) do
                        local def=GameInfo.Improvements[ix]
                        local tech=def.PrereqTech and GameInfo.Technologies[def.PrereqTech]
                        local civic=def.PrereqCivic and GameInfo.Civics[def.PrereqCivic]
                        if (not tech or Players[pid]:GetTechs():HasTech(tech.Index))
                            and (not civic or Players[pid]:GetCulture():HasCivic(civic.Index))
                            and ImprovementBuilder.CanHaveImprovement(p,ix,pid) then actionable=true;break end
                    end
                end
                for _,class in ipairs({'base','spec'}) do
                    local catalogue=class=='base' and profile.resources or profile.specialty
                    if catalogue[resource] then
                        ring[class]=ring[class]+1
                        ring[class..'Plot']=p
                        ring[class..'Job']=ring[class..'Job'] or actionable
                        if working then ring[class..'Working']=ring[class..'Working']+1 end
                    end
                end
            elseif p:GetDistrictType()<0 and not visible and (owner<0 or owner==pid) then
                ring.open[p:GetIndex()]=true
            end
        end
    end
    return ring
end
local replacements={}
for r in GameInfo.DistrictReplaces() do
    local d,parent=GameInfo.Districts[r.CivUniqueDistrictType],GameInfo.Districts[r.ReplacesDistrictType]
    if d and parent then replacements[d.Index]=parent.Index end
end
local function buildingOpportunities(city,player,turn,ix,ring,site,snapshot)
    local buildings=city:GetBuildings()
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.CanProduceItem then return end
    -- CanProduce exists on the gameplay queue but throws "Not Implemented".
    -- Read it through the same stock UI bridge as CSC's advanced planner.
    local available={}
    local workerNeed=false
    local readyStage={}
    -- Alternative Mills share a stage; one functioning or available Mill
    -- enables the partner request. Check all producers before all customers.
    for _,r in ipairs(investments[ix] or {}) do
        if r.role=='producer' then
            available[r.building.Index]=canCityProduce(ui,snapshot,player:GetID(),city:GetID(),r.building.Hash)
            if buildings:HasBuilding(r.building.Index) or available[r.building.Index] then readyStage[r.stage]=true end
        end
    end
    for _,r in ipairs(investments[ix] or {}) do
        local supplied=ring.base>0 and (r.stage<4 or ring.spec>0)
        local working=ring.baseWorking>0 and (r.stage<4 or ring.specWorking>0)
        if supplied then
            if r.role=='producer' then
                local exists=buildings:HasBuilding(r.building.Index)
                local canBuild=available[r.building.Index]
                if (exists or canBuild) and ((ring.baseWorking==0 and ring.baseJob)
                    or (r.stage==4 and ring.specWorking==0 and ring.specJob)) then workerNeed=true end
                if canBuild and working then request(player,city,turn,r.building.BuildingType) end
            elseif working and readyStage[r.stage] then
                for _,plot in ipairs(ring.hosts) do
                    local host=plot:GetDistrictType()
                    if host==r.host or replacements[host]==r.host then
                        local buyer=Cities.GetPlotPurchaseCity(plot)
                        if buyer and canCityProduce(ui,snapshot,player:GetID(),buyer:GetID(),r.building.Hash) then
                            request(player,buyer,turn,r.building.BuildingType)
                        end
                    end
                end
            end
        end
    end
    if workerNeed and not hasLocalWorker(player,site) then request(player,city,turn,builder) end
end

-- Keep one active customer switch per reviewed city. Reconstruct its identity
-- from the native modifier's stable hash after a save/load or transfer.
local ids={}
for mod in GameInfo.Modifiers() do
    if mod.ModifierId:sub(1,21)=='CSC_AI_CUSTOMER_HINT_' then ids[DB.MakeHash(mod.ModifierId)]=mod.ModifierId end
end
local key='CSC_AI_LIGHT_CUSTOMER_HASH'
local function clearCustomer(city,center)
    local id=ids[center:GetProperty(key)]
    if id then center:SetProperty(id,0) end
    center:SetProperty(key,nil)
end
-- Transfers and policy shutdown clear every adapter. Switching a customer
-- site during an ordinary review touches only that site's adjacency, so a
-- still-valid producer adjustment stays active throughout the native update.
servicePolicy.clear=clearCustomer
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
                    if priority and n==1 then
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
function servicePolicy.review(city,center,pid,turn,snapshot,plans)
    local desired={}
    local reserved={}
    for _,plot in pairs(plans) do reserved[plot]=true end
    for ix,profile in pairs(profiles) do
        local d=city:GetDistricts():GetDistrict(profile.district.Index)
        local site=d and Map.GetPlot(d:GetX(),d:GetY()) or (plans[ix] and Map.GetPlotByIndex(plans[ix]))
        if site then
            local ring=inspectRing(site,profile,pid,snapshot,d~=nil)
            if d then buildingOpportunities(city,Players[pid],turn,ix,ring,site,snapshot) end
            if servicePolicy.advanceChain then
                servicePolicy.advanceChain(city,Players[pid],turn,profile,ring,d,snapshot)
            end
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
        if next(sites) and ui and ui.CanProduceItem and canCityProduce(ui,snapshot,pid,city:GetID(),host.Hash) then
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
    if center:GetProperty(key)~=hash then
        clearCustomer(city,center)
        if id then
            if not city:GetProperty(id..'_BOUND') then city:AttachModifierByID(id);city:SetProperty(id..'_BOUND',1) end
            center:SetProperty(id,1);center:SetProperty(key,hash)
            center:SetProperty('CSC_AI_LOCAL_CUE_OWNER',pid)
        end
    end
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
    local buildings=city:GetBuildings()
    for ix,stage in pairs(sources) do
        if stage<4 or ring.specWorking>0 then
            local operating=buildings:HasBuilding(ix) and not buildings:IsPillaged(ix)
                and buildings:GetBuildingLocation(ix)==plot:GetIndex()
            if operating or queued==ix then return true end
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
            if sources and profiles[ix] and q:GetOwner()==pid then
                local at=q:GetIndex()
                if cache[at]==nil then cache[at]=readySeller(q,profiles[ix],pid,snapshot,sources) end
                ready=ready or cache[at]
                readyStanding=readyStanding or (cache[at] and edge>0)
            end
        end
    end
    return math.max(0,math.min(4-paid,ready and 3 or 1)),readyStanding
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

local reviewCustomerSites=servicePolicy.review
function servicePolicy.review(city,center,pid,turn,snapshot,plans)
    reviewCustomerSites(city,center,pid,turn,snapshot,plans)
    local best=snapshot.standingCustomer
    if best and not snapshot.hasFoundedCustomerClue and servicePolicy.wantDistrict then
        -- Reuse the same expiring player preference and its next native
        -- strategy callback. No extra tile value or production order is issued.
        servicePolicy.wantDistrict(Players[pid],city,turn,best.host)
        print('CSC_LITE_STANDING_CUSTOMER',turn,pid,city:GetID(),best.host,best.plot)
    end
end
-- The replay can check this receipt before autoplay. Game policy consumes
-- only the named native city properties and the loaded gameplay tables.
print('CSC_LITE_CUSTOMER_STRENGTH_READY')

-- AI Lite translates a supplied city's opportunities into ordinary Firaxis
-- preferences. AI Full publishes numeric bids through CE. This policy uses
-- only the stock strategy listeners and spatial cues from the preceding
-- modules. A preference can benefit another city of the same player.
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
local previousPartner=servicePolicy.partnerValue
function servicePolicy.partnerValue(candidate,profile,g,pid,city,snapshot)
    local value=previousPartner(candidate,profile,g,pid,city,snapshot)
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
    -- A real later-stage partner can open an ordinary Service. Give it
    -- precedence over speculative coast if no Stage 2 host is present.
    local laterPartner=false
    for _,host in ipairs(g.districts) do
        for _,r in ipairs(investments[profile.district.Index] or {}) do
            if r.role=='customer' and r.stage==3 and (r.host==host or r.host==replacements[host]) then
                laterPartner=true;break
            end
        end
        if laterPartner then break end
    end
    return value+(working and 24 or 0)+12*math.min(2,math.max(0,supplied-1))+(laterPartner and 40 or 0)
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

function servicePolicy.advanceChain(city,player,turn,profile,ring,district,snapshot)
    if ring.base==0 then return end
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.CanProduceItem then return end
    local ix=profile.district.Index
    local pid=player:GetID()
    local nearStage={}
    -- Work from actual adjacent districts. Before foundation, only signal
    -- the Quarter type when the stock UI confirms capacity and eligibility.
    -- After foundation, the host can begin its customer building while a
    -- Builder improves Base or the city researches the producer.
    for _,r in ipairs(investments[ix] or {}) do
        if r.role=='customer' and r.stage<=3 then
            for _,plot in ipairs(ring.hosts) do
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
        if (nearStage[2] or nearStage[3]) and canCityProduce(ui,snapshot,pid,city:GetID(),profile.district.Hash) then
            servicePolicy.wantDistrict(player,city,turn,profile.district.DistrictType)
        end
        return
    end
    if not nearStage[2] and not nearStage[3] then return end
    local buildings=city:GetBuildings()
    local builtStage={}
    for _,r in ipairs(investments[ix] or {}) do
        if r.role=='producer' and buildings:HasBuilding(r.building.Index) then builtStage[r.stage]=true end
    end
    for _,r in ipairs(investments[ix] or {}) do
        if r.role=='producer' and (r.stage==2 or (r.stage==3 and nearStage[3])) then
            if not buildings:HasBuilding(r.building.Index) then
                -- Firaxis retains terrain/prerequisite and exclusive-Mill
                -- checks for construction. Research demand for alternative
                -- Mills is handled separately from this physical eligibility.
                if canCityProduce(ui,snapshot,pid,city:GetID(),r.building.Hash) then
                    request(player,city,turn,r.building.BuildingType)
                elseif ring.baseWorking>0 and not builtStage[r.stage] then
                    unlockProducer(player,city,turn,r.building)
                end
            end
        end
    end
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

local beforeOperatingBuyer=servicePolicy.partnerValue
function servicePolicy.partnerValue(candidate,profile,g,pid,city,snapshot)
    local prior=beforeOperatingBuyer(candidate,profile,g,pid,city,snapshot)
    if #g.districts==0 then return prior end
    local quarter=profile.district.Index
    local hosts=buyerByHost[quarter]
    if not hosts then return prior end
    local matches=false
    for _,d in ipairs(g.districts) do
        if hosts[d] or hosts[replacements[d]] then matches=true;break end
    end
    if not matches then return prior end
    local supplied=false
    for _,m in ipairs(g.materials) do
        if profile.resources[m.id] then supplied=true;break end
    end
    if not supplied then return prior end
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
    if flag(d.RequiresPlacement) and d.DistrictType~='DISTRICT_CITY_CENTER' and d.DistrictType~='DISTRICT_WONDER' then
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
    local keep={}
    for _,rule in ipairs(wanted) do keep[rule]=true end
    for i=1,count do
        local old=guardIds[center:GetProperty(slot..i)]
        if old and not keep[old] then center:SetProperty(old,0) end
        if i>#wanted then center:SetProperty(slot..i,nil) end
    end
    for i,rule in ipairs(wanted) do
        if not city:GetProperty(rule..'_BOUND') then
            city:AttachModifierByID(rule)
            city:SetProperty(rule..'_BOUND',1)
        end
        if center:GetProperty(rule)~=1 then center:SetProperty(rule,1) end
        local hash=DB.MakeHash(rule)
        if center:GetProperty(slot..i)~=hash then center:SetProperty(slot..i,hash) end
    end
    if #wanted>0 then center:SetProperty('CSC_AI_LOCAL_CUE_OWNER',city:GetOwner()) end
    if count~=#wanted then center:SetProperty(slot..'COUNT',#wanted) end
end
function servicePolicy.clearProtection(city,center) setGuards(city,center,{}) end

local function threatened(city,pid,snapshot)
    local targets,checked={},{}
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
                    if not ring then ring=inspectRing(q,profile,pid,snapshot,false);checked[key]=ring end
                    local baseOnly=profile.resources[resource] and ring.base==1
                    local specOnly=profile.specialty[resource] and ring.spec==1 and ring.base>0
                    if baseOnly or specOnly then
                        targets[site.index]=site
                        break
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
-- A clue with multiple adjacent matches would exceed the -6 trial band.
local function guardClue(rows)
    local hit,unsafe={},{}
    local alternatives,fog=0,false
    for _,r in ipairs(rows) do
        local g=r.geometry
        if not r.threatened then
            alternatives=alternatives+1
            if not g.known then fog=true end
        end
        for clue,count in pairs(g.clues) do
            if r.threatened and g.known and count==1 then hit[clue]=(hit[clue] or 0)+1
            else unsafe[clue]=true end
        end
    end
    if alternatives==0 then return end
    local best,coverage=nil,0
    for clue,n in pairs(hit) do
        if not unsafe[clue] and (not fog or clue=='RIVER') and
            (n>coverage or (n==coverage and clue<best)) then best,coverage=clue,n end
    end
    return best
end

function servicePolicy.guardSupply(city,center,pid,turn,snapshot)
    local targets=threatened(city,pid,snapshot)
    local wanted={}
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if next(targets) and ui and ui.CanProduceItem then
        local cid=city:GetID()
        for _,d in ipairs(guardingDistricts) do
            local atRisk=false
            for _,site in pairs(targets) do
                if canSiteHost(site,d.Index,pid,cid) then atRisk=true;break end
            end
            if atRisk and canCityProduce(ui,snapshot,pid,cid,d.Hash) then
                local rows={}
                local ownedAlternative=false
                for group,sites in ipairs({snapshot.candidates,snapshot.frontier,snapshot.coastalFrontier}) do
                    for _,site in ipairs(sites) do
                        if canSiteHost(site,d.Index,pid,cid) then
                            site.geometry=site.geometry or geometry(site,pid,snapshot.visibleResources)
                            rows[#rows+1]={geometry=site.geometry,threatened=targets[site.index]}
                            if group==1 and not targets[site.index] then ownedAlternative=true end
                        end
                    end
                end
                local clue=ownedAlternative and guardClue(rows)
                if clue then
                    local rule='CSC_AI_GUARD_'..d.DistrictType..'__'..clue
                    wanted[#wanted+1]=rule
                    if center:GetProperty(rule)~=1 then
                        print('CSC_LITE_SUPPLY_GUARD',turn,pid,cid,d.DistrictType,clue)
                    end
                end
            end
        end
    end
    setGuards(city,center,wanted)
end
-- Startup receipt distinguishes an installed policy from an eligible city
-- actually activating a deduction during the game.
print('CSC_LITE_SUPPLY_READY',registered,#guardingDistricts)

-- AI Lite trial. The city already has a working supplier and a customer
-- building next door. Tell Civ what it stands to gain from the next legal
-- producer. The native building evaluator reads its local private yield;
-- ordinary production, purchases, and previously selected builds still compete.
local propertyPrefix='CSC_AI_READY_'
local producerPlotKey='CSC_AI_LITE_READY_PLOT'
local producerTypeKey='CSC_AI_LITE_READY_BUILDING'

-- Multiple producers can share a stage. Only an authored transaction from
-- this seller to the operating buyer qualifies. A civilization's building
-- replacement inherits its parent's transaction when the host is eligible.
local sellerForBuyer,baseBuilding={},{}
for t in GameInfo.CSC_BuildingTransactions() do
    if t.SpatialRule=='ADJACENT_OWNED' then
        local source=GameInfo.Buildings[t.SourceBuildingType]
        local buyer=GameInfo.Buildings[t.PartnerBuildingType]
        if source and buyer then
            sellerForBuyer[buyer.Index]=sellerForBuyer[buyer.Index] or {}
            sellerForBuyer[buyer.Index][source.Index]=true
        end
    end
end
for r in GameInfo.BuildingReplaces() do
    local parent=GameInfo.Buildings[r.ReplacesBuildingType]
    local child=GameInfo.Buildings[r.CivUniqueBuildingType]
    if parent and child then baseBuilding[child.Index]=parent.Index end
end
local function operatingBuyers(rows,ring,pid)
    local sellers={}
    for _,plot in ipairs(ring.hosts) do
        local kind=plot:GetDistrictType()
        local city=Cities.GetPlotPurchaseCity(plot)
        if city and city:GetOwner()==pid then
            local district=city:GetDistricts():GetDistrict(kind)
            if district and district:IsComplete() and not district:IsPillaged()
                    and district:GetX()==plot:GetX() and district:GetY()==plot:GetY() then
                local buildings=city:GetBuildings()
                for _,r in ipairs(rows) do
                    if r.role=='customer' and r.stage<=3 and (r.host==kind or r.host==replacements[kind]) then
                        local ix=r.building.Index
                        if buildings:HasBuilding(ix) and not buildings:IsPillaged(ix)
                                and buildings:GetBuildingLocation(ix)==plot:GetIndex() then
                            for seller in pairs(sellerForBuyer[ix] or {}) do sellers[seller]=true end
                            for seller in pairs(sellerForBuyer[baseBuilding[ix]] or {}) do sellers[seller]=true end
                        end
                    end
                end
            end
        end
    end
    return sellers
end

local previousAdvance=servicePolicy.advanceChain
function servicePolicy.advanceChain(city,player,turn,profile,ring,district,snapshot)
    previousAdvance(city,player,turn,profile,ring,district,snapshot)
    if not district or not district:IsComplete() or district:IsPillaged() or ring.baseWorking==0 then return end
    local rows=investments[profile.district.Index] or {}
    local pid=player:GetID()
    local sellers=operatingBuyers(rows,ring,pid)
    if not next(sellers) then return end
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.CanProduceItem then return end
    local buildings=city:GetBuildings()
    local needed={}
    for _,r in ipairs(rows) do
        if r.role=='producer' and sellers[r.building.Index] and not buildings:HasBuilding(r.building.Index) then
            -- A Mill or Textile Workshop can be the next step towards a later
            -- exchange. Use Firaxis's actual prerequisite alternatives. Once
            -- any alternative is present it no longer needs this extra bid.
            local parents=prerequisites[r.building.Index] or {}
            local present=false
            for _,ix in ipairs(parents) do if buildings:HasBuilding(ix) then present=true;break end end
            if not present then for _,ix in ipairs(parents) do needed[ix]=true end end
        end
    end
    for _,r in ipairs(rows) do
        if r.role=='producer' and r.stage<=3 and not buildings:HasBuilding(r.building.Index) then
            local direct=sellers[r.building.Index]
            if (direct or needed[r.building.Index]) and canCityProduce(ui,snapshot,pid,city:GetID(),r.building.Hash) then
                -- One extra valuation per city. Finishing an exchange takes
                -- precedence over preparing a prerequisite. Prefer the
                -- earlier stage, then the stable building type on equal merit.
                local merit=(direct and 10 or 0)-r.stage
                local best=snapshot.readyProducer
                if not best or merit>best.merit or (merit==best.merit and r.building.BuildingType<best.building) then
                    snapshot.readyProducer={merit=merit,building=r.building.BuildingType,
                        plot=Map.GetPlot(district:GetX(),district:GetY()):GetIndex()}
                end
            end
        end
    end
end

local function setProducer(city,center,best)
    local oldPlot=center:GetProperty(producerPlotKey)
    local oldBuilding=center:GetProperty(producerTypeKey)
    local at=best and best.plot
    local building=best and best.building
    if at and servicePolicy.cityBuildingValue then at=center:GetIndex() end
    if at==oldPlot and building==oldBuilding and
            (not at or not servicePolicy.cityBuildingValue or city:GetProperty(propertyPrefix..building..'_BOUND')==1) then return end
    if oldPlot and oldBuilding then
        local p=Map.GetPlotByIndex(oldPlot)
        if p then p:SetProperty(propertyPrefix..oldBuilding,0) end
    end
    if at then
        local rule=propertyPrefix..building
        if servicePolicy.cityBuildingValue and city:GetProperty(rule..'_BOUND')~=1 then
            -- Only a city with a real eligible exchange ever receives this
            -- modifier. A saved attachment reopens via its center property.
            city:AttachModifierByID(rule)
            city:SetProperty(rule..'_BOUND',1)
        end
        Map.GetPlotByIndex(at):SetProperty(rule,1)
    end
    center:SetProperty(producerPlotKey,at)
    center:SetProperty(producerTypeKey,building)
    if at then center:SetProperty('CSC_AI_LOCAL_CUE_OWNER',center:GetOwner()) end
    print('CSC_LITE_READY_PRODUCER',Game.GetCurrentGameTurn(),center:GetIndex(),at or -1,building or '-')
end
local priorClear=servicePolicy.clear
function servicePolicy.clear(city,center)
    priorClear(city,center)
    setProducer(city,center,nil)
end
local priorReview=servicePolicy.review
function servicePolicy.review(city,center,pid,turn,snapshot,plans)
    priorReview(city,center,pid,turn,snapshot,plans)
    if servicePolicy.readyBuyer then servicePolicy.readyBuyer(city,pid,snapshot) end
    setProducer(city,center,snapshot.readyProducer)
end
print('CSC_LITE_READY_PRODUCER_RULES')

-- AI Lite's city-attached building trial. The shared producer selector finds
-- an operating buyer. Look in the opposite direction for a missing Stage 2
-- customer building whose seller and Base already operate next door. Choose
-- at most one building for this city's next stock production comparison.
servicePolicy.cityBuildingValue=true
local customerBuildings={}
for quarter,rows in pairs(investments) do
    for _,r in ipairs(rows) do
        if r.role=='customer' and r.stage==2 then
            customerBuildings[r.host]=customerBuildings[r.host] or {}
            table.insert(customerBuildings[r.host],{quarter=quarter,building=r.building})
        end
    end
end

local function hasTradingSeller(host,pid,row,snapshot)
    local ix=row.building.Index
    local direct=sellerForBuyer[ix] or {}
    local inherited=sellerForBuyer[baseBuilding[ix]] or {}
    for direction=0,5 do
        local q=Map.GetAdjacentPlot(host:GetX(),host:GetY(),direction)
        if q and q:GetOwner()==pid and q:GetDistrictType()==row.quarter then
            local city=Cities.GetPlotPurchaseCity(q)
            local d=city and city:GetDistricts():GetDistrict(row.quarter)
            if d and city:GetOwner()==pid and d:IsComplete() and not d:IsPillaged()
                    and d:GetX()==q:GetX() and d:GetY()==q:GetY() then
                local buildings=city:GetBuildings()
                for _,source in ipairs(investments[row.quarter]) do
                    local seller=source.building.Index
                    if source.role=='producer' and source.stage==2
                            and (direct[seller] or inherited[seller] or direct[baseBuilding[seller]] or inherited[baseBuilding[seller]])
                            and buildings:HasBuilding(seller) and not buildings:IsPillaged(seller)
                            and buildings:GetBuildingLocation(seller)==q:GetIndex() then
                        if inspectRing(q,profiles[row.quarter],pid,snapshot,false).baseWorking>0 then return true end
                    end
                end
            end
        end
    end
    return false
end

function servicePolicy.readyBuyer(city,pid,snapshot)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.CanProduceItem then return end
    local buildings=city:GetBuildings()
    -- The gameplay city collection exposes zero-based district slots,
    -- including the City Center where the Granary is built.
    local districts=city:GetDistricts()
    for i=0,districts:GetNumDistricts()-1 do
        local host=districts:GetDistrictByIndex(i)
        if host and host:IsComplete() and not host:IsPillaged() then
            local kind=host:GetType()
            local function consider(rows)
                for _,r in ipairs(rows or {}) do
                    local b=r.building
                    local best=snapshot.readyProducer
                    -- Eight is the selector's existing rank for a direct
                    -- Stage 2 building. It orders mutually exclusive local
                    -- signals; the native adjustment itself is in yield units.
                    if (not best or best.merit<8 or (best.merit==8 and b.BuildingType<best.building))
                            and not buildings:HasBuilding(b.Index)
                            and canCityProduce(ui,snapshot,pid,city:GetID(),b.Hash)
                            and hasTradingSeller(host,pid,r,snapshot) then
                        snapshot.readyProducer={merit=8,building=b.BuildingType,
                            plot=Map.GetPlot(host:GetX(),host:GetY()):GetIndex()}
                    end
                end
            end
            consider(customerBuildings[kind])
            if replacements[kind] then consider(customerBuildings[replacements[kind]]) end
        end
    end
end
print('CSC_LITE_CITY_BUILDING_RULES')

servicePolicy.deferFirstReview=true
-- Lightweight trial in CSC's normal gameplay context. The two preceding Lua
-- modules read owned district sites and select one exact terrain cue per
-- Quarter. This adapter changes the stock city modifier's plot property.
-- Civ evaluates its private yield at the next ordinary district comparison.
local ordered = {}
for _, profile in pairs(profiles) do ordered[#ordered+1] = profile end
table.sort(ordered,function(a,b) return a.district.DistrictType < b.district.DistrictType end)
local reviewInterval = 12
local lastReview = 'CSC_AI_LOCAL_REVIEW_TURN'
local ownerKey = 'CSC_AI_LOCAL_CUE_OWNER'

local function singlePlayer()
    if GameConfiguration and type(GameConfiguration.IsAnyMultiplayer) == 'function' and type(GameConfiguration.IsHotseat) == 'function' then
        return GameConfiguration.IsAnyMultiplayer() == false and GameConfiguration.IsHotseat() == false
    end
    local ui = ExposedMembers and ExposedMembers.CSC_Adjacency
    return ui and type(ui.IsSinglePlayer) == 'function' and ui.IsSinglePlayer() == true
end

local function activeKey(profile)
    return 'CSC_AI_LOCAL_ACTIVE_' .. profile.district.DistrictType
end
if servicePolicy then servicePolicy.isSinglePlayer=singlePlayer end

local function update(city, center, player, profile, cue, turn)
    if pairPolicy then return pairPolicy.update(city,center,player,profile,cue,turn,ownerKey) end
    local district = profile.district.DistrictType
    local key = activeKey(profile)
    local previous = center:GetProperty(key)
    local rule = cue and ('CSC_AI_SITE_' .. district .. '__' .. cue.terrain .. '_' .. cue.cutoff)
    local bound = rule and ('CSC_AI_BOUND_' .. rule)
    if previous == rule and (not rule or city:GetProperty(bound) == 1) then return end
    if previous then center:SetProperty(previous,0) end
    center:SetProperty(key,nil)
    if rule then
        -- Attach once per city instance. Both the attachment marker and
        -- the center property survive a save/reload. Reusing a previous
        -- layout reopens the existing gate without stacking a second award.
        if city:GetProperty(bound) ~= 1 then
            city:AttachModifierByID(rule)
            city:SetProperty(bound,1)
        end
        center:SetProperty(ownerKey,player)
        center:SetProperty(rule,1)
        center:SetProperty(key,rule)
    end
    print('CSC_LOCAL_CUE_CHANGE',turn,player,city:GetID(),district,previous or '-',rule or '-',
        cue and cue.hits or 0,cue and cue.total or 0,cue and cue.customerRank or 0)
end

local function reviewCity(chosen,chosenCenter,id,turn)
    local evaluated, matched = 0, 0
    local snapshot
    local plans={}
    for _, profile in ipairs(ordered) do
        local cue
        if not chosen:GetDistricts():HasDistrict(profile.district.Index) then
            snapshot = snapshot or citySites(chosen,id)
            local sites = ownedSites(chosen,id,profile,snapshot)
            evaluated = evaluated + #sites
            if pairPolicy then
                cue = pairPolicy.choose(sites,chosen,id,profile,turn)
            else
                cue = selectMaterialCue(sites,terrainKeys)
            end
            if cue then matched = matched + 1 end
            if servicePolicy and cue and cue.target then plans[profile.district.Index]=cue.target end
        end
        update(chosen,chosenCenter,id,profile,cue,turn)
    end
    if servicePolicy then
        snapshot=snapshot or citySites(chosen,id)
        servicePolicy.review(chosen,chosenCenter,id,turn,snapshot,plans)
        if servicePolicy.guardSupply then servicePolicy.guardSupply(chosen,chosenCenter,id,turn,snapshot) end
    end
    chosen:SetProperty(lastReview,turn)
    print('CSC_LOCAL_CUE_REVIEW',turn,id,chosen:GetID(),evaluated,matched)
end

local function reviewPlayer(player, turn)
    local id = player:GetID()
    -- Record initial humans while the original seats are intact. Autoplay
    -- can subsequently report the observer seat as an AI. Unknown old
    -- saves keep the database guidance until seat identity is established.
    local seatKey = 'CSC_AI_OriginalHuman_' .. id
    local original = Game:GetProperty(seatKey)
    if original == nil and turn <= 1 then
        original = player:IsHuman() and 1 or 0
        Game:SetProperty(seatKey,original)
    end
    local eligible = original == 0 and not player:IsHuman()
    if player:GetProperty('CSC_AI_LOCAL_PASS_TURN') == turn then return end
    player:SetProperty('CSC_AI_LOCAL_PASS_TURN',turn)

    local chosen, chosenCenter, oldest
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
            local reviewed = city:GetProperty(lastReview) or -reviewInterval
            if turn-reviewed >= reviewInterval and
                    (not chosen or reviewed < oldest or (reviewed == oldest and center:GetIndex() < chosenCenter:GetIndex())) then
                chosen,chosenCenter,oldest = city,center,reviewed
            end
        end
    end
    if not chosen then return end
    -- The ordinary pass always serves the oldest due city. A consequential
    -- change can justify one additional scan in the responsive trial.
    reviewCity(chosen,chosenCenter,id,turn)
    if servicePolicy and servicePolicy.reviewUrgentCity then
        servicePolicy.reviewUrgentCity(player,turn,chosen)
    end
end

local disabled = false
local function advance()
    if disabled or not singlePlayer() then return end
    local turn = Game.GetCurrentGameTurn()
    local clock = os and os.clock
    local started = clock and clock()
    local ok, message = pcall(function()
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
    -- City-center properties can outlive a reservation or an owner. Clear
    -- both slots as soon as a Quarter occupies its site or a city changes
    -- hands. No city-wide search is needed for either event.
    if Events.DistrictAddedToMap then Events.DistrictAddedToMap.Add(function(pid,did,cid,x,y,kind)
        if not singlePlayer() then return end
        local city = CityManager.GetCity(pid,cid)
        local plot = Map.GetPlot(x,y)
        local profile = profiles[plot and plot:GetDistrictType() or kind]
        if city and profile then
            update(city,Map.GetPlot(city:GetX(),city:GetY()),pid,profile,nil,Game.GetCurrentGameTurn())
        end
    end) end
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
-- The normal game-load callback runs before the controller starts autoplay.
-- Capture the original seats here as well as at the first turn boundary.
if not (servicePolicy and servicePolicy.deferFirstReview) then advance() end
print('CSC_LOCAL_CUE_INSTALLED',#ordered)

-- AI Lite trial. City and map events mark a city's existing review as due.
-- All scans and bid updates still run through reviewPlayer on a game turn.
-- The oldest due city keeps its normal scan. One more city can use the
-- same code when a consequential change made it urgent.
local function eligibleSeat(pid)
    return pid and pid>=0 and not disabled and singlePlayer()
        and Game:GetProperty('CSC_AI_OriginalHuman_'..pid)==0
        and Players[pid] and not Players[pid]:IsHuman()
end

local function wakeCity(city,reason)
    if not city then return end
    local due=Game.GetCurrentGameTurn()-reviewInterval
    local old=city:GetProperty(lastReview)
    if old and old>due then city:SetProperty(lastReview,due) end
    local key='CSC_AI_LITE_URGENT_'..city:GetOwner()
    if city:GetProperty(key)==nil then
        city:SetProperty(key,Game.GetCurrentGameTurn())
        print('CSC_LITE_REVIEW_DUE',Game.GetCurrentGameTurn(),city:GetOwner(),city:GetID(),reason)
    end
end

function servicePolicy.reviewUrgentCity(player,turn,ordinary)
    local pid=player:GetID()
    local key='CSC_AI_LITE_URGENT_'..pid
    if ordinary:GetProperty(key) then ordinary:SetProperty(key,nil) end
    local chosen,oldest
    for _,city in player:GetCities():Members() do
        local since=city:GetProperty(key)
        if since and (not chosen or since<oldest or (since==oldest and city:GetID()<chosen:GetID())) then
            chosen,oldest=city,since
        end
    end
    if chosen then
        chosen:SetProperty(key,nil)
        reviewCity(chosen,Map.GetPlot(chosen:GetX(),chosen:GetY()),pid,turn)
        print('CSC_LITE_EXTRA_REVIEW',turn,pid,chosen:GetID(),oldest)
    end
end

-- The UI bridge reads the native capacity, including civilization and
-- district exceptions. Growth can open a slot between ordinary scans.
-- Leave a fully zoned city on its existing review schedule.
local function populationChanged(pid,cid)
    if not eligibleSeat(pid) then return end
    local city=CityManager.GetCity(pid,cid)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if city and ui and ui.GetDistrictCapacity then
        local capacity=ui.GetDistrictCapacity(pid,cid)
        if capacity and capacity.allowed and capacity.used and capacity.allowed>capacity.used then
            wakeCity(city,'population_with_open_slot')
        end
    end
end

-- Firaxis supplies the selected item's index or hash. The loaded gameplay
-- catalogue includes mapped replacements. Improving a buyer in another
-- city can change the producer's opportunity across the city boundary.
local relevant={}
local sourceResources={}
for _,resources in pairs(validHosts) do
    for resource in pairs(resources) do sourceResources[resource]=true end
end
for _,rows in pairs(investments) do
    for _,r in ipairs(rows) do
        relevant[r.building.Index]=r.building.Index
        relevant[r.building.Hash]=r.building.Index
    end
end
local function productionChanged(pid,cid,kind,item)
    if kind==1 and relevant[item] and eligibleSeat(pid) then
        wakeCity(CityManager.GetCity(pid,cid),'mapped_building_queue')
    end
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
            end
        end
    end
end
local function improvementChanged(x,y) supplierChanged(x,y,nil) end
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
-- On load, process any saved urgent cities only after installing the same
-- dispatcher that handles the following turns. The pass stamp deduplicates
-- the subsequent LoadScreenClose callback.
advance()
print('CSC_LITE_RESPONSIVE_REVIEWS_READY')

end
-- Main CSC tuning entry point for Bakers and Tailors. Read live supply chains,
-- plan site and investment bids, then publish one versioned packet to CE.
-- Each native decision consumes the relevant part of that packet when it runs.
-- Civ still owns candidate legality, selection, queueing and execution.
-- Complete economy mode declares managed Quarter types with a negative default:
-- only profitable +2-or-better sites with Base get positive offers, preferring
-- +3 and better sites, material clusters and compatible terrain-aware customer
-- layouts through bounded spatial preferences. Future layouts earn no current
-- adjacency or transaction income. CE refreshes the
-- shared cache at its consumers and reprices retained new-Quarter requests;
-- nonpositive proposals defer, while existing foundations/repairs stay native.
-- Optional ownership scopes let CE acknowledge an already-fulfilled purchase
-- prerequisite for a native Quarter plan. They never buy land or force a bid.
-- Optional typed declines withhold no-Base Quarter sites and, in the paired
-- planner, already-fulfilled provider types when a ready alternate has a live
-- bid. Each publication replaces the scopes. CE restores the cache after the
-- native site comparison and preserves standing districts and repairs.
-- Game setup owns the advanced planner switch. A save made before the
-- option existed retains its previous default. With the switch off or CE
-- absent, native database rules run independently and no planner subscribes
-- to turns or reads cities. The publisher still checks single-player state.
local advanced=GameConfiguration and GameConfiguration.GetValue('CSC_ADVANCED_AI_PLANNING')
if advanced==false or advanced==0 or advanced=='0' or advanced=='false' then
    print('CSC_AI_MODE native reason=setup')
    return
end
if type(CE_AIDistrictScoresStatus)~='function' then
    print('CSC_AI_MODE native reason=capability')
    return
end
include('CSC_AdjacencyCore')
include('CSC_TradeRouteCore')
include('CSC_TradeRouteFacts')
include('CSC_AI_EconomyModel')
include('CSC_AI_PlanContinuity')
include('CSC_AI_EconomyFacts')
include('CSC_AI_EconomyAdapters')
include('CSC_AI_AdjacencyScan')
include('CSC_AI_QuarterPlacement')
include('CSC_AI_DistrictBridge')

local bridge = CSC_AI_DistrictBridge
local placement = CSC_AI_QuarterPlacement
local identityPrefix = 'CSC_AI_OriginalHuman_'
local capacity = 4096 -- CE batch contract, across all original AI players.
local customerReceiptLimit = 16 -- Each customer read scans the native district journal.
local frontierReceiptLimit = 32 -- Bounded exact-pair readback of new purchase-site offers.
local buildingReceiptLimit = 96
local declineReceiptLimit = 64 -- Bounded readback; every native key remains queryable.
local lastTurn
local districtCount
local previousOffers
local previousOwnershipScopes = {}
local previousLaterBuildingBids = {}
local reportedOwnershipUnavailable = false

local function wallClock()
    -- Optional read-only CE clock. A missing timer never disables policy or
    -- masquerades as zero overhead; logs mark that measurement unavailable.
    if type(CE_AIMonotonicSeconds)~='function'then return nil end
    local ok,value=pcall(CE_AIMonotonicSeconds)
    if ok and(type(value)=='number'or type(value)=='integer')and value>=0 and value<math.huge then return value end
end
local function elapsedMicros(started,finished)
    if started==nil or finished==nil or finished<started then return -1 end
    return math.floor((finished-started)*1000000+.5)
end

function CSC_AI_ReportNativeProcessing()
    -- Read the current packet before replacement, and once at the final inactive
    -- test boundary. CE accumulates managed refresh microseconds per version;
    -- the offline report keeps the largest observation of each packet. Reading
    -- it never publishes policy, clears counters or changes a native decision.
    if not previousOffers then return end
    local ok,status=pcall(bridge.Status)
    if not ok or type(status)~='string'then return end
    local version=tonumber(status:match('"version":(%d+)'))
    -- A failure between native Commit and Lua tracking must not assign the new
    -- packet's work to the previous turn. Preserve that gap as missing evidence.
    if version~=previousOffers.version then return end
    print(string.format('CSC_AI_NATIVE_PROCESSING turn=%d version=%d managedMicros=%d',
        previousOffers.turn or -1,version,
        tonumber(status:match('"managedMicroseconds":(%d+)'))or -1))
end

local function readReceipt(getter, ...)
    -- Observability is optional on older CE builds. A readback fault must
    -- not prevent the next valid policy packet from being published.
    local ok, result = pcall(getter, ...)
    if ok and type(result) == 'string' then return result,true end
    return '{"readbackError":true}',false
end

-- When the economic planner owns both Quarters it consumes supplier protection
-- directly and supplies its own customer bids. Its managed defaults cover even
-- unpriced plots. The legacy scan then has no live recipient. Run it on failure
-- (or for an older snapshot that still relies on its early customer nominations).
local function addFallbackPlacements(player, chains, protectedPlots, playerUI, economy, playerEntries, turn, id)
    for _, profile in ipairs(placement.StageTwoProfiles()) do
        local ok, industryBids, counts = pcall(CSC_AI_QuarterSiteForecasts, player, profile, chains,
            economy and function(_,plot,p)return economy.Supply(plot,p)end or placement.ReadSuppliers, protectedPlots, playerUI, economy)
        if ok then
            for _, bid in ipairs(industryBids) do playerEntries[#playerEntries + 1] = bid end
            -- This is CSC's assessment of the current legal targets.
            -- The engine may still pick a penalized or unassisted site.
            if counts and counts.legal > 0 then
                print(string.format('CSC_AI_QUARTER_PLAN turn=%d player=%d key=%s legal=%d noBase=%d coversMaterial=%d noHost=%d bothPending=%d deferCities=%d offers=%d strong=%d lowAdjacency=%d',
                    turn, id, profile.key, counts.legal, counts.noBase, counts.coversMaterial,
                    counts.noHost, counts.bothPending, counts.deferCities, counts.offered, counts.strong, counts.lowAdjacency or 0))
            end
            if counts and (counts.frontierObserved or 0) > 0 then
                -- These are proposed deductions on map candidates. The
                -- CE consumer still validates the native frontier row.
                print(string.format('CSC_AI_FRONTIER_QUARTER_PLAN turn=%d player=%d key=%s observed=%d bids=%d uncertain=%d',
                    turn, id, profile.key, counts.frontierObserved, counts.frontierBids, counts.frontierUncertain))
            end
        else
            print(string.format('CSC_AI_INDUSTRY_PLACEMENT_FAILED turn=%d player=%d key=%s %s',
                turn, id, profile.key, tostring(industryBids)))
        end
    end
end

local function reportReceipts(turn, version, status)
    -- Read the last packet before the next commit resets its counters. The log
    -- turn is when Lua reads the receipt. The version identifies the offer
    -- window, and forecast, comparison and score-write counts are distinct.
    local previous = previousOffers
    if not previous or previous.version ~= version then return end
    -- Policy sees the whole bounded native journal, independently of the
    -- top-N diagnostic receipts below. A published score is not intent.
    if CSC_AI_EconomyAdapters and CSC_AI_EconomyAdapters.ObserveNativeChoices then
        local ok,reason=pcall(CSC_AI_EconomyAdapters.ObserveNativeChoices,status,previous.economy or{})
        if not ok then print('CSC_AI_PLAN_INPUT_UNAVAILABLE',turn,tostring(reason))end
    end
    -- The published lists below point to the same entry when one site is
    -- both a frontier Quarter and a planned connection. Each successful
    -- receipt scans the native journal; share that read within this boundary
    -- while keeping each role's diagnostic line and retrying readback faults.
    local districtReceipts={}
    local function districtReceipt(site)
        if districtReceipts[site] then return districtReceipts[site] end
        local value,ok=readReceipt(CE_AIDistrictScoresReceipt,version,site.player,site.city,site.district,site.plot)
        if ok then districtReceipts[site]=value end
        return value
    end
    for _,scope in ipairs(previous.managed or{})do
        local result=readReceipt(CE_AIDistrictScoresManagedReceipt,version,scope.player,scope.district)
        print(string.format('CSC_AI_QUARTER_COVERAGE turn=%d version=%d player=%d district=%d result=%s',
            turn,version,scope.player,scope.district,result))
    end
    for i=1,math.min(#(previous.economy or {}),customerReceiptLimit)do
        local site=previous.economy[i]
        local result=districtReceipt(site)
        print(string.format('CSC_AI_ECONOMY_RECEIPT turn=%d version=%d player=%d city=%d district=%d plot=%d bidQ8=%d result=%s',
            turn,version,site.player,site.city,site.district,site.plot,site.finalQ8,result))
    end
    if #(previous.economy or {})>customerReceiptLimit then
        print(string.format('CSC_AI_ECONOMY_RECEIPTS_OMITTED turn=%d version=%d count=%d',turn,version,#previous.economy-customerReceiptLimit))
    end
    for i = 1, math.min(#(previous.declines or {}), declineReceiptLimit) do
        local site = previous.declines[i]
        local result = readReceipt(CE_AIDistrictDeclineReceipt, version, site.player, site.city, site.district, site.plot)
        print(string.format('CSC_AI_DECLINE_RECEIPT turn=%d version=%d player=%d city=%d district=%d plot=%d result=%s',
            turn,version,site.player,site.city,site.district,site.plot,result))
    end
    if #(previous.declines or {}) > declineReceiptLimit then
        print(string.format('CSC_AI_DECLINE_RECEIPTS_OMITTED turn=%d version=%d count=%d',
            turn,version,#previous.declines-declineReceiptLimit))
    end
    for i = 1, math.min(#previous.frontier, frontierReceiptLimit) do
        local site = previous.frontier[i]
        local result = districtReceipt(site)
        print(string.format('CSC_AI_FRONTIER_RECEIPT turn=%d version=%d player=%d city=%d district=%d plot=%d result=%s',
            turn, version, site.player, site.city, site.district, site.plot, result))
    end
    if #previous.frontier > frontierReceiptLimit then
        print(string.format('CSC_AI_FRONTIER_RECEIPTS_OMITTED turn=%d version=%d count=%d',
            turn, version, #previous.frontier-frontierReceiptLimit))
    end
    -- Check scarce paid sites first within the existing receipt budget.
    -- Ordinary customer entries can otherwise fill the limit before the
    -- exact plot whose early score has to reach the purchase decision.
    local land = previous.customerLand or {}
    local customerCount = #land + #previous.customers
    for i = 1, math.min(customerCount, customerReceiptLimit) do
        local site = land[i] or previous.customers[i - #land]
        local result = districtReceipt(site)
        print(string.format('CSC_AI_CUSTOMER_RECEIPT turn=%d version=%d player=%d city=%d district=%d plot=%d result=%s',
            turn, version, site.player, site.city, site.district, site.plot, result))
    end
    -- Diagnostic only. Retain a few exact entries in each placement order
    -- after packet trimming. A receipt can say staged without a native read.
    for _,site in ipairs(previous.connections or {})do
        local result=districtReceipt(site)
        print(string.format('CSC_AI_CONNECTION_RECEIPT turn=%d version=%d player=%d city=%d district=%d plot=%d order=%s costQ8=%d result=%s',
            turn,version,site.player,site.city,site.district,site.plot,site.connectionOrder,site.connectionCostQ8,result))
    end
    for i = 1, math.min(#previous.buildings, buildingReceiptLimit) do
        local bid = previous.buildings[i]
        local result = readReceipt(CE_AIBuildingNominationReceipt, version, bid.player, bid.city, bid.building)
        print(string.format('CSC_AI_BUILDING_RECEIPT turn=%d version=%d player=%d city=%d building=%d result=%s',
            turn, version, bid.player, bid.city, bid.building, result))
    end
    if customerCount > customerReceiptLimit or #previous.buildings > buildingReceiptLimit then
        print(string.format('CSC_AI_RECEIPTS_OMITTED turn=%d version=%d customer=%d buildings=%d', turn, version,
            math.max(0, customerCount - customerReceiptLimit),
            math.max(0, #previous.buildings - buildingReceiptLimit)))
    end
end

local function eligiblePlayers(turn)
    -- Persist the original seats before autoplay can temporarily make a human
    -- look like an AI. A later save without a stored identity has no safe basis
    -- for publishing to that seat. Also exclude seats currently controlled by a human.
    local allowed = {}
    for _, player in ipairs(PlayerManager.GetAliveMajors()) do
        local id = player:GetID()
        local key = identityPrefix .. id
        local originalHuman = Game:GetProperty(key)
        if originalHuman == nil and turn <= 1 then
            originalHuman = player:IsHuman() and 1 or 0
            Game:SetProperty(key, originalHuman)
        end
        if originalHuman == 0 and not player:IsHuman() then allowed[#allowed + 1] = id end
    end
    table.sort(allowed)
    return allowed
end

local function publishBefore(a, b)
    -- Wide weak-site coverage must never crowd out supplier protection or
    -- a positive bid for a viable Quarter or its customer.
    if (a.weak == true) ~= (b.weak == true) then return not a.weak end
    local changeA,changeB=a.delta-(a.earlyCostQ8 or 0),b.delta-(b.earlyCostQ8 or 0)
    if changeA~=changeB then return changeA<changeB end
    -- Complete scores always have zero delta. A two-stage offer can also
    -- net to zero while influencing two separate native decisions. At equal
    -- net change put that offer first, then order complete scores by value.
    -- Comparing a mixed tie by city before this step could form a cycle:
    -- changing input order would then change the packet at the capacity cut.
    if (a.finalQ8~=nil)~=(b.finalQ8~=nil) then return a.finalQ8==nil end
    if a.finalQ8~=b.finalQ8 then return a.finalQ8>b.finalQ8 end
    if a.player ~= b.player then return a.player < b.player end
    if a.city ~= b.city then return a.city < b.city end
    if a.plot ~= b.plot then return a.plot < b.plot end
    return a.district < b.district
end

local function refresh(turn)
    -- Gameplay does not expose all of the game-mode checks. Wait for the
    -- UI's read-only result before capturing the original player roles.
    local ui = ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or type(ui.IsSinglePlayer) ~= 'function' or ui.IsSinglePlayer() ~= true then
        bridge.Disable()
        return false
    end
    -- Read receipts for the previous version before committing replaces its
    -- counters. Both warm starts and reloads begin from CE's live version.
    local status = assert(bridge.Status())
    assert(tonumber(status:match('"ready":(%d+)')) == 1, 'CE district scoring is unavailable')
    assert(tonumber(status:match('"faults":(%d+)')) == 0, 'CE district scoring has faulted')
    local version = assert(tonumber(status:match('"version":(%d+)')))
    CSC_AI_ReportNativeProcessing()
    reportReceipts(turn, version, status)
    -- The next commit resets CE's per-publication counters.
    local matched = tonumber(status:match('"matched":(%d+)')) or 0
    local changed = tonumber(status:match('"changed":(%d+)')) or 0
    local samples = changed > 0 and status:match('"samples":(%b[])')
    local players = eligiblePlayers(turn)
    if #players == 0 then
        bridge.Disable()
        return false
    end
    if not districtCount then
        CSC_Adjacency.Initialize()
        districtCount = 0
        for district in GameInfo.Districts() do
            districtCount = math.max(districtCount, district.Index + 1)
        end
    end

    local started = os.clock()
    local entries, builderSites, nominations, repairs, exclusions = {}, {}, {}, {}, {}
    local managedTypes={}
    -- A CE build may expose district scoring without every optional consumer.
    -- Give the planner zero capacity for unsupported bids and enable only the
    -- protection hooks that report readiness. Harvest shares the Builder sites.
    local builderStatus = bridge.BuilderStatus()
    local protectBuilders = builderStatus and builderStatus:match('"ready":1') and builderStatus:match('"faults":0')
    local builderBidLimit = protectBuilders and bridge.BuilderBidLimit(builderStatus) or 0
    local materialStatus=bridge.MaterialDevelopmentStatus()
    -- Finish eligible sole-supplier jobs by default. The bridge grants
    -- capacity only when CE exposes the finishing-only worker consumer.
    -- Matched controls can set the test override to false for this packet.
    local finishEnabled = CSC_AI_TEST_LAST_SUPPLIER_FINISH ~= false
    local materialTechLimit, materialCivicLimit, materialRequestLimit, materialFinishLimit, materialLoanReady =
        bridge.MaterialDevelopmentLimits(materialStatus, finishEnabled)
    -- The isolated ablation can keep the same packages and retire loan offers.
    local materialLoanEnabled = materialLoanReady and CSC_AI_TEST_WORKER_LOAN ~= false
    local materialResearch,materialRequests,materialServices,materialCommitments,materialWorkers={},{},{},{},{}
    local materialLoans={}
    if materialStatus then
        -- These are earlier-packet native receipts. A compared topic can
        -- lose, and an initialized request still has to win and train.
        print(string.format('CSC_AI_MATERIAL_DEVELOPMENT_RECEIPT turn=%d version=%d %s',turn,version,materialStatus))
    end
    local wonderStatus = bridge.WonderStatus()
    local protectWonders = wonderStatus and wonderStatus:match('"ready":1') and wonderStatus:match('"faults":0')
    local wonderLimit, maxWonderOfferQ8 = bridge.WonderOfferLimit(wonderStatus)
    local wonderOffers = {}
    local harvestStatus = bridge.BuilderHarvestStatus()
    local protectHarvests = protectBuilders and harvestStatus
        and harvestStatus:match('"ready":1') and harvestStatus:match('"faults":0')
    local nominationStatus = bridge.NominationStatus()
    local nominationLimit = bridge.NominationLimit(nominationStatus)
    local queueNomination = bridge.NominationQueueAvailable(nominationStatus)
    -- CE retains exact building receipts for one packet. Read the previous
    -- later-stage offers before publishing replacements. A queue write means
    -- native production compared the option and applied the bid, even when
    -- another item won. Construction remains a separate observation.
    if nominationStatus and type(CE_AIBuildingNominationReceipt)=='function' then
        for _,bid in ipairs(previousLaterBuildingBids) do
            local receipt=readReceipt(CE_AIBuildingNominationReceipt,version,bid.player,bid.city,bid.building)
            if (tonumber(receipt:match('"comparisons":(%d+)')) or 0)>0
                or (tonumber(receipt:match('"queueComparisons":(%d+)')) or 0)>0 then
                print(string.format('CSC_AI_LATER_BUILDING_RECEIPT turn=%d version=%d player=%d city=%d building=%d %s',
                    turn,version,bid.player,bid.city,bid.building,receipt))
            end
        end
    end
    local repairStatus = bridge.RepairStatus()
    local repairLimit = bridge.RepairLimit(repairStatus)
    local exclusionStatus = bridge.ExclusionStatus()
    local exclusionLimit = exclusionStatus and exclusionStatus:match('"ready":1')
        and math.min(256, tonumber(exclusionStatus:match('"capacity":(%d+)')) or 0) or 0
    local ownershipStatus = bridge.OwnershipStatus()
    local ownershipLimit = bridge.OwnershipLimit(ownershipStatus)
    local declineStatus = bridge.DeclineStatus()
    local declineLimit = bridge.DeclineLimit(declineStatus)
    local ownershipScopes = {}
    -- Read exact scopes only after a reported acknowledgement. This avoids
    -- scanning every native scope merely to report zero each turn. The last
    -- publication is retained locally until its receipts have been consumed.
    if ownershipStatus and (tonumber(ownershipStatus:match('"acknowledged":(%d+)')) or 0)>0 then
        for _,scope in ipairs(previousOwnershipScopes) do
            local receipt=readReceipt(CE_AIDistrictPurchaseCompletionReceipt,version,scope.player,scope.city,scope.district)
            if (tonumber(receipt:match('"acknowledged":(%d+)')) or 0)>0 then
                print(string.format('CSC_AI_OWNERSHIP_RECEIPT turn=%d version=%d player=%d city=%d district=%d %s',
                    turn,version,scope.player,scope.city,scope.district,receipt))
            end
        end
    end
    local allowances, stageTwo = 0, {}
    for _, id in ipairs(players) do
        local playerWall,playerLuaClock=wallClock(),os.clock()
        local player = Players[id]
        local playerEntries={}
        local economy,playerUI=nil,ui
        if CSC_AI_EconomyAdapters then
            local ok,value,reason=pcall(CSC_AI_EconomyAdapters.Snapshot,player,placement,ui)
            if ok and value then economy=value;playerUI=economy.ui
            else
                -- A missing/failed economic quote must preserve the proven
                -- native/protection paths. It is explicit fallback, not a
                -- successful transaction forecast or a zero-value economy.
                print(string.format('CSC_AI_ECONOMY_UNAVAILABLE turn=%d player=%d reason=%s',turn,id,tostring(ok and reason or value)))
            end
        end
        if ownershipLimit>0 then
            -- O(cities * supported Quarters), no tile scan and no cached game
            -- pointers. The native executing tree supplies the chosen site.
            -- A founded Quarter no longer needs a purchase prerequisite scope.
            for _,city in player:GetCities():Members() do
                for _,profile in ipairs(placement.StageTwoProfiles()) do
                    if not city:GetDistricts():HasDistrict(profile.district.Index) then
                        ownershipScopes[#ownershipScopes+1]={player=id,city=city:GetID(),district=profile.district.Index}
                    end
                end
            end
        end
        -- Take one chain snapshot per player. Supply protection marks plots
        -- before placement plans run, so a customer bid cannot promote a site
        -- already flagged by this player's material deductions.
        local research=(materialTechLimit>0 or materialCivicLimit>0) and {} or nil
        local deductions, sites, bids, candidates, chains, threatened = placement.MaterialDeductions(player, protectBuilders,
            builderBidLimit, nominationLimit, playerUI.CanProduceItem, repairLimit > 0,economy,research)
        if economy then
            CSC_AI_EconomyAdapters.LaterStageInvestments(economy,research,bids,nominationLimit)
        end
        if economy and research then
            -- Ready Services, producer unlocks and material jobs share the
            -- native final-goal comparator. Merge by topic before applying
            -- CE's four-topic limit and let it choose the prerequisite step.
            CSC_AI_EconomyAdapters.ServiceResearch(economy,research)
        end
        local topics={}
        for _,offer in pairs(research or{})do
            local limit=offer.kind=='tech' and materialTechLimit or materialCivicLimit
            offer.kind=offer.kind=='tech' and 0 or 1
            offer.deltaQ8=math.min(limit,math.floor(offer.value))
            if offer.deltaQ8>0 then topics[#topics+1]=offer end
        end
        table.sort(topics,function(a,b)
            if a.value~=b.value then return a.value>b.value end
            if a.kind~=b.kind then return a.kind<b.kind end
            return a.index<b.index
        end)
        -- Four pending unlocks per empire are ample for the current buyers.
        -- Stable ordering keeps a busy empire from publishing marginal noise.
        for i=1,math.min(4,#topics)do materialResearch[#materialResearch+1]=topics[i] end
        local requests, workers, loan = placement.MaterialBuilderOffers(
            player, sites, playerUI, materialRequestLimit, materialFinishLimit, materialLoanEnabled)
        if loan then materialLoans[#materialLoans+1]=loan end
        for _,offer in ipairs(requests)do materialRequests[#materialRequests+1]=offer end
        for _,offer in ipairs(workers)do materialWorkers[#materialWorkers+1]=offer end
        for _, bid in ipairs(bids) do
            -- Older CE builds still deliver the ordinary building preference.
            -- Only a qualified queue caller can consume the separate value.
            if not queueNomination then bid.queueDelta=nil end
            nominations[#nominations + 1] = bid
        end
        for _, candidate in ipairs(candidates) do repairs[#repairs + 1] = candidate end
        for _, site in ipairs(threatened or {}) do exclusions[#exclusions + 1] = site end
        local protectedPlots = {}
        for _, entry in ipairs(deductions) do
            playerEntries[#playerEntries + 1] = entry
            protectedPlots[entry.plot] = true
        end
        local serviceSample,serviceValue,commitmentSample
        for _, site in ipairs(sites) do
            builderSites[#builderSites + 1] = site
            allowances = allowances + #site.improvements
            -- One representative value per player keeps the Service quote
            -- visible without recording every material job each turn.
            local value=site.ordinaryQ8 and site.jobValueQ8-site.ordinaryQ8
            if value and value>0 and (not serviceValue or value>serviceValue)then
                serviceSample,serviceValue=site,value
            end
            if site.commitment and site.deltaQ8>0 and (not commitmentSample or site.deltaQ8>commitmentSample.deltaQ8
                or site.deltaQ8==commitmentSample.deltaQ8 and site.plot<commitmentSample.plot) then
                commitmentSample=site
            end
        end
        if serviceSample then materialServices[#materialServices+1]=serviceSample end
        if commitmentSample then materialCommitments[#materialCommitments+1]=commitmentSample end
        if protectBuilders then
            for _, site in ipairs(placement.SupplierAcquisitionOffers(player, chains, playerUI, builderBidLimit)) do
                builderSites[#builderSites + 1] = site
                allowances = allowances + #site.improvements
            end
        end
        local deferFallback=economy and type(economy.CustomerOptions)=='function'
        if not deferFallback then
            addFallbackPlacements(player,chains,protectedPlots,playerUI,economy,playerEntries,turn,id)
        end
        if economy then
            -- Budget two full city rings' worth of cells, using the same optional
            -- admission capability as Quarter deferral. The budget per seat
            -- bounds the extra matrix and diagnostic work in a mature empire.
            if declineLimit>0 and CSC_AI_EconomyAdapters.ProspectiveConnectionsEnabled
                and CSC_AI_EconomyAdapters.FulfilledProviderDeclinesEnabled then
                economy.providerDeclineLimit=math.min(72,declineLimit)
            end
            local ok,replacement,counts=pcall(CSC_AI_EconomyAdapters.QuarterBids,economy,placement,protectedPlots,playerEntries,
                previousOffers and previousOffers.economy or{})
            if ok then
                playerEntries=replacement
                if ownershipLimit>0 and economy.planCustomerPurchases then
                    -- A purchased plot can become owned between publications.
                    -- Keep its city's district tree eligible to acknowledge
                    -- ownership until construction, replan or expiry. CE
                    -- verifies the actual retained target and purchasing city.
                    local scopes={}
                    local function include(city,district)
                        local key=city..':'..district
                        if not scopes[key] then
                            scopes[key]=true
                            ownershipScopes[#ownershipScopes+1]={player=id,city=city,district=district}
                        end
                    end
                    for _,bid in ipairs(replacement) do
                        if bid.customerPurchaseGold then
                            include(bid.city,bid.district)
                        end
                    end
                    for _,layout in pairs(economy.nextLayouts or {}) do
                        if layout.invoice>0 then include(layout.partnerCity,layout.partnerDistrict) end
                    end
                end
                if counts.managed then for _,profile in ipairs(placement.StageTwoProfiles())do
                    managedTypes[#managedTypes+1]={player=id,district=profile.district.Index,
                        fallbackQ8=CSC_AI_EconomyAdapters.DeferredQuarterQ8}
                end end
                print(string.format('CSC_AI_ECONOMY_PLAN turn=%d player=%d evaluated=%d final=%d unknown=%d streams=%d omissions=%d quotes=%d minQ8=%d maxQ8=%d buyerBlocked=%d carried=%d',
                    turn,id,counts.evaluated,counts.final,counts.unknown,counts.streams,counts.omissions,
                    economy.QuoteCount(),counts.min or 0,counts.max or 0,counts.buyerBlocked or 0,counts.carried or 0))
                -- Capacity counters are city/Quarter scopes, not tile counts;
                -- ready means a population slot, not full native admission.
                -- Full/unknown are observations, not reasons to suppress a
                -- valuable future bid before in-turn growth/native planning.
                print(string.format('CSC_AI_QUARTER_DEFERRALS turn=%d player=%d quality=%d economics=%d invoice=%d unknown=%d capacityReady=%d capacityFull=%d capacityUnknown=%d',
                    turn,id,counts.qualityDeferred or 0,counts.economicDeferred or 0,counts.invoiceDeferred or 0,counts.unknown or 0,
                    counts.capacityReady or 0,counts.capacityFull or 0,counts.capacityUnknown or 0))
            else
                print(string.format('CSC_AI_ECONOMY_FAILED turn=%d player=%d reason=%s',turn,id,tostring(replacement)))
                if deferFallback then
                    addFallbackPlacements(player,chains,protectedPlots,playerUI,economy,playerEntries,turn,id)
                end
            end
        end
        if wonderLimit>0 and maxWonderOfferQ8>0 and CSC_AI_EconomyAdapters then
            -- QuarterBids has reconciled the confirmed Quarter footprints for
            -- this packet. Keep them and the threatened suppliers available
            -- while weighing the Wonder's separate native placement offer.
            local wonderProtected={}
            for index in pairs(protectedPlots)do wonderProtected[index]=true end
            for _,site in ipairs(sites)do wonderProtected[site.plot]=true end
            for _,site in ipairs(threatened or{})do wonderProtected[site.plot]=true end
            local limit=math.min(128,wonderLimit-#wonderOffers)
            if limit>0 then
                local adapter=CSC_AI_EconomyAdapters
                local consider=adapter.AnchoredConnectionsEnabled or adapter.AnchoredConnectionAuditEnabled
                local query=consider and playerUI and playerUI.CanPlaceWonder
                local anchors=consider and economy and economy.chains or chains
                local intent=consider and economy and economy.intentFootprints
                for _,offer in ipairs(adapter.WonderOffers(player,anchors,wonderProtected,limit,maxWonderOfferQ8,query,intent))do
                    wonderOffers[#wonderOffers+1]=offer
                end
            end
        end
        for _,entry in ipairs(playerEntries)do entries[#entries+1]=entry end
        for _, chain in ipairs(chains or {}) do
            local key = chain.profile.key
            local totals = stageTwo[key] or {placed=0, complete=0, supplied=0, active=0}
            stageTwo[key] = totals
            totals.placed = totals.placed + 1
            if chain.complete then totals.complete = totals.complete + 1 end
            if chain.workingBase then totals.supplied = totals.supplied + 1 end
            if chain.active then totals.active = totals.active + 1 end
        end
        print(string.format('CSC_AI_PLAYER_PROCESSING turn=%d player=%d wallMicros=%d luaClockMicros=%d entries=%d',
            turn,id,elapsedMicros(playerWall,wallClock()),elapsedMicros(playerLuaClock,os.clock()),#playerEntries))
    end
    -- Retain structural protection first and the strongest positive Quarter
    -- investments next. Managed defaults cover omitted pairs: table pressure
    -- defers those investments rather than reviving an untouched native building
    -- premium. Other bounded lists keep their own all-or-nothing contracts.
    if #entries>capacity then
        print(string.format('CSC_AI_ECONOMY_CAPACITY_TRIM turn=%d entries=%d limit=%d managedTypes=%d',turn,#entries,capacity,#managedTypes))
    end
    table.sort(entries, publishBefore)
    local omitted = math.max(0, #entries - capacity)
    for i = #entries, capacity + 1, -1 do entries[i] = nil end
    -- Only retained, validated planner entries may request admission control.
    -- No-Base evidence is per-site; a neutral/potential site stays eligible.
    -- Stable packet ordering bounds scopes without a second map scan. Missing
    -- capability or overflow leaves the ordinary finite deductions in force.
    local declines, omittedDeclines = {}, 0
    for _,entry in ipairs(entries) do
        if entry.declineNoBase then
            if #declines < declineLimit then declines[#declines+1]=entry
            else omittedDeclines=omittedDeclines+1 end
        end
    end
    -- Use only alternate provider bids that survived trimming. Quarter
    -- deferrals keep their existing priority. Each exhausted city/type fits
    -- as a whole or waits for the next publication.
    for _,entry in ipairs(entries) do
        for _,scope in ipairs(entry.providerDeclines or {}) do
            if #scope<=declineLimit-#declines then
                for _,target in ipairs(scope) do declines[#declines+1]=target end
                print(string.format('CSC_AI_PROVIDER_DECLINE_PROPOSED turn=%d version=%d player=%d city=%d district=%d alternative=%d alternativePlot=%d sites=%d',
                    turn,version+1,entry.player,entry.city,scope[1].district,entry.district,entry.plot,#scope))
            else omittedDeclines=omittedDeclines+#scope end
        end
    end
    local width, height = Map.GetGridSize()
    -- Dropping part of a site's improvement allowlist can forbid a valid job.
    -- Send Builder, building and repair lists only when each fits as a whole.
    -- Plot exclusions can be trimmed independently, so keep the greatest risks.
    local publishRepairs = #repairs > 0 and #repairs <= repairLimit
    table.sort(exclusions, function(a, b)
        if a.cost ~= b.cost then return a.cost > b.cost end
        if a.player ~= b.player then return a.player < b.player end
        return a.plot < b.plot
    end)
    local omittedExclusions = math.max(0, #exclusions - exclusionLimit)
    for i = #exclusions, exclusionLimit + 1, -1 do exclusions[i] = nil end
    local accepted, message = bridge.Publish(version + 1, width, height, districtCount, players, entries,
        allowances <= capacity and builderSites or nil, protectWonders, protectHarvests, builderBidLimit,
        #nominations <= capacity and nominations or nil, nominationLimit, publishRepairs and repairs or nil, repairLimit,
        exclusions, ownershipLimit>0 and #ownershipScopes<=ownershipLimit and ownershipScopes or nil, ownershipLimit,
        declines,declineLimit,managedTypes,wonderOffers,materialResearch,
        allowances<=capacity and materialRequests or nil, allowances<=capacity and materialWorkers or nil,
        allowances<=capacity and materialLoans or nil)
    assert(accepted, message)
    if allowances<=capacity then
        for _,offer in ipairs(materialLoans)do
            print(string.format('CSC_AI_WORKER_LOAN_OFFER turn=%d version=%d player=%d city=%d plot=%d unit=%d',
                turn,version+1,offer.player,offer.city,offer.plot,offer.unit))
        end
    end
    previousLaterBuildingBids={}
    if #nominations<=capacity then
        for _,bid in ipairs(nominations)do
            if bid.stageReason then
                previousLaterBuildingBids[#previousLaterBuildingBids+1]=bid
                print(string.format('CSC_AI_LATER_BUILDING_OFFER turn=%d version=%d player=%d city=%d building=%d role=%s rawQ8=%d deltaQ8=%d',
                    turn,version+1,bid.player,bid.city,bid.building,bid.stageReason,bid.stageRawQ8,bid.delta))
            end
        end
    end
    for _,offer in ipairs(materialResearch)do
        local plots={};for plot in pairs(offer.jobs)do plots[#plots+1]=plot end;table.sort(plots)
        if #plots>0 then
            print(string.format('CSC_AI_MATERIAL_RESEARCH_OFFER turn=%d version=%d player=%d kind=%d index=%d deltaQ8=%d plots=%s',
                turn,version+1,offer.player,offer.kind,offer.index,offer.deltaQ8,table.concat(plots,',')))
        end
        if offer.serviceQ8 then
            print(string.format('CSC_AI_SERVICE_UNLOCK_OFFER turn=%d version=%d player=%d kind=%d index=%d serviceQ8=%d chains=%d deltaQ8=%d',
                turn,version+1,offer.player,offer.kind,offer.index,offer.serviceQ8,offer.serviceChains,offer.deltaQ8))
        end
        if offer.producerQ8 then
            print(string.format('CSC_AI_LATER_PRODUCER_RESEARCH_OFFER turn=%d version=%d player=%d kind=%d index=%d producerQ8=%d deltaQ8=%d',
                turn,version+1,offer.player,offer.kind,offer.index,offer.producerQ8,offer.deltaQ8))
        end
    end
    if allowances<=capacity then
        -- Only published preparation bids appear here. Join this exact
        -- city/plot/improvement to the native choice and physical work.
        for _,site in ipairs(builderSites)do
            local buyer=site.preparation
            if buyer then
                print(string.format('CSC_AI_MATERIAL_PREPARATION turn=%d version=%d player=%d builderCity=%d buyerCity=%d quarter=%d plot=%d improvement=%d class=%s buyer=%s eta=%d deltaQ8=%d',
                    turn,version+1,site.player,site.city,buyer.city,buyer.quarter,site.plot,site.improvements[1],buyer.kind,buyer.type,buyer.turns,site.deltaQ8))
            end
        end
        for _,site in ipairs(materialCommitments)do
            -- One published example per player and turn. Subsequent native
            -- reservations and work establish whether parallel bidding helped.
            local buyer=site.commitment
            print(string.format('CSC_AI_MATERIAL_COMMITTED_BUYER turn=%d version=%d player=%d builderCity=%d buyerCity=%d quarter=%d plot=%d improvement=%d class=%s buyer=%s eta=%d deltaQ8=%d',
                turn,version+1,site.player,site.city,buyer.city,buyer.quarter,site.plot,site.improvements[1],buyer.kind,buyer.type,buyer.turns,site.deltaQ8))
        end
        for _,site in ipairs(materialServices)do
            print(string.format('CSC_AI_MATERIAL_SERVICE_QUOTE turn=%d player=%d city=%d plot=%d ordinaryQ8=%d serviceQ8=%d improvementDeltaQ8=%d',
                turn,site.player,site.city,site.plot,site.ordinaryQ8,site.jobValueQ8-site.ordinaryQ8,site.deltaQ8))
        end
        for _,offer in ipairs(materialRequests)do
            -- The contingency flag describes the planner's workforce estimate.
            -- The native receipt still establishes whether the request used it.
            print(string.format('CSC_AI_MATERIAL_REQUEST_OFFER turn=%d version=%d player=%d city=%d plot=%d improvement=%d unit=%d deltaQ8=%d contingency=%d',
                turn,version+1,offer.player,offer.city,offer.plot,offer.improvement,offer.unit,offer.deltaQ8,offer.contingency and 1 or 0))
        end
        for _,offer in ipairs(materialWorkers)do
            -- A route was accepted into the packet. CE reports updated tree
            -- order separately, and the game log records the action taken.
            print(string.format('CSC_AI_MATERIAL_WORKER_OFFER turn=%d version=%d player=%d city=%d plot=%d improvement=%d unit=%d',
                turn,version+1,offer.player,offer.city,offer.plot,offer.improvement,offer.unit))
        end
    end
    if CSC_AI_EconomyAdapters and CSC_AI_EconomyAdapters.Committed then
        -- Only retained entries in this accepted packet renew known values.
        -- A failed publish or a one-turn carried quote cannot renew a plan.
        local ok,reason=pcall(CSC_AI_EconomyAdapters.Committed,entries)
        if not ok then print('CSC_AI_PLAN_MEMORY_UNAVAILABLE',turn,tostring(reason))end
    end
    print(string.format('CSC_AI_DECLINES turn=%d version=%d scopes=%d omitted=%d previous=%s',
        turn,version+1,#declines,omittedDeclines,declineStatus or 'unavailable; finite guidance retained'))
    -- These are committed improvement proposals, not buying or assignment
    -- receipts. Native candidate, payment and actual improvement are separate.
    if allowances <= capacity then
        for _, site in ipairs(builderSites) do
            if site.acquisition then
                print(string.format('CSC_AI_SUPPLIER_ACQUISITION_OFFER turn=%d version=%d player=%d city=%d quarter=%d plot=%d quote=%s deltaQ8=%d improvements=%s',
                    turn,version+1,site.player,site.city,site.quarter,site.plot,tostring(site.purchaseGold),
                    site.deltaQ8 or 0,table.concat(site.improvements,',')))
            end
        end
    end
    previousOwnershipScopes = #ownershipScopes<=ownershipLimit and ownershipScopes or {}
    if ownershipStatus then
        print(string.format('CSC_AI_OWNERSHIP_COMPLETION turn=%d scopes=%d omitted=%d previous=%s',turn,
            #previousOwnershipScopes,#ownershipScopes-#previousOwnershipScopes,ownershipStatus))
    elseif not reportedOwnershipUnavailable then
        print('CSC_AI_OWNERSHIP_COMPLETION capability unavailable; ordinary score guidance remains available')
        reportedOwnershipUnavailable=true
    end
    -- Chain totals describe the snapshot used to plan. The active column is
    -- a source-property read, while the native receipts describe score delivery.
    for key, totals in pairs(stageTwo) do
        print(string.format('CSC_AI_STAGE_TWO turn=%d key=%s placed=%d complete=%d supplied=%d active=%d',
            turn, key, totals.placed, totals.complete, totals.supplied, totals.active))
    end
    if samples and samples ~= '[]' then
        -- Civ clips long Lua log lines. CE sends a flat array of small
        -- numeric rows, so split it only at complete row boundaries.
        local chunk = {}
        local prefix = string.format('CSC_AI_BAKERS_DISTRICT_SAMPLES turn=%d previousVersion=%d samples=',
            turn, version)
        for row in samples:sub(2, -2):gmatch('%b[]') do
            chunk[#chunk + 1] = row
            if #chunk == 16 then
                print(prefix .. '[' .. table.concat(chunk, ',') .. ']')
                chunk = {}
            end
        end
        if #chunk > 0 then print(prefix .. '[' .. table.concat(chunk, ',') .. ']') end
    end
    local siteBids, weakSites, customerSites = 0, 0, 0
    -- Save the exact published identities for readback on the next boundary.
    -- Receipt caps limit logging work. They do not limit what CE receives.
    local tracked = {turn=turn,version=version + 1, customers={}, customerLand={}, buildings={}, frontier={},declines=declines,economy={},managed=managedTypes,
        connections={}}
    -- Each kind of connection cost gets four readbacks. The adapter also
    -- emits plannedSupply when a deposit needs protection. Start each kind
    -- at zero on first sight so a new policy can share this receipt path.
    local connectionReads={}
    for _, entry in ipairs(entries) do
        local connectionOrder=entry.connectionOrder
        local reads=connectionReads[connectionOrder] or 0
        if connectionOrder and reads<4 and type(CE_AIDistrictScoresReceipt)=='function'then
            tracked.connections[#tracked.connections+1]=entry
            connectionReads[connectionOrder]=reads+1
        end
        if entry.finalQ8~=nil then tracked.economy[#tracked.economy+1]=entry end
        if entry.weak then
            weakSites = weakSites + 1
        elseif entry.customer then
            customerSites = customerSites + 1
            -- Report only paid-site offers retained in the committed packet.
            -- A staged offer still needs a native write and a later purchase.
            if entry.customerPurchaseGold then
                print(string.format('CSC_AI_CUSTOMER_LAND_OFFER turn=%d player=%d city=%d district=%d plot=%d invoice=%d bidQ8=%d version=%d',
                    turn,entry.player,entry.city,entry.district,entry.plot,entry.customerPurchaseGold,entry.delta,version+1))
            end
            if type(CE_AIDistrictScoresReceipt) == 'function' then
                local receiptGroup = entry.customerPurchaseGold and tracked.customerLand or tracked.customers
                receiptGroup[#receiptGroup + 1] = entry
            end
        -- Complete Quarter values deliberately carry delta=0: CE replaces
        -- the native operand with finalQ8. Count/track that published value,
        -- otherwise the legacy additive-only diagnostic reports zero offers
        -- and drops frontier-specific receipts despite successful delivery.
        -- This bookkeeping changes no packet, score, request or game order.
        elseif (entry.finalQ8 or entry.delta) > 0 then
            siteBids = siteBids + 1
            if entry.frontier then
                -- Log only entries retained in the committed packet, not
                -- proposals omitted by its capacity. Publication still is
                -- distinct from CE consumption, native choice and purchase.
                print(string.format('CSC_AI_FRONTIER_OFFER turn=%d version=%d player=%d city=%d district=%d plot=%d adjacency=%.3f quote=%.3f deltaQ8=%d finalQ8=%s startingAdjacency=%.3f startingGold=%.3f grossGoldPaybackTurns=%.3f quarterReadyEstimate=%.3f',
                    turn,version+1,entry.player,entry.city,entry.district,entry.plot,
                    entry.adjacency,entry.purchaseGold,entry.delta,tostring(entry.finalQ8),
                    entry.startingAdjacency or 0,entry.startingGold or 0,
                    entry.startingGoldPaybackTurns or -1,entry.quarterReadyEstimate or -1))
                if type(CE_AIDistrictScoresReceipt) == 'function' then
                    tracked.frontier[#tracked.frontier + 1] = entry
                end
            end
        end
    end
    if type(CE_AIBuildingNominationReceipt) == 'function' and #nominations <= capacity then
        tracked.buildings = nominations
    end
    previousOffers = tracked
    print(string.format('CSC_AI_BAKERS_PLACEMENT turn=%d bids=%d weak=%d customer=%d',
        turn, siteBids, weakSites, customerSites))
    if builderStatus then
        print(string.format('CSC_AI_BAKERS_BUILDERS turn=%d allowances=%d previous=%s',
            turn, allowances <= capacity and allowances or 0, builderStatus))
    end
    if wonderStatus then
        print(string.format('CSC_AI_BAKERS_WONDERS turn=%d version=%d offers=%d previous=%s',
            turn,version+1,#wonderOffers,wonderStatus))
    end
    if harvestStatus then
        print(string.format('CSC_AI_BAKERS_HARVEST turn=%d previous=%s', turn, harvestStatus))
    end
    if nominationStatus then
        local publishedCount = #nominations <= capacity and #nominations or 0
        local preview = {}
        for i = 1, math.min(publishedCount, 8) do
            local bid = nominations[i]
            preview[i] = string.format('[%d,%d,%d,%d]', bid.player, bid.city, bid.building, bid.delta)
        end
        print(string.format('CSC_AI_BAKERS_NOMINATIONS turn=%d bids=%d preview=[%s] previous=%s',
            turn, publishedCount, table.concat(preview, ','), nominationStatus))
    end
    if repairStatus then
        print(string.format('CSC_AI_BAKERS_REPAIRS turn=%d candidates=%d previous=%s',
            turn, publishRepairs and #repairs or 0, repairStatus))
    end
    if exclusionStatus then
        print(string.format('CSC_AI_SUPPLIER_EXCLUSIONS turn=%d sites=%d omitted=%d previous=%s',
            turn, #exclusions, omittedExclusions, exclusionStatus))
    end
    print(string.format('CSC_AI_BAKERS_DISTRICTS turn=%d version=%d players=%d entries=%d omitted=%d previousMatched=%d previousChanged=%d seconds=%.4f',
        turn, version + 1, #players, #entries, omitted, matched, changed, os.clock() - started))
    return true
end

local function onBoundary()
    -- Startup and the load-screen event can fire on the same turn. Record the
    -- turn after a successful publication so a later event can retry when the
    -- UI read bridge was unavailable during startup.
    local turn = Game.GetCurrentGameTurn()
    if lastTurn == turn then return end
    local wallStarted,luaClockStarted=wallClock(),os.clock()
    local ok, published = pcall(refresh, turn)
    if ok and published then
        lastTurn = turn
    elseif not ok then
        bridge.Disable()
        print('CSC_AI_BAKERS_DISTRICTS_FAILED ' .. tostring(published))
    end
    -- Whole policy envelope: facts, model, receipts, all AI players, staging and
    -- continuity writes. Record failed/retried startup attempts too, so analysis
    -- can sum ACTUAL work per turn rather than average only successful packets.
    print(string.format('CSC_AI_PROCESSING turn=%d published=%d ok=%d wallMicros=%d luaClockMicros=%d',
        turn,published==true and 1 or 0,ok and 1 or 0,elapsedMicros(wallStarted,wallClock()),elapsedMicros(luaClockStarted,os.clock())))
end

if bridge.Available() then
    GameEvents.OnGameTurnStarted.Add(onBoundary)
    if Events.LoadScreenClose then Events.LoadScreenClose.Add(onBoundary) end
    onBoundary()
end
