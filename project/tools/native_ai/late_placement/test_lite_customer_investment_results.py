"""Keep district nomination, exact placement and completion separate."""
import json
import tempfile
import unittest
from pathlib import Path

from lite_customer_investment_results import early_conversion, opportunities, totals
from lite_investment_results import early_customers


class CustomerOpportunity(unittest.TestCase):
    def test_early_buyer_tracks_the_suggested_seller_before_the_winning_request(self):
        order='88, 1, LOC_CITY, , , DISTRICT_HOST, Build City District, CONTRACT 44\n'
        extra=['X: CSC_LITE_BUYER_BEFORE_SELLER\t76\t1\t2\t33\tCUSTOMER',
               'X: CSC_LITE_EXCHANGE\t76\t1\t2\t60\t3\t37\t20\t2\t33\t19\t40\tcustomer',
               'X: CSC_QUARTER_WATCH_SITE\tplayer=1\tcity=3\tdistrict=37\tplot=20\tdistrictID=42\tturn=61',
               'X: CSC_MILESTONE_SERVICE_LINK\t91\t1\tQ\t3\tS\t42\t11',
               'X: CSC_MILESTONE_SERVICE_LINK\t91\t1\tQ\t3\tS\t55\t11',
               'X: CSC_MILESTONE_SERVICE_END\t91\t2\t0']
        def result(events):
            return totals(self.cases([(76,33)]+events,orders=order,extra=extra,forecasts=[(76,33)]))
        counts=result([(80,33),(81,33)])
        self.assertEqual((counts['buyer_before_seller'],counts['early_buyer_prior'],
                          counts['early_buyer_matched'],counts['early_buyer_seller_turns']),(1,1,1,1))
        self.assertEqual(result([(77,33),(80,33)])['early_buyer_prior'],0)
        # The next proposal moved to a different site. Still credit only
        # the original producer and its actual delivery at the first site.
        records=self.cases([(76,33),(77,22)],orders=order,extra=extra,forecasts=[(76,33)])
        self.assertEqual(early_conversion(records)['cross_city'],dict(opportunities=1,
            identified=1,before_request=1,founded=1,first_tile=1,served=1,turns=1))
        self.assertEqual(early_conversion(records)['same_city']['opportunities'],0)
        records=self.cases([(76,33),(77,22)],extra=extra[:1],forecasts=[(76,33)])
        self.assertEqual(early_conversion(records)['unknown']['opportunities'],1)
        self.assertEqual(early_conversion(records)['unknown']['turns'],0)
        extra.append('X: CSC_LITE_CUSTOMER_INVESTMENT\t76\t1\t2\tOTHER\t33\tprepared\tworking_supply')
        self.assertEqual(result([(80,33),(81,33)])['buyer_before_seller'],0)

    def test_only_a_confident_site_can_explain_earlier_investment(self):
        extra=['X: CSC_LITE_SITE_PRICE\t64\t1\t2\tHOST\t33\t2\t6\tfalse',
               'X: CSC_LITE_SITE_PRICE\t77\t1\t2\tHOST\t34\t1\t18\ttrue']
        row, = self.cases([(64,33),(77,34)],extra=extra)
        self.assertEqual((row['first_upgrade'],row['first_confident']),(64,77))

    def test_early_denominator_includes_unbuilt_sites_and_excludes_late_first_offers(self):
        sold=dict(first=150,foundation=171,matching_prior=True,planned_seller='63',
                  planned_seller_turns=60,planned_seller_first=191)
        missed=dict(first=100,foundation=None,matching_prior=False,planned_seller=None,
                    planned_seller_turns=0,planned_seller_first=None)
        late=dict(sold,first=151)
        self.assertIsNone(early_customers([late])['per_opportunity'])
        self.assertEqual(early_customers([sold,missed,late]),dict(opportunities=2,
            founded=1,matched=1,resolved=1,served=1,seller_turns=60,per_opportunity=30))

    def cases(self,events,city='CITY',forecasts=(),resumed=False,extra=(),orders='',**kwargs):
        lines=['X: CSC_QUARTER_WATCH_DISTRICT_INDEX\tdistrictType=HOST\tindex=2',
               f'X: CSC_VOCAB_SITE\t50\t1\t2\tLOC_{city}\tQ']
        for t,plot in events:
            lines.append(f'X: CSC_LITE_CUSTOMER_INVESTMENT\t{t}\t1\t2\tHOST\t{plot}\tavailable\tworking_supply')
        for t,plot in forecasts:
            lines.append(f'X: CSC_LITE_FUTURE_BUYER\t{t}\t1\t2\t{plot}\tCUSTOMER')
        for t,phase,did,complete in [(88,'foundation',11,'false'),(90,'completion',12,'true')]:
            lines.append(f'X: CSC_QUARTER_WATCH_OTHER_DISTRICT\tcity=2\tcomplete={complete}\tdistrict=2'
                         f'\tdistrictID={did}\tevent={phase}\tplayer=1\tplot=33\tturn={t}')
        lines.extend(extra)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'AI_Victories.csv').write_text(
                '72, 1, CSC_AI_WANT_DISTRICT_HOST, Following\n'
                '79, 1, CSC_AI_WANT_DISTRICT_HOST, Stopped\n')
            (root/'Lua.log').write_text('\n'.join(lines).replace('HOST','DISTRICT_HOST'))
            (root/'AI_CityBuild.csv').write_text(
                '79, 1, LOC_CITY, , CONTRACT 44, SUBMITTED, NO_UNIT, NO_BUILDING, DISTRICT_HOST, VALUE 10, Build City District\n'+orders)
            if resumed:
                arm=root/'tail'
                arm.mkdir()
                (arm/'resumed.json').write_text(json.dumps({'prior':str(root/'prefix'),'turn':79}))
                prefix=root/'prefix'
                prefix.mkdir()
                row=(root/'AI_CityBuild.csv').read_text()
                (prefix/'AI_CityBuild.csv').write_text(row.replace('79,','77,')+row)
                (arm/'AI_CityBuild.csv').write_text(row)
                (arm/'Lua.log').write_text((root/'Lua.log').read_text())
                return list(opportunities(arm))
            return list(opportunities(root,**kwargs))

    def test_matched_request_not_the_most_recent_bid_controls_timing(self):
        orders=('84, 1, LOC_CITY, , CONTRACT 45, SUBMITTED, NO_UNIT, NO_BUILDING, DISTRICT_HOST, VALUE 8, Build City District\n'
                '88, 1, LOC_CITY, , , DISTRICT_HOST, Build City District, CONTRACT 44\n')
        row,=self.cases([(81,33),(85,33)],orders=orders)
        self.assertEqual((row['winning_request'],row['offer_timing']),(79,'after'))
        early=['X: CSC_LITE_CUSTOMER_INVESTMENT\t76\t1\t2\tHOST\t33\tprepared\tworking_supply']
        row,=self.cases([(81,33),(85,33)],orders=orders,extra=early)
        self.assertEqual((row['first_cue'],row['offer_timing']),(76,'before'))
        row,=self.cases([(79,33),(85,33)],orders=orders)
        self.assertEqual(row['offer_timing'],'same_turn')

    def test_latest_pre_request_price_can_differ_from_earliest_upgrade(self):
        orders='88, 1, LOC_CITY, , , DISTRICT_HOST, Build City District, CONTRACT 44\n'
        prices=['X: CSC_LITE_SITE_PRICE\t75\t1\t2\tHOST\t33\t1\t18\ttrue',
                'X: CSC_LITE_SITE_PRICE\t78\t1\t2\tHOST\t33\t1\t0\ttrue']
        row,=self.cases([(75,33),(78,33)],orders=orders,extra=prices)
        self.assertEqual(row['last_prior_price'],0)
        self.assertEqual(row['last_prior_strategy'],(72,'Following'))
        self.assertEqual(totals([row])['upgraded_match'],1)
        self.assertEqual(totals([row])['priced_before_request_match'],0)

    def test_fast_placement_and_realised_benefit_use_the_same_recipient_and_turns(self):
        extra=['X: CSC_LITE_SITE_PRICE\t77\t1\t2\tHOST\t33\t1\t18\ttrue']
        for t in (89,90,91):
            for pid,did in [(1,11),(2,11),(1,12),(1,11)]:
                extra.append(f'X: CSC_MILESTONE_SERVICE_LINK\t{t}\t{pid}\tQ\t3\tS\t42\t{did}')
            extra.append(f'X: CSC_MILESTONE_SERVICE_END\t{t}\t3\t{int(t==90)}')
        self.assertFalse(self.cases([(77,33)],extra=extra))
        rows=self.cases([(77,33)],extra=extra,min_reviews=1,shared_turns={90,91})
        self.assertFalse(rows[0]['repeat'])
        self.assertEqual(rows[0]['first_service'],91)
        self.assertEqual(totals(rows)['upgraded_match'],1)
        self.assertEqual(totals(rows)['service_turns_on_target'],1)

    def test_resume_retains_prior_contracts_and_counts_the_boundary_once(self):
        row,=self.cases([(70,22),(77,33)],resumed=True)
        self.assertEqual([x[0] for x in row['contracts']],[77,79])

    def test_planned_seller_and_tied_site_are_distinct_from_recipient_total(self):
        order='88, 1, LOC_CITY, , , DISTRICT_HOST, Build City District, CONTRACT 44\n'
        extra=['X: CSC_LITE_EXCHANGE\t77\t1\t2\t60\t3\t37\t20\t2\t22\t19\t40\tcustomer',
               'X: CSC_QUARTER_WATCH_SITE\tplayer=1\tcity=3\tdistrict=37\tplot=20\tdistrictID=42\tturn=61',
               'X: CSC_LITE_SHARED_PRICE\t77\t1\t2\tHOST\t22\t33\t2',
               'X: CSC_MILESTONE_SERVICE_LINK\t91\t1\tQ\t3\tS\t42\t11',
               'X: CSC_MILESTONE_SERVICE_LINK\t91\t1\tQ\t3\tS\t55\t11',
               'X: CSC_MILESTONE_SERVICE_END\t91\t2\t0']
        row,=self.cases([(76,22),(77,22)],orders=order,extra=extra)
        self.assertFalse(row['shared_peer_used'])
        extra.append('X: CSC_LITE_SHARED_CUSTOMER_SITES\t77\t1\t2\tHOST\t22\t33')
        row,=self.cases([(76,22),(77,22)],orders=order,extra=extra)
        self.assertEqual((row['matching_prior'],row['shared_peer_used']),(False,True))
        self.assertEqual((row['planned_seller'],row['planned_seller_first']),('42',91))
        self.assertEqual((row['planned_seller_turns'],row['service_turns']),(1,2))
        self.assertEqual(totals([row])['seller_served'],1)
        # A later plan is irrelevant to a nomination already filed.
        extra.append('X: CSC_LITE_EXCHANGE\t80\t1\t2\t80\t3\t37\t21\t2\t22\t19\t40\tcustomer')
        row,=self.cases([(76,22),(77,22),(80,22)],orders=order,extra=extra)
        self.assertEqual(row['planned_seller_turns'],1)

    def test_founded_elsewhere_and_unrelated_completion(self):
        row,=self.cases([(70,22),(77,22),(95,33)])
        self.assertTrue(row['submitted'])
        self.assertEqual(row['foundation'],88)
        self.assertFalse(row['exact'])
        self.assertIsNone(row['completion'])

    def test_revised_target_and_no_contract(self):
        row,=self.cases([(70,22),(77,33)],city='OTHER')
        self.assertTrue(row['exact'])
        self.assertFalse(row['submitted'])

    def test_two_callbacks_in_one_turn_are_one_opportunity(self):
        self.assertEqual(self.cases([(70,22),(70,33)]),[])

    def test_retargeted_or_post_contract_buyer(self):
        events=[(70,22),(77,33),(81,33)]
        row,=self.cases(events,forecasts=[(77,22),(81,33)])
        self.assertEqual(row['future_buyers'],[(81,33,'CUSTOMER')])
        self.assertTrue(row['submitted'])
        self.assertIsNone(row['submitted_from_offer'])
        row,=self.cases(events,forecasts=[(77,33)])
        self.assertEqual(row['submitted_from_offer'],79)
