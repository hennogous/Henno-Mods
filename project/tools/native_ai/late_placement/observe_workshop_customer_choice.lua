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
    if player:GetID()~=observedOwner or city:GetID()~=observedCity then
        return originalCity(player,city,ctx,turn)
    end
    print('CSC_WORKSHOP_CUSTOMER_PASS',turn,observedOwner,observedCity)
    planner.TypeScore=function(context,row,cityFacts)
        local score=originalType(context,row,cityFacts)
        print('CSC_WORKSHOP_CUSTOMER_TYPE',turn,row.DistrictType,score,
            cityFacts and cityFacts.kept and cityFacts.kept.DistrictType or '-')
        return score
    end
    planner.TileScore=function(p,c,context,survey,row,site)
        local score,adjacency,aux,extra,tags,cluster,work=originalSite(p,c,context,survey,row,site)
        if c:GetID()==observedCity and p:GetID()==observedOwner then
            print('CSC_WORKSHOP_CUSTOMER_SITE',turn,row.DistrictType,site.index,score,adjacency)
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
