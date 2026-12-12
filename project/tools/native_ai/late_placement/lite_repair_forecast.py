"""Replay a damaged trading building using the shared Lite pair evaluator.

Both arms have identical native rules. Only the treatment can nominate a
damaged building for one of the existing two slots. Site, owner, supplier,
district health, actual partner and legal production are checked by the
same survey that would propose the final missing building on a new trade.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from driver import load, require
from lite_release import frozen_payload
from rhai5_delivery import LUA, SQL


LABELS = ('restoreOff', 'restorePair')

# A built but pillaged building still satisfies HasBuilding. The preparation
# and closing modifiers share the same inverse requirement, so both private
# forecasts stop immediately on restoration. This adds no real city yield.
GATES = """
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT DISTINCT r.RequirementId, 'MustBeFunctioning', '1'
FROM CSC_AI_LightInvestments i
JOIN Requirements r ON r.RequirementId = 'CSC_AI_READY_' || i.BuildingType || '_MISSING'
WHERE i.Stage IN (2, 3) AND i.Role IN ('producer','customer')
  AND r.RequirementType = 'REQUIREMENT_CITY_HAS_BUILDING' AND r.Inverse = 1;
"""

CHECK = """
            -- Replay only. inspectPair already established working Base
            -- and both mapped hosts. A legal repair with an operating
            -- partner uses the normal final-building band (+48 and +96).
            if complete and hostComplete and hasSeller and hasBuyer and link.service and link.paired then
                local item,other
                if localSeller and stock:IsPillaged(seller.Index)
                        and stock:GetBuildingLocation(seller.Index)==a and operating(customer,buyer,host) then
                    item,other=seller,b
                elseif localBuyer and customer:IsPillaged(buyer.Index)
                        and customer:GetBuildingLocation(buyer.Index)==b and operating(stock,seller,q) then
                    item,other=buyer,a
                end
                if item then
                    local legal=canCityProduce(ui,snapshot,pid,city:GetID(),item.Hash)
                    print('CSC_TEST_REPAIR',Game.GetCurrentGameTurn(),pid,city:GetID(),a,b,
                        item.BuildingType,tostring(legal),tostring(allowRepairOffer))
                    if legal and allowRepairOffer then offer(snapshot,item,4,link,a,b,other) end
                end
            end
"""


def build(payload, enabled):
    script=payload[LUA]
    start=b'    local function inspectPair(city,pid,ui,snapshot,source,q,complete,buyerCity,host,links,hostComplete)'
    buyer=b'            local hasBuyer=customer:HasBuilding(buyer.Index)'
    require(script.count(start)==script.count(buyer)==1, 'Expected one pinned trading pair reader')
    switch=b'    local allowRepairOffer='+str(enabled).lower().encode()+b'\n'
    script=script.replace(start,switch+start).replace(buyer,buyer+CHECK.encode())
    return {**payload,LUA:script,SQL:payload[SQL]+GATES.encode()}


def pin_pair(root):
    manifest=(root/'candidate.modinfo').read_bytes()
    payload=frozen_payload(root/'release-exchange10',manifest)
    for label,enabled in zip(LABELS,(False,True)):
        files=build(payload,enabled)
        expected={name:sha256(data).hexdigest() for name,data in files.items()}
        with TemporaryDirectory() as temp:
            for name,data in files.items():
                path=Path(temp)/name
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(data)
            frozen_payload(root/('release-'+label),manifest,expected,measured_files=Path(temp))
        print(label,expected[LUA],expected[SQL])


def results(pair):
    from rhai5_saved_building_replay import compare
    arms=tuple('delivery-'+name+'-repairs' for name in LABELS)
    reports=compare(pair,arms,delivery=True)
    baseline,trial=(load(pair/name/'inputs.json')['delivery'] for name in arms)
    require(baseline.keys()==trial.keys() and
            [k for k in baseline if baseline[k]!=trial[k]]==[Path(LUA).name],
            'Only the offer switch should change between repair arms')
    return reports


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    pin_pair(parser.parse_args().root)
