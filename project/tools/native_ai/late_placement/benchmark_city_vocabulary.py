"""Compare stock Lua site choices and offline selector CPU time to a recorded Git revision."""
import argparse
from pathlib import Path
import subprocess
from time import process_time, sleep

from lupa.lua51 import LuaRuntime


def compare(revision, count):
    source = Path(__file__).with_name('city_vocabulary.lua').resolve()
    root = source.parents[4]
    previous = subprocess.check_output(
        ['git', 'show', revision + ':' + source.relative_to(root).as_posix()], cwd=root)
    vm = LuaRuntime()
    vm.execute("""
        pairPolicy={};landscape={};rank=function(s)return s.rank end
        GameInfo={Terrains=function()return function()end end}
    """)
    selectors = [vm.execute(s + '\nreturn findCue') for s in (previous.decode(), source.read_text())]
    profile = vm.eval('{district={Index=1}}')
    signature = vm.eval("""function(s)
        return table.concat({s.target or -1,s.rival or -1,s.gain or -1,s.margin or -1,s.rank or -1,
                s.quality or -1,tostring(s.floor),table.concat(s.rules or {},',')},'/')
    end""")
    city = vm.eval("""function(seed)
        math.randomseed(seed)
        local terrain={'TERRAIN_GRASS','TERRAIN_PLAINS','TERRAIN_PLAINS_HILLS','TERRAIN_DESERT','TERRAIN_COAST','TERRAIN_TUNDRA'}
        local feature={'FEATURE_FOREST','FEATURE_JUNGLE','FEATURE_FLOODPLAINS'}
        local improvements={'IMPROVEMENT_FARM','IMPROVEMENT_MINE','IMPROVEMENT_PASTURE','IMPROVEMENT_PLANTATION'}
        local owned,frontier=math.random(3,19),math.random(0,10)
        local sites={frontierAll={}}
        for i=1,owned+frontier do
            local unknown=i>owned and math.random(0,2) or 0
            local clues={}
            local function add(k) clues[k]=(clues[k] or 0)+1 end
            for j=1,6-unknown do
                add(terrain[math.random(#terrain)])
                if math.random()<0.30 then add(feature[math.random(#feature)]) end
                if math.random()<0.25 then add(improvements[math.random(#improvements)]) end
                if math.random()<0.15 then add('ANY_DISTRICT') end
            end
            if math.random()<0.30 then add('RIVER') end
            local g={index=i,known=unknown==0,unknown=unknown,neighbors=6,clues=clues}
            local supplied=math.random()<0.35
            if i<=owned then sites[i]={geometry=g,baseCount=supplied and 1 or 0,rank=math.random(1,8)}
            else table.insert(sites.frontierAll,{geometry=g,supplied=supplied}) end
        end
        return sites
    end""")
    elapsed = [0., 0.]
    for start in range(0, count, 10):
        batch = [city(61801+i) for i in range(start, min(count, start+10))]
        outcomes = [[], []]
        # Alternate order to avoid consistently warming caches for one arm.
        for arm in ((0, 1) if start % 20 == 0 else (1, 0)):
            begin = process_time()
            for sites in batch:
                selected, supplied = selectors[arm](sites, profile)
                outcomes[arm].append((signature(selected), supplied))
            elapsed[arm] += process_time()-begin
        if outcomes[0] != outcomes[1]:
            raise ValueError(f'Different site or clue in batch beginning at {61801+start}')
        sleep(.05)
    print(f'{count} matching layouts. Selector CPU seconds: {elapsed[0]:.3f} -> {elapsed[1]:.3f}.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('revision', help='Git revision containing the reference selector')
    parser.add_argument('--count', type=int, default=1000)
    args = parser.parse_args()
    compare(args.revision, args.count)
