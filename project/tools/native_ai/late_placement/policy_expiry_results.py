"""Compare the turn 181 wildcard expiry, district payouts and observed policy choices."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from driver import load, require


def read_case(folder):
    for receipt in ('session-closed', 'preferences-restored'):
        require(load(folder/(receipt+'.json'))['verified'], 'Session did not close cleanly')
    observations = {}
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as lines:
        for line in lines:
            if 'CSC_POLICY_SAMPLE\t' not in line:
                continue
            t, player, plot, rule, proposed, value = line.split('CSC_POLICY_SAMPLE\t',1)[1].split()
            key = (int(t),int(player),int(plot),rule)
            require(key not in observations, 'Duplicate district reading')
            # Keep the Lua amount and native district yield separate. The
            # latter includes other active bonuses and is the parity check.
            observations[key] = (float(proposed),float(value))
    slot_rows = Counter()
    with (folder/'AI_GovtPolicies.csv').open(encoding='utf-8-sig',errors='replace') as lines:
        for line in lines:
            row = [cell.strip() for cell in line.split(',')]
            if len(row)>3 and row[0]=='181' and row[2]=='Slot Policy':
                slot_rows[row[1],row[3]] += 1
    start = end = None
    entries = failed = 0
    with (folder/'GameEffects.log').open(encoding='utf-8-sig',errors='replace') as lines:
        for line in lines:
            if '[Turn: 181]' not in line:
                continue
            if 'from <World Congress>' in line and 'Detaching Modifier' in line:
                stamp = float(line.split(']',1)[0][1:])
                if start is not None:
                    end = stamp
                    break
                if ':GOVT_ADD_WILDCARD_SLOT>' in line:
                    start = stamp
            if start is not None and 'MOD_CSC_ADJ_' in line and '_POLICY_' in line:
                entries += 1
                failed += int('Failed' in line)
    require(start is not None and end is not None and end>=start,'No matched slot expiry')
    require(observations and slot_rows,'Missing policy observations')
    require(any(k[0]==181 for k in observations) and any(k[0]==182 for k in observations),
            'Need payout readings on both sides of the slot change')
    stats = dict(turn_seconds=load(folder/'elapsed.json')['181'], wildcard_seconds=end-start,
                 policy_effect_lines=entries, failed_removals=failed, slot_selections=sum(slot_rows.values()),
                 samples=len(observations), positive=sum(v[0]>0 for v in observations.values()))
    return observations,slot_rows,stats


def compare(control, candidate):
    old,a,left = read_case(control)
    new,b,right = read_case(candidate)
    common = old.keys() & new.keys()
    changes = sorted(k for k in common if old[k]!=new[k])
    return dict(control=left, candidate=right, matching_cards=a==b,
                common_rows=len(common), unmatched=len(old.keys() ^ new.keys()),
                matched_by_turn={t:sum(k[0]==t and old[k]==new[k] for k in common)
                                 for t in sorted({k[0] for k in common})},
                changed_by_turn=dict(Counter(k[0] for k in changes)),
                positive_matches=sum(old[k]==new[k] and old[k][0]>0 for k in common),
                changes=len(changes), examples=[(k,old[k],new[k]) for k in changes[:12]])


if __name__ == '__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('control',type=Path)
    parser.add_argument('candidate',type=Path)
    args=parser.parse_args()
    print(json.dumps(compare(args.control,args.candidate),indent=2))
