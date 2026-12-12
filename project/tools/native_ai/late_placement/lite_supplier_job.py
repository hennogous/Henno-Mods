"""Replay the Kawa handoff before the sole Rice disappears.

Controller experiment only. Use the same player-wide Improvements weight
as RHGrowthImprovements uses for a Farm. Both profiles load identical SQL.
Only one of them activates it in response to a legal job on the saved plan.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from driver import HERE, load, read, require
from lite_foundation_forecast import insert_once
from lite_release import frozen_payload
from lite_supplier_choice import compare
from rhai5_delivery import LUA, SQL


LABELS = ('jobOff', 'job90')


def build(payload, enabled):
    sql = insert_once(payload[SQL].decode('utf8'),
                      "UNION ALL SELECT 'UNIT_BUILDER', 'Units', 10 FROM CSC_AI_LiteProfile;",
                      "UNION ALL SELECT DISTINCT ImprovementType, 'Improvements', 90 FROM CSC_AI_LightSupply")
    experiment = read(HERE/'lite_supplier_job.lua')
    require(experiment.count('local enabled=false') == 1, 'Expected one diagnostic switch')
    if enabled:
        experiment = experiment.replace('local enabled=false', 'local enabled=true')
    script = insert_once(payload[LUA].decode('utf8'), '-- Exchange planning.', experiment)
    script = insert_once(script, '        savePlan(city,pid,turn,snapshot.savedExchange,best)',
                         '        servicePolicy.testSupplierJob(city,pid,turn,snapshot,best)')
    return {**payload, LUA: script.encode('utf8'), SQL: sql.encode('utf8')}


def verify_strategy(db):
    rows = db.execute("""SELECT f.Item, f.Value FROM AiFavoredItems f
            JOIN AiLists a USING (ListType)
            JOIN Strategy_Priorities p USING (ListType)
            JOIN StrategyConditions c ON p.StrategyType=c.StrategyType
            WHERE a.System='Improvements' AND f.ListType='CSC_AI_WANT_' || f.Item
              AND c.ConditionFunction='Call Lua Function' AND c.StringValue=f.ListType
              AND f.Favored=1 ORDER BY f.Item""").fetchall()
    expected = db.execute('SELECT DISTINCT ImprovementType,90 FROM CSC_AI_LightSupply ORDER BY 1').fetchall()
    require(rows == expected and ('IMPROVEMENT_FARM', 90) in rows, 'Missing native supplier preferences')
    return dict(rows)


def pin_pair(root):
    # The original observer was eliminated after this save. Follow its
    # archived receipt rather than using a later, different session owner.
    final = root/'101226097/lite-workshop-exchange2-t250'
    source = Path(load(final/'resumed.json')['prior'])
    require(source.parent.resolve() == final.parent.resolve() and
            load(source/'session-closed.json')['verified'], 'Check pre-reload game')
    original = (root/'candidate.modinfo').read_bytes()
    payload = frozen_payload(root/'release-exchange2', original, load(source/'protocol.json')['lite_release'])
    for label, enabled in zip(LABELS, (False, True)):
        files = build(payload, enabled)
        expected = {name: sha256(data).hexdigest() for name, data in files.items()}
        with TemporaryDirectory() as temp:
            for name, data in files.items():
                dest = Path(temp)/name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
            frozen_payload(root/('release-'+label), original, expected, measured_files=Path(temp))
        print(label, expected[LUA], expected[SQL])
    return source


def run(root):
    source = pin_pair(root)
    # Original T101 ownership-change event identifies City Center 2509.
    # The controller follows that location even if the T100 name differs.
    compare(source, root.parent/'csc-service-proxies-20261128/qualification-package.json',
            *(root/('release-'+label) for label in LABELS), 100, 115, 5, 'LOC_CITY_NAME_KAWA',
            2436, 'DISTRICT_COMMERCIAL_HUB', 'YIELD_GOLD', workshop_job=True, center=2509)
    for label in LABELS:
        out = source/'job-deposit-2436-100-115'/('release-'+label)
        log = read(out/'Lua.log').splitlines()
        state = load(out/'result.json')['district']['supplier_history']
        print(label, 'Offer and strategy reads', [line for line in log if 'CSC_TEST_SUPPLIER_JOB_' in line])
        print(label, 'Changes', [row for i,row in enumerate(state) if not i or
              any(row[k]!=state[i-1][k] for k in ('player','city','landowner','district_site','resource','improvement','pillaged'))])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--run',action='store_true',help='Use the game controller for both T100–115 replays')
    args = parser.parse_args()
    (run if args.run else pin_pair)(args.root)
