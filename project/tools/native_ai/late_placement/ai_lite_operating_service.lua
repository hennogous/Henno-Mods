-- Customer-first Lite trial. An actual operating Service customer helps
-- order supplied Quarter footprints. The existing vocabulary still chooses
-- the stock SQL adjacency flags. This rank is local to the footprint search
-- and adds no citywide production preference or separate native score.
include('CSC_AI_EconomyFacts')
local serviceBuyers={}
for serviceType,service in pairs(CSC_AI_EconomyFacts.ServiceCatalogue().byService) do
    local quarter=GameInfo.Districts['DISTRICT_CSC_'..service.quarter..'_QUARTER']
    local stage=tonumber(service.stage)
    local navalExpiry
    for _,effect in ipairs(service.effects) do
        local era=effect.era and GameInfo.Eras[effect.era]
        if effect.kind=='NAVAL_PRODUCTION_PERCENT' and era then
            navalExpiry=math.max(navalExpiry or era.Index,era.Index)
        end
    end
    for _,effect in ipairs(service.effects) do
        local recipient=next(effect.subject.buildings)
        local buyer=recipient and GameInfo.Buildings[recipient]
        local host=buyer and GameInfo.Districts[buyer.PrereqDistrict]
        if quarter and stage and host and host.DistrictType~='DISTRICT_CITY_CENTER' and not effect.subject.wonder then
            local partners=serviceBuyers[quarter.Index] or {}
            serviceBuyers[quarter.Index]=partners
            local entries=partners[host.Index] or {}
            partners[host.Index]=entries
            entries[serviceType..':'..recipient]={building=buyer,stage=stage,expiry=navalExpiry}
        end
    end
end

local function operatingServiceStages(plot,entries,era)
    local ordinary,specialty={},{}
    for _,row in pairs(entries) do
        if not row.expiry or era<=row.expiry then
            local group=row.stage<4 and ordinary or specialty
            group[#group+1]=row
        end
    end
    -- Reuse the stock building reader's exact building location and pillage
    -- checks. It returns zero if the recipient district is still unfinished.
    return {base=#ordinary>0 and operatingBuyer(plot,ordinary)>0,
            specialty=#specialty>0 and operatingBuyer(plot,specialty)>0}
end

local beforeServiceCustomer=servicePolicy.partnerValue
function servicePolicy.partnerValue(candidate,profile,g,pid,city,snapshot)
    local prior=beforeServiceCustomer(candidate,profile,g,pid,city,snapshot)
    local fixture=operatingServiceFixture
    local turn=fixture and Game.GetCurrentGameTurn()
    if fixture and (pid~=fixture.player or city:GetID()~=fixture.city or turn<fixture.first or turn>fixture.last) then return prior end
    local plot=candidate.plot
    local hosts=serviceBuyers[profile.district.Index]
    if not hosts or #g.materials==0 or plot:GetResourceType()>=0 then return prior end
    local relevant=false
    for _,district in ipairs(g.districts) do
        if hosts[district] then relevant=true;break end
    end
    if not relevant then return prior end

    -- One city review can compare several sites around the same customer.
    -- The transient cache holds the operating states, including misses.
    snapshot.operatingServices=snapshot.operatingServices or {}
    local cache=snapshot.operatingServices[profile.district.Index] or {}
    snapshot.operatingServices[profile.district.Index]=cache
    local playerEra=Players[pid]:GetEra()
    local base,spec=false,false
    for direction=0,5 do
        local customer=Map.GetAdjacentPlot(plot:GetX(),plot:GetY(),direction)
        local entries=customer and hosts[customer:GetDistrictType()]
        if entries and customer:GetOwner()==pid then
            local index=customer:GetIndex()
            if not cache[index] then cache[index]=operatingServiceStages(customer,entries,playerEra) end
            base=base or cache[index].base
            spec=spec or cache[index].specialty
        end
    end
    if not base and not spec then return prior end
    local ring=inspectRing(plot,profile,pid,snapshot,true)
    if not base and ring.specWorking==0 and not ring.specJob then return prior end
    -- A working Base is one strong local siting factor. An actionable
    -- Builder job earns half because supply still has to be delivered.
    -- Stage 4 also needs a working or actionable Specialty supplier.
    local ready=ring.baseWorking>0 and (base or ring.specWorking>0)
    local available=ring.baseWorking>0 or ring.baseJob
    local premium=ready and 24 or (available and 12 or 0)
    if fixture and premium>0 then
        print('CSC_LITE_OPERATING_SERVICE_SITE',turn,pid,city:GetID(),plot:GetIndex(),premium)
    end
    return prior+premium
end
print('CSC_LITE_OPERATING_SERVICE_READY')
