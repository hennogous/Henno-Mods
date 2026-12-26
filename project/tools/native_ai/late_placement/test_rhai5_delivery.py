"""Check packaging and mode isolation before a real ModInUse replay."""
from itertools import product
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

from lupa.lua51 import LuaRuntime

import rhai5_delivery as delivery
from driver import HERE, ROOT


def accepted(gate, active, advanced):
    for criterion in gate:
        if criterion.tag=='ModInUse':
            if (criterion.text in active)==(criterion.get('inverse')=='1'):
                return False
        else:
            assert criterion.tag=='ConfigurationValueMatches'
            assert criterion.findtext('ConfigurationId')=='CSC_ADVANCED_AI_PLANNING'
            assert criterion.findtext('Group')=='Game'
            if str(advanced)!=criterion.findtext('Value'):
                return False
    return True


class DeliveryTest(unittest.TestCase):
    def test_pinned_replay_verifies_sql_lua_selector_and_manifest(self):
        with TemporaryDirectory() as name:
            root=Path(name)
            hashes={}
            for key in (*delivery.FILES,delivery.MANIFEST):
                path=root/'lite-release'/key
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(key.encode())
                hashes[key]=sha256(path.read_bytes()).hexdigest()
            self.assertEqual(set(delivery.recorded_profile(root,hashes)),set(hashes))
            for key in hashes:
                with self.assertRaisesRegex(RuntimeError,'opening package changed'):
                    delivery.recorded_profile(root,{**hashes,key:'stale'})
            with self.assertRaisesRegex(RuntimeError,'Incomplete'):
                delivery.recorded_profile(root,{delivery.LUA:hashes[delivery.LUA]})

    @classmethod
    def setUpClass(cls):
        cls.original=f"""<Mod id="{delivery.CSC}">
            <ActionCriteria><Criteria id="BASE"/></ActionCriteria>
            <InGameActions>
            <UpdateDatabase id="connector"><Properties><LoadOrder>800011</LoadOrder></Properties>
            <File>{delivery.CONNECTOR}</File></UpdateDatabase>
            <AddGameplayScripts id="main"><Properties><LoadOrder>999991</LoadOrder></Properties>
            <File>{delivery.ENTRY}</File></AddGameplayScripts>
            </InGameActions><Files/></Mod>""".encode()
        cls.overlay=delivery.package(cls.original)
        cls.mod=ET.fromstring(cls.overlay[delivery.MANIFEST])

    def test_sql_and_gameplay_have_the_same_exclusive_gate(self):
        modes=(delivery.RHAI5,delivery.DEV_CE,delivery.TEST_CE)
        gates={g.get('id'):g for g in self.mod.find('ActionCriteria')}
        for flags in product((0,1),repeat=3):
            active={k for k,flag in zip(modes,flags) if flag}
            for advanced in (None,0,1):
                lite=not any(flags[1:]) or advanced==0
                files=[a.findtext('File') for a in self.mod.find('InGameActions')
                       if not a.findtext('Criteria') or accepted(gates[a.findtext('Criteria')],active,advanced)]
                extra=[delivery.SQL,delivery.LUA] if lite else []
                if lite and delivery.RHAI5 in active:
                    extra.insert(0,delivery.MARKER)
                self.assertEqual(files,[delivery.CONNECTOR,*extra,delivery.ENTRY],(flags,advanced))
        self.assertEqual([f.text for f in self.mod.find('Files')],list(delivery.FILES))
        with self.assertRaises(RuntimeError):
            delivery.package(self.overlay[delivery.MANIFEST])

    def test_listener_requires_single_player_and_an_active_profile(self):
        vm=LuaRuntime()
        vm.execute("""
            GameConfiguration={IsAnyMultiplayer=function()return mp end,IsHotseat=function()return hot end}
            GameInfo={CSC_AI_LiteProfile=function()
                local sent=false
                return function()
                    if not sent and profile~=nil then sent=true;return {Workshop=profile} end
                end
            end,CSC_AI_LightInvestments={},CSC_AI_LightSupply={}}
            print=function()end
        """)
        entry=self.overlay[delivery.LUA].decode().split('local traceLite =',1)[0]
        probe=vm.compile(entry+'\nreturn true')
        for mp,hot,profile in product((False,True),(False,True),(None,0,1,2)):
            vm.globals().mp=mp
            vm.globals().hot=hot
            vm.globals().profile=profile
            self.assertEqual(bool(probe()),profile in (0,1) and not mp and not hot)
        vm.execute('mp=false;hot=false;profile=1;GameConfiguration.IsHotseat=nil')
        self.assertTrue(probe())
        vm.execute('mp=true')
        self.assertFalse(probe())
        vm.execute('mp=false;GameInfo.CSC_AI_LightSupply=nil')
        self.assertFalse(probe())
        self.assertIn(b'servicePolicy.deferFirstReview=true',self.overlay[delivery.LUA])
        self.assertIn(b'if disabled or not singlePlayer() then return end',self.overlay[delivery.LUA])
        self.assertIn(b'not servicePolicy.isSinglePlayer()',self.overlay[delivery.LUA])

    def test_profile_is_general_gameplay_code_and_compiles_without_ce(self):
        script=self.overlay[delivery.LUA]
        LuaRuntime().compile(script)
        for forbidden in (b'CE_AIDistrict',b'FireTuner',b'CSC_HANDOFF_INSTALLED',b'CSC_BUILDING_COMPETITION',
                          b'81226097',b'51226097',b'101226097',b'CreateIncompleteDistrict'):
            self.assertNotIn(forbidden,script)
        self.assertNotIn(b'serviceCustomerTrial',script)
        self.assertNotIn(b'solveDumbartonDose',script)
        self.assertIn(b'local traceLite = false',script)
        traced=delivery.package(self.original,trace=True)
        self.assertEqual(traced[delivery.LUA],script.replace(b'local traceLite = false',b'local traceLite = true'))
        self.assertIn(b'CSC_LITE_RESPONSIVE_REVIEWS_READY',script)
        self.assertIn(b'CSC_AI_RH_FIRST_PRODUCERS',self.overlay[delivery.SQL])
        self.assertNotIn(b'CSC_AI_RH_FIRST_BUYERS',self.overlay[delivery.SQL])

    def paired_fixture(self):
        fixture=(HERE/'test_rhai5_city_forecasts.lua').read_text(encoding='utf8')
        lua=self.overlay[delivery.LUA].decode()
        dispatch=lua[lua.index('local function reviewIndustry('):lua.index('local function reviewCustomerSites(')]
        offers=lua[lua.index('-- Local building forecasts for both Lite profiles.'):
                   lua.index("-- RHAI5's own aged-foundation preference")]
        return fixture,dispatch+'\n_G.reviewIndustry=reviewIndustry\n'+offers

    def test_mixed_stage_unique_producer_and_city_capture(self):
        fixture,body=self.paired_fixture()
        vm=LuaRuntime()
        # A registered Market rule still needs a stage-matched exchange
        # to prepare the buyer. An operating Market can request this Mill.
        vm.execute(fixture+"""
            GameInfo.CSC_BuildingTransactions=values({link('Mill','Market')})
        """+body)
        self.assertEqual(vm.eval('exercise(0,false,false)'),'-/-')
        self.assertEqual(vm.eval('exercise(2048,false,false)'),'Mill/-')
        vm=LuaRuntime()
        vm.execute(fixture+"""
            GameInfo.BuildingReplaces=values({
                {ReplacesBuildingType='OrdinaryBuyer',CivUniqueBuildingType='Buyer'},
                {ReplacesBuildingType='ParentMill',CivUniqueBuildingType='Mill'}})
            GameInfo.Buildings.ParentMill=makeKind(8,'ParentMill')
            GameInfo.CSC_BuildingTransactions=values({link('ParentMill','OrdinaryBuyer')})
        """+body)
        self.assertEqual(vm.eval('exercise(1024,false,false)'),'Mill/-')
        self.assertEqual(vm.eval('exercise(0,false,false)'),'Mill/Buyer')
        vm.execute("""
            servicePolicy.clearBuildings(towns[1],plots[0])
            assert(not plots[0].CSC_AI_LITE_READY_BUILDING)
            assert(not plots[0].CSC_AI_LITE_SECOND_READY_BUILDING)
            assert(plots[0].CSC_AI_READY_Mill==0 and plots[0].CSC_AI_READY_Buyer==0)
        """)
        self.assertEqual(vm.eval('exercise(0,false,false)'),'Mill/Buyer')

    def test_paired_decisions_preserve_closers_in_both_review_orders(self):
        # Compare the shared selector with the exact graded benchmark.
        # The mock varies both cities, their
        # districts, alternative ownership, damage and legal build states.
        fixture,actual_source=self.paired_fixture()
        def policy(body, historical=False):
            vm=LuaRuntime()
            gate="""local base=canCityProduce
                    function canCityProduce(ui,snapshot,pid,cid,hash)
                        return hash~=GameInfo.Buildings.Market.Hash and base(ui,snapshot,pid,cid,hash)
                    end""" if historical else ''
            vm.execute(fixture+'\n'+gate+'\n'+body)
            return vm.eval('exercise')
        def module(name):
            return (HERE/('ai_lite_'+name+'.lua')).read_text(encoding='utf8')
        benchmark=policy('\n'.join((module('producer_value'),module('city_building_value'),
                                  module('rhai5_second_building'),module('rhai5_close_trade'),
                                  'servicePolicy.prepareBeforeCompletion=true',
                                  module('rhai5_paired_start'))),historical=True)
        # Compare all pre-existing offers with the new buyer ineligible.
        # Then admit the Market and compare both city iteration orders.
        actual=policy(actual_source,historical=True)
        extended=policy(actual_source)
        # Odd stride over 18 Boolean inputs. No random state is shared with
        # other tests. Include the original empty and completely blocked cases.
        # Keep the historical comparison strict. In these fixtures the
        # handoff can fill a spare slot with a prerequisite or a second
        # direct buyer. Two preparation ties can follow the existing
        # project or the producer with a working partner.
        changes={
            ('Shop:2/-:0','Shop:2/Mill:1'), ('Light:2/-:0','Light:2/Mill:1'),
            ('Buyer:2/-:0','Light:2/Buyer:2'), ('Buyer:1/-:0','Light:1/-:0'),
            ('Mill:1/Buyer:1','Mill:1/Shop:1'),
        }
        for mask in [0,2**18-1]+[i*31337 % 2**18 for i in range(1,8192)]:
            for neighbor in (False,True):
                expected=benchmark(mask,neighbor,False,True)
                observed=actual(mask,neighbor,False,True)
                self.assertEqual(observed,actual(mask,neighbor,True,True))
                if observed!=expected:
                    self.assertIn((expected,observed),changes,(mask,neighbor))
                self.assertEqual(extended(mask,neighbor,False,True),extended(mask,neighbor,True,True))

    def test_main_project_ships_only_native_lite(self):
        # The overlay above belongs to pre-Lite builds. New builds use one
        # unconditional pair of actions and one Workshop-only marker.
        sys.path.insert(0,str(ROOT/'project/tools/modbuddy'))
        try:
            import civ6proj_actions as actions
        finally:
            sys.path.pop(0)
        project=actions.default_project_path()
        blocks=json.loads(actions.read_text(actions.default_json_path()))['blocks']
        self.assertEqual(actions.export_json(project)['blocks'],blocks)
        entries=blocks['inGameActions']
        gates={g['attributes']['id']:g['children'] for g in blocks['actionCriteria']}
        self.assertEqual(gates['ModSupport_RHAI5'],[dict(tag='ModInUse',text=delivery.RHAI5)])
        self.assertFalse(any(k.startswith('CSC_Lite_') for k in gates))
        rows=[(a['type'],a['files'],int(a['properties']['LoadOrder']),a.get('criteria',[]))
              for a in entries if any(f in (*delivery.FILES,delivery.CONNECTOR) for f in a.get('files',[]))]
        self.assertEqual(rows,[
            ('UpdateDatabase',[delivery.CONNECTOR],800011,[]),
            ('UpdateDatabase',[delivery.MARKER],800012,['ModSupport_RHAI5']),
            ('UpdateDatabase',[delivery.SQL],800013,[]),
            ('AddGameplayScripts',[delivery.LUA],999990,[])])
        content=[e.get('Include').replace(chr(92),'/') for e in ET.parse(project).iter()
                 if e.tag.split('}')[-1]=='Content']
        self.assertEqual([f for f in content if f.startswith('Lua_UI/AI/')],[delivery.LUA])
        for name in delivery.FILES:
            self.assertEqual(content.count(name),1)
            self.assertEqual((ROOT/'Civ Supply Chains'/name).read_bytes(),self.overlay[name])
        for path in ('Settings.xml','Settings_Text.xml'):
            self.assertNotIn('CSC_ADVANCED_AI_PLANNING',(ROOT/'Civ Supply Chains/Settings'/path).read_text())
        from lite_load_study import guidance_off
        game=actions.xml_blocks_from_json({'blocks':blocks})['inGameActions']
        control=ET.fromstring(guidance_off(f'<Mod id="{delivery.CSC}">{game}</Mod>'))
        self.assertFalse(any(f.text in (*delivery.FILES,delivery.CONNECTOR) for f in control.iter('File')))
        self.assertTrue(any(f.text=='Data/CSC_Q_BAKERS.sql' for f in control.iter('File')))

    def test_catalogue_is_available_without_full(self):
        script=self.overlay[delivery.LUA].decode()
        self.assertNotIn("include('CSC_AI_",script)
        body=script[script.index('local CSC_AI_EconomyFacts={}'):
                    script.index('-- Local building forecasts for both Lite profiles.')]
        vm=LuaRuntime()
        self.assertTrue(vm.execute('GameInfo={}\n'+body+
            'return next(CSC_AI_EconomyFacts.ServiceCatalogue().byService)==nil'))

    def test_city_forecast_rules_match_the_replay_with_shared_buyers(self):
        # The packaged SQL emits final amounts directly. Reproduce the old
        # staged overrides and compare every requirement and modifier row.
        def records(body):
            db=sqlite3.connect(':memory:')
            self.addCleanup(db.close)
            db.executescript("""
                CREATE TABLE CSC_AI_LightInvestments(BuildingType,DistrictType,Role,Stage);
                CREATE TEMP TABLE CSC_AI_LiteProfile(Workshop);
                INSERT INTO CSC_AI_LiteProfile VALUES (1);
                INSERT INTO CSC_AI_LightInvestments VALUES
                    ('MILL','Q','producer',2),('SHOP','Q','producer',3),('OTHER','Q','producer',4),
                    ('BUY','D','customer',2),('BUY','D','customer',2),('LATE','D','customer',3);
                CREATE TABLE Requirements(RequirementId PRIMARY KEY,RequirementType,Inverse);
                CREATE TABLE RequirementArguments(RequirementId,Name,Value);
                CREATE TABLE RequirementSets(RequirementSetId PRIMARY KEY,RequirementSetType);
                CREATE TABLE RequirementSetRequirements(RequirementSetId,RequirementId);
                CREATE TABLE Modifiers(ModifierId PRIMARY KEY,ModifierType,OwnerRequirementSetId);
                CREATE TABLE ModifierArguments(ModifierId,Name,Value);
                CREATE TABLE DistrictModifiers(DistrictType,ModifierId);
            """)
            db.execute("CREATE TEMP TABLE CSC_AI_LiteBuyerSteps(Buyer,Parent)")
            live=self.overlay[delivery.SQL].decode()
            db.executescript(live[live.index('CREATE TEMP TABLE CSC_AI_PairedInvestments'):
                                  live.index('CREATE TABLE CSC_AI_LiteBuyerSteps AS')])
            db.executescript(body)
            return {name:sorted(db.execute('SELECT * FROM '+name)) for name, in
                    db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        reference=records('CREATE TEMP TABLE CSC_AI_LiteCityBuildingTrial(Enabled);'
                          'INSERT INTO CSC_AI_LiteCityBuildingTrial VALUES(1);\n'+
                          (HERE/'ai_lite_producer_value.sql').read_text()+
                          delivery.lite.ready_buyer_sql(48).decode()+delivery.lite.ready_producer_sql(48).decode()+
                          (HERE/'ai_lite_rhai5_close_trade.sql').read_text(encoding='utf8'))
        rules=self.overlay[delivery.SQL].decode()
        start=rules.index('CREATE TEMP TABLE CSC_AI_LiteProducerRules')
        end=rules.index('DROP TABLE CSC_AI_LiteClosingRules;',start)
        # A Stage 3 buyer now gets the same two private forecast bands,
        # expiry gate and human exclusion as the replay's Stage 2 buyer.
        for table, rows in reference.items():
            if table=='CSC_AI_LightInvestments':
                continue
            related=[row for row in rows if any(isinstance(v,str) and 'CSC_AI_' in v and '_BUY' in v for v in row)]
            rows.extend(tuple(v.replace('_BUY','_LATE') if isinstance(v,str) and '_BUY' in v
                              else 'LATE' if v=='BUY' else v for v in row) for row in related)
            rows.sort()
        # Both published grades now remain available while a mapped
        # building is pillaged. Repeated links share a single argument.
        reference['RequirementArguments'].extend(
            ('CSC_AI_READY_'+item+'_MISSING','MustBeFunctioning','1')
            for item in ('MILL','SHOP','BUY','LATE'))
        reference['RequirementArguments'].sort()
        self.assertEqual(records(rules[start:end]),reference)

    def test_disabled_workshop_planner_has_no_builder_strategy(self):
        rules=self.overlay[delivery.SQL].decode()
        gate=rules[:rules.index('-- Site selection.')]
        requests=rules[rules.index('CREATE TEMP TABLE CSC_AI_LightRequests'):].split(';',1)[0]
        for present,enabled in product((False,True),('0','1')):
            db=sqlite3.connect(':memory:')
            self.addCleanup(db.close)
            db.executescript("""
                CREATE TABLE Strategies(StrategyType);
                CREATE TABLE GlobalParameters(Name,Value);
                CREATE TABLE CSC_AI_LightInvestments(BuildingType);
            """)
            if present:
                db.execute("INSERT INTO Strategies VALUES('RH_MICRO_DPLAN_NUDGE')")
            db.execute("INSERT INTO GlobalParameters VALUES('RH_DPLAN_ENABLED',?)",(enabled,))
            db.executescript(self.overlay[delivery.MARKER].decode())
            db.executescript(gate)
            db.execute(requests)
            self.assertEqual(list(db.execute('SELECT Item FROM CSC_AI_LightRequests')),
                             [('UNIT_BUILDER',)] if present and enabled=='1' else [])

    def test_shipped_customer_pattern_rejects_spill(self):
        lua=self.overlay[delivery.LUA].decode()
        body=lua[lua.index('local function solveCustomerPattern('):lua.index('local function makeWeightedCustomerSolver(')]
        LuaRuntime().execute(body+"""
            local target={geometry={clues={A=1,B=1},unknown=0}}
            local rival={protect=true,geometry={clues={A=1},unknown=0}}
            local plan=solveCustomerPattern({target,rival},target)
            assert(plan and #plan.terms==1 and plan.terms[1].clue=='B')
            rival.geometry.unknown=1
            assert(not solveCustomerPattern({target,rival},target))
        """)

    def test_late_era_opening_preserves_original_seats_across_autoplay(self):
        lua=self.overlay[delivery.LUA].decode()
        body=lua[lua.index('local openingTurn ='):lua.index('local function reviewPlayer(')]
        LuaRuntime().execute("""
            GameConfiguration={GetStartTurn=function() return 120 end}
            local state={}
            Game={GetProperty=function(_,key)return state[key] end,
                  SetProperty=function(_,key,value)state[key]=value end}
            local human={IsHuman=function()return true end}
            local ai={IsHuman=function()return false end}
        """+body+"""
            assert(not originalComputer(human,0,120))
            assert(originalComputer(ai,1,121))
            assert(not originalComputer(ai,0,130))
            assert(not originalComputer(human,1,130))
            assert(originalComputer(ai,1,130))
            assert(not originalComputer(ai,2,130))
            assert(state.CSC_AI_OriginalHuman_2==nil)
        """)
