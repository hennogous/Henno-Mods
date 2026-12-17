"""Experiment with sharing the yield column, never the research strategy.

The tree is the loaded game's. Nearby descendants can be priced before
their prerequisite is finished. Reject those pairs and audit the observed
lookahead in both trees before including a pin in a long comparison.
"""
import csv
from collections import Counter, defaultdict
from pathlib import Path

from driver import require
from rhai5_delivery import SQL


PAIR_SQL = """
-- The native lists often quote Medieval Faires while Feudalism is
-- pending. Try only remote ancestors. Saturating distance at four
-- bounds the closure even if another mod introduces a cycle.
CREATE TEMP TABLE CSC_ResearchPairs AS
WITH RECURSIVE
Edges(Child, Parent) AS (
    SELECT Civic, PrereqCivic FROM CivicPrereqs
    UNION SELECT Technology, PrereqTech FROM TechnologyPrereqs
),
Reach(Later, Earlier, Steps) AS (
    SELECT Topic, Parent, 1 FROM CSC_UnlockTopics JOIN Edges ON Child = Topic
    UNION
    SELECT Later, Parent, MIN(4, Steps + 1) FROM Reach JOIN Edges ON Child = Earlier
),
Distant AS (
    SELECT Later, Earlier FROM Reach JOIN CSC_UnlockTopics ON Topic = Earlier
    GROUP BY Later, Earlier HAVING MIN(Steps) = 4
),
-- Only pair endpoints. No sibling branches or three-way sharing.
-- Prefer a stable identifier when several paths could use one signal.
Choices AS (
    SELECT Earlier, MIN(Later) AS Later FROM Distant d
    WHERE NOT EXISTS (SELECT 1 FROM Distant x WHERE x.Later = d.Earlier OR x.Earlier = d.Later)
    GROUP BY Earlier
)
SELECT MIN(Earlier) AS Earlier, Later FROM Choices GROUP BY Later;

UPDATE CSC_UnlockTopics
SET Signal = 'YIELD_CSC_AI_UNLOCK_' || (SELECT Earlier FROM CSC_ResearchPairs WHERE Later = Topic)
WHERE Topic IN (SELECT Later FROM CSC_ResearchPairs);
DROP TABLE CSC_ResearchPairs;
"""


def pooled_research(payload):
    """Keep cost scaling, separate strategy lifetimes and all Service rows."""
    sql=payload[SQL].decode().replace('\r\n','\n')
    marker='INSERT INTO Requirements\n'
    begin=sql.index('CREATE TEMP TABLE CSC_UnlockTopics AS')
    point=sql.index(marker,begin)
    tail=sql[point:]
    for expr in ("Signal, 'KIND_YIELD'", "Signal, 'LOC_CSC_AI_PLACEMENT_NAME'",
                 "'DefaultYieldBias', Signal, 0, -100"):
        require(tail.count('SELECT '+expr)==1,'Review unlock declaration '+expr)
        tail=tail.replace('SELECT '+expr,'SELECT DISTINCT '+expr)
    return {**payload,SQL:(sql[:point]+PAIR_SQL+'\n'+tail).encode()}


def channels(db):
    """Verify one default per signal and two independent bands per topic."""
    rows=db.execute("""SELECT DISTINCT r.Topic, a.Value
        FROM CSC_AI_ServiceResearch r JOIN ModifierArguments a
          ON a.ModifierId='MOD_CSC_AI_UNLOCK_'||r.Topic AND a.Name='YieldType'
        JOIN Yields y ON y.YieldType=a.Value
        ORDER BY r.Topic""").fetchall()
    require(len(rows)==len(dict(rows))==db.execute(
        'SELECT COUNT(DISTINCT Topic) FROM CSC_AI_ServiceResearch').fetchone()[0],
        'Incomplete research assignments')
    for topic,signal in rows:
        weights=db.execute("""SELECT ListType, Value FROM AiFavoredItems
            WHERE Item=? AND ListType IN ('DefaultYieldBias', ?, ?) ORDER BY ListType""",
            (signal,*['CSC_AI_UNLOCK_BIAS_'+topic+'_'+i for i in '12'])).fetchall()
        require([int(w) for _,w in weights]==[100,100,-100], 'Wrong unlock prices for '+topic)
    require(max(Counter(dict(rows).values()).values(),default=0)<=2, 'Unexpected third topic')
    return dict(rows)


