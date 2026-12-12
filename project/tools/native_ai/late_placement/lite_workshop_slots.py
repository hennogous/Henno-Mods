"""Offline attribution of RHAI5's next capacity-bearing foundation after a Lite layout.

K243 identifies the Workshop comparison and its position relative to Lite.
The physical observer supplies stable city IDs and district handles. Neither
a saved intention nor a player-wide production preference is a local site cue.
"""
from collections import Counter, defaultdict
import re

from vocabulary_outcomes import RHAI5_PLACEMENT


# Workshop 5.222 writes the post-placement capacity with different tokens
# for its normal, specialised and military branches. Aqueducts etc. without
# capacity must not consume the next comparison in this analysis.
CAPACITY = re.compile(r'~1(?:ig|gk|gf)~(\d+)/(\d+)')


class WorkshopSlots:
    def __init__(self, width):
        self.width = width
        self.starts = {}
        self.pending = {}
        self.reviews = defaultdict(list)

    def record(self, pos, line, tag, parts):
        if 'RH_m028:' in line and 'K243 T' in line:
            start = RHAI5_PLACEMENT.search(line)
            capacity = CAPACITY.search(line)
            if start and capacity:
                turn, player, _, kind, x, y = start.groups()
                plot = int(y)*self.width + int(x)
                self.starts[int(player), kind, plot, int(turn)] = (pos, *map(int, capacity.groups()))
        elif tag in ('CSC_LIGHT_CUSTOMER', 'CSC_LITE_SERVICE_SITE_PATTERN',
                     'CSC_LITE_CUSTOMER_INVESTMENT', 'CSC_LITE_EXCHANGE',
                     'CSC_LITE_CUSTOMER_SEARCH_MISS', 'CSC_LITE_CUSTOMER_WITHHELD',
                     'CSC_LOCAL_CUE_REVIEW'):
            turn, player, city = map(int, parts[:3])
            key = player, city
            review = self.pending.setdefault(key, {})
            if tag == 'CSC_LOCAL_CUE_REVIEW':
                # An empty review also supersedes the previous site's clues.
                self.reviews[key].append((pos, self.pending.pop(key)))
            elif tag == 'CSC_LITE_CUSTOMER_SEARCH_MISS':
                review['miss'] = True
            elif tag == 'CSC_LITE_CUSTOMER_WITHHELD':
                review['reason'] = parts[5]
            elif tag == 'CSC_LITE_EXCHANGE':
                review['plan'] = parts[-1]
            else:
                # The signed publisher clears any single clue from this pass.
                # When the same pattern remains active, only the investment
                # receipt repeats. Both receipts refer to one host and site.
                review.update(host=parts[3], target=int(parts[4]), turn=turn)

    def report(self, spells, observations, neighbors):
        by_city = defaultdict(list)
        by_plot = defaultdict(list)
        for event in observations:
            by_plot[event['plot']].append(event)
            if event['event'] != 'foundation':
                continue
            key = event['player'], event['district'], event['plot']
            # The observer can report the physical handle one turn later.
            for turn in (event['turn'], event['turn']-1):
                start = self.starts.get((*key, turn))
                if start:
                    by_city[event['player'], event['city']].append((*start, event))
                    break

        counts, winners, seen = Counter(), Counter(), set()
        reasons = Counter()
        for plan in spells:
            if plan['step'] != 'layout' or plan['outcome'] != 'exact_quarter':
                continue
            event = plan['decision']
            city = event['player'], event['city']
            if event['pos'] in seen:
                continue
            seen.add(event['pos'])
            starts = sorted(by_city[city], key=lambda row: row[0])
            index = next((i for i, row in enumerate(starts) if row[-1]['pos'] == event['pos']), None)
            if index is None:
                continue
            first, used, allowed, _ = starts[index]
            counts['planned_quarters'] += 1
            if used >= allowed:
                counts['filled_capacity'] += 1
            if index+1 == len(starts):
                continue
            end, _, _, winner = starts[index+1]
            # Do not credit a replacement on a razed or recaptured site as
            # follow-through for the original city, even with the same name.
            if winner['plot'] == event['plot'] or any(
                    event['pos'] < row['pos'] < end and
                    (row['player'], row['handle']) != (event['player'], event['handle'])
                    for row in by_plot[event['plot']]):
                counts['anchor_replaced'] += 1
                continue
            winners[winner['district']] += 1
            counts['next_foundation'] += 1
            review = next((r for pos, r in reversed(self.reviews[city]) if first < pos < end), None)
            if review is None:
                counts['no_intervening_review'] += 1
            elif 'host' in review:
                counts['customer_cue'] += 1
                if review['target'] in neighbors.get(event['plot'], ()):
                    counts['cue_beside_anchor'] += 1
                if (winner['district'], winner['plot']) == (review['host'], review['target']):
                    counts['cued_site_chosen'] += 1
            elif review.get('miss'):
                counts['search_miss'] += 1
            else:
                counts['no_customer_cue'] += 1
                if review.get('plan') == 'customer':
                    counts['uncued_customer_plan'] += 1
                    # Older pins lack the reason field. Keep them separate
                    # from a known admission, land or yield comparison.
                    reasons[review.get('reason', 'unrecorded')] += 1
        return dict(counts=counts, winners=winners, withheld=reasons)
