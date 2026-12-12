"""Read the controller-only Workshop cooperation probe at actual district choices.

Each eligible comparison already has an owned plot, working supply and an
opposite district. Preserve all foundations from that pass since a city may
fill two slots, or use one for a Dam. K243 supplies the final score after
displacement and reservation rules. Never recompute that value from TileScore.
"""
import argparse
import json
from pathlib import Path

from driver import load, require
from vocabulary_outcomes import RHAI5_PLACEMENT, RHAI5_FINAL_SCORE


def opportunities(lines, width):
    by_key = {}
    current = None
    for line in lines:
        tag, *fields = line.rstrip().split('\t')
        tag = tag.split(': ')[-1]
        if tag in ('CSC_LOCAL_CUE_FAULT','CSC_EXCHANGE_ADJUSTMENT_FAULT'):
            raise ValueError(line)
        if tag == 'CSC_WORKSHOP_CUSTOMER_PASS':
            current = tuple(map(int,fields))
            offers = {}
        elif tag == 'CSC_EXCHANGE_ADJUSTMENT':
            t, p, c, kind, site, q, h, paid, gap, applied = fields
            require(current == (int(t),int(p),int(c)), 'Adjustment outside observed city pass')
            key = (*current,int(q),int(h),kind,int(site))
            # Multiple calls can quote the same tile in a multi-slot city.
            # Keep the first comparison and only count placements after it.
            if key not in by_key:
                by_key[key] = dict(turn=int(t), player=int(p), city=int(c), kind=kind, plot=int(site),
                                   quarter=int(q), customer=int(h), private=float(paid), gap=float(gap),
                                   applied=float(applied), choices=[])
                offers[key] = by_key[key]
        elif current and 'RH_m028:' in line and 'K243 T' in line:
            match = RHAI5_PLACEMENT.search(line)
            if not match:
                continue
            t,p,city,kind,x,y = match.groups()
            if current[:2] != (int(t),int(p)):
                continue
            final = RHAI5_FINAL_SCORE.search(line)
            choice = dict(name=city,kind=kind,plot=int(y)*width+int(x),
                          final=float(final[1]) if final else None)
            for item in offers.values():
                item['choices'].append(choice)
    for key, row in by_key.items():
        row['chosen'] = any((item['kind'],item['plot']) == key[-2:] for item in row['choices'])
    return by_key


def compare(pair, label='exchange2', budget=12):
    width = load(pair.parent/'source.json')['map_signature'][0]
    arms, signatures = [], []
    for amount in (0,budget):
        arm = pair/f'delivery-{label}-cooperation{amount}'
        for receipt in ('session-closed.json','preferences-restored.json'):
            require(load(arm/receipt)['verified'], 'Open or unrestored replay')
        inputs = load(arm/'result.json')['inputs']
        require(inputs['exchange_budget']==amount, 'Wrong controller budget')
        signatures.append({k:v for k,v in inputs.items()
                           if k not in ('exchange_budget','workshop_customer_observer')})
        with (arm/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
            arms.append(opportunities(stream,width))
    require(signatures[0]==signatures[1], 'Use the same save, window and pinned Lite files')
    zero, trial = arms
    matched = [dict(control=zero[k],trial=trial[k]) for k in sorted(zero.keys() & trial.keys())]
    return dict(control_only=[zero[k] for k in sorted(zero.keys()-trial.keys())],
                trial_only=[trial[k] for k in sorted(trial.keys()-zero.keys())],matched=matched)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pair',type=Path)
    parser.add_argument('--budget',type=int,choices=(12,24),default=12)
    args = parser.parse_args()
    print(json.dumps(compare(args.pair,budget=args.budget),indent=2))
