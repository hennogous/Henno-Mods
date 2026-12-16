"""Replay-only timer for the entire standalone Lite turn pass.

Gameplay os.clock reports whole seconds on Shadow. PlotInfo exposes a
fractional timer. Bracket the callback in a separate diagnostic pin and
return the number only to the logger, never to the decision code. Nothing
here is installed as part of CSC or its ordinary benchmark.
"""
import gzip
import json
import math
import re
from statistics import mean

from driver import require, read, write_json
from economy_guidance_timing import observed_turns
from rhai5_delivery import LUA, SQL


def unused_feature_pin(payload, opening):
    """Timing diagnostic only. Vary unbound definitions at fixed yield count.

    A recorded map supplies the absent natural wonders. Omit only those
    names when generating the three private clue catalogues. No map data
    reaches the planner, and no existing feature, yield or site changes.
    Never use a map-dependent vocabulary for a release or qualification.
    """
    with gzip.open(opening,'rt',encoding='utf-8-sig') as stream:
        world=json.load(stream)
    require(len(world['plots'])==world['width']*world['height'] and
            {p['index'] for p in world['plots']}==set(range(len(world['plots']))),
            'Need a complete recorded map')
    names={f['type'] for f in world['features'] if f['natural_wonder']}
    absent=sorted(names-{p.get('feature') for p in world['plots']})
    require(absent and all(re.fullmatch('FEATURE_[A-Z0-9_]+',f) for f in absent),
            'Check absent feature identifiers')
    old='FROM Features UNION ALL'
    sql=payload[SQL].decode()
    require(sql.count(old)==3,'Review the private feature generators')
    skip=','.join("'"+f+"'" for f in absent)
    new=f'FROM Features WHERE NaturalWonder=0 OR FeatureType NOT IN ({skip}) UNION ALL'
    return {**payload,SQL:sql.replace(old,new).encode()},absent


def rule_counts(db):
    """Read the actual loaded names, excluding other mods and game definitions."""
    counts={}
    for table,key in [('Modifiers','ModifierId'),('Requirements','RequirementId'),
                      ('RequirementSets','RequirementSetId'),('AiFavoredItems','ListType')]:
        counts[table]=db.execute(f"SELECT COUNT(*) FROM {table} WHERE {key} GLOB 'CSC_AI_*'").fetchone()[0]
    counts['yields']=db.execute('SELECT COUNT(*) FROM Yields').fetchone()[0]
    counts['features']=dict(db.execute("""SELECT Value,COUNT(*) FROM ModifierArguments
        WHERE ModifierId GLOB 'CSC_AI_*' AND Name='FeatureType' GROUP BY Value"""))
    return counts


def extra_yield_pin(payload):
    """Replay-only marginal cost of a second recovery-sized yield catalogue.

    Add one empty yield per authored recovery edge after the existing
    yields. Leave it out of strategies, forecasts and adjacencies. The
    quiet build's real edges keep their prices, even during a repair.
    """
    sql=payload[SQL].decode()
    require(sql.count('CREATE TABLE CSC_AI_RecoverJobs AS')==1 and 'YIELD_CSC_TIMING_' not in sql,
            'Expected an unchanged recovery catalogue')
    return {**payload,SQL:(sql+"""
INSERT INTO Types (Type, Kind)
SELECT 'YIELD_CSC_TIMING_' || Signal, 'KIND_YIELD'
FROM CSC_AI_RecoverJobs ORDER BY Signal;
INSERT INTO Yields (YieldType, Name, IconString, OccupiedCityChange, DefaultValue)
SELECT 'YIELD_CSC_TIMING_' || Signal, 'LOC_CSC_AI_PLACEMENT_NAME', '', 0, 1
FROM CSC_AI_RecoverJobs ORDER BY Signal;
""").encode()}


def stock_timing_sql():
    """Diagnostic stack only. Match 21 total columns without any Lite policy.

    The controller stages this in place of its pinned connector. Use
    unique timing IDs so the ordinary placement checks still apply.
    """
    rows=',\n'.join(f"('YIELD_CSC_TIMING_{i:02d}', 'KIND_YIELD')" for i in range(1,16))
    return f"""INSERT INTO Types (Type, Kind) VALUES
{rows};
INSERT INTO Yields (YieldType, Name, IconString, OccupiedCityChange, DefaultValue)
SELECT Type, 'LOC_CSC_AI_PLACEMENT_NAME', '', 0, 1 FROM Types
WHERE Type GLOB 'YIELD_CSC_TIMING_*' ORDER BY Type;
""".encode()


