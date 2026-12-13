"""Remove one family of Lite offers at a time in the archived three-Quarter game.

These SQL overlays are diagnostics. They preserve the real improvement
yields, material tags and all other Lite policy. A matched reservation
and Builder completion are the relevant results for each physical tile.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from driver import load, require, write_json
from lite_release import frozen_payload
from lite_supplier_choice import compare
from rhai5_delivery import SQL


CASES = {
    # While watching the early Farm proposals, also read the legal Aqueduct
    # sites before Teayo fills the western approach to the city.
    'farm': (150, 172, 1770, 'TEAYO', 1989, 'DISTRICT_AQUEDUCT'),
    'mine': (200, 220, 2437, 'MALINALCO', 2437, 'DISTRICT_COMMERCIAL_HUB'),
}
FILTERS = {
    'farm': "ImprovementType='IMPROVEMENT_FARM' AND YieldChangeId GLOB 'CSC_AI_RETAIN_*'",
    'mine': """ImprovementType='IMPROVEMENT_MINE' AND YieldChangeId GLOB 'CSC_AI_SUPPLY_JOB_*'
        AND NOT EXISTS (
            SELECT 1 FROM Adjacency_YieldChanges a JOIN CSC_AI_LightSupply s
            ON a.AdjacentDistrict='DISTRICT_CSC_'||s.QuarterKey||'_QUARTER'
            WHERE a.ID=Improvement_Adjacencies.YieldChangeId
              AND s.ImprovementType=Improvement_Adjacencies.ImprovementType
              AND s.MaterialClass='CLASS_CSC_'||s.QuarterKey||'_BASE'
        )""",
}


def statement(test):
    return """
-- Diagnostic only. Withdraw the selected family bonus without changing
-- any real yields, build restrictions or linked producer definitions.
DELETE FROM Improvement_Adjacencies
WHERE EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop=0) AND
    """ + FILTERS[test] + ";\n"


def pin(root, test):
    manifest = (root/'candidate.modinfo').read_bytes()
    payload = frozen_payload(root/'release-control',manifest)
    payload[SQL] += statement(test).encode()
    label = root/f'release-without{test}'
    hashes = {k:sha256(data).hexdigest() for k,data in payload.items()}
    with TemporaryDirectory() as temp:
        for name,data in payload.items():
            dest=Path(temp)/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(data)
        frozen_payload(label,manifest,hashes,measured_files=Path(temp))
    return label


def run(root, source, test):
    start,end,job,city,tile,district=CASES[test]
    base=root/'release-control'
    other=pin(root,test)
    require(load(source/'protocol.json')['lite_release']==load(base/'identity.json')['files'],
            'Use the exact original Lite control')
    compare(source,root/'qualification.json',base,other,start,end,3,'LOC_CITY_NAME_'+city,
            tile,district,'YIELD_GOLD',standalone_job=job)
    pair=source/f'job-{job}-{start}-{end}'
    old,new=(set(map(tuple,load(pair/p.name/'job-edges.json'))) for p in (base,other))
    removed=sorted(old-new)
    require(removed and not new-old and all(row[0]=='IMPROVEMENT_'+test.upper() for row in removed),
            'Check isolated edge change')
    write_json(pair/'removed-edges.json',removed)
    print(test,'removed',removed,flush=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('source',type=Path)
    parser.add_argument('tests',nargs='+',choices=CASES)
    args=parser.parse_args()
    for test in args.tests:
        run(args.root,args.source,test)
