-- Trial extension of Lite's supplier review. RHAI5 can found a district
-- after a city grows on the same turn that CSC last saw a full queue.
-- Prepare one existing -1 native terrain rule without waiting for a slot.
-- The rule must isolate a working last supplier and preserve a comparable
-- legal site. RHAI5 still decides which district to found and where.
function servicePolicy.rhai5CanPlanDistrict(city,pid,district)
    if not servicePolicy.nativeDistrictType(pid,district)
            or city:GetDistricts():HasDistrict(district.Index) then return false end
    local player=Players[pid]
    local tech=district.PrereqTech and GameInfo.Technologies[district.PrereqTech]
    local civic=district.PrereqCivic and GameInfo.Civics[district.PrereqCivic]
    return (not district.PrereqTech or tech and player:GetTechs():HasTech(tech.Index))
        and (not district.PrereqCivic or civic and player:GetCulture():HasCivic(civic.Index))
end

local function hasRhai5SafeAlternative(target,rows,ui,pid,cid,district)
    local current=ordinaryAdjacency(target,ui,pid,cid,district)
    if not current then return false end
    for _,row in ipairs(rows) do
        if row.owned and not row.threatened and row.site.plot:GetResourceType()<0 then
            local alternative=ordinaryAdjacency(row,ui,pid,cid,district)
            if alternative and noWorse(alternative,current) then return true end
        end
    end
    return false
end

function servicePolicy.rhai5SupplyGuard(city,pid,district,rows)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.GetDistrictAdjacency then return end
    -- Include frontier alternatives. A clue that hits another legal plot
    -- or an unseen ring cannot safely isolate the supplier.
    for _,row in ipairs(rows) do if not row.geometry.known then return end end
    local best
    for _,target in ipairs(rows) do
        if target.threatened and target.site.workingSupplierRisk then
            local cid=city:GetID()
            for clue,count in pairs(target.geometry.clues) do
                if count>=2 and clue:sub(1,8)=='TERRAIN_' then
                    local suffix=clue..'_AT_'..count
                    local rule='CSC_AI_GUARD_'..district.DistrictType..'__'..suffix
                    if (not best or suffix<best) and guardIds[DB.MakeHash(rule)] then
                        local isolated=true
                        for _,row in ipairs(rows) do
                            if row~=target and (row.geometry.clues[clue] or 0)>=count then
                                isolated=false
                                break
                            end
                        end
                        if isolated and hasRhai5SafeAlternative(target,rows,ui,pid,cid,district.Index) then
                            best=suffix
                        end
                    end
                end
            end
        end
    end
    return best
end
