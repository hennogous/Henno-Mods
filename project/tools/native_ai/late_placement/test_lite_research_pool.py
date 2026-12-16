"""Verify exact research pair selection and distinguish exposure from readiness."""
import tempfile
import unittest
from pathlib import Path

from lite_clock_comparison import production
from lite_research_pool import pooled_research, channels, exposure
from rhai5_delivery import SQL
import test_lite_service_unlock as fixture


class ResearchPairing(unittest.TestCase):
    def test_isolated_pairs_only(self):
        # Reuse the release schema, but supply a separate set of research
        # links including a shortcut, two siblings and an independent tree.
        db=fixture.ServiceResearch.database(self,1)
        db.executescript("""
            CREATE TABLE CivicPrereqs(Civic,PrereqCivic);
            CREATE TABLE TechnologyPrereqs(Technology,PrereqTech);
            INSERT INTO CivicPrereqs VALUES ('B','A'),('C','B'),('D','C'),('E','D'),
                ('F','D'),('G','D'),('G','B'),('AA','D'),('AA','B');
            INSERT INTO TechnologyPrereqs VALUES ('J','I'),('K','J'),('L','K'),('M','L');
            INSERT INTO Civics VALUES ('A',50),('E',1000),('F',2000),('G',1100),('AA',1300);
            INSERT INTO Technologies VALUES ('I',400),('M',900);
        """)
        for item in [*'AEFGIM','AA']:
            db.execute("""INSERT INTO CSC_AI_ServiceResearch
                (Service,Producer,Customer,Topic,BaseCount,SpecCount)
                VALUES (?,'seller','buyer',?,1,0)""",(item,item))
        overlay=pooled_research({SQL:fixture.SQL.encode()})[SQL].decode()
        db.executescript(overlay[overlay.index('CREATE TEMP TABLE CSC_UnlockTopics AS'):])
        mapping=channels(db)
        self.assertEqual(mapping['A'],mapping['E'])
        self.assertEqual(mapping['I'],mapping['M'])
        self.assertEqual(len(set(mapping.values())),5)
        self.assertNotEqual(mapping['AA'],mapping['A'])
        self.assertNotEqual(mapping['F'],mapping['E'])
        self.assertNotEqual(mapping['G'],mapping['A'])
        self.assertEqual(db.execute('SELECT COUNT(*) FROM Strategies').fetchone()[0],14)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM Yields").fetchone()[0],5)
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
