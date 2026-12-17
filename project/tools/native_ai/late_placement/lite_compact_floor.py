"""Screen a cheaper citywide penalty against the benchmark's opening maps.

Use only observed city/industry pairs where the no-Base gate fired.
The map gives a full-visibility planning bound. A frozen replay still
needs to measure fog, lifetime bindings, nominations and actual spending.
"""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path


def producer_floor_trial(payload, player, city, enabled):
    """Matched diagnostic only. Replace the pure no-Base floor in one city.

    Both arms retire the terrain rules under exactly the same conditions.
    Remove up to two ordinary building boosts' worth of value from each
    Stage 2 alternative in the treatment. Native aggregation admits only
    positive building forecasts. Test how much of the district bid can
    actually disappear before considering the cheaper representation.
    """
    from driver import require
    from rhai5_delivery import LUA, SQL
    require(type(enabled) is bool and all(type(i) is int and i>=0 for i in (player,city)),
            'Invalid diagnostic scope')
    start='function pairPolicy.update(city,center,player,profile,cue,turn,ownerKey)'
    code=payload[LUA].decode()
    require(code.count(start)==1,'Unknown Quarter publisher')
    # Keep both gates. Any completed or damaged building has its own
    # unqualified HasBuilding check so repairs never inherit the price.
    rules=b"""
CREATE TEMP TABLE CSC_TestProducerPrice AS
SELECT DISTINCT DistrictType, BuildingType, 'CSC_TEST_ABSENT_' || BuildingType AS Rule
FROM CSC_AI_LightInvestments WHERE Stage=2 AND Role='producer'
    AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop=0);
INSERT INTO Requirements (RequirementId, RequirementType, Inverse)
SELECT Rule,'REQUIREMENT_PLOT_PROPERTY_MATCHES',0 FROM CSC_TestProducerPrice
UNION ALL SELECT Rule||'_LAND','REQUIREMENT_CITY_HAS_DISTRICT',1 FROM CSC_TestProducerPrice
UNION ALL SELECT Rule||'_BUILD','REQUIREMENT_CITY_HAS_BUILDING',1 FROM CSC_TestProducerPrice;
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT Rule,'PropertyName','CSC_TEST_ABSENT_'||DistrictType FROM CSC_TestProducerPrice
UNION ALL SELECT Rule,'PropertyMinimum','1' FROM CSC_TestProducerPrice
UNION ALL SELECT Rule||'_LAND','DistrictType',DistrictType FROM CSC_TestProducerPrice
UNION ALL SELECT Rule||'_BUILD','BuildingType',BuildingType FROM CSC_TestProducerPrice;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT Rule,'REQUIREMENTSET_TEST_ALL' FROM CSC_TestProducerPrice;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT Rule,Rule FROM CSC_TestProducerPrice
UNION ALL SELECT Rule,Rule||'_LAND' FROM CSC_TestProducerPrice
UNION ALL SELECT Rule,Rule||'_BUILD' FROM CSC_TestProducerPrice
UNION ALL SELECT Rule,'CSC_AI_READY_COMPUTER' FROM CSC_TestProducerPrice;
INSERT INTO Modifiers (ModifierId, ModifierType, OwnerRequirementSetId)
SELECT Rule,'MODIFIER_BUILDING_YIELD_CHANGE',Rule FROM CSC_TestProducerPrice;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT Rule,'BuildingType',BuildingType FROM CSC_TestProducerPrice
UNION ALL SELECT Rule,'YieldType','YIELD_CSC_AI_PLACEMENT' FROM CSC_TestProducerPrice
UNION ALL SELECT Rule,'Amount','-96' FROM CSC_TestProducerPrice;
DROP TABLE CSC_TestProducerPrice;
"""
    diagnostic=f"""
    if workshop==0 and player=={player} and city:GetID()=={city} then
        local kind=profile.district.DistrictType
        local flag='CSC_TEST_ABSENT_'..kind
        if cue and cue.floor and cue.noBase and not cue.target and not cue.rules then
            -- Replay only. Keep the installation identical between arms.
            -- Flip just the city-center property, never the chosen plot.
            if not city:GetProperty(flag) then
                local ids={{}}
                for row in GameInfo.CSC_AI_LightInvestments() do
                    if row.Stage==2 and row.Role=='producer' and row.DistrictType==kind then
                        ids[#ids+1]='CSC_TEST_ABSENT_'..row.BuildingType
                    end
                end
                table.sort(ids)
                for _,id in ipairs(ids) do city:AttachModifierByID(id) end
                city:SetProperty(flag,1)
            end
            center:SetProperty(flag,{int(enabled)})
            print('CSC_TEST_ABSENT_PRICE',turn,player,city:GetID(),kind,{int(enabled)})
            cue=nil
        elseif center:GetProperty(flag)==1 then
            center:SetProperty(flag,0)
        end
    end
"""
    return {**payload,LUA:code.replace(start,start+diagnostic).encode(),SQL:payload[SQL]+rules}


