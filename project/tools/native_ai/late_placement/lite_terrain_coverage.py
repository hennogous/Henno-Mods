"""Offline check of the Quarter terrain penalty against recorded city locations.

Feed every plot within three rings into the real Lua publisher, including
impossible sites. The union is an upper bound on the terrain catalogue needed
on this map with full visibility. It does not estimate native runtime cost.
"""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
from statistics import median

from lupa.lua51 import LuaRuntime


def solver(terrains):
    source = Path(__file__).resolve().parents[4]/'Civ Supply Chains/Lua_UI/AI/CSC_AI_Lite.lua'
    script = source.read_text(encoding='utf-8-sig')
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.globals().terrains = lua.table_from(terrains)
    return lua.execute("""
        local workshop=0
        local pairPolicy={}
        local profile={district={DistrictType='Q'}}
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
        local PlayersVisibility={[1]={IsRevealed=function()return true end}}
        local board
        -- Python walks the actual map edges. Give the Lua union every
        -- radius-four member once, independent of wrapping and latitude.
        local Map={GetPlotXYWithRangeCheck=function(x,y,dx,dy,r)
            assert(r==4)
            local terrain=board[(dy+4)*9+dx+5]
            if terrain then
                return {GetX=function()return dx end,GetY=function()return dy end,
                        GetTerrainType=function()return terrain end}
            end
        end}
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
            return n,checks
        end
    """),lua


def coverage(arm):
    with gzip.open(arm.parent/'opening-map.json.gz') as data:
        board=json.load(data)
    terrain=sorted(t['type'] for t in board['terrains'])
    check,lua=solver(terrain)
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
    verified=0
    for center in sorted(set(uses.values())):
        sites={center}
        for _ in range(3):
            sites.update({i for j in sites for i in plots[j]['neighbors']})
        nearby=sites | {i for j in sites for i in plots[j]['neighbors']}
        sites.remove(center)
        rings=[dict(Counter(plots[i]['terrain'] for i in plots[s]['neighbors'])) for s in sorted(sites)]
        sizes[center],checks=check(lua.table_from(rings,recursive=True),
                                  lua.table_from([plots[i]['terrain'] for i in sorted(nearby)]))
        verified+=checks
    counts=[sizes[c] for c in uses.values()]
    return dict(cities=len(sizes),city_quarter_pairs=len(counts),equivalent_scores=verified,
                full_terms=len(counts)*len(terrain),local_terms=sum(counts),
                median_local=median(counts) if counts else None)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arms',type=Path,nargs='+')
    print(json.dumps({str(p):coverage(p) for p in parser.parse_args().arms},indent=2))
