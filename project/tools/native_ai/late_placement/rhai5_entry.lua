-- CSC AI Lite for the Workshop district planner. The matched ModInUse
-- actions supply this script and its private SQL catalogue together.
-- Keep all city writes and strategy listeners out of multiplayer, hotseat
-- and unknown sessions. The Workshop's own settings can omit its planner.
if not GameConfiguration or type(GameConfiguration.IsAnyMultiplayer)~='function'
        or type(GameConfiguration.IsHotseat)~='function'
        or GameConfiguration.IsAnyMultiplayer()~=false or GameConfiguration.IsHotseat()~=false then
    return
end
-- Some GameInfo collections expose no type-name index. Scan this small
-- list once on load. The nudge strategy is defined in the Workshop's
-- district-planning action under the same settings as its Lua planner.
local hasPlanner=false
if GameInfo.Strategies then
    for row in GameInfo.Strategies() do
        if row.StrategyType=='RH_MICRO_DPLAN_NUDGE' then hasPlanner=true;break end
    end
end
if not hasPlanner or not GlobalParameters or tonumber(GlobalParameters.RH_DPLAN_ENABLED)~=1 then
    print('CSC_LITE_WORKSHOP_SKIP planner disabled')
    return
end
if not GameInfo.CSC_AI_LightInvestments or not GameInfo.CSC_AI_LightSupply then
    print('CSC_LITE_WORKSHOP_SKIP missing catalogue')
    return
end
print('CSC_LITE_WORKSHOP_START')
