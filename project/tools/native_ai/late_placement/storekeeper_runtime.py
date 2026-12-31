"""Count only sampled Storekeeper turns with a native attachment and Service recipient."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re


ATTACH = 'MOD_CSC_BAKERS_STAGE_2_EFFECT_ATTACH_CITY_'
EFFECT = 'MOD_CSC_BAKERS_STAGE_2_EFFECT_GROWTH_'
MILLS = {'WATER', 'WIND'}


def district_object(value):
    instance, kind, fields = value.split(' ', 2)
    if kind != 'LOC_MODIFIER_OBJECT_DISTRICT':
        raise ValueError(f'Expected a native district object, got {kind}')
    values = {key: int(raw) for key, raw in re.findall(r'(\w+):\s*(-?\d+)', fields)}
    return int(instance), values['Owner'], values['City'], values['District']


def confirmed_chains(instances, subjects):
    anchors = defaultdict(set)
    effects = defaultdict(set)
    for modifier, (definition, active, count, owner) in instances.items():
        recipients = subjects.get(modifier, ())
        if len(recipients) != count or len(set(recipients)) != count:
            raise ValueError(f'Incomplete Storekeeper subjects for {modifier}')
        if not active or not recipients:
            continue
        if definition.startswith(ATTACH) and definition[len(ATTACH):] in MILLS:
            source = district_object(owner)
            for subject in recipients:
                customer = district_object(subject)
                if customer[1] == source[1]:
                    anchors[definition[len(ATTACH):], customer].add(source[1:])
        elif definition.startswith(EFFECT) and definition[len(EFFECT):] in MILLS:
            customer = district_object(owner)
            if len(recipients) == 1 and district_object(recipients[0]) == customer:
                effects[definition[len(EFFECT):], customer].add(modifier)

    # A recipient may get the same effect from two Quarters. Count the
    # sources only if there are enough independently active effect copies
    # to match every observed attachment for that recipient and Mill type.
    confirmed, ambiguous = set(), set()
    for key, sources in anchors.items():
        copies = len(effects[key])
        if copies == len(sources):
            confirmed.update(sources)
        elif copies:
            ambiguous.update(sources)
    return confirmed, ambiguous - confirmed


def sampled_chains(text):
    instances, subjects, samples = {}, defaultdict(list), {}
    current = None
    for line in text.splitlines():
        if 'CSC_STOREKEEPER_' not in line:
            continue
        kind, raw_turn, *fields = line.split('CSC_STOREKEEPER_', 1)[1].strip().split('\t')
        turn = int(raw_turn)
        if current is not None and current != turn:
            raise ValueError('Storekeeper snapshot lacks its end record')
        current = turn
        if kind == 'INSTANCE':
            raw_modifier, definition, active, count, owner = fields
            modifier = int(raw_modifier)
            if modifier in instances or active not in ('true', 'false'):
                raise ValueError('Invalid Storekeeper modifier instance')
            instances[modifier] = definition, active == 'true', int(count), owner
        elif kind == 'SUBJECT':
            raw_modifier, subject = fields
            modifier = int(raw_modifier)
            if modifier not in instances:
                raise ValueError('Storekeeper subject has no modifier instance')
            subjects[modifier].append(subject)
        elif kind == 'END':
            if fields != [str(len(instances))]:
                raise ValueError('Incorrect Storekeeper instance count')
            chains = confirmed_chains(instances, subjects)
            if turn in samples and samples[turn] != chains:
                raise ValueError(f'Conflicting Storekeeper samples at turn {turn}')
            samples[turn] = chains
            instances, subjects, current = {}, defaultdict(list), None
        else:
            raise ValueError(f'Unknown Storekeeper record {kind}')
    if current is not None:
        raise ValueError('Unfinished Storekeeper snapshot')
    return samples


def contiguous_ranges(turns):
    ranges = []
    for turn in turns:
        if ranges and turn == ranges[-1][1] + 1:
            ranges[-1][1] = turn
        else:
            ranges.append([turn, turn])
    return ranges


def audit(text, players, *, expected_turns=None, before_turn=None):
    samples = sampled_chains(text)
    if before_turn is not None:
        samples = {turn: sample for turn, sample in samples.items() if turn < before_turn}
    if not samples:
        raise ValueError('No Storekeeper snapshots')
    expected = set(range(min(samples), max(samples) + 1)) if expected_turns is None else set(expected_turns)
    missing = expected - samples.keys()
    if expected_turns is not None:
        unexpected = samples.keys() - expected
        if missing or unexpected:
            raise ValueError(f'Storekeeper clock coverage differs: missing {sorted(missing)}, '
                             f'unexpected {sorted(unexpected)}')
    clocks = sorted(samples)
    active, ambiguous = defaultdict(list), defaultdict(list)
    for turn in clocks:
        confirmed, uncertain = samples[turn]
        for chain in confirmed:
            if chain[0] in players:
                active[chain].append(turn)
        for chain in uncertain:
            if chain[0] in players:
                ambiguous[chain].append(turn)
    chains = []
    for (player, city, district), turns in sorted(active.items()):
        active_or_ambiguous = set(turns).union(ambiguous.get((player, city, district), ()))
        # Neither a missing sample nor ambiguous attribution is proof of loss.
        inactive = (turn for turn in clocks if turn > turns[0] and turn not in active_or_ambiguous)
        chains.append(dict(player=player, city=city, quarter=district, turns=len(turns),
                           active_ranges=contiguous_ranges(turns),
                           inactive_after_first=contiguous_ranges(inactive)))
    return {
        'sampled_turns': clocks,
        'unsampled_turns': sorted(missing),
        'active_turns': chains,
        'ambiguous_attribution': [dict(player=player, city=city, quarter=district, ranges=contiguous_ranges(turns))
                                  for (player, city, district), turns in sorted(ambiguous.items())],
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log', type=Path)
    parser.add_argument('--players', type=int, nargs='+', required=True,
                        help='Original AI player IDs from the verified game setup')
    parser.add_argument('--expected-turns', type=int, nargs=2, metavar=('FIRST', 'LAST'),
                        help='Require every clock in this inclusive interval, including the endpoints')
    args = parser.parse_args()
    expected = None
    if args.expected_turns:
        first, last = args.expected_turns
        if last < first:
            parser.error('Expected FIRST <= LAST')
        expected = range(first, last + 1)
    print(json.dumps(audit(args.log.read_text(encoding='utf-8-sig'), set(args.players),
                           expected_turns=expected), indent=2))
