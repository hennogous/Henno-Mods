"""Historical overlays for replays of the original per-industry job prices.

The main standalone SQL and Lua now implement the grouped prices directly.
Use the unmodified package for new comparisons. Only pass an archived
pre-grouping package to these helpers to reproduce earlier experiments.
"""
from driver import require
from rhai5_delivery import LUA, SQL


# A short-lived request can restore a job or deter clearing the current
# supplier. Independent strategies preserve each job's native cooldown.
# An active yield preference reaches every adjacency with that yield.
# Group jobs with a natural resource gate, never a farm and a mine.
GROUPED_JOBS = """
UPDATE CSC_AI_RecoverJobs
SET Signal = 'YIELD_CSC_AI_RECOVER_' || CASE
    WHEN EXISTS (SELECT 1 FROM Improvement_ValidResources r WHERE r.ImprovementType = Job)
        AND NOT EXISTS (SELECT 1 FROM Improvement_ValidTerrains t WHERE t.ImprovementType = Job)
        AND NOT EXISTS (SELECT 1 FROM Improvement_ValidFeatures f WHERE f.ImprovementType = Job)
    THEN 'RESOURCE_ONLY' ELSE Job END;

"""

ONE_PRICE = """
    -- Different strategies can ask for the same private yield. Choose
    -- a single requester in stable ID order before the native callbacks
    -- read the snapshot. Their +125 biases would otherwise stack. Separate
    -- request IDs still let one industry follow another during cooldown.
    local function limitSignals(state)
        local selected={}
        for strategy,signal in pairs(recoverySignals) do
            if state[strategy] then
                local previous=selected[signal]
                if not previous or strategy<previous then
                    if previous then state[previous]=nil end
                    selected[signal]=strategy
                else
                    state[strategy]=nil
                end
            end
        end
    end
"""


def group_channels(payload):
    """Standalone replay overlay. Apply to the independent-Farm pin only."""
    data=payload[SQL].decode()
    start=data.index('CREATE TEMP TABLE CSC_RecoverySignals AS')
    stop=data.index('DROP TABLE CSC_RecoverySignals;',start)
    rules=data[start:stop]
    for expr in ("Signal, 'KIND_YIELD'", "Signal, 'LOC_CSC_AI_PLACEMENT_NAME'",
                 "'DefaultYieldBias', Signal, 0, -100"):
        require(rules.count('SELECT '+expr)==1,'Review recovery declaration '+expr)
        rules=rules.replace('SELECT '+expr,'SELECT DISTINCT '+expr)
    data=data[:start]+GROUPED_JOBS+rules+data[stop:]
    lua=payload[LUA].decode()
    point='    local recovery={}'
    reader='                recovery[host.Index][job.Index]=row.Strategy'
    end='        return state\n    end\n\n    local function register(topic,event)'
    require(all(lua.count(k)==1 for k in (point,reader,end)),'Unknown recovery activation')
    lua=lua.replace(point,point+'\n    local recoverySignals={}\n'+ONE_PRICE)
    lua=lua.replace(reader,reader+'\n                recoverySignals[row.Strategy]=row.Signal')
    lua=lua.replace(end,'        limitSignals(state)\n'+end)
    return {**payload,SQL:data.encode(),LUA:lua.encode()}


def pooled_jobs(payload, *, separate_farms=False):
    """Keep distinct Farm strategies if switching industries costs a cooldown.

    Farms made up 387 of 438 job-turns. They can also be placed on
    empty land. Preserve the existing industry-specific signal for every
    supply edge that actually uses a Farm, including modded resources.
    """
    sql=payload[SQL].decode().replace('\r\n','\n')
    start=sql.index('CREATE TABLE CSC_AI_RecoverJobs AS')
    end=sql.index('-- Service research (standalone',start)
    rules=sql[start:end]
    require('CREATE TEMP TABLE CSC_RecoverySignals' not in rules,
            'Already grouped. Use the main Lite package directly.')
    fragment=" || s.QuarterKey || '__' || i.ImprovementType"
    require(rules.count(fragment)==3,'Review the recovery strategy keys')
    suffix=" || i.ImprovementType"
    if separate_farms:
        suffix=""" || CASE WHEN i.ImprovementType = 'IMPROVEMENT_FARM'
        THEN s.QuarterKey || '__' ELSE '' END || i.ImprovementType"""
    rules=rules.replace(fragment,suffix)
    # Keep every named improvement adjacency. Only the signal, strategy
    # and its switch are shared. Deduplicate before registering any type.
    signals=rules.index('INSERT INTO Types')
    edges=rules.index('INSERT INTO Adjacency_YieldChanges')
    strategies=rules.index('INSERT INTO Strategies')
    reduced=(rules[:signals]+"""CREATE TEMP TABLE CSC_RecoverySignals AS
SELECT DISTINCT Signal, Strategy, Bias FROM CSC_AI_RecoverJobs ORDER BY Signal;

"""+rules[signals:edges].replace('FROM CSC_AI_RecoverJobs','FROM CSC_RecoverySignals')
        +rules[edges:strategies]
        +rules[strategies:].replace('FROM CSC_AI_RecoverJobs','FROM CSC_RecoverySignals')
        +'DROP TABLE CSC_RecoverySignals;\n\n')
    lua=payload[LUA].decode().replace('\r\n','\n')
    marker='    for _,jobs in pairs(recovery) do\n        for _,strategy in pairs(jobs) do register(strategy,strategy) end\n    end'
    require(lua.count(marker)==1,'Unknown recovery callback registration')
    # State already ORs repeated requests for a strategy. Do not let two
    # industries register the same event twice or stack a second weight.
    lua=lua.replace(marker,"""    local listeners={}
    for _,jobs in pairs(recovery) do
        for _,strategy in pairs(jobs) do listeners[strategy]=true end
    end
    for strategy in pairs(listeners) do register(strategy,strategy) end""")
    return {**payload,SQL:(sql[:start]+reduced+sql[end:]).encode(),LUA:lua.encode()}
