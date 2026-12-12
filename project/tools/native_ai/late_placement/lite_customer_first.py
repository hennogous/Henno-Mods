"""Test the order of offers on one recovered Workshop position, without changing RHAI5."""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from driver import HERE, load, read, require, write_json
from lite_layout_replay import recovered_opening
from lite_release import frozen_payload
from rhai5_delivery import LUA
from rhai5_saved_building_replay import compare, replay

LABELS = ('pairBoth', 'pairCustomer')
OPENING = 'cdc3b1d2aa2123e3699731500c32a1aaad8d5f0825b94be3f3386635c89b194f'


def build(script, withdraw):
    before = b'local function reviewCity(chosen,chosenCenter,id,turn)'
    after = b'        servicePolicy.review(chosen,chosenCenter,id,turn,snapshot,plans)'
    require(script.count(before)==script.count(after)==1, 'Check review boundaries')
    script = script.replace(before,read(HERE/'lite_customer_first.lua').encode()+b'\n'+before)
    # The replay case is deliberately confined to one city and two plots.
    # Other cities retain exactly the same policy until gameplay diverges.
    return script.replace(after,after+b"""
        if id==3 and chosen:GetID()==393221 then
            local pair,cap=customerFirstWindow(chosen,id,snapshot,plans)
            if pair and pair.source==2776 and pair.target==2775 then
                local hold=__HOLD__
                print('CSC_TEST_CUSTOMER_FIRST',turn,id,chosen:GetID(),pair.source,pair.target,
                    cap.used,cap.allowed,tostring(hold))
                if hold then
                    -- Withdraw all terms, including any negative floor.
                    -- Retain the plan. The next normal review republishes
                    -- the Quarter if the city no longer qualifies.
                    update(chosen,chosenCenter,id,profiles[pair.quarter],{floor=false},turn)
                    print('CSC_LITE_EXCHANGE_WITHHELD',turn,id,chosen:GetID(),
                        profiles[pair.quarter].district.DistrictType,pair.source)
                end
            end
        end""".replace(b'__HOLD__',b'true' if withdraw else b'false'))


def pin(root):
    source=root/'101226097/lite-workshop-exchange15-t250'
    receipt=source.parent/'resume-exchange15-trial.json'
    _,turn,digest=recovered_opening(source,receipt)
    require((turn,digest)==(75,OPENING) and load(receipt)['surviving_observer'],
            'Use the matched Cempoala opening')
    manifest=(root/'candidate.modinfo').read_bytes()
    base=frozen_payload(root/'release-exchange15',manifest,load(source/'protocol.json')['lite_release'])
    for label in LABELS:
        files=dict(base)
        files[LUA]=build(base[LUA],label==LABELS[1])
        hashes={name:sha256(data).hexdigest() for name,data in files.items()}
        with TemporaryDirectory() as temp:
            for name,data in files.items():
                dest=Path(temp)/name
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(data)
            frozen_payload(root/('release-'+label),manifest,hashes,measured_files=Path(temp))
        print(label,hashes[LUA])
    return source,receipt


def evidence(arm):
    result={'windows':[], 'placements':[], 'sites':[]}
    with (arm/'Lua.log').open(encoding='utf-8-sig',errors='replace') as log:
        for line in log:
            tag,*parts=line.rstrip().split('\t')
            tag=tag.split(': ')[-1]
            if tag=='CSC_TEST_CUSTOMER_FIRST':
                result['windows'].append(parts)
            elif tag=='CSC_WORKSHOP_CUSTOMER_SITE' and parts[-2:]==['3','393221'] and parts[2] in ('2775','2776'):
                result['sites'].append(parts)
            elif 'K243 T' in line and ' P3 LOC_CITY_NAME_CEMPOALA ' in line:
                result['placements'].append(line.strip())
    return result


def run(root):
    source,receipt=pin(root)
    pair=source/'first-building-75-165'
    report={}
    for label in LABELS:
        arm=pair/('delivery-'+label)
        if not (arm/'result.json').exists():
            replay(source,receipt,root.parent/'csc-service-proxies-20261128/qualification-package.json',
                   165,False,first_building='afterCompletion',test_delivery=True,
                   release_label=label,watch_trades=True,recovered_pair=True)
        for name in ('session-closed','preferences-restored'):
            require(load(arm/(name+'.json'))['verified'],'Unrestored session')
        inputs=load(arm/'result.json')['inputs']
        require(inputs['save']==OPENING and inputs['surviving_observer'] and
                inputs['delivery']['CSC_AI_Lite.lua']==load(root/('release-'+label)/'identity.json')['files'][LUA],
                'Unexpected saved game or policy')
        report[label]=evidence(arm)
        print(label,report[label]['windows'],report[label]['placements'])
        if label==LABELS[0] and not report[label]['windows']:
            print('No qualifying window in the control. Skip the identical treatment.')
            break
    if len(report)==2:
        report['services']=compare(pair,tuple('delivery-'+label for label in LABELS),delivery=True)['service_turns']
        print('Service turns',report['services'])
    write_json(pair/'customer-first.json',report)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--run',action='store_true')
    args=parser.parse_args()
    (run if args.run else pin)(args.root)
