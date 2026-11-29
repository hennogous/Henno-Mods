"""Compare an AI Lite candidate to the pinned stock and AI Full games."""
import argparse
from pathlib import Path

from lightweight_guidance import load, replay, require, sha, write_json
from service_proxy_campaign import closed
from service_proxy_results import summarize


def check_variant(protocol, options):
    # Early protection-only runs predate these keys. Missing means the feature
    # was inactive. The zero-weight producer control still installs its local
    # requirements, so it must remain distinct from an absent producer feature.
    for key, requested in options.items():
        default = False if key in ('operating_customer', 'selective_jobs', 'city_buildings', 'responsive_reviews') else None
        require(protocol.get(key, default) == requested,
                f'{key} differs from the requested candidate. Use a separate campaign label.')


def run(root, label, seeds, *, customer_standing=None, operating_customer=False, producer_value=None,
        selective_jobs=False,city_buildings=False,responsive_reviews=False):
    study=load(root/'study.json')
    require(set(seeds)<=set(study['seeds']), 'Use the preselected benchmark seeds')
    package=Path(study['pins']['packages']['csc']['path'])
    pins=load(root/'qualification-package.json')
    options = dict(customer_standing=customer_standing, operating_customer=operating_customer,
                   producer_value=producer_value,selective_jobs=selective_jobs,city_buildings=city_buildings,
                   responsive_reviews=responsive_reviews)
    for previous in study['seeds']:
        receipt = root/str(previous)/label/'protocol.json'
        if receipt.is_file():
            check_variant(load(receipt), options)
    for seed in seeds:
        base=root/str(seed)
        opening=load(base/'opening/source.json')
        for control in ('stock-t200','full-t200'):
            folder=base/control
            require(closed(folder) and load(folder/'source.json')==opening and
                    load(folder/'protocol.json')['turn']==200, 'Control no longer matches this opening')
        current={p.relative_to(package).as_posix():sha(p) for p in package.rglob('*')
                 if p.is_file() and p.suffix.lower() in {'.modinfo','.sql','.lua','.xml'}}
        require(current==pins, 'Installed rules differ from the controls')
        out=base/label
        if not (closed(out) and (out/'measured.json').exists()):
            replay(root,seed,'native',200,label=label,deposit_cues=True,layout_floor=6,
                   frontier=True,release_ambiguous_floor=True,vocabulary=True,service_guidance=True,
                   chain_opportunities=True,supply_guard=True,**options)
        protocol=load(out/'protocol.json')
        check_variant(protocol, options)
        require(closed(out) and protocol['chain_opportunities'] and protocol['supply_guard']
                and protocol['turn']==200 and load(out/'source.json')==opening, 'Wrong AI Lite endpoint')
        controls = load(out/'stock-controls.json')
        require(controls.get('supply_guard_rules',0)>0,
                'Protection was requested but never verified in the running game')
        for key in ('customer_standing','producer_value'):
            if options[key] is not None:
                require(controls.get(key) == options[key], f'Running database did not confirm {key}')
        if selective_jobs:
            require(controls.get('selective_jobs'), 'Missing native supplier-job weights')
        if city_buildings:
            require(controls.get('city_buildings'), 'Missing city-only building rules')
        # The stock controls stay reusable while the candidate is under
        # development. Refuse to pool different revisions under one label.
        for previous in study['seeds']:
            other=root/str(previous)/label/'protocol.json'
            if other.exists():
                require(all(load(other)[k]==protocol[k] for k in ('gameplay_sha256','active_sha256')),
                        'A prior seed used a different AI Lite package')
        write_json(root/(label+'-results.json'),summarize(root,label))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('label')
    parser.add_argument('seeds',nargs='+',type=int)
    parser.add_argument('--customer-standing',type=int,choices=(1,2))
    parser.add_argument('--operating-customer',action='store_true')
    parser.add_argument('--producer-value',type=int,choices=(0,4))
    parser.add_argument('--selective-jobs',action='store_true')
    parser.add_argument('--city-buildings',action='store_true')
    parser.add_argument('--responsive-reviews',action='store_true')
    args=parser.parse_args()
    run(args.root,args.label,args.seeds,customer_standing=args.customer_standing,
        operating_customer=args.operating_customer,producer_value=args.producer_value,
        selective_jobs=args.selective_jobs,city_buildings=args.city_buildings,responsive_reviews=args.responsive_reviews)
