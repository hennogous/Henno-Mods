"""Replay CSC stock, ordinary-database guidance and advanced planning on shared starts."""
import argparse
from contextlib import closing
import gzip
import hashlib
import json
from pathlib import Path
import re
import shutil
import sqlite3
import time
from types import SimpleNamespace
import xml.etree.ElementTree as ET

from ce_replay import DLL, verify_modules
from driver import (HERE, HeldProcess, NativeSession, launch, load, lua, make_probe_controller,
                    native_inventory, read, require, restore_preferences, sha, write_json)
from economy_factorial import read_opening, rhai5_stack_options, select_stack
from economy_guidance_timing import install_clocks, observed_turns
from full_game_controller.checkpoint import (SaveFileUnavailable, SavePermissionUnavailable,
                                            archive_autosave_window, save_inactive_boundary)
from full_game_controller.controller import ObserverEliminated
from full_game_controller.transport import MissingAcknowledgment, NativeLuaFailure
from full_game_observation import archive_censuses
from mature_guidance_replay import replace
from shortlist_pair import prepare


def stock_controls(database):
    """Read Firaxis's gameplay export after load, before the next game replaces it."""
    with closing(sqlite3.connect(database.resolve().as_uri()+'?mode=ro',uri=True)) as db:
        return dict(
            service_types=[r[0] for r in db.execute("SELECT BuildingType FROM Buildings WHERE BuildingType GLOB 'BUILDING_CSC_*_STAGE_?_SERVICE*' ORDER BY 1")],
            wonder_services=[r[0] for r in db.execute("SELECT ServiceType FROM CSC_QuarterWonderServices ORDER BY 1")],
            builder_priority=db.execute("""SELECT Favored,Value FROM AiFavoredItems
                WHERE ListType='UnitPriorityBoosts' AND Item='UNIT_BUILDER'""").fetchall(),
            recruiting_city=db.execute("""SELECT n.NodeId,t.DefaultData FROM BehaviorTreeNodes n
                LEFT JOIN TreeData t ON t.TreeName=n.TreeName AND t.NodeId=n.NodeId AND t.DefnId=2
                WHERE n.TreeName='Build City Improvement' AND n.NodeType='Build Unit'
                ORDER BY n.NodeId""").fetchall(),
            placements=db.execute("""SELECT d.DistrictType,a.AdjacentDistrict,a.AdjacentImprovement,
                a.YieldChange,a.TilesRequired,a.AdjacentResourceClass FROM District_Adjacencies d
                JOIN Adjacency_YieldChanges a ON a.ID=d.YieldChangeId
                WHERE a.YieldType='YIELD_CSC_AI_PLACEMENT' ORDER BY d.DistrictType,a.ID""").fetchall())


def record_opening_geography(controller, seed_folder):
    """One stock map read per seed, before the measured turns begin."""
    target=seed_folder/'opening-map.json.gz'
    if target.exists():
        return
    source=HERE.parents[1]/'map_survey/dump.lua'
    raw=controller.cmd(read(source),'CSC_AdjacencyGameplay','record-material-geography')
    match=re.search(r'CSCMAP_SURVEY=([^\r\n]+)',raw)
    require(match is not None,'Missing opening geography')
    data=json.loads(match[1])
    require(data['turn']==1 and len(data['plots'])==data['width']*data['height'],'Incomplete opening geography')
    # A shared seed has one immutable plot layout. Keep its neighbor table
    # compressed for offline coastal-material and site audits across all arms.
    temp=target.with_suffix('.tmp')
    temp.write_bytes(gzip.compress(match[1].encode('utf-8'),mtime=0))
    temp.replace(target)


def observe_endpoint_trade(c,out):
    """Keep actual channel counters and route endpoints separately from Service turns."""
    try:
        raw=c.cmd(read(HERE/'trade_endpoint.lua'),'PlotInfo','read-endpoint-trade')
    except (MissingAcknowledgment,NativeLuaFailure) as error:
        # The endpoint and Service record are already secured. Preserve the
        # failed read as missing trade evidence and close the game normally.
        raw='CSC_TRADE_CENSUS_UNAVAILABLE\t'+str(error)+'\n'+error.text
    (out/'trade-endpoint.txt').write_text(raw,encoding='utf8')


def observers(c,seats,*,context='CSC_AI_BakersGameplay'):
    # Historical pins shipped these readers with Full. In the Lite-only
    # package both control and treatment expose the adjacency context.
    # Supply diagnostic readers from the checkout only during a benchmark.
    # No CE bridge, publication or live policy is installed by the observer.
    helpers="""
if not CSC_Adjacency then include('CSC_AdjacencyCore') end
CSC_Adjacency.Initialize()
if not CSC_AI_QuarterSiteForecasts then include('CSC_AI_AdjacencyScan') end
if not CSC_AI_QuarterPlacement then include('CSC_AI_QuarterPlacement') end
local CSC_LIFECYCLE_ONLY=true
"""
    if context=='CSC_AdjacencyGameplay':
        helpers='local CSC_LIFECYCLE_ONLY=true\n'
        for name in ('AdjacencyScan','QuarterPlacement'):
            code=read(HERE.parents[3]/'Civ Supply Chains/Lua_UI/AI'/('CSC_AI_'+name+'.lua'))
            reply=c.cmd(code+"\nprint('CSC_OBSERVER_READER_READY')",context,'load-observer-'+name)
            require('CSC_OBSERVER_READER_READY' in reply,'Missing diagnostic reader '+name)
    watched='local CSC_OBSERVE_SUPPLIER_LOSS='+lua({i:True for i in seats})+'\n'
    raw=c.cmd(watched+helpers+read(HERE/'quarter_placement_watch.lua'),context,'observe-foundations')
    require('CSC_QUARTER_WATCH_INSTALLED' in raw,'Foundation observer failed')
    raw=c.cmd('local CSC_ENDPOINT_PLAYERS='+lua(list(seats))+'''
GameEvents.OnGameTurnStarted.Add(function()
    local CSC_ENDPOINT_EXPECTED_TURN=Game.GetCurrentGameTurn()
    if CSC_ENDPOINT_EXPECTED_TURN%25~=0 then return end
    print('CSC_FULL_RUN_CENSUS_BEGIN',CSC_ENDPOINT_EXPECTED_TURN)
'''+read(HERE/'full_game_census.lua')+"\nend)\nprint('CSC_NATIVE_CENSUS_READY')",context,'observe-quarter-census')
    require('CSC_NATIVE_CENSUS_READY' in raw,'Quarter census failed')
    service_watch=read(HERE/'later_stage_service_watch.lua')
    if context=='CSC_AdjacencyGameplay':
        # PlotInfo has no access to the retired Full import or Lite's
        # gameplay locals. Give both arms the same pure catalogue reader.
        lite=read(HERE.parents[3]/'Civ Supply Chains/Lua_UI/AI/CSC_AI_Lite.lua')
        reader=lite[lite.index('local CSC_AI_EconomyFacts={}'):
                    lite.index('-- Local building forecasts for both Lite profiles.')]
        old_import="include('CSC_AI_EconomyFacts')"
        require(service_watch.count(old_import)==1,'Review Service observer catalogue')
        service_watch=service_watch.replace(old_import,reader)
    raw=c.cmd('CSC_MILESTONE_INCLUDE_HANDOFFS=true\nCSC_MILESTONE_SERVICE_EVERY_TURN=true\nCSC_MILESTONE_SERVICE_PLAYERS='+
              lua({i:True for i in seats})+'\n'+service_watch,'PlotInfo','observe-service-effects')
    require('CSC_MILESTONE_SERVICE_INSTALLED' in raw,'Service observer failed')
    install_clocks(c,stock=True)


def relief_sql(weight):
    """Rebuild exactly the candidate loaded by the replay or its saved-game audit."""
    return (f"\nCREATE TEMP TABLE CSC_AI_ReliefWeight(Amount INTEGER); INSERT INTO CSC_AI_ReliefWeight VALUES ({int(weight)});\n".encode()
            +(HERE/'layout_relief_rules.sql').read_bytes())


def split_relief_sql():
    # Reuse the existing gated positive and negative rules. Each city selects
    # at most two. Equal signed weights let a rival's second terrain offset
    # its first exactly when the mixed-sign policy returns to ordinary scores.
    return (HERE/'paired_material_rules.sql').read_bytes()+b"""
UPDATE ModifierArguments SET Value=3
WHERE Name='Amount' AND ModifierId GLOB 'CSC_AI_PAIR_*__P_TERRAIN_*';
UPDATE ModifierArguments SET Value=-3
WHERE Name='Amount' AND ModifierId GLOB 'CSC_AI_PAIR_*__N_TERRAIN_*';
"""


def customer_standing_sql(weight):
    return (f"\nUPDATE Adjacency_YieldChanges SET YieldChange={int(weight)} "
            "WHERE ID GLOB 'CSC_AI_CUSTOMER_*';\n").encode()


def ready_buyer_sql(weight):
    # Only an existing city-local gate can receive this change. Preserve the
    # producer trial, including any type that serves in both roles.
    return f'''
UPDATE ModifierArguments SET Value = '{int(weight)}'
WHERE Name = 'Amount' AND ModifierId IN (
    SELECT 'CSC_AI_READY_' || buyer.BuildingType
    FROM CSC_AI_LightInvestments buyer
    WHERE buyer.Role = 'customer' AND buyer.Stage = 2 AND NOT EXISTS (
        SELECT 1 FROM CSC_AI_LightInvestments seller
        WHERE seller.BuildingType = buyer.BuildingType AND seller.Role = 'producer'
    )
);
'''.encode()


def ready_producer_sql(weight):
    # The existing city gate attaches only for a legal next producer with
    # working Base and an operating buyer. The Workshop comparison varies
    # this private yield independently of the global Buildings preference.
    return f'''
UPDATE ModifierArguments SET Value = '{int(weight)}'
WHERE Name = 'Amount' AND ModifierId IN (
    SELECT 'CSC_AI_READY_' || BuildingType
    FROM CSC_AI_LightInvestments WHERE Role = 'producer' AND Stage IN (2, 3)
);
'''.encode()


def vocabulary_source(cue_cache, neutral_quarter_cues=False):
    source = read(HERE/'city_vocabulary.lua')
    if neutral_quarter_cues:
        # RHAI5 adds the private adjacency to its own district-type ranking.
        # In this arm a single +6 clue restores the six-hex floor exactly at
        # the supplied target. Rival footprints may receive deductions, but
        # the search cannot raise the best Quarter bid above its normal site
        # value. Retain the ordinary fallback where we cannot certify a cue.
        neutral = {
            'if gain<6 or gain>18 then return end': 'if not floor or gain~=0 then return end',
            'ipairs({false,true})': 'ipairs({true})',
            'math.min(4,#candidates)': 'math.min(1,#candidates)',
            's.supplied and scores[target]-1 or 0': 'scores[target]-1',
        }
        for before, after in neutral.items():
            require(source.count(before) == 1, 'Neutral Quarter cue insertion point changed: '+before)
            source = source.replace(before, after)
    if not cue_cache:
        return source
    # Keep the qualified reference bytes intact for matched baselines.
    hook, call = 'function pairPolicy.choose(', 'cue,good=findCue(sites,profile)'
    require(source.count(hook)==1 and source.count(call)==1,'Vocabulary trial insertion points changed')
    memo = read(HERE/'city_vocabulary_cache.lua')
    return source.replace(hook,memo+'\n'+hook).replace(call,'cue,good=memoizedCue(sites,city,player,profile,turn)')


def rhai5_ready_cue_modules(prospective_buyers=False):
    # Carry the actual working-buyer read through the existing city snapshot.
    # This qualification adds no district scan and invalidates the search
    # cache when buyer operation changes independently of site rank.
    sites = city_sites_source(False)
    buyer = read(HERE/'ai_lite_operating_customer.lua')
    vocabulary = vocabulary_source(True, True)
    changes = {
        'local vocabularyMemo = {}': read(HERE/'ai_lite_rhai5_ready_site.lua')+'\nlocal vocabularyMemo = {}',
        'local function add(geometry, supplied, score)': 'local function add(geometry, supplied, score, operatingBuyer)',
        'supplied=supplied, rank=score': 'supplied=supplied, rank=score, operatingBuyer=operatingBuyer',
        'supplied and rank(site,quarterLandscape) or nil)':
            'supplied and rank(site,quarterLandscape) or nil, site.operatingBuyer)',
        'or a.rank ~= b.rank then': 'or a.rank ~= b.rank or a.operatingBuyer ~= b.operatingBuyer then',
    }
    require(sites.count('item.partnerValue=servicePolicy.partnerValue')==1
            and buyer.count('return prior+best')==1,
            'RHAI5 ready Quarter fact binding changed')
    for before, after in changes.items():
        require(vocabulary.count(before)==1, 'RHAI5 ready Quarter cache insertion point changed: '+before)
        vocabulary = vocabulary.replace(before,after,1)
    ready = 'return prior+best,best>0'
    site_fact = 'operatingBuyer'
    if prospective_buyers:
        # A completed buyer can arrive after RHAI5's last open slot. An
        # existing mapped host and a working Base can also justify the
        # same isolated +2 cue while the buyer building is still pending.
        ready = '''if best>0 then return prior+best,true end
    local allowedHosts=validHosts[quarter] or {}
    for _,material in ipairs(g.materials) do
        local allowed=allowedHosts[material.id]
        if profile.resources[material.id] and allowed
                and allowed[material.plot:GetImprovementType()] and not material.plot:IsImprovementPillaged() then
            return prior,true
        end
    end
    return prior,false'''
        site_fact = 'viableLayout'
        vocabulary = vocabulary.replace('operatingBuyer',site_fact).replace(
            'footprint with an operating mapped buyer.', 'footprint with a viable mapped exchange.')
    return (sites.replace('item.partnerValue=servicePolicy.partnerValue',
                          f'item.partnerValue,item.{site_fact}=servicePolicy.partnerValue',1),
            buyer.replace('return prior+best',ready,1), vocabulary)


def rhai5_material_cluster_modules(established_customer=False):
    # Keep the older controls reproducible. The cluster trial reuses the
    # same native rules and signed-clue search with two possible outcomes:
    # restore ordinary value or give a certified strong layout +6.
    sites = city_sites_source(False)
    hook = '            plots[#plots+1] = item'
    require(sites.count(hook)==1, 'Expected one Quarter site insertion point')
    sites = sites.replace(hook, '''            item.materialCluster=servicePolicy.rhai5MaterialCluster(item,profile,player,snapshot)
            -- Diagnostic only: retain one example and the number of qualified
            -- plots during the existing survey, including when no clue wins.
            if item.materialCluster then
                plots.layoutCount=(plots.layoutCount or 0)+1
                plots.firstLayout=plots.firstLayout or item.geometry.index
            end
'''+hook)
    vocabulary = vocabulary_source(True)
    changes = {
        'local function patternFor(rows,keys,target,positive,floor,hits,incumbent)':
            'local function patternFor(rows,keys,target,positive,floor,hits,incumbent,promote)',
        'if gain<6 or gain>18 then return end':
            'if not (not promote and gain==0 and floor or promote and gain==6 and wanted.materialCluster) then return end',
        '    local best\n    for _,t in ipairs(targets) do\n        if best and t.value<best.rank then break end':
            '''    -- District-type competition sees the net lift. First look for a safe
    -- +6 among qualified layouts, in their economic rank order. If none
    -- can be expressed, compare neutral placement cues for every Base site.
    -- The same prepared rows, including frontier rivals, score both bands.
    local offers = {}
    for _,t in ipairs(targets) do
        if rows[t.index].materialCluster then
            offers[#offers+1]={index=t.index,value=t.value,promote=true}
        end
    end
    for _,t in ipairs(targets) do offers[#offers+1]=t end
    local best
    for _,t in ipairs(offers) do
        if best and (t.promote~=best.promote or t.value<best.rank) then break end''',
        'hits,best and best.quality)': 'hits,best and best.quality,t.promote)',
        'rank=t.value,quality=quality}': 'rank=t.value,quality=quality,promote=t.promote}',
        'if not s.supplied then bad=math.max(bad,scores[i]) end':
            'if not s.materialCluster then bad=math.max(bad,scores[i]) end',
        's.supplied and scores[target]-1 or 0':
            'gain==0 and -1 or s.materialCluster and scores[target]-1 or 0',
        'local function row(g,supplied)': 'local function row(g,supplied,materialCluster)',
        'rows[#rows+1]={g=g,supplied=supplied}':
            'rows[#rows+1]={g=g,supplied=supplied,materialCluster=materialCluster}',
        'row(s.geometry,s.baseCount>0)': 'row(s.geometry,s.baseCount>0,s.materialCluster)',
        'local g=rows[t.index].g':
            'local g=rows[t.index].g\n        local cluster=t.promote',
        'if nextHits+remaining-1<=4 then': 'if nextHits+remaining-1<=(cluster and 2 or 1) then',
        'ipairs({false,true})': 'ipairs(cluster and {false,true} or {true})',
        'math.min(4,#candidates)': 'math.min(cluster and 2 or 1,#candidates)',
        'best.gain>=12': 'best.gain==6',
        "    print('CSC_FLOOR_REVIEW'": """    if sites.layoutCount then
        print('CSC_RHAI5_LAYOUT_REVIEW',turn,player,city:GetID(),district,sites.layoutCount,
              sites.firstLayout,cue.target or -1,cue.gain or 0)
    end
    print('CSC_FLOOR_REVIEW'""",
        'local function add(geometry, supplied, score)': 'local function add(geometry, supplied, score, materialCluster)',
        'supplied=supplied, rank=score': 'supplied=supplied, rank=score, materialCluster=materialCluster',
        'supplied and rank(site,quarterLandscape) or nil)':
            'supplied and rank(site,quarterLandscape) or nil, site.materialCluster)',
        'or a.rank ~= b.rank then': 'or a.rank ~= b.rank or a.materialCluster ~= b.materialCluster then',
        '''-- Enumerate smaller combinations first. Four positive contributions
        -- already yield +18 even with the six-hex floor. More positive terms
        -- exceed the bid band; the number of useful deductions remains open.''':
            '''-- Only strong owned sites may gain +6. A second positive clue
        -- can work with the floor if neither clue isolates the site alone.''',
        '''-- Prefer isolating the site, then reaching +12. Beyond
                        -- that use fewer flags and the smaller sufficient lift.''':
            '''-- Prefer a unique match, then the stronger qualified
                        -- lift and fewer native flags.''',
    }
    for before, after in changes.items():
        require(vocabulary.count(before)==1, 'Cluster cue insertion point changed: '+before)
        vocabulary = vocabulary.replace(before,after,1)
    survey = read(HERE/'ai_lite_rhai5_material_cluster.lua')
    if established_customer:
        survey += '\n'+read(HERE/'ai_lite_rhai5_established_customer.lua')
    return sites,vocabulary,survey


