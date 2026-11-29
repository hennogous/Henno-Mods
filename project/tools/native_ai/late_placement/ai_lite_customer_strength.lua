-- AI Lite gives a customer site extra weight when a neighboring supplier can
-- trade as soon as the buyer is built. Ordinary citywide demand stays as it
-- was. The stock district scorer consumes the chosen private adjacency amount.
local sellers,stageByBuilding,standing={},{},{}
for row in GameInfo.CSC_QuarterFlowBuildings() do stageByBuilding[row.BuildingType]=row.Stage end
for row in GameInfo.CSC_BuildingTransactions() do
    local source=GameInfo.Buildings[row.SourceBuildingType]
    local buyer=GameInfo.Buildings[row.PartnerBuildingType]
    local stage=stageByBuilding[row.SourceBuildingType]
    if row.SpatialRule=='ADJACENT_OWNED' and stage and source and buyer then
        local quarter=GameInfo.Districts[source.PrereqDistrict]
        local host=GameInfo.Districts[buyer.PrereqDistrict]
        if quarter and host then
            sellers[quarter.Index]=sellers[quarter.Index] or {}
            local rows=sellers[quarter.Index][host.Index] or {}
            rows[source.Index]=stage
            sellers[quarter.Index][host.Index]=rows
        end
    end
end
for row in GameInfo.District_Adjacencies() do
    if row.YieldChangeId:sub(1,16)=='CSC_AI_CUSTOMER_' then
        local rule=GameInfo.Adjacency_YieldChanges[row.YieldChangeId]
        local q=GameInfo.Districts[rule.AdjacentDistrict]
        local h=GameInfo.Districts[row.DistrictType]
        if q and h then
            standing[h.Index]=standing[h.Index] or {}
            standing[h.Index][q.Index]=rule.YieldChange
        end
    end
end

local function readySeller(plot,profile,pid,snapshot,sources)
    local city=Cities.GetPlotPurchaseCity(plot)
    if not city then return false end
    local district=city:GetDistricts():GetDistrict(profile.district.Index)
    if not district or not district:IsComplete() or district:IsPillaged()
            or district:GetX()~=plot:GetX() or district:GetY()~=plot:GetY() then return false end
    local ring=inspectRing(plot,profile,pid,snapshot,false)
    if ring.baseWorking==0 then return false end
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    local queued=ui and ui.GetEconomyCityNumber and ui.GetEconomyCityNumber(pid,city:GetID(),'currentBuilding')
    local buildings=city:GetBuildings()
    for ix,stage in pairs(sources) do
        if stage<4 or ring.specWorking>0 then
            local operating=buildings:HasBuilding(ix) and not buildings:IsPillaged(ix)
                and buildings:GetBuildingLocation(ix)==plot:GetIndex()
            if operating or queued==ix then return true end
        end
    end
    return false
end

local function siteAllowance(plot,host,pid,snapshot,cache)
    local paid,ready=0,false
    for direction=0,5 do
        local q=Map.GetAdjacentPlot(plot:GetX(),plot:GetY(),direction)
        if q then
            -- Fog can hide a standing edge. Keep ordinary guidance until the
            -- potential premium and its headroom can be evaluated together.
            if not PlayersVisibility[pid]:IsRevealed(q:GetX(),q:GetY()) then return 1 end
            local ix=q:GetDistrictType()
            paid=paid+((standing[host] or {})[ix] or 0)
            local choices=sellers[ix]
            local sources=choices and (choices[host] or choices[replacements[host]])
            if sources and profiles[ix] and q:GetOwner()==pid then
                local at=q:GetIndex()
                if cache[at]==nil then cache[at]=readySeller(q,profiles[ix],pid,snapshot,sources) end
                ready=ready or cache[at]
            end
        end
    end
    return math.max(0,math.min(4-paid,ready and 3 or 1))
end

function servicePolicy.customerStrength(best,city,pid,snapshot)
    local host=GameInfo.Districts[best.host].Index
    local amount,seen,cache=3,false,{}
    -- The single spatial clue can match several suitable sites. All of them
    -- must justify the premium. customerCue has already excluded spill onto
    -- other legal owned or frontier sites, including uncertain frontier clues.
    for _,site in ipairs(snapshot.candidates) do
        local g=site.geometry
        if g and g.clues[best.clue] and site.plot:CanHaveDistrict(host,pid,city:GetID()) then
            seen=true
            amount=math.min(amount,siteAllowance(site.plot,host,pid,snapshot,cache))
        end
    end
    return seen and amount or 1
end
-- The replay can check this receipt before autoplay. Game policy consumes
-- only the named native city properties and the loaded gameplay tables.
print('CSC_LITE_CUSTOMER_STRENGTH_READY')
