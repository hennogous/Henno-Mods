"""Check the signed stock cue on alternatives that a single hint cannot separate."""
from pathlib import Path
import unittest

from lupa.lua51 import LuaRuntime


class ServiceCustomerPattern(unittest.TestCase):
    def setUp(self):
        source = Path(__file__).with_name('ai_lite_service_customer_pattern.lua').read_text(encoding='utf-8-sig')
        solver = source.split("include('CSC_AI_EconomyFacts')", 1)[0]
        self.solve = LuaRuntime().execute(solver + """
            return function(unknown,extra)
                local target={geometry={clues={A=1,B=1},unknown=0}}
                local first={protect=true,geometry={clues={A=1,C=1},unknown=unknown}}
                local second={protect=true,geometry={clues={B=1,C=1},unknown=0}}
                local rows={target,first,second}
                if extra then rows[4]={protect=true,geometry={clues={C=1},unknown=0}} end
                return solveCustomerPattern(rows,target)
            end
        """)
        self.solve_threshold = LuaRuntime().execute(solver + """
            return function(frontier)
                local target={geometry={clues={ANY_DISTRICT=2},unknown=0}}
                local peer={protect=true,geometry={clues={ANY_DISTRICT=1},unknown=0}}
                local rival={protect=true,frontier=frontier,
                    geometry={clues={ANY_DISTRICT=2,FEATURE_MARSH=1},unknown=0}}
                return solveCustomerPattern({target,peer,rival},target)
            end
        """)

    def test_two_positive_cues_and_one_deduction_keep_both_rivals_unchanged(self):
        result = self.solve(0, False)
        self.assertEqual(result['gain'], 2)
        terms = [(row['clue'], row['negative']) for _, row in result['terms'].items()]
        self.assertEqual(terms, [('A', False), ('B', False), ('C', True)])

    def test_unknown_terrain_or_a_protected_collateral_site_blocks_the_pattern(self):
        self.assertIsNone(self.solve(1, False))
        self.assertIsNone(self.solve(0, True))

    def test_native_count_threshold_distinguishes_the_target_from_one_neighbor(self):
        result = self.solve_threshold(False)
        self.assertEqual(result['gain'], 1)
        terms = [(row['clue'], row['negative'], row['tiles']) for _, row in result['terms'].items()]
        self.assertEqual(terms, [('ANY_DISTRICT', False, 2), ('FEATURE_MARSH', True, 1)])

    def test_generic_district_award_cannot_cancel_terrain_deduction_on_frontier(self):
        self.assertIsNone(self.solve_threshold(True))
