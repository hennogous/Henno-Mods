"""Controller-only test of short-lived native repair priorities.

Apply to a frozen cost-scaled Lite release. Keep the two existing private
retention units unchanged. One extra signal per industry and improvement
lets the player strategy raise only that family when it could restart a
Service. All plots matching that family in the empire can benefit while
the strategy is active, including resource-free Farms. Check competitors.
"""
from driver import require
from rhai5_delivery import LUA, SQL

RULES = """
-- Standalone replay only. Use existing mapped Base adjacencies to
-- preserve loaded improvements, Quarter districts and civic gates.
CREATE TABLE CSC_AI_RecoverJobs AS
SELECT a.ID AS Origin, a.AdjacentDistrict AS Host, i.ImprovementType AS Job,
       'YIELD_CSC_AI_RECOVER_' || a.ID AS Signal, 'CSC_AI_RECOVER_' || a.ID AS Strategy,
       'CSC_AI_RECOVER_BIAS_' || a.ID AS Bias
FROM Adjacency_YieldChanges a JOIN Improvement_Adjacencies i ON i.YieldChangeId=a.ID
WHERE a.ID GLOB 'CSC_AI_RETAIN_*' AND a.YieldType='YIELD_CSC_AI_PLACEMENT';

INSERT INTO Types(Type,Kind)
SELECT Signal,'KIND_YIELD' FROM CSC_AI_RecoverJobs
UNION ALL SELECT Strategy,'KIND_VICTORY_STRATEGY' FROM CSC_AI_RecoverJobs;
INSERT INTO Yields(YieldType,Name,IconString,OccupiedCityChange,DefaultValue)
SELECT Signal,'LOC_CSC_AI_PLACEMENT_NAME','',0,1 FROM CSC_AI_RecoverJobs;
INSERT INTO Adjacency_YieldChanges
    (ID,Description,YieldType,YieldChange,TilesRequired,AdjacentDistrict,PrereqCivic)
SELECT 'CSC_EXTRA_' || j.Origin, a.Description,j.Signal,4,a.TilesRequired,j.Host,a.PrereqCivic
FROM CSC_AI_RecoverJobs j JOIN Adjacency_YieldChanges a ON a.ID=j.Origin;
INSERT INTO Improvement_Adjacencies(ImprovementType,YieldChangeId)
SELECT Job,'CSC_EXTRA_' || Origin FROM CSC_AI_RecoverJobs;

INSERT INTO Strategies(StrategyType,NumConditionsNeeded)
SELECT Strategy,1 FROM CSC_AI_RecoverJobs;
INSERT INTO StrategyConditions(StrategyType,ConditionFunction,StringValue,ThresholdValue,Forbidden,Exclusive)
SELECT Strategy,'Call Lua Function',Strategy,1,0,0 FROM CSC_AI_RecoverJobs
UNION ALL SELECT Strategy,'Call Lua Function',Strategy,101,1,1 FROM CSC_AI_RecoverJobs;
INSERT INTO AiListTypes(ListType) SELECT Bias FROM CSC_AI_RecoverJobs;
INSERT INTO AiLists(ListType,System) SELECT Bias,'Yields' FROM CSC_AI_RecoverJobs;
INSERT INTO Strategy_Priorities(StrategyType,ListType) SELECT Strategy,Bias FROM CSC_AI_RecoverJobs;
INSERT INTO AiFavoredItems(ListType,Item,Favored,Value)
SELECT 'DefaultYieldBias',Signal,0,-100 FROM CSC_AI_RecoverJobs
UNION ALL SELECT Bias,Signal,0,125 FROM CSC_AI_RecoverJobs;
"""

# Reuse Lite's snapshot and recipient check for both directions. A known
# topic has no outstanding research count. Only then can repairing the
# sole failed input be the last step. inspectRing chooses working copies
# before pillaged ones and validates resource plus improvement together.
SETUP = """
    local repairJobs={}
    for row in GameInfo.CSC_AI_RecoverJobs() do
        local ix=GameInfo.Districts[row.Host].Index
        repairJobs[ix]=repairJobs[ix] or {}
        repairJobs[ix][GameInfo.Improvements[row.Job].Index]=row.Strategy
    end
"""
OFFER = """
                elseif not count and link.base==1 and ring.baseWorking==0
                        and ring.specWorking>=link.spec and ring.baseJob and ring.basePlot then
                    local input=ring.basePlot
                    local strategy=repairJobs[ix] and repairJobs[ix][input:GetImprovementType()]
                    if strategy and input:IsImprovementPillaged() then
                        for i=0,5 do
                            if recipient(Map.GetAdjacentPlot(q:GetX(),q:GetY(),i),pid,link.customer) then
                                state[strategy]=1
                                print('CSC_RECOVERY_READY',Game.GetCurrentGameTurn(),pid,
                                    q:GetIndex(),input:GetIndex(),strategy,link.service)
                                break
                            end
                        end
                    end
"""
def variant(payload, enable):
    def edit(old,new):
        nonlocal lua
        require(lua.count(old)==1,'Review repair injection boundary: '+old[:60])
        lua=lua.replace(old,new)

    data=dict(payload)
    lua=data[LUA].decode().replace('\r\n','\n')
    start='    local function countLinks(city,pid,ix,d,links,state,snapshot)'
    edit(start,SETUP+start)
    edit('if count and count<2 and (not link.lastEra',
         'if ((count and count<2) or (not count and repairJobs[ix])) and (not link.lastEra')
    edit('if ring.baseWorking>=link.base and ring.specWorking>=link.spec then',
         'if count and ring.baseWorking>=link.base and ring.specWorking>=link.spec then')
    end='                end\n            end\n        end\n    end\n    local function readiness(pid,turn)'
    edit(end,OFFER+end)
    edit('        if next(state) then\n            local snapshot={visibleResources={},seen={}}',
         '        if next(state) or next(repairJobs) then\n            local snapshot={visibleResources={},seen={}}')
    edit("GameEvents['CSC_LiteResearch_'..topic].Add(function(pid,threshold)",
         "local repair=topic:sub(1,15)=='CSC_AI_RECOVER_'\n"
         "        GameEvents[repair and topic or 'CSC_LiteResearch_'..topic].Add(function(pid,threshold)")
    edit("if count>0 then print('CSC_LITE_UNLOCK_READY'",
         "if topics[topic] and count>0 then print('CSC_LITE_UNLOCK_READY'")
    edit('active=(entry.counts[topic] or 0)>=minimum',
         'active=(entry.counts[topic] or 0)>=minimum\n'
         '                if repair and active then\n'
         '                    active='+('true' if enable else 'false')+'\n'
         "                    print('CSC_REPAIR_BIAS',turn,pid,topic,threshold,tostring(active))\n"
         '                end')
    end='    for topic in pairs(topics) do register(topic) end'
    edit(end,end+'\n    for row in GameInfo.CSC_AI_RecoverJobs() do register(row.Strategy) end')
    data[LUA]=lua.encode()
    data[SQL]+=RULES.encode()
    return data
