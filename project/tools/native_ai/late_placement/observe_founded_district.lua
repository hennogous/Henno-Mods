-- Passive UI survey of one existing foundation in a short saved replay.
-- The native city-build and behavior-tree logs carry request IDs and values.
-- Join those records to the city's resume legality, queue and real progress
-- here. Reading the production panel's recommendation cache issues no order.
local plot=assert(Map.GetPlotByIndex(CSC_OBSERVED_FOUNDATION_PLOT))
local districtType=assert(GameInfo.Districts[plot:GetDistrictType()])
local owner=plot:GetOwner()
local initialCity=assert(Cities.GetPlotPurchaseCity(plot))
local cid=initialCity:GetID()
local params={
    [CityOperationTypes.PARAM_DISTRICT_TYPE]=districtType.Hash,
    [CityOperationTypes.PARAM_INSERT_MODE]=CityOperationTypes.VALUE_REPLACE_AT,
    [CityOperationTypes.PARAM_QUEUE_DESTINATION_LOCATION]=0,
}
local quarterYield=GameInfo.Yields.YIELD_CSC_AI_PLACEMENT
local customerYield=GameInfo.Yields.YIELD_CSC_AI_CUSTOMER_SITE
local names={}
for _,kind in ipairs({'Building','Unit','District','Project'}) do
    for row in GameInfo[kind..'s']() do names[row.Hash]=row[kind..'Type'] end
end
local function inspect()
    local turn=Game.GetCurrentGameTurn()
    local city=Cities.GetPlotPurchaseCity(plot)
    if not city or city:GetOwner()~=owner or city:GetID()~=cid or plot:GetDistrictType()~=districtType.Index then
        print('CSC_FOUNDATION_CHANGED',turn,plot:GetIndex())
        return
    end
    local district=city:GetDistricts():GetDistrict(districtType.Index)
    local queue=city:GetBuildQueue()
    local item=queue:GetCurrentProductionTypeHash()
    -- Firaxis' production panel resumes a placed district by district hash,
    -- without the coordinates used to start a new foundation. Check whether
    -- it could be the current item, the panel's ordinary single-item mode.
    local canResume=CityManager.CanStartOperation(city,CityOperationTypes.BUILD,params,true)
    local canProduce=queue:CanProduce(districtType.Hash,false,true)
    local function preview(yield)
        return yield and plot:GetAdjacencyYield(owner,cid,districtType.Index,yield.Index)
    end
    print('CSC_FOUNDATION_QUEUE',turn,owner,cid,city:GetName(),plot:GetIndex(),districtType.DistrictType,
        tostring(district and district:IsComplete()),tostring(queue:HasBeenPlaced(districtType.Hash)),
        tostring(canProduce),tostring(canResume),queue:GetDistrictProgress(districtType.Index),
        queue:GetDistrictCost(districtType.Index),names[item] or tostring(item),
        tostring(preview(quarterYield)),tostring(preview(customerYield)))
    for rank,tip in ipairs(city:GetCityAI():GetBuildRecommendations() or {}) do
        print('CSC_FOUNDATION_TIP',turn,plot:GetIndex(),rank,names[tip.BuildItemHash] or tip.BuildItemHash,tip.BuildItemScore)
    end
end
local function sample()
    local ok,reason=pcall(inspect)
    if not ok then print('CSC_FOUNDATION_SURVEY_FAULT',Game.GetCurrentGameTurn(),tostring(reason)) end
end
sample()
Events.TurnBegin.Add(sample)
print('CSC_FOUNDATION_SURVEY_READY')
