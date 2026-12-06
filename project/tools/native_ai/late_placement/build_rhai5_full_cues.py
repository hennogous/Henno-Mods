"""Export the placement-only Lua and SQL from the Full + RHAI5 coexistence trial."""

import argparse
from pathlib import Path

from driver import HERE, read, require
from lightweight_guidance import (
    city_sites_source,
    paired_layout_source,
    relief_sql,
    vocabulary_source,
)


def build():
    # RHAI5's direct district planner reads native adjacency. Reuse the
    # bounded Lite site cues for this consumer, while Full still supplies
    # its own economy, material jobs and production offers. The six-point
    # relief is the same private-yield weight as in the paired Lite trial.
    scripts = (
        'local reliefWeight=6',
        city_sites_source(False),
        paired_layout_source(False),
        read(HERE / 'layout_floor.lua'),
        'pairPolicy.guardFrontier=true',
        'pairPolicy.releaseAmbiguousFloor=true',
        vocabulary_source(True),
        read(HERE / 'local_material_guidance.lua'),
    )
    sql = b'\n'.join((
        (HERE / 'paired_material_rules.sql').read_bytes(),
        relief_sql(6),
        (HERE / 'city_vocabulary_rules.sql').read_bytes(),
    ))
    lua = ('do\n' + '\n'.join(scripts) + '\nend\n').encode('utf-8')
    return {'CSC_Bench_Rhai5_Hybrid_Cues.sql': sql, 'CSC_Bench_Rhai5_Hybrid_Cues.lua': lua}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='Directory for the two diagnostic overlays')
    args = parser.parse_args()
    files = build()
    args.output.mkdir(parents=True, exist_ok=True)
    for name, contents in files.items():
        path = args.output / name
        require(not path.exists() or path.read_bytes() == contents, f'Existing file differs: {path}')
    for name, contents in files.items():
        path = args.output / name
        if not path.exists():
            path.write_bytes(contents)
