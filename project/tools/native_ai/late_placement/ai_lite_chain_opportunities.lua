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
