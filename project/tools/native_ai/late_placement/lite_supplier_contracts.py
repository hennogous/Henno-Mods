"""Find the last opportunity to defend a Base before a district request.

Offline only. A review is an opportunity to inspect the site. Specific
guard traces can record a new binding, a check or a failed search. Silence
cannot tell us whether an earlier rule was still active on the plot.
"""
import json
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

from driver import load
from lite_customer_investment_results import district_contracts, winning_request
from lite_investment_results import district_starts
from lite_supply_history import events


def district_losses(quarters, losses):
    """Same first-loss cohort as the retention report, even for shared plots."""
    first = {}
    for row in sorted(losses, key=lambda x: x['turn']):
        key = row['key']
        if row['material'] != 'base' or not quarters[key]['base']:
            continue
        if first.setdefault(key, row['turn']) != row['turn']:
            continue
        if row['cause'].startswith('DISTRICT_') and row['cause'] != 'DISTRICT_WONDER':
            yield row


def trace(folder):
    with (folder/'Lua.log').open(encoding='utf-8-sig', errors='replace') as stream:
        quarters, losses, _ = events(stream, set(load(folder/'source.json')['original_ai']))
    starts, _ = district_starts(folder)
    _, submitted, selected = district_contracts(folder)
    names, reviews, guards = defaultdict(set), defaultdict(list), defaultdict(list)
    with (folder/'Lua.log').open(encoding='utf-8-sig', errors='replace') as stream:
        for line in stream:
            if not any(k in line for k in ('CSC_LOCAL_CUE_REVIEW', 'CSC_VOCAB_SITE',
                                            'CSC_READY_YIELD', 'GUARD', 'CSC_LITE_LAST_BASE')):
                continue
            prefix, *a = line.rstrip().split('\t')
            tag = prefix.split(': ')[-1]
            if tag in ('CSC_VOCAB_SITE', 'CSC_READY_YIELD') and a[3].startswith('LOC_'):
                names[int(a[1]), int(a[2])].add(a[3])
            elif tag == 'CSC_LOCAL_CUE_REVIEW':
                reviews[int(a[1]), int(a[2])].append(int(a[0]))
            elif (tag.startswith('CSC_LITE_') and len(a) >= 4 and
                  ('GUARD' in tag or tag == 'CSC_LITE_LAST_BASE') and a[3].startswith('DISTRICT_')):
                guards[int(a[1]), int(a[2])].append((int(a[0]), a[3], tag[9:], *a[4:]))

    owners = Counter((p, n) for (p, _), aliases in names.items() for n in aliases)
    for loss in district_losses(quarters, losses):
        p, q, _ = loss['key']
        host, tile = loss['cause'], loss['supplier']
        founded = quarters[loss['key']]['turn']
        out = dict(player=p, quarter=q, founded=founded, tile=tile, host=host, loss=loss['turn'])
        # A neighboring city can overwrite another city's supplier. The
        # district's plot and first physical appearance identify the buyer.
        matches = [(c, t) for (pid, c), rows in starts.items() if pid == p
                   for t, i, d in rows if i == tile and d == host and t in (loss['turn']-1, loss['turn'])]
        if len(matches) == 1:
            city, start = matches[0]
            aliases = names[p, city]
            name = next(iter(aliases)) if len(aliases) == 1 else None
            if owners[p, name] != 1:
                name = None
            contract, bid = winning_request(p, name, host, start, submitted, selected)
            out.update(city=city, name=name, start=start, contract=contract, bid=bid)
            if bid is not None:
                # Exclude both boundary turns because a review could run
                # before the Quarter exists or after the contract was made.
                prior = [t for t in reviews[p, city] if founded < t < bid]
                out['review'] = max(prior, default=None)
                out['same_host'] = [r for r in guards[p, city] if founded < r[0] < bid and r[1] == host]
                out['other_exact'] = [r for r in guards[p, city] if founded < r[0] < bid
                                      and r[1] != host and r[2] == 'EXACT_SUPPLIER_GUARD'
                                      and int(r[3]) == tile]
        yield out


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    print(json.dumps(list(trace(parser.parse_args().folder)), indent=2))
