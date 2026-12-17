"""Verify the settlement replay cannot replace the ordinary planning pass."""
import unittest
from lupa.lua51 import LuaRuntime
from lite_first_request import seller_preview, variant
from rhai5_delivery import LUA
from test_lite_service_unlock import LUA as SOURCE


class FirstRequestTests(unittest.TestCase):
    def test_seller_ceiling_only_changes_the_test_offer(self):
        from test_lite_service_unlock import SQL as source_sql
        from rhai5_delivery import SQL
        base={LUA:SOURCE.encode(),SQL:source_sql.encode()}
        prior=seller_preview(base,3,196610,102,through=112)
        high=seller_preview(base,3,196610,102,through=112,ceiling=True)
        LuaRuntime().compile(high[LUA])
        self.assertEqual(high[SQL],base[SQL])
        self.assertEqual(prior[LUA],high[LUA].replace(b'CSC_TEST_SELLER_CEILING',b'CSC_TEST_FIRST_SELLER')
                         .replace(b'local offer={name=best,band=4}',b'local offer={name=best,band=1}'))

    def test_isolated_opening_needs_a_complete_unique_count_and_a_single_price(self):
        import sqlite3
        from lite_first_request import isolated_site, ISOLATED_LUA, ISOLATED_SQL
        from test_lite_service_unlock import SQL as source_sql
        from rhai5_delivery import SQL
        vm=LuaRuntime()
        trial=isolated_site({LUA:SOURCE.encode(),SQL:source_sql.encode()},3,5,21,24)
        vm.compile(trial[LUA].decode())
        vm.execute("local pairPolicy={}\n"+ISOLATED_LUA+"""
            local function tile(id,n)
                return {geometry={index=id,known=true,clues={TERRAIN_HILLS=n,FEATURE_FOREST=1,RIVER=1}}}
            end
            local rows={tile(7,3),tile(9,2),frontierAll={tile(11,1)}}
            local pick=pairPolicy.testIsolation
            assert(pick(rows,7)=='ISOLATE_TERRAIN_HILLS_AT_3')
            rows.frontierAll[1].geometry.known=false
            assert(not pick(rows,7))
            rows.frontierAll[1]=tile(11,3)
            assert(not pick(rows,7))
            rows.frontierAll[1].geometry.clues.FEATURE_FOREST=0
            rows[2].geometry.clues.FEATURE_FOREST=0
            assert(pick(rows,7)=='ISOLATE_FEATURE_FOREST_AT_1')
            rows[1].protected=true
            assert(not pick(rows,7))
        """)
        with sqlite3.connect(':memory:') as db:
            db.executescript("""
                CREATE TABLE CSC_AI_LiteProfile(Workshop);
                INSERT INTO CSC_AI_LiteProfile VALUES(0);
                CREATE TABLE CSC_VocabRules(District,Kind,Argument,Clue,Amount);
                INSERT INTO CSC_VocabRules VALUES('Q','FEATURE','FeatureType','FEATURE_FOREST',6),
                    ('Q','FEATURE','FeatureType','FEATURE_FOREST',-6),('Q','RIVER',NULL,'RIVER',6);
                CREATE TABLE Requirements(RequirementId PRIMARY KEY,RequirementType);
                CREATE TABLE RequirementArguments(RequirementId,Name,Value);
                CREATE TABLE RequirementSets(RequirementSetId PRIMARY KEY,RequirementSetType);
                CREATE TABLE RequirementSetRequirements(RequirementSetId,RequirementId);
                CREATE TABLE Modifiers(ModifierId PRIMARY KEY,ModifierType,SubjectRequirementSetId);
                CREATE TABLE ModifierArguments(ModifierId,Name,Value);
            """+ISOLATED_SQL)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM Modifiers').fetchone(),(6,))
            args=dict(db.execute("SELECT Name,Value FROM ModifierArguments WHERE ModifierId LIKE '%AT_2'"))
            self.assertEqual((args['Amount'],args['TilesRequired'],args['YieldType']),
                             (1,2,'YIELD_CSC_AI_SITE_PRIORITY'))

    def test_supply_screen_requires_post_arbitration_price_and_spare_slot(self):
        from lite_opening_window import supplied, windows
        self.assertFalse(supplied('layout',42,False))
        self.assertFalse(supplied('quarter',46,True))
        self.assertTrue(supplied('quarter',56,False))
        price='CSC_VOCAB_SITE\t102\t3\t99\tTEST\tQ\t123\t12\t6'
        plan='CSC_LITE_EXCHANGE\t102\t3\t99\t102\t99\t37\t123\t6\t124\t122\t40\tlayout'
        final='CSC_LIGHT_PLAN_SUPPLY\t102\t3\t99\tQ\t123\t122\t-1'
        def result(*lines):
            return list(windows([price,plan,*lines],{3},{37:'Q',6:'H'}))
        self.assertEqual(result(),[])
        self.assertEqual(result(final)[0]['plot'],123)
        self.assertEqual(result(final,'CSC_LITE_FUTURE_BUYER\t102\t3\t99\t124\tBUYER'),[])

    def test_seller_forecast_needs_a_supplied_layout_and_spare_slot(self):
        with self.assertRaises(RuntimeError):
            seller_preview({LUA:SOURCE.encode()},3,327684,127,through=139)
        trial=seller_preview({LUA:SOURCE.encode()},3,327684,127,through=137)
        code=trial[LUA].decode()
        vm=LuaRuntime()
        vm.compile(code)
        gate=code[code.index('        -- Diagnostic. Use the actual post-conflict'):
                  code.index('\n    end',code.index('        -- Diagnostic. Use the actual post-conflict'))]
        offer=code[code.index('        local trial=snapshot.testSeller'):]
        offer=offer[:offer.index('\n        publish(')]
        vm.execute("""
            local workshop,id,turn,pid,ix=0,3,127,3,37
            local chosen={GetID=function()return 327684 end}
            local center={GetProperty=function()end}
            local city,Players=chosen,{}
            local q={GetOwner=function()return 3 end,GetDistrictType=function()return -1 end}
            local Map={GetPlotByIndex=function()return q end}
            local function producerUnlocked(_,_,_,item)return item.BuildingType~='LOCKED' end
            local function print()end
            local investments={[37]={{role='producer',stage=2,building={BuildingType='LOCKED'}},
                {role='producer',stage=2,building={BuildingType='MILL'}},
                {role='customer',stage=2,building={BuildingType='BUYER'}}}}
            local plan={quarter=37,source=2545,seller=327684,step='layout'}
            local cue={target=2545,gain=12,margin=6}
            local ring={baseWorking=1}
            local function check(first,second)
                local snapshot={chosenExchange=plan,supplierRings={[37]={[2545]=ring}}}
            """ + gate + '\n' + offer + """
                return (second or first or {}).name
            end
            assert(check()=='MILL' and check({name='OTHER'})=='MILL')
            assert(check({name='OTHER'},{name='KEEP'})=='KEEP')
            ring.baseWorking=0;assert(not check());ring.baseWorking=1
            cue.margin=0;assert(not check());cue.margin=6
            plan.step='customer';assert(not check());plan.step='quarter'
            assert(check()=='MILL')
            turn=137;assert(check()=='MILL')
            turn=138;assert(not check())
        """)

    def test_founding_event_waits_for_available_ring_and_deduplicates(self):
        vm = LuaRuntime()
        code = variant({LUA: SOURCE.encode()}, 2, 45, 70, 'founding')[LUA].decode()
        vm.compile(code)
        event = code[code.index('-- Diagnostic for one newly founded'):code.index('local function wakeCity(')]
        result = vm.execute("""
            local print=function()end
            local calls,n,pop=0,5,0
            local function eligibleSeat()return true end
            local c={GetProperty=function()end,GetX=function()return 1 end,GetY=function()return 7 end,
                     GetPopulation=function()return pop end}
            local center={GetOwner=function()return 2 end, GetDistrictType=function()return 0 end,
                          GetIndex=function()return 101 end}
            local Map={GetPlot=function()return center end,
                       GetAdjacentPlot=function(x,y,k) if k<n then return center end end}
            local Game={GetCurrentGameTurn=function()return 70 end}
            local CityManager={GetCity=function()return c end}
            local function reviewCity(city,q,p,t,first)
                assert(city==c and q==center and first and p==2 and t==70)
                calls=calls+1
            end
            local district,land,people
            local Events={DistrictAddedToMap={Add=function(f)district=f end},
                CityTileOwnershipChanged={Add=function(f)land=f end},
                CityPopulationChanged={Add=function(f)people=f end}}
        """ + event + """
            district(2,11,45)
            n=6
            land(2,45)
            pop=1
            district(1,11,45)
            people(2,44)
            local before=calls
            people(2,45)
            land(2,45)
            district(2,11,45)
            return before,calls
        """)
        self.assertEqual(result,(0,1))

    def test_only_the_named_city_gets_an_early_survey(self):
        for mode, counts in [('normal', (0, 1)), ('early', (1, 2)), ('omit', (0, 0))]:
            with self.subTest(mode=mode):
                vm = LuaRuntime()
                code = variant({LUA: SOURCE.encode()}, 2, 45, 70, mode)[LUA].decode()
                vm.compile(code)
                publication = code[code.index('local function reviewCity('):]
                start = publication.index("        if id==2 and chosen:GetID()==45" if mode == 'omit'
                                          else '        update(chosen,chosenCenter,id,profile,cue,turn)')
                end = publication.index('    if servicePolicy then\n        servicePolicy.review(')
                event = code[code.index('-- Diagnostic for one newly founded'):code.index('local function wakeCity(')]
                measured = vm.execute("""
                    local print=function()end
                    local t,updates,ordinary=70,0,0
                    local function update()updates=updates+1 end
                    local function eligibleSeat()return true end
                    local city={GetProperty=function()end,GetID=function()return 45 end,
                        GetX=function()return 5 end,GetY=function()return 6 end}
                    local function reviewCity(chosen,chosenCenter,id,turn,firstOnly)
                        local profile,cue={district={DistrictType='example'}},{}
                        do
                """ + publication[start:end] + """
                        ordinary=ordinary+1
                    end
                    local action
                    local Events={PlayerTurnDeactivated={Add=function(f)action=f end}}
                    local CityManager={GetCity=function(p,c)if c==45 then return city end end}
                    local Map={GetPlot=function()return {GetIndex=function()return 10 end}end}
                    local Game={GetCurrentGameTurn=function()return t end}
                """ + event + """
                    action(1)
                    action(2)
                    action(2)
                    local afterSettlement=updates
                    t=71
                    action(2)
                    reviewCity(city,nil,2,t)
                    local afterNormal=updates
                    reviewCity(city,nil,1,t)
                    reviewCity(city,nil,2,t+1)
                    return afterSettlement,afterNormal,updates-afterNormal,ordinary
                """)
                self.assertEqual(measured, (*counts, 2, 3))
