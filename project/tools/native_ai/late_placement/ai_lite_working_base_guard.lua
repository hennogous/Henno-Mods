-- Fallback for a mapped customer site that would consume the last working
-- Base of a completed Quarter. The normal single-clue and terrain guards
-- get first refusal. This one reads the stock alternatives once per review
-- and publishes a one-point feature deduction through the same city slots.
local function safeSubstitutes(target,rows,ui,pid,cid,district)
    local yields=ordinaryAdjacency(target,ui,pid,cid,district)
    if not yields then return end
    local weaker,anchor={},false
    for _,row in ipairs(rows) do
        if not row.threatened then
            local alternative=ordinaryAdjacency(row,ui,pid,cid,district)
            if alternative then
                local dominates,strict=noWorse(yields,alternative)
                weaker[row.geometry.index]=dominates and strict
                -- An equally productive owned plot can keep both the
                -- ordinary district investment and the existing exchange.
                -- The destructive plot cannot supply its own new customer.
                if row.owned and noWorse(alternative,yields) then anchor=true end
            end
        end
    end
    if anchor then return weaker end
end

function servicePolicy.guardWorkingBase(city,pid,host,rows)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.GetDistrictAdjacency then return end
    for _,row in ipairs(rows) do
        if not row.geometry.known then return end
    end
    local best,fewest=nil,nil
    local cid=city:GetID()
    for _,target in ipairs(rows) do
        for quarter in pairs(target.site.workingBaseSuppliers or {}) do
            if partners[quarter] and partners[quarter][host.Index] then
                local weaker=safeSubstitutes(target,rows,ui,pid,cid,host.Index)
                if weaker then
                    for clue,threshold in pairs(target.geometry.clues) do
                        if threshold>=2 and clue:sub(1,8)=='FEATURE_' then
                            local collateral=thresholdCollateral(rows,clue,threshold,weaker)
                            local rule=clue..'_AT_'..threshold
                            -- Cover the threat with the least spill. Stable
                            -- modifier IDs settle equal choices across reloads.
                            if collateral and (not best or collateral<fewest or (collateral==fewest and rule<best)) then
                                best,fewest=rule,collateral
                            end
                        end
                    end
                end
                break
            end
        end
    end
    return best
end
