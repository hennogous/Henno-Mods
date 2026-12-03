-- Optional stock fallback for an ordinary customer about to consume a
-- mapped supplier. Reuse the guard survey. Compare real adjacency only
-- when the original one-match clue cannot protect that choice.
local ordinaryYields={'YIELD_FOOD','YIELD_PRODUCTION','YIELD_GOLD','YIELD_SCIENCE','YIELD_CULTURE','YIELD_FAITH'}

local function noWorse(left,right)
    local stronger=false
    for _,yieldType in ipairs(ordinaryYields) do
        local a,b=left[yieldType],right[yieldType]
        if a<b then return false,false end
        if a>b then stronger=true end
    end
    return true,stronger
end

local function ordinaryAdjacency(row,ui,pid,cid,district)
    if row.ordinaryAdjacency==nil then
        local read=ui.GetDistrictAdjacency(pid,cid,row.geometry.index,district)
        row.ordinaryAdjacency=false
        if read and read.available and read.plotDistrict and read.plotDistrict<0 and read.yields then
            local projected=read.yields
            for _,yieldType in ipairs(ordinaryYields) do
                if type(projected[yieldType])~='number' then return end
            end
            row.ordinaryAdjacency=projected
        end
    end
    return row.ordinaryAdjacency
end

local function joinsPreservedQuarter(site,suppliers,host)
    local x,y=site.plot:GetX(),site.plot:GetY()
    for direction=0,5 do
        local q=Map.GetAdjacentPlot(x,y,direction)
        local quarter=q and suppliers[q:GetIndex()]
        if quarter and partners[quarter] and partners[quarter][host] then return true end
    end
    return false
end

local function weaknessAgainst(target,rows,ui,pid,cid,district)
    local yields=ordinaryAdjacency(target,ui,pid,cid,district)
    if not yields then return end
    local weaker,anchor={},false
    for _,row in ipairs(rows) do
        if not row.threatened then
            local alternative=ordinaryAdjacency(row,ui,pid,cid,district)
            if alternative then
                local dominates,strict=noWorse(yields,alternative)
                weaker[row.geometry.index]=dominates and strict
                if row.owned and noWorse(alternative,yields)
                        and joinsPreservedQuarter(row.site,target.site.suppliers,district) then
                    anchor=true
                end
            end
        end
    end
    if anchor then return weaker end
end

local function thresholdCollateral(rows,clue,threshold,weaker)
    local collateral=0
    for _,row in ipairs(rows) do
        local count=row.geometry.clues[clue] or 0
        -- With Amount -1 stock uses signed integer division. Cap the
        -- effect at one on every surveyed plot, including weaker rivals.
        if count>=2*threshold then return end
        if not row.threatened and count>=threshold then
            if not weaker[row.geometry.index] then return end
            collateral=collateral+1
        end
    end
    return collateral
end

function servicePolicy.guardThreshold(city,pid,host,rows)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.GetDistrictAdjacency then return end
    for _,row in ipairs(rows) do
        -- A hidden neighbor could make a rival reach any terrain threshold.
        if not row.geometry.known then return end
    end
    local best,fewest=nil,nil
    local cid=city:GetID()
    for _,target in ipairs(rows) do
        local mapped=false
        for _,quarter in pairs(target.site.suppliers or {}) do
            if partners[quarter] and partners[quarter][host.Index] then mapped=true;break end
        end
        if target.threatened and mapped then
            local weaker=weaknessAgainst(target,rows,ui,pid,cid,host.Index)
            if weaker then
                for clue,threshold in pairs(target.geometry.clues) do
                    if threshold>=2 and clue:sub(1,8)=='TERRAIN_' then
                        local collateral=thresholdCollateral(rows,clue,threshold,weaker)
                        local rule=clue..'_AT_'..threshold
                        if collateral and (not best or collateral<fewest or (collateral==fewest and rule<best)) then
                            best,fewest=rule,collateral
                        end
                    end
                end
            end
        end
    end
    return best
end
