"""Follow the first local building signal to the next Civ production window.

Offline only. A city can renew an offer, promote it from preparation to
closing, or swap slots. Count one first offer and at most one first closing
signal per player, city handle and building. A later selection or work can
occur after withdrawal. These are elapsed times, not causal attributions.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from statistics import median

from full_game_results import native_rows, segments
from lite_stage3_audit import check_closed
from vocabulary_outcomes import opening_geography


def offers(lines):
    """Match the two local slots to the city whose review just ran.

    New grade messages carry their own city because construction checks
    can precede a different city's review. For older grades and ordinary
    slot changes use the synchronous review's final player and city ID.
    """
    names = defaultdict(set)
    pending = []
    first = {}
    def remember(turn, p, c, center, item, closing):
        offer = first.setdefault((p, c, item), dict(turn=turn, player=p, city=c, center=center,
                                                   item=item, close=None))
        if center != offer['center']:
            raise ValueError('Offer and city review disagree')
        if closing and offer['close'] is None:
            offer['close'] = turn

    for line in lines:
        tag, *fields = line.rstrip().split('\t')
        tag = tag.split(': ')[-1]
        if tag == 'CSC_LOCAL_CUE_FAULT':
            raise ValueError(line)
        if tag in ('CSC_VOCAB_SITE', 'CSC_READY_YIELD', 'CSC_SECOND_READY_YIELD'):
            names[int(fields[1]), int(fields[2])].add(fields[3])
        if tag == 'CSC_LITE_TRADE_GRADE' and len(fields) == 6:
            turn, center, item, grade, p, c = fields
            remember(int(turn),int(p),int(c),int(center),item,grade=='2')
        elif tag in ('CSC_LITE_TRADE_GRADE', 'CSC_LITE_READY_PRODUCER', 'CSC_LITE_SECOND_READY_BUILDING'):
            if fields[-1] != '-':
                grade = tag == 'CSC_LITE_TRADE_GRADE'
                pending.append((int(fields[0]), int(fields[1]), fields[2] if grade else fields[-1],
                                grade and fields[-1] == '2'))
        elif tag == 'CSC_LOCAL_CUE_REVIEW':
            t, p, c = map(int, fields[:3])
            for turn, center, item, closing in pending:
                if turn != t:
                    raise ValueError('Offer and city review disagree')
                remember(turn,p,c,center,item,closing)
            pending.clear()
    if pending:
        raise ValueError('Unfinished city review')
    for (p, c, _), row in first.items():
        labels = names[p, c]
        row['name'] = next(iter(labels)) if len(labels) == 1 else None
        yield row


def follow(proposals, orders, queue):
    # The AI log identifies the player and city name, but a purchase
    # omits the city. Resolve it only through the matching contract.
    submitted = defaultdict(list)
    contracts = {}
    picked = defaultdict(list)
    work = defaultdict(list)
    owners = defaultdict(set)
    for pos, r in enumerate(orders):
        if len(r) < 6 or not r[1].isdigit():
            continue
        t, p, name = int(r[0]), int(r[1]), r[2]
        if name != 'PURCHASE':
            owners[name].add(p)
        if len(r) > 10 and r[5] == 'SUBMITTED' and r[10] == 'Build City Building':
            submitted[p, name, r[7]].append((t, pos, r[9]))
            if r[4].startswith('CONTRACT '):
                contracts[p, r[4], r[7]] = name
        if not r[5].startswith(('UNIT_', 'BUILDING_', 'DISTRICT_', 'PROJECT_')):
            continue
        if name == 'PURCHASE':
            original = contracts.get((p, r[7], r[5])) if len(r) > 7 else None
            if original:
                work[p, original, r[5]].append((t, 'purchase'))
        else:
            picked[p, name].append((t, pos, r[5]))

    # The queue reports no owner. Withhold ambiguous city spending
    # after conquest, even if the name still looks like a unique match.
    for r in queue:
        if len(r) > 4 and len(owners[r[1]]) == 1 and r[3].startswith('BUILDING_') and float(r[2]) > 0:
            work[next(iter(owners[r[1]])), r[1], r[3]].append((int(r[0]), 'production'))

    for offer in proposals:
        p, name, item = offer['player'], offer['name'], offer['item']
        key = p, name, item
        start = offer['turn']
        choices = picked[p, name]
        bid = next((b for b in submitted[key] if b[0] >= start), None)
        chosen = next((t for t, _, kind in choices if t >= start and kind == item), None)
        # Native rows within this single CSV are ordered. Never compare
        # row positions between Lua, city decisions and the build queue.
        earlier = [kind for t, pos, kind in choices if t == bid[0] and pos < bid[1]] if bid else []
        actual = min((event for event in work[key] if event[0] >= start), default=None)
        yield dict(offer, bid=bid[0] if bid else None, value=bid[2] if bid else None,
                   earlier_choice=earlier[-1] if earlier else None, selected=chosen,
                   spending=actual[0] if actual else None, method=actual[1] if actual else None,
                   queue_known=owners[name] == {p})


def granary_context(plans, lines, adjacent):
    """Historical diagnostic for the long lead time at City Centers.

    The old offers omit the seller plot. Only resolve a single observed
    Bakers district beside this center at the time of the offer. Keep the
    owner's district ID through completion even if another city built it.
    """
    history = defaultdict(list)
    completion = {}
    for line in lines:
        if 'CSC_QUARTER_WATCH_SITE\t' not in line:
            continue
        fields = line.rstrip().split('CSC_QUARTER_WATCH_SITE\t', 1)[1]
        data = dict(s.split('=', 1) for s in fields.split('\t') if '=' in s)
        if data['quarterType'] != 'DISTRICT_CSC_BAKERS_QUARTER':
            continue
        owner, plot, district, t = (int(data[k]) for k in ('player','plot','districtID','turn'))
        history[owner, plot].append((t, district, data['complete']=='true'))
        if data['event'] == 'completion':
            completion.setdefault((owner, plot, district), t)
    for row in plans:
        if row['item'] != 'BUILDING_GRANARY':
            continue
        owner = row['player']
        links = {(site, district):done for site in adjacent.get(row['center'], ())
                 for t, district, done in history[owner, site] if t <= row['turn']}
        if len(links) != 1:
            row['bakers'] = 'ambiguous' if links else 'unseen'
            continue
        ((site, district), done), = links.items()
        row['bakers'] = 'built' if done else 'foundation'
        if not done:
            row['quarter_completed'] = completion.get((owner,site,district))


def read(folder):
    check_closed(folder)
    seats = set(json.loads((folder/'source.json').read_text(encoding='utf-8-sig'))['original_ai'])
    # The controller stitches Lua across reloads. The two native CSVs
    # need the archived segments up to the T250 turn-start census.
    with (folder/'Lua.log').open(encoding='utf-8-sig', errors='replace') as stream:
        plans = [row for row in offers(stream) if row['player'] in seats]
        geography = opening_geography(folder)
        if geography:
            stream.seek(0)
            granary_context(plans,stream,{s['index']:s['neighbors'] for s in geography['plots']})
    return list(follow(plans, native_rows(segments(folder, 250), 'AI_CityBuild.csv'),
                       native_rows(segments(folder, 250), 'City_BuildQueue.csv')))


def summary(rows):
    known = [r for r in rows if r['queue_known']]
    timed = [r for r in known if r['turn'] <= 239]
    delays = [r['spending']-r['turn'] for r in timed if r['spending'] is not None]
    requests = [r for r in rows if r['bid'] is not None]
    center = [r for r in timed if r.get('bakers')]
    waits = [r['quarter_completed']-r['turn'] for r in center if r.get('quarter_completed')]
    closing = [r for r in center if r['close'] is not None and r['close'] <= 239]
    before = [r for r in requests if r['earlier_choice'] and r['earlier_choice'] != r['item']
              and (r['selected'] is None or r['selected'] > r['bid'])
              and (r['spending'] is None or r['spending'] > r['bid'])]
    return dict(offers=len(rows), named=sum(bool(r['name']) for r in rows),
                submitted=len(requests), other_choice_before_first_submission=len(before),
                identifiable_queues=len(known), offers_with_ten_turns=len(timed),
                spending_within_ten=sum(d <= 10 for d in delays), eventual_spending=len(delays),
                median_delay_when_spent=median(delays) if delays else None,
                granary=dict(first_offer=Counter(r['bakers'] for r in center),
                             quarter_completions=len(waits), median_to_completion=median(waits) if waits else None,
                             closing_offers=len(closing),
                             spending_on_or_within_ten=sum(r['spending'] is not None and
                                 0 <= r['spending']-r['close'] <= 10 for r in closing)),
                earlier_choices=Counter(r['earlier_choice'] for r in before))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folders', nargs='+', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    records = [row for folder in args.folders for row in read(folder)]
    print(json.dumps(records if args.details else summary(records), indent=2))