def city_sites_source(tile_facts_cache):
    source = read(HERE/'city_material_cue_sites.lua')
    if not tile_facts_cache:
        return source
    # Keep the qualified package bytes reproducible. Only the trial uses
    # memoized tile reads. The geometry's order and policy stay the same.
    hook = 'local function geometry(site, player, cache)'
    geometry = {
        'if near and not vision:IsRevealed(near:GetX(),near:GetY()) then':
            'local facts = near and revealedTileFacts(near,vision,cache)\n        if near and not facts then',
        'GameInfo.Terrains[near:GetTerrainType()].TerrainType': 'facts.terrain',
        'near:GetOwner(), near:GetDistrictType(), near:GetResourceType()': 'facts.owner, facts.district, facts.resource',
        'GameInfo.Features[near:GetFeatureType()]': 'GameInfo.Features[facts.featureType]',
        'GameInfo.Improvements[near:GetImprovementType()]': 'GameInfo.Improvements[facts.improvementType]',
        'and near:GetFeatureType() < 0': 'and facts.featureType < 0',
        hook: read(HERE/'city_geometry_cache.lua')+'\n'+hook,
    }
    for before, after in geometry.items():
        require(source.count(before)==1, f'Tile-read trial expression changed: {before}')
        source = source.replace(before,after)
    return source


def responsive_reviews_source(coalesce_growth_reviews, operating_supply_guard=False):
    source = read(HERE/'ai_lite_responsive_reviews.lua')
    if operating_supply_guard:
        events = (
            ("wakeCity(city,'mapped_building')",'Map.GetPlot(x,y)'),
            ("wakeCity(Cities.GetPlotPurchaseCity(q),'neighbor_building')",'q'),
            ("wakeCity(Cities.GetPlotPurchaseCity(q),removed~=nil and 'supplier_removed' or 'supplier_state')",'q'),
        )
        for event, plot in events:
            require(source.count(event)==1, 'Expected one relevant city review wake event')
            source = source.replace(event,event+f'\n            servicePolicy.wakeSupplierCities({plot},pid,wakeCity)')
    if not coalesce_growth_reviews:
        return source
    before = '''        if capacity and capacity.allowed and capacity.used and capacity.allowed>capacity.used then
            wakeCity(city,'population_with_open_slot')
        end
'''
    after = '''        if not capacity or not capacity.allowed or not capacity.used then return end
        -- Normal reviews and supplier/production events keep their cadence.
        -- Coalesce rapid growth at unchanged capacity into an ordinary review
        -- due four turns after the last actual scan. Repeated growth keeps
        -- that date. A new slot or a supplier/building event still wakes it.
        local key='CSC_AI_LITE_GROWTH_CAPACITY_'..pid
        local open=capacity.allowed>capacity.used
        local state=2*capacity.allowed+(open and 1 or 0)
        local prior=city:GetProperty(key)
        if prior~=state then city:SetProperty(key,state) end
        if not open then return end
        local turn=Game.GetCurrentGameTurn()
        local reviewed=city:GetProperty(lastReview)
        local dueKey=key..'_DEFERRED'
        if prior==state and reviewed then
            if reviewed==city:GetProperty(dueKey) and turn<reviewed+reviewInterval then return end
            if turn-reviewed<=3 then
                local due=reviewed+4-reviewInterval
                city:SetProperty(dueKey,due)
                city:SetProperty(lastReview,due)
                return
            end
        end
        wakeCity(city,'population_with_open_slot')
'''
    require(source.count(before)==1, 'Expected one native growth review eligibility check')
    return source.replace(before,after)


def supply_guard_source(customer_guard_threshold, working_base_guard=False, operating_supply_guard=False,
                        allow_weaker_guard_matches=False, rhai5_early_supply_guard=False):
    source = read(HERE/'ai_lite_supply_guard.lua')
    if not customer_guard_threshold:
        return source
    # Preserve the normal guard and its publisher. The trial carries the
    # already surveyed suppliers and legal plot identities to the fallback.
    before = 'targets[site.index]=site\n                        break'
    after = '''targets[site.index]=site
                        site.suppliers=site.suppliers or {}
                        site.suppliers[key]=profile.district.Index'''
    rows = 'rows[#rows+1]={geometry=site.geometry,threatened=targets[site.index]}'
    choose = 'local clue=ownedAlternative and guardClue(rows)'
    require(all(source.count(point)==1 for point in (before,rows,choose)),
            'Customer guard trial insertion points changed')
    source = source.replace(before,after).replace(rows,
        'rows[#rows+1]={geometry=site.geometry,threatened=targets[site.index],site=site,owned=group==1}')
    source = source.replace(choose,
        'local clue=ownedAlternative and (guardClue(rows) or servicePolicy.guardThreshold(city,pid,d,rows))')
    threshold = read(HERE/'ai_lite_customer_guard_threshold.lua')
    if rhai5_early_supply_guard:
        # RHAI5's foundation comparison can follow city growth in the same
        # turn. Reuse the normal review and guard slots for an isolated
        # deduction that is already in place when that comparison runs.
        changes = {
            'site.suppliers[key]=profile.district.Index': '''site.suppliers[key]=profile.district.Index
                        if baseOnly and ring.baseWorking==1 or specOnly and ring.specWorking==1 then
                            site.workingSupplierRisk=true
                        end''',
            'local atRisk=false': 'local atRisk,workingAtRisk=false,false',
            'atRisk=true;break end': '''atRisk=true
                        if site.workingSupplierRisk then workingAtRisk=true;break end
                    end''',
            'if atRisk and canCityProduce(ui,snapshot,pid,cid,d.Hash) then': '''local queueOpen=atRisk and canCityProduce(ui,snapshot,pid,cid,d.Hash)
            local canPlan=workingAtRisk and servicePolicy.rhai5CanPlanDistrict(city,pid,d)
            if queueOpen or canPlan then''',
            'local clue=ownedAlternative and (guardClue(rows) or servicePolicy.guardThreshold(city,pid,d,rows))':
                '''local clue=ownedAlternative and queueOpen and (guardClue(rows) or servicePolicy.guardThreshold(city,pid,d,rows))
                if not clue and canPlan and ownedAlternative then
                    clue=servicePolicy.rhai5SupplyGuard(city,pid,d,rows)
                    if clue then print('CSC_LITE_RHAI5_SUPPLY_GUARD',turn,pid,cid,d.DistrictType,clue,queueOpen) end
                end''',
        }
        for before, after in changes.items():
            require(source.count(before)==1, f'RHAI5 supplier guard insertion point changed: {before}')
            source = source.replace(before,after)
        return '\n'.join((source,threshold,read(HERE/'ai_lite_native_districts.lua'),
                          read(HERE/'ai_lite_rhai5_supply_guard.lua')))
    if operating_supply_guard:
        # Preserve the selected rule and spend one more slot only when a
        # separate footprint could sever a functioning Service. Native
        # district reservations may lead the UI's current queue eligibility.
        changes = {
            'if baseOnly or specOnly then': '''local operating = servicePolicy.operatingSupplierRisk(plot,q,profile,pid,ring,resource)
                    if operating then
                        site.operatingSupplierRisk=true
                        targets[site.index]=site
                    end
                    if baseOnly or specOnly then
                        site.ordinarySupplierRisk=true''',
            'if atRisk and canCityProduce(ui,snapshot,pid,cid,d.Hash) then': '''local eligible=atRisk and canCityProduce(ui,snapshot,pid,cid,d.Hash)
            if atRisk and (eligible or servicePolicy.canProtectOperatingSupplier(city,pid,d,targets)) then''',
            'threatened=targets[site.index],site=site,owned=group==1':
                'threatened=site.ordinarySupplierRisk,site=site,owned=group==1',
            'local clue=ownedAlternative and (guardClue(rows)':
                'local clue=eligible and ownedAlternative and (guardClue(rows)',
            'if clue then\n                    local rule=': '''local operating,supplier
                if ownedAlternative then
                    operating,supplier=servicePolicy.operatingGuardClue(city,pid,d,rows,clue)
                end
                if operating then
                    local rule='CSC_AI_GUARD_'..d.DistrictType..'__'..operating
                    wanted[#wanted+1]=rule
                    if center:GetProperty(rule)~=1 then
                        print('CSC_LITE_OPERATING_SUPPLY_GUARD',turn,pid,cid,d.DistrictType,supplier,operating)
                    end
                end
                if clue then
                    local rule=''',
        }
        for before, after in changes.items():
            require(source.count(before)==1, f'Operating Service guard insertion point changed: {before}')
            source = source.replace(before,after)
        operating = read(HERE/'ai_lite_operating_supply_guard.lua')
        if allow_weaker_guard_matches:
            # Keep the qualified guard byte-identical while it is under test.
            # Prefer an exact clue, then the clue with the fewest weaker matches.
            before = 'if unique and (not best or rule<best) then best,bestPlot=rule,geo.index end'
            after = '''local affected=unique and 0 or weakerGuardMatches(target,rows,clue,threshold,
                        ui,pid,city:GetID(),host.Index)
                    if affected and (not best or affected<fewest or (affected==fewest and rule<best)) then
                        best,bestPlot,fewest=rule,geo.index,affected
                    end'''
            require(operating.count(before)==1 and operating.count('local best,bestPlot\n')==1,
                    'Expected one operating supplier clue comparison')
            operating = operating.replace('local best,bestPlot\n','local best,bestPlot,fewest\n',1).replace(before,after,1)
            operating = read(HERE/'ai_lite_operating_guard_weaker_sites.lua')+'\n'+operating
        return '\n'.join((source,threshold,read(HERE/'ai_lite_native_districts.lua'),operating))
    if not working_base_guard:
        return source+'\n'+threshold
    # Keep the optional fallback out of the byte-pinned comparison arm.
    # The existing ring census proves the threatened tile is the only Base
    # and its improvement works. Check that the adjacent Quarter is actually
    # complete before reading stock alternatives for this stronger policy.
    supplier = 'site.suppliers[key]=profile.district.Index'
    candidate = 'servicePolicy.guardThreshold(city,pid,d,rows))'
    require(source.count(supplier)==1 and source.count(candidate)==1,
            'Working Base guard trial insertion points changed')
    source = source.replace(supplier,supplier+'''
                        if baseOnly and ring.baseWorking==1 then
                            local qCity=Cities.GetPlotPurchaseCity(q)
                            local built=qCity and qCity:GetOwner()==pid and qCity:GetDistricts():GetDistrict(profile.district.Index)
                            if built and built:IsComplete() and not built:IsPillaged()
                                    and built:GetX()==q:GetX() and built:GetY()==q:GetY() then
                                site.workingBaseSuppliers=site.workingBaseSuppliers or {}
                                site.workingBaseSuppliers[profile.district.Index]=true
                            end
                        end''').replace(candidate,
        'servicePolicy.guardThreshold(city,pid,d,rows) or servicePolicy.guardWorkingBase(city,pid,d,rows))')
    return source+'\n'+threshold+'\n'+read(HERE/'ai_lite_working_base_guard.lua')


def weighted_supplier_yield_sql(yield_type):
    # A signed one-unit descriptor has the verified spatial threshold.
    # Score that unit at the weight that saved Stavanger's working Rice.
    return f"""
INSERT INTO Types (Type, Kind)
VALUES ('{yield_type}', 'KIND_YIELD');

INSERT INTO Yields (YieldType, Name, IconString, OccupiedCityChange, DefaultValue)
SELECT '{yield_type}', Name, IconString, OccupiedCityChange, DefaultValue * 4
FROM Yields WHERE YieldType = 'YIELD_CSC_AI_PLACEMENT';

INSERT INTO AiFavoredItems (ListType, Item, Favored, Value)
SELECT ListType, '{yield_type}', Favored, Value
FROM AiFavoredItems WHERE ListType = 'DefaultYieldBias' AND Item = 'YIELD_CSC_AI_PLACEMENT';
""".encode()


def operating_supply_guard_sql():
    # Use the same signed threshold SQL for a Campus or Industrial Zone as
    # for a mapped customer. Generate only placeable districts, leaving
    # Wonder siting to its own native decision path.
    original = (HERE/'ai_lite_working_base_guard.sql').read_bytes()
    start = original.index(b'WITH Hosts(District) AS (')
    end = original.index(b'), Counts(TilesRequired)',start)
    create = original.index(b'CREATE TEMP TABLE')
    expanded = b'''-- One signed feature deduction for a working Service's supplier tile.
-- The city review confirms the exact footprint and an owned alternative.
'''+original[create:start]+b'''WITH Hosts(District) AS (
    SELECT DistrictType FROM Districts
    WHERE RequiresPlacement = 1 AND DistrictType NOT IN ('DISTRICT_CITY_CENTER', 'DISTRICT_WONDER')
'''+original[end:]
    # One-use natural wonders and higher thresholds add thousands of rows
    # across ordinary districts. Skip layouts that need those extra terms.
    expanded = expanded.replace(b'(VALUES (2), (3), (4), (5), (6))',b'(VALUES (2), (3), (4))')
    expanded = expanded.replace(b'FROM Hosts CROSS JOIN Features CROSS JOIN Counts;',
                               b'FROM Hosts CROSS JOIN Features CROSS JOIN Counts WHERE NaturalWonder = 0;')
    require(expanded.count(b'YIELD_CSC_AI_PLACEMENT')==1, 'Expected one operating supplier yield argument')
    yield_type = 'YIELD_CSC_AI_OPERATING_SUPPLIER'
    return weighted_supplier_yield_sql(yield_type)+expanded.replace(b'YIELD_CSC_AI_PLACEMENT',yield_type.encode())


def service_customer_source(seed,end,neighboring_quarters=False,weighted_dose=False,linked_group=False,
                            weighted_sites=False,clue_limit=None):
    # Keep causal replays at the recorded decisions. Turn-250 screens use
    # the same policy with ordinary reviews across the map.
    fixtures = {41226091: dict(player=5,city=262147,first=79,last=89),
                31226089: dict(player=5,city=65536,first=116,last=129)}
    if neighboring_quarters:
        fixtures[31226089] = dict(player=1,city=65536,first=96,last=103)
    fixture = lua(fixtures[seed]) if end<250 else 'nil'
    source = read(HERE/'ai_lite_service_customer_pattern.lua')
    if clue_limit is not None:
        # Preserve the recorded Lua for prior replays. The new fallback uses
        # the same signed effect definitions and skips over-limit solutions.
        # For an exact one-unit encoding with at most three terms, any
        # cancellation has at most two terms on either side of the sum.
        ceiling = 'if attempt==3 then return end'
        best = 'local positive,negative,count=nil,nil,7'
        triples = '    for i,one in ipairs(terms) do\n        for j=i+1,#terms do\n            local two=terms[j]\n            local pair=add(one.vector,two.vector)'
        end_triples = '\n    local rowIndex={}'
        require(all(source.count(point)==1 for point in (ceiling,best,triples,end_triples)),
                'Expected one customer clue budget and exact sum search')
        source = source.replace(ceiling,f'if attempt==3 or #terms>={clue_limit} then return end',1)
        source = source.replace(best,f'local positive,negative,count=nil,nil,{clue_limit+1}',1)
        start = source.index(triples)
        after_triples = source.index(end_triples,start)
        source = source[:start]+source[after_triples:]
        # A regular cue for a different district keeps its existing priority.
        # For the same district, try a more ready site only after it passes
        # the ordinary comparison. One search per review bounds the cost.
        plan = source.index('local function customerPatternPlan(')
        prefix,review=source[:plan],source[plan:]
        changes = {
            '    local best\n    for host in GameInfo.Districts() do':
                '    local incumbent=snapshot.singleCustomerSite\n    local best,searched\n    for host in GameInfo.Districts() do',
            '        if sites and next(sites) and not districts:HasDistrict(host.Index)':
                '        if not searched and (not incumbent or incumbent.host==host.DistrictType)\n'
                '                and sites and next(sites) and not districts:HasDistrict(host.Index)',
            '                if target.priority and (not best or target.priority>=best.rank) then':
                '                local incumbentRank=incumbent and sites[incumbent.plot] or 0\n'
                '                if not searched and target.priority and target.priority>=6 and target.priority>incumbentRank then',
            '                    if competitive then\n                        if serviceCustomerDose':
                '                    if competitive then\n                        searched=true\n                        if serviceCustomerDose',
            '                    if pattern and (not best or target.priority>best.rank or':
                "                    if serviceCustomerTrial then\n"
                "                        print('CSC_LITE_CAPPED_CUSTOMER_PROBE',Game.GetCurrentGameTurn(),pid,cid,\n"
                "                            host.DistrictType,target.geometry.index,incumbent and incumbent.plot or -1,\n"
                "                            tostring(competitive),pattern and #pattern.terms or 0)\n"
                "                    end\n"
                '                    if pattern and (not best or target.priority>best.rank or',
            'local best=eligible and not center:GetProperty(key) and customerPatternPlan(city,pid,snapshot,plans)':
                'local best=eligible and customerPatternPlan(city,pid,snapshot,plans)',
            '    if best then publishCustomerPattern(city,center,pid,best.host,best.pattern,best.target,turn)':
                '    if best then\n        clearCustomer(city,center)\n'
                '        publishCustomerPattern(city,center,pid,best.host,best.pattern,best.target,turn)',
        }
        for before,after in changes.items():
            require(review.count(before)==1, f'Expected one bounded customer search point: {before}')
            review=review.replace(before,after,1)
        source=prefix+review
    return ('local serviceCustomerTrial='+fixture+'\n'
            +'local serviceCustomerNeighboringQuarters='+lua(neighboring_quarters)+'\n'
            +'local serviceCustomerDose='+lua(weighted_dose)+'\n'
            +'local serviceCustomerLinkedGroup='+lua(linked_group)+'\n'
            +'local serviceCustomerWeighted='+lua(weighted_sites)+'\n'
            +source)


def service_customer_sql(weighted_dose=False,weighted_sites=False):
    overlay = b'\n'+(HERE/'ai_lite_service_customer_pattern.sql').read_bytes()
    if weighted_dose:
        overlay += b'\n'+(HERE/'dumbarton_customer_dose.sql').read_bytes()
    if weighted_sites:
        overlay += b'\n'+(HERE/'weighted_service_customer_sites.sql').read_bytes()
    return overlay


