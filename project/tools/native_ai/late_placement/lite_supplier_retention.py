"""Replay a Wonder decision over a shared Base. Controller experiment only.

The original T150 archive precedes a T153 Broadway submission and first
Production on T159 in Meroë. The supplier serves two Bakers. Preserve the
exact policy and input save while changing one SQL file, then check what
Civ loaded, which footprints remained legal, and which contracts took work.
"""
import argparse
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from driver import HERE, load, read, require, write_json
from full_game_results import native_rows, segments
from lite_release import frozen_payload
from rhai5_delivery import SQL


def pin(root):
    original=(root/'candidate.modinfo').read_bytes()
    base=root/'release-layoutfit1'
    require((base/'identity.json').is_file(), 'Use the T250 trial build as control')
    files=frozen_payload(base,original)
    files[SQL]+=b'\n'+(HERE/'lite_supplier_retention.sql').read_bytes()
    hashes={k:sha256(data).hexdigest() for k,data in files.items()}
    candidate=root/'release-retention2'
    with TemporaryDirectory() as temp:
        for key,data in files.items():
            path=Path(temp)/key
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)
        frozen_payload(candidate,original,hashes,measured_files=Path(temp))
    return base,candidate


def verify_edges(db,enabled):
    rows=db.execute("""SELECT i.ImprovementType,j.AdjacentDistrict,j.PrereqCivic,j.YieldChange
                         FROM Improvement_Adjacencies i JOIN Adjacency_YieldChanges j
                           ON i.YieldChangeId=j.ID
                        WHERE j.ID GLOB 'CSC_TEST_RETAIN_*'
                          AND j.YieldType='YIELD_CSC_AI_PLACEMENT' AND j.TilesRequired=1
                        ORDER BY i.ImprovementType,j.AdjacentDistrict""").fetchall()
    require(bool(rows)==enabled,'Wrong retention SQL loaded')
    if enabled:
        require(('IMPROVEMENT_FARM','DISTRICT_CSC_BAKERS_QUARTER','CIVIC_FEUDALISM',2) in rows,
                'Shared Wheat fixture has no civic-gated Farm edge')
    return rows


def decisions(out,case,start,end):
    plots=[]
    readings=[]
    for line in read(out/'Lua.log').splitlines():
        if 'CSC_RETAIN_TILE\t' in line:
            t,plot,d,y=line.split('CSC_RETAIN_TILE\t',1)[1].split()
            if start<=int(t)<=end:
                readings.append(dict(turn=int(t),plot=int(plot),district=int(d),private=float(y)))
        elif 'CSC_RETAIN_WONDER\t' in line:
            t,plot,last,y,resource,improvement=line.split('CSC_RETAIN_WONDER\t',1)[1].split()
            if start<=int(t)<=end:
                plots.append(dict(turn=int(t),plot=int(plot),last=last=='true',private=float(y),
                                  resource=int(resource),improvement=int(improvement)))
    require(readings and readings[0]['turn']==start,'Missing supplier reading')
    bids=[]
    work=[]
    # Native rows report the Wonder type, never infer its location from
    # an order. Observe occupation of the original farm independently.
    parts=list(segments(out,end))
    for row in native_rows(parts,'AI_CityBuild.csv'):
        if (len(row)>6 and row[1:3]==[str(case['player']),case['city']]
                and start<=int(row[0])<=end and case['wonder'] in row):
            bids.append(row)
    for row in native_rows(parts,'City_BuildQueue.csv'):
        if len(row)>4 and row[1]==case['city'] and row[3]==case['wonder'] and start<=int(row[0])<=end:
            work.append(row)
    return dict(supplier=readings,legal_sites=plots,contracts=bids,production=work)


def run(root):
    from lite_supplier_choice import compare
    control,trial=pin(root)
    source=root/'standalone-lite/101226097/lite-standalone-layoutfit1-t250'
    manifest=root.parent/'csc-service-proxies-20261128/qualification-package.json'
    compare(source,manifest,control,trial,150,166,1,'LOC_CITY_NAME_MEROE',2675,
            'DISTRICT_WONDER','YIELD_CULTURE',wonder='BUILDING_BROADWAY',audit_queue=True)
    pair=source/'retention-2675-150-166'
    results={p.name:load(pair/p.name/'result.json') for p in (control,trial)}
    opening=[r['inputs']['save'] for r in results.values()]
    require(opening[0]==opening[1],'Mismatched Wonder openings')
    write_json(pair/'comparison.json',results)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--run',action='store_true')
    args=parser.parse_args()
    if args.run:
        run(args.root)
    else:
        print(pin(args.root))
