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
    local protected=servicePolicy and servicePolicy.lastSupplierSites
        and servicePolicy.lastSupplierSites(city,player,snapshot)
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
                lastSupplier=protected and protected[candidate.index]~=nil,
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