def service_investments_source(bounded_service_placement=False, trace_meroe=False, record_customer_hint=False):
    source = read(HERE/'service_investments.lua')
    if not bounded_service_placement:
        if record_customer_hint:
            marker='    if appliedClue then print('
            require(source.count(marker)==1, 'Expected one native customer hint receipt')
            # The signed fallback compares only this review's native hint.
            # It remains free to look at more ready sites of the same host.
            source=source.replace(marker,'''    if appliedClue then snapshot.singleCustomerSite={host=best.host,plot=best.plot} end
'''+marker,1)
        return source

    # The fallback calls the same cue search, strength and publication path
    # as a local Quarter. Preserve the byte-pinned review when it is off.
    available = 'if not reserved[plot] then sites[plot]=math.max(priority,sites[plot] or 0) end'
    require(source.count(available)==1, 'Expected one ordinary customer footprint insertion')
    source = source.replace(available, '''if not reserved[plot] and Map.GetPlotByIndex(plot):GetResourceType()<0 then
                                sites[plot]=math.max(priority,sites[plot] or 0)
                            end''')
    demand = 'if best and best.priority>=5 and servicePolicy.wantDistrict then'
    require(source.count(demand)==1, 'Expected one ordinary customer type request')
    source = source.replace(demand,'if best and best.priority>=5 and not neighborCue and servicePolicy.wantDistrict then')
    review = source.index('function servicePolicy.review(')
    select = source.index('    local best\n    local mapped,eligible=0,0\n',review)
    publish = source.index('    if mapped>0 then print(',select)
    search = source[select:publish].replace('    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency\n','')
    choose = ('local function chooseCustomerCue(city,pid,snapshot,desired,ui)\n'+search
              +'    return best,mapped,eligible\nend\n\n')
    fallback = '''    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    local best,mapped,eligible=chooseCustomerCue(city,pid,snapshot,desired,ui)
    local neighborCue=false
    if not best and ui and ui.CanProduceItem then
        local neighbors=servicePolicy.discoverNeighborCustomerSites(city,pid,snapshot,reserved,ui)
        if next(neighbors) then
            -- Neighbor discovery adds a city-local site preference. Keep
            -- the ordinary review's separate empire-level type demand.
            local standing=snapshot.standingCustomer
            local founded=snapshot.hasFoundedCustomerClue
            local extraMapped,extraEligible
            best,extraMapped,extraEligible=chooseCustomerCue(city,pid,snapshot,neighbors,ui)
            snapshot.standingCustomer=standing
            snapshot.hasFoundedCustomerClue=founded
            neighborCue=best~=nil
            mapped=mapped+extraMapped
            eligible=eligible+extraEligible
            if best then print('CSC_LITE_NEIGHBOR_CUSTOMER',turn,pid,city:GetID(),best.host,best.plot) end
        end
    end
    if snapshot.futureCustomerByQuarter or snapshot.workingCustomerByQuarter then
        for quarter,plot in pairs(plans) do
            local suggestions=snapshot.futureCustomerByQuarter and snapshot.futureCustomerByQuarter[quarter]
            local future=suggestions and suggestions[plot]
            if future then
                print('CSC_LITE_QUARTER_CUSTOMER_SPACE',turn,pid,city:GetID(),quarter,plot,future.host,future.plot)
            end
            local working=snapshot.workingCustomerByQuarter and snapshot.workingCustomerByQuarter[quarter]
            if working and working[plot] then
                print('CSC_LITE_QUARTER_WORKING_CUSTOMER',turn,pid,city:GetID(),quarter,plot,working[plot])
            end
        end
    end
'''
    if trace_meroe:
        # Record the live path's own-city winner and the exact cross-city
        # footprint before the Hub decision. A skipped gate stays empty.
        # The observer also reads the native adjacency and foundation.
        discovery = '    local neighborCue=false\n'
        fallback = fallback.replace(discovery, discovery+'''    local trace
    if pid==1 and city:GetID()==65536 and turn>=96 and turn<=108 then
        trace={host=GameInfo.Districts.DISTRICT_COMMERCIAL_HUB.Index,plot=2600,quarter=2675,
            ownHost=best and best.host,ownPlot=best and best.plot}
        snapshot.boundedCustomerTrace=trace
    end
''',1)
        result = '    if snapshot.futureCustomerByQuarter or snapshot.workingCustomerByQuarter then\n'
        fallback = fallback.replace(result, '''    if trace then
        print('CSC_MEROE_CUSTOMER_GATE',turn,trace.ownHost or '-',trace.ownPlot or -1,
            tostring(trace.hostAvailable),trace.neighborCity or -1,trace.base or -1,trace.spec or -1,
            tostring(trace.legalLink),tostring(trace.comparableLink),best and best.host or '-',
            best and best.plot or -1,best and best.clue or '-')
        snapshot.boundedCustomerTrace=nil
    end
'''+result,1)
    return source[:review]+choose+source[review:select]+fallback+source[publish:]


def bounded_service_placement_source(operating_supply_guard):
    placement = read(HERE/'ai_lite_bounded_service_placement.lua')
    if operating_supply_guard:
        return placement
    # Both adapters read the same district-family eligibility. The supply
    # adapter has already installed it when that option is enabled.
    return read(HERE/'ai_lite_native_districts.lua')+'\n'+placement


def operating_service_source(end, ready_only=False):
    # Ixtapaluca selected a different site after a neighboring city had a
    # working Temple. Keep the replay local until the plot checks resolve
    # whether the alternative can be placed and supplied.
    fixture = lua(dict(player=3,city=589831,first=125,last=134)) if end<250 else 'nil'
    source = read(HERE/'ai_lite_operating_service.lua')
    if ready_only:
        # Share the authored recipient catalogue with both sides of the
        # bounded planner. That planner consumes the exact supply gates and
        # only credits a working input when describing an operating buyer.
        source = source[:source.index('\nlocal function operatingServiceStages(')]
        match = 'entries[serviceType..\':\'..recipient]={building=buyer,stage=stage,expiry=navalExpiry}'
        require(source.count(match)==1, 'Expected one authored Service recipient entry')
        source = source.replace(match, '''local prefix='CLASS_CSC_'..service.quarter
            local tags=effect.owner.tags
            local known=true
            for tag in pairs(tags) do
                if tag~=prefix..'_BASE' and tag~=prefix..'_SPEC' then known=false;break end
            end
            if known and tags[prefix..'_BASE'] then
                entries[serviceType..':'..recipient]={building=buyer,stage=stage,expiry=navalExpiry,
                    base=tags[prefix..'_BASE'],spec=tags[prefix..'_SPEC'] or 0}
            end''')
        source += "\nprint('CSC_LITE_OPERATING_SERVICE_READY')\n"
    return 'local operatingServiceFixture='+fixture+'\n'+source


def paired_layout_source(redundant_base):
    source = read(HERE/'paired_material_layout.lua')
    if not redundant_base:
        return source
    score = '4*math.min(site.baseCount-1,1)'
    require(source.count(score)==1,'Second Base ranking expression changed')
    # The existing mapped-customer tier can turn a second deposit into
    # a real fallback. Keep the native adjacency bid and speculative
    # customer tiers unchanged while testing that local rank difference.
    return source.replace(score,'(site.customerRank==2 and 24 or 4)*math.min(site.baseCount-1,1)')


def append_scoped_trial(out, sql, gameplay, base_gameplay, trial, parameters=b''):
    """Append a fixture after the caller has checked the archived control hashes."""
    sql += b'\n'+(HERE/f'{trial}.sql').read_bytes()
    scope_end = b'\nend\n'+base_gameplay.decode('utf-8-sig').encode()
    require(gameplay.endswith(scope_end), 'Expected the trial gameplay module boundary')
    gameplay = gameplay[:-len(scope_end)]+b'\n'+parameters+(HERE/f'{trial}.lua').read_bytes()+scope_end
    (out/'vocabulary-connectors.sql').write_bytes(sql)
    (out/'local-gameplay.lua').write_bytes(gameplay)
    return sql, gameplay