def verify_extra_yields(db, *, stock=False):
    """Check the database actually loaded the extra, unreferenced types."""
    jobs=15 if stock else db.execute("SELECT COUNT(*) FROM CSC_AI_RecoverJobs").fetchone()[0]
    count=db.execute("SELECT COUNT(*) FROM Yields WHERE YieldType GLOB 'YIELD_CSC_TIMING_*'").fetchone()[0]
    require(jobs==count and count>0, 'Wrong timing yield count')
    for table,column in [('AiFavoredItems','Item'),('ModifierArguments','Value'),('Adjacency_YieldChanges','YieldType')]:
        require(not db.execute(f"SELECT 1 FROM {table} WHERE {column} GLOB 'YIELD_CSC_TIMING_*'").fetchone(),
                'Unexpected timing yield reference')
    total=db.execute('SELECT COUNT(*) FROM Yields').fetchone()[0]
    if stock:
        require(total==21 and not db.execute("""SELECT 1 FROM Yields
                WHERE YieldType GLOB 'YIELD_CSC_AI_*'""").fetchone() and
                not db.execute("""SELECT 1 FROM sqlite_master WHERE name='CSC_AI_LiteProfile'""").fetchone(),
                'Expected six stock yields and only fifteen empty additions')
    return dict(extra=count,total=total)


def timed_pin(payload, *, quiet, skip_after=None):
    """Keep the saved modifiers. Only the diagnostic third arm omits the pass."""
    data = dict(payload)
    lua = data[LUA].decode()
    before = 'local started = clock and clock()'
    after = "if started then print('CSC_LOCAL_CUE_LUA_MICROS'"
    require(lua.count(before)==lua.count(after)==1 and lua.count('local traceLite = true')==1,
            'Expected the traced standalone pin')
    lua = lua.replace(before, before+"""
    local now = ExposedMembers and ExposedMembers.CSC_ReplaySeconds
    local sampled,begin = pcall(now)
""").replace(after, """
    if sampled and type(begin)=='number' then
        local done,finish = pcall(now)
        if done and type(finish)=='number' and finish>=begin then
            logLite('CSC_PASS_SECONDS',turn,string.format('%.6f',finish-begin))
        end
    end
    """+after)
    if quiet:
        # Preserve the loader and completed-survey receipts checked by the
        # ordinary game controller. The other trace-only properties stay off.
        marker = "if traceLite or event == 'CSC_LOCAL_CUE_FAULT'"
        require(lua.count(marker)==1,'Unknown trace switch')
        lua = lua.replace('local traceLite = true','local traceLite = false').replace(
            marker, marker+" or event=='CSC_LOCAL_CUE_REVIEW' or event=='CSC_LOCAL_CUE_INSTALLED'")
    if skip_after is not None:
        # A fixed gameplay turn sets the boundary. Clock availability has
        # no influence on what runs. Saved rules, ordinary game events and
        # expired requests continue to function independently of this pass.
        loop='for _, player in ipairs(PlayerManager.GetAliveMajors()) do reviewPlayer(player,turn) end'
        require(type(skip_after) is int and skip_after>0 and quiet and lua.count(loop)==1,
                'Use the quiet pin and a positive saved turn for omission')
        lua=lua.replace(loop,f"""if turn>{skip_after} then
            logLite('CSC_PASS_SKIPPED',turn)
        else
            {loop}
        end""")
    data[LUA] = lua.encode()
    return data


def install(c):
    # lightweight_guidance.observers has registered the turn and popup
    # clocks. Install only the read-only bridge to time the gameplay pass.
    response=c.cmd("""
local seconds=assert(Automation.GetTime)
assert(type(seconds())=='number')
ExposedMembers.CSC_ReplaySeconds=function() return seconds() end
print('CSC_REPLAY_TIMER_READY')
""",'PlotInfo','install-standalone-replay-timer')
    require('CSC_REPLAY_TIMER_READY' in response,'Missing UI timer')


