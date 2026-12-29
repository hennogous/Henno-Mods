"""Diagnostic only. Check local adjacency updates against a full pass in Civ VI.

Insert the probe before the event registrations in a disposable gameplay copy.
After adding CSC_ProfileHandler timers, wrap the owner and tile handlers with
wrap(). The reference pass discards every proposed write and restores the
inventory. Its extra runtime excludes this replay from turn comparisons.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

from core_replay_results import read_arm


REFERENCE = r"""
local function postCheck(label,fn)
    return function(...)
        fn(...)
        if not (ExposedMembers and ExposedMembers.CSC_RecordTiming) or refreshing then return end
        local original=A.Write
        local mismatch,reads=0,0
        A.Write=function(plot,rule,count)
            local proxy={}
            function proxy:GetProperty(k)
                reads=reads+1
                return plot:GetProperty(k)
            end
            function proxy:SetProperty(k,v)
                mismatch=mismatch+1
                if mismatch<=3 then print('CSC_SECOND_DELTA',Game.GetCurrentGameTurn(),label,plot:GetIndex(),k,tostring((plot:GetProperty(k))),v) end
            end
            original(proxy,rule,count)
        end
        local priorPlots,priorOwners,priorCities,priorReconciled=previousPlots,previousOwners,previousCities,reconciled
        local ok,err=pcall(refresh)
        previousPlots,previousOwners,previousCities,reconciled=priorPlots,priorOwners,priorCities,priorReconciled
        A.Write=original
        if not ok then error(err) end
        print('CSC_SECOND_CHECK',Game.GetCurrentGameTurn(),label,reads,mismatch)
    end
end
"""


def instrument(source):
    start = '-- A single tile event'
    if source.count(start) != 1 or 'local function postCheck' in source:
        raise ValueError('Check adjacency registration boundary')
    return source.replace(start, REFERENCE + '\n' + start)


def wrap(timed):
    updated, count = re.subn(
        r'\.Add\((CSC_ProfileHandler\(("adjacency\."\.\.(?:"\w+"|name)),(?:ownerChanged|tileChanged)\))\)',
        r'.Add(postCheck(\2,\1))', timed)
    if count != 3:
        raise ValueError('Check scoped handler registrations')
    return updated


def verify(folder):
    run = read_arm(folder)
    log = (folder / 'Lua.log').read_text(encoding='utf-8-sig', errors='replace')
    events = ('PlayerTurnStarted', 'CityTileOwnershipChanged', 'CityProductionCompleted',
              'ResearchCompleted', 'CivicCompleted', 'GovernmentPolicyChanged',
              'GovernmentPolicyObsoleted', 'GovernmentChanged')
    calls = run['timers']['calls']
    expected = Counter({'adjacency.' + e: calls['adjacency.' + e] for e in events})
    rows = re.findall(r'CSC_SECOND_CHECK\s+(\d+)\s+(\S+)\s+(\d+)\s+(\d+)', log)
    actual = Counter(event for _, event, _, _ in rows)
    if not rows or +expected != actual or any(not int(n) for _, _, n, _ in rows):
        raise ValueError(f'Check event coverage {expected} vs {actual}')
    differences = [(t, event, errors) for t, event, _, errors in rows if int(errors)]
    if differences or 'CSC_SECOND_DELTA' in log:
        raise ValueError(f'Full pass would change properties at {differences}')
    return dict(calls=actual, events=len(rows), reads=sum(int(n) for _, _, n, _ in rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    print(json.dumps(verify(parser.parse_args().folder), indent=2))
