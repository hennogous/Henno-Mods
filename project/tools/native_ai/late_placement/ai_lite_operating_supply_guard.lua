-- Candidate-only extension of the existing city review. The gameplay Service
-- catalogue identifies a producer, recipient and working input that a district
-- could sever. Native site selection receives at most one extra private point
-- of deduction per district, independent of the existing generic guard.
include('CSC_AI_EconomyFacts')
local serviceByQuarter,compiledEffects={},0
local serviceCatalogue=CSC_AI_EconomyFacts.ServiceCatalogue()
local buyerReplacements={}
for replacement,parent in pairs(serviceCatalogue.replacements) do
    local building=GameInfo.Buildings[replacement]
    if building then
        local variants=buyerReplacements[parent] or {}
        variants[#variants+1]=building
        buyerReplacements[parent]=variants
    end
end
for source,definitions in pairs(serviceCatalogue.byProducer) do
    local building=GameInfo.Buildings[source]
    local quarter=building and GameInfo.Districts[building.PrereqDistrict]
    if quarter then
        for _,definition in ipairs(definitions) do
            local recipient=next(definition.subject.buildings)
            local buyer=recipient and GameInfo.Buildings[recipient]
            local host=buyer and GameInfo.Districts[buyer.PrereqDistrict]
            local prefix='CLASS_CSC_'..definition.quarter
            local base=definition.owner.tags[prefix..'_BASE'] or 0
            local spec=definition.owner.tags[prefix..'_SPEC'] or 0
            local known=true
            for tag in pairs(definition.owner.tags) do
                if tag~=prefix..'_BASE' and tag~=prefix..'_SPEC' then known=false;break end
            end
            if definition.service and known and base+spec>0 and host and host.DistrictType~='DISTRICT_CITY_CENTER' then
                local rows=serviceByQuarter[quarter.Index] or {}
                local buyers={{building=buyer,stage=definition.stage}}
                for _,replacement in ipairs(buyerReplacements[recipient] or {}) do
                    buyers[#buyers+1]={building=replacement,stage=definition.stage}
                end
                rows[#rows+1]={definition=definition,buyers=buyers,base=base,spec=spec}
                serviceByQuarter[quarter.Index]=rows
                compiledEffects=compiledEffects+1
            end
        end
    end
end

local function researchReady(owner,player)
    for tech in pairs(owner.techs) do
        if not player:GetTechs():HasTech(GameInfo.Technologies[tech].Index) then return false end
    end
    for civic in pairs(owner.civics) do
        if not player:GetCulture():HasCivic(GameInfo.Civics[civic].Index) then return false end
    end
    return true
end

local function preservesActiveInput(row,quarter,producer,pid,ring,class)
    local effect=row.definition
    local minimum=row[class]
    local era=effect.era and GameInfo.Eras[effect.era]
    local player=Players[pid]
    if minimum==0 or ring[class..'Working']~=minimum or ring.baseWorking<row.base
            or ring.specWorking<row.spec or (era and player:GetEra()>era.Index)
            or producer:GetPopulation()<(effect.owner.population or 0)
            or not researchReady(effect.owner,player) then return false end
    local built=producer:GetBuildings()
    local source=GameInfo.Buildings[effect.source].Index
    if not built:HasBuilding(source) or built:IsPillaged(source)
            or built:GetBuildingLocation(source)~=quarter:GetIndex() then return false end
    for _,host in ipairs(ring.hosts) do
        local index=host:GetDistrictType()
        local kind=GameInfo.Districts[index]
        local parent=GameInfo.Districts[replacements[index]]
        local districts=effect.subject.districts
        if kind and (not next(districts) or districts[kind.DistrictType] or parent and districts[parent.DistrictType]) then
            local buyer=Cities.GetPlotPurchaseCity(host)
            if buyer and buyer:GetPopulation()>=(effect.subject.population or 0)
                    and operatingBuyer(host,row.buyers)>0 then return true end
        end
    end
    return false
end

function servicePolicy.operatingSupplierRisk(plot,quarter,profile,pid,ring,resource)
    local definitions=serviceByQuarter[profile.district.Index]
    if not definitions or plot:IsImprovementPillaged() then return false end
    local allowed=(validHosts[profile.district.Index] or {})[resource]
    if not allowed or not allowed[plot:GetImprovementType()] then return false end
    local producer=Cities.GetPlotPurchaseCity(quarter)
    local district=producer and producer:GetDistricts():GetDistrict(profile.district.Index)
    if not district or not district:IsComplete() or district:IsPillaged()
            or district:GetX()~=quarter:GetX() or district:GetY()~=quarter:GetY() then return false end
    for _,row in ipairs(definitions) do
        if (profile.resources[resource] and preservesActiveInput(row,quarter,producer,pid,ring,'base'))
                or (profile.specialty[resource] and preservesActiveInput(row,quarter,producer,pid,ring,'spec')) then
            return true
        end
    end
    return false
end

function servicePolicy.canProtectOperatingSupplier(city,pid,district,targets)
    if not servicePolicy.nativeDistrictType(pid,district) then return false end
    local player=Players[pid]
    local tech=district.PrereqTech and GameInfo.Technologies[district.PrereqTech]
    local civic=district.PrereqCivic and GameInfo.Civics[district.PrereqCivic]
    if (tech and not player:GetTechs():HasTech(tech.Index))
            or (civic and not player:GetCulture():HasCivic(civic.Index))
            or city:GetDistricts():HasDistrict(district.Index) then return false end
    for _,site in pairs(targets) do
        if site.operatingSupplierRisk and canSiteHost(site,district.Index,pid,city:GetID()) then return true end
    end
    return false
end

function servicePolicy.wakeSupplierCities(quarter,pid,wakeCity)
    if not quarter or quarter:GetOwner()~=pid then return end
    local index=quarter:GetDistrictType()
    local profile=profiles[index]
    if not profile or not serviceByQuarter[index] then return end
    -- One building or improvement event can change a neighboring city's
    -- district decision. Mark the owners of the six possible inputs as due.
    -- The ordinary urgent review still decides when to scan and revalidates
    -- the link, its material count and the current plot ownership.
    local seen={}
    for direction=0,5 do
        local plot=Map.GetAdjacentPlot(quarter:GetX(),quarter:GetY(),direction)
        if plot and plot:GetOwner()==pid then
            local resource=plot:GetResourceType()
            if profile.resources[resource] or profile.specialty[resource] then
                local city=Cities.GetPlotPurchaseCity(plot)
                local cid=city and city:GetID()
                if cid and not seen[cid] then
                    seen[cid]=true
                    wakeCity(city,'operating_supplier_changed')
                end
            end
        end
    end
end

local function matchesGuard(geometry,guard)
    if not guard then return false end
    local clue,threshold=guard:match('^(.-)_AT_(%d+)$')
    return (geometry.clues[clue or guard] or 0)>=(tonumber(threshold) or 1)
end

local function canSpareSupplier(target,rows,ui,pid,cid,district)
    local yields=ordinaryAdjacency(target,ui,pid,cid,district)
    if not yields then return false end
    for _,row in ipairs(rows) do
        if row.owned and not row.threatened and row.site.plot:GetResourceType()<0 then
            local other=ordinaryAdjacency(row,ui,pid,cid,district)
            if other and noWorse(other,yields) then return true end
        end
    end
    return false
end

function servicePolicy.operatingGuardClue(city,pid,host,rows,ordinaryGuard)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.GetDistrictAdjacency or not servicePolicy.nativeDistrictType(pid,host) then return end
    local best,bestPlot
    for _,row in ipairs(rows) do if not row.geometry.known then return end end
    for _,target in ipairs(rows) do
        local geo=target.geometry
        if target.site.operatingSupplierRisk and not matchesGuard(geo,ordinaryGuard)
                and canSpareSupplier(target,rows,ui,pid,city:GetID(),host.Index) then
            for clue,count in pairs(geo.clues) do
                local feature=clue:sub(1,8)=='FEATURE_' and GameInfo.Features[clue]
                local threshold=math.min(4,count)
                if threshold>=2 and feature and not flag(feature.NaturalWonder) then
                    local unique=true
                    for _,other in ipairs(rows) do
                        if other~=target and (other.geometry.clues[clue] or 0)>=threshold then unique=false;break end
                    end
                    local rule=clue..'_AT_'..threshold
                    if unique and (not best or rule<best) then best,bestPlot=rule,geo.index end
                end
            end
        end
    end
    return best,bestPlot
end

print('CSC_LITE_OPERATING_SUPPLY_READY',compiledEffects)
