"""Replay-only timer for the entire standalone Lite turn pass.

Gameplay os.clock reports whole seconds on Shadow. PlotInfo exposes a
fractional timer. Bracket the callback in a separate diagnostic pin and
return the number only to the logger, never to the decision code. Nothing
here is installed as part of CSC or its ordinary benchmark.
"""
import math
import re
from statistics import mean

from driver import require, read, write_json
from economy_guidance_timing import observed_turns
from rhai5_delivery import LUA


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
