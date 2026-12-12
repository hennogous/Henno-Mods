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


def audit(arm):
    for name in ('session-closed', 'preferences-restored'):
        if not json.loads((arm / (name + '.json')).read_text(encoding='utf-8-sig'))['verified']:
            raise ValueError(f'Unfinished archive {arm}')
    samples = (q for turn in range(75, 251, 25)
               for q in quarter_rows(arm / f'full-census-{turn}.json'))
    return summarize(samples, base_loss_cohort(arm)['first_loss_cases'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arms', type=Path, nargs='+')
    args = parser.parse_args()
    print(json.dumps(sum((audit(arm) for arm in args.arms), Counter()), indent=2))
