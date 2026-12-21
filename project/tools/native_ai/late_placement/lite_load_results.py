"""Paired request-to-playable times from the CSC load study."""
from argparse import ArgumentParser
from collections import defaultdict
import json
from pathlib import Path
from statistics import median


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def summarize(rows):
    groups = defaultdict(dict)
    for row in rows:
        mode = row['mode']
        samples = groups[row['stack'],row['kind']].setdefault(row['label'],{})
        if mode in samples:
            raise ValueError('Duplicate load sample')
        samples[mode] = row['seconds']
    result = {}
    for (stack,kind),samples in sorted(groups.items()):
        complete = {label:pair for label,pair in samples.items() if 'off' in pair and 'lite' in pair}
        report = dict(pairs=len(complete),unpaired=sorted(set(samples)-set(complete)))
        result.setdefault(stack,{})[kind] = report
        if not complete:
            continue
        for mode in ('off','lite'):
            values = [pair[mode] for pair in complete.values()]
            report[mode] = dict(median=round(median(values),3),maximum=max(values))
        report['paired_deltas'] = {k:round(p['lite']-p['off'],3) for k,p in complete.items()}
        baseline = report['off']['median']
        report['delta'] = round(report['lite']['median']-baseline,3)
        report['percent_added'] = round(report['delta']*100/baseline,1)
        report['budget'] = round(max(15,baseline*0.2),3)
        report['within_budget'] = report['delta']<=report['budget']
    return result


def collect(root):
    import driver  # Registers the project game controller for standalone CLI use.
    from full_game_controller.load_timing import parse_phases
    rows, skipped = [], []
    for protocol in sorted(root.glob('*/protocol.json')):
        folder = protocol.parent
        case = load(protocol)
        if case.get('endpoint',1)>1 or case['mode'] not in ('off','lite'):
            continue
        checks = ('session-source-ready','session-closed','package-restored','preferences-restored')
        if not all((folder/(k+'.json')).exists() and load(folder/(k+'.json')).get('verified') for k in checks):
            skipped.append(folder.name)
            continue
        if not (folder/'catalogue.json').is_file() or not (root/(case['stack']+'-opening.json')).is_file():
            skipped.append(folder.name)
            continue
        reference = load(root/(case['stack']+'-opening.json'))
        if case['kind']=='save' and load(folder/'session-load-input.json')['sha256']!=reference['sha256']:
            raise ValueError('Different opening save in '+folder.name)
        if reference['world']!=load(folder/'source.json'):
            raise ValueError('Mismatched map in '+folder.name)
        timing = load(folder/'session-source-ready.json')['loading']
        if case['kind']!=timing['kind'] or timing['turn']!=1:
            raise ValueError('Wrong handoff in '+folder.name)
        # A load-study process owns exactly one launch. Ignore earlier
        # menu-configuration actions before replaying archived phase logs.
        logs = {}
        for name in ('Modding.log','LoadGameViewState.log'):
            if (folder/name).is_file():
                data = (folder/name).read_bytes()
                if name=='Modding.log':
                    _,separator,data = data.rpartition(b'] Stage: Configure Content')
                    if not separator:
                        continue
                logs[name] = data
        timing['phases'] = {**parse_phases(logs),**timing.get('phases',{})}
        rows.append(dict(stack=case['stack'],mode=case['mode'],label=folder.name.split('-')[1],
                         mods=len(case['enabled']),catalogue=load(folder/'catalogue.json'),**timing))
    return dict(summary=summarize(rows),skipped=skipped,samples=rows)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--details',action='store_true')
    args = parser.parse_args()
    data = collect(args.root)
    if not args.details:
        del data['samples']
    print(json.dumps(data,indent=2))