def replay(root,seed,mode,end,label=None,ce_opening=False,deposit_cues=False,customer_buildings=False,supplier_jobs=False,
           city_cue_probe=False,local_material_cues=False,as_installed=False,no_base_city=False,probe_no_base=False,
           observe_no_base=False,paired_layout=False,river_cue=False,layout_floor=None,frontier=False,
           release_ambiguous_floor=False, record_layouts=False, split_relief=False, third_relief=False,
           vocabulary=False, probe_vocabulary=False, service_guidance=False, chain_opportunities=False, supply_guard=False,
           operating_customer=False,customer_standing=None,producer_value=None,selective_jobs=False,city_buildings=False,
           observe_flax_campus=False,responsive_reviews=False,campus_threshold=False,restore_profile=None,
           resume_save=None,surviving_observer=False,cue_cache=False,redundant_base=False,observe_chalco_hub=False,
           observe_valladolid_supplier=False,tile_facts_cache=False,chalco_supplier_threshold=False,
           coalesce_growth_reviews=False,customer_guard_threshold=False,ready_buyer_value=None,retain_base=False,
           lite_reference=None,observe_supplier_reservations=False,working_base_guard=False,
           service_customer_pattern=False,neighboring_service_quarters=False,dumbarton_customer_dose=False,
           operating_service_customer=False,linked_customer_sites=False,weighted_customer_sites=False,
           teotihuacan_reference=None,teotihuacan_material_guard=False,dumbarton_producer_reference=None,
           dumbarton_workshop_lead=1,dumbarton_workshop_value=4,operating_supply_guard=False,
           bounded_service_placement=False,allow_weaker_guard_matches=False,customer_clue_limit=None,rhai5=False,
           ready_producer_value=None, neutral_quarter_cues=False, rhai5_ready_quarter_cue=False,
           rhai5_early_supply_guard=False, rhai5_prospective_quarter_cue=False,
           rhai5_material_cluster_cue=False,rhai5_established_customer=False,rhai5_second_building=False,
           replay_checkpoints=(), replay_archived_lite=False, workshop_trial=None, lite_release=False,
           lite_release_pin=None, full_reference=None, stock_yield_clock=False):
    study=load(root/'study.json')
    if stock_yield_clock:
        require(mode=='stock' and label=='stock-empty-yields-t250' and end==250
                and not (rhai5 or ce_opening or as_installed or lite_release or full_reference),
                'Isolate the empty yield clock from controls and active profiles')
    require(not surviving_observer or resume_save is not None, 'Surviving observer requires a verified checkpoint')
    # This survey stops early but must replay the general policy and its
    # original opening. Never substitute the single-city diagnostic hooks.
    require(not teotihuacan_material_guard or teotihuacan_reference is not None,
            'The material guard requires the matched Industrial Zone survey')
    require(dumbarton_workshop_lead == 1 or dumbarton_producer_reference is not None,
            'The Workshop queue lead only applies to the matched timing trial')
    require(dumbarton_workshop_value == 4 or (dumbarton_workshop_value == 12
                and dumbarton_producer_reference is not None and dumbarton_workshop_lead in (2,4)),
            'The Workshop value trial needs the matched two-turn or committed-Temple timing')
    if teotihuacan_reference:
        require(seed==41226091 and mode=='native' and end==75 and weighted_customer_sites
                and not (observe_supplier_reservations or resume_save),
                'The Industrial Zone survey requires the full weighted policy on the original seed through turn 75')
    if dumbarton_producer_reference:
        short_commitment_trial = end==110 and dumbarton_workshop_lead==4 and dumbarton_workshop_value==12
        require(seed==41226091 and mode=='native' and (end==150 or short_commitment_trial) and dumbarton_customer_dose
                and observe_supplier_reservations and not resume_save and dumbarton_workshop_lead in (1,2,4),
                'The early Workshop trial needs the original Dumbarton cue through its production decision')
    # The archived Xochicalco control already covers the Hub reservation
    # through turn 180. Replay the reusable guard without the positive
    # placement additions and use the passive observer for both arms.
    guard_only_survey = (seed==41226091 and end==180 and operating_supply_guard
                         and observe_supplier_reservations and not any((bounded_service_placement,
                             operating_service_customer,service_customer_pattern,resume_save)))
    # Run the same full-game admissions through the recorded Meroë choice.
    # The diagnostic logs a single city's gates and does not change policy.
    meroe_placement_survey = (seed==31226089 and end==110 and bounded_service_placement
                              and operating_supply_guard and observe_supplier_reservations and not resume_save)
    meroe_clue_trial = (seed==31226089 and end==110 and customer_clue_limit is not None
                        and neighboring_service_quarters and observe_supplier_reservations and not resume_save)
    require(customer_clue_limit is None or (customer_clue_limit in (2,3) and service_customer_pattern
                                           and not dumbarton_customer_dose),
            'The customer clue limit applies to the reusable signed cue search')
    if operating_supply_guard:
        require(mode=='native' and (end==250 or guard_only_survey or meroe_placement_survey) and lite_reference
                and operating_customer and customer_guard_threshold
                and not (working_base_guard or as_installed or (weighted_customer_sites and customer_clue_limit is None)),
                'Compare operating supplier protection in a full game or the archived Hub survey')
    require(not allow_weaker_guard_matches or operating_supply_guard,
            'Allowing weaker matches requires the operating supplier guard')
    if bounded_service_placement:
        require((end==250 or meroe_placement_survey) and operating_service_customer and customer_guard_threshold
                and not (service_customer_pattern or working_base_guard or as_installed),
                'Compare the bounded Service placement with the qualified native review')
    # The short RHAI5 test still uses the general customer connector. Only
    # the observation window is shortened, with no city-scoped fixture.
    policy_end = 250 if teotihuacan_reference or meroe_placement_survey or neutral_quarter_cues else end
    require(not cue_cache or (vocabulary and responsive_reviews and not observe_flax_campus),
            'The cue cache trial requires the responsive vocabulary')
    require(not tile_facts_cache or (cue_cache and not any((observe_chalco_hub,observe_valladolid_supplier))),
            'The tile-read trial requires the cached vocabulary and its own replay')
    require(not coalesce_growth_reviews or (cue_cache and not any((observe_valladolid_supplier,tile_facts_cache))),
            'The growth trial requires the cached vocabulary')
    if coalesce_growth_reviews and (customer_guard_threshold or ready_buyer_value is not None):
        require(customer_guard_threshold and ready_buyer_value==12,
                'Test growth with the completed policy that pairs the guard with +12 buyer values')
    require(ready_buyer_value is None or (mode=='native' and city_buildings and producer_value==4 and cue_cache
                and not any((tile_facts_cache,observe_valladolid_supplier,redundant_base))),
            'The customer building value trial requires cached Lite with city building adjustments')
    from rhai5_workshop_profile import LOCAL_SELLER_TRIALS
    require(ready_producer_value is None or (ready_producer_value==LOCAL_SELLER_TRIALS.get(workshop_trial,12)
                and rhai5 and lite_reference is not None
                and city_buildings and ready_buyer_value==12),
            'The RHAI5 production test requires the pinned city-local Lite policy')
    require(not neutral_quarter_cues or (mode=='native' and rhai5 and vocabulary and lite_reference is not None),
            'Neutral Quarter cues require the pinned RHAI5 vocabulary policy')
    require(not rhai5_ready_quarter_cue or (neutral_quarter_cues and operating_customer and cue_cache
                and not tile_facts_cache), 'The ready Quarter cue requires the neutral RHAI5 policy and live buyer facts')
    require(not rhai5_prospective_quarter_cue or rhai5_ready_quarter_cue,
            'The prospective Quarter cue extends the verified RHAI5 ready-site cue')
    require(not rhai5_material_cluster_cue or (neutral_quarter_cues and cue_cache and frontier and service_guidance
                and rhai5_early_supply_guard and not (rhai5_ready_quarter_cue or tile_facts_cache)),
            'The RHAI5 cluster cue replaces the isolated cue and needs the full supplier survey')
    require(not rhai5_established_customer or rhai5_material_cluster_cue,
            'The established customer comparison extends the capped material cluster cue')
    require(not rhai5_second_building or ready_producer_value==12,
            'The second city building cue uses the matched RHAI5 +12 producer and buyer controls')
    require(not rhai5_early_supply_guard or (rhai5 and mode=='native' and lite_reference is not None
                and customer_guard_threshold and not (working_base_guard or operating_supply_guard)),
            'The RHAI5 supplier guard requires the pinned native customer policy')
    ready_site_sources = rhai5_ready_cue_modules(rhai5_prospective_quarter_cue) if rhai5_ready_quarter_cue else None
    cluster_sources = rhai5_material_cluster_modules(rhai5_established_customer) if rhai5_material_cluster_cue else None
    ready_site_sql = b'\n'+(HERE/'ai_lite_rhai5_ready_site.sql').read_bytes() if ready_site_sources else b''
    require(not retain_base or (customer_guard_threshold and ready_buyer_value==12 and not observe_chalco_hub),
            'The Base retention trial requires the combined native customer policy')
    require(not redundant_base or (vocabulary and responsive_reviews and not observe_flax_campus),
            'The redundant Base trial requires the responsive vocabulary')
    require(not observe_chalco_hub or (seed==281126037 and end in (185,200) and responsive_reviews
                and supply_guard and not any((cue_cache,redundant_base,observe_flax_campus))),
            'The Chalco survey requires the qualified 037 run through the contract window')
    require(not chalco_supplier_threshold or (observe_chalco_hub and mode=='native' and end==200),
            'The Chalco threshold requires the matched native survey through turn 200')
    require(not customer_guard_threshold or (mode=='native' and supply_guard and responsive_reviews
                and customer_standing in (0,1) and not any((chalco_supplier_threshold,tile_facts_cache,
                    redundant_base,observe_valladolid_supplier))),
            'The customer guard threshold requires its own matched native customer policy')
    require(not observe_valladolid_supplier or (seed==301126083 and end==165 and mode=='native'
                and cue_cache and supply_guard and not any((resume_save,redundant_base,observe_chalco_hub))),
            'The Valladolid survey requires the cached Lite opening through turn 165')
    if observe_supplier_reservations:
        require(((seed,end) in ((41226091,100),(41226091,180),(41226091,225),(41226091,250),(31226089,175),(31226089,250))
                 or dumbarton_producer_reference or meroe_placement_survey or meroe_clue_trial)
                and mode=='native' and lite_reference is not None,
                'The supplier reservation survey requires the pinned fresh benchmark and a recorded case window')
    require(not working_base_guard or (observe_supplier_reservations and customer_guard_threshold
                and ready_buyer_value==12 and not retain_base),
            'The working Base feature guard requires the matched native supplier survey')
    # Short replays use a fixed site observer and its original save. A full
    # benchmark uses the same policy hashes without sampling one named city,
    # so fresh seeds can measure Services and turn time on equal footing.
    require(not service_customer_pattern or (mode=='native' and lite_reference is not None
                and (policy_end>=250 or observe_supplier_reservations) and customer_guard_threshold
                and ready_buyer_value==12 and not any((working_base_guard,retain_base))),
            'The Service customer pattern requires a pinned native control and a full game or matching short survey')
    require(not neighboring_service_quarters or (service_customer_pattern and
                (policy_end>=250 or (seed==31226089 and end==175) or meroe_clue_trial)),
            'Neighboring Service Quarters require the Meroe survey or a full-game Service comparison')
    require(not dumbarton_customer_dose or (service_customer_pattern and observe_supplier_reservations
                and seed==41226091 and (end==225 or dumbarton_producer_reference) and not neighboring_service_quarters),
            'The weighted cue is only for the matched Dumbarton diagnostic through the Tailor window')
    require(not linked_customer_sites or (service_customer_pattern and not dumbarton_customer_dose),
            'The linked customer fallback uses the ordinary cue weights')
    require(not weighted_customer_sites or (service_customer_pattern and (policy_end>=250 or meroe_clue_trial)
                                               and not dumbarton_customer_dose),
            'The weighted-site search needs a full-game comparison or the pinned Meroe clue trial')
    require(not operating_service_customer or (mode=='native' and operating_customer and lite_reference is not None
                and (policy_end==250 or (seed==31226089 and end==175 and observe_supplier_reservations))
                and not (observe_supplier_reservations and neighboring_service_quarters)),
            'The customer-first rank requires the pinned Ixtapaluca survey or a full-game Lite control')
    floor_trial=layout_floor is not None
    require(not observe_flax_campus or (seed==281126037 and supply_guard and end>=60),
            'The historical Campus survey requires the 037 supplier-protection opening through turn 60')
    if campus_threshold:
        require(observe_flax_campus and end==75 and mode=='native' and not any((
            responsive_reviews,operating_customer,city_buildings,selective_jobs,
            customer_standing is not None,producer_value is not None)),
            'The two-point Campus trial requires the historical 037 arm through turn 75')
    require(not frontier or layout_floor in (6,8,10),'A frontier check needs positive site relief')
    require(not release_ambiguous_floor or frontier,'The ordinary-score fallback requires the frontier check')
    require(not record_layouts or frontier,'Layout observations need frontier geometry')
    require(not split_relief or (release_ambiguous_floor and layout_floor==6),
            'Split relief needs the six-point candidate with the ordinary-score fallback')
    require(not third_relief or split_relief,'A third term is the fallback after two smaller terrain cues')
    require(not vocabulary or (layout_floor==6 and release_ambiguous_floor and not split_relief and not record_layouts),
            'The full vocabulary is a separate city policy over the same floor')
    require(not probe_vocabulary or vocabulary,'A vocabulary readback requires the staged rules')
    require(not service_guidance or vocabulary,'Service guidance extends the native vocabulary')
    require(not chain_opportunities or service_guidance,'AI Lite chain priorities require the Service catalogue')
    require(not supply_guard or service_guidance,'AI Lite supplier protection requires the Service catalogue')
    require(not responsive_reviews or service_guidance,'Earlier city reviews need the Service and material mappings')
    require(not operating_customer or chain_opportunities,'Operating-customer ranking needs AI Lite investment definitions')
    require(not selective_jobs or service_guidance,'Selective Builder jobs need the material-host registrations')
    require(not city_buildings or producer_value is not None,'City building adjustments need a trial yield')
    require(producer_value is None or (producer_value in (0,4) and chain_opportunities),
            'A matched producer value trial needs chain opportunities and zero or four private units')
    require(customer_standing is None or (customer_standing in (0,1,2) and service_guidance),
            'Graded customer clues require native Service guidance and a standing weight of zero to two')
    release_trial=no_base_city or paired_layout or river_cue or floor_trial
    if release_trial:
        require(sum(map(bool,(no_base_city,paired_layout,river_cue,floor_trial)))==1,'Test each release overlay independently')
        require(mode=='native' and deposit_cues and label and not any((as_installed,local_material_cues,
                city_cue_probe,customer_buildings,supplier_jobs)),'Use the ordinary release for the no-Base comparison')
    require(not probe_no_base or no_base_city,'The readback needs the city treatment')
    require(not observe_no_base or (no_base_city and not probe_no_base),
            'The matched control records opportunity and leaves every district preference unchanged')
    if as_installed or release_trial:
        require(mode in ('native','advanced') and not city_cue_probe and label,
                'An installed-build check needs a separate label and a real treatment')
    pins=study['pins'];game=pins['seeds'][str(seed)]
    # RHAI5 must be present in the save's original mod stack as well as
    # enabled on replay. The native Lite arm still uses Firaxis GameCore.
    extras=('rhai5',) if rhai5 else ()
    save_series='CSC_LIGHT_RHAI5' if rhai5 else 'CSC_LIGHT'
    source=root/str(seed)/'opening'
    if mode=='prepare':
        return prepare(pins,seed,game,source,stack=('csc',)+extras,
                       save_name=f'{save_series}_{seed}_START' if rhai5 else None)
    if mode in ('verify-off','prepare-advanced'):
        enabled=mode=='prepare-advanced'
        folder=source.parent/mode
        prepare(pins,seed,game,folder,stack=('csc','ce')+extras,advanced_option=enabled,
                save_name=f'{save_series}_{seed}_{mode.upper()}_START')
        require(load(source/'source.json')==load(folder/'source.json'),'Seeded opening map or seats differ')
        return
    if ce_opening:
        require(mode=='advanced','Only the CE arm may need its own seeded opening')
        source=source.parent/'prepare-advanced'
    record=load(source/'checkpoint.json')
    if city_cue_probe:
        require(mode=='native' and end in (25,50) and not (deposit_cues or customer_buildings or supplier_jobs or local_material_cues),
                'The local cue probe needs its own short no-CE game')
    arm_name=label or (mode+('-deposits' if deposit_cues else '')+('-buildings' if customer_buildings else '')
                      +('-jobs' if supplier_jobs else '')+('-city-cue-probe' if city_cue_probe else '')
                      +('-local-materials' if local_material_cues else ''))
    out=source.parent/arm_name
    require(not native_inventory() and not out.exists(),'Game in use or output exists')
    out.mkdir()
    ce=mode=='advanced'
    enabled=(('csc','ce') if ce else ('csc',))+extras
    user=Path(pins['userdata']);saves=Path(pins['saves'])
    c=make_probe_controller(out,user_root=user);c.study_endpoint=end
    c.observer_warning_senders=range(1,len(game['roster']));c.autoplay_interval_seconds=2700
    c.allow_observer_warning_dismissal=c.allow_observer_first_meet_dismissal=True
    c.allow_observer_congress_review=c.allow_one_more_turn=True
    session=NativeSession(out,c,inventory=native_inventory,hold=HeldProcess,write=write_json)
    manifest=next(Path(pins['packages']['csc']['path']).glob('*.modinfo'))
    original=manifest.read_bytes()
    installed_actions=ET.fromstring(original).find('InGameActions')
    lite_only=installed_actions.find("*[@id='CSC_Lite_AddGameplayScripts']") is not None
    context='CSC_AdjacencyGameplay' if lite_only else 'CSC_AI_BakersGameplay'
    if lite_only:
        require((mode=='stock' and not stock_yield_clock) or (mode=='native' and as_installed),
                'Use stock or installed native Lite. Legacy experiments need their original pin.')
    if full_reference is not None:
        # A continuing Lite series needs the same Full comparator across
        # seeds even after the ModBuddy source has advanced. Validate the
        # deployed files against the already measured Full arm's receipt.
        require(as_installed and mode=='advanced' and ce_opening and not release_trial,
                'A historical Full reference requires the ordinary CE benchmark')
        reference_protocol=load(full_reference/'protocol.json')
        require(reference_protocol['mode']=='advanced' and reference_protocol['as_installed']
                and (full_reference/'measured.json').is_file(), 'Use a completed installed Full arm')
        reference_package=load(full_reference/'installed-guidance.json')
        require(sha(manifest)==reference_package['manifest'] and reference_package['files']
                and all(sha(manifest.parent/name)==digest for name,digest in reference_package['files'].items()),
                'Installed manifest or AI files differ from measured Full')
        write_json(out/'installed-guidance.json',reference_package)
    elif as_installed or release_trial:
        # Qualify the package a player loads. Flags below describe expected
        # runtime behaviour; none may stage an experimental file in this mode.
        # Hash the SQL, settings and every AI Lua module against the checkout.
        mod_source=HERE.parents[3]/'Civ Supply Chains'
        checked=['Data/CSC_Q_ALL_AI_Connectors.sql','Settings/Settings.xml','Settings/Settings_Text.xml']
        # A controlled overlay replays the *pinned* pre-Lite package.
        # New, independently registered source files belong to the main
        # mod's release trial only when its manifest actually carries them.
        # Keep the byte checks on every common AI script the pin declares.
        pinned_files={e.text.replace('\\','/') for e in ET.fromstring(original).findall('Files/File')}
        # Full source remains at its historical paths for offline tests.
        # Only the Lite entry belongs in a current ModBuddy package.
        common=(['Lua_UI/AI/CSC_AI_Lite.lua'] if lite_only else
                [p.relative_to(mod_source).as_posix() for p in sorted((mod_source/'Lua_UI/AI').glob('*.lua'))])
        # A pre-Lite gameplay pin can still contain the entire shipped Full
        # planner. Only the inactive Lite path may be absent from that
        # comparator. Continue checking every shared and Full file by hash.
        lite_entry='Lua_UI/AI/CSC_AI_Lite.lua'
        full_only=mode=='advanced' and lite_entry not in pinned_files
        checked.extend(name for name in common if (as_installed or name in pinned_files)
                       and not (full_only and name==lite_entry))
        if as_installed and not full_only and lite_entry in common:
            checked.extend(('Data/CSC_Q_ALL_AI_Lite.sql','ModSupport/ModSupport_RHAI5_Lite.sql'))
        hashes={f:sha(mod_source/f) for f in checked}
        require(all(sha(manifest.parent/f)==digest for f,digest in hashes.items()),
                'Installed guidance differs from the source being qualified')
        actions=load(HERE.parents[3]/'project/modbuddy/CivSupplyChains.actions.json')['blocks']['inGameActions']
        connector=next(a for a in actions if a['id']=='CSC_AI_Connectors')
        release_manifest=ET.fromstring(original)
        registered={e.text.replace('\\','/') for e in release_manifest.findall('Files/File')}
        require(set(checked)<=registered,'Installed manifest is missing a qualified guidance or settings file')
        built=release_manifest.find("InGameActions/UpdateDatabase[@id='CSC_AI_Connectors']")
        require(built is not None and built.findtext('Properties/LoadOrder')==connector['properties']['LoadOrder']
                and [e.text for e in built.findall('File')]==connector['files'] and built.find('Criteria') is None,
                'Installed native connector action differs from the release source')
        write_json(out/'installed-guidance.json',dict(files=hashes,manifest=sha(manifest)))
    else:
        require(original==(root/'candidate.modinfo').read_bytes(),'Installed manifest changed before replay')
    staged_path=manifest
    active=original
    release=None
    if lite_release:
        from lite_release import LiteRelease
        require(mode=='native' and not any((as_installed, release_trial, local_material_cues,
                workshop_trial, replay_archived_lite, deposit_cues, supplier_jobs, city_cue_probe,
                customer_buildings, paired_layout, no_base_city)), 'Only stage the checked-in Lite release')
        release=LiteRelease(manifest,out,lite_release_pin)
    if mode=='stock':
        doc=ET.fromstring(original)
        actions=doc.find('InGameActions');connectors=actions.find("UpdateDatabase[@id='CSC_AI_Connectors']")
        require(connectors is not None,'Expected native action')
        if lite_only:
            from lite_load_study import guidance_off
            active=guidance_off(original)
        elif stock_yield_clock:
            # Use the normal controller restore path. Leave no active
            # connector instruction from either AI planner in this file.
            from lite_review_clock import stock_timing_sql
            name='Data/CSC_Q_ALL_AI_Connectors.sql'
            require([f.text for f in connectors.findall('File')]==[name],'Review connector packaging')
            staged_path=manifest.parent/name
            require(sha(staged_path)==pins['packages']['csc']['files'][str(Path(name))]['sha256'],
                    'Verify pinned connector before the timing test')
            original=staged_path.read_bytes()
            (out/'original-connectors.sql').write_bytes(original)
            active=stock_timing_sql()
            (out/'empty-yields.sql').write_bytes(active)
        else:
            actions.remove(connectors)
            active=ET.tostring(doc,encoding='utf-8',xml_declaration=True)
    if release_trial:
        staged_path=manifest.parent/'Data/CSC_Q_ALL_AI_Connectors.sql'
        original=staged_path.read_bytes()
        overlay='paired_material_rules.sql' if paired_layout else 'river_cue.sql' if river_cue else 'no_base_city_rules.sql'
        active=original+b'\n'+(HERE/overlay).read_bytes()
        if floor_trial and layout_floor:
            active+=relief_sql(layout_floor)
        if split_relief:
            active+=split_relief_sql()
        if vocabulary:
            active+=b'\n'+(HERE/'city_vocabulary_rules.sql').read_bytes()
            if service_guidance:
                # The current shipping connector loads after material hosts.
                # Ordinary job rows and strategy lists reuse that final catalogue.
                active+=b'\n'+(HERE/'supplier_job_candidate.sql').read_bytes()
                active+=b'\n'+(HERE/'service_investment_rules.sql').read_bytes()
                if selective_jobs:
                    active+=b'\n'+(HERE/'ai_lite_selective_jobs.sql').read_bytes()
                if chain_opportunities:
                    active+=b'\n'+(HERE/'ai_lite_investment_types.sql').read_bytes()
                if supply_guard:
                    active+=b'\n'+(HERE/'ai_lite_supply_guard.sql').read_bytes()
                if producer_value is not None:
                    if city_buildings:
                        active+=b'\nCREATE TEMP TABLE CSC_AI_LiteCityBuildingTrial(Enabled INTEGER PRIMARY KEY); INSERT INTO CSC_AI_LiteCityBuildingTrial VALUES(1);\n'
                    active+=b'\n'+(HERE/'ai_lite_producer_value.sql').read_bytes()
                    if producer_value==0:
                        active+=b"\nUPDATE ModifierArguments SET Value='0' WHERE ModifierId GLOB 'CSC_AI_READY_BUILDING_*' AND Name='Amount';\n"
                if customer_standing is not None:
                    active+=b'\n'+(HERE/'ai_lite_customer_strength.sql').read_bytes()
                    if customer_standing!=1:
                        # Zero keeps the named partner rows readable by Lua
                        # and removes their standing score. A dynamic hint
                        # can still add private yield on a supplied layout.
                        active+=customer_standing_sql(customer_standing)
                if customer_guard_threshold:
                    active+=b'\n'+(HERE/'ai_lite_customer_guard_threshold.sql').read_bytes()
                if ready_buyer_value is not None:
                    active+=ready_buyer_sql(ready_buyer_value)
                if retain_base:
                    active+=b'\n'+(HERE/'ai_lite_retain_base.sql').read_bytes()
                if working_base_guard:
                    active+=b'\n'+(HERE/'ai_lite_working_base_guard.sql').read_bytes()
                if operating_supply_guard:
                    active+=operating_supply_guard_sql()
                if service_customer_pattern:
                    active+=service_customer_sql(dumbarton_customer_dose,weighted_customer_sites)
                if ready_producer_value is not None:
                    active+=ready_producer_sql(ready_producer_value)
                active+=ready_site_sql
            (out/'vocabulary-connectors.sql').write_bytes(active)
    elif not as_installed and (deposit_cues or customer_buildings or supplier_jobs or city_cue_probe or local_material_cues):
        require(mode in ('native','advanced'),'The stock control must keep ordinary AI')
        staged_path=manifest.parent/'Data/CSC_Q_ALL_AI_Connectors.sql'
        require(sha(staged_path)==load(root/'material-candidate.json')['full'],'Underlying connector revision changed')
        original=staged_path.read_bytes()
        active=original
        for enabled_overlay,name in [(deposit_cues,'undeveloped_material_candidate.sql'),
                                     (customer_buildings,'customer_building_candidate.sql'),
                                     (city_cue_probe,'city_material_cue_candidate.sql'),
                                     (local_material_cues,'local_material_rules.sql')]:
            if enabled_overlay:
                addition=(HERE/name).read_bytes()
                active+=b'\n'+addition
                (out/name).write_bytes(addition)
    host_path=manifest.parent/'Data/CSC_Q_ALL_MaterialHosts.sql'
    host_before=host_active=None
    if supplier_jobs and not as_installed:
        # The pinned connector action runs at 3001. CSC resolves actual supplier
        # hosts at 800010 after optional mods register their improvements.
        # Append this experimental consumer immediately after that producer.
        require(sha(host_path)==sha(HERE.parents[3]/'Civ Supply Chains/Data/CSC_Q_ALL_MaterialHosts.sql'),
                'Installed material-host reconciliation differs from the qualified source')
        host_before=host_path.read_bytes()
        job_rules=(HERE/'supplier_job_candidate.sql').read_bytes()
        host_active=host_before+b'\n'+job_rules
        (out/'supplier_job_candidate.sql').write_bytes(job_rules)
    script_path=manifest.parent/'Lua_UI/AI/CSC_AI_BakersGameplay.lua'
    script_before=script_active=None
    if (local_material_cues or no_base_city or paired_layout or floor_trial) and not as_installed:
        require(sha(script_path)==sha(HERE.parents[3]/'Civ Supply Chains/Lua_UI/AI/CSC_AI_BakersGameplay.lua'),
                'Installed gameplay entry differs from the qualified CSC entry')
        script_before=script_path.read_bytes()
        # Load at the normal CSC gameplay entry, including save/reload. This
        # treatment runs through Workshop Lua and SQL with the Firaxis core.
        scripts=('no_base_city.lua',) if no_base_city else (
            'city_material_cue_choice.lua','city_material_cue_sites.lua','local_material_guidance.lua')
        if paired_layout:
            scripts=('city_material_cue_sites.lua','paired_material_layout.lua','local_material_guidance.lua')
        if floor_trial:
            scripts=('city_material_cue_sites.lua','paired_material_layout.lua','layout_floor.lua','local_material_guidance.lua')
        sources = {'paired_material_layout.lua': lambda: paired_layout_source(redundant_base),
                   'city_material_cue_sites.lua': lambda: cluster_sources[0] if cluster_sources
                       else ready_site_sources[0] if ready_site_sources else city_sites_source(tile_facts_cache)}
        parts = [sources[name]() if name in sources else read(HERE/name) for name in scripts]
        if frontier:
            parts.insert(-1,'pairPolicy.guardFrontier=true')
        if release_ambiguous_floor:
            parts.insert(-1,'pairPolicy.releaseAmbiguousFloor=true')
        if split_relief:
            parts.insert(-1,read(HERE/'split_floor_relief.lua'))
        if third_relief:
            parts.insert(-1,'pairPolicy.thirdRelief=true')
        if vocabulary:
            parts.insert(-1,cluster_sources[1] if cluster_sources else ready_site_sources[2] if ready_site_sources
                         else vocabulary_source(cue_cache,neutral_quarter_cues))
        if service_guidance:
            parts.insert(-1,service_investments_source(bounded_service_placement,meroe_placement_survey,
                                                       customer_clue_limit is not None))
        if customer_standing is not None:
            parts.insert(-1,read(HERE/'ai_lite_customer_strength.lua'))
        if chain_opportunities:
            parts.insert(-1,read(HERE/'ai_lite_chain_opportunities.lua'))
        if operating_customer:
            parts.insert(-1,ready_site_sources[1] if ready_site_sources else read(HERE/'ai_lite_operating_customer.lua'))
        if operating_service_customer:
            parts.insert(-1,operating_service_source(policy_end,bounded_service_placement))
        if supply_guard:
            parts.insert(-1,supply_guard_source(customer_guard_threshold,working_base_guard,operating_supply_guard,
                                                allow_weaker_guard_matches,rhai5_early_supply_guard))
        if cluster_sources:
            parts.insert(-1,cluster_sources[2])
        if bounded_service_placement:
            parts.insert(-1,bounded_service_placement_source(operating_supply_guard))
        if producer_value is not None:
            parts.insert(-1,read(HERE/'ai_lite_producer_value.lua'))
            if city_buildings:
                parts.insert(-1,read(HERE/'ai_lite_city_building_value.lua'))
                if rhai5_second_building:
                    parts.insert(-1,read(HERE/'ai_lite_rhai5_second_building.lua'))
        if record_layouts:
            parts.insert(-1,read(HERE/'observe_floor_geometry.lua'))
        if floor_trial:
            parts.insert(0,f'local reliefWeight={int(layout_floor)}')
        if service_customer_pattern:
            parts.insert(-1,service_customer_source(seed,policy_end,neighboring_service_quarters,dumbarton_customer_dose,
                                                    linked_customer_sites,weighted_customer_sites,customer_clue_limit))
        if observe_no_base:
            parts.insert(0,'local CSC_NO_BASE_OBSERVE_ONLY=true')
        if responsive_reviews:
            parts.insert(-1,'servicePolicy.deferFirstReview=true')
            parts.append(responsive_reviews_source(coalesce_growth_reviews,operating_supply_guard))
        script_active=('do\n'+'\n'.join(parts)+'\nend\n'+script_before.decode('utf-8-sig')).encode()
        if observe_flax_campus and not any((responsive_reviews,operating_customer,city_buildings,
                                            producer_value is not None,customer_standing is not None,selective_jobs)):
            # Reproduce the actual lost-Flax game despite later refactors of
            # the scheduler. The read-only observer runs outside these bytes.
            prior=source.parent/'lite-verified-supply-t200'
            historical=load(prior/'protocol.json')
            require(historical['shared_save']==record['sha256'] and
                    historical['active_sha256']==hashlib.sha256(active).hexdigest()
                    and historical['chain_opportunities']==chain_opportunities
                    and historical['supply_guard']==supply_guard,
                    'Campus control must use the original opening and SQL')
            script_active=(prior/'local-gameplay.lua').read_bytes()
            require(hashlib.sha256(script_active).hexdigest()==historical['gameplay_sha256'],
                    'Campus control gameplay differs from the archived guard')
            if campus_threshold:
                # Compare with the already completed T75 survey. Validate its
                # historical bytes first, then add exactly two dormant records
                # and the city-local stock switch. No changes to qualification.
                script_active=(HERE/'campus_threshold_trial.lua').read_bytes()+b'\n'+script_active
                active+=b'\n'+(HERE/'campus_threshold_trial.sql').read_bytes()
                (out/'vocabulary-connectors.sql').write_bytes(active)
        if chalco_supplier_threshold:
            reference = load(source.parent/'lite-chalco-hub-survey-t185'/'protocol.json')
            require(record['sha256']==reference['shared_save']
                    and hashlib.sha256(active).hexdigest()==reference['active_sha256']
                    and hashlib.sha256(script_active).hexdigest()==reference['gameplay_sha256'],
                    'The Chalco threshold must start from the completed passive survey inputs')
            script_active=(HERE/'chalco_supplier_threshold.lua').read_bytes()+b'\n'+script_active
            active+=b'\n'+(HERE/'chalco_supplier_threshold.sql').read_bytes()
            (out/'vocabulary-connectors.sql').write_bytes(active)
        (out/'local-gameplay.lua').write_bytes(script_active)
    if supply_guard:
        guard = supply_guard_source(customer_guard_threshold,working_base_guard,operating_supply_guard,
                                    allow_weaker_guard_matches,rhai5_early_supply_guard).encode()
        require(script_active and guard in script_active,
                'The staged game is missing the requested AI Lite supplier protection')
    if workshop_trial is not None:
        # Compare the entire repaired Lite input before adding any Workshop
        # experiment. The earlier replay validator strips the customer module
        # and compares against a generation from before the shared fixes.
        from rhai5_workshop_profile import compose, LOCAL_BUYER_TRIALS, TWO_LOCAL_OFFERS
        require(not replay_archived_lite and mode=='native' and lite_reference
                and not as_installed and service_customer_pattern and end==250,
                'Use the complete native Lite arm for Workshop qualification')
        script_active,active = compose(script_active, active, workshop_trial, rhai5,
                                       ready_producer_value, load(lite_reference))
        # The pinned Workshop variant adds its slot only after hashing the
        # shared code. Report both live forecasts in the protocol and UI
        # samples just as in the original single-variable replay.
        if workshop_trial in TWO_LOCAL_OFFERS:
            rhai5_second_building=True
        # Only compose() changes the buyer amount, after verifying the
        # original +12 SQL. Record and verify the final amount in Civ.
        ready_buyer_value=LOCAL_BUYER_TRIALS.get(workshop_trial,ready_buyer_value)
        (out/'vocabulary-connectors.sql').write_bytes(active)
        (out/'local-gameplay.lua').write_bytes(script_active)
    elif replay_archived_lite:
        # A new seed needs the same control even after the shared selector has
        # changed. Load BOTH qualified inputs from one finished native run.
        # Only the new opening, Workshop stack and observation schedule vary.
        # The caller independently verifies these hashes before game launch.
        require(lite_reference and mode=='native' and service_customer_pattern
                and not as_installed and script_before, 'Expected the complete Lite control')
        reference = load(lite_reference)
        archive = Path(lite_reference).parent
        require(reference['mode']=='native' and (archive/'measured.json').is_file()
                and load(archive/'session-closed.json')['verified'], 'Unverified Lite archive')
        active = (archive/'vocabulary-connectors.sql').read_bytes()
        script_active = (archive/'local-gameplay.lua').read_bytes()
        require(hashlib.sha256(active).hexdigest()==reference['active_sha256']
                and hashlib.sha256(script_active).hexdigest()==reference['gameplay_sha256']
                and script_active.endswith(b'\nend\n'+script_before.decode('utf-8-sig').encode()),
                'Archived Lite control or base gameplay script changed')
        (out/'vocabulary-connectors.sql').write_bytes(active)
        (out/'local-gameplay.lua').write_bytes(script_active)
    elif lite_reference is not None:
        reference = load(lite_reference)
        comparable_sql, comparable_script = active,script_active
        if rhai5_second_building:
            addition = b'\n'+read(HERE/'ai_lite_rhai5_second_building.lua').encode()
            require(comparable_script.count(addition)==1,'Expected one secondary building cue')
            comparable_script = comparable_script.replace(addition,b'',1)
        if rhai5_early_supply_guard:
            require(comparable_script.count(guard)==1,'Expected one RHAI5 supplier guard')
            comparable_script = comparable_script.replace(guard,supply_guard_source(True).encode(),1)
        if cluster_sources:
            ordinary = (city_sites_source(False), vocabulary_source(True,True), '')
            for candidate, ordinary_module in zip(cluster_sources,ordinary):
                module = (('\n' if not ordinary_module else '')+candidate).encode()
                require(comparable_script.count(module)==1, 'Expected one material cluster module')
                comparable_script = comparable_script.replace(module,ordinary_module.encode(),1)
        if ready_site_sources:
            require(comparable_sql.endswith(ready_site_sql), 'Expected only the declared ready Quarter rules')
            comparable_sql = comparable_sql[:-len(ready_site_sql)]
            ordinary = (city_sites_source(False), read(HERE/'ai_lite_operating_customer.lua'), vocabulary_source(True,True))
            for candidate, ordinary_module in zip(ready_site_sources,ordinary):
                module = candidate.encode()
                require(comparable_script.count(module)==1, 'Expected one ready Quarter module')
                comparable_script = comparable_script.replace(module,ordinary_module.encode(),1)
        if ready_producer_value is not None:
            overlay = ready_producer_sql(ready_producer_value)
            require(comparable_sql.endswith(overlay), 'Expected only the declared producer valuation override')
            comparable_sql = comparable_sql[:-len(overlay)]
        if neutral_quarter_cues:
            module = vocabulary_source(cue_cache,True).encode()
            require(comparable_script.count(module)==1, 'Expected one neutral Quarter cue module')
            comparable_script = comparable_script.replace(module,vocabulary_source(cue_cache).encode(),1)
        # Peel the customer pattern registered last before checking the
        # supplier overlay. Either can run alone against the same control.
        if service_customer_pattern:
            overlay = service_customer_sql(dumbarton_customer_dose,weighted_customer_sites)
            module = b'\n'+service_customer_source(seed,policy_end,neighboring_service_quarters,dumbarton_customer_dose,
                                                   linked_customer_sites,weighted_customer_sites,customer_clue_limit).encode()
            require(comparable_sql.endswith(overlay) and comparable_script.count(module)==1,
                    'Expected one declared Service customer siting overlay')
            comparable_sql = comparable_sql[:-len(overlay)]
            comparable_script = comparable_script.replace(module,b'',1)
            if customer_clue_limit is not None:
                attested=service_investments_source(record_customer_hint=True).encode()
                require(comparable_script.count(attested)==1,'Expected one recorded single customer hint')
                comparable_script=comparable_script.replace(attested,service_investments_source().encode(),1)
        if operating_supply_guard:
            overlay = operating_supply_guard_sql()
            review_with_supplier_wake = responsive_reviews_source(coalesce_growth_reviews,True).encode()
            require(comparable_sql.endswith(overlay) and comparable_script.count(guard)==1,
                    'Expected one declared operating Service supplier overlay')
            require(comparable_script.count(review_with_supplier_wake)==1,
                    'Expected the operating supplier wake to extend the original city review')
            comparable_sql = comparable_sql[:-len(overlay)]
            comparable_script = comparable_script.replace(guard,supply_guard_source(True).encode(),1)
            comparable_script = comparable_script.replace(review_with_supplier_wake,
                                                          responsive_reviews_source(coalesce_growth_reviews).encode(),1)
        if working_base_guard:
            overlay = b'\n'+(HERE/'ai_lite_working_base_guard.sql').read_bytes()
            new_guard = supply_guard_source(True,True).encode()
            require(active.endswith(overlay) and script_active.count(new_guard)==1,
                    'Expected one declared working Base guard overlay')
            comparable_sql = active[:-len(overlay)]
            comparable_script = script_active.replace(new_guard,supply_guard_source(True).encode(),1)
        if operating_service_customer:
            module = b'\n'+operating_service_source(policy_end,bounded_service_placement).encode()
            require(comparable_script.count(module)==1,'Expected one declared operating Service rank overlay')
            comparable_script = comparable_script.replace(module,b'',1)
        if bounded_service_placement:
            placement = b'\n'+bounded_service_placement_source(operating_supply_guard).encode()
            paired_review = service_investments_source(True,meroe_placement_survey).encode()
            require(comparable_script.count(placement)==1 and comparable_script.count(paired_review)==1,
                    'Expected one bounded placement and customer review overlay')
            comparable_script = comparable_script.replace(placement,b'',1).replace(
                paired_review,service_investments_source().encode(),1)
        require(mode=='native' and script_active and reference['mode']=='native'
                and hashlib.sha256(comparable_sql).hexdigest()==reference['active_sha256']
                and hashlib.sha256(comparable_script).hexdigest()==reference['gameplay_sha256'],
                'Lite replay differs from the previously tested policy outside its declared change')
        if observe_supplier_reservations or (operating_service_customer and end<250):
            require(record['sha256']==reference['shared_save'],
                    'The reservation survey must replay the original opening')
    if observe_valladolid_supplier:
        reference = load(source.parent/'lite-cache-t250'/'protocol.json')
        require(record['sha256']==reference['shared_save']
                and hashlib.sha256(active).hexdigest()==reference['active_sha256']
                and hashlib.sha256(script_active).hexdigest()==reference['gameplay_sha256'],
                'The Valladolid survey must retain the exact cached Lite SQL, Lua and opening')
    if lite_reference is None and (tile_facts_cache or coalesce_growth_reviews):
        # Compare growth scheduling with an already measured policy at the same
        # buyer values. Remove just the review module change before verifying
        # both prior input hashes so site or economic tuning cannot drift.
        control = 'lite-t250'
        if retain_base:
            control = 'lite-retained-base-t250'
        elif customer_guard_threshold:
            control = 'lite-combined-customer-t250'
        reference = load(source.parent/control/'protocol.json')
        source_builder = city_sites_source if tile_facts_cache else responsive_reviews_source
        trial = source_builder(True).encode()
        require(script_active.count(trial)==1,'Expected one trial city review module')
        original_review = script_active.replace(trial,source_builder(False).encode(),1)
        require(reference.get('cue_cache') and record['sha256']==reference['shared_save']
                and hashlib.sha256(active).hexdigest()==reference['active_sha256']
                and hashlib.sha256(original_review).hexdigest()==reference['gameplay_sha256'],
                'The city review trial must retain the cached Lite policy outside its trial module')
    if observe_chalco_hub and customer_standing==0 and not customer_guard_threshold:
        reference = load(source.parent/'lite-chalco-hub-survey-t185'/'protocol.json')
        adjustment = customer_standing_sql(0)
        require(not chalco_supplier_threshold and active.endswith(adjustment)
                and record['sha256']==reference['shared_save']
                and hashlib.sha256(active[:-len(adjustment)]).hexdigest()==reference['active_sha256']
                and hashlib.sha256(script_active).hexdigest()==reference['gameplay_sha256'],
                'The dynamic-only Chalco replay may change only the standing customer weights')
    if lite_reference is None and not coalesce_growth_reviews and (customer_guard_threshold or ready_buyer_value is not None):
        control = 'lite-t250'
        if observe_chalco_hub:
            control = 'lite-chalco-dynamic-customer-t200' if customer_standing==0 else 'lite-chalco-hub-survey-t185'
        if retain_base:
            control = 'lite-combined-customer-t250'
        reference = load(source.parent/control/'protocol.json')
        added_sql = b''
        original_script = script_active
        if retain_base:
            added_sql += b'\n'+(HERE/'ai_lite_retain_base.sql').read_bytes()
        elif customer_guard_threshold:
            added_sql += b'\n'+(HERE/'ai_lite_customer_guard_threshold.sql').read_bytes()
            new_guard = supply_guard_source(True).encode()
            require(script_active.count(new_guard)==1,'Expected one trial supplier guard module')
            original_script = script_active.replace(new_guard,supply_guard_source(False).encode(),1)
        if ready_buyer_value is not None and not retain_base:
            added_sql += ready_buyer_sql(ready_buyer_value)
        require(active.endswith(added_sql) and record['sha256']==reference['shared_save']
                and hashlib.sha256(active[:-len(added_sql)]).hexdigest()==reference['active_sha256']
                and hashlib.sha256(original_script).hexdigest()==reference['gameplay_sha256'],
                'The customer trial may change only its declared guard and buyer inputs')
    if teotihuacan_reference:
        reference = load(teotihuacan_reference)
        require(reference['seed']==seed and reference['turn']==250 and reference['mode']==mode
                and reference['shared_save']==record['sha256']
                and reference['active_sha256']==hashlib.sha256(active).hexdigest()
                and reference['gameplay_sha256']==hashlib.sha256(script_active).hexdigest(),
                'The Industrial Zone survey differs from the original weighted gameplay inputs')
        if teotihuacan_material_guard:
            # Validate the complete archived policy above, then add just the
            # two native descriptors and their guarded publisher to this arm.
            active, script_active = append_scoped_trial(out, active, script_active, script_before,
                                                         'teotihuacan_material_guard')
    if dumbarton_producer_reference:
        reference = load(dumbarton_producer_reference)
        archived = dumbarton_producer_reference.parent
        archived_sql = archived/'vocabulary-connectors.sql'
        archived_gameplay = archived/'local-gameplay.lua'
        # Source gained dormant options after the original probe. Reuse its
        # verified policy bytes so the earlier Holy Site choice is reproducible.
        require(reference['seed']==seed and reference['turn']==225 and reference.get('dumbarton_customer_dose')
                and reference['shared_save']==record['sha256']
                and load(archived/'session-closed.json')['verified'] and (archived/'measured.json').is_file()
                and reference['active_sha256']==sha(archived_sql)
                and reference['gameplay_sha256']==sha(archived_gameplay),
                'The Workshop timing replay differs from the original Dumbarton customer cue')
        # The commitment replay gives ordinary valuation an earlier chance
        # to read the same finite amount. Keep the archived city cue and
        # ordinary recency gates when the completed Temple takes over.
        parameters = (f'local dumbartonWorkshopLead={dumbarton_workshop_lead}\n'.encode()
                      if dumbarton_workshop_lead!=1 else b'')
        active, script_active = append_scoped_trial(out, archived_sql.read_bytes(), archived_gameplay.read_bytes(),
                                                     script_before, 'dumbarton_workshop_timing', parameters)
        if dumbarton_workshop_value == 12:
            # Compare a finite dose at the same city-local boundary. The
            # ordinary +4 and the existing inverse gate still take over when
            # the buyer is working. This does not change Scotland's strategy.
            active += (b"\nUPDATE ModifierArguments SET Value = 12\n"
                       b"WHERE ModifierId = 'CSC_AI_TRIAL_EARLY_WORKSHOP' AND Name = 'Amount';\n")
            (out/'vocabulary-connectors.sql').write_bytes(active)
    write_json(out/'protocol.json',dict(seed=seed,turn=end,mode=mode,responsive_reviews=responsive_reviews,observe_flax_campus=observe_flax_campus,campus_threshold=campus_threshold,city_buildings=city_buildings,selective_jobs=selective_jobs,producer_value=producer_value,customer_standing=customer_standing,operating_customer=operating_customer,chain_opportunities=chain_opportunities,supply_guard=supply_guard,shared_save=record['sha256'],
        opening=source.name,deposit_cues=deposit_cues,customer_buildings=customer_buildings,
        supplier_jobs=supplier_jobs,city_cue_probe=city_cue_probe,local_material_cues=local_material_cues,
        paired_layout=paired_layout,river_cue=river_cue,layout_floor=layout_floor,frontier=frontier,
        release_ambiguous_floor=release_ambiguous_floor,as_installed=as_installed,no_base_city=no_base_city,probe_no_base=probe_no_base,observe_no_base=observe_no_base,
        record_layouts=record_layouts,split_relief=split_relief,third_relief=third_relief,
        vocabulary=vocabulary,probe_vocabulary=probe_vocabulary,service_guidance=service_guidance,
        gameplay_sha256=hashlib.sha256(script_active).hexdigest() if script_active else None,
        material_hosts_sha256=hashlib.sha256(host_active).hexdigest() if host_active else None,active_file=staged_path.name,
        active_sha256=hashlib.sha256(active).hexdigest(),
        **({'stock_yield_clock':True} if stock_yield_clock else {}),
        **({'cue_cache':True} if cue_cache else {}),
        **({'tile_facts_cache':True} if tile_facts_cache else {}),
        **({'coalesce_growth_reviews':True} if coalesce_growth_reviews else {}),
        **({'ready_buyer_value':ready_buyer_value} if ready_buyer_value is not None else {}),
        **({'ready_producer_value':ready_producer_value} if ready_producer_value is not None else {}),
        **({'neutral_quarter_cues':True} if neutral_quarter_cues else {}),
        **({'rhai5_ready_quarter_cue':True} if rhai5_ready_quarter_cue else {}),
        **({'rhai5_early_supply_guard':True} if rhai5_early_supply_guard else {}),
        **({'rhai5_prospective_quarter_cue':True} if rhai5_prospective_quarter_cue else {}),
        **({'rhai5_material_cluster_cue':True} if rhai5_material_cluster_cue else {}),
        **({'rhai5_established_customer':True} if rhai5_established_customer else {}),
        **({'rhai5_second_building':True} if rhai5_second_building else {}),
        **({'workshop_trial':workshop_trial} if workshop_trial else {}),
        **({'lite_release':release.identity} if release else {}),
        **({'retain_base':True} if retain_base else {}),
        **({'redundant_base':True} if redundant_base else {}),
        **({'observe_chalco_hub':True} if observe_chalco_hub else {}),
        **({'chalco_supplier_threshold':True} if chalco_supplier_threshold else {}),
        **({'customer_guard_threshold':True} if customer_guard_threshold else {}),
        **({'observe_supplier_reservations':True} if observe_supplier_reservations else {}),
        **({'teotihuacan_industrial_zone_survey':True} if teotihuacan_reference else {}),
        **({'teotihuacan_material_guard':True} if teotihuacan_material_guard else {}),
        **({'dumbarton_workshop_timing':True, 'dumbarton_workshop_lead':dumbarton_workshop_lead,
           'dumbarton_workshop_value':dumbarton_workshop_value}
           if dumbarton_producer_reference else {}),
        **({'working_base_guard':True} if working_base_guard else {}),
        **({'operating_supply_guard':True} if operating_supply_guard else {}),
        **({'allow_weaker_guard_matches':True} if allow_weaker_guard_matches else {}),
        **({'meroe_placement_survey':True} if meroe_placement_survey else {}),
        **({'service_customer_pattern':True} if service_customer_pattern else {}),
        **({'neighboring_service_quarters':True} if neighboring_service_quarters else {}),
        **({'dumbarton_customer_dose':True} if dumbarton_customer_dose else {}),
        **({'operating_service_customer':True} if operating_service_customer else {}),
        **({'bounded_service_placement':True} if bounded_service_placement else {}),
        **({'customer_clue_limit':customer_clue_limit} if customer_clue_limit is not None else {}),
        **({'linked_customer_sites':True} if linked_customer_sites else {}),
        **({'weighted_customer_sites':True} if weighted_customer_sites else {}),
        **({'observe_valladolid_supplier':True} if observe_valladolid_supplier else {}),
        **({'rhai5':pins['packages']['rhai5']['id']} if rhai5 else {})))
    if replay_archived_lite:
        # Keep the protocol byte-equivalent to a generated control so an
        # interrupted game can resume with the very same policy and flags.
        # The archive location is operational metadata, outside that identity.
        different_opening = {'seed', 'shared_save', 'rhai5'}
        def policy(arm):
            return {key:value for key,value in arm.items() if key not in different_opening}
        require(policy(load(out/'protocol.json'))==policy(reference),
                'Archived policy does not match the requested control flags')
        write_json(out/'archived-lite.json', dict(reference=str(lite_reference)))
    eliminated = False
    start_turn = 1
    load_record = record
    if resume_save is not None:
        previous = resume_save.parent
        start_turn = int(re.fullmatch(r'interrupted-T(\d+)\.Civ6Save',resume_save.name)[1])
        require(1 < start_turn < end and start_turn % 5 == 0, 'Resume on a measured five-turn boundary')
        earlier = load(previous/'protocol.json')
        current = load(out/'protocol.json')
        require(earlier == current and load(previous/'source.json') == load(source/'source.json'),
                'The saved run used a different opening or treatment')
        prefix = read(previous/'interrupted-Lua.log')
        marker = re.search(r'^.*CSC_GUIDANCE_CLOCK '+str(start_turn)+r' [\d.]+\s*$', prefix, re.M)
        require(marker is not None, 'No turn clock for this save')
        prefix = prefix[:marker.end()]+'\n'
        require(re.search(r'CSC_MILESTONE_SERVICE_END\s+'+str(start_turn)+r'\s+',prefix),
                'No Service sample for this save')
        (out/'previous-Lua.log').write_text(prefix,encoding='utf-8')
        digest = sha(resume_save)
        slot = saves / f'CSC_BENCH_{mode}_{seed}_T{start_turn}_{digest[:10]}.Civ6Save'
        if not slot.exists():
            shutil.copyfile(resume_save,slot)
        load_record = dict(native_save=slot,sha256=digest)
        write_json(out/'resumed.json',dict(turn=start_turn,prior=str(previous.resolve()),save_sha256=digest))
    try:
        if release:release.install()
        if active!=original:replace(staged_path,active)
        if host_active is not None:replace(host_path,host_active)
        if script_active is not None:replace(script_path,script_active)
        session.start(lambda:launch(SimpleNamespace(binary=Path(pins['binary'])),out))
        session.wait_context('MainMenu')
        select_stack(session,out,[pins['packages'][key]['id'] for key in enabled],
                     **rhai5_stack_options(pins,enabled))
        if restore_profile is not None:
            # After a host restart the menu can still have the test stack.
            # Restore the player's pre-interruption profile at shutdown.
            shutil.copyfile(out/'original-preferences.json',out/'preferences-at-restart.json')
            shutil.copyfile(restore_profile,out/'original-preferences.json')
        def eligible():
            if resume_save is not None:
                width,height,_ = load(source/'source.json')['map_signature']
                check = f"""local w,h=Map.GetGridSize();assert(w=={width} and h=={height})
assert(Game.GetCurrentGameTurn()=={start_turn})
for id,leader in pairs({lua({int(k):v for k,v in game['roster'].items()})}) do
 assert(PlayerConfigurations[id]:GetLeaderTypeName()==leader)
end
print('CSC_BENCH_RESUMED')"""
                raw = c.cmd(check,'GameCore_Tuner','verify-resumed-map-and-roster')
                if 'CSC_BENCH_RESUMED' not in raw:
                    return False
                shutil.copyfile(previous/'source.json',out/'source.json')
                return True
            return read_opening(c,out,game['roster'],csc=True,cl=False,ce=ce,speed=game.get('speed','online'))
        # A cold Large CE autosave can spend several minutes rebuilding
        # GameCore state before the UI and tuner respond. Keep waiting on the
        # original load request across both phases, with a bounded deadline.
        load_timeout = 1500 if resume_save is not None and ce and game['size'] == 'large' else 600
        session.load_once(load_record['native_save'],sha256=load_record['sha256'],native_directory=saves,turn=start_turn,
            contexts=('GameCore_Tuner','PlotInfo',context),eligibility=eligible,timeout=load_timeout)
        require(load(source/'source.json')==load(out/'source.json'),'Map or seats differ')
        fork=Path(pins['packages']['ce']['path'])/'Binaries/Win64'/DLL if ce else None
        verify_modules(session,fork,out,pins['core_sha256'])
        # A release uses the main mod's connector, which already carries
        # the two resource-class edges. The old flag stages an experiment
        # and must stay off when running the unmodified connector.
        code=f"local native={lua(mode!='stock')};local advanced={lua(ce)};local deposits={lua(bool(deposit_cues or release or (lite_only and mode=='native')))}\n"+"""
assert((GameInfo.Yields.YIELD_CSC_AI_PLACEMENT~=nil)==native)
assert((CSC_AI_EconomyAdapters~=nil)==advanced)
local edges,materialRules,depositRules=0,0,0
for r in GameInfo.District_Adjacencies() do
 if string.find(r.YieldChangeId,'CSC_AI_QUARTER_',1,true)==1 then edges=edges+1 end
 if string.find(r.YieldChangeId,'CSC_AI_SUPPLIER_',1,true)==1 then materialRules=materialRules+1 end
 if string.find(r.YieldChangeId,'CSC_AI_DEPOSIT_',1,true)==1 then depositRules=depositRules+1 end
end
assert((edges>0)==native and (materialRules>0)==native and (depositRules>0)==deposits)
print('CSC_LIGHT_MODE_OK',edges,tostring(GameConfiguration.GetValue('CSC_ADVANCED_AI_PLANNING')),materialRules,depositRules)
"""
        raw=c.cmd(code,context,'verify-running-treatment')
        require('CSC_LIGHT_MODE_OK' in raw,'Runtime tuning mode differs')
        (out/'mode.txt').write_text(raw,encoding='utf8')
        if workshop_trial and rhai5:
            from rhai5_saved_building_replay import check_preference
            check_preference(user,out,workshop_trial)
        controls=stock_controls(user/'Cache/DebugGameplay.sqlite')
        # Confirm the ordinary AI actually loaded the exact customer-building
        # list generated for this treatment before attributing results to it.
        with closing(sqlite3.connect((user/'Cache/DebugGameplay.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
            if stock_yield_clock:
                from lite_review_clock import verify_extra_yields
                write_json(out/'yield-count.json',verify_extra_yields(db,stock=True))
            if release:release.verify(db,rhai5,read(user/'Logs/Lua.log'))
            if release and not rhai5:
                # Count the actual database channels once at startup. A
                # merged price still needs every authored job attachment
                # and both tiers of each topic's independent switch.
                from rhai5_delivery import SQL as lite_rules
                if b'CREATE TEMP TABLE CSC_ResearchPairs' in release.payload[lite_rules]:
                    from lite_research_pool import channel_report
                    grouped=b"THEN 'RESOURCE_ONLY' ELSE Job END" in release.payload[lite_rules]
                    per_edge=b'CREATE TEMP TABLE CSC_RecoverySignals' not in release.payload[lite_rules]
                    write_json(out/'signal-catalogue.json',channel_report(db,grouped=grouped,per_edge=per_edge))
            # Keep the actual loaded material tags for retrospective placement
            # audits, including optional and multiply mapped resources.
            if (root/'study.json').is_file() and db.execute(
                    "SELECT 1 FROM sqlite_master WHERE name='CSC_QuarterFlowBuildings'").fetchone():
                tags=db.execute("""SELECT DISTINCT q.QuarterKey,t.Type
                    FROM CSC_QuarterFlowBuildings q JOIN TypeTags t
                    ON t.Tag='CLASS_CSC_'||q.QuarterKey||'_BASE'
                    JOIN Resources r ON r.ResourceType=t.Type ORDER BY 1,2""").fetchall()
                write_json(out/'base-tags.json',tags)
            if rhai5:
                # The menu enables the exact Workshop ID. Check that the
                # loaded gameplay database actually contains RHAI5's rows.
                controls['rhai5_yields']=[name for (name,) in db.execute(
                    'SELECT YieldName FROM RHAITags ORDER BY YieldName')]
                require('LOC_YIELD_PLACEMENT_RH_AI' in controls['rhai5_yields'],
                        'RHAI5 placement yield did not load')
                if neutral_quarter_cues or rhai5_early_supply_guard:
                    planner=db.execute("SELECT CAST(Value AS INTEGER) FROM GlobalParameters WHERE Name='RH_DPLAN_ENABLED'").fetchone()
                    require(planner==(1,), 'The RHAI5 direct placement planner must be enabled')
                if rhai5_ready_quarter_cue:
                    amounts=db.execute("""SELECT DISTINCT CAST(Value AS INTEGER) FROM ModifierArguments
                        WHERE Name='Amount' AND (ModifierId GLOB 'CSC_AI_VOC_*__B_*' OR ModifierId GLOB 'CSC_AI_VOC_*__L_*')
                        ORDER BY 1""").fetchall()
                    require(amounts==[(2,),(8,)], 'RHAI5 ready Quarter descriptors did not load')
                    controls['rhai5_ready_quarter_amounts']=amounts
            controls['customer_buildings']=db.execute("""SELECT f.Item,f.Favored,f.Value
                FROM AiLists a JOIN AiFavoredItems f USING(ListType)
                WHERE a.ListType='CSC_AI_FIRST_CUSTOMER_BUILDINGS' AND a.System='Buildings'
                AND a.LeaderType='TRAIT_LEADER_MAJOR_CIV' ORDER BY f.Item""").fetchall()
            controls['supplier_jobs']=db.execute("""SELECT i.ImprovementType,r.AdjacentDistrict,r.YieldChange
                FROM Improvement_Adjacencies i JOIN Adjacency_YieldChanges r ON r.ID=i.YieldChangeId
                WHERE r.ID GLOB 'CSC_AI_SUPPLY_JOB_*' ORDER BY i.ImprovementType,r.AdjacentDistrict""").fetchall()
            if floor_trial:
                if vocabulary:
                    controls['city_switches']=db.execute("""SELECT ModifierType,COUNT(*)
                        FROM Modifiers WHERE ModifierId GLOB 'CSC_AI_VOC_*' GROUP BY ModifierType""").fetchall()
                    require(len(controls['city_switches'])==5,'Incomplete native adjacency vocabulary')
                controls['floor_weights']=db.execute("""SELECT CAST(Value AS INTEGER),COUNT(*)
                    FROM ModifierArguments WHERE Name='Amount' AND
                    (ModifierId GLOB 'CSC_AI_NO_BASE_*' OR ModifierId GLOB 'CSC_AI_PAIR_*__R_*')
                    GROUP BY CAST(Value AS INTEGER) ORDER BY 1""").fetchall()
                weights=dict(controls['floor_weights'])
                penalties=weights.pop(-1,0)
                expected={layout_floor:penalties} if layout_floor else {}
                require(penalties>0 and weights==expected,
                        'Private penalties and relief must cover the same Quarter and terrain combinations')
                if split_relief:
                    rows=db.execute("""SELECT CAST(Value AS INTEGER),COUNT(*) FROM ModifierArguments
                        WHERE Name='Amount' AND (ModifierId GLOB 'CSC_AI_PAIR_*__P_TERRAIN_*'
                        OR ModifierId GLOB 'CSC_AI_PAIR_*__N_TERRAIN_*')
                        GROUP BY CAST(Value AS INTEGER) ORDER BY 1""").fetchall()
                    require(rows==[(-3,penalties),(3,penalties)],'Both terrain signs must cover every Quarter')
            if service_guidance:
                controls['investments']=db.execute("SELECT DISTINCT BuildingType FROM CSC_AI_LightInvestments ORDER BY 1").fetchall()
                controls['strategies']=db.execute("SELECT COUNT(*) FROM StrategyConditions WHERE StringValue GLOB 'CSC_AI_WANT_*'").fetchone()[0]
                extra=db.execute('SELECT COUNT(*) FROM CSC_AI_LiteInvestmentTypes').fetchone()[0] if chain_opportunities else 0
                require(len(controls['investments'])>0 and controls['strategies']==len(controls['investments'])+1+extra,
                        'Missing building or Builder strategy condition')
            if supply_guard:
                controls['supply_guard_rules']=db.execute(
                    "SELECT COUNT(*) FROM Modifiers WHERE ModifierId GLOB 'CSC_AI_GUARD_*'").fetchone()[0]
                expected=f"CSC_LITE_SUPPLY_READY\t{controls['supply_guard_rules']}\t"
                require(controls['supply_guard_rules']>0 and expected in read(user/'Logs/Lua.log'),
                        'Live gameplay did not acknowledge the loaded supplier protection catalogue')
                if working_base_guard or operating_supply_guard:
                    feature_rules = db.execute("""SELECT CAST(a.Value AS INTEGER), CAST(t.Value AS INTEGER), COUNT(*)
                        FROM Modifiers m JOIN ModifierArguments a USING (ModifierId)
                        JOIN ModifierArguments t USING (ModifierId)
                        WHERE m.ModifierType='MODIFIER_CSC_VOC_FEATURE' AND m.ModifierId GLOB 'CSC_AI_GUARD_*__FEATURE_*'
                            AND a.Name='Amount' AND t.Name='TilesRequired'
                        GROUP BY 1,2 ORDER BY 1,2""").fetchall()
                    expected_thresholds = [2,3,4] if operating_supply_guard else [2,3,4,5,6]
                    require(all(amount==-1 and count>0 for amount,_,count in feature_rules)
                            and [t for _,t,_ in feature_rules]==expected_thresholds,
                            'Live database did not load each bounded working Base feature threshold')
                    controls['working_base_feature_rules'] = feature_rules
                if operating_supply_guard:
                    weight = db.execute("""SELECT DefaultValue FROM Yields
                        WHERE YieldType='YIELD_CSC_AI_OPERATING_SUPPLIER'""").fetchone()
                    base_weight = db.execute("""SELECT DefaultValue FROM Yields
                        WHERE YieldType='YIELD_CSC_AI_PLACEMENT'""").fetchone()
                    require(weight and weight[0]==4*base_weight[0]
                            and re.search(r'CSC_LITE_OPERATING_SUPPLY_READY\s+[1-9]\d*',read(user/'Logs/Lua.log')),
                            'Live database and gameplay did not acknowledge the calibrated supplier guard')
                    controls['operating_supply_yield_weight'] = weight[0]
            if selective_jobs:
                jobs=db.execute("""SELECT j.AdjacentDistrict,a.ImprovementType,j.YieldChange
                    FROM Improvement_Adjacencies a JOIN Adjacency_YieldChanges j ON j.ID=a.YieldChangeId
                    WHERE j.ID GLOB 'CSC_AI_SUPPLY_JOB_*' ORDER BY 1,2""").fetchall()
                require({w for _,_,w in jobs}=={1,6},'Unexpected selective supplier weights in the running game')
                controls['selective_jobs']=jobs
            if customer_standing is not None:
                weights=dict(db.execute("""SELECT CAST(Value AS INTEGER), COUNT(*) FROM ModifierArguments
                    WHERE ModifierId GLOB 'CSC_AI_CUSTOMER_HINT_*' AND Name='Amount' GROUP BY 1"""))
                edges=db.execute("""SELECT DISTINCT YieldChange FROM Adjacency_YieldChanges
                    WHERE ID GLOB 'CSC_AI_CUSTOMER_*'""").fetchall()
                require(set(weights)=={1,2,3} and len(set(weights.values()))==1
                        and edges==[(customer_standing,)] and 'CSC_LITE_CUSTOMER_STRENGTH_READY' in read(user/'Logs/Lua.log'),
                        'Live AI Lite customer-site weights differ from the requested trial')
                controls['customer_clue_weights']=weights
                controls['customer_standing']=customer_standing
            if dumbarton_customer_dose:
                weight=db.execute("SELECT DefaultValue FROM Yields WHERE YieldType='YIELD_CSC_AI_CUSTOMER_DOSE'").fetchone()
                rules=db.execute("""SELECT COUNT(*) FROM ModifierArguments
                    WHERE ModifierId GLOB 'CSC_AI_SERVICE_SITE_DOSE_*' AND Name='YieldType'
                    AND Value='YIELD_CSC_AI_CUSTOMER_DOSE'""").fetchone()[0]
                require(weight==(6,) and rules==6,'Live database is missing the isolated Dumbarton strength probe')
                controls['dumbarton_customer_dose']=dict(weight=weight[0],rules=rules)
            if weighted_customer_sites:
                weight=db.execute("SELECT DefaultValue FROM Yields WHERE YieldType='YIELD_CSC_AI_CUSTOMER_SITE'").fetchone()
                rules=db.execute("""SELECT COUNT(*) FROM ModifierArguments
                    WHERE ModifierId GLOB 'CSC_AI_SERVICE_SITE_WEIGHTED_*' AND Name='YieldType'
                    AND Value='YIELD_CSC_AI_CUSTOMER_SITE'""").fetchone()[0]
                require(weight==(6,) and rules>0,'Live database is missing the general weighted site descriptors')
                controls['weighted_customer_sites']=dict(weight=weight[0],rules=rules)
            if retain_base:
                retained=db.execute("""SELECT DISTINCT c.ResourceType,c.YieldChange
                    FROM Resource_YieldChanges c JOIN Resource_Harvests h USING (ResourceType)
                    JOIN TypeTags t ON t.Type=c.ResourceType JOIN CSC_MaterialTransactions m ON m.MaterialClass=t.Tag
                    WHERE c.YieldType='YIELD_CSC_AI_PLACEMENT' AND m.MaterialClass='CLASS_CSC_'||m.QuarterKey||'_BASE'
                    ORDER BY 1""").fetchall()
                require(retained and all(amount==1 for _,amount in retained),'The stock Base retention yield did not load at +1')
                controls['retained_base_resources']=retained
            if producer_value is not None:
                weights=db.execute("""SELECT DISTINCT CAST(Value AS INTEGER) FROM ModifierArguments
                    WHERE ModifierId GLOB 'CSC_AI_READY_BUILDING_*' AND Name='Amount'""").fetchall()
                expected_weights = {(ready_producer_value or producer_value,)}
                if ready_buyer_value is not None:
                    expected_weights.add((ready_buyer_value,))
                require(set(weights)==expected_weights and 'CSC_LITE_READY_PRODUCER_RULES' in read(user/'Logs/Lua.log'),
                        'The stock game did not load the intended producer valuation')
                controls['producer_value']=producer_value
                if ready_producer_value is not None:
                    producer_weights=db.execute("""SELECT DISTINCT CAST(a.Value AS INTEGER)
                        FROM ModifierArguments a JOIN CSC_AI_LightInvestments i
                            ON a.ModifierId='CSC_AI_READY_' || i.BuildingType
                        WHERE a.Name='Amount' AND i.Role='producer' AND i.Stage IN (2, 3)""").fetchall()
                    require(producer_weights==[(ready_producer_value,)],
                            'The city producer value trial did not load the requested amount')
                    controls['ready_producer_value']=ready_producer_value
                if ready_buyer_value is not None:
                    buyer_weights=db.execute("""SELECT DISTINCT CAST(a.Value AS INTEGER)
                        FROM ModifierArguments a JOIN CSC_AI_LightInvestments i
                            ON a.ModifierId='CSC_AI_READY_' || i.BuildingType
                        WHERE a.Name='Amount' AND i.Role='customer' AND i.Stage=2 AND NOT EXISTS (
                            SELECT 1 FROM CSC_AI_LightInvestments p
                            WHERE p.BuildingType=i.BuildingType AND p.Role='producer')""").fetchall()
                    require(buyer_weights==[(ready_buyer_value,)],'The city buyer value trial did not load the requested amount')
                    controls['ready_buyer_value']=ready_buyer_value
                if city_buildings:
                    auto=db.execute("SELECT COUNT(*) FROM DistrictModifiers WHERE ModifierId GLOB 'CSC_AI_READY_BUILDING_*'").fetchone()[0]
                    require(auto==0 and 'CSC_LITE_CITY_BUILDING_RULES' in read(user/'Logs/Lua.log'),
                            'City-local trial still has district attachments or the publisher is missing')
                    controls['city_buildings']=True
        require(bool(controls['customer_buildings'])==customer_buildings,'Customer building control differs')
        require(bool(controls['supplier_jobs'])==(supplier_jobs or service_guidance or lite_release),
                'Supplier job control differs')
        write_json(out/'stock-controls.json',controls)
        if paired_layout or river_cue:
            with closing(sqlite3.connect((user/'Cache/DebugGameplay.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
                rivers=db.execute("SELECT DistrictType FROM District_Adjacencies WHERE YieldChangeId='CSC_AI_TRIAL_RIVER'").fetchall()
                signs=db.execute("""SELECT DISTINCT CAST(Value AS INT) FROM ModifierArguments
                    WHERE ModifierId GLOB 'CSC_AI_PAIR_*' AND Name='Amount' ORDER BY 1""").fetchall()
            require(rivers==([('DISTRICT_CSC_TAILORS_QUARTER',)] if river_cue else []),'Unexpected river trial scope')
            require(signs==([(-2,),(2,)] if paired_layout else []),'Missing or unexpected signed rule definitions')
            write_json(out/'layout-controls.json',dict(rivers=rivers,signs=signs))
        if mode!='stock':
            require(controls['builder_priority']==[(1,10)] and controls['recruiting_city']==[(13,None),(23,None)],
                    'Expected the stock city bindings and the standalone Builder request preference')
        if not (source.parent/'opening-map.json.gz').exists():
            # Geometry is a secondary diagnostic. A failed export should be
            # visible and retryable next arm without discarding a matched game.
            try:
                record_opening_geography(c,source.parent)
            except (ValueError, RuntimeError, OSError, KeyError) as exc:
                write_json(out/'opening-map-error.json',dict(error=str(exc)))
        observers(c,range(1,len(game['roster'])),context=context)
        if observe_chalco_hub:
            scripts = ('city_material_cue_sites.lua','observe_supply_district_sites.lua','observe_chalco_hub.lua')
            query = 'do\n'+'\n'.join(read(HERE/name) for name in scripts)+'\nend'
            raw = c.cmd(query,'PlotInfo','observe-chalco-hub')
            require('CSC_CHALCO_HUB_READY' in raw,'Chalco Hub observer did not register')
        if observe_supplier_reservations or teotihuacan_reference:
            scripts = ('city_material_cue_sites.lua','observe_supply_district_sites.lua','observe_supplier_reservations.lua')
            query = (f'do\nlocal diagnosticSeed={seed}\n'
                     f'local diagnosticNeighboringQuarters={lua(neighboring_service_quarters or meroe_placement_survey)}\n'
                     f'local diagnosticOperatingService={lua(operating_service_customer and not meroe_placement_survey)}\n'
                     f'local diagnosticIndustrialZone={lua(bool(teotihuacan_reference))}\n'
                     f'local diagnosticDumbartonProducer={lua(bool(dumbarton_producer_reference))}\n'
                     +'\n'.join(read(HERE/name) for name in scripts)+'\nend')
            raw = c.cmd(query,'PlotInfo','observe-supplier-reservations')
            require('CSC_SUPPLIER_RESERVATIONS_READY' in raw,'District reservation observer did not register')
        if observe_valladolid_supplier:
            raw = c.cmd('do\n'+read(HERE/'observe_valladolid_supplier.lua')+'\nend',
                        'PlotInfo','observe-valladolid-supplier')
            require('CSC_VALLADOLID_SUPPLIER_READY' in raw,'Valladolid supplier observer did not register')
        if responsive_reviews:
            require('CSC_LITE_RESPONSIVE_REVIEWS_READY' in read(user/'Logs/Lua.log'),
                    'The event-driven review policy did not register in gameplay')
        if service_customer_pattern:
            require('CSC_LITE_SERVICE_CUSTOMER_PATTERN_READY' in read(user/'Logs/Lua.log'),
                    'The native Service customer pattern did not compile in gameplay')
        if operating_service_customer:
            require('CSC_LITE_OPERATING_SERVICE_READY' in read(user/'Logs/Lua.log'),
                    'The operating Service rank did not compile in gameplay')
        if bounded_service_placement:
            require(re.search(r'CSC_LITE_BOUNDED_SERVICE_PLACEMENT_READY\s+[1-9]\d*', read(user/'Logs/Lua.log')),
                    'The bounded Service placement did not register in gameplay')
        if observe_flax_campus:
            # Sample both the type's eligibility and site geometry on each side
            # of Xochicalco's turn-55 submission. The ordinary five-turn
            # handoffs and the installed gameplay package are identical.
            query='do\n'+read(HERE/'city_material_cue_sites.lua')+'\n'+read(HERE/'observe_supply_district_sites.lua')+"""
                local sampled=-1
                function CSC_OBSERVE_FLAX_CAMPUS()
                    local t=Game.GetCurrentGameTurn()
                    if sampled==t then return end
                    if t>=46 and t<=57 then
                        surveySupplyDistrict('DISTRICT_CAMPUS',{{3,'LOC_CITY_NAME_XOCHICALCO',1458}},'CSC_CAMPUS')
                        sampled=t
                    elseif t>=70 and t<=75 then
                        surveyTempleSites()
                        sampled=t
                    end
                end
                Events.TurnBegin.Add(CSC_OBSERVE_FLAX_CAMPUS)
                print('CSC_CAMPUS_SURVEY_READY')
            end"""
            raw=c.cmd(query,'PlotInfo','observe-sole-flax-campus')
            require('CSC_CAMPUS_SURVEY_READY' in raw,'Campus survey did not register')
        if vocabulary and not probe_vocabulary:
            raw=c.cmd(read(HERE/'vocabulary_watch.lua'),'PlotInfo','read-vocabulary-sites')
            require('CSC_VOCAB_WATCH_READY' in raw,'Vocabulary preview observer failed')
        if seed==171124601 and ((paired_layout and end>50) or floor_trial):
            # Read-only follow-up to the short replay. Tenochtitlan's turn-26
            # review favored 675 and its turn-37 foundation occupied 750.
            # UI receipts expose whether these two sites actually competed
            # on owned legal land and how the native private previews ranked.
            c.cmd("""
Events.TurnBegin.Add(function()
 local t=Game.GetCurrentGameTurn()
 if t<24 or t>37 then return end
 local city=CityManager.GetCity(3,65536)
 if not city or city:GetName()~='LOC_CITY_NAME_TENOCHTITLAN' then return end
 local center=Map.GetPlot(city:GetX(),city:GetY())
 local d=GameInfo.Districts.DISTRICT_CSC_TAILORS_QUARTER
 local prefix='CSC_AI_PAIR_ACTIVE_'..d.DistrictType
 for _,i in ipairs({599,675,750}) do
  local plot=Map.GetPlotByIndex(i)
  local owner=Cities.GetPlotPurchaseCity(plot)
  local legal=plot:CanHaveDistrict(d.Index,3,65536)
  local assigned=plot:GetOwner()==3 and owner and owner:GetID()==65536
  print('CSC_PAIR_TENO',t,i,plot:GetOwner(),owner and owner:GetID() or -1,
        assigned and legal==true or false,legal and plot:GetAdjacencyYield(3,65536,d.Index,GameInfo.Yields.YIELD_CSC_AI_PLACEMENT.Index) or '-',
        center:GetProperty(prefix..1) or '-',center:GetProperty(prefix..2) or '-')
 end
end)
""",'PlotInfo','observe-tenochtitlan-competition')
        if no_base_city:
            c.cmd("""Events.DistrictAddedToMap.Add(function(pid,did,cid,x,y,kind)
                print('CSC_NO_BASE_DISTRICT_ADDED',Game.GetCurrentGameTurn(),pid,cid,x,y,kind)
            end)""",context,'record-district-alternatives')
        log_offset=0
        if surviving_observer:
            from surviving_observer import finish, recovery_handoff
            elimination = previous/'observer-eliminated.json'
            if elimination.is_file():
                last_alive = load(elimination)['last_live_turn']
                # Leave the final live turn to the surviving return seat.
                # Defeat can occur inside that turn before control returns.
                handoff = recovery_handoff(start_turn, last_alive)
                if start_turn < handoff < end:
                    c.play(handoff)
                    write_json(out/'observer-recovery-handoff.json', dict(turn=handoff))
            finish(c,c.last_interval_turn,end,out)
        for turn in (() if surviving_observer else range(start_turn-start_turn%5+5,end+1,5)):
            c.play(turn)
            if turn-5 in replay_checkpoints:
                # Keep a few reference positions after the next interval
                # settles their autosaves. No extra save commands or timer
                # pauses during an AI turn. Each receipt binds the opening,
                # native process and contents for subsequent short replays.
                folder=out/'building-replay-saves'
                stamp=turn-5
                start_ns=int(load(out/'launch-bootstrap.json')['time']*1e9)
                saved,=archive_autosave_window(saves,folder,stamp,stamp,start_ns)
                write_json(folder/f'receipt-{stamp}.json',dict(saved,
                    native_owner=load(out/'session-owner.json'),opening_sha256=record['sha256']))
            if observe_chalco_hub and 175<=turn<=185:
                c.cmd('CSC_OBSERVE_CHALCO_HUB()','PlotInfo',f'chalco-handoff-{turn}')
            if observe_supplier_reservations and turn in (45,65,80,85,120,125,130,145,150,165,170,175):
                c.cmd('CSC_OBSERVE_SUPPLIER_RESERVATIONS()','PlotInfo',f'supplier-reservation-handoff-{turn}')
            if teotihuacan_reference and turn in (70,75):
                c.cmd('CSC_OBSERVE_SUPPLIER_RESERVATIONS()','PlotInfo',f'industrial-zone-handoff-{turn}')
            if observe_valladolid_supplier and turn==165:
                c.cmd('CSC_OBSERVE_VALLADOLID_SUPPLIER()','PlotInfo','valladolid-handoff-165')
            if observe_flax_campus and (46<=turn<=57 or 70<=turn<=75):
                # The inactive handoff sometimes precedes the UI TurnBegin
                # callback. Cover the submission date once in either order.
                c.cmd('CSC_OBSERVE_FLAX_CAMPUS()','PlotInfo',f'campus-handoff-{turn}')
            if (producer_value is not None or lite_release) and turn%25==0:
                # Read-only UI sample for the private building-yield experiment.
                # AI_CityBuild and City_BuildQueue separately record the native
                # selection and actual production. The policy never reads this log.
                observer=read(HERE/'observe_ready_producers.lua')
                if rhai5_second_building or lite_release:
                    observer+='\n'+read(HERE/'observe_second_building.lua')
                sample=c.cmd(observer,'PlotInfo',f'read-producer-yields-{turn}')
                require('CSC_READY_YIELDS_END' in sample,'Incomplete producer yield observation')
                if rhai5_second_building or lite_release:
                    require('CSC_SECOND_READY_YIELDS_END' in sample,'Incomplete second building yield observation')
                (out/f'producer-yields-{turn}.txt').write_text(sample,encoding='utf-8')
            if service_guidance or lite_release:
                # A Lua adapter catches faults and hands control back to stock.
                # Stop a diagnostic promptly if it would measure a disabled arm.
                with (user/'Logs/Lua.log').open('rb') as stream:
                    stream.seek(log_offset)
                    recent=stream.read()
                    log_offset=stream.tell()
                require(b'CSC_LOCAL_CUE_FAULT\t' not in recent,'Stock city review fault; inspect the captured Lua log')
            # Keep full-game outcomes free of diagnostic property toggles.
            if paired_layout and end<=50 and turn in (25,50):
                from paired_material_preview import observe
                observe(c,out,turn)
            if probe_no_base and turn%10==0 and not (out/'no-base-preview.json').exists():
                from no_base_preview import observe
                observe(c,out,turn)
            if city_cue_probe and turn>=20 and not (out/'city-cue-result.json').is_file():
                from city_material_cue_probe import observe_city_cue
                observe_city_cue(c,out,range(1,len(game['roster'])),turn,allow_fallback=turn>=end-5)
        if city_cue_probe:
            require((out/'city-cue-result.json').is_file(),'No testable owned material/terrain pair by endpoint')
        # Keep the native save name short even when the experimental arm
        # has a long descriptive directory. The checkpoint helper appends
        # a per-directory identifier to distinguish runs of the same mode.
        if surviving_observer:
            # Core can report the turn before the autosave write finishes.
            deadline=time.monotonic()+120
            auto=saves/'auto'/f'AutoSave_{end:04d}.Civ6Save'
            while time.monotonic()<deadline and (not auto.is_file() or
                    auto.stat().st_mtime < load(out/'launch-bootstrap.json')['time']):
                time.sleep(1)
            keep_endpoint_autosave(out,saves,end,'Final handoff assigned to a surviving player')
        else:
            # An AI turn boundary can be fully observed while the local seat
            # lacks manual-save permission. Keep the native autosave from
            # this launch before rotation, along with the reason for fallback.
            try:
                ck=save_inactive_boundary(c,turn=end,name=f'{save_series}_{seed}_{mode.upper()}_T{end}',
                                          native_directory=saves,archive=out/'endpoint.Civ6Save')
                write_json(out/'checkpoint.json',ck)
            except (SaveFileUnavailable, SavePermissionUnavailable) as error:
                keep_endpoint_autosave(out,saves,end,str(error))
        if end>=200:
            observe_endpoint_trade(c,out)
        if probe_vocabulary:
            from vocabulary_preview import inspect
            inspect(c,out,end)
        if supply_guard and not observe_flax_campus and not observe_valladolid_supplier and (out/'checkpoint.json').is_file():
            # The endpoint is already archived. This reversible zero-turn
            # readback is independent of all qualification decisions and clocks.
            from customer_gate_preview import inspect_supply
            inspect_supply(c,out,end)
    except ObserverEliminated as error:
        # The native game can defeat the observer during a five-turn window.
        # Save up to two measured boundaries before autosaves rotate. The
        # latest live turn may be between boundaries, and a boundary reached
        # just before defeat can have a save but no Service or timing reading.
        eliminated = True
        status = out/'live-status.json'
        live = load(status)['turn'] if status.is_file() else None
        receipts = []
        if live is not None:
            start_ns = int(load(out/'launch-bootstrap.json')['time']*1_000_000_000)
            first = max(1,live-live%5-5)
            receipts = archive_autosave_window(saves,out/'elimination-autosaves',
                                               first,min(end,live+1),start_ns)
        write_json(out/'observer-eliminated.json',dict(last_live_turn=live,reason=str(error),autosaves=receipts))
        raise
    finally:
        try:
            if session.owner is not None and session.owner.poll() is None:
                session.close(restore_preferences=lambda:restore_preferences(c,out) if
                    (out/'original-preferences.json').is_file() else None,menu_timeout=600)
        finally:
            if session.closed:
                shutil.copyfile(user/'Logs/Lua.log',out/'Lua.log')
                # All three qualification arms need the same native queue
                # and contract history to explain supplier and customer gaps.
                # Civ already writes route starts, ends, both city names and
                # ordinary yields. Retain them before the next game resets
                # the log so we can audit customer catchments and imports.
                # The Lua callback can become true again inside Civ's
                # strategy cooldown. Compare readiness with actual adoption,
                # civic and technology choices before attributing an effect.
                for name in ('AI_CityBuild.csv','City_BuildQueue.csv','Game_TradeManager.csv',
                             'AI_Victories.csv','AI_GovtPolicies.csv','AI_Research.csv'):
                    path=user/'Logs'/name
                    if path.is_file():
                        shutil.copyfile(path,out/name)
            if not native_inventory():
                if release:release.restore()
                for path,staged,prior in ((script_path,script_active,script_before),(host_path,host_active,host_before),
                                          (staged_path,active,original)):
                    if staged!=prior:
                        current=path.read_bytes()
                        require(current in (staged,prior),'Installed benchmark input changed during replay: '+str(path))
                        if current!=prior:replace(path,prior)
            if eliminated and (out/'Lua.log').is_file():
                archive_censuses(read(out/'Lua.log'),out)
    if resume_save is not None:
        # Retain both raw segments. The original turn-start census, Service
        # sample and clock cover the saved boundary once. Later observations
        # begin after all passive observers have been installed on reload.
        live_log = out/'Lua.log'
        live_log.rename(out/'resumed-Lua.log')
        tail = read(out/'resumed-Lua.log')
        require(not re.search(r'CSC_GUIDANCE_CLOCK '+str(start_turn)+r' ',tail),
                'Reload repeated the boundary clock; reconcile raw segments')
        live_log.write_text(prefix+tail,encoding='utf-8')
    summarize_finished(out,end,ce,no_base_city,local_material_cues or paired_layout or floor_trial or lite_release)
    if teotihuacan_reference:
        log = read(out/'Lua.log')
        sampled = {int(turn) for turn in re.findall(r'CSC_TEOTIHUACAN_INDUSTRY_CITY\s+(\d+)', log)}
        require(set(range(70,75)) <= sampled, 'Missing Industrial Zone site readbacks around submission')
    if observe_flax_campus:
        archive_site_surveys(out,end)
        if campus_threshold:
            log=read(out/'Lua.log')
            for stamp,value in [(50,1),(62,0)]:
                require(f'CSC_CAMPUS_THRESHOLD_SWITCH\t{stamp}\t131073\t{value}' in log,
                        f'Campus trial failed to switch its city property on turn {stamp}')
    if observe_chalco_hub:
        log = read(out/'Lua.log')
        rows = [line.split('PlotInfo: ',1)[1] for line in log.splitlines()
                if 'PlotInfo: CSC_CHALCO_HUB_' in line]
        dates = {int(row.split('\t')[1]) for row in rows if row.startswith('CSC_CHALCO_HUB_CITY\t')}
        require(set(range(176,184)) <= dates,'Missing Chalco site survey around submission or placement')
        (out/'chalco-hub-sites.tsv').write_text('\n'.join(rows)+'\n',encoding='utf-8')
        if chalco_supplier_threshold:
            require('CSC_CHALCO_HUB_THRESHOLD\t174\t131073\t1' in log,
                    'The Chalco threshold never activated before the historical submission')
    if observe_valladolid_supplier:
        archive_valladolid_supplier(out,user/'Logs'/'UnitOperations.log')
    if supply_guard or release:
        # Keep only the worker operations and planning nodes around confirmed
        # supplier harvests. This runs on closed logs after settings and files
        # have been restored, outside the measured turn window.
        from ai_lite_harvest_records import archive
        archive(out,user/'Logs',set(load(out/'source.json')['original_ai']))
    if responsive_reviews or release:
        from ai_lite_harvest_records import archive_observed_materials
        opening = load(out/'source.json')
        archive_observed_materials(out,user/'Logs/AI_Behavior_Trees.csv',opening['map_signature'][0],
                                   set(opening['original_ai']))
    if selective_jobs:
        prior = out.parent/'lite-verified-supply-t200'
        geography = out.parent/'opening-map.json.gz'
        if (prior/'Lua.log').is_file() and geography.is_file() and load(prior/'source.json') == load(out/'source.json'):
            from ai_lite_harvest_records import archive_prior_tiles
            with gzip.open(geography, 'rt', encoding='utf-8') as stream:
                width = json.load(stream)['width']
            archive_prior_tiles(out,user/'Logs/AI_Behavior_Trees.csv',prior,width,
                                set(load(out/'source.json')['original_ai']))


def archive_valladolid_supplier(out, operations):
    """Keep every observed work turn and Spain's Builder orders in that window."""
    marker = 'PlotInfo: CSC_VALLADOLID_SUPPLIER_'
    rows = [line[line.index(marker)+len('PlotInfo: '):] for line in read(out/'Lua.log').splitlines()
            if marker in line]
    plots_by_turn = {}
    for row in rows:
        fields = row.split('\t')
        if fields[0] == 'CSC_VALLADOLID_SUPPLIER_TILE':
            plots_by_turn.setdefault(int(fields[1]), set()).add(int(fields[2]))
    require(all(plots_by_turn.get(turn)=={2323,2397} for turn in range(117,166)),
            'Missing Valladolid supplier observations around either pillage or reassignment')
    (out/'valladolid-supplier.tsv').write_text('\n'.join(rows)+'\n',encoding='utf-8')
    with operations.open(encoding='utf-8-sig',errors='replace') as source, \
            (out/'valladolid-builder-operations.csv').open('w',encoding='utf-8') as dest:
        dest.write(source.readline())
        for line in source:
            fields = line.split(',',4)
            if (len(fields)==5 and fields[0].strip().isdigit() and 117<=int(fields[0])<=165
                    and fields[2].strip()=='4' and fields[3].strip().startswith('UNIT_BUILDER (')):
                dest.write(line)


def archive_site_surveys(out,end):
    """Recover the read-only surveys from the retained log, including after a later diagnostic failure."""
    log=read(out/'Lua.log').splitlines()
    for district,dates in [('CAMPUS',{47,54,55,56}),('TEMPLE',{72,73})]:
        if min(dates)>end:
            continue
        marker='CSC_'+district+'_'
        rows=[line.split('PlotInfo: ',1)[1] for line in log if 'PlotInfo: '+marker in line]
        observed={int(row.split('\t')[1]) for row in rows if row.startswith(marker+'CITY\t')}
        require(dates<=observed,f'Missing {district} alternatives around the recorded submission')
        (out/(district.lower()+'-sites.tsv')).write_text('\n'.join(rows)+'\n',encoding='utf-8')


def keep_endpoint_autosave(out,saves,end,reason):
    start_ns=int(load(out/'launch-bootstrap.json')['time']*1_000_000_000)
    receipt,=archive_autosave_window(saves,out/'endpoint-autosave',end,end,start_ns)
    require(receipt['status']=='archived','Current game has no matching endpoint autosave')
    # Keep a permanent Load Game entry even when the inactive observer can
    # only obtain the turn-boundary autosave. Civ rotates its auto directory.
    archive=Path(receipt['archive'])
    destination=saves/f'CSC_{out.parent.name}_T{end}_{receipt["sha256"][:12]}.Civ6Save'
    if not destination.exists():
        shutil.copy2(archive,destination)
    require(sha(destination)==receipt['sha256'],'Load Game copy differs from archived endpoint')
    write_json(out/'endpoint-autosave.json',dict(receipt=receipt,manual_save=reason,native_save=str(destination)))


def summarize_finished(out,end,ce,no_base_city,local_material_cues):
    """Validate the retained observations, including after a late save failure."""
    log=read(out/'Lua.log')
    if no_base_city:
        require('CSC_NO_BASE_INSTALLED' in log and 'CSC_NO_BASE_REVIEW' in log
                and not any('Runtime Error' in line and any(k in line for k in ('CSC_AI_BakersGameplay','CSC_AI_Lite')) for line in log.splitlines()),
                'City opportunity review failed to run cleanly')
    require('CSC_MILESTONE_SERVICE_FAULT' not in log and 'CSC_QUARTER_WATCH_FAULT' not in log,'Observer fault')
    if local_material_cues:
        require('CSC_LOCAL_CUE_INSTALLED' in log and 'CSC_LOCAL_CUE_REVIEW' in log and
                'CSC_LOCAL_CUE_FAULT' not in log,'Local material guidance failed or missed every city review')
    require(set(archive_censuses(log,out))==set(range(25,end+1,25)),'Incomplete physical census')
    # The final gameplay census can arrive while the UI is still on the
    # preceding turn. Preserve the measured prefix when that exact gameplay
    # endpoint has a native autosave. Interior clock gaps remain errors.
    timing_end=end
    if (out/'endpoint-autosave.json').exists() and not re.search(r'CSC_GUIDANCE_CLOCK\s+'+str(end)+r'\s+',log):
        timing_end=end-1
    times,excluded,direct=observed_turns(out,timing_end,2)
    require(bool(direct['published_packets'])==ce,'Unexpected advanced publications')
    write_json(out/'measured.json',dict(clean=times,direct=direct['publisher_wall'],last_ui_clock=timing_end,
        excluded={t:sorted(v) for t,v in excluded.items()}))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path);p.add_argument('seed',type=int)
    p.add_argument('mode',choices=['prepare','verify-off','prepare-advanced','native','stock','advanced'])
    p.add_argument('--ce-opening',action='store_true',help='Use the separately verified same-seed CE opening')
    p.add_argument('--deposit-cues',action='store_true',help='Test the undeveloped-resource class cue on this seed')
    p.add_argument('--customer-buildings',action='store_true',help='Test the stock preference for first customer buildings')
    p.add_argument('--supplier-jobs',action='store_true',help='Test stock Builder improvement values next to a Quarter')
    p.add_argument('--city-cue-probe',action='store_true',help='Inspect a city-specific stock adjacency in a disposable replay')
    p.add_argument('--local-material-cues',action='store_true',help='Run bounded city-specific material guidance from CSC')
    p.add_argument('--as-installed',action='store_true',help='Verify the installed release against source and leave its files untouched; other flags describe expected controls')
    p.add_argument('--no-base-city',action='store_true',help='Stage the city opportunity trial over the verified ordinary release')
    p.add_argument('--paired-layout',action='store_true',help='Test one or two signed terrain cues per city')
    p.add_argument('--layout-floor',type=int,choices=(0,6,8,10),help='Default penalty with this private terrain relief on distinguishable supplied sites (zero for penalty only)')
    p.add_argument('--frontier',action='store_true',help='Reject proxies that reward weak legal frontier footprints; refresh after ownership changes')
    p.add_argument('--release-ambiguous-floor',action='store_true',help='Use ordinary scores if a supplied owned site has no safe terrain cue')
    p.add_argument('--record-layouts',action='store_true',help='Record the legal site geometry for offline cue comparisons')
    p.add_argument('--split-relief',action='store_true',help='Try two smaller terrain cues when the single cue fails')
    p.add_argument('--third-relief',action='store_true',help='Try a third terrain term when two cannot isolate a supplied site')
    p.add_argument('--vocabulary',action='store_true',help='Use the full catalogue of native city-switchable spatial clues')
    p.add_argument('--probe-vocabulary',action='store_true',help='Test native preview changes after the endpoint save')
    p.add_argument('--service-guidance',action='store_true',help='Add city-specific customer hints, supplier jobs and chain investment strategies')
    p.add_argument('--chain-opportunities',action='store_true',help='Test AI Lite demand for investments that can open a supplied chain')
    p.add_argument('--supply-guard',action='store_true',help='Test finite private district penalties on a last local supplier')
    p.add_argument('--river-cue',action='store_true',help='Test the fixed private river cue separately')
    p.add_argument('--probe-no-base',action='store_true',help='Toggle and restore one active gate for an intra-turn native readback')
    p.add_argument('--observe-no-base',action='store_true',help='Run the identical opportunity review with its scoring action disabled')
    p.add_argument('--operating-customer',action='store_true',help='Rank supplied sites near an already functioning mapped buyer')
    p.add_argument('--customer-standing',type=int,choices=(0,1,2),help='Standing private customer adjacency, with zero for dynamic clues only')
    p.add_argument('--producer-value',type=int,choices=(0,4),help='Private valuation of the next producer for an existing exchange')
    p.add_argument('--selective-jobs',action='store_true',help='Raise resource-bound supplier job adjacency from two to six')
    p.add_argument('--city-buildings',action='store_true',help='Attach producer and Stage 2 buyer adjustments only to real eligible cities')
    p.add_argument('--ready-buyer-value',type=int,choices=(8,12),help='Increase city-local value for an eligible Stage 2 buyer')
    p.add_argument('--ready-producer-value',type=int,choices=(12,),help='Test a stronger legal producer offer with pinned RHAI5')
    p.add_argument('--neutral-quarter-cues',action='store_true',help='Test Quarter cues with no net positive site bonus')
    p.add_argument('--rhai5-ready-quarter-cue',action='store_true',help='Allow at most +2 extra private adjacency beside a functioning mapped buyer')
    p.add_argument('--rhai5-early-supply-guard',action='store_true',help='Prepare isolated supplier protection before the RHAI5 foundation decision')
    p.add_argument('--rhai5-prospective-quarter-cue',action='store_true',help='Also allow a working Base and mapped host footprint to qualify for the bounded cue')
    p.add_argument('--rhai5-material-cluster-cue',action='store_true',help='Test a capped +6 cue for a supplied layout with a credible mapped customer')
    p.add_argument('--rhai5-established-customer',action='store_true',help='Also qualify one Base beside an existing mapped customer district beyond the City Center')
    p.add_argument('--rhai5-second-building',action='store_true',help='Let a viable producer and a customer building compete in the same RHAI5 city')
    p.add_argument('--rhai5',action='store_true',help='Use the pinned RHAI5 package in the study')
    p.add_argument('--retain-base',action='store_true',help='Test a one-point private retained yield on harvestable Base materials')
    p.add_argument('--observe-flax-campus',action='store_true',help='Read all Campus alternatives around the historical Xochicalco bid')
    p.add_argument('--campus-threshold',action='store_true',help='Test a bounded six-Plains cue before the historical Campus contract')
    p.add_argument('--responsive-reviews',action='store_true',help='Bring forward city reviews after a relevant local change')
    p.add_argument('--cue-cache',action='store_true',help='Reuse identical stock vocabulary searches without changing policy')
    p.add_argument('--tile-facts-cache',action='store_true',help='Read a map tile once per city geometry survey')
    p.add_argument('--coalesce-growth-reviews',action='store_true',help='Coalesce recent growth-only reviews when the city has the same district capacity')
    p.add_argument('--redundant-base',action='store_true',help='Prefer two Base deposits beside an existing mapped customer')
    p.add_argument('--observe-chalco-hub',action='store_true',help='Read all Chalco Hub alternatives around contract 3950')
    p.add_argument('--chalco-supplier-threshold',action='store_true',help='Test a native six-Plains supplier guard at Chalco')
    p.add_argument('--customer-guard-threshold',action='store_true',help='Use mapped supplier-preserving alternatives to select a native guard threshold')
    p.add_argument('--observe-valladolid-supplier',action='store_true',help='Observe Valladolid supplier repair and Builder orders')
    reference=p.add_mutually_exclusive_group()
    reference.add_argument('--lite-reference',type=Path,metavar='PROTOCOL',
                           help='Pin the ordinary Lite policy for a full-game comparison')
    reference.add_argument('--observe-supplier-reservations',type=Path,metavar='PROTOCOL',
                           help='Pin the original Lite replay and read district alternatives at recorded reservations')
    p.add_argument('--working-base-guard',action='store_true',
                   help='Screen a one-point feature guard for the last working Base of a completed Quarter')
    p.add_argument('--service-customer-pattern',action='store_true',
                   help='Screen bounded signed cues for an ordinary district that can host a CSC Service')
    p.add_argument('--neighboring-service-quarters',action='store_true',
                   help='Allow a buyer site to link to a completed Quarter in another city of the same player')
    p.add_argument('--dumbarton-customer-dose',action='store_true',
                   help='Test one stronger site cue on Dumbarton’s pre-contract geometry')
    p.add_argument('--operating-service-customer',action='store_true',
                   help='Prefer supplied Quarter sites beside an operating non-City Center Service customer')
    p.add_argument('--linked-customer-sites',action='store_true',
                   help='Allow a bounded clue to reward several equally qualified Service sites when one cannot be isolated')
    p.add_argument('--weighted-customer-sites',action='store_true',
                   help='Allow the proven weighted signal when a mature supplier has an exactly isolated customer site')
    p.add_argument('--customer-clue-limit',type=int,choices=(2,3),
                   help='Try one more-ready signed customer site per review with up to this many clues')
    p.add_argument('--resume-save', type=Path, help='Continue from a measured checkpoint with identical policy hashes')
    p.add_argument('--surviving-observer', action='store_true',
                   help='Return control to a surviving player at the endpoint after resuming')
    p.add_argument('--observe-teotihuacan-industry', type=Path, metavar='PROTOCOL',
                   help='Read Industrial Zone alternatives through turn 75 using the exact weighted benchmark policy')
    p.add_argument('--teotihuacan-material-guard', action='store_true',
                   help='Test two isolated native deductions on the Rice and Flax footprints in that survey')
    p.add_argument('--dumbarton-workshop-timing', type=Path, metavar='PROTOCOL',
                   help='Advance the same Workshop yield before Temple completion in the recorded Dumbarton replay')
    p.add_argument('--dumbarton-workshop-lead', type=int, choices=(1,2,4), default=1,
                   help='Signal the Workshop at this many confirmed turns left on the committed Temple')
    p.add_argument('--dumbarton-workshop-value', type=int, choices=(4,12), default=4,
                   help='Compare the scoped Workshop signal at this many private yield units')
    p.add_argument('--operating-supply-guard', action='store_true',
                   help='Protect materials that are supporting an operating Service before district reservation')
    p.add_argument('--allow-weaker-supplier-guard-matches', action='store_true',
                   help='Allow a supplier clue to reach strictly weaker native sites while leaving an equally good site clear')
    p.add_argument('--bounded-service-placement', action='store_true',
                   help='Guide both Service build orders using the ordinary native site cue')
    p.add_argument('--end',type=int,default=250);p.add_argument('--label')
    a=p.parse_args();replay(a.root,a.seed,a.mode,a.end,a.label,a.ce_opening,a.deposit_cues,a.customer_buildings,
                           a.supplier_jobs,a.city_cue_probe,a.local_material_cues,a.as_installed,a.no_base_city,a.probe_no_base,
                           a.observe_no_base,a.paired_layout,a.river_cue,a.layout_floor,a.frontier,a.release_ambiguous_floor,
                           a.record_layouts,a.split_relief,a.third_relief,a.vocabulary,a.probe_vocabulary,a.service_guidance,a.chain_opportunities,a.supply_guard,a.operating_customer,a.customer_standing,a.producer_value,a.selective_jobs,a.city_buildings,a.observe_flax_campus,a.responsive_reviews,a.campus_threshold,
                           cue_cache=a.cue_cache,redundant_base=a.redundant_base,observe_chalco_hub=a.observe_chalco_hub,
                           observe_valladolid_supplier=a.observe_valladolid_supplier,tile_facts_cache=a.tile_facts_cache,
                           chalco_supplier_threshold=a.chalco_supplier_threshold,coalesce_growth_reviews=a.coalesce_growth_reviews,
                           customer_guard_threshold=a.customer_guard_threshold,ready_buyer_value=a.ready_buyer_value,
                           retain_base=a.retain_base,lite_reference=a.lite_reference or a.observe_supplier_reservations,
                           observe_supplier_reservations=a.observe_supplier_reservations is not None,
                           working_base_guard=a.working_base_guard,service_customer_pattern=a.service_customer_pattern,
                           neighboring_service_quarters=a.neighboring_service_quarters,
                           dumbarton_customer_dose=a.dumbarton_customer_dose,
                           operating_service_customer=a.operating_service_customer,linked_customer_sites=a.linked_customer_sites,
                           weighted_customer_sites=a.weighted_customer_sites,resume_save=a.resume_save,
                           surviving_observer=a.surviving_observer,teotihuacan_reference=a.observe_teotihuacan_industry,
                           teotihuacan_material_guard=a.teotihuacan_material_guard,
                           dumbarton_producer_reference=a.dumbarton_workshop_timing,
                           dumbarton_workshop_lead=a.dumbarton_workshop_lead,
                           dumbarton_workshop_value=a.dumbarton_workshop_value,
                           operating_supply_guard=a.operating_supply_guard,
                           bounded_service_placement=a.bounded_service_placement,
                           allow_weaker_guard_matches=a.allow_weaker_supplier_guard_matches,
                           customer_clue_limit=a.customer_clue_limit,rhai5=a.rhai5,
                           ready_producer_value=a.ready_producer_value,neutral_quarter_cues=a.neutral_quarter_cues,
                           rhai5_ready_quarter_cue=a.rhai5_ready_quarter_cue,
                           rhai5_early_supply_guard=a.rhai5_early_supply_guard,
                           rhai5_prospective_quarter_cue=a.rhai5_prospective_quarter_cue,
                           rhai5_material_cluster_cue=a.rhai5_material_cluster_cue,
                           rhai5_established_customer=a.rhai5_established_customer,rhai5_second_building=a.rhai5_second_building)
