-- AI Lite uses a city-specific negative native adjacency to price the loss
-- of a last supplier. This includes raw deposits and suppliers owned by a
-- different city from their Quarter. The stock AI still rules on the bid.
local guardingDistricts,guardIds={},{}
local registered=0
for d in GameInfo.Districts() do
    -- The Quarter site planner owns its full vocabulary, including the poor-
    -- site floor. A second terrain writer can erase that floor on withdrawal.
    if flag(d.RequiresPlacement) and not profiles[d.Index]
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

-- This city may come from an older experimental save. Clear the legacy
-- negative records first, then reassert the Quarter records they could have
-- erased. The current review rebuilds the customer and supplier requests.
-- Fresh cities have no saved native signals to cycle.
function servicePolicy.reconcileDistrictSignals(city,center,ordered)
    local version='CSC_AI_LITE_ADJACENCY_OWNER_V1'
    if center:GetProperty(version)==1 then return end
    if center:GetProperty('CSC_AI_LOCAL_CUE_OWNER')~=nil or center:GetProperty(slot..'COUNT') then
        setGuards(city,center,{})
        clearCustomer(city,center)
        pairPolicy.restoreNativeCues(center,ordered)
    end
    center:SetProperty(version,1)
end

local function publishDistrictSignals(city,center,wanted,signal)
    -- Both catalogues use the same private yield. For these generated rules,
    -- the district and the typed clue identify the same native descriptor.
    -- The optional strength suffix changes Amount only. A last supplier
    -- takes precedence when it is also the target of a customer reward.
    if signal then
        local conflicting='CSC_AI_GUARD_'..signal.host..'__'..signal.clue
        for _,rule in ipairs(wanted) do
            if rule==conflicting then
                print('CSC_LITE_CUSTOMER_GUARD_CONFLICT',signal.turn,city:GetOwner(),
                      city:GetID(),signal.host,signal.clue)
                signal=nil
                break
            end
        end
    end
    local hash=signal and DB.MakeHash(signal.id)
    if center:GetProperty(customerHashKey)~=hash then clearCustomer(city,center) end
    -- Retire the old customer before replacing guards, then enable the
    -- customer's effective record. An unchanged choice keeps its native entry.
    setGuards(city,center,wanted)
    publishCustomer(city,center,signal)
end

local function threatened(city,pid,snapshot)
    -- Quarter selection and district protection consume the same inventory.
    -- The snapshot belongs to one city survey, so an annexation, improvement
    -- or harvest is reflected the next time this city is reviewed.
    if snapshot.lastSupplierSites then return snapshot.lastSupplierSites end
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
    snapshot.lastSupplierSites=targets
    return targets
end
servicePolicy.lastSupplierSites=threatened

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
    publishDistrictSignals(city,center,wanted,snapshot.customerSignal)
end
-- Startup receipt distinguishes an installed policy from an eligible city
-- actually activating a deduction during the game.
print('CSC_LITE_SUPPLY_READY',registered,#guardingDistricts)
