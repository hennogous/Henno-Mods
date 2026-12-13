"""Change one family of Lite offers at a time in the archived three-Quarter game.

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
    'power': (225, 238, 2067, 'XOCHICALCO', 2067, 'DISTRICT_COMMERCIAL_HUB'),
    'worker': (175, 194, 1172, 'MEROE', 1172, 'DISTRICT_COMMERCIAL_HUB'),
}
# Reuse the late control with four verified replacement jobs. Start at the
# smallest private yield, then test sensitivity without changing the map,
# payout, improvement edges or worker demand. No runtime policy uses this.
RESOURCE_TRIALS = {'deposit1': 1, 'deposit4': 4}
# Reuse the control from T150. The two Sheep and the Bananas are all
# threatened in that replay. These are isolated diagnostic edits. The
# candidate policy must derive eligibility from actual supply families.
BOOSTS = {'plantation': ('BAKERS','PLANTATION'), 'pasture': ('TAILORS','PASTURE')}
FILTERS = {
    'farm': "ImprovementType='IMPROVEMENT_FARM' AND YieldChangeId GLOB 'CSC_AI_RETAIN_*'",
    # Isolate low coverage. The loaded Farm family applies to four
    # resources for Bakers and only one for Tailors. Keep the two-Bakers
    # displacement value that saved the shared Meroë Farm from Broadway.
    'sparse': "ImprovementType='IMPROVEMENT_FARM' AND YieldChangeId='CSC_AI_RETAIN_TAILORS__IMPROVEMENT_FARM'",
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
    if test in RESOURCE_TRIALS:
        # Resource_YieldChanges prices the resource type everywhere. Even
        # a positive result here needs a separate check on unrelated tiles.
        return f"""
-- Diagnostic only. One price per harvestable resource across all suppliers.
INSERT INTO Resource_YieldChanges (ResourceType, YieldType, YieldChange)
SELECT DISTINCT s.ResourceType, 'YIELD_CSC_AI_PLACEMENT', {RESOURCE_TRIALS[test]}
FROM CSC_AI_LightSupply s JOIN Resource_Harvests h USING (ResourceType)
WHERE EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 0)
    AND NOT EXISTS (SELECT 1 FROM Resource_YieldChanges y WHERE y.ResourceType = s.ResourceType
                    AND y.YieldType = 'YIELD_CSC_AI_PLACEMENT')
ORDER BY s.ResourceType;
"""
    if test=='worker':
        # Test sensitivity in the existing demand window. A larger Units
        # preference affects the entire player. It cannot assign a Builder.
        return """
-- Diagnostic only. Change the magnitude, keeping the same Lua condition.
UPDATE AiFavoredItems SET Value=60
WHERE ListType='CSC_AI_WANT_UNIT_BUILDER' AND Item='UNIT_BUILDER' AND Value=10
    AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop=0);
"""
    if test=='power':
        # These are the non-supplier improvements in the fixed control's
        # four harvest orders. One negative clue (-6) tests whether the
        # Builder values an alternative plot for the same improvement.
        # Shared district adjacency can also reach empty land. Measure
        # displaced orders before considering this for the main policy.
        return """
-- Controller-only study. Keep the two existing supplier bonuses intact.
CREATE TEMP TABLE CSC_TestAlternatives AS
SELECT DISTINCT 'CSC_AI_TEST_REPLACE_' || s.QuarterKey || '__' || i.ImprovementType AS Rule,
       i.ImprovementType, 'DISTRICT_CSC_' || s.QuarterKey || '_QUARTER' AS Quarter
FROM CSC_AI_LightSupply s CROSS JOIN Improvements i
WHERE i.ImprovementType IN ('IMPROVEMENT_WIND_FARM','IMPROVEMENT_SOLAR_FARM','IMPROVEMENT_GOLF_COURSE')
    AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 0)
    AND NOT EXISTS (SELECT 1 FROM CSC_AI_LightSupply h WHERE h.QuarterKey=s.QuarterKey
                    AND h.ImprovementType=i.ImprovementType);
INSERT INTO Adjacency_YieldChanges
        (   ID,   Description,   YieldType,   YieldChange,   TilesRequired,   AdjacentDistrict   )
