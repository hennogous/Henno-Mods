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
        self.solve_group = LuaRuntime().execute(solver + """
            return function(allow,spill,frontier,altCount)
                local target={geometry={clues={A=1},unknown=0}}
                local second={protect=true,geometry={clues={A=altCount},unknown=0}}
                local rows={target,second,{protect=true,geometry={clues={B=1},unknown=0}}}
                if spill then
                    rows[4]={protect=true,frontier=frontier,geometry={clues={A=1},unknown=0}}
                end
                return solveCustomerPattern(rows,target,allow and {[target]=1,[second]=1})
            end
        """)
        self.solve_weighted = LuaRuntime().execute(solver + """
            return function(known, sameRing)
                local target={geometry={known=true,clues={FEATURE_FLOODPLAINS_PLAINS=2}}}
                local rival={geometry={known=known,clues={FEATURE_FLOODPLAINS_PLAINS=2}}}
                if not sameRing then rival.geometry.clues.FEATURE_FOREST=1 end
                local build=makeWeightedCustomerSolver({target,rival},'DISTRICT_HOLY_SITE')
                return build and build(target)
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

    def test_group_can_reward_two_linked_sites_with_their_shared_clue(self):
        self.assertIsNone(self.solve_group(False, False, False, 1))
        result = self.solve_group(True, False, False, 1)
        self.assertEqual(result['gain'], 1)
        self.assertEqual(len(result['terms']), 1)

    def test_group_respects_individual_caps_and_rejects_unlinked_spill(self):
        self.assertIsNone(self.solve_group(True, True, False, 1))
        self.assertIsNone(self.solve_group(True, True, True, 1))
        self.assertIsNone(self.solve_group(True, False, False, 2))

    def test_weighted_pattern_isolates_one_raw_unit_and_checks_rival_geometry(self):
        result = self.solve_weighted(True, False)
        self.assertEqual(result['gain'], 1)
        clauses = [(row['clue'],row['tiles'],row['negative']) for _,row in result['terms'].items()]
        self.assertEqual(clauses, [('FEATURE_FLOODPLAINS_PLAINS',2,False), ('FEATURE_FOREST',1,True)])
        self.assertIsNone(self.solve_weighted(False, False))
        self.assertIsNone(self.solve_weighted(True, True))

    def test_bounded_weighted_search_needs_three_cues_for_this_layout(self):
        from lightweight_guidance import service_customer_source

        fixture = """
            local target={geometry={known=true,clues={FEATURE_FOREST=1,TERRAIN_GRASS=1,FEATURE_MARSH=1}}}
            local first={geometry={known=true,clues={FEATURE_FOREST=1,FEATURE_MARSH=1}}}
            local second={geometry={known=true,clues={TERRAIN_GRASS=1,FEATURE_MARSH=1}}}
            local solve=makeWeightedCustomerSolver({target,first,second},'DISTRICT_HOLY_SITE')
            return solve(target)
        """
        results = []
        for limit in (2,3):
            source = service_customer_source(31226089,110,True,weighted_sites=True,clue_limit=limit)
            solver = source.split("include('CSC_AI_EconomyFacts')",1)[0]
            results.append(LuaRuntime().execute(solver+fixture))
        self.assertIsNone(results[0])
        self.assertEqual(results[1]['gain'],1)
        self.assertEqual(len(results[1]['terms']),3)

    def test_only_completed_owned_neighboring_quarters_are_visited_once(self):
        source = Path(__file__).with_name('ai_lite_service_customer_pattern.lua').read_text(encoding='utf-8-sig')
        helper = source.split('local function visitNeighboringQuarters', 1)[1].split('local function customerPatternPlan', 1)[0]
        found = LuaRuntime().execute('local serviceHosts={[9]=true}\nlocal function visitNeighboringQuarters' + helper + """
            local function plot(index,owner,district,resource)
                return {GetIndex=function() return index end,GetX=function() return index end,
                        GetY=function() return 0 end,GetOwner=function() return owner end,
                        GetDistrictType=function() return district end,GetResourceType=function() return resource end}
            end
            local linked=plot(100,5,9,-1)
            local localQuarter=plot(101,5,9,-1)
            local foreign=plot(102,6,9,-1)
            local incomplete=plot(103,5,9,-1)
            local threatened=plot(104,5,9,-1)
            local offsite=plot(105,5,9,-1)
            local rings={{linked,localQuarter,foreign,incomplete,offsite},{linked},{threatened},{threatened}}
            Map={GetAdjacentPlot=function(x,_,direction) return rings[x][direction+1] end}
            Cities={GetPlotPurchaseCity=function(q)
                local index=q:GetIndex()
                return {GetID=function() return index==101 and 20 or 21 end,
                        GetDistricts=function() return {GetDistrict=function()
                            return {IsComplete=function() return index~=103 end, IsPillaged=function() return false end,
                                    GetX=function() return index==105 and 106 or index end,GetY=function() return 0 end}
                        end} end}
            end}
            local sites={}
            for index=1,4 do
                sites[index]={index=index,plot=plot(index,5,-1,index==3 and 10 or -1)}
            end
            local found={}
            visitNeighboringQuarters(sites,5,20,{[4]=true},function(_,q) found[#found+1]=q:GetIndex() end)
            return table.concat(found, ',')
        """)
        self.assertEqual(found, '100')
