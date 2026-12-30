-- Gameplay only. All milestones use the same persistent per-major record.
include("CSC_MomentTypes");

function CSC_AwardQuarterMoment(quarter, city, x, y)
    local playerID = city:GetOwner();
    local player = Players[playerID];
    local definition = GameInfo.Moments[quarter.Moment];
    if not definition or not player or not player:IsMajor() or player:GetProperty(quarter.Moment) then return; end
    local eras = Game.GetEras();
    if not eras or not eras.ChangePlayerEraScore then
        print("CSC Historic Moments: Era Score is unavailable");
        return;
    end
    -- Store the original city name key, turn and award before sending the
    -- notification. A rename, capture or reload must not change the story.
    local award = {
        CityName = city:GetName(), Turn = Game.GetCurrentGameTurn(),
        GameEra = eras:GetCurrentEra(), EraScore = definition.EraScore,
    };
    player:SetProperty(quarter.Moment, award);
    eras:ChangePlayerEraScore(playerID, award.EraScore);

    if player:IsHuman() then
        local data = {};
        data[ParameterTypes.MESSAGE] = Locale.Lookup(definition.Name);
        data[ParameterTypes.SUMMARY] = Locale.Lookup(quarter.Summary,
            Locale.Lookup(award.CityName), award.EraScore);
        data[ParameterTypes.LOCATION] = { x = x, y = y };
        data.AlwaysUnique = true;
        NotificationManager.SendNotification(playerID, quarter.Notification, data);
    end
end

-- Called with a fresh city snapshot. A city has at most one district of each
-- Quarter type. Customers can live elsewhere, so locate the producer's tile.
function CSC_CheckServiceMoments(name, city, thriving)
    local quarter = CSC_ThrivingQuarters[name];
    if not quarter then return; end
    local player = Players[city:GetOwner()];
    if not player or not player:IsMajor() then return; end
    -- The caller saw at least one active stage. Most refreshes after the
    -- first award can skip the district lookup altogether.
    local first = not player:GetProperty(CSC_FirstService.Moment);
    local trio = thriving and not player:GetProperty(quarter.Moment);
    if not first and not trio then return; end
    local info = GameInfo.Districts[quarter.DistrictType];
    local districts = city:GetDistricts();
    if not info or not districts or not districts:HasDistrict(info.Index) then return; end
    local district = districts:GetDistrict(info.Index);
    if not district or not district:IsComplete() or district:IsPillaged() then return; end
    local x, y = districts:GetDistrictLocation(info.Index);
    if not x or not y or x < 0 or y < 0 then return; end
    local plot = Map.GetPlot(x, y);
    if not plot or plot:GetOwner() ~= city:GetOwner() or plot:GetDistrictType() ~= info.Index then return; end
    if first then CSC_AwardQuarterMoment(CSC_FirstService, city, x, y); end
    if trio then CSC_AwardQuarterMoment(quarter, city, x, y); end
end
