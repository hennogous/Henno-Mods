"""Verify that timing the standalone pass never controls a game decision."""
import gzip
import json
from pathlib import Path
import tempfile
import sqlite3
from unittest import TestCase

from lupa.lua51 import LuaError, LuaRuntime

from lite_review_clock import LUA, dormant_trial, install, samples, timed_pin, verify_omission
from lite_review_clock import SQL, extra_yield_pin, verify_extra_yields, unused_feature_pin


class LiteReviewClock(TestCase):
    def test_stock_timing_only_adds_empty_yields(self):
        from lite_review_clock import stock_timing_sql
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE Types(Type PRIMARY KEY,Kind);
            CREATE TABLE Yields(YieldType PRIMARY KEY,Name,IconString,OccupiedCityChange,DefaultValue);
            CREATE TABLE ModifierArguments(Value);
            CREATE TABLE AiFavoredItems(Item);
            CREATE TABLE Adjacency_YieldChanges(YieldType);
        """)
        db.executemany("INSERT INTO Yields(YieldType) VALUES (?)",[(i,) for i in range(6)])
        db.executescript(stock_timing_sql().decode())
        self.assertEqual(verify_extra_yields(db,stock=True),dict(extra=15,total=21))
        db.execute('CREATE TABLE CSC_AI_LiteProfile(Workshop)')
        with self.assertRaisesRegex(RuntimeError,'six stock yields'):
            verify_extra_yields(db,stock=True)

    def test_feature_clock_never_excludes_present_wonders_or_absent_ordinary_features(self):
        source=(Path(__file__).resolve().parents[4]/'Civ Supply Chains'/SQL).read_bytes()
        world=dict(width=2,height=1,plots=[dict(index=1,feature='FEATURE_A'),dict(index=0)],
                   features=[dict(type='FEATURE_'+k,natural_wonder=k!='C') for k in 'ABC'])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'opening.gz'
            def write():
                with gzip.open(path,'wt') as stream:
                    json.dump(world,stream)
            write()
            payload={SQL:source,LUA:b'unchanged'}
            pin,skip=unused_feature_pin(payload,path)
            self.assertEqual(skip,['FEATURE_B'])
            self.assertEqual(pin[LUA],payload[LUA])
            self.assertEqual(pin[SQL].count(b"FeatureType NOT IN ('FEATURE_B')"),3)
            world['plots'].pop()
            write()
            with self.assertRaisesRegex(RuntimeError,'complete recorded map'):
                unused_feature_pin(payload,path)

    def test_inert_yields_match_recovery_count_and_have_no_gameplay_references(self):
        db=sqlite3.connect(':memory:')
        data={LUA:b'unchanged',SQL:b"""
            CREATE TABLE CSC_AI_RecoverJobs AS SELECT 'X' Signal UNION ALL SELECT 'Y';
            CREATE TABLE Types(Type PRIMARY KEY,Kind);
            CREATE TABLE Yields(YieldType PRIMARY KEY,Name,IconString,OccupiedCityChange,DefaultValue);
            INSERT INTO Yields(YieldType) VALUES('YIELD_FOOD');
            CREATE TABLE ModifierArguments(Value);
            CREATE TABLE AiFavoredItems(Item);
            CREATE TABLE Adjacency_YieldChanges(YieldType);
        """}
        pin=extra_yield_pin(data)
        self.assertEqual(pin[LUA],data[LUA])
        db.executescript(pin[SQL].decode())
        self.assertEqual(verify_extra_yields(db),dict(extra=2,total=3))
        db.execute("INSERT INTO Adjacency_YieldChanges VALUES('YIELD_CSC_TIMING_Y')")
        with self.assertRaisesRegex(RuntimeError,'Unexpected timing'):
            verify_extra_yields(db)
        db.close()

    def test_retained_rules_never_activate_or_touch_existing_switches(self):
        vm=LuaRuntime()
        vm.execute("""
            Game={GetCurrentGameTurn=function()return 225 end}
            local prefix='CSC_AI_VOC_DISTRICT_CSC_BAKERS_QUARTER__'
            GameInfo={Modifiers=function()
                local ids={'B_TERRAIN_SNOW','F_TERRAIN_SNOW','B_TERRAIN_PLAINS'}
                return function()
                    local key=table.remove(ids,1)
                    if key then return {ModifierId=prefix..key} end
                end
            end}
            local city={GetX=function()return 2 end, GetY=function()return 3 end,
                GetProperty=function()return nil end, AttachModifierByID=function(_,id)
                    assert(id:find('__B_TERRAIN_'))
                    attached[#attached+1]=id
                    return receipt
                end}
            attached={};receipt=0;applied=0
            Map={GetPlot=function()return {GetProperty=function()return flag end} end}
            Players={[1]={GetCities=function()return {Members=function()return ipairs({city})end} end}}
            GameEffects={GetModifiers=function()return {1,2}end,
                GetModifierDefinition=function(i)return {Id=attached[i]}end,
                GetModifierSubjectCount=function()return applied end}
            function print(...)output=table.concat({...},' ')end
        """)
        class Controller:
            def cmd(self,script,context,label):
                vm.execute(script)
                return vm.globals().output
        self.assertEqual(dormant_trial(Controller(),[1],225),
                         dict(bound=2,cities=1,per_city=2,subjects=0))
        vm.execute('attached={}; flag=1')
        with self.assertRaisesRegex(LuaError,'assertion failed'):
            dormant_trial(Controller(),[1],225)
        self.assertEqual(vm.eval('#attached'),0)
        vm.execute('flag=nil; applied=1')
        with self.assertRaisesRegex(RuntimeError,'Mismatch'):
            dormant_trial(Controller(),[1],225)

    def test_only_clock_bridge_added_to_existing_observers(self):
        from unittest.mock import Mock
        controller = Mock()
        controller.cmd.return_value = 'CSC_REPLAY_TIMER_READY'
        install(controller)
        controller.cmd.assert_called_once()
        script, context, _ = controller.cmd.call_args.args
        self.assertEqual(context, 'PlotInfo')
        self.assertIn('ExposedMembers.CSC_ReplaySeconds', script)
        self.assertNotIn('TurnBegin.Add', script)

    def test_incomplete_or_duplicate_measurements_fail(self):
        record='CSC_AI_Lite: CSC_PASS_SECONDS\t226\t0.173000\n'
        self.assertEqual(samples(record,226,226),{226:0.173})
        with self.assertRaises(RuntimeError):
            samples(record,226,227)
        with self.assertRaises(RuntimeError):
            samples(record*2,226,226)
        with self.assertRaises(RuntimeError):
            samples(record.replace('0.173000','0.000000'),226,226)

    def test_missing_clock_and_quiet_logging_preserve_each_player_pass(self):
        root=Path(__file__).resolve().parents[4]/'Civ Supply Chains'
        original=(root/LUA).read_bytes().replace(b'local traceLite = false',b'local traceLite = true')
        for quiet,skip in [(True,225),(True,None),(False,None)]:
            payload={LUA:original,'manifest':b'base'}
            timed=timed_pin(payload,quiet=quiet,skip_after=skip)
            self.assertEqual((timed['manifest'],payload[LUA]),(b'base',original))
            code=timed[LUA].decode().replace('\r\n','\n')
            trace=code[code.index('local traceLite ='):code.index('\ndo\n-- The map supplies sites.')]
            calculate=code[code.index('local disabled = false'):
                           code.index('GameEvents.OnGameTurnStarted.Add(advance)')]
            runtime=LuaRuntime()
            runtime.globals().omitted=skip is not None
            runtime.execute("""
                local calls,received=0,{}
                local function print(key,...) received[key]={...} end
                local singlePlayer=function() return true end
                local ExposedMembers={}
                local GameInfo={}
                local player={GetCities=function()return {Members=function()return ipairs({}) end} end}
                local PlayerManager={GetAliveMajors=function() return {player,player} end}
                local Game={GetCurrentGameTurn=function() return 226 end}
                local reviewPlayer=function(p) calls=calls+1 end
            """ + trace + calculate + """
                advance()
                assert(calls==(omitted and 0 or 2) and not received.CSC_PASS_SECONDS)
                local now=1
                ExposedMembers.CSC_ReplaySeconds=function() now=now+.25 return now end
                advance()
                assert(calls==(omitted and 0 or 4) and received.CSC_PASS_SECONDS[2]=='0.250000')
                assert((received.CSC_PASS_SKIPPED~=nil)==omitted)
                Game.GetCurrentGameTurn=function()return 225 end
                advance()
                assert(calls==(omitted and 2 or 6))
                print('CSC_LOCAL_CUE_REVIEW',226)
                assert(received.CSC_LOCAL_CUE_REVIEW and not received.CSC_LOCAL_CUE_FAULT)
            """)

    def test_skip_requires_each_turn_and_no_unexpected_survey(self):
        trace='CSC_LOCAL_CUE_REVIEW\t225\nCSC_PASS_SKIPPED\t226\nCSC_PASS_SKIPPED\t227\n'
        verify_omission(trace,225,227)
        for wrong in [trace*2, trace.replace('226','227'), trace+'CSC_LOCAL_CUE_REVIEW\t227']:
            with self.assertRaises(RuntimeError):
                verify_omission(wrong,225,227)
