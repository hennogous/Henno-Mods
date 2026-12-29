"""Reanalyse existing five-turn controller benchmarks without touching Civ.

The usual clean sample removes the interval starting on a controller stop.
The preceding interval can still include the return to a local player. Compare
it to surrounding uninterrupted play, separating the 25-turn census. This is
a sensitivity check. Local player UI work can also occur in ordinary games.
"""
import argparse
import json
import statistics
from pathlib import Path


def describe(values):
    if not values:
        return {"n": 0}
    return dict(n=len(values), mean=statistics.mean(values),
                median=statistics.median(values), maximum=max(values))


def compare(samples, first=2, last=249):
    """Keep the original exclusions and the same turn indices on each side."""
    shared = set.intersection(*(set(s) for s in samples.values()))
    turns = sorted(t for t in shared if first <= t <= last)
    if not turns or any(t % 5 == 0 for t in turns):
        raise ValueError("Expected matched, clean five-turn samples")
    result = {}
    for mode, seconds in samples.items():
        incoming = [t for t in turns if t % 5 == 4]
        # T-1 and T+2 are the nearest ordinary intervals. T+1 contains
        # the controller handoff. Exclude census turns from this contrast.
        local = [seconds[t] - (seconds[t-1] + seconds[t+2]) / 2
                 for t in incoming if t % 25 != 24 and t-1 in turns and t+2 in turns]
        result[mode] = {
            "published": describe([seconds[t] for t in turns]),
            "interior": describe([seconds[t] for t in turns if t % 5 in (1, 2, 3)]),
            "return": describe([seconds[t] for t in incoming]),
            "return_without_census": describe([seconds[t] for t in incoming if t % 25 != 24]),
            "return_with_census": describe([seconds[t] for t in incoming if t % 25 == 24]),
            "return_minus_neighbours": dict(describe(local), positive=sum(v > 0 for v in local)),
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folders", type=Path, nargs="+", help="Sessions containing measured.json")
    parser.add_argument("--last", type=int, default=249)
    parser.add_argument("--first", type=int, default=2)
    args = parser.parse_args()
    samples = {}
    for folder in args.folders:
        rows = json.loads((folder / "measured.json").read_text(encoding="utf-8-sig"))
        samples[str(folder)] = {int(k): v for k, v in rows["clean"].items()}
    print(json.dumps(compare(samples, args.first, args.last), indent=2))


if __name__ == "__main__":
    main()
