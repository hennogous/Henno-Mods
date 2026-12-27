-- Use the final boost row so a replacement objective also disables this listener.
local required;
for row in GameInfo.Boosts() do
    if row.TechnologyType == 'TECH_ENGINEERING' and row.TriggerDescription == 'LOC_CSC_ENGINEERING_TRIGGER' then
        required = row.NumItems;
        break;
    end
end
if not required then return; end

local engineering = GameInfo.Technologies.TECH_ENGINEERING.Index;
-- BoostSources is UI-only. Source 0 tells BoostUnlockedPopup to use the
-- objective's own story. Source 1 would credit a tribal village.
local BOOST_SOURCE_TRIGGER = 0;
local quarters = {};
for district in GameInfo.Districts() do
    if district.DistrictType:match('^DISTRICT_CSC_.+_QUARTER$') then
        quarters[district.Index] = true;
    end
end

-- Count finished sites from the current empire. Two cities can build the same
-- Quarter, and repeated progress events or a reload cannot inflate the count.
local function checkQuarters(playerID, districtID, cityID, x, y, districtType, era, civilization, percentComplete)
    if not quarters[districtType] or percentComplete < 100 then return; end
    local player = Players[playerID];
    local techs = player and player:GetTechs();
    if not techs or techs:HasTech(engineering) or techs:HasBoostBeenTriggered(engineering) then return; end

    local count = 0;
    for _, city in player:GetCities():Members() do
        local districts = city:GetDistricts();
        for i = 0, districts:GetNumDistricts() - 1 do
            local district = districts:GetDistrictByIndex(i);
            if quarters[district:GetType()] and district:IsComplete() then
                count = count + 1;
                if count >= required then
                    techs:TriggerBoost(engineering, BOOST_SOURCE_TRIGGER);
                    return;
                end
            end
        end
    end
end

Events.DistrictBuildProgressChanged.Add(checkQuarters);
