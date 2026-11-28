"""Run the pinned stock/proxy/CE arms in order and retain every game-controller receipt."""
import argparse
from pathlib import Path

from lightweight_guidance import load, replay, require, sha, write_json
from service_proxy_results import summarize


def closed(folder):
    return (folder/'session-closed.json').is_file() and load(folder/'session-closed.json')['verified']


def run(root,diagnostic_label):
    study=load(root/'study.json')
    seeds=study['seeds']
    require(len(seeds)>=3 and seeds[0]==281126037,'Expected the preselected Continents campaign')
    package=Path(study['pins']['packages']['csc']['path'])
    pin=root/'qualification-package.json'
    smoke=root/str(seeds[0])/diagnostic_label
    require(closed(smoke) and (smoke/'measured.json').is_file(),'Expected a completed stock strategy diagnostic')
    diagnostic=load(smoke/'protocol.json')
    for seed in seeds:
        base=root/str(seed)
        if not (base/'opening/checkpoint.json').is_file():
            replay(root,seed,'prepare',1)
        for mode,label in [('stock','stock-t200'),('native','proxy-t200'),('advanced','full-t200')]:
            # Hash the shared installed rules before staging an arm. Art is
            # outside the benchmark. This catches edits to gameplay SQL/Lua
            # between games even when they leave the map signature unchanged.
            files={p.relative_to(package).as_posix():sha(p) for p in package.rglob('*')
                   if p.is_file() and p.suffix.lower() in {'.modinfo','.sql','.lua','.xml'}}
            if pin.exists():
                require(files==load(pin),'Installed gameplay changed between qualification arms')
            else:
                require(sha(next(package.glob('*.modinfo')))==sha(root/'candidate.modinfo'),'Opening manifest changed')
                write_json(pin,files)
            out=base/label
            if (out/'measured.json').is_file() and closed(out):
                require(load(out/'protocol.json')['turn']==200,'Existing arm has the wrong endpoint')
                continue
            kw={}
            if mode=='native':
                kw=dict(deposit_cues=True,layout_floor=6,frontier=True,release_ambiguous_floor=True,
                        vocabulary=True,service_guidance=True)
            if mode=='advanced':
                # The save records its required mods. Generate a CE opening
                # from the exact seed/roster and verify the full map signature.
                start=base/'prepare-advanced'
                if not (start/'checkpoint.json').is_file():
                    replay(root,seed,'prepare-advanced',1)
                require(closed(start) and load(start/'source.json')==load(base/'opening/source.json'),
                        'The separate CE opening must match land, resources and seats')
                kw=dict(deposit_cues=True,as_installed=True,ce_opening=True)
            replay(root,seed,mode,200,label=label,**kw)
            if mode=='native':
                policy=load(out/'protocol.json')
                require(all(policy[key]==diagnostic[key] for key in ('gameplay_sha256','active_sha256')),
                        'Full game loaded different guidance from the diagnostic')
        write_json(root/'qualification-results.json',summarize(root))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--diagnostic',default='service-readback-t100')
    args=parser.parse_args()
    run(args.root,args.diagnostic)
