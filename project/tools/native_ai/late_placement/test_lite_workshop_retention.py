"""Keep Workshop's raw adjacency input unchanged across the native weight trial."""
import sqlite3
import unittest

from lite_workshop_retention import check_weights, WEIGHTED


class WorkshopWeights(unittest.TestCase):
    def test_base_edges_only_and_profile_isolation(self):
        for workshop in (0, 1):
            with self.subTest(workshop=workshop), sqlite3.connect(':memory:') as db:
                db.executescript("""
                    CREATE TABLE CSC_AI_LiteProfile (Workshop);
                    CREATE TABLE CSC_AI_LightSupply (QuarterKey, ImprovementType, MaterialClass);
                    CREATE TABLE Yields (YieldType, DefaultValue);
                    CREATE TABLE Improvement_Adjacencies (ImprovementType, YieldChangeId);
                    CREATE TABLE Adjacency_YieldChanges
                        (ID, AdjacentDistrict, YieldChange, TilesRequired, YieldType);
                    INSERT INTO Yields VALUES ('YIELD_CSC_AI_CUSTOMER_SITE',6), ('YIELD_CSC_AI_PLACEMENT',1);
                    INSERT INTO CSC_AI_LightSupply VALUES
                        ('BAKERS','IMPROVEMENT_FARM','CLASS_CSC_BAKERS_BASE'),
                        ('SECOND','IMPROVEMENT_FARM','CLASS_CSC_SECOND_SPEC');
                    INSERT INTO Improvement_Adjacencies VALUES
                        ('IMPROVEMENT_FARM','CSC_AI_SUPPLY_JOB_A'),
                        ('IMPROVEMENT_FARM','CSC_AI_SUPPLY_JOB_B'),
                        ('IMPROVEMENT_FARM','EXTERNAL');
                    INSERT INTO Adjacency_YieldChanges VALUES
                        ('CSC_AI_SUPPLY_JOB_A','DISTRICT_CSC_BAKERS_QUARTER',2,1,'YIELD_CSC_AI_PLACEMENT'),
                        ('CSC_AI_SUPPLY_JOB_B','DISTRICT_CSC_SECOND_QUARTER',1,1,'YIELD_CSC_AI_PLACEMENT'),
                        ('EXTERNAL','DISTRICT_CSC_BAKERS_QUARTER',9,1,'YIELD_CSC_AI_PLACEMENT');
                """)
                db.execute('INSERT INTO CSC_AI_LiteProfile VALUES (?)', (workshop,))
                before = check_weights(db,'exchange12')
                db.executescript(WEIGHTED.decode())
                after = check_weights(db,'input6' if workshop else 'exchange12')
                self.assertEqual(before[0][:5], after[0][:5])
                self.assertEqual(db.execute("""SELECT COUNT(*) FROM Adjacency_YieldChanges
                    WHERE YieldType='YIELD_CSC_AI_CUSTOMER_SITE'""").fetchone()[0], workshop)