def dormant_trial(c, seats, start):
    """Replay only. Increase the cost of retaining *unused* Quarter bindings.

    The historical B terrain switch is still registered for old saves,
    but the current pin only publishes F/X or signed terms. Reject a save
    with this switch already in use. Never set its activating property.
    Compare against the identical quiet release and saved opening. The
    one-time attachment occurs before the first timed autoplay interval.
    """
    require(seats and all(type(pid) is int and pid>=0 for pid in seats)
            and type(start) is int and start>0, 'Unknown timer seats or turn')
    script = 'local seats={'+','.join(map(str,sorted(seats)))+'}\n'+f'local saved={start}\n'+"""
assert(Game.GetCurrentGameTurn()==saved)
local rules={}
for row in GameInfo.Modifiers() do
    if row.ModifierId:match('^CSC_AI_VOC_DISTRICT_CSC_.+_QUARTER__B_TERRAIN_') then
        rules[#rules+1]=row.ModifierId
    end
end
table.sort(rules)
assert(#rules>0)
local cities={}
for _,pid in ipairs(seats) do
    local player=assert(Players[pid])
    for _,city in player:GetCities():Members() do
        local center=Map.GetPlot(city:GetX(),city:GetY())
        for _,id in ipairs(rules) do
            assert(not city:GetProperty(id..'_BOUND') and (center:GetProperty(id) or 0)==0)
        end
        cities[#cities+1]=city
    end
end
local total=0
for _,city in ipairs(cities) do
    for _,id in ipairs(rules) do
        local receipt=city:AttachModifierByID(id)
        assert(type(receipt)=='number' and receipt>=0)
        total=total+1
    end
end
print('CSC_DORMANT_ATTACHED',total,#cities,#rules)
"""
    raw=c.cmd(script,'GameCore_Tuner','measure-unused-attachments')
    attached=re.search(r'CSC_DORMANT_ATTACHED\s+(\d+)\s+(\d+)\s+(\d+)',raw)
    require(attached is not None, 'Inactive rules were unavailable or already used')
    count,cities,rules=map(int,attached.groups())
    require(count>0 and count==cities*rules,'Unexpected number of trial rules')
    verify="""
local total,applied=0,0
for _,id in pairs(GameEffects.GetModifiers()) do
    local row=GameEffects.GetModifierDefinition(id)
    if row and row.Id and row.Id:match('^CSC_AI_VOC_DISTRICT_CSC_.+_QUARTER__B_TERRAIN_') then
        total=total+1
        applied=applied+GameEffects.GetModifierSubjectCount(id)
    end
end
print('CSC_DORMANT_CHECK',total,applied)
"""
    raw=c.cmd(verify,'PlotInfo','verify-unused-attachments')
    observed=re.search(r'CSC_DORMANT_CHECK\s+(\d+)\s+(\d+)',raw)
    require(observed and tuple(map(int,observed.groups()))==(count,0),
            'Mismatch between retained and unused rules')
    return dict(bound=count,cities=cities,per_city=rules,subjects=0)


def samples(log, first, last):
    measured={}
    for t,elapsed in re.findall(r'CSC_PASS_SECONDS\s+(\d+)\s+([\d.]+)',log):
        turn,seconds=int(t),float(elapsed)
        if first<=turn<=last:
            require(turn not in measured and math.isfinite(seconds), 'Ambiguous planner timer')
            measured[turn]=seconds
    require(set(measured)==set(range(first,last+1)), 'Incomplete planner timing')
    require(any(x>0 for x in measured.values()), 'Clock did not advance inside the callback')
    return measured


def verify_omission(log,start,end):
    skips=[int(t) for t in re.findall(r'CSC_PASS_SKIPPED\s+(\d+)',log)]
    require(skips==list(range(start+1,end+1)),'Missing or unexpected omitted turn')
    require('CSC_LOCAL_CUE_FAULT' not in log and 'Runtime Error' not in log
            and all(int(t)<=start for t in re.findall(r'CSC_LOCAL_CUE_REVIEW\s+(\d+)',log)),
            'Unexpected reviews or errors during omission')


def report(out, start, end, skipped=False):
    log=read(out/'Lua.log')
    # The observer can finish autoplay before the final UI TurnBegin.
    # A missing interior clock remains a failure. The empty pass need not
    # span a measurable clock tick. Never present it as a zero-cost sample.
    last=end if re.search(rf'CSC_GUIDANCE_CLOCK\s+{end}\s',log) else end-1
    clean,excluded,_=observed_turns(out,last,start+1)
    callbacks={} if skipped else samples(log,start+1,last)
    write_json(out/'planner-clock.json',dict(skipped=skipped,callbacks=callbacks,clean=clean,
               excluded={k:sorted(v) for k,v in excluded.items()},
               average=mean(callbacks.values()) if callbacks else None,
               maximum=max(callbacks.values()) if callbacks else None))
