"""Only the private closing value of a Stage 3 producer may change."""
import sqlite3
import unittest

from lite_seller_window import ORIGINAL, stronger
from rhai5_saved_building_replay import check_deliveries


class SellerWindow(unittest.TestCase):
    def test_selects_sellers_from_definitions(self):
        with sqlite3.connect(':memory:') as db:
            db.executescript("""
                CREATE TABLE CSC_AI_LightInvestments (BuildingType, Stage, Role);
                INSERT INTO CSC_AI_LightInvestments VALUES
                    ('A',2,'producer'), ('B',3,'producer'), ('C',3,'customer'), ('D',4,'producer');
                CREATE VIEW CSC_AI_LiteClosingRules AS
                    SELECT BuildingType, BuildingType AS Rule FROM CSC_AI_LightInvestments;
                CREATE TABLE ModifierArguments (ModifierId, Name, Value);
            """)
            sql = ('INSERT INTO ModifierArguments ' + ORIGINAL).encode()
            db.executescript(stronger(sql).decode())
            self.assertEqual(list(db.execute('SELECT ModifierId,Value FROM ModifierArguments ORDER BY ModifierId')),
                             [('A','96'), ('B','240'), ('C','96'), ('D','96')])

    def test_match_sql_only(self):
        files = {'CSC_AI_Lite.lua':'a', 'CSC_Q_ALL_AI_Lite.sql':'x',
                 'ModSupport_RHAI5_Lite.sql':'r', 'Civ Supply Chains.modinfo':'m'}
        control = dict(paired_building_observer=True, workshop_customer_observer=True,
                       first_building='afterCompletion', delivery=files)
        other = dict(control, delivery={**files, 'CSC_Q_ALL_AI_Lite.sql':'y'})
        check_deliveries(control, other)
        other['delivery']['ModSupport_RHAI5_Lite.sql'] = 'changed'
        with self.assertRaises(RuntimeError):
            check_deliveries(control, other)
