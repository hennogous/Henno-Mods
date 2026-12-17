"""Replay only. Reuse an existing strategy before a shared supplier is lost.

The active strategy prices the improvement type around the matching
industry across the player. A protected input gets no immunity. Compare
the Builder's actual reservations and completed exchanges before considering
a release change. No new yield types, persistent flags or additional scans.
"""
from driver import require
from rhai5_delivery import LUA, SQL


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
