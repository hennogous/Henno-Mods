-- Workshop-only timing experiment. Completion opens the producer queue.
-- In the three seller48 games, 41 of 81 supplied completions waited five
-- turns or more for the next review. Mark those cities due for the ordinary
-- turn pass. Do not score sites, publish forecasts or change production
-- inside a district callback. The existing two-city budget still applies.
do
    local function completed(pid, did, cid, x, y, kind, era, civ, percent)
        if not profiles[kind] or type(percent) ~= 'number' or percent < 100 then return end
        if not eligibleSeat(pid) then return end
        local city = CityManager.GetCity(pid, cid)
        local district = city and Players[pid]:GetDistricts():FindID(did)
        if not district or district:GetX() ~= x or district:GetY() ~= y
                or district:GetType() ~= kind or not district:IsComplete() then return end
        -- A district can report 100% repeatedly. Persist one ID per
        -- Quarter type in its city. A reload keeps the same ID, whereas
        -- a replacement on the same site has a fresh district identity.
        local seen = 'CSC_AI_LITE_COMPLETED_' .. kind
        if city:GetProperty(seen) == did then return end
        city:SetProperty(seen, did)
        wakeCity(city, 'quarter_completed')
        wakeBuyers(Map.GetPlot(x, y), pid)
        print('CSC_LITE_QUARTER_COMPLETED', Game.GetCurrentGameTurn(), pid, cid, did)
    end
    if Events.DistrictBuildProgressChanged then
        Events.DistrictBuildProgressChanged.Add(completed)
    end
end
