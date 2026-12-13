"""Compare completed standalone Lite controls and candidates in a pinned study.

The game controller owns saves, timed turns and profile restoration. This
offline reader joins its existing reports to the supplier transition log.
Group by seed first so a different starting map can never supply the
denominator for a treatment. Each profile may also be inspected alone.
"""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from statistics import median

from driver import load, require, sha
from lightweight_results import compare
from lite_supply_history import summarize
from service_proxy_results import STOREKEEPER, base_loss_cohort


def verify_game(root, folder, seed, profile, opening):
    protocol = load(folder/'protocol.json')
    receipt = load(root/('release-'+profile)/'identity.json')
    require(protocol['seed'] == seed and protocol['turn'] == 250 and
            protocol['mode'] == 'native' and not protocol.get('rhai5') and
            protocol['shared_save'] == opening and protocol['lite_release'] == receipt['files'],
            f'Unexpected game identity for {folder}')
    require(receipt['base'] == sha(root/'candidate.modinfo') and
            all(sha(folder/'lite-release'/name) == digest for name, digest in receipt['files'].items()),
            f'Different release or gameplay manifest in {folder}')
    require(all(load(folder/(k+'.json'))['verified'] for k in ('session-closed','preferences-restored')),
            f'Game has not closed cleanly in {folder}')
    enabled = load(folder/'native-menu-configuration.json')['enabled_mod_ids']
    require(set(enabled) == {load(root/'study.json')['pins']['packages']['csc']['id']},
            f'Expected CSC alone in {folder}')
    require((folder/'measured.json').is_file(), f'Incomplete timing in {folder}')


def one_seed(root, seed, profiles):
    folder = root/str(seed)
    opening = load(folder/'opening/checkpoint.json')['sha256']
    require(sha(folder/'opening/opening.Civ6Save') == opening, 'Opening save differs')
    runs = {profile:folder/f'lite-standalone-{profile}-t250' for profile in profiles}
    for profile, arm in runs.items():
        verify_game(root, arm, seed, profile, opening)
    data = compare(list(runs.values()))
    results = {}
    for profile, arm in runs.items():
        report = data['arms'][arm.name]
        require(not report['unresolved_service_samples'] and report['last_supplier_losses'] is not None,
                f'Incomplete Service or supply ledger in {arm}')
        history = summarize(arm)
        interruptions = history['working_interruptions']
        recovered = [e for e in interruptions if 'back' in e]
        counts = {name:row['active_chain_turns'] for name,row in report['services'].items()}
        chains = {name:row['chains'] for name,row in report['services'].items()}
        results[profile] = dict(
            turns=sum(counts.values()), non_storekeeper=sum(counts.values())-counts.get(STOREKEEPER,0),
            by_service=counts, chains=chains, active_at_end=report.get('endpoint_services'),
            service_interruptions=report['service_interruptions'],
            service_resumptions=report['service_resumptions'],
            supply_service_gaps=history['supply_service_gaps'],
            cohorts=history['cohorts'], working_losses=len(interruptions),
            returned=len(recovered), same_plot=sum(e['same_plot'] for e in recovered),
            median_turns_to_supply=median(e['delay'] for e in recovered) if recovered else None,
            harvests=base_loss_cohort(arm)['harvest_jobs']['cases'],
            quarters=report['quarters'], economy=report['economy'], turn_seconds=report['turn_seconds'])
    return dict(seed=seed, opening=opening, common_samples=data['common_service_samples'],
                common_popup_free=data['common_popup_free_turns'], profiles=results)


def pooled(games, profile):
    arms = [game['profiles'][profile] for game in games]
    total = sum(arm['turns'] for arm in arms)
    other = sum(arm['non_storekeeper'] for arm in arms)
    services, chains, economy = Counter(), Counter(), Counter()
    for arm in arms:
        services.update(arm['by_service'])
        chains.update(arm['chains'])
        economy.update(arm['economy'])
    cohorts = {}
    for material in ('base','specialty'):
        cohorts[material] = {}
        for window in ('100','all'):
            counts = Counter()
            for arm in arms:
                cohort = arm['cohorts'][material][window]
                counts.update({k:v for k,v in cohort.items() if isinstance(v,int)})
            # Pool counts rather than averaging rates across maps with very
            # different numbers of exposed Quarters. No exposure has no rate.
            cohorts[material][window] = dict(counts, decision_rate=(
                counts['lost_to_decisions']/counts['exposed'] if counts['exposed'] else None))
    mean = sum(game['common_popup_free']*game['profiles'][profile]['turn_seconds']['mean']
               for game in games)/sum(game['common_popup_free'] for game in games)
    gaps = [a['supply_service_gaps'] for a in arms]
    delays = sorted(turns for g in gaps for turns in g['delays'])
    return dict(turns=total, non_storekeeper=other, by_service=dict(services), chains=dict(chains), cohorts=cohorts,
                supply_service_gaps=dict(interrupted=sum(g['interrupted'] for g in gaps),
                                         resumed=len(delays), delays=delays),
                economy=dict(economy), mean_seconds=mean, max_seconds=max(a['turn_seconds']['maximum'] for a in arms))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('profiles',nargs='+')
    parser.add_argument('--seeds',type=int,nargs='+')
    args = parser.parse_args()
    seeds = args.seeds or load(args.root/'study.json')['seeds']
    require(len(seeds)==len(set(seeds)) and len(args.profiles)==len(set(args.profiles)), 'Repeated game')
    games = [one_seed(args.root,seed,args.profiles) for seed in seeds]
    print(json.dumps(dict(games=games, pooled={p:pooled(games,p) for p in args.profiles}),indent=2))
