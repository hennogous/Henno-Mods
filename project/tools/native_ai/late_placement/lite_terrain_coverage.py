"""Offline check of the Quarter terrain penalty against recorded city locations.

Feed every plot within three rings into the real Lua publisher, including
impossible sites under full visibility. Also simulate unexplored water margins
and check every possible land site in that case. These synthetic visibility
masks test equivalence. Actual exploration and timing require a live game.
"""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
from statistics import median

from lupa.lua51 import LuaRuntime


def solver(terrains, *, partial=False):
    source = Path(__file__).resolve().parents[4]/'Civ Supply Chains/Lua_UI/AI/CSC_AI_Lite.lua'
    script = source.read_text(encoding='utf-8-sig')
    if partial:
        from lite_compact_floor import visible_penalties
        from rhai5_delivery import LUA
        script = visible_penalties({LUA:script.encode()})[LUA].decode()
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.globals().terrains = lua.table_from(terrains)
    lua.globals().checkPartial = partial
    return lua.execute("""
        local workshop=0
        local pairPolicy={}
        local profile={district={DistrictType='Q',Coast=0}}
        local city={GetID=function()return 1 end,GetName=function()return 'study' end,
                    GetX=function()return 0 end,GetY=function()return 0 end}
        local types={}
        for i,k in ipairs(terrains) do types[k]={TerrainType=k} end
        local GameInfo={Terrains=setmetatable(types,{__call=function()
            local i=0
            return function()
                i=i+1
                if terrains[i] then return {TerrainType=terrains[i]} end
            end
        end})}
        local board
        local PlayersVisibility={[1]={IsRevealed=function(_,i)return not board[i].hidden end}}
        -- Use local indices as virtual coordinates. Python resolves real
        -- wrapping, ring membership and all six edges of outer-ring cells.
        local function plot(i)
            if not i or not board[i] then return end
            return {GetX=function()return i end,GetY=function()return 0 end,
                    IsWater=function()assert(not board[i].hidden);return board[i].water end,
                    GetTerrainType=function()assert(not board[i].hidden);return board[i].terrain end}
        end
        local Map={GetPlotXYWithRangeCheck=function(x,y,dx,dy,r)
            assert(r==4)
            return plot((dy+4)*9+dx+5)
        end,GetPlotDistance=function(_,_,i)return board[i].distance end,
            GetAdjacentPlot=function(i,y,dir)return plot(board[i].neighbors[dir+1]) end}
        local print=function()end
        local offer
        local function memoizedCue()return offer,1 end
    """ + script[script.index('local function floorTerrains('):script.index('local activeByPlot,')] + """
        return function(rings,nearby)
            board=nearby
            local snapshot={}
            local sites={frontierAll={},frontierWeak={}}
            for i,ring in ipairs(rings) do
                local list=i%2==0 and sites.frontierAll or sites
                list[#list+1]={geometry={known=true,count=ring}}
            end
            local price={F=-1,X=-4,U=5,D=-7}
            local function score(rules,ring)
                local result=0
                for _,rule in ipairs(rules) do
                    result=result+price[rule:sub(1,1)]*(ring[rule:sub(3)] or 0)
                end
                return result
            end
            local checks,n=0,0
            local function verify()
                local old=effectiveRules(offer)
                local new=effectiveRules(pairPolicy.choose(sites,city,1,profile,1,snapshot))
                for _,ring in ipairs(rings) do
                    assert(score(old,ring)==score(new,ring),'Changed a supplied site or rival')
                    checks=checks+1
                end
                return #new
            end
            offer={floor=true};n=verify()
            offer={floor=true,noBase=true};verify()
            for _,terrain in ipairs(terrains) do
                for _,sign in ipairs({'P_','N_'}) do
                    offer={floor=true,target=1,rules={sign..terrain}}
                    verify()
                end
            end
            if checkPartial and snapshot.visibleFloor then
                -- A signed offer must use exactly the old full set, even
                -- on an unseen frontier. Try the opposite order as well.
                offer={floor=true,target=1,rules={'P_'..terrains[1]}}
                assert(verify()==#terrains)
                snapshot={}
                assert(verify()==#terrains)
                offer={floor=true}
                assert(verify()==n)
            end
            return n,checks
        end
    """),lua


