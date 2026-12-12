"""Build a native-only slot-coordination candidate from an exact measured package."""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from driver import HERE, load, read, require
from lite_release import frozen_payload
from rhai5_delivery import LUA


def candidate_lua(source):
    def replace_once(text,before,after):
        require(text.count(before)==1, 'Expected one customer-slot insertion at '+before[:65])
        return text.replace(before,after,1)

    text=source.decode('utf-8-sig').replace('\r\n','\n')
    text=replace_once(text,"print('CSC_LITE_CUSTOMER_INVESTMENT'", "snapshot.publishedCustomer=best\n            print('CSC_LITE_CUSTOMER_INVESTMENT'")
    start='local function reviewCity(chosen,chosenCenter,id,turn)'
    text=replace_once(text,start,read(HERE/'lite_customer_slot.lua')+'\n'+start)
    text=replace_once(text,'    local plans={}\n    for _, profile in ipairs(ordered) do','''    local plans,pending={},{}
    local hasQuarter=false
    for _,profile in ipairs(ordered) do
        if chosen:GetDistricts():HasDistrict(profile.district.Index) then hasQuarter=true;break end
    end
    for _, profile in ipairs(ordered) do
        local delayed=false''')
    before='            if servicePolicy and cue and cue.target then plans[profile.district.Index]=cue.target end'
    text=replace_once(text,before,before+'''
            if hasQuarter and cue and cue.target then
                -- Hold only the property write until this same review has
                -- actually installed its customer cue. Keep the candidate
                -- footprint reserved in the normal customer and supplier survey.
                pending[#pending+1]={profile=profile,cue=cue,sites=sites}
                delayed=true
            end''')
    writer='update(chosen,chosenCenter,id,profile,cue,turn)'
    if 'local proposals={}' in text:
        # Newer snapshots stage proposals and publish them in a second
        # loop. Hold the matching writer there as well as in old builds.
        text=replace_once(text,writer,'''local held=false
        for _,offer in ipairs(pending) do
            if offer.profile==profile then held=true;break end
        end
        if not held then '''+writer+' end')
    else:
        text=replace_once(text,writer,'if not delayed then '+writer+' end')
    marker='    chosen:SetProperty(lastReview,turn)'
    text=replace_once(text,marker,'''    local customer=#pending>0 and localCustomerForSlot(chosen,id,snapshot)
    for _,offer in ipairs(pending) do
        local cue=offer.cue
        if customer and marginalQuarterOffer(offer.sites,offer.profile,cue,customer) then
            print('CSC_LITE_SLOT_DEFERRED',turn,id,chosen:GetID(),offer.profile.district.DistrictType,
                  cue.target,customer.host.DistrictType,customer.target)
            cue=nil
        end
        update(chosen,chosenCenter,id,offer.profile,cue,turn)
    end
'''+marker)
    return text.encode('utf8')


def pin(control,destination,manifest):
    original=Path(manifest).read_bytes()
    before=load(control/'identity.json')['files']
    payload=frozen_payload(control,original,before)
    payload[LUA]=candidate_lua(payload[LUA])
    expected={name:sha256(data).hexdigest() for name,data in payload.items()}
    require([name for name in before if before[name]!=expected[name]]==[LUA], 'Expected one Lua change')
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        for name,data in payload.items():
            path=root/name
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)
        frozen_payload(destination,original,expected,measured_files=root)
    return expected[LUA]


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('control','destination','manifest'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    print(pin(args.control,args.destination,args.manifest))
