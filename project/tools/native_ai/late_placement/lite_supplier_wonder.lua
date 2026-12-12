-- PlotInfo observer only. Track a particular supplier and every legal
-- owned alternative. GetYield is a physical tile reading. The native
-- valuation of losing that improvement is a separate calculation.
local wonder=GameInfo.Buildings[case.wonder]
local private=GameInfo.Yields.YIELD_CSC_AI_PLACEMENT.Index
local function sample()
    local turn=Game.GetCurrentGameTurn()
    local pid=case.player
    for _,city in Players[pid]:GetCities():Members() do
        if city:GetName()==case.city then
            local tile=Map.GetPlotByIndex(case.plot)
            local d=tile:GetDistrictType()
            local sites=citySites(city,pid)
            print('CSC_SUPPLY_REPLAY_CITY',turn,city:GetID())
            print('CSC_SUPPLY_REPLAY_STATE',turn,d>=0 and case.plot or -1,
                tile:GetResourceType(),tile:GetImprovementType(),tostring(tile:IsImprovementPillaged()))
            print('CSC_RETAIN_TILE',turn,case.plot,d,tile:GetYield(private))
            for _,site in ipairs(sites.candidates) do
                local p=site.plot
                if p:CanHaveWonder(wonder.Index,pid,city:GetID()) then
                    print('CSC_RETAIN_WONDER',turn,site.index,
                        tostring(soleMaterial(p,pid,sites.visibleResources)),p:GetYield(private),
                        p:GetResourceType(),p:GetImprovementType())
                end
            end
        end
    end
    print('CSC_SUPPLY_REPLAY_DONE',turn)
end
sample()
Events.TurnBegin.Add(sample)