def price_trial(payload, player, city, amount):
    """Measure a city's next nomination against a stronger private deduction.

    The T154 Madrid bid fell from 2,526 to 2,187 on compact1. At that
    sensitivity a further 39 private points might change the winner.
    Test -12 per neighbor. Keep the existing rules available for withdrawal
    on reload. Repricing the old ID can leave the saved amount intact.
    """
    from driver import require
    from rhai5_delivery import LUA, SQL
    require(((player,city)==(None,None) or all(type(x) is int and x >= 0 for x in (player, city))) and
            type(amount) is int and amount in (8, 10, 12), 'Unknown test band')
    code = payload[LUA].decode().replace('\r\n', '\n')
    sql = payload[SQL].decode().replace('\r\n', '\n')
    sign = "UNION ALL SELECT 'X', -4 FROM CSC_AI_LiteProfile WHERE Workshop = 0"
    gate = 'if workshop==0 and cue.floor and not cue.target and not sites.futureBase'
    price = "cue.noBase and 'X_' or 'F_'"
    require(sql.count(sign)==code.count(gate)==code.count(price)==code.count('cue={floor=true,noBase=true}')==1,
            'Check original strong floor and terrain catalogue')
    sql = sql.replace(sign,sign+f"\n    UNION ALL SELECT 'Z', -{amount} FROM CSC_AI_LiteProfile WHERE Workshop = 0")
    # Apply the same decision to every missing industry. No plot enters
    # the test. The complete frontier and available supply checks still run.
    # Both parameters absent selects all standalone AI cities for a T1 run.
    # Keep a separate trace for a visible Base behind a rejected layout;
    # never merge those starts into the no-deposit cohort.
    scope='' if player is None else f' and player=={player} and city:GetID()=={city}'
    code = code.replace(gate,f"""local priceTrial=workshop==0{scope}
    local rejected=priceTrial and not sites.incomplete and good==0
    if workshop==0 and (cue.floor or rejected) and not cue.target and not sites.futureBase""")
    code = code.replace('cue={floor=true,noBase=true}',"""cue={floor=true,noBase=true,trialPrice=priceTrial}
            if priceTrial then print('CSC_TRIAL_LAYOUT_PRICE',turn,player,city:GetID(),profile.district.DistrictType) end""")
    code = code.replace(price,"cue.trialPrice and 'Z_' or "+price)
    if player is None:
        code=code.replace('local rejected=priceTrial and not sites.incomplete and good==0',
                          'local rejected=priceTrial and not sites.incomplete and not cue.floor and good==0')
        old="print('CSC_LITE_NO_BASE',turn,player,city:GetID(),profile.district.DistrictType)"
        require(code.count(old)==1, 'Check survey classification')
        code=code.replace(old,old.replace("'CSC_LITE_NO_BASE'","rejected and 'CSC_TRIAL_NO_LAYOUT' or 'CSC_LITE_NO_BASE'"))
    return {**payload,LUA:code.encode(),SQL:sql.encode()}


