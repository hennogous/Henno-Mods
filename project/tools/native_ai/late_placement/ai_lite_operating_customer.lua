-- AI Lite can describe several supplied Quarter sites to the district AI.
-- Rank a footprint a little higher if a mapped buyer already operates next
-- door. Only the local site ordering changes. The normal adjacency selector
-- still determines whether it can safely express that choice to Civ.
local buyerByHost={}
for quarter,rows in pairs(investments) do
    local hosts={}
    buyerByHost[quarter]=hosts
    for _,r in ipairs(rows) do
        if r.role=='customer' and r.stage<=3 then
            hosts[r.host]=hosts[r.host] or {}
            table.insert(hosts[r.host],r)
        end
    end
end

local function operatingBuyer(plot,rows)
    local city=Cities.GetPlotPurchaseCity(plot)
    if not city then return 0 end
    local district=city:GetDistricts():GetDistrict(plot:GetDistrictType())
    if not district or not district:IsComplete() or district:IsPillaged() then return 0 end
    if district:GetX()~=plot:GetX() or district:GetY()~=plot:GetY() then return 0 end
    local buildings=city:GetBuildings()
    local best=0
    for _,row in ipairs(rows or {}) do
        local ix=row.building.Index
        if buildings:HasBuilding(ix) and not buildings:IsPillaged(ix)
                and buildings:GetBuildingLocation(ix)==plot:GetIndex() then
            -- A functioning buyer breaks close layout ties. Both bands are
            -- below the existing 24 points for an already working Base.
            -- Multiple replacements or hosts sharing one layout count once.
            best=math.max(best,row.stage==2 and 12 or 8)
        end
    end
    return best
end

local beforeOperatingBuyer=servicePolicy.partnerValue
function servicePolicy.partnerValue(candidate,profile,g,pid,city,snapshot)
    local prior=beforeOperatingBuyer(candidate,profile,g,pid,city,snapshot)
    if #g.districts==0 then return prior end
    local quarter=profile.district.Index
    local hosts=buyerByHost[quarter]
    if not hosts then return prior end
    local matches=false
    for _,d in ipairs(g.districts) do
        if hosts[d] or hosts[replacements[d]] then matches=true;break end
    end
    if not matches then return prior end
    local supplied=false
    for _,m in ipairs(g.materials) do
        if profile.resources[m.id] then supplied=true;break end
    end
    if not supplied then return prior end
    -- Several candidate sites can border the same district. Cache positive
    -- and zero values for one city survey, keyed by Quarter and plot. A new
    -- review reads new buildings, pillage and owners.
    snapshot.operatingBuyers=snapshot.operatingBuyers or {}
    local cache=snapshot.operatingBuyers[quarter] or {}
    snapshot.operatingBuyers[quarter]=cache
    local best=0
    for i=0,5 do
        local plot=Map.GetAdjacentPlot(candidate.plot:GetX(),candidate.plot:GetY(),i)
        if plot and plot:GetOwner()==pid then
            local kind=plot:GetDistrictType()
            local normal=replacements[kind]
            if hosts[kind] or hosts[normal] then
                local index=plot:GetIndex()
                if cache[index]==nil then
                    cache[index]=operatingBuyer(plot,hosts[kind] or hosts[normal])
                    if hosts[kind] and normal and normal~=kind and hosts[normal] then
                        cache[index]=math.max(cache[index],operatingBuyer(plot,hosts[normal]))
                    end
                end
                best=math.max(best,cache[index])
            end
        end
    end
    return prior+best
end
