"""Test one native supplier weight with RHAI5's raw gift score held constant.

Replay Stirling's T125 position ahead of Big Ben. The native improvement
valuator sees the yield type. Workshop 5.222 reads the unweighted positive
amount of each improvement edge instead. Keep every edge and raw value.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from driver import HERE, load, lua, read, require, write_json
from lite_release import frozen_payload
from lite_supplier_choice import check_policy
from lite_supplier_retention import decisions
from rhai5_delivery import SQL
from rhai5_saved_building_replay import compare, replay


CASE = dict(player=5, city='LOC_CITY_NAME_STIRLING', plot=2713, wonder='BUILDING_BIG_BEN')
WEIGHTS = {'exchange12':1, 'input6':6}
# The two private yields already use the same leader bias. Change the
# native default weight using the existing six-point type. A supply job
# satisfies an improvement family, so this also affects ordinary Farms.
# Keep the experiment in the controller until that tradeoff is measured.
WEIGHTED = b"""
UPDATE Adjacency_YieldChanges
SET YieldType = 'YIELD_CSC_AI_CUSTOMER_SITE'
WHERE ID GLOB 'CSC_AI_SUPPLY_JOB_*' AND YieldType = 'YIELD_CSC_AI_PLACEMENT'
    AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 1)
    AND EXISTS (
        SELECT 1
        FROM Improvement_Adjacencies i JOIN CSC_AI_LightSupply s USING (ImprovementType)
        WHERE i.YieldChangeId = Adjacency_YieldChanges.ID
            AND Adjacency_YieldChanges.AdjacentDistrict = 'DISTRICT_CSC_' || s.QuarterKey || '_QUARTER'
            AND s.MaterialClass = 'CLASS_CSC_' || s.QuarterKey || '_BASE'
    );
"""


def pin(root):
    original = (root/'candidate.modinfo').read_bytes()
    base = root/'release-exchange12'
    require((base/'identity.json').is_file(), 'Use the archived exchange12 control')
    payload = frozen_payload(base, original)
    payload[SQL] += WEIGHTED
    hashes = {k:sha256(v).hexdigest() for k,v in payload.items()}
    with TemporaryDirectory() as temp:
        for name,data in payload.items():
            dest = Path(temp)/name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        frozen_payload(root/'release-input6', original, hashes, measured_files=Path(temp))
    return hashes[SQL]


def check_weights(db, label):
    rows = db.execute("""
        SELECT DISTINCT a.ID, i.ImprovementType, a.AdjacentDistrict, a.YieldChange,
               a.TilesRequired, y.DefaultValue
        FROM Improvement_Adjacencies i
        JOIN Adjacency_YieldChanges a ON a.ID = i.YieldChangeId
        JOIN Yields y ON y.YieldType = a.YieldType
        JOIN CSC_AI_LightSupply s ON s.ImprovementType = i.ImprovementType
        WHERE a.ID GLOB 'CSC_AI_SUPPLY_JOB_*'
          AND a.AdjacentDistrict = 'DISTRICT_CSC_' || s.QuarterKey || '_QUARTER'
          AND s.MaterialClass = 'CLASS_CSC_' || s.QuarterKey || '_BASE'
        ORDER BY 1,2
    """).fetchall()
    require(any(r[1:3] == ('IMPROVEMENT_FARM','DISTRICT_CSC_BAKERS_QUARTER') for r in rows)
            and all(r[5] == WEIGHTS[label] for r in rows), 'Check active supplier weights')
    return rows


def run(root):
    pin(root)
    source = root/'81226097/lite-closeTrade-t250'
    receipt = source/'building-replay-saves/receipt-125.json'
    manifest = root.parent/'csc-service-proxies-20261128/qualification-package.json'
    survey = '\n'.join(read(HERE/name) for name in ('city_material_cue_sites.lua','observe_supply_district_sites.lua'))
    survey += '\nlocal case='+lua(CASE)+'\n'+read(HERE/'lite_supplier_wonder.lua')
    pair = source/'first-building-125-145'
    records = {}
    raw = []
    for label in WEIGHTS:
        replay(source,receipt,manifest,145,False,first_building='afterCompletion',
               test_delivery=True,release_label=label,watch_trades=True,wonder_survey=survey)
        arm = pair/('delivery-'+label+'-wonder')
        check_policy(read(arm/'Lua.log'))
        raw.append([r[:5] for r in load(arm/'supplier-weights.json')])
        report = decisions(arm,CASE,125,145)
        require(set(range(125,145)) <= {r['turn'] for r in report['supplier']}, 'Incomplete supplier history')
        records[arm.name] = report
    require(raw[0]==raw[1], 'Workshop raw supplier edges differ')
    data = compare(pair,tuple(records),delivery=True)
    data['wonder'] = records
    write_json(pair/'workshop-retention.json',data)
    for name,row in records.items():
        print(name, row['contracts'], row['supplier'][-1])
    print('Service turns',data['service_turns'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--run',action='store_true')
    args = parser.parse_args()
    print(run(args.root) if args.run else pin(args.root))