def visible_penalties(payload):
    """Isolate the cost of the fog fallback on the original release.

    A pure deduction cannot accidentally award an unseen tile a positive
    bonus. Retain the original X/F amounts and signed fallback so observed
    choices and rule counts can be compared separately from compact1.
    """
    from driver import require
    from rhai5_delivery import LUA
    code = payload[LUA].decode().replace('\r\n', '\n')
    start = code.index('local function floorTerrains(')
    end = code.index('local allTerrains={}', start)
    section = code[start:end]

    def replace(old, new):
        nonlocal section
        require(section.count(old)==1, 'Unknown terrain selection near '+old)
        section = section.replace(old, new)

    replace('local offshore=0', 'local offshore,partial=0,false')
    replace('''offshore=offshore+1
                else return end''', '''offshore=offshore+1
                else
                    -- Keep scanning revealed plots. Never read hidden
                    -- terrain, even when another industry needs all rules.
                    partial=true
                end''')
    replace('if next(present) then snapshot.floorTerrains=present end',
            '''if partial then
        -- The normal return stays false for signed offers in this scan.
        -- Keep a separate set so the review order cannot leak it to them.
        if next(present) then snapshot.visibleFloor=present end
    elseif next(present) then snapshot.floorTerrains=present end''')
    key='local present=floorTerrains(city,player,snapshot)'
    replace(key, key+'''
        -- Trial only. Owned rings must already be known. No signed term
        -- can lose its counterweight. A new frontier can temporarily have
        -- a weaker deduction until the ownership or periodic review.
        if not present and not cue.target and not cue.rules and snapshot and snapshot.visibleFloor then
            present=snapshot.visibleFloor
            if traceLite then print('CSC_TRIAL_VISIBLE_FLOOR',turn,player,city:GetID(),district) end
        end''')
    return {**payload, LUA: (code[:start]+section+code[end:]).encode()}


def variant(payload, *, seat=None, rejected=False):
    """Generate a frozen test pin. Keep the original Madrid test reproducible."""
    from driver import require
    from rhai5_delivery import LUA
    data=dict(payload)
    lua=data[LUA].decode().replace('\r\n','\n')
    code=Path(__file__).with_suffix('.lua').read_text(encoding='utf-8')
    def replace(fragment,updated):
        nonlocal lua
        require(lua.count(fragment)==1,'Unknown floor publisher near '+fragment)
        lua=lua.replace(fragment,updated)
    choose='function pairPolicy.choose(sites,city,player,profile,turn,snapshot)'
    replace(choose,code+'\n'+choose)
    if rejected:
        require(seat is None, 'The all-industry trial covers every eligible city')
        # A stronger floor on Bakers in Madrid just moved the same request
        # to an unpriced Tailors. The normal search distinguishes eligible
        # targets from ones that would take another supplier or leave a
        # second industry with one input and no customer footprint.
        gate='if workshop==0 and cue.floor and not cue.target and not sites.futureBase and #sites>0 and sites.frontierAll'
        replace(gate, """-- Diagnostic only. Do not penalize failed encodings of good layouts.
    -- Require the same clear survey and absence of future supply as for
    -- the strong no-Base penalty. A frontier purchase can still exempt it.
    local rejected=not sites.incomplete and not cue.floor and not cue.target and good==0
    if workshop==0 and (cue.floor or rejected) and not cue.target and not sites.futureBase and #sites>0 and sites.frontierAll""")
        replace("print('CSC_LITE_NO_BASE',turn,player,city:GetID(),profile.district.DistrictType)",
                "print(rejected and 'CSC_TRIAL_NO_LAYOUT' or 'CSC_LITE_NO_BASE',turn,player,city:GetID(),profile.district.DistrictType)")
    replace('snapshot.floorTerrains=false','snapshot.floorTerrains=false\n    snapshot.floorSignature={}')
    replace('present[terrain.TerrainType]=true','''present[terrain.TerrainType]=true
                    table.insert(snapshot.floorSignature,terrain.TerrainType)''')
    replace('offshore=offshore+1', '''offshore=offshore+1
                    table.insert(snapshot.floorSignature,'?')''')
    replace('local current={terrains=present}', '''local current={terrains=present}
            if cue.noBase then
                local reduced=compactTerrainTypes(city,player,snapshot,present)
                if reduced then
                    current.terrains=reduced
                    current.reduced=true
                    if traceLite then print('CSC_TRIAL_COMPACT',turn,player,city:GetID(),district) end
                end
            end''')
    replace("cue.noBase and 'X_' or 'F_'","cue.reduced and 'N_' or cue.noBase and 'X_' or 'F_'")
    if seat is not None:
        # A matched short trial narrows the intervention to one city's
        # decision. The solver receives no desired plot, weight or outcome.
        player,city=seat
        require(all(type(i) is int and i>=0 for i in seat),'Invalid diagnostic city')
        replace('if cue.noBase then\n                local reduced=',
                f'if cue.noBase and player=={player} and city:GetID()=={city} then\n                local reduced=')
    data[LUA]=lua.encode()
    return data