SELECT Rule,'LOC_CSC_AI_PLACEMENT_NAME','YIELD_CSC_AI_PLACEMENT',-6,1,Quarter
FROM CSC_TestAlternatives ORDER BY Rule;
INSERT INTO Improvement_Adjacencies (ImprovementType,YieldChangeId)
SELECT ImprovementType,Rule FROM CSC_TestAlternatives ORDER BY Rule;
DROP TABLE CSC_TestAlternatives;
"""
    if test in BOOSTS:
        industry,host=BOOSTS[test]
        # A proposed Farm can clear these resources. A Plantation or
        # Pasture needs the deposit, so test whether one extra private
        # point after the same civic changes which job wins instead.
        return f"""
-- Diagnostic only. Preserve all competitors and real yields.
UPDATE Adjacency_YieldChanges SET YieldChange = 3
WHERE ID = 'CSC_AI_RETAIN_{industry}__IMPROVEMENT_{host}' AND YieldChange = 2
    AND YieldType = 'YIELD_CSC_AI_PLACEMENT'
    AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 0);
"""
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
    prefix='penalize-' if test=='power' else 'stronger-' if test in BOOSTS or test=='worker' else 'without'
    label = root/f'release-{test}' if test in RESOURCE_TRIALS else root/f'release-{prefix}{test}'
    hashes = {k:sha256(data).hexdigest() for k,data in payload.items()}
    with TemporaryDirectory() as temp:
        for name,data in payload.items():
            dest=Path(temp)/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(data)
        frozen_payload(label,manifest,hashes,measured_files=Path(temp))
    return label


def run(root, source, test):
    fixture='farm' if test in BOOSTS or test=='sparse' else 'power' if test in RESOURCE_TRIALS else test
    start,end,job,city,tile,district=CASES[fixture]
    base=root/'release-control'
    other=pin(root,test)
    require(load(source/'protocol.json')['lite_release']==load(base/'identity.json')['files'],
            'Use the exact original Lite control')
    extra={'power':((4,1719),(5,692),(5,757)), 'worker':((1,1100),)}.get(fixture,())
    player=1 if test=='worker' else 3
    compare(source,root/'qualification.json',base,other,start,end,player,'LOC_CITY_NAME_'+city,
            tile,district,'YIELD_GOLD',standalone_job=job,other_jobs=extra)
    pair=source/f'job-{job}-{start}-{end}'
    old,new=(set(map(tuple,load(pair/p.name/'job-edges.json'))) for p in (base,other))
    removed=sorted(old-new)
    if test in RESOURCE_TRIALS:
        resources=load(pair/other.name/'deposit-prices.json')
        require(old==new and len(resources)==8 and all(value==RESOURCE_TRIALS[test] for _,value in resources),
                'Expected the eight harvestable inputs of the pinned three-Quarter fixture only')
        return
    if test=='sparse':
        require(not new-old and len(removed)==1 and removed[0][1]=='CSC_AI_RETAIN_TAILORS__IMPROVEMENT_FARM',
                'Expected to withdraw only the Tailors civic Farm bonus')
        write_json(pair/'sparse-removed.json',removed)
        return
    if test=='worker':
        weights=[load(pair/p.name/'builder-preference.json') for p in (base,other)]
        require(old==new and weights==[[[10]],[[60]]], 'Verify the isolated Builder list change')
        return
    if test=='power':
        require(not removed and len(new-old)==9 and all(
            row[1].startswith('CSC_AI_TEST_REPLACE_') and row[4]==-6 for row in new-old),
            'Check the competing improvement rules in the three-Quarter fixture')
        write_json(pair/'power-rules.json',sorted(new-old))
        return
    if test in BOOSTS:
        industry,host=BOOSTS[test]
        require(len(removed)==1 and removed[0][1]==f'CSC_AI_RETAIN_{industry}__IMPROVEMENT_{host}'
                and removed[0][4]==2 and new-old=={(*removed[0][:4],3,removed[0][5])},
                'Expected one civic-gated private point on the matching host')
        write_json(pair/(test+'-changed.json'),dict(before=removed,after=sorted(new-old)))
        print(test,'raised',removed,flush=True)
        return
    require(removed and not new-old and all(row[0]=='IMPROVEMENT_'+test.upper() for row in removed),
            'Check isolated edge change')
    write_json(pair/'removed-edges.json',removed)
    print(test,'removed',removed,flush=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('source',type=Path)
    parser.add_argument('tests',nargs='+',choices=(*CASES,*BOOSTS,*RESOURCE_TRIALS,'sparse'))
    args=parser.parse_args()
    for test in args.tests:
        run(args.root,args.source,test)
