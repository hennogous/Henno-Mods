-- Short replay only, in the gameplay census context. Record the supplier's potential
-- producers and their adjacent customers, including other cities.
-- A Farm can survive a placement while a damaged building stops trade.
-- Match these physical states to the independent Service effect census.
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
    print('CSC_TEST_PARTNERS_END',turn,trackedInput)
end
watchPartners()
GameEvents.OnGameTurnStarted.Add(watchPartners)
