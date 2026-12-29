"""Diagnostic-only UI witness for the five Grand Eras notification replays.

Feed instrument() the unmodified reader, candidate, and shared presentation
module before installing the normal replay timer. Append AFTER_TIMER last.
Call ExposedMembers.CSC_CheckAlerts() from PlotInfo after the final census.
No reference call may reach the save writer or native notification manager.
"""

import argparse
import json
from pathlib import Path
import re

PREFIX = r"""
local live, relevant
local function canonical(t)
    if type(t) ~= "table" then
        local s=tostring(t)
        return type(t)..#s..":"..s
    end
    local parts={}
    for k,v in pairs(t) do parts[#parts+1]=canonical(k)..canonical(v) end
    table.sort(parts)
    return "{"..table.concat(parts).."}"
end
local function report(row, player, kind, data, x, y)
    row.sent[#row.sent+1]=canonical({player,kind,data,x,y})
end
local function fresh()
    return {sent={},writes={}}
end
local function same(a,b)
    -- Preserve duplicate notifications, ignoring iteration order within an event.
    table.sort(a.sent)
    table.sort(b.sent)
    return canonical(a)==canonical(b)
end
local function captureInput(key)
    live.saved=ReadCustomData(key)
    return live.saved
end
local function forwardWrite(key,value)
    live.writes[#live.writes+1]={key,value}
    return WriteCustomData(key,value)
end
local function forwardSend(...)
    report(live,...)
    return NotificationManager.SendNotification(...)
end
"""


def once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f'Unexpected UI source around {old!r}')
    return source.replace(old, new)


def isolated(source, name):
    # Keep localization, registry, save normalization and change logic intact.
    body = source[source.index('local function GetSignedAmountText'):
                  source.index('function OnLocalPlayerTurnBegin')]
    body = once(body, 'function OnRefreshCityQuarters()', 'local function refresh()')
    body = once(body, '-- Last step to do is to cache', 'row.state=tCSC_CitiesAbilitiesCurrent\n--')
    return 'local function ' + name + r"""(player, saved, ids, view)
    local row=fresh()
    row.saved=saved
    local sNotificationType
    local Game={GetLocalPlayer=function() return player end}
    local GameEffects=setmetatable({GetModifiers=function() return ids end},{__index=GameEffects})
    local CSC_ServicePresentation={CollectByOwner=function() return view end}
    local function ReadCustomData() return saved end
    local function WriteCustomData(k,v) row.writes[#row.writes+1]={k,v} end
    local NotificationManager={SendNotification=function(...) report(row,...) end}
    """ + body + "\n    refresh()\n    return row\nend\n"


def instrument(original, source, helper):
    # Instrument the actual include's source in this context alone. Capture
    # active attach IDs before subject decoding, including foreign owners.
    # The old per-city reader queries native subjects again after the timer.
    helper = once(helper, 'for _, subject in pairs(GameEffects.GetModifierSubjects',
                  'if relevant then relevant[#relevant+1]=modifier end\n'
                  '            for _, subject in pairs(GameEffects.GetModifierSubjects')
    ui = once(source, 'include("CSC_ServicePresentation")',
              'local CSC_ServicePresentation\ndo\n' + helper + '\nend')
    ui = once(ui, 'local saved = ReadCustomData(key)', 'local saved = captureInput(key)')
    ui = once(ui, '-- Last step to do is to cache', 'live.state=tCSC_CitiesAbilitiesCurrent\n--')
    ui = once(ui, 'WriteCustomData(sCSC_', 'forwardWrite(sCSC_')
    if ui.count('NotificationManager.SendNotification(') != 4:
        raise ValueError('Check notification dispatch paths')
    ui = ui.replace('NotificationManager.SendNotification(', 'forwardSend(')
    return PREFIX + ui + '\n' + isolated(original, 'legacyReader') + isolated(source, 'candidateReader')