def solver():
    from lupa.lua51 import LuaRuntime
    script=Path(__file__).with_suffix('.lua').read_text(encoding='utf-8')
    vm=LuaRuntime()
    choose=vm.execute(script+'\nreturn compactFloor')
    def select(rings):
        chosen=choose(vm.table_from(rings,recursive=True))
        return set(chosen) if chosen else set()
    return select


def screen(arm):
    with gzip.open(arm.parent/'opening-map.json.gz') as stream:
        plots={p['index']:p for p in json.load(stream)['plots']}
    centers={}
    center_types=set()
    uses=set()
    with (arm/'Lua.log').open(encoding='utf-8-sig',errors='replace') as lines:
        for line in lines:
            if 'CSC_QUARTER_WATCH_DISTRICT_INDEX\t' in line and 'districtType=DISTRICT_CITY_CENTER\t' in line:
                row=dict(x.split('=',1) for x in line.rstrip().split('\t')[1:])
                center_types.add(row['index'])
            if 'CSC_QUARTER_WATCH_OTHER_DISTRICT\t' in line:
                row=dict(x.split('=',1) for x in line.rstrip().split('\t')[1:])
                if row['district'] in center_types:
                    centers[row['player'],row['city']]=int(row['plot'])
            if 'CSC_LITE_NO_BASE\t' in line:
                _,_,p,c,q=line.rstrip().split('\t')
                uses.add((p,c,q))
    select=solver()
    totals=Counter(pairs=len(uses))
    prices=Counter()
    for p,c,q in sorted(uses):
        center=centers.get((p,c))
        if center is None:
            totals['missing_center']+=1
            continue
        sites={center}
        for _ in range(3):
            sites.update({i for j in sites for i in plots[j]['neighbors']})
        nearby=sites | {i for j in sites for i in plots[j]['neighbors']}
        original={plots[i]['terrain'] for i in nearby}
        rings=[Counter(plots[i]['terrain'] for i in plots[j]['neighbors'])
               for j in sorted(sites-{center}) if not plots[j]['water']]
        selected=select(rings)
        assert selected and selected==select(list(reversed(rings))) and selected<=original
        use_new=len(selected)<len(original)
        totals.update(dict(ordinary=len(original),compact=len(selected),reduced=int(use_new)))
        for ring in rings:
            before=4*sum(ring.values())
            after=6*sum(ring[k] for k in selected) if use_new else before
            assert before<=after<=36
            prices[-after]+=1
    return dict(totals=totals,private_points=prices)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('arms',type=Path,nargs='+')
    for folder in parser.parse_args().arms:
        print(folder.parent.name,json.dumps(screen(folder),sort_keys=True))
