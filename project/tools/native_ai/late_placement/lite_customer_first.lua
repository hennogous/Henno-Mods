-- Controller-only sequencing trial. The named replay scopes this to one
-- opportunity. The eligibility test itself uses only the city's live plan.
-- Never weaken a Quarter serving an existing buyer or a working supplier.
local function customerFirstWindow(city,pid,snapshot,plans)
    local pair=snapshot.chosenExchange
    local actual=snapshot.actualCustomer
    if not pair or pair.step~='layout' or plans[pair.quarter]~=pair.source
            or not actual or actual.host~=pair.host or actual.plot~=pair.target then return end
    local rings=snapshot.supplierRings and snapshot.supplierRings[pair.quarter]
    local ring=rings and rings[pair.source]
    if not ring or not ring.baseJob or ring.baseWorking>0 then return end
    local buyers=buyerByHost[pair.quarter] or {}
    for _,plot in ipairs(ring.hosts) do
        local ix=plot:GetDistrictType()
        if operatingBuyer(plot,buyers[ix])>0 or
                (replacements[ix] and operatingBuyer(plot,buyers[replacements[ix]])>0) then return end
    end
    local cap=snapshot.customerCapacity
    if cap==nil then
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        cap=ui and ui.GetDistrictCapacity and ui.GetDistrictCapacity(pid,city:GetID())
    end
    if not cap or not cap.used or not cap.allowed
            or cap.used>cap.allowed or cap.allowed-cap.used>=2 then return end
    return pair,cap
end
