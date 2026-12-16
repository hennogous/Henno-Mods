-- Short replay only, in the gameplay census context. Record the supplier's potential
-- producers and their adjacent customers, including other cities.
-- A Farm can survive a placement while a damaged building stops trade.
-- Match these physical states to the independent Service effect census.
-- Solar Farm boost jobs can clear existing Farms before Satellites.
-- In Farm replays also record nearby alternatives, including empty land.
-- The native placement query tests the current tile as-is. It cannot
-- tell us which plots the Builder compared or could reach after clearing.
local previous={}
local function solarAlternatives(turn,origin)
    if not GameInfo.Improvements or not ImprovementBuilder then return end
    local solar=GameInfo.Improvements.IMPROVEMENT_SOLAR_FARM
    local farm=GameInfo.Improvements.IMPROVEMENT_FARM
    if not solar or not farm or not ImprovementBuilder.CanHaveImprovement then return end
    if not next(previous) and origin:GetImprovementType()~=farm.Index then return end
    local tech=GameInfo.Technologies[solar.PrereqTech]
    local ready=not tech or Players[surveyPlayer]:GetTechs():HasTech(tech.Index)
    -- One local circle, changed rows only. Include occupied sites so
    -- that a lost alternative cannot silently remain in the last census.
    for dx=-3,3 do
        for dy=-3,3 do
            local p=Map.GetPlotXYWithRangeCheck(origin:GetX(),origin:GetY(),dx,dy,3)
            if p then
                local ix=p:GetIndex()
                local owned=p:GetOwner()==surveyPlayer
                local allowed=owned and ImprovementBuilder.CanHaveImprovement(p,solar.Index,surveyPlayer)
                local state=table.concat({p:GetOwner(),p:GetTerrainType(),p:GetFeatureType(),
                    p:GetResourceType(),p:GetImprovementType(),p:GetDistrictType(),
                    tostring(ready),tostring(allowed)},',')
                if previous[ix]~=state and (owned or previous[ix]) then
                    print('CSC_TEST_SOLAR_SITE',turn,surveyPlayer,ix,state)
                    previous[ix]=owned and state or nil
                end
            end
        end
    end
end

local function watchPartners()
    local turn=Game.GetCurrentGameTurn()
    local origin=Map.GetPlotByIndex(trackedInput)
    local sites={}
    for _,q in ipairs(Map.GetAdjacentPlots(origin:GetX(),origin:GetY())) do
        if q:GetOwner()==surveyPlayer and q:GetDistrictType()>=0 then
            sites[q:GetIndex()]=true
            for _,p in ipairs(Map.GetAdjacentPlots(q:GetX(),q:GetY())) do
                if p:GetDistrictType()>=0 then sites[p:GetIndex()]=true end
            end
        end
    end
    for _,city in Players[surveyPlayer]:GetCities():Members() do
        local districts=city:GetDistricts()
        local localSites={}
        for i=0,districts:GetNumDistricts()-1 do
            local d=districts:GetDistrictByIndex(i)
            local plot=Map.GetPlot(d:GetX(),d:GetY()):GetIndex()
            if sites[plot] then
                localSites[plot]=true
                print('CSC_TEST_PARTNER_DISTRICT',turn,surveyPlayer,city:GetID(),plot,
                    GameInfo.Districts[d:GetType()].DistrictType,tostring(d:IsComplete()),tostring(d:IsPillaged()))
            end
        end
        if next(localSites) then
            local stock=city:GetBuildings()
            for row in GameInfo.Buildings() do
                if stock:HasBuilding(row.Index) then
                    local plot=stock:GetBuildingLocation(row.Index)
                    if localSites[plot] then
                        print('CSC_TEST_PARTNER_BUILDING',turn,surveyPlayer,city:GetID(),plot,
                            row.BuildingType,tostring(stock:IsPillaged(row.Index)))
                    end
                end
            end
        end
    end
    -- Keep the supply and damage records available even on game builds
    -- without the optional placement query in this Lua context.
    local ok,why=pcall(solarAlternatives,turn,origin)
    if not ok then print('CSC_TEST_SOLAR_ERROR',turn,tostring(why)) end
    print('CSC_TEST_PARTNERS_END',turn,trackedInput)
end
watchPartners()
GameEvents.OnGameTurnStarted.Add(watchPartners)