def channel_report(db, *, grouped=False):
    """Audit the combined pin before the first native decisions."""
    research=channels(db)
    jobs=db.execute("""SELECT j.Host,j.Job,j.Signal,j.Strategy
        FROM CSC_AI_RecoverJobs j JOIN Adjacency_YieldChanges a
          ON a.ID='CSC_EXTRA_'||j.Origin AND a.AdjacentDistrict=j.Host
          AND a.YieldType=j.Signal AND a.YieldChange=4
        JOIN Strategy_Priorities s ON s.StrategyType=j.Strategy AND s.ListType=j.Bias
        JOIN AiFavoredItems b ON b.ListType=j.Bias AND b.Item=j.Signal AND b.Value=125
        JOIN AiFavoredItems d ON d.ListType='DefaultYieldBias' AND d.Item=j.Signal AND d.Value=-100
        ORDER BY j.Job,j.Host""").fetchall()
    require(len(jobs)==db.execute('SELECT COUNT(*) FROM CSC_AI_RecoverJobs').fetchone()[0],
            'Incomplete repair signal catalogue')
    expected={(kind,host if kind=='IMPROVEMENT_FARM' else None) for host,kind,_,_ in jobs}
    require(len(expected)==len({r[3] for r in jobs}), 'Unexpected number of recovery strategies')
    if grouped:
        # A mod adding a bare terrain or feature invalidates resource-only
        # pooling for this job. Audit the loaded definitions independently.
        def kinds(table):
            return {r[0] for r in db.execute('SELECT DISTINCT ImprovementType FROM '+table)}
        narrow=kinds('Improvement_ValidResources') - kinds('Improvement_ValidTerrains') - kinds('Improvement_ValidFeatures')
        for _,kind,signal,_ in jobs:
            suffix='RESOURCE_ONLY' if kind in narrow else kind
            require(signal=='YIELD_CSC_AI_RECOVER_'+suffix,'Incorrect recovery group for '+kind)
    else:
        require(len(expected)==len({r[2] for r in jobs}), 'Unexpected number of recovery signals')
    return dict(total=db.execute('SELECT COUNT(*) FROM Yields').fetchone()[0],
                research=research,recovery=jobs)


def exposure(folder, signals):
    """Count potential spill into another quoted topic at the next comparison.

    Follow actual tier-one strategy events, including any still active at
    the endpoint. AI log rows are quotes, not orders to start researching.
    """
    def rows(name):
        with (Path(folder)/name).open(encoding='utf-8-sig',errors='replace') as f:
            data=csv.reader(f,skipinitialspace=True)
            next(data)
            for row in data:
                if len(row)>=4 and row[0].isdigit() and row[1].isdigit():
                    yield int(row[0]),int(row[1]),row[2],row[3]
    quoted=defaultdict(set)
    for name in ('AI_GovtPolicies.csv','AI_Research.csv'):
        for turn,player,action,item in rows(name):
            if action in ('Civic','Tech'):
                quoted[player,turn].add(item)
    changes=defaultdict(list)
    keys={'CSC_AI_UNLOCK_'+topic+'_1':topic for topic in signals}
    for turn,player,action,status in rows('AI_Victories.csv'):
        if action in keys and status in ('Following','Stopped'):
            changes[turn].append((player,keys[action],status))
    active=set()
    observed=Counter()
    spill=Counter()
    for turn in range(1,max(t for p,t in quoted)+1):
        for player,topic in active:
            if (player,turn) in quoted:
                observed[topic]+=1
                for other in quoted[player,turn]:
                    if topic!=other and signals.get(other)==signals[topic]:
                        spill[topic,other]+=1
        for player,topic,status in changes[turn]:
            (active.add if status=='Following' else active.discard)((player,topic))
    return observed,spill
