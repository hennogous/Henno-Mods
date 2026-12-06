-- A stronger Quarter placement cue needs a viable chain layout. Compile the
-- mapped customer districts from the gameplay definitions, then test only
-- owned Quarter sites with two distinct material plots. This survey uses
-- native terrain legality and does not wait for a customer building or slot.
do
    local customersByQuarter = {}
    local function addCustomer(quarter, district)
        local customers = customersByQuarter[quarter] or {}
        customers[district] = true
        customersByQuarter[quarter] = customers
    end

    for quarter, roster in pairs(partners) do
        for district in pairs(roster) do addCustomer(quarter,district) end
    end
    for quarter, rows in pairs(investments) do
        for _, row in ipairs(rows) do
            if row.role=='customer' then addCustomer(quarter,row.host) end
        end
    end

    local futureByQuarter = {}
    for quarter, customers in pairs(customersByQuarter) do
        local future = {}
        for district in GameInfo.Districts() do
            if district.DistrictType~='DISTRICT_CITY_CENTER' and district.DistrictType~='DISTRICT_WONDER'
                    and (customers[district.Index] or customers[replacements[district.Index]]) then
                future[#future+1] = district
            end
        end
        table.sort(future,function(a,b) return a.Index<b.Index end)
        futureByQuarter[quarter] = future
    end

    local function availableCustomer(plot,pid,quarter,snapshot)
        -- A customer's legal plot can belong to a different friendly city.
        -- Hold the answer only for this survey, so footprint or ownership
        -- changes are visible before the next batch of native comparisons.
        snapshot.rhai5CustomerPlots = snapshot.rhai5CustomerPlots or {}
        local cache = snapshot.rhai5CustomerPlots[quarter] or {}
        snapshot.rhai5CustomerPlots[quarter] = cache
        local index = plot:GetIndex()
        if cache[index] ~= nil then return cache[index] end
        cache[index] = false
        if plot:GetOwner()~=pid or plot:GetDistrictType()>=0
                or visibleResource(Players[pid],plot:GetResourceType(),snapshot.visibleResources) then return false end
        local hostCity = Cities.GetPlotPurchaseCity(plot)
        if not hostCity or hostCity:GetOwner()~=pid then return false end
        local districts = hostCity:GetDistricts()
        for _, district in ipairs(futureByQuarter[quarter]) do
            if servicePolicy.nativeDistrictType(pid,district) and not districts:HasDistrict(district.Index)
                    and plot:CanHaveDistrict(district.Index,pid,hostCity:GetID()) then
                cache[index] = true
                break
            end
        end
        return cache[index]
    end

    function servicePolicy.rhai5MaterialCluster(site,profile,pid,snapshot)
        if site.baseCount==0 or site.baseCount==1 and not site.hasSpecialty then return false end
        local quarter = profile.district.Index
        local customers = customersByQuarter[quarter]
        if not customers or visibleResource(Players[pid],site.plot:GetResourceType(),snapshot.visibleResources) then
            return false
        end
        local materials = 0
        for _, deposit in ipairs(site.geometry.materials) do
            if profile.resources[deposit.id] or profile.specialty[deposit.id] then materials = materials+1 end
        end
        if materials<2 then return false end

        for _, district in ipairs(site.geometry.districts) do
            if customers[district] or customers[replacements[district]] then return true end
        end
        local x,y = site.plot:GetX(),site.plot:GetY()
        for direction=0,5 do
            local plot = Map.GetAdjacentPlot(x,y,direction)
            if plot and availableCustomer(plot,pid,quarter,snapshot) then return true end
        end
        return false
    end
end
