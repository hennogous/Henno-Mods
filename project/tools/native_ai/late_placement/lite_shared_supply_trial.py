"""Replay only. Reuse an existing strategy before a shared supplier is lost.

The active strategy prices the improvement type around the matching
industry across the player. A protected input gets no immunity. Compare
the Builder's actual reservations and completed exchanges before considering
a release change. No new yield types, persistent flags or additional scans.
"""
from driver import require
from rhai5_delivery import LUA, SQL


def replacement_trial(payload, replacement):
    """Diagnostic only. Price one competing job on an existing Farm signal.

    Unlike a larger Farm bonus, this can still matter once the improvement
    has been cleared but the material is intact. The same rule also reaches
    empty plots and existing replacements by every matching Quarter of
    this player. Watch for repeated rebuilds and jobs merely moving between
    suppliers. The normal strategy stop and readoption rules still apply.
    """
    require(replacement in ('IMPROVEMENT_GOLF_COURSE', 'IMPROVEMENT_SOLAR_FARM')
            and b'CSC_TEST_KEEP_INPUT' in payload[LUA],
            'Choose a recorded replacement on a shared-input replay')
    # Six private units cut a Golf Course job by 151 on T225 in the older
    # fixture. Scale to about 900 points to bracket the 814 reservation
    # in Dumfries. The new comparison measures actual job values and whether
    # the planner retains the Farm. This is not a proposed general weight.
    return {**payload, SQL:payload[SQL]+f"""
CREATE TEMP TABLE CSC_TestReplacement AS
SELECT DISTINCT 'CSC_TEST_DISPLACE_' || j.Host AS Rule, j.Host, j.Signal, i.ImprovementType
FROM CSC_AI_RecoverJobs j JOIN Improvements i ON i.ImprovementType='{replacement}'
WHERE j.Job='IMPROVEMENT_FARM'
    AND NOT EXISTS (SELECT 1 FROM CSC_AI_RecoverJobs a
                    WHERE a.Host=j.Host AND a.Job=i.ImprovementType);
INSERT INTO Adjacency_YieldChanges
        (   ID,   Description,   YieldType,   YieldChange,   TilesRequired,   AdjacentDistrict   )
SELECT Rule,'LOC_CSC_AI_PLACEMENT_NAME',Signal,-36,1,Host
FROM CSC_TestReplacement ORDER BY Rule;
INSERT INTO Improvement_Adjacencies (ImprovementType,YieldChangeId)
SELECT ImprovementType,Rule FROM CSC_TestReplacement ORDER BY Rule;
DROP TABLE CSC_TestReplacement;
""".encode()}


def replacement_rows(db):
    """Confirm both attachments and their player-gated price in the live database."""
    return db.execute("""SELECT a.AdjacentDistrict,i.ImprovementType,a.YieldType,a.YieldChange
        FROM Adjacency_YieldChanges a JOIN Improvement_Adjacencies i ON i.YieldChangeId=a.ID
        JOIN CSC_AI_RecoverJobs j ON j.Host=a.AdjacentDistrict AND j.Signal=a.YieldType
            AND j.Job='IMPROVEMENT_FARM'
        JOIN AiFavoredItems b ON b.ListType=j.Bias AND b.Item=j.Signal AND b.Value=125
        JOIN AiFavoredItems d ON d.ListType='DefaultYieldBias' AND d.Item=j.Signal AND d.Value=-100
        WHERE a.ID GLOB 'CSC_TEST_DISPLACE_*' AND a.TilesRequired=1 AND a.YieldChange=-36
        ORDER BY a.AdjacentDistrict""").fetchall()


def farm_weight_trial(payload):
    """Diagnostic upper bound on the same improvement preference.

    Standalone XP2 caps the player contribution to NormalizeYields at
    +9 before adding the ordinary unit. Offset the existing -100 default
    with +1000 while the Farm strategy is active. The observed reservation
    can change by a different factor because the job has other terms.
    This is deliberately a sensitivity test. It affects every matching
    Farm for that player, including empty land and new Builder requests.
    """
    require(b'CSC_TEST_KEEP_INPUT' in payload[LUA] and
            b'CREATE TABLE CSC_AI_RecoverJobs AS' in payload[SQL],
            'Start from the earlier shared input replay')
    return {**payload, SQL:payload[SQL]+b"""
-- Replay only. Price the existing Farm signal, preserving all other jobs.
UPDATE AiFavoredItems SET Value=1000
WHERE Value=125 AND EXISTS (
    SELECT 1 FROM CSC_AI_RecoverJobs j
    WHERE j.Job='IMPROVEMENT_FARM' AND j.Bias=AiFavoredItems.ListType
        AND j.Signal=AiFavoredItems.Item
);
"""}


