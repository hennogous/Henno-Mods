"""Full is an independent production comparator for the standalone trials."""
import unittest

from lite_investment_benchmark import audit_full


class FullCoverage(unittest.TestCase):
    def test_partial_coverage_survives_one_published_packet(self):
        log = """CSC_AI_PROCESSING turn=1 published=1 ok=1 wallMicros=7
CSC_AI_PROCESSING turn=2 published=1 ok=1 wallMicros=12
CSC_AI_PROCESSING turn=4 published=0 ok=0 wallMicros=5
CSC_AI_INDUSTRY_PLACEMENT_FAILED"""
        self.assertEqual(audit_full(log,4), dict(published=1,failed=1,missing=[3],
                                                faults=['CSC_AI_INDUSTRY_PLACEMENT_FAILED']))
