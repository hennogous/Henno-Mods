"""Replay the same early foundations using a district cue independent of Mill tech.

Keep firstwork0/960 reproducible. Build distinct pins from their original
parent and reuse the exact Workshop opening, screening rules and site reader.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import lite_foundation_forecast as future
import rhai5_workshop_controls as controls
from driver import HERE, load, read, require, write_json
from lite_first_work_windows import audit
from lite_release import frozen_payload
from rhai5_delivery import LUA, SQL


LABELS = ('worksite0', 'worksite1024')


def build(payload, enabled):
    template = future.build(payload, enabled)[LUA].decode('utf8')
    # Keep one selector and its lifetime. Replace just the publishing path
    # and its renewal, so no additional private building yield is registered.
    before = "        local rule=key..name"
    after = "        print('CSC_TEST_FOUNDATION_BEGIN'"
    require(template.count(before) == template.count(after) == 1, 'Check forecast writer')
    lua = template[:template.index(before)] + template[template.index(after):]
    publish = '    local function publish(city,center,candidate)'
    lua = future.insert_once(lua, publish, read(HERE/'lite_first_work_direct.lua'))
    lua = lua.replace(publish, publish+'\n        displayWorksite(city,center,candidate)', 1)
    fixes = {
        # See AI-N191. Index is the second explicit argument on installed XP2.
        'queue:HasDistrictProductionProgress(row.Index)': 'queue:HasDistrictProductionProgress(0,row.Index)',
        "if current and current.name==center:GetProperty(key..'SELLER') then return end":
            "if current and current.name==center:GetProperty(key..'SELLER') then\n"
            "                    displayWorksite(city,center,current)\n                    return\n                end",
    }
    for old, new in fixes.items():
        require(lua.count(old) == 1, 'Check first-work selector at '+old)
        lua = lua.replace(old, new)
    return {**payload, LUA:lua.encode('utf8'),
            SQL:payload[SQL]+b'\n'+(HERE/'lite_first_work_direct.sql').read_bytes()}


def pin_pair(root, labels=LABELS, builder=build):
    original = (root/'candidate.modinfo').read_bytes()
    measured = load(root/'101226097/lite-workshop-layoutfit1-t250/protocol.json')['lite_release']
    payload = frozen_payload(root/'release-layoutfit1', original, measured)
    for label in labels:
        files = builder(payload, label == labels[1])
        hashes = {k:sha256(data).hexdigest() for k, data in files.items()}
        with TemporaryDirectory() as temp:
            for name, data in files.items():
                dest = Path(temp)/name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
            frozen_payload(root/('release-'+label), original, hashes, measured_files=Path(temp))
        print(label, hashes[LUA], hashes[SQL], flush=True)


def run(root, seed, labels=LABELS, output='worksite-comparison.json'):
    reference = root.parent/'csc-lite-rhai5-qualification'
    workshop = Path(load(root/'study.json')['pins']['packages']['rhai5']['path'])
    pins = controls.pin(root, reference, workshop)
    manifest = load(root.parent/'csc-service-proxies-20261128/qualification-package.json')
    controls.game.NativeSession = controls.shortlist_pair.NativeSession = controls.ReplaySession
    results = {}
    home = root/str(seed)
    openings = []
    for label in labels:
        controls.play(root, reference, pins, manifest, seed, release=label, endpoint=75)
        arm = home/f'lite-workshop-{label}-t75'
        openings.append(load(arm/'protocol.json')['shared_save'])
        log = read(arm/'Lua.log')
        require('CSC_TEST_FOUNDATION_READY\t'+str(label == labels[1]).lower() in log and
                not any('Runtime Error' in r and 'CSC_AI_Lite' in r for r in log.splitlines()),
                'Check diagnostic initialization and event errors')
        record = future.report(arm)
        record['windows'] = list(audit(arm))
        marker = 'CSC_TEST_WORKSITE_PREVIEW\t'
        record['readback'] = [r.split(marker)[1].split() for r in log.splitlines() if marker in r]
        results[label] = record
    require(openings[0] == openings[1], 'Opening save changed')
    paired = future.matched(dict(zip(future.LABELS, results.values())))
    paired['order'] = labels
    results['matched'] = paired
    write_json(home/output, results)
    print(paired, flush=True)
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--run', action='store_true')
    parser.add_argument('--seed', type=int, choices=controls.SEEDS, default=101226097)
    args = parser.parse_args()
    pin_pair(args.root)
    if args.run:
        run(args.root, args.seed)
