-- Diagnostic UI reader for the paired Builder replay. The policy uses
-- gameplay state independently. Record actual supply, a charged Builder's
-- minimum hex distance and the first turn each owned Base becomes useful.
local allowed={}
for row in GameInfo.CSC_AI_LightSupply() do
    if row.MaterialClass=='CLASS_CSC_'..row.QuarterKey..'_BASE' then
        local q=GameInfo.Districts['DISTRICT_CSC_'..row.QuarterKey..'_QUARTER'].Index
        local resource=GameInfo.Resources[row.ResourceType].Index
        allowed[q]=allowed[q] or {}
        allowed[q][resource]=allowed[q][resource] or {}
        allowed[q][resource][GameInfo.Improvements[row.ImprovementType].Index]=true
    end
end
local function observe()
    local turn=Game.GetCurrentGameTurn()
    for _,p in ipairs(PlayerManager.GetAliveMajors()) do
        local pid=p:GetID()
        local workers={}
        for _,u in p:GetUnits():Members() do
            if u:GetType()==GameInfo.Units.UNIT_BUILDER.Index and u:GetBuildCharges()>0 then
                workers[#workers+1]=u
            end
        end
        for _,city in p:GetCities():Members() do
            for q,resources in pairs(allowed) do
                local district=city:GetDistricts():GetDistrict(q)
                if district then
                    local site=Map.GetPlot(district:GetX(),district:GetY())
                    local distance
                    for _,u in ipairs(workers) do
                        local d=Map.GetPlotDistance(site:GetX(),site:GetY(),u:GetX(),u:GetY())
                        if not distance or d<distance then distance=d end
                    end
                    for direction=0,5 do
                        local plot=Map.GetAdjacentPlot(site:GetX(),site:GetY(),direction)
                        local valid=plot and plot:GetOwner()==pid and resources[plot:GetResourceType()]
                        if valid then
                            local imp=plot:GetImprovementType()
                            local state=valid[imp] and (plot:IsImprovementPillaged() and 'repair' or 'working')
                                or (imp<0 and 'empty' or 'other')
                            print('CSC_FOUNDATION_SUPPLY',turn,pid,city:GetID(),site:GetIndex(),plot:GetIndex(),
                                plot:GetResourceType(),imp,state,distance or -1,tostring(district:IsComplete()))
                        end
                    end
                end
            end
        end
    end
    print('CSC_FOUNDATION_SUPPLY_END',turn)
end
local function checked()
    local ok,why=pcall(observe)
    if not ok then print('CSC_FOUNDATION_SUPPLY_FAULT',tostring(why)) end
end
checked()
Events.TurnBegin.Add(checked)
