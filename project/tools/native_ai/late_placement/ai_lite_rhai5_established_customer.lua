-- Optional comparison against the material-cluster trial. A single Base can
-- support a Service when the customer district is already in place. Extend
-- eligibility for the existing capped native cue before the Builder or
-- producer finishes. Use the same signed clues and frontier checks.
do
    local hostsByQuarter = {}
    for quarter, rows in pairs(investments) do
        local hosts = {}
        for _, row in ipairs(rows) do
            local host = GameInfo.Districts[row.host]
            -- Every city has a City Center. This arm tests investment in a
            -- separate customer district. A generic Wonder district also
            -- needs the individual Wonder's identity to establish a buyer.
            if row.role=='customer' and host and host.DistrictType~='DISTRICT_CITY_CENTER'
                    and host.DistrictType~='DISTRICT_WONDER' then
                hosts[row.host] = true
            end
        end
        hostsByQuarter[quarter] = hosts
    end

    local cluster = servicePolicy.rhai5MaterialCluster
    function servicePolicy.rhai5MaterialCluster(site,profile,pid,snapshot)
        if cluster(site,profile,pid,snapshot) then return true end
        if site.baseCount==0 then return false end
        local hosts = hostsByQuarter[profile.district.Index]
        if not hosts then return false end
        for _, district in ipairs(site.geometry.districts) do
            if hosts[district] or hosts[replacements[district]] then
                -- geometry.districts contains only friendly adjacent hosts.
                -- Keep resource deposits on the proposed Quarter tile free.
                if visibleResource(Players[pid],site.plot:GetResourceType(),snapshot.visibleResources) then return false end
                -- Diagnostic only. This survey row exists for one review. Mark
                -- a site only when the ordinary material-cluster rule missed it.
                site.establishedCustomerOnly = true
                return true
            end
        end
        return false
    end

    -- Both policies can publish +6. Identify the selected footprint so the
    -- matched replay can tell when the established customer made a difference.
    -- Read only rows already evaluated for this city, including on cache hits.
    local choose = pairPolicy.choose
    function pairPolicy.choose(sites,city,pid,profile,turn)
        local cue = choose(sites,city,pid,profile,turn)
        if cue.gain==6 then
            for _, site in ipairs(sites) do
                if site.geometry.index==cue.target and site.establishedCustomerOnly then
                    print('CSC_RHAI5_HOST_LAYOUT',turn,pid,city:GetID(),profile.district.DistrictType,cue.target)
                    break
                end
            end
        end
        return cue
    end
end
