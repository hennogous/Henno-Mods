-- Short replay only. Test whether a missing customer building can make
-- its prerequisite district a candidate for this city. Reuse the shipped
-- private-yield rule. Change no other city's preferences or site clues.
local district=assert(GameInfo.Districts[kind])
local b=assert(GameInfo.Buildings[buyer])
local city=assert(CityManager.GetCity(pid,cid))
local target=assert(Map.GetPlotByIndex(plot))
local center=Map.GetPlot(city:GetX(),city:GetY())
local rule='CSC_AI_READY_'..buyer
assert(b.PrereqDistrict==kind and GameInfo.Modifiers[rule])
assert(not Players[pid]:IsHuman() and Game:GetProperty('CSC_AI_OriginalHuman_'..pid)==0)
assert(not city:GetDistricts():HasDistrict(district.Index) and not city:GetBuildings():HasBuilding(b.Index))
assert(target:GetOwner()==pid and target:GetDistrictType()<0)
assert((center:GetProperty(rule) or 0)==0)
if enabled then
    if city:GetProperty(rule..'_BOUND')~=1 then
        city:AttachModifierByID(rule)
        city:SetProperty(rule..'_BOUND',1)
    end
    center:SetProperty(rule,1)
    -- Once a foundation exists, ordinary production guidance owns the buyer.
    -- Never clear a grade that the city has independently acquired.
    local active=true
    local function release()
        if not active then return end
        local current=CityManager.GetCity(pid,cid)
        if current and target:GetOwner()==pid and target:GetDistrictType()<0
                and not current:GetDistricts():HasDistrict(district.Index) then return end
        active=false
        if center:GetProperty('CSC_AI_LITE_READY_BUILDING')~=buyer
                and center:GetProperty('CSC_AI_LITE_SECOND_READY_BUILDING')~=buyer
                and center:GetProperty(rule)==1 then center:SetProperty(rule,0) end
    end
    GameEvents.OnGameTurnStarted.Add(function()
        local ok,err=pcall(release)
        if not ok then print('CSC_BUYER_TRIAL_FAULT',tostring(err)) end
    end)
end
print('CSC_BUYER_TRIAL_READY',pid,cid,kind,buyer,tostring(enabled))
