-- Only synchronized gameplay can award Era Score. The timeline reads the
-- saved player record and never has to reconstruct a city's old neighbours.
if not Game.GetEras or not GameInfo.Moments then return; end
include("CSC_SplendidTypes");
local byDistrict = {};
for _, quarter in ipairs(CSC_SplendidQuarters) do
    local district = GameInfo.Districts[quarter.DistrictType];
    if district and GameInfo.Moments[quarter.Moment] then
        byDistrict[district.Index] = quarter;
    end
end

include("CSC_AdjacencyCore");
local A = CSC_Adjacency;
A.Initialize();

local function StartingAdjacency(quarter, plot, city, playerID)
    -- Read current rules directly. The adjacency publisher may run on either
    -- side of this callback, and its previous plot properties may still be zero.
    -- Count only the Quarter's own Production and Gold. This excludes returns
    -- to customers, private AI yields and the future Mill's terrain preview.
    -- Tailors and Apothecaries have district-owned river rules. A.Amount
    -- counts complete pairs of river edges with the usual CSC rounding.
    local total = 0;
    for _, rule in ipairs(A.ByDistrict[quarter.DistrictType] or {}) do
        if rule.ProvideType == "SelfBonus" and rule.ModifierOwner == "DistrictModifiers"
            and (rule.YieldType == "YIELD_PRODUCTION" or rule.YieldType == "YIELD_GOLD")
            and A.Eligible(rule, city, playerID) then
            total = total + A.Amount(rule, A.Count(rule, plot, city, playerID));
        end
    end
    return total;
end

local function OnConstructed(playerID, districtType, x, y)
    local quarter = byDistrict[districtType];
    if not quarter then return; end
    local player = Players[playerID];
    if not player or not player:IsMajor() or player:GetProperty(quarter.Moment) then return; end
    local plot = Map.GetPlot(x, y);
    if not plot or plot:GetOwner() ~= playerID or plot:GetDistrictType() ~= districtType then return; end
    local district = CityManager.GetDistrictAt(x, y);
    if not district or not district:IsComplete() or district:IsPillaged() then return; end
    local city = district:GetCity();
    if not city or city:GetOwner() ~= playerID then return; end

    -- Record a miss as well as a hit on the district itself. A repaired site
    -- cannot qualify later. Another Bakers' Quarter remains eligible.
    local evaluated = quarter.Evaluated;
    if district:GetProperty(evaluated) ~= nil then return; end
    local total = StartingAdjacency(quarter, plot, city, playerID);
    district:SetProperty(evaluated, total);
    if total < 4 then return; end

    local eras = Game.GetEras();
    if not eras or not eras.ChangePlayerEraScore then
        print("CSC Splendid Quarters: Era Score is unavailable");
        return;
    end
    -- Store the original city name key, turn and award before sending the
    -- notification. A rename, capture or reload must not change the story.
    local definition = GameInfo.Moments[quarter.Moment];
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

-- The construction signal supplies a district TYPE. DistrictAddedToMap also
-- fires on transfer and view reconstruction, so it cannot establish a first.
GameEvents.OnDistrictConstructed.Add(OnConstructed);
if Events.CityMadePurchase and EventSubTypes and EventSubTypes.DISTRICT then
    Events.CityMadePurchase.Add(function(playerID, cityID, x, y, kind, item)
        if kind == EventSubTypes.DISTRICT and byDistrict[item] then
            OnConstructed(playerID, item, x, y);
        end
    end);
end
