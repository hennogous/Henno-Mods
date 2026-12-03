"""Find spatial guard options in a recorded native district-site survey."""

import argparse
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Site:
    plot: int
    owned: bool
    threatened: bool
    known: bool
    clues: dict[str, int]
    ordinary: int
    private: int


def observed_sites(path, city, turn):
    sites = {}
    with path.open(encoding='utf-8-sig') as source:
        for line in source:
            fields = line.rstrip('\r\n').split('\t')
            if not fields[0].endswith('_SITE') or fields[1:3] != [str(turn), city]:
                continue
            _, _, _, plot, group, last, known, clues, ordinary, private = fields
            if ordinary == '-' or private == '-':
                raise ValueError(f'Native adjacency missing at plot {plot}')
            terms = (part.split('=', 1) for part in clues.split(',') if part)
            sites[int(plot)] = Site(int(plot), group == '1', last == 'true', known == 'true',
                                    {kind: int(count) for kind, count in terms}, int(ordinary), int(private))
    return sites


def screen(sites, target_plot, max_ordinary_gap, amount=1):
    """Keep the best comparable owned alternatives clear of the deduction.

    Rank spatial separation only. Ordinary adjacency gates comparability;
    private and ordinary yields are separate inputs to native valuation.
    Civ prorates a dynamic terrain amount before integer truncation. One
    unit at six matches preserves a four-match alternative. Two units at
    that threshold also subtract one at four matches. Verify the proposed
    descriptor and combined private yield with a native preview.
    """
    target = sites[target_plot]
    if not target.owned or not target.threatened or not target.known:
        raise ValueError(f'Plot {target_plot} is outside the visible owned guard scope')
    alternatives = [site for site in sites.values() if site.owned and not site.threatened]
    if not alternatives:
        return [], []
    best = max(site.ordinary for site in alternatives)
    if best < target.ordinary - max_ordinary_gap:
        return [], []

    # Spare all equally strong sites, including frontier land that might be
    # purchased. As in the original guard, fog permits only the known river
    # predicate. Weak-site collateral is allowed once and reported explicitly.
    protected = {site.plot for site in sites.values() if not site.threatened and site.ordinary >= best}
    candidates = []
    for clue, threshold in target.clues.items():
        if clue != 'RIVER' and any(not site.known for site in sites.values()):
            continue
        deductions = {site.plot: amount * site.clues.get(clue, 0) // threshold for site in sites.values()}
        if any(deductions[index] for index in protected):
            continue
        if any(value > amount for value in deductions.values()):
            continue
        weak = sorted(site.plot for site in sites.values() if not site.threatened and deductions[site.plot])
        candidates.append((clue, threshold, weak))
    candidates.sort(key=lambda result: (len(result[2]), result[1], result[0]))
    return sorted(protected), candidates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('survey', type=Path)
    parser.add_argument('city')
    parser.add_argument('turn', type=int)
    parser.add_argument('target', type=int)
    parser.add_argument('--max-ordinary-gap', type=int, default=1)
    parser.add_argument('--amount', type=int, default=1, help='Private points deducted at the full count')
    args = parser.parse_args()
    if args.amount < 1:
        parser.error('--amount must be positive')
    sites = observed_sites(args.survey, args.city, args.turn)
    protected, candidates = screen(sites, args.target, args.max_ordinary_gap, args.amount)
    target = sites[args.target]
    print(f'Target {target.plot}: ordinary {target.ordinary}, private {target.private}')
    for index in protected:
        site = sites[index]
        print(f'Keep {site.plot}: ordinary {site.ordinary}, private {site.private}, owned {site.owned}')
    for clue, threshold, weak in candidates:
        print(f'{clue} at {threshold}, -{args.amount}: also affects weaker alternatives {weak}')
    if not candidates:
        print('No candidate separated this target from comparable sites.')


if __name__ == '__main__':
    main()
