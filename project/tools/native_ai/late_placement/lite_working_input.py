"""Controller-only trial. Keep a working input during the last-slot buyer decision.

Use the same exchange12 delivery on the T100 Workshop save in both
arms. The trial changes only whether the competing Quarter's signed
offer is published. Never change the native district choice or queue.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from driver import load, require
from lite_release import frozen_payload
from rhai5_delivery import LUA
from rhai5_saved_building_replay import compare, replay


def build(script):
    """Reuse the ring and conflict checks that run before publication."""
    def insert(text, after, addition):
        marker = after.encode()
        require(text.count(marker) == 1, 'Check planner boundary: '+after)
        return text.replace(marker, marker+b'\n'+addition.encode())

    script = insert(script, 'if working then ring[class..\'Working\']=ring[class..\'Working\']+1 end', """
                        -- The representative basePlot can hide a second
                        -- Farm. Match the actual competing footprint.
                        if working and class=='base' then
                            ring.workingBases=ring.workingBases or {}
                            ring.workingBases[p:GetIndex()]=true
                        end""")
    script = insert(script, "step='customer',working=working,ready=ready,score=score}", """
                        plan.completedSeller=district:IsComplete()""")
    script = insert(script, '    function servicePolicy.selectExchange(city,pid,snapshot,plans)', """
        snapshot.reviewCity=city""")
    return insert(script, 'local loss=criticalInput(snapshot,choice.quarter,choice.source,plot)', """
        -- Diagnostic: a completed seller with a viable customer has a
        -- claim on its working inputs before a second speculative Quarter.
        -- Do not withdraw for a future seller or if both districts fit.
        if not loss and choice.step=='customer' and choice.completedSeller then
            local rings=snapshot.supplierRings[choice.quarter]
            local ring=rings and rings[choice.source]
            if ring and ring.workingBases and ring.workingBases[plot] then
                local city=snapshot.reviewCity
                local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
                local cap=snapshot.customerCapacity
                if cap==nil and ui and ui.GetDistrictCapacity then
                    cap=ui.GetDistrictCapacity(city:GetOwner(),city:GetID())
                end
                if cap and cap.used and cap.allowed and cap.used<=cap.allowed and cap.used+1>=cap.allowed then
                    return 'working_base'
                end
            end
        end""")


def pin(root):
    original=(root/'candidate.modinfo').read_bytes()
    base=root/'release-exchange12'
    require((base/'identity.json').is_file(), 'Use the existing control')
    files=frozen_payload(base,original)
    files[LUA]=build(files[LUA])
    hashes={name:sha256(data).hexdigest() for name,data in files.items()}
    with TemporaryDirectory() as temp:
        for name,data in files.items():
            dest=Path(temp)/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(data)
        frozen_payload(root/'release-holdFarm',original,hashes,measured_files=Path(temp))
    return hashes[LUA]


def napata_hub(line):
    """Same T100 opening, separate question about a cross-city Hub.

    Qasr Ibrim's Bakers at 1783 left 1856 to Napata. Keep the saved
    and alternative site components together with the actual K243 row.
    TileScore omits later displacement charges and reservation priority.
    """
    if 'K243 T' in line and ' P1 LOC_CITY_NAME_NAPATA ' in line:
        return 'DISTRICT_COMMERCIAL_HUB~' in line
    tag,*values=line.rstrip().split('\t')
    tag=tag.split(': ')[-1]
    if tag=='CSC_WORKSHOP_CUSTOMER_SITE':
        return (values[-2:]==['1','131073'] and values[1]=='DISTRICT_COMMERCIAL_HUB'
                and values[2] in ('1856','1861'))
    if tag=='CSC_WORKSHOP_SITE_CONTEXT':
        return (values[1:4]==['1','131073','DISTRICT_COMMERCIAL_HUB']
                and values[4] in ('1856','1861'))
    return False


def run(root):
    final=root/'101226097/lite-workshop-exchange2-t250'
    source=Path(load(final/'resumed.json')['prior'])
    require(source.parent.resolve()==final.parent.resolve(), 'Check T100 checkpoint source')
    pair=source/'first-building-100-125'
    arms=[]
    for label in ('exchange12','holdFarm'):
        replay(source,source/'building-replay-saves/receipt-100.json',
               root.parent/'csc-service-proxies-20261128/qualification-package.json',
               125,False,first_building='afterCompletion',test_delivery=True,
               release_label=label,watch_trades=True)
        arm='delivery-'+label
        arms.append(arm)
        with (pair/arm/'Lua.log').open(encoding='utf-8-sig',errors='replace') as log:
            for line in log:
                if (napata_hub(line) or 'K243 T' in line and ' P3 LOC_CITY_NAME_TEXCOCO ' in line or
                        'CSC_LITE_EXCHANGE_CONFLICT' in line and 'working_base' in line or
                        'CSC_LITE_CUSTOMER_INVESTMENT' in line and '\t3\t196610\t' in line):
                    print(label,line.strip())
    print(compare(pair,tuple(arms),delivery=True)['service_turns'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--run',action='store_true')
    args=parser.parse_args()
    print(pin(args.root))
    if args.run:
        run(args.root)
