"""Short diagnostic from the shared Workshop opening, outside main Lite.

Both arms load the same forecast definition and observe the same conditions.
Only one boolean controls the extra forecast. A city can continue to pursue
its regular seller and buyer offers. Report original physical foundations,
including releases, so a replacement never completes an earlier order.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from driver import HERE, load, read, require, write_json
from full_game_results import native_rows, segments
from lite_release import frozen_payload
from rhai5_delivery import LUA, SQL
from rhai5_foundation_delays import placements, removal_history
import rhai5_workshop_controls as controls


LABELS = ('firstwork0','firstwork960')


def insert_once(text, marker, extra):
    require(text.count(marker)==1, 'Expected exactly one pinned insertion at '+marker)
    return text.replace(marker, extra+'\n'+marker, 1)


def build(payload, enabled):
    lua=payload[LUA].decode('utf8')
    require('link.firstPair' in lua, 'Expected the layoutfit1 Stage 2 building model')
    trial=read(HERE/'lite_foundation_forecast.lua')
    require(trial.count('local enabled=false')==1, 'Unexpected test switch')
    if enabled:
        trial=trial.replace('local enabled=false','local enabled=true')
    lua=insert_once(lua,'    local clear,review=servicePolicy.clear,servicePolicy.review',trial)
    lua=insert_once(lua,'            local reviewed = city:GetProperty(lastReview) or -reviewInterval',
                    '            servicePolicy.checkFoundation(city,center,id)')
    sql=payload[SQL]+b'\n'+(HERE/'lite_foundation_forecast.sql').read_bytes()
    return {**payload,LUA:lua.encode('utf8'),SQL:sql}


def pin_pair(root):
    original=(root/'candidate.modinfo').read_bytes()
    base=root/'release-layoutfit1'
    require((base/'identity.json').is_file(), 'Use the measured layoutfit1 pin')
    measured=load(root/'101226097/lite-workshop-layoutfit1-t250/protocol.json')['lite_release']
    payload=frozen_payload(base,original,measured)
    for label,enabled in zip(LABELS,(False,True)):
        files=build(payload,enabled)
        expected={k:sha256(data).hexdigest() for k,data in files.items()}
        with TemporaryDirectory() as temp:
            for name,data in files.items():
                dest=Path(temp)/name
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(data)
            frozen_payload(root/('release-'+label),original,expected,measured_files=Path(temp))
        print(label,expected[LUA],expected[SQL],flush=True)


def report(path):
    source=load(path/'source.json')
    seats=set(source['original_ai'])
    width=source['map_signature'][0]
    lines=read(path/'Lua.log').splitlines()
    starts,completed=placements(lines,seats)
    releases={(e['player'],e['district'],str(e['x']),str(e['y']),e['turn']-e['age']):e['turn']
              for e in removal_history(lines,seats)['events']}
    parts=list(segments(path,76))
    contracts=list(native_rows(parts,'AI_CityBuild.csv'))
    production=list(native_rows(parts,'City_BuildQueue.csv'))
    eligible=[]
    previews=[]
    for line in lines:
        if 'CSC_TEST_FOUNDATION_BEGIN\t' in line:
            t,p,c,name,plot,did,rank,on=line.split('CSC_TEST_FOUNDATION_BEGIN\t')[1].split()
            if int(t)>75:
                continue
            eligible.append(dict(turn=int(t),player=int(p),city=int(c),producer=name,plot=int(plot),
                                 district_id=int(did),rank=int(rank),enabled=on=='true'))
        if 'CSC_READY_YIELD\t' in line:
            t,p,c,city,name,_,built,potential,actual=line.split('CSC_READY_YIELD\t')[1].split()
            if int(t)<=75 and potential!='nil' and float(potential)>=900:
                previews.append(dict(turn=int(t),player=int(p),city=int(c),producer=name,
                                     potential=float(potential),actual=None if actual=='nil' else float(actual),
                                     built=built=='true'))
    rows=[]
    for key,(city,ordinary,_) in starts.items():
        pid,kind,x,y,start=key
        if not ordinary or not kind.startswith('DISTRICT_CSC_') or start>75:
            continue
        plot=int(y)*width+int(x)
        # City production has no plot. Clip before removal and before a
        # second same-type foundation. Only the K215 stamp proves the finish.
        following=[k[-1] for k,v in starts.items() if k[:2]==(pid,kind) and v[0]==city and k[-1]>start]
        stop=min([76,releases.get(key,76),completed.get(key,75)+1,*following])
        orders=[r for r in contracts if len(r)>6 and r[1:3]==[str(pid),city] and start<=int(r[0])<stop]
        bids=[(int(r[0]),r[9]) for r in orders if len(r)>9 and r[5]=='SUBMITTED' and r[8]==kind]
        selected=[int(r[0]) for r in orders if r[5]==kind]
        owners={r[1] for r in contracts if len(r)>5 and r[2]==city and r[1].isdigit()}
        work=[int(r[0]) for r in production if len(r)>3 and r[1]==city and r[3]==kind
              and start<=int(r[0])<stop and float(r[2])>0] if owners=={str(pid)} else []
        offers=[e for e in eligible if e['player']==pid and e['plot']==plot and start<=e['turn']<stop]
        rows.append(dict(player=pid,city=city,kind=kind,plot=plot,start=start,offers=offers,bids=bids,
                         selected=min(selected,default=None),first_production=min(work,default=None),
                         finished=completed[key] if completed.get(key,76)<=75 else None,
                         released=releases[key] if releases.get(key,76)<=75 else None))
    return dict(foundations=rows,previews=previews,offers=eligible)


def matched(results):
    """Keep new sites and earlier choices separate from paired production starts."""
    def index(arm):
        return {(r['player'],r['city'],r['kind'],r['plot'],r['start']):r
                for r in results[arm]['foundations']}

    left,right=map(index,LABELS)
    rows=[]
    for key in sorted(left.keys() & right.keys()):
        pair=left[key],right[key]
        # Match the suppressed offer in the control too. Eligibility that
        # first appeared after the two games diverged is a separate outcome.
        first=[next(iter(r['offers']),None) for r in pair]
        same=all(first) and all(first[0][k]==first[1][k] for k in ('turn','producer','rank'))
        rows.append(dict(site=key,same_first_offer=same,
                         first_offer=[o['turn'] if o else None for o in first],
                         **{k:[r[k] for r in pair] for k in
                            ('selected','first_production','finished','released')}))
    return dict(order=LABELS,unmatched=[len(left)-len(rows),len(right)-len(rows)],pairs=rows)


def run(root,reference,workshop,seed):
    pins=controls.pin(root,reference,workshop)
    manifest=load(reference.parent/'csc-service-proxies-20261128/qualification-package.json')
    controls.game.NativeSession=controls.shortlist_pair.NativeSession=controls.ReplaySession
    results={}
    for label in LABELS:
        controls.play(root,reference,pins,manifest,seed,release=label,endpoint=75)
        arm=root/str(seed)/f'lite-workshop-{label}-t75'
        log=read(arm/'Lua.log')
        require('CSC_TEST_FOUNDATION_READY\t'+str(label==LABELS[1]).lower() in log and
                not any('Runtime Error' in line and 'CSC_AI_Lite' in line for line in log.splitlines()),
                'Check diagnostic initialization and event errors')
        results[label]=report(arm)
    results['matched']=matched(results)
    write_json(root/str(seed)/'first-work-comparison.json',results)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--run',action='store_true',help='Use the game controller after pinning both arms')
    parser.add_argument('--seed',type=int,choices=controls.SEEDS,default=101226097)
    args=parser.parse_args()
    pin_pair(args.root)
    if args.run:
        workshop=Path(load(args.root/'study.json')['pins']['packages']['rhai5']['path'])
        run(args.root,args.root.parent/'csc-lite-rhai5-qualification',workshop,args.seed)
