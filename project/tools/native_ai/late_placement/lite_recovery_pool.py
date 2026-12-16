"""Replay-only test of one private recovery signal per improvement type.

The economic reader still checks an actual local exchange one improvement
short of operating. The wider effect is explicit: when one exchange wants
a Farm, all mapped Farm edges for that player can receive the increment.
Test actual choices and uptime against the original per-industry signals.
"""
from driver import require
from rhai5_delivery import LUA, SQL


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
