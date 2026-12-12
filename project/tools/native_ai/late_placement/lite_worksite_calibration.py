"""One physical Workshop foundation, two matched pins and an ordinary city choice.

The broad diagnostic changed other cities before construction in Napata.
Allow only the observed original Bakers on this opening to respond. Keep
the alternative cities' ordinary policies intact. This is a controller
fixture. Its coordinates and selection never enter the shipped planner.
"""
import argparse
from pathlib import Path

import lite_first_work_direct as direct
from driver import require, write_json
from full_game_results import native_rows, segments
from rhai5_delivery import LUA, SQL


SEED = 101226097
SITE = 1932
DISTRICT_ID = 393221
START = 44


def isolate(payload, weight):
    # Use the same disabled publication and strategy paths on both sides.
    # Restrict the initial offer and its refresh. A replacement foundation
    # at these coordinates must pass its own test in a later experiment.
    lua = payload[LUA].decode('utf8')
    sql = payload[SQL].decode('utf8')
    guard = 'local function offer(city,pid,profile,d,ring,snapshot)'
    price = 'OccupiedCityChange, 1024'
    require(lua.count(guard) == sql.count(price) == 1, 'Check direct experiment template')
    require(weight in (256, 512), 'Use a reduced native yield weight')
    gate = guard + f"""
        -- Controller fixture only. Delay rival changes until the tested
        -- foundation actually enters the native district comparison.
        if pid~=1 or not d or d:GetID()~={DISTRICT_ID}
                or Map.GetPlot(d:GetX(),d:GetY()):GetIndex()~={SITE} then return end"""
    sql = sql.replace(price, f'OccupiedCityChange, {weight}').replace(
        'One point at weight 1024', f'One point at weight {weight}')
    return {**payload, LUA:lua.replace(guard, gate).encode('utf8'), SQL:sql.encode('utf8')}


def measurement(record):
    found = [r for r in record['foundations'] if r['plot']==SITE and r['player']==1 and r['start']==29]
    require(len(found)==1, 'Missing the original T29 foundation')
    site = found[0]
    offers = record['offers']
    require(offers and offers[0]['turn']==START and all(
        r['plot']==SITE and r['player']==1 and r['district_id']==DISTRICT_ID
        for r in offers), 'Expected only the original T44 Napata opportunity and its renewals')
    # A UI sample taken before each write includes the prior UI clock.
    # Multiple readings in one game turn only count once.
    seen = sorted({int(r[0]) for r in record['readback'] if int(r[3])==SITE
                   and int(r[4])==DISTRICT_ID and r[8]=='1'})
    return dict(preview_one=seen, bids=site['bids'], selected=site['selected'],
                first_production=site['first_production'], finished=site['finished'],
                released=site['released'])


def experiment(root, weight, play):
    labels = (f'napata{weight}Off', f'napata{weight}On')
    direct.pin_pair(root, labels, lambda base, on: isolate(direct.build(base, on), weight))
    if not play:
        return
    home = root/str(SEED)
    result = direct.run(root, SEED, labels, f'napata{weight}-comparison.json')
    summary = {k:measurement(result[k]) for k in labels}
    require(not summary[labels[0]]['preview_one'], 'Control received the private yield')
    # Compare complete decision rows, including renewals and cancellations,
    # before attributing a later selection to one specific bid.
    for source in ('AI_CityBuild.csv','City_BuildQueue.csv'):
        left, right = (list(native_rows(segments(home/f'lite-workshop-{k}-t75',76),source))
                       for k in labels)
        mismatch = next((i for i,(a,b) in enumerate(zip(left,right)) if a!=b), min(len(left),len(right)))
        summary[source] = dict(common_rows=mismatch, first_difference=[r[mismatch:mismatch+1] for r in (left,right)])
    write_json(home/f'napata{weight}-outcome.json', summary)
    for k in labels:
        print(k, summary[k], flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    parser.add_argument('--weight',type=int,choices=(256,512),default=256)
    parser.add_argument('--run',action='store_true')
    args = parser.parse_args()
    experiment(args.root, args.weight, args.run)
