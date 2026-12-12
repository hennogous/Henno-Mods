"""Reproduce the historical Lua audit from closed T250 controller folders.

The census lacks seller district IDs. A layout here is a physical pair
under one owner, even when a district is re-founded on the same plot.
The host sets label these historical Service definitions only. Ordinary
trades such as a Tailor selling to a Market do not qualify for Sacristan.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

from full_game_results import quarter_rows
from service_proxy_results import base_loss_cohort


HOSTS = {
    'BAKERS': {'DISTRICT_COMMERCIAL_HUB', 'DISTRICT_SUGUBA'},
    'TAILORS': {'DISTRICT_HOLY_SITE', 'DISTRICT_LAVRA'},
}
STEPS = ('districts', 'absent', 'raw', 'buildings', 'operating')

# Analysis labels for these historical Small games. Keep the native
# City Center path separate since its district is present from settling.
ORDINARY = {(industry, '3'): hosts for industry, hosts in HOSTS.items()}
ORDINARY['TAILORS', '2'] = {'DISTRICT_HARBOR','DISTRICT_ROYAL_NAVY_DOCKYARD','DISTRICT_COTHON'}
ORDINARY['BAKERS', '2'] = {'DISTRICT_CITY_CENTER'}


def bottleneck(q, target, stage, ready, buyer):
    """First missing component on this turn, in development order.

    An unfinished host can coexist with missing materials. Count each
    observation once. An 'equipped' link can still lack a Service unlock.
    """
    host = next((x for x in q['customer_hosts'] if x[0]==target), None)
    if not host and ready!='true':
        return 'host_status_unknown'
    unfinished = bool(host and host[2]=='false')
    if not q['complete']:
        return 'both_unfinished' if unfinished else 'quarter_unfinished'
    if unfinished:
        return 'customer_unfinished'
    if not q['ready'] or ready!='true':
        return 'district_damage'
    bases = [working for _,kind,_,working in q['materials'] if kind=='BASE']
    if 'true' not in bases:
        return 'inactive_base' if bases else 'no_base'
    seller = max((value for s,_,value in q['producers'] if s==stage),default='0')
    if seller=='2' and buyer=='2':
        return 'equipped'
    if '1' in (seller,buyer):
        return 'building_damage'
    return 'needs_seller' if buyer=='2' else 'needs_buyer' if seller=='2' else 'needs_both'


def snapshots(arms):
    """One row per physical pair per census so persistent delays recur."""
    counts = {'center': Counter(), 'other': Counter()}
    for arm in arms:
        check_closed(arm)
        seats = set(json.loads((arm/'source.json').read_text(encoding='utf-8-sig'))['original_ai'])
        for turn in range(25,251,25):
            for q in quarter_rows(arm/f'full-census-{turn}.json'):
                if q['player'] not in seats:
                    continue
                for target,stage,host,ready,buyer in q['customers']:
                    if host in ORDINARY.get((q['profile'],stage),()):
                        key = 'center' if host=='DISTRICT_CITY_CENTER' else 'other'
                        counts[key][bottleneck(q,target,stage,ready,buyer)] += 1
    return counts


def state(q, ready, buyer):
    """Return the furthest simultaneous step, never joining across dates."""
    if not q['ready'] or ready != 'true':
        return 'districts'
    base = [working for _, kind, _, working in q['materials'] if kind == 'BASE']
    if not base:
        return 'absent'
    if 'true' not in base:
        return 'raw'
    seller = any(stage == '3' and status == '2' for stage, _, status in q['producers'])
    return 'operating' if seller and buyer == '2' else 'buildings'


def summarize(samples, losses):
    best = {}
    for q in samples:
        for target, stage, host, ready, buyer in q['customers']:
            if stage != '3' or host not in HOSTS.get(q['profile'], ()):
                continue
            key = q['player'], q['plot'], int(target)
            step = state(q, ready, buyer)
            if key not in best or STEPS.index(step) > STEPS.index(best[key][0]):
                best[key] = step, host
    by_quarter = {(x['player'], x['quarter_plot']): x for x in losses}
    counts = Counter(step for step, _ in best.values())
    for (pid, plot, target), (step, host) in best.items():
        loss = by_quarter.get((pid, plot))
        if step != 'absent' or not loss:
            continue
        counts['last_base_lost'] += 1
        if target == loss['supplier_plot']:
            # A Wonder can be abandoned and the site reused by a Hub.
            counts['customer_at_loss' if loss['cause'] == host else 'other_at_loss_' + loss['cause']] += 1
    return counts


def check_closed(arm):
    for name in ('session-closed', 'preferences-restored'):
        if not json.loads((arm / (name + '.json')).read_text(encoding='utf-8-sig'))['verified']:
            raise ValueError(f'Unfinished archive {arm}')


def audit(arm):
    check_closed(arm)
    samples = (q for turn in range(75, 251, 25)
               for q in quarter_rows(arm / f'full-census-{turn}.json'))
    return summarize(samples, base_loss_cohort(arm)['first_loss_cases'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshots',action='store_true',help='Stage 2 and 3 gaps every 25 turns through T250')
    parser.add_argument('arms', type=Path, nargs='+')
    args = parser.parse_args()
    result=snapshots(args.arms) if args.snapshots else sum((audit(arm) for arm in args.arms), Counter())
    print(json.dumps(result, indent=2))
