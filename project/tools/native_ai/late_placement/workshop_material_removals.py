"""Count Workshop foundations that displaced a mapped deposit and follow the last Base."""
import re
from collections import Counter, defaultdict

from driver import load
from service_proxy_results import base_loss_cohort
from vocabulary_outcomes import opening_geography, RHAI5_PLACEMENT


REMOVAL = re.compile(r'over (RESOURCE_\w+) -([\d.]+) \(the tile yields \d+([^)]*)\)')


def report(folder):
    source = load(folder/'source.json')
    width = source['map_signature'][0]
    seats = set(source['original_ai'])
    opening = opening_geography(folder)
    if not opening:
        raise ValueError(f'Missing opening material catalogue for {folder}')
    materials = {row['type'] for row in opening['material_tags'] if row['tag'].endswith(('_BASE','_SPEC'))}
    rings = {row['index']:row['neighbors'] for row in opening['plots']}
    owners = defaultdict(set)
    choices = {}
    with (folder/'Lua.log').open(encoding='utf-8-sig',errors='replace') as stream:
        for line in stream:
            if 'CSC_QUARTER_WATCH_SITE\t' in line:
                row = dict(part.split('=',1) for part in line.split('CSC_QUARTER_WATCH_SITE\t')[1].split() if '=' in part)
                if row['event'] in ('foundation','ownership-change'):
                    owners[int(row['plot'])].add((int(row['turn']),int(row['player'])))
            elif 'K243 T' in line:
                match = RHAI5_PLACEMENT.search(line)
                if match:
                    turn, player, _, district, x, y = match.groups()
                    if int(player) in seats:
                        choices[int(player),int(y)*width+int(x),int(turn)] = (district,REMOVAL.search(line))

    losses = Counter((c['player'],c['supplier_plot'],c['rhai5_direct_placement_turn'])
                     for c in base_loss_cohort(folder)['first_loss_cases'] if c.get('rhai5_direct_placement_turn') is not None)
    counts = Counter(direct_foundations=len(choices))
    for (player,plot,turn), (_,match) in choices.items():
        if not match or match[1] not in materials:
            continue
        counts['removed_mapped_material'] += 1
        counts['charged_trait_or_belief_cost'] += 'our traits or beliefs use it' in match[3]
        # A quarter can change hands. Read the latest ownership observed
        # strictly before the foundation; same-turn transfers are ambiguous.
        nearby = []
        for adj in rings[plot]:
            history = [(t,p) for t,p in owners[adj] if t<turn]
            if history:
                latest = max(t for t,_ in history)
                nearby.append({p for t,p in history if t==latest})
        counts['beside_recorded_own_quarter'] += {player} in nearby
        affected = losses[player,plot,turn]
        counts['removed_final_base_plots'] += bool(affected)
        counts['quarters_losing_final_base'] += affected
    return dict(counts)
