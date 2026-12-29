"""Cross-check the actual AI Lite SQL predicates against their gameplay Lua writer."""
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from lupa.lua51 import LuaRuntime

from test_lite_lifecycle import SITE_GATES, SQL


def generate(db):
    db.executescript(SQL[SQL.index('-- Shared switches'):SQL.index('-- Offset the Workshop')])


def populate(n, hosts):
    db = sqlite3.connect(':memory:')
    db.executescript("""
        CREATE TABLE Modifiers(ModifierId TEXT PRIMARY KEY);
        CREATE TABLE ModifierArguments(ModifierId TEXT, Name TEXT, Value TEXT);
        CREATE TABLE Requirements(RequirementId TEXT PRIMARY KEY, RequirementType TEXT);
        CREATE TABLE RequirementArguments(RequirementId TEXT, Name TEXT, Value TEXT);
        CREATE TABLE RequirementSetRequirements(RequirementSetId TEXT, RequirementId TEXT,
            PRIMARY KEY(RequirementSetId,RequirementId));
    """)
    db.executemany('INSERT INTO Modifiers VALUES (?)',
                   (('CSC_AI_SERVICE_SITE_%06d' % i,) for i in range(n)))
    db.execute("INSERT INTO Modifiers VALUES ('CSC_AI_CUSTOMER_HINT_HUB')")
    for host, count in hosts.items():
        db.executemany("INSERT INTO ModifierArguments VALUES (?,'DistrictType',?)",
                       (('CSC_AI_GUARD_%s__%06d' % (host,i),host) for i in range(count)))
    generate(db)
    return db


def publisher(vm, codes):
    return vm.execute("""
        local codes=...
        local DB={MakeHash=function(id)return id end}
        local GameInfo={CSC_AI_LiteGateCodes=function()
            local k
            return function()
                k=next(codes,k)
                if k then return {Rule=k,Code=codes[k]} end
            end
        end}
    """ + SITE_GATES + """
        return siteGates
    """, vm.table_from(codes))


class SharedClues(unittest.TestCase):
    def setUp(self):
        self.db = populate(2500, {'DISTRICT_A':1002, 'DISTRICT_B':120})
        self.addCleanup(self.db.close)
        self.vm = LuaRuntime()
        self.city = self.vm.execute("""
            local state,changes={},0
            return {GetProperty=function(_,k)return state[k]end,
                    SetProperty=function(_,k,v) changes=changes+1;state[k]=v end,
                    props=state,count=function()return changes end}
        """)
        self.ids = dict(self.db.execute('SELECT Code, Rule FROM CSC_AI_LiteGateCodes'))
        self.gates = publisher(self.vm, {v:k for k,v in self.ids.items()})
        self.required = {}
        for rule, gate in self.db.execute('SELECT * FROM RequirementSetRequirements'):
            self.required.setdefault(rule,set()).add(gate)
        self.assertEqual(len(self.required), 2501+1122)
        self.assertEqual(len(self.required), len(self.ids))

    def check_active(self, expected):
        # Only plot properties satisfying the native threshold count here.
        active = {k for k,v in self.city.props.items() if k.startswith('CSC_AL_')
                  and not k.startswith('CSC_AL_CODE_') and v >= 1}
        self.assertEqual({rule for rule,gates in self.required.items() if gates <= active},
                         {self.ids[i] for i in expected})

    def test_dictionary_and_overflow(self):
        self.assertEqual(len(self.db.execute('SELECT * FROM Requirements').fetchall()), 2456+90)
        self.assertEqual(self.db.execute("""
            SELECT COUNT(*) FROM Requirements
            WHERE RequirementType='REQUIREMENT_PLOT_PROPERTY_MATCHES'
            AND RequirementId IN (SELECT RequirementId FROM RequirementArguments
                WHERE Name='PropertyName' AND Value=RequirementId)
            AND RequirementId IN (SELECT RequirementId FROM RequirementArguments
                WHERE Name='PropertyMinimum' AND Value='1')
        """).fetchone()[0], 2456+90)
        for code, rule in self.ids.items():
            self.assertEqual(len(self.required[rule]), 3 if code < 0 else 8)
        self.assertTrue(self.ids[-2001].startswith('CSC_AI_GUARD_DISTRICT_A__'))
        self.assertTrue(self.ids[-1001].startswith('CSC_AI_GUARD_DISTRICT_B__'))

    def test_seven_concurrent_clues_and_overlapping_points(self):
        # These lines all pass through (0,0). Re-publishing is idempotent.
        choices = [307*i for i in range(7)] + [-1001,-2002]
        for i in choices:
            self.gates.set(self.city,self.ids[i],1)
            writes = self.city.count()
            self.gates.set(self.city,self.ids[i],1)
            self.assertEqual(self.city.count(), writes)
        self.assertEqual(self.city.props['CSC_AL_C0_0_0'],7)
        self.check_active(choices)
        while choices:
            self.gates.set(self.city,self.ids[choices.pop(0)],0)
            self.check_active(choices)

    def test_seven_distinct_points_do_not_activate_an_eighth_rule(self):
        # Try to activate y=0 by covering it with y=x-i at each x=i.
        choices = [307+(-i)%307 for i in range(7)]
        for i in choices:
            self.gates.set(self.city,self.ids[i],1)
        self.check_active(choices)

    def test_migrate_old_save_remap_remove_and_reload(self):
        saved = self.vm.table()
        for index,i in enumerate((0,307,-1,-1003),1):
            rule = self.ids[i]
            self.city.props[rule] = 1
            saved[index] = self.vm.table(id=rule,hash=rule)
        self.gates.restore(self.city,saved)
        self.check_active([0,307,-1,-1003])
        writes = self.city.count()
        self.gates.restore(self.city,saved)
        self.assertEqual(writes,self.city.count())
        # A Workshop update reshuffles two coordinates and drops a guard.
        codes = {self.ids[0]:307,self.ids[307]:500,self.ids[-1]:-222}
        saved[4].id = None
        new = publisher(self.vm,codes)
        new.restore(self.city,saved)
        self.check_active([307,500,-222])
        new.set(self.city,self.ids[307],0)
        self.check_active([307,-222])

    def test_independent_customer_pages(self):
        # The second page has the same eight coordinates as the first.
        other = publisher(self.vm, {'extra':307**2})
        other.set(self.city,'extra',1)
        self.check_active([])
        for x in range(8):
            self.assertEqual(self.city.props['CSC_AL_C1_%d_0' % x],1)

    def test_post_save_diagnostic_compiles_the_pinned_writer(self):
        from customer_gate_preview import inspect_shared
        from test_lite_lifecycle import LUA
        calls = []

        class FakeController:
            def cmd(_,script,context,label):
                self.vm.compile(script)
                if label=='list-active-customer-hints':
                    return 'ACTIVE_CUSTOMER_HINT 3 2 CSC_AI_CUSTOMER_HINT_DISTRICT_CAMPUS__RIVER'
                if label=='list-saved-supply-guards':
                    return 'ACTIVE_SUPPLY_GUARD 3 2 CSC_AI_GUARD_DISTRICT_CAMPUS__TERRAIN_PLAINS'
                if label.endswith('-saved'):
                    return 'CUSTOMER_GATE 1'
                if context=='PlotInfo':
                    return 'CUSTOMER_SCAN_DONE 0'
                self.assertIn('local siteGates = {}',script)
                calls.append(label.split('-')[-1])

        with TemporaryDirectory() as folder:
            inspect_shared(FakeController(),Path(folder),250,LUA.replace('\n','\r\n'))
        self.assertEqual(calls,['withdraw','restore']*2)
