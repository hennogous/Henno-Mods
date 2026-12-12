"""One-variable test of the Stage 3 producer forecast at a working customer.

Use the same exchange12 delivery on the T200 Workshop closeTrade save.
The game already reads the local closing property at grade 2. Change
only its private forecast amount for producer definitions at Stage 3.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from driver import require
from lite_release import frozen_payload
from rhai5_delivery import SQL
from rhai5_saved_building_replay import compare


CONTROL = 'exchange12'
TRIAL = 'seller288'
ORIGINAL = "SELECT Rule, 'Amount', '96' FROM CSC_AI_LiteClosingRules;"
# Existing +48 stays. Double the total from 144 to 288 by changing the
# extra 96 to 240 only on a seller with an actual working buyer.
REVISED = """SELECT Rule, 'Amount',
    CASE WHEN BuildingType IN (
        SELECT BuildingType FROM CSC_AI_LightInvestments WHERE Stage = 3 AND Role = 'producer'
    ) THEN '240' ELSE '96' END
FROM CSC_AI_LiteClosingRules;"""


def stronger(sql):
    require(sql.count(ORIGINAL.encode()) == 1, 'Closing rule changed')
    return sql.replace(ORIGINAL.encode(), REVISED.encode())


def pin(root):
    original = (root/'candidate.modinfo').read_bytes()
    base = root/('release-'+CONTROL)
    require((base/'identity.json').is_file(), 'Use the archived control')
    payload = frozen_payload(base, original)
    payload[SQL] = stronger(payload[SQL])
    hashes = {k:sha256(v).hexdigest() for k,v in payload.items()}
    with TemporaryDirectory() as temp:
        for name,data in payload.items():
            dest = Path(temp)/name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        frozen_payload(root/('release-'+TRIAL), original, hashes, measured_files=Path(temp))
    return hashes[SQL]


def results(root):
    import json
    home = root/'81226097/lite-closeTrade-t250/first-building-200-240'
    arms = tuple('delivery-'+name for name in (CONTROL,TRIAL))
    for label,arm in zip((CONTROL,TRIAL),arms):
        receipt = json.loads((root/('release-'+label)/'identity.json').read_text(encoding='utf8'))
        observed = json.loads((home/arm/'inputs.json').read_text(encoding='utf8'))
        require(observed['delivery']=={Path(k).name:v for k,v in receipt['files'].items()},
                'Unexpected saved replay delivery')
    data = compare(home,arms,delivery=True)
    (home/'seller-comparison.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    return data['service_turns']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--pin', action='store_true')
    args = parser.parse_args()
    print(pin(args.root) if args.pin else results(args.root))
