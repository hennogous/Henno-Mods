"""Compare matched RHAI5 controls and treatments to standalone Lite across nominal seeds."""
import argparse
import json
from pathlib import Path

from driver import load, require, write_json
from large_guidance_benchmark import benchmark_results
from vocabulary_outcomes import read as site_choices


def parity(groups):
    results = {}
    totals = {arm:{'total':0,'non_storekeeper':0,'without_base':0} for arm in ('control','treatment','standalone')}
    versions = {}
    for control,treatment,standalone in groups:
        seed = str(load(control/'protocol.json')['seed'])
        require(seed not in results, 'Each seed counts once')
        # Use the same Service and clean clock intervals for all three arms.
        # The comparison validates the separate opening used by standalone.
        comparison = benchmark_results([control,treatment],standalone_lite_reference=standalone)
        results[seed] = comparison
        comparison['roles'] = {}
        for role,folder in [('control',control),('treatment',treatment),('standalone',standalone)]:
            data = load(folder/'protocol.json')
            version = (data['gameplay_sha256'],data['active_sha256'])
            require(versions.setdefault(role,version)==version, f'{role} policy differs between seeds')
            arm = comparison['arms'][folder.name]
            if role in ('control','treatment'):
                decisions = site_choices(folder)
                arm['positive_offer_placement_choices'] = decisions['positive_offer_placement_choices']
                arm['districts_consuming_positive_targets'] = decisions['districts_consuming_positive_targets']
                arm['foundations_before_first_recorded_review'] = decisions['before_first_review']
                arm['shared_quarter_targets'] = decisions['shared_quarter_targets']
                arm['foundation_supply'] = decisions['foundation_supply']
                if data.get('rhai5_established_customer'):
                    arm['established_customer_only_offers'] = decisions['established_customer_only_offers']
                    arm['established_customer_only_positive_reads'] = decisions['established_customer_only_positive_reads']
            require(arm['endpoint_turn']==250 and load(folder/'preferences-restored.json')['verified'],
                    'Use completed turn-250 runs with restored settings')
            comparison['roles'][role] = folder.name
            totals[role]['total'] += arm['active_chain_turns']
            totals[role]['non_storekeeper'] += arm['non_storekeeper_service_turns']
            totals[role]['without_base'] += arm['no_usable_owned_base_at_foundation']
    ratios = {}
    for metric in ('total','non_storekeeper'):
        target = totals['standalone'][metric]
        ratios[metric] = totals['treatment'][metric]/target if target else None
    return dict(pooled=totals,share_of_standalone=ratios,seeds=results)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed-arms',nargs=3,action='append',type=Path,required=True,
                        metavar=('RHAI5_CONTROL','RHAI5_TREATMENT','STANDALONE_LITE'))
    parser.add_argument('--output',type=Path,help='Save the detailed per-seed and pooled comparisons')
    args = parser.parse_args()
    result = parity(args.seed_arms)
    if args.output:
        write_json(args.output,result)
    print(json.dumps({key:value for key,value in result.items() if key!='seeds'},indent=2))
