-- Replay candidate. A city with one opening may already have published a
-- competitive customer site beside its own supplied Quarter. Compare that
-- opportunity with every plot helped by a proposed second Quarter cue.
-- The native AI retains all legal district, building and production choices.
local function getsQuarterLift(cue,g,frontier)
    local score=cue.floor and -g.neighbors or 0
    for _,rule in ipairs(cue.rules) do
        local sign,clue=rule:match('^([PN])_(.+)$')
        if not sign then return true end -- An unfamiliar rule could help.
        local n=g.clues[clue] or 0
        if sign=='P' then
            -- Bound an unseen neighbor generously. A frontier alternative
            -- can receive ANY_DISTRICT after purchase, but its deduction
            -- may be absent before purchase. Keep the larger possible lift.
            if clue~='RIVER' then n=n+g.unknown end
            score=score+6*n
        elseif not (frontier and clue=='ANY_DISTRICT') then score=score-6*n end
    end
    return score>0
end

local function marginalQuarterOffer(sites,profile,cue,customer)
    if not cue or not cue.target or not cue.rules or not cue.rules[1] then return false end
    for _,site in ipairs(sites.frontierAll or {}) do
        if getsQuarterLift(cue,site.geometry,true) then return false end
    end
    local mapped=partners[profile.district.Index] or {}
    local hosts=serviceHosts[profile.district.Index] or {}
    local terrain=landscape[profile.district.Index] or {}
    local seen=false
    for _,site in ipairs(sites) do
        if getsQuarterLift(cue,site.geometry,false) then
            seen=true
            if site.baseCount~=1 or site.hasSpecialty or site.customerRank>0 then return false end
            -- One new Hub can connect both Quarters. Where this exact
            -- customer cue already describes such a layout, keep both
            -- orders of construction available with their normal support.
            if customer then
                local host=customer.host.Index
                local family=replacements[host] or host
                if mapped[host] or mapped[family] or hosts[host] or hosts[family] then
                    for direction=0,5 do
                        local near=Map.GetAdjacentPlot(site.plot:GetX(),site.plot:GetY(),direction)
                        if near and near:GetIndex()==customer.target then return false end
                    end
                end
            end
            if (terrain.river or 0)*site.plot:GetRiverCrossingCount()>=1
                    or (terrain.hills or 0)>=1 and site.plot:IsHills() then return false end
            for _,index in ipairs(site.geometry.districts) do
                local family=replacements[index] or index
                if mapped[index] or mapped[family] or hosts[index] or hosts[family] then return false end
            end
        end
    end
    return seen
end

local function localCustomerForSlot(city,pid,snapshot)
    local best=snapshot.publishedCustomer
    if not best or not flag(best.host.RequiresPopulation) then return end
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if snapshot.customerCapacity==nil and ui and ui.GetDistrictCapacity then
        snapshot.customerCapacity=ui.GetDistrictCapacity(pid,city:GetID()) or false
    end
    local cap=snapshot.customerCapacity
    if not cap or not cap.allowed or not cap.used or cap.allowed<1
            or cap.allowed<cap.used or cap.allowed-cap.used>1 then return end
    local target=Map.GetPlotByIndex(best.target)
    if not target then return end
    local family=replacements[best.host.Index] or best.host.Index
    for direction=0,5 do
        local seller=Map.GetAdjacentPlot(target:GetX(),target:GetY(),direction)
        local ix=seller and seller:GetDistrictType()
        local stage=serviceHosts[ix] and (serviceHosts[ix][best.host.Index] or serviceHosts[ix][family])
        if stage and seller:GetOwner()==pid then
            local district=city:GetDistricts():GetDistrict(ix)
            if district and not district:IsPillaged() and district:GetX()==seller:GetX()
                    and district:GetY()==seller:GetY() then
                local ring=inspectRing(seller,profiles[ix],pid,snapshot,true)
                if (ring.baseWorking>0 or ring.baseJob) and
                        (stage<4 or ring.specWorking>0 or ring.specJob) then return best end
            end
        end
    end
end
