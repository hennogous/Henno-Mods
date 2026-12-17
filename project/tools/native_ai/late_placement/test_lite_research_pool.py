"""Verify exact research pair selection and distinguish exposure from readiness."""
import tempfile
import unittest
from pathlib import Path

from lite_clock_comparison import production
from lite_research_pool import channels, exposure
import test_lite_service_unlock as fixture


class ResearchPairing(unittest.TestCase):
    def test_resume_keeps_live_strategy_but_discards_abandoned_decisions(self):
        from lite_recovery_history import summarize
        with tempfile.TemporaryDirectory() as tmp:
            old=Path(tmp)/'old'
            new=Path(tmp)/'new'
            for folder in (old,new):
                folder.mkdir()
                (folder/'AI_Research.csv').write_text('header\n')
            (new/'resumed.json').write_text('{"turn":60,"prior":"old"}')
            (old/'AI_Victories.csv').write_text('59, 1, CSC_AI_UNLOCK_A_1, Following\n'
                '59, 1, CSC_AI_RECOVER_JOB, Following\n60, 1, CSC_AI_RECOVER_JOB, Stopped\n'
                '60, 1, CSC_AI_UNLOCK_A_1, Stopped\n')
            (new/'AI_Victories.csv').write_text('61, 1, CSC_AI_UNLOCK_A_1, Stopped\n')
            (old/'AI_GovtPolicies.csv').write_text('60, 1, Civic, B\n')
            (new/'AI_GovtPolicies.csv').write_text('60, 1, Civic, A\n61, 1, Civic, A\n')
            self.assertEqual(exposure(new,{'A':'X','B':'X'}),({'A':2},{}))
            (new/'protocol.json').write_text('{"turn":61}')
            (new/'source.json').write_text('{"original_ai":[1]}')
            (new/'Lua.log').write_text('CSC_RECOVERY_READY\t61\t1\t17\t19\tCSC_AI_RECOVER_JOB\tservice\trepair\n')
            self.assertEqual(summarize(new)['counts'],dict(recovery=1,recovery_covered=1))

    def test_isolated_pairs_only(self):
        # Reuse the release schema, but supply a separate set of research
        # links including a shortcut, two siblings and an independent tree.
        db=fixture.ServiceResearch.database(self,1)
        db.executescript("""
            INSERT INTO CivicPrereqs VALUES ('B','A'),('C','B'),('D','C'),('E','D'),
                ('F','D'),('G','D'),('G','B'),('AA','D'),('AA','B'),('SHORT','G');
            -- A bad prerequisite cycle must terminate without merging
            -- either member or leaking into the independent tech tree.
            INSERT INTO CivicPrereqs VALUES ('U','V'),('V','U');
            INSERT INTO TechnologyPrereqs VALUES ('J','I'),('K','J'),('L','K'),('M','L');
            INSERT INTO Civics VALUES ('A',50),('E',1000),('F',2000),('G',1100),('AA',1300),
                                     ('U',400),('V',400),('SHORT',1100);
            INSERT INTO Technologies VALUES ('I',400),('M',900);
        """)
        for item in [*'AEFGIMUV','AA','SHORT']:
            db.execute("""INSERT INTO CSC_AI_ServiceResearch
                (Service,Producer,Customer,Topic,BaseCount,SpecCount)
                VALUES (?,'seller','buyer',?,1,0)""",(item,item))
        db.executescript(fixture.SQL[fixture.SQL.index('CREATE TEMP TABLE CSC_UnlockTopics AS'):])
        mapping=channels(db)
        self.assertEqual(mapping['A'],mapping['E'])
        self.assertEqual(mapping['I'],mapping['M'])
        self.assertEqual(len(set(mapping.values())),8)
        self.assertNotEqual(mapping['U'],mapping['V'])
        self.assertNotEqual(mapping['SHORT'],mapping['A'])
        self.assertNotEqual(mapping['AA'],mapping['A'])
        self.assertNotEqual(mapping['F'],mapping['E'])
        self.assertNotEqual(mapping['G'],mapping['A'])
        self.assertEqual(db.execute('SELECT COUNT(*) FROM Strategies').fetchone()[0],20)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM Yields").fetchone()[0],8)
        self.assertEqual(db.execute("""SELECT Value FROM ModifierArguments WHERE Name='Amount'
            AND ModifierId IN ('MOD_CSC_AI_UNLOCK_A','MOD_CSC_AI_UNLOCK_E') ORDER BY Value""").fetchall(),
            [(64,),(400,)])

    def test_strategy_exposure_and_clock_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/'AI_Victories.csv').write_text('header\n10, 4, CSC_AI_UNLOCK_A_1, Following\n'
                                               '11, 4, CSC_AI_UNLOCK_A_1, Stopped\n')
            (p/'AI_GovtPolicies.csv').write_text('header\n10, 4, Civic, B\n11, 4, Civic, B\n'
                                                '12, 4, Civic, B\n11, 5, Civic, B\n')
            (p/'AI_Research.csv').write_text('header\n11, 4, Tech, C\n')
            self.assertEqual(exposure(p,{'A':'X','B':'X','C':'Y'}),({'A':1},{('A','B'):1}))
            trial=p/'AI_CityBuild.csv'
            trial.write_text('1, YIELD_CSC_AI_RECOVER_FARM: 0.0, YIELD_CSC_AI_UNLOCK_A: 0.1, YIELD_FOOD: 0.0\n')
            self.assertEqual(production(trial,True),[['1','YIELD_CSC_AI_UNLOCK_A: 0.1','YIELD_FOOD: 0.0']])
            self.assertEqual(len(production(trial)[0]),4)