def coverage(arm, *, partial=False):
    with gzip.open(arm.parent/'opening-map.json.gz') as data:
        board=json.load(data)
    terrain=sorted(t['type'] for t in board['terrains'])
    check,lua=solver(terrain, partial=partial)
    plots={p['index']:p for p in board['plots']}
    centers,uses,city_types={},{},set()
    with (arm/'Lua.log').open(encoding='utf8',errors='replace') as lines:
        for line in lines:
            if 'CSC_QUARTER_WATCH_DISTRICT_INDEX\t' in line and 'districtType=DISTRICT_CITY_CENTER\t' in line:
                row=dict(x.split('=',1) for x in line.rstrip().split('\t')[1:])
                city_types.add(row['index'])
            if 'CSC_QUARTER_WATCH_OTHER_DISTRICT\t' in line:
                row=dict(x.split('=',1) for x in line.rstrip().split('\t')[1:])
                if row['district'] in city_types:
                    centers[row['player'],row['city']]=int(row['plot'])
            if 'CSC_FLOOR_REVIEW\t' in line:
                _,_,pid,cid,quarter,_,_,floor,_,_=line.rstrip().split('\t')
                if floor=='true':
                    uses[pid,cid,quarter]=centers[pid,cid]
    sizes={}
    verified=offshore_checks=offshore_cities=hidden=0
    partial_checks=partial_terms=partial_cities=0
    for center in sorted(set(uses.values())):
        sites={center}
        for _ in range(3):
            sites.update({i for j in sites for i in plots[j]['neighbors']})
        nearby=sites | {i for j in sites for i in plots[j]['neighbors']}
        sites.remove(center)
        rings=[dict(Counter(plots[i]['terrain'] for i in plots[s]['neighbors'])) for s in sorted(sites)]
        ids={p:i for i,p in enumerate(sorted(nearby),1)}
        grid=[dict(terrain=plots[i]['terrain'],water=plots[i]['water'],
                   distance=4 if i not in sites and i!=center else 3,
                   neighbors=[ids[j] for j in plots[i]['neighbors'] if j in ids])
              for i in ids]
        sizes[center],checks=check(lua.table_from(rings,recursive=True),lua.table_from(grid,recursive=True))
        verified+=checks
        if partial:
            # Hide the fourth ring. Check every possible footprint whose
            # six neighbors are known, including today's illegal sites.
            inner=[ring for ring,p in zip(rings,sorted(sites))
                   if all(j in sites or j==center for j in plots[p]['neighbors'])]
            test=[dict(row,hidden=row['distance']==4) for row in grid]
            size,checks=check(lua.table_from(inner,recursive=True),lua.table_from(test,recursive=True))
            partial_checks+=checks
            partial_terms+=size
            partial_cities+=1
        # Conceal every fourth-ring hex that can touch only water sites.
        # Do not use the hidden plots' own water flags in this test.
        offshore=[p for p in nearby-sites-{center}
                  if all(plots[j]['water'] for j in plots[p]['neighbors'] if j in sites)]
        if offshore:
            for p in offshore:
                grid[ids[p]-1]['hidden']=True
            land=[r for r,p in zip(rings,sorted(sites)) if not plots[p]['water']]
            size,checks=check(lua.table_from(land,recursive=True),lua.table_from(grid,recursive=True))
            assert size<=sizes[center], 'Unreachable fog forced the entire catalogue'
            offshore_cities+=1
            offshore_checks+=checks
            hidden+=len(offshore)
    counts=[sizes[c] for c in uses.values()]
    return dict(cities=len(sizes),city_quarter_pairs=len(counts),equivalent_scores=verified,
                partial_cities=partial_cities,partial_checks=partial_checks,partial_terms=partial_terms,
                full_terms=len(counts)*len(terrain),local_terms=sum(counts),
                median_local=median(counts) if counts else None,
                coastal_cities=offshore_cities,synthetic_hidden_cells=hidden,
                land_scores_checked_under_fog=offshore_checks)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--partial',action='store_true',help='Test pure penalties with fourth-ring fog')
    parser.add_argument('arms',type=Path,nargs='+')
    args=parser.parse_args()
    print(json.dumps({str(p):coverage(p, partial=args.partial) for p in args.arms},indent=2))
