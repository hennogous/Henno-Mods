"""Replay logged Lite publications against a larger, real gameplay catalogue.

The old log records positive publications, including full expression changes.
It does not record every withdrawal. Treat each city-turn as a test vector,
then withdraw it before the next. This tests the exact Lua-to-SQL switches,
independently of game decisions and later Service outcomes.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sqlite3

from lupa.lua51 import LuaRuntime

from test_lite_site_gates import publisher


EVENTS = re.compile(r'\b(CSC_LIGHT_CUSTOMER|CSC_LITE_SUPPLY_GUARD|CSC_LITE_EXACT_SUPPLIER_GUARD|'
                    r'CSC_LITE_SERVICE_SITE_PATTERN)\t(.+)$')


def publications(log):
    groups = defaultdict(dict)
    counts = Counter()
    with log.open(encoding='utf-8-sig',errors='replace') as stream:
        for line in stream:
            event = EVENTS.search(line)
            if not event:
                continue
            kind, fields = event.groups()
            turn,player,city,host,*values = fields.split()
            bundle = groups[turn,player,city]
            counts[kind] += 1
            if kind=='CSC_LIGHT_CUSTOMER':
                plot,clue,priority = values
                bundle['hint'] = ['CSC_AI_CUSTOMER_HINT_'+host+'__'+clue]
            elif kind=='CSC_LITE_SUPPLY_GUARD':
                clue, = values
                bundle['guard_'+host] = ['CSC_AI_GUARD_'+host+'__'+clue]
            else:
                plot,gain,rules = values
                bundle['pattern'] = rules.split(',')
    return [set(rule for part in b.values() for rule in part) for b in groups.values()],counts


def check(db,logs):
    codes = dict(db.execute('SELECT Rule,Code FROM CSC_AI_LiteGateCodes'))
    # Index each rule under one of its required checks. A false positive
    # must pass this check too. No need to evaluate 68,000 sets per sample.
    required = defaultdict(set)
    for rule,gate in db.execute("""SELECT RequirementSetId,RequirementId
            FROM RequirementSetRequirements WHERE RequirementId GLOB 'CSC_AL_*'"""):
        required[rule].add(gate)
    candidates = defaultdict(set)
    if set(codes)!=set(required):
        raise ValueError('Different Lua and SQL vocabularies')
    for rule,gates in required.items():
        candidates[min(gates)].add(rule)
    vm = LuaRuntime()
    writer = publisher(vm,codes)
    city = vm.execute("""
        local flags,active={},{}
        return {GetProperty=function(_,k)return flags[k]end,
                SetProperty=function(_,k,v)
                    flags[k]=v
                    if k:match('^CSC_AL_[CG]%d') then active[k]=(v>=1) or nil end
                end, active=active}
    """)
    results = {}
    seen,distinct = set(),set()
    for log in logs:
        groups,events = publications(log)
        if not groups:
            raise ValueError(f'No publications in {log}')
        for wanted in groups:
            distinct.update(wanted)
            signature = tuple(sorted(wanted))
            if signature in seen:
                continue
            seen.add(signature)
            if not wanted <= codes.keys():
                raise ValueError(f'Clues missing from the new catalogue: {wanted-codes.keys()}')
            for rule in signature:
                writer.set(city,rule,1)
            active = set(city.active.keys())
            possible = set().union(*(candidates[key] for key in active))
            matched = {rule for rule in possible if required[rule]<=active}
            if matched!=wanted:
                raise ValueError(f'{log} missing {wanted-matched}, added {matched-wanted}')
            for rule in reversed(signature):
                writer.set(city,rule,0)
            if list(city.active.keys()):
                raise ValueError(f'Incomplete withdrawal {signature}')
        results[str(log)] = dict(vectors=len(groups),events=events)
    return dict(catalogue=len(codes),distinct_signals=len(distinct),
                unique_vectors=len(seen),vectors=sum(x['vectors'] for x in results.values()),
                events=sum(sum(x['events'].values()) for x in results.values()),sources=results)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('database',type=Path)
    parser.add_argument('logs',type=Path,nargs='+')
    args = parser.parse_args()
    db = sqlite3.connect(args.database.resolve().as_uri()+'?mode=ro',uri=True)
    try:
        print(json.dumps(check(db,args.logs),indent=2))
    finally:
        db.close()
