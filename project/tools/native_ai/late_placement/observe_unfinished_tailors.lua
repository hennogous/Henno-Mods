-- Controller-only matched replay from turn 145. Atzcapotzalco already owns
-- this unfinished Tailors and its working Flax. Test whether a private
-- potential yield on the future Workshop reaches district construction.
-- Both arms observe the same city. Only the treatment opens the existing
-- city modifier, from load until the Quarter is complete or supply is lost.
local treatment = __TREATMENT__
local quarter = assert(GameInfo.Districts.DISTRICT_CSC_TAILORS_QUARTER)
local workshop = assert(GameInfo.Buildings.BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP)
local resource = assert(GameInfo.Resources.RESOURCE_CSC_FLAX)
local rule = 'CSC_AI_READY_'..workshop.BuildingType
assert(GameInfo.Modifiers[rule])
local opened = false
local function inspect()
    local turn = Game.GetCurrentGameTurn()
    local plot = Map.GetPlotByIndex(1328)
    local supplier = Map.GetPlotByIndex(1402)
    local city = Cities.GetPlotPurchaseCity(plot)
    if not city or city:GetOwner()~=3 or city:GetName()~='LOC_CITY_NAME_ATZCAPOTZALCO' then return end
    local district = city:GetDistricts():GetDistrict(quarter.Index)
    local center = Map.GetPlot(city:GetX(),city:GetY())
    local working = supplier:GetOwner()==3 and supplier:GetResourceType()==resource.Index
        and supplier:GetImprovementType()>=0 and not supplier:IsImprovementPillaged()
    local eligible = turn<165 and district and district:GetX()==plot:GetX() and district:GetY()==plot:GetY()
        and not district:IsComplete() and working and not city:GetBuildings():HasBuilding(workshop.Index)
    if treatment and eligible then
        if city:GetProperty(rule..'_BOUND')~=1 then
            city:AttachModifierByID(rule)
            city:SetProperty(rule..'_BOUND',1)
        end
        center:SetProperty(rule,1)
        opened=true
    elseif opened then
        -- The ordinary policy may independently want this Workshop after
        -- completion. Leave its normal property lifecycle in control then.
        if center:GetProperty('CSC_AI_LITE_READY_BUILDING')~=workshop.BuildingType then
            center:SetProperty(rule,0)
        end
        opened=false
    end
    print('CSC_RHAI_UNFINISHED',turn,plot:GetIndex(),tostring(working),
        tostring(district and district:IsComplete()),center:GetProperty(rule) or 0)
end
assert(Game.GetCurrentGameTurn()==145)
inspect()
GameEvents.OnGameTurnStarted.Add(inspect)
print('CSC_RHAI_UNFINISHED_READY')
