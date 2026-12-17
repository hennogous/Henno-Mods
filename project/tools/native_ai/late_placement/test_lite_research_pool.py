"""Verify exact research pair selection and distinguish exposure from readiness."""
import tempfile
import unittest
from pathlib import Path

from lite_clock_comparison import production
from lite_research_pool import channels, exposure
import test_lite_service_unlock as fixture


class ResearchPairing(unittest.TestCase):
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
