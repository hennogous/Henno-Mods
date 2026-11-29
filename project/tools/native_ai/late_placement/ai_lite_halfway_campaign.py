"""Compare an AI Lite candidate to the pinned stock and AI Full games."""
import argparse
from pathlib import Path

from lightweight_guidance import load, replay, require, sha, write_json
from service_proxy_campaign import closed
from service_proxy_results import summarize


def run(root, label, seeds):
    study=load(root/'study.json')
    require(set(seeds)<=set(study['seeds']), 'Use the preselected benchmark seeds')
    package=Path(study['pins']['packages']['csc']['path'])
    pins=load(root/'qualification-package.json')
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
                   chain_opportunities=True,supply_guard=True)
        protocol=load(out/'protocol.json')
        require(closed(out) and protocol['chain_opportunities'] and protocol['supply_guard']
                and protocol['turn']==200 and load(out/'source.json')==opening, 'Wrong AI Lite endpoint')
        require(load(out/'stock-controls.json').get('supply_guard_rules',0)>0,
                'Protection was requested but never verified in the running game')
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
    args=parser.parse_args()
    run(args.root,args.label,args.seeds)
