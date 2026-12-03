-- Passive replay of the Chalco commercial contract on seed 281126037.
-- Inspect the UI's actual owned/frontier site options and private yield on
-- both sides of selection. Read the guard flags from the same boundary.
local guardIds={}
local guardPrefix='CSC_AI_GUARD_DISTRICT_COMMERCIAL_HUB__'
for modifier in GameInfo.Modifiers() do
    if modifier.ModifierId:sub(1,#guardPrefix)==guardPrefix then
        guardIds[DB.MakeHash(modifier.ModifierId)]=modifier.ModifierId
    end
end
local lastTurn
function CSC_OBSERVE_CHALCO_HUB()
    local turn=Game.GetCurrentGameTurn()
    if turn<175 or turn>184 or turn==lastTurn then return end
    lastTurn=turn
    surveySupplyDistrict('DISTRICT_COMMERCIAL_HUB',{{3,'LOC_CITY_NAME_CHALCO',1458}},'CSC_CHALCO_HUB','YIELD_GOLD')
    for _, city in Players[3]:GetCities():Members() do
        if city:GetName()=='LOC_CITY_NAME_CHALCO' then
            local center=Map.GetPlot(city:GetX(),city:GetY())
            local flags={}
            local prefix='CSC_AI_LITE_GUARD_SLOT_'
            for i=1,center:GetProperty(prefix..'COUNT') or 0 do
                local guard=guardIds[center:GetProperty(prefix..i)]
                if guard and center:GetProperty(guard)==1 then flags[#flags+1]=guard end
            end
            table.sort(flags)
            print('CSC_CHALCO_HUB_GUARD',turn,#flags,table.concat(flags,','))
        end
    end
end
Events.TurnBegin.Add(CSC_OBSERVE_CHALCO_HUB)
print('CSC_CHALCO_HUB_READY')
