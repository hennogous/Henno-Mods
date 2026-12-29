-- Diagnostic only. Run in CSC_AdjacencyGameplay after autoplay has returned,
-- outside the sampled turns. Independently visit every live major district,
-- including foundations. Use the original count/encoding contract against a
-- read-only proxy: a would-be write means the incremental result is stale.
local A = CSC_Adjacency
local sites, rules, properties, mismatches = 0, 0, 0, 0
local yields, yieldSum = 0, 0
for _, player in ipairs(PlayerManager.GetAliveMajors()) do
    for _, city in player:GetCities():Members() do
        local districts = city:GetDistricts()
        for i = 0, districts:GetNumDistricts() - 1 do
            local district = districts:GetDistrictByIndex(i)
            local definition = GameInfo.Districts[district:GetType()]
            local list = definition and A.ByDistrict[definition.DistrictType]
            if list then
                sites = sites + 1
                local plot = Map.GetPlot(district:GetX(), district:GetY())
                local proxy = {}
                function proxy:GetProperty(key)
                    properties = properties + 1
                    return plot:GetProperty(key)
                end
                function proxy:SetProperty(key, expected)
                    mismatches = mismatches + 1
                    if mismatches <= 8 then
                        print('CSC_ADJ_MISMATCH', plot:GetIndex(), key, tostring(plot:GetProperty(key)), expected)
                    end
                end
                for _, rule in ipairs(list) do
                    rules = rules + 1
                    local count = 0
                    if district:IsComplete() and A.Eligible(rule, city, player:GetID()) then
                        count = A.Count(rule, plot, city, player:GetID())
                    end
                    A.Write(proxy, rule, count)
                end
                -- Native yield totals provide a secondary comparison between
                -- like-for-like repeats. They include other bonuses too.
                if district.GetYield then
                    for _, key in ipairs({'FOOD','PRODUCTION','GOLD','SCIENCE','CULTURE','FAITH'}) do
                        local value = district:GetYield(GameInfo.Yields['YIELD_'..key].Index)
                        if value then
                            yields = yields + 1
                            yieldSum = yieldSum + value
                        end
                    end
                end
            end
        end
    end
end
print('CSC_ADJ_AUDIT', Game.GetCurrentGameTurn(), sites, rules, properties, mismatches, yields, yieldSum)
