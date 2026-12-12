"""Prepare and read a controller-only comparison of active construction.

Use the T125 Workshop save on 81226097. El-Kurru selected a University
contract on exchange1 and a Water Mill at 2433.1 through Default
Specialization on exchange2. Test whether +48 changes that latter score.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from driver import HERE, load, read, require
from full_game_results import native_rows, segments
from lite_foundation_forecast import insert_once
from lite_release import frozen_payload
from rhai5_delivery import LUA
from rhai5_saved_building_replay import compare


LABELS=('during0','during48')
INTEGRATED=('exchange14Late','exchange14')


def pin_integrated(root):
    """Keep normal city reviews in both arms. Omit only the early queue call."""
    original=(root/'candidate.modinfo').read_bytes()
    payload=frozen_payload(root/('release-'+INTEGRATED[1]),original)
    call=b'                servicePolicy.prepareConstruction(city,center,id)'
    require(payload[LUA].count(call)==1,'Expected one construction pass')
    control={**payload,LUA:payload[LUA].replace(call,b'                -- ordinary reviews only')}
    hashes={k:sha256(data).hexdigest() for k,data in control.items()}
    with TemporaryDirectory() as temp:
        for name,data in control.items():
            path=Path(temp)/name
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)
        frozen_payload(root/('release-'+INTEGRATED[0]),original,hashes,measured_files=Path(temp))
    print(INTEGRATED[0],hashes[LUA],INTEGRATED[1],sha256(payload[LUA]).hexdigest())


def build(payload,amount):
    require(amount in (0,48),'Use the existing ordinary grade or leave the property off')
    lua=payload[LUA].decode('utf8')
    experiment=read(HERE/'lite_construction_forecast.lua')
    require(experiment.count('local amount=0')==1,'Unexpected test switch')
    experiment=experiment.replace('local amount=0',f'local amount={amount}')
    lua=insert_once(lua,'    local clear,review=servicePolicy.clear,servicePolicy.review',experiment)
    lua=insert_once(lua,'            local reviewed = city:GetProperty(lastReview) or -reviewInterval',
                    '            servicePolicy.constructionTrial(city,center,id)')
    return {**payload,LUA:lua.encode('utf8')}


def pin_pair(root):
    original=(root/'candidate.modinfo').read_bytes()
    earlier=root/'81226097/lite-closeTrade-t250/first-building-125-145/delivery-exchange2'
    receipt=load(earlier/'result.json')['inputs']['delivery']
    payload=frozen_payload(root/'release-exchange2',original)
    require({Path(k).name:sha256(v).hexdigest() for k,v in payload.items()}==receipt,
            'Replay must use the exact exchange2 files from the original El-Kurru comparison')
    for label,amount in zip(LABELS,(0,48)):
        files=build(payload,amount)
        expected={k:sha256(data).hexdigest() for k,data in files.items()}
        with TemporaryDirectory() as temp:
            for name,data in files.items():
                dest=Path(temp)/name
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(data)
            frozen_payload(root/('release-'+label),original,expected,measured_files=Path(temp))
        print(label,expected[LUA])


def observed(lines,orders):
    """Keep the original foundation even when only one arm offered a seller.

    At turn start the UI records a foundation and the private yield. Require
    the same city, active footprint, district and turn for that observation.
    Civ's first selection follows the completion line in CSV order.
    """
    hints,sites,yields={},{},{}
    for line in lines:
        if 'CSC_TEST_CONSTRUCTION\t' in line:
            t,p,c,q,target,item,amount=line.split('CSC_TEST_CONSTRUCTION\t',1)[1].split()
            hints[t,p,c,q]=dict(seller=item,target=int(target),amount=int(amount))
        elif 'CSC_LITE_CONSTRUCTION_SELLER\t' in line:
            # The integrated marker records activation once. Do not copy
            # its value into a later turn's UI preview on the same plot.
            t,p,c,q,target,item=line.split('CSC_LITE_CONSTRUCTION_SELLER\t',1)[1].split()
            hints[t,p,c,q]=dict(seller=item,target=int(target),amount=48)
        elif 'CSC_SELLER_FOUNDATION\t' in line:
            t,p,c,name,q,kind,complete,work,cost,current,_,district=line.split(
                'CSC_SELLER_FOUNDATION\t',1)[1].strip().split('\t')
            if complete=='false' and current==kind:
                sites[t,p,c,q]=(name,kind,district)
        elif 'CSC_BUILDING_COMPETITION\t' in line:
            t,p,c,_,item,_,_,_,value,*_=line.split('CSC_BUILDING_COMPETITION\t',1)[1].strip().split('\t')
            yields[t,p,c,item]=value
    pending={}
    finished={}
    requests={}
    for row in orders:
        if len(row)<7: continue
        city=(row[1],row[2])
        if row[5]=='SUBMITTED' and len(row)>9 and row[4].startswith('CONTRACT '):
            for item in row[6:9]:
                if item.startswith(('UNIT_','DISTRICT_','BUILDING_','PROJECT_')):
                    requests[city,row[4],item]=dict(turn=int(row[0]),value=row[9])
        elif row[5]=='COMPLETED' and len(row)>8 and row[8].startswith('DISTRICT_CSC_'):
            key=(*city,row[8],int(row[0]))
            pending[city]=key
            finished[key]=None
        elif row[5].startswith(('UNIT_','DISTRICT_','BUILDING_','PROJECT_')) and city in pending:
            # The submitted contract and Default Specialization use
            # different score paths. Keep them separate in the report.
            finished[pending.pop(city)]=dict(turn=int(row[0]),item=row[5],source=row[6],
                contract=requests.get((city,row[-1],row[5])),
                direct_value=row[-1] if row[-1].startswith('Value ') else None)
    results=[]
    for key in sorted(sites.keys() | hints.keys(),key=lambda k:tuple(map(int,k))):
        t,p,c,q=key
        hint=hints.get(key)
        site=sites.get(key)
        name,kind,district=site or (None,None,None)
        order_key=(p,name,kind,int(t))
        results.append(dict(turn=int(t),player=int(p),city=int(c),plot=int(q),name=name,kind=kind,
                            district=district,hint=hint,preview=yields.get((t,p,c,hint['seller'])) if hint else None,
                            completed=order_key in finished,choice=finished.get(order_key)))
    return results


def results(pair,integrated=False):
    arms=tuple('delivery-'+label for label in (INTEGRATED if integrated else LABELS))
    comparison=compare(pair,arms,delivery=True)
    result={'service_turns':comparison['service_turns']}
    for arm,amount in zip(arms,(0,48)):
        folder=pair/arm
        log=read(folder/'Lua.log')
        require('CSC_LOCAL_CUE_FAULT' not in log and 'CSC_LOCAL_CUE_INSTALLED' in log,
                'Check delivery initialization and event failures')
        if integrated:
            require('CSC_TEST_CONSTRUCTION_READY' not in log,'Remove the diagnostic forecast')
            require(amount or 'CSC_LITE_CONSTRUCTION_SELLER\t' not in log,'Control gave an early offer')
        else:
            require(f'CSC_TEST_CONSTRUCTION_READY\t{amount}\n' in log,'Check diagnostic grade')
        result[arm]=observed(log.splitlines(),native_rows(segments(folder,146),'AI_CityBuild.csv'))
    return result


if __name__=='__main__':
    import json
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--pin',action='store_true')
    parser.add_argument('--integrated',action='store_true')
    args=parser.parse_args()
    if args.pin:
        (pin_integrated if args.integrated else pin_pair)(args.root)
    else:
        print(json.dumps(results(args.root/'81226097/lite-closeTrade-t250/first-building-125-145',
                                 args.integrated),indent=2))
