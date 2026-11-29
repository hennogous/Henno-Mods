-- AI Lite reads stock city capacity on population changes. A full city one
-- citizen from another slot can prepare its spatial clues before Civ submits
-- a district contract. Stock still owns district admission and production.
do
    -- The scanner exposes a stock-only type filter shared with AI Full.
    -- It checks civilization replacements, exclusions and districts present;
    -- including it registers no AI turn handler or CE publisher.
    if not CSC_AI_FutureDistrictTypes then
        if not CSC_Adjacency then include('CSC_AdjacencyCore') end
        include('CSC_AI_AdjacencyScan')
    end
    local rule=GameInfo.GlobalParameters.DISTRICT_POPULATION_REQUIRED_PER
    local step=rule and tonumber(rule.Value)
    local function beforeSlot(c)
        return c and step and step>=1 and c.population and c.population>0
            and c.used==c.allowed and c.allowed==math.ceil(c.population/step)
            -- CitySupport uses -1 for a city that is not growing. A zero
            -- estimate can still be the imminent transition we want.
            and c.population%step==0 and c.turnsToGrowth and c.turnsToGrowth>=0
    end

    servicePolicy.isOneCitizenEarly=beforeSlot

    function servicePolicy.slotPopulationChange(city,c,wake)
        if not c or not c.used or not c.allowed or not c.population then return end
        -- Properties survive a save/load. A new owner starts from its own
        -- observed capacity. Duplicated stock notifications do no map work.
        local suffix='_'..city:GetOwner()
        local allowedKey='CSC_AI_LITE_LAST_ALLOWED'..suffix
        local earlyKey='CSC_AI_LITE_NEXT_SLOT'..suffix
        local previous=city:GetProperty(allowedKey)
        local wasEarly=city:GetProperty(earlyKey)
        local early=beforeSlot(c) and c.population or nil
        if previous~=c.allowed then city:SetProperty(allowedKey,c.allowed) end
        if early~=wasEarly then city:SetProperty(earlyKey,early) end
        if early and early~=wasEarly then
            wake(city,'one_citizen_before_slot')
        elseif c.used<c.allowed and (previous==nil or c.allowed>previous or wasEarly) then
            -- Refresh when native admission opens: a customer that previously
            -- received only a site clue can now justify a production preference.
            wake(city,'district_slot_open')
        elseif wasEarly and not early then
            wake(city,'district_slot_forecast_changed')
        end
    end

    function servicePolicy.earlyCustomer(city,pid,host,snapshot)
        if not flag(host.RequiresPopulation) then return false end
        if snapshot.beforeSlot==nil then
            local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
            local c=ui and ui.GetDistrictCapacity and ui.GetDistrictCapacity(pid,city:GetID())
            snapshot.beforeSlot=beforeSlot(c)==true
        end
        if not snapshot.beforeSlot then return false end
        local player=Players[pid]
        local tech=host.PrereqTech and GameInfo.Technologies[host.PrereqTech]
        local civic=host.PrereqCivic and GameInfo.Civics[host.PrereqCivic]
        if host.PrereqTech and (not tech or not player:GetTechs():HasTech(tech.Index)) then return false end
        if host.PrereqCivic and (not civic or not player:GetCulture():HasCivic(civic.Index)) then return false end
        if not snapshot.futureCustomerTypes then
            snapshot.futureCustomerTypes=CSC_AI_FutureDistrictTypes(pid,city,true) or {}
        end
        -- Each candidate footprint must still pass CanHaveDistrict, and our
        -- ordinary spill check covers the rest of the city's legal sites.
        return snapshot.futureCustomerTypes[host.Index]==true
    end
end