AFTER_TIMER = r"""
local timedRefresh=OnRefreshCityQuarters
function OnRefreshCityQuarters()
    local previous,previousIDs=live,relevant
    live,relevant=fresh(),{}
    local player=Game.GetLocalPlayer()
    timedRefresh()
    local reference=legacyReader(player,live.saved,relevant)
    local cities,stacks=0,0
    for _,effects in pairs(live.state or {}) do
        cities=cities+1
        for _,entry in pairs(effects) do stacks=stacks+entry.StackAmount end
    end
    print("CSC_ALERT_LIVE",Game.GetCurrentGameTurn(),player,cities,stacks,#live.sent,#live.writes,same(live,reference) and 1 or 0)
    live,relevant=previous,previousIDs
end

-- Outside the timed window, obtain an independent list of all registered IDs
-- (including inactive ones) and exercise each major's live cities. Simulate
-- first sight, unchanged reload, and losing/gaining one stack. No real writes.
ExposedMembers.CSC_CheckAlerts=function()
    local ids={}
    for _,id in pairs(GameEffects.GetModifiers()) do
        local d=GameEffects.GetModifierDefinition(id)
        if d and mCSC_AbilityAttachModifiers[d.Id] then ids[#ids+1]=id end
    end
    local view=CSC_ServicePresentation.CollectByOwner()
    local checked,mismatch,seen,repeatCount,more,less,removed=0,0,0,0,0,0,0
    for owner=0,7 do
        if Players[owner] then
            local function check(saved)
                local a=legacyReader(owner,saved,ids)
                local b=candidateReader(owner,saved,ids,view)
                checked=checked+1
                if not same(a,b) then mismatch=mismatch+1 end
                return a
            end
            local a=check(nil)
            seen=seen+#a.sent
            local function serialized(delta)
                local saved={}
                for city,effects in pairs(a.state) do
                    saved[city]={}
                    for effect,entry in pairs(effects) do
                        saved[city][DB.MakeHash(effect)]={[DB.MakeHash("StackAmount")]=entry.StackAmount+delta}
                    end
                end
                return saved
            end
            repeatCount=repeatCount+#check(serialized(0)).sent
            more=more+#check(serialized(-1)).sent
            less=less+#check(serialized(1)).sent
            -- A synthetic prior effect in a city without it exercises removal.
            local lost=serialized(0)
            local n=0
            for city,effects in pairs(a.state) do
                for effect in pairs(mCSC_AbilityEffectModifiers) do
                    if not effects[effect] then
                        lost[city][DB.MakeHash(effect)]={[DB.MakeHash("StackAmount")]=1}
                        n=n+1
                        break
                    end
                end
            end
            local sent=#check(lost).sent
            if sent~=n then mismatch=mismatch+1 end
            removed=removed+sent
        end
    end
    return table.concat({#ids,checked,mismatch,seen,repeatCount,more,less,removed},",")
end
"""


def check_alerts(log, receipt, timed):
    """Include untimed load callbacks too. An empty log cannot pass parity."""
    events = [list(map(int, row.split())) for row in
              re.findall(r'CSC_ALERT_LIVE\t([^\r\n]+)', log)]
    if not timed or len(events) < timed or any(len(e) != 7 or e[6] != 1 for e in events):
        raise ValueError('Missing or divergent live notification comparison')
    matches = re.findall(r'CSC_ALERT_CENSUS\s+true\s+([0-9,]+)', receipt)
    if len(matches) != 1:
        raise ValueError('Expected one successful eight-player notification audit')
    ids, cases, errors, first, repeats, gained, lost, removed = map(int, matches[0].split(','))
    if not ids or cases != 40 or errors or repeats or gained != first or lost != first or not removed:
        raise ValueError('Incomplete endpoint audit or inconsistent save handling')
    return dict(refreshes=len(events), stacks_seen=sum(e[3] for e in events),
                sent=sum(e[4] for e in events), writes=sum(e[5] for e in events),
                endpoint_cases=cases, registered_instances=ids, first=first, repeats=repeats,
                gained=gained, lost=lost, removed=removed)


def post_clock(folder):
    """Elapsed time to the next controller request, including polling and UI work."""
    log = (folder / 'Lua.log').read_text(encoding='utf-8-sig', errors='replace')
    ticks = re.findall(r'CSC_GUIDANCE_CLOCK (225|230) ([0-9.]+)', log)
    journal = (folder / 'controller-journal.ndjson').read_text(encoding='utf-8-sig')
    requests = [(e['label'][-3:], e['started_unix']) for e in map(json.loads, journal.splitlines())
                if e['event'] == 'command-begin' and e['label'].startswith('profile-dump-')]
    if any([t for t, _ in rows] != ['225', '230'] for rows in (ticks, requests)):
        raise ValueError(f'Check handoff markers in {folder}')
    return {t: stamp - float(start) for (t, start), (_, stamp) in zip(ticks, requests)}


def compare(original, candidate, name):
    from compare_population_replays import result
    from core_replay_results import read_arm
    row = result(original, candidate, name)
    timers = [read_arm(folder / name)['timers'] for folder in (original, candidate)]
    row['post_clock'] = [post_clock(folder / name) for folder in (original, candidate)]
    row['notifications'] = [dict(per_turn=t['per_turn']['notifications'],
                                 calls=t['calls']['notifications'],
                                 peak=t['max_callback']['notifications']) for t in timers]
    if name != 'singleClock':  # Byte-identical control has no extra audit code.
        folder = candidate / name
        row['alerts'] = check_alerts(
            (folder / 'Lua.log').read_text(encoding='utf-8-sig', errors='replace'),
            (folder / 'notifications.txt').read_text(encoding='utf-8-sig'),
            timers[1]['calls']['notifications'])
    return row


if __name__ == '__main__':
    from core_replay_results import ARMS
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    parser.add_argument('candidate', type=Path)
    args = parser.parse_args()
    arms = {name: compare(args.original, args.candidate, name) for name in ARMS}
    print(json.dumps(arms, indent=2))
    if not all(row['parity'] for row in arms.values()):
        raise SystemExit('Investigate gameplay differences.')
