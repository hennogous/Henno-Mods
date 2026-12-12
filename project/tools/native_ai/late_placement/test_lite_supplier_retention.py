import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from lupa.lua51 import LuaRuntime
from lite_supplier_retention import HERE, decisions, read, verify_edges
from lite_supplier_choice import check_policy
from test_lite_lifecycle import SQL


class Retention(unittest.TestCase):
    def test_require_the_planner_as_well_as_the_observer(self):
        sample='CSC_AI_Lite: CSC_LOCAL_CUE_REVIEW\t90\t5\t65536\t11\t1\n'
        check_policy(sample)
        with self.assertRaisesRegex(RuntimeError,'No completed Lite reviews'):
            check_policy('CSC_SUPPLY_REPLAY_CITY\t91\n')
        for error in ('CSC_LOCAL_CUE_FAULT\t91\tbad index','Runtime Error: CSC_AI_Lite.lua:2139'):
            with self.assertRaisesRegex(RuntimeError,'Lite review failed'):
                check_policy(sample+error+'\nCSC_SUPPLY_REPLAY_CITY\t92\n')

    def test_only_standalone_receives_private_edges_with_one_clear_unlock(self):
        for workshop in (0,1):
            with self.subTest(workshop=workshop), closing(sqlite3.connect(':memory:')) as db:
                db.executescript("""
                    CREATE TABLE CSC_AI_LiteProfile (Workshop);
                    CREATE TABLE CSC_AbilityAttachModifiers (NotificationQuarter, ModifierId, AbilityIconTarget);
                    CREATE TABLE Modifiers (ModifierId,OwnerRequirementSetId);
                    CREATE TABLE RequirementSetRequirements (RequirementSetId,RequirementId);
                    CREATE TABLE RequirementArguments (RequirementId,Name,Value);
                    CREATE TABLE Civics (CivicType);
                    CREATE TABLE CSC_AI_LightSupply (QuarterKey,MaterialClass,ImprovementType);
                    CREATE TABLE Adjacency_YieldChanges (ID PRIMARY KEY,Description,YieldType,YieldChange,
                                                       TilesRequired,AdjacentDistrict,PrereqCivic);
                    CREATE TABLE Improvement_Adjacencies (ImprovementType,YieldChangeId);
                """)
                db.execute('INSERT INTO CSC_AI_LiteProfile VALUES (?)',(workshop,))
                for key,civic in [('BAKERS','CIVIC_FEUDALISM'),('TAILORS','CIVIC_NAVAL_TRADITION'),
                                  ('UNMAPPED',None),('AMBIGUOUS','CIVIC_FEUDALISM')]:
                    job='CSC_AI_SUPPLY_JOB_'+key
                    for ix in range(2):
                        db.execute('INSERT INTO CSC_AbilityAttachModifiers VALUES (?,?,?)',
                                   (key,key,f'BUILDING_CSC_{key}_STAGE_2_SERVICE'))
                    db.execute('INSERT INTO Modifiers VALUES (?,?)',(key,key))
                    db.execute('INSERT INTO RequirementSetRequirements VALUES (?,?)',(key,key))
                    db.execute('INSERT INTO RequirementArguments VALUES (?,?,?)',(key,'CivicType',civic))
                    db.execute('INSERT INTO Civics VALUES (?)',(civic,))
                    db.execute('INSERT INTO CSC_AI_LightSupply VALUES (?,?,?)',
                               (key,f'CLASS_CSC_{key}_BASE','IMPROVEMENT_FARM'))
                    db.execute('INSERT INTO Adjacency_YieldChanges(ID,AdjacentDistrict) VALUES (?,?)',
                               (job,f'DISTRICT_CSC_{key}_QUARTER'))
                    db.execute("INSERT INTO Improvement_Adjacencies VALUES ('IMPROVEMENT_FARM',?)",(job,))
                db.execute("""INSERT INTO RequirementArguments
                              VALUES ('AMBIGUOUS','CivicType','CIVIC_NAVAL_TRADITION')""")
                db.executescript(read(HERE/'lite_supplier_retention.sql'))
                rows=verify_edges(db,not workshop)
                self.assertEqual(len(rows),0 if workshop else 2)
                if not workshop:
                    self.assertEqual(rows[1][2],'CIVIC_NAVAL_TRADITION')

                # The T150 replay uses a frozen diagnostic overlay. Verify that
                # its promotion into Lite preserves every rule and host exactly.
                end='DROP TABLE CSC_AI_LiteRetention;'
                db.executescript(SQL[SQL.index('CREATE TEMP TABLE CSC_AI_LiteRetention'):
                                     SQL.index(end)+len(end)])
                def links(prefix):
                    return db.execute("""
                        SELECT i.ImprovementType,j.Description,j.YieldType,j.YieldChange,
                               j.TilesRequired,j.AdjacentDistrict,j.PrereqCivic
                        FROM Adjacency_YieldChanges j
                        LEFT JOIN Improvement_Adjacencies i ON i.YieldChangeId=j.ID
                        WHERE j.ID GLOB ? ORDER BY j.ID,i.ImprovementType
                    """, (prefix+'*',)).fetchall()
                self.assertEqual(links('CSC_AI_RETAIN_'),links('CSC_TEST_RETAIN_'))

    def test_trial_records_first_work_and_supplier_separately(self):
        source='\n'.join(read(HERE/n) for n in ('city_material_cue_sites.lua',
              'observe_supply_district_sites.lua','lite_supplier_wonder.lua'))
        LuaRuntime().execute('assert(loadstring(...))',source)
        with TemporaryDirectory() as temp:
            path=Path(temp)
            (path/'Lua.log').write_text('CSC_RETAIN_TILE\t150\t2675\t-1\t6\n'
                                        'CSC_RETAIN_WONDER\t150\t2675\ttrue\t6\t23\t1\n')
            (path/'AI_CityBuild.csv').write_text('153, 1, CITY, , CONTRACT 3588, SUBMITTED, NO_UNIT, BROADWAY\n')
            (path/'City_BuildQueue.csv').write_text('159, CITY, 33.6, BROADWAY, 33.6, 810, 0.0\n')
            r=decisions(path,dict(city='CITY',player=1,wonder='BROADWAY'),150,166)
            self.assertEqual(r['supplier'][0]['district'],-1)
            self.assertTrue(r['legal_sites'][0]['last'])
            self.assertEqual(r['contracts'][0][0],'153')
            self.assertEqual(r['production'][0][0],'159')
