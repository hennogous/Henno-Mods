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
                return not visibleResource(Players[pid],site.plot:GetResourceType(),snapshot.visibleResources)
            end
        end
        return false
    end
end
