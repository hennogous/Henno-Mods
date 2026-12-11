-- CSC AI Lite for the Workshop district planner. The matched ModInUse
-- actions supply this script and its private SQL catalogue together.
-- Gameplay can lack IsHotseat while the UI is still loading. Reject known
-- multiplayer sessions here. The shared Lite callbacks require a positive
-- single-player check through GameConfiguration or the read-only UI bridge
-- before writing a property or answering a strategy query. The first review
-- is deferred so an unknown session has no gameplay effect from this Lua.
local function enabled(name)
    local query=GameConfiguration and GameConfiguration[name]
    return type(query)=='function' and query()==true
end
if enabled('IsAnyMultiplayer') or enabled('IsHotseat') then
    print('CSC_LITE_WORKSHOP_SKIP multiplayer')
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
-- Read the same database row as the Workshop. The gameplay convenience
-- table is not guaranteed to include parameters introduced by other mods.
local setting=GameInfo.GlobalParameters and GameInfo.GlobalParameters['RH_DPLAN_ENABLED']
if not hasPlanner or not setting or tonumber(setting.Value)~=1 then
    print('CSC_LITE_WORKSHOP_SKIP planner disabled')
    return
end
if not GameInfo.CSC_AI_LightInvestments or not GameInfo.CSC_AI_LightSupply then
    print('CSC_LITE_WORKSHOP_SKIP missing catalogue')
    return
end
print('CSC_LITE_WORKSHOP_START')