def verify_weights(rows, expected_edges, farm_trial):
    """Verify all loaded edges, including any Farm shared by two industries."""
    require(rows and len(rows)==expected_edges and
            len({(r[0],r[1]) for r in rows})==expected_edges, 'Incomplete repair signals')
    if farm_trial:
        require(any(r[1]=='IMPROVEMENT_FARM' for r in rows),'No Farm signal in this build')
    for row in rows:
        bias=1000 if farm_trial and row[1]=='IMPROVEMENT_FARM' else 125
        require(tuple(row[4:])==(4,-100,bias), 'Unexpected recovery weight for '+row[0]+' '+row[1])


def input_receipts(log, player, plots):
    """Keep the gameplay action and its consequences on separate clocks.

    The PlotInfo sample can still name the resource on the first turn
    after the harvest. Report the UI observation for diagnosis only.
    A shared deposit may have several affected Quarters on one turn.
    """
    rows={i:dict(harvest=[],working_lost=[],deposit_lost=[],ui_absent=[]) for i in plots}
    for line in log.splitlines():
        if 'CSC_TEST_INPUT_STATE\t' in line:
            t,i,owner,resource,*_=line.split('CSC_TEST_INPUT_STATE\t',1)[1].split()
            if int(i) in rows and int(owner)==player and resource=='-':
                rows[int(i)]['ui_absent'].append(int(t))
        if 'CSC_QUARTER_WATCH_' not in line:
            continue
        kind,_,data=line.split('CSC_QUARTER_WATCH_',1)[1].partition('\t')
        if kind not in ('HARVEST','SUPPLIER_LOSS'):
            continue
        r=dict(f.split('=',1) for f in data.split('\t') if '=' in f)
        i=int(r['plot'] if kind=='HARVEST' else r['supplier'])
        if i not in rows or int(r['player'])!=player:
            continue
        if kind=='HARVEST':
            rows[i]['harvest'].append(int(r['turn']))
        else:
            for flag,field in [('lastWorking','working_lost'),('lastDeposit','deposit_lost')]:
                if r[flag]=='true':
                    rows[i][field].append((int(r['turn']),int(r['quarter'])))
    return rows


KEEP = """
    -- Test whether the same improvement preference that restores a lost
    -- job also protects a working one. Require two complete exchanges
    -- supported by the SAME sole working input. Repeated benefits on one
    -- exchange count once. Multiple affected industries retain their own
    -- existing strategy keys and share only this turn's physical tally.
    local function keepSharedInput(q,pid,ix,link,ring,state,snapshot)
        if ring.baseWorking<link.base or ring.specWorking<link.spec then return end
        local base=link.base==1 and ring.baseWorking==1 and ring.basePlot
        local spec=link.spec==1 and ring.specWorking==1 and ring.specPlot
        if not (base or spec) then return end
        snapshot.liveInputs=snapshot.liveInputs or {}
        local function mark(plot,key)
            if not plot then return end
            local id=plot:GetIndex()
            local strategy=recovery[ix][plot:GetImprovementType()]
            if not strategy then return end
            local old=snapshot.liveInputs[id]
            if not old then
                snapshot.liveInputs[id]={key=key,strategy=strategy}
            elseif old.key~=key then
                if traceLite and (not state[old.strategy] or not state[strategy]) then
                    print('CSC_TEST_KEEP_INPUT',Game.GetCurrentGameTurn(),pid,id,old.strategy,strategy)
                end
                state[old.strategy]=1
                state[strategy]=1
            end
        end
        for dir=0,5 do
            local p=Map.GetAdjacentPlot(q:GetX(),q:GetY(),dir)
            if recipient(p,pid,link.customer) then
                local key=link.service..':'..q:GetIndex()..':'..p:GetIndex()
                mark(base,key)
                mark(spec,key)
            end
        end
    end
"""


def keep_shared(payload):
    """Use only the actual Service reader, after its existing prerequisite gates."""
    data=payload[LUA].decode().replace('\r\n','\n')
    point='    local function countLinks(city,pid,ix,d,links,state,snapshot)'
    check='                    restoreInput(q,pid,ix,link,ring,state,snapshot)'
    require(data.count(point)==data.count(check)==1,'Unknown standalone research reader')
    data=data.replace(point,KEEP+point).replace(check,check+'\n'+check.replace('restoreInput','keepSharedInput'))
    return {**payload,LUA:data.encode()}
