-- Controller-only observation in RH_m028. The caller supplies the original
-- owner and city ID from the saved Quarter. Observe the Workshop's real
-- calculations once. Its K243 line records the final placement, including
-- reservations, displacement and sister-city adjustments applied afterwards.
local planner=RH_DPL
local originalCity=planner.City
local originalType=planner.TypeScore
local originalSite=planner.TileScore
local unpackResults=table.unpack or unpack
local function pack(...) return {n=select('#',...),...} end

planner.City=function(player,city,ctx,turn)
    local owner,id=player:GetID(),city:GetID()
    if not (observeAllTradeCities or (owner==observedOwner and id==observedCity) or
            (owner==otherOwner and city:GetName()==otherName)) then
        return originalCity(player,city,ctx,turn)
    end
    print('CSC_WORKSHOP_CUSTOMER_PASS',turn,owner,id)
    planner.TypeScore=function(context,row,cityFacts)
        local score=originalType(context,row,cityFacts)
        print('CSC_WORKSHOP_CUSTOMER_TYPE',turn,row.DistrictType,score,
            cityFacts and cityFacts.kept and cityFacts.kept.DistrictType or '-',owner,id)
        -- Read the cached profile handed to this actual comparison. A zero
        -- records that this player saw no ordinary future Quarter partner.
        local strong=context.prof and context.prof.strong
        if strong then
            local partners=strong[row.DistrictType] or strong[planner.BaseOf(row)] or {}
            local count=0
            for _,edge in ipairs(partners) do
                if edge.giver:match('^DISTRICT_CSC_.+_QUARTER$') then
                    count=count+1
                    print('CSC_WORKSHOP_QUARTER_PARTNER',turn,row.DistrictType,edge.giver,edge.gain,owner,id)
                end
            end
            if count==0 then print('CSC_WORKSHOP_QUARTER_PARTNER',turn,row.DistrictType,'-',0,owner,id) end
        end
        return score
    end
    planner.TileScore=function(p,c,context,survey,row,site)
        local score,adjacency,aux,extra,tags,cluster,work=originalSite(p,c,context,survey,row,site)
        if c:GetID()==id and p:GetID()==owner then
            print('CSC_WORKSHOP_CUSTOMER_SITE',turn,row.DistrictType,site.index,score,adjacency,cluster,work,owner,id)
            -- TileScore can also be consulted for hypothetical neighbours.
            -- Keep the live plot and adjustment breakdown for comparison
            -- with the actual K243 placement. Never repeat a scoring call.
            if observeAllTradeCities and site.plot then
                local plot=site.plot
                print('CSC_WORKSHOP_SITE_CONTEXT',turn,owner,id,row.DistrictType,site.index,
                    plot:GetOwner(),plot:GetResourceType(),plot:GetImprovementType(),
                    plot:GetDistrictType(),aux,extra,tags or '-')
            end
        end
        return score,adjacency,aux,extra,tags,cluster,work
    end
    -- Restore both functions even when the Workshop itself raises an error.
    -- Forward its results (including nils) or propagate that original error.
    local result=pack(pcall(originalCity,player,city,ctx,turn))
    planner.TypeScore,planner.TileScore=originalType,originalSite
    if not result[1] then error(result[2],0) end
    return unpackResults(result,2,result.n)
end
print('CSC_WORKSHOP_CUSTOMER_TRACE_READY',observedOwner,observedCity)
