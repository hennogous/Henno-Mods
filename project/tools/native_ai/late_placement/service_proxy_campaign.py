"""Run the pinned stock/proxy/CE arms in order and retain every game-controller receipt."""
import argparse
from pathlib import Path

from lightweight_guidance import load, replay, require


def closed(folder):
    return (folder/'session-closed.json').is_file() and load(folder/'session-closed.json')['verified']


def run(root):
    seeds=load(root/'study.json')['seeds']
    require(len(seeds)>=3 and seeds[0]==281126037,'Expected the preselected Continents campaign')
    for seed in seeds:
        base=root/str(seed)
        if not (base/'opening/checkpoint.json').is_file():
            replay(root,seed,'prepare',1)
        for mode,label in [('stock','stock-t200'),('native','proxy-t200'),('advanced','full-t200')]:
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


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    run(parser.parse_args().root)
