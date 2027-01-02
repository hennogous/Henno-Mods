"""Governor interactions with the shipping transaction and route catalogues."""
import unittest

import route_fixture
from test_population_catalogue import GAMEPLAY, compile_catalogue, make_world, plain


class GovernorEconomy(unittest.TestCase):
    def test_city_tooltips_split_all_specialist_yields_and_subsidies_once(self):
        from lupa.lua51 import LuaRuntime
        from population_catalogue_fixture import MOD

        vm = LuaRuntime()
        vm.execute("""
            UI = {}
            ContextPtr = {GetID=function() return 'ReportScreen' end}
            Events = {LoadGameViewStateDone={Add=function(f) install=f end}}
            local kind = 'BUILDING_CSC_SUBSIDY_DISTRICT_HOLY_SITE_1'
            local name = 'LOC_GOVERNOR_PROMOTION_MERCHANT_RENEWABLE_ENERGY_NAME'
            GameInfo = {Buildings={{BuildingType='SHRINE'}, {BuildingType=kind}, {BuildingType='TEMPLE'}}}
            GameInfo.Districts = {}
            YieldTypes = {FOOD=0, PRODUCTION=1, GOLD=2, SCIENCE=3, CULTURE=4, FAITH=5}
            local sites = {}
            local function site(kind, workers, rate, complete)
                local i = #sites+1
                GameInfo.Districts[i] = {DistrictType='DISTRICT_'..kind}
                local d = {workers=workers}
                function d:GetType() return i end
                function d:IsComplete() return complete end
                function d:GetX() return i end
                function d:GetY() return 0 end
                function d:GetWorkerCount() return self.workers end
                function d:GetYield(y) return rate[y] or 0 end
                sites[i] = d
                return d
            end
            site('CITY_CENTER', 1, 2, true)
            site('WONDER', 1, 4, true)
            site('CAMPUS', 1, 3, false)
            holy = site('HOLY_SITE', 3, {[0]=2, [4]=1, [5]=3}, true)
            bakers = site('CSC_BAKERS_QUARTER', 2, {[0]=3, [1]=1, [2]=2, [3]=1, [4]=2}, true)
            Map = {GetPlot=function(x,y) return sites[x] end}
            city = {GetDistricts=function() return {Members=function() return ipairs(sites) end} end}
            Locale = {Lookup=function(key, amount)
                assert(key=='LOC_CSC_WORKED_TILES_TOOLTIP' or key=='LOC_CSC_SPECIALIST_YIELD_TOOLTIP')
                return '+'..amount..(key=='LOC_CSC_WORKED_TILES_TOOLTIP' and ' from Worked Tiles' or ' from Specialists')
            end}
            function GetCityData(city, text, ordinary)
                if ordinary then return {FoodPerTurnToolTip=text, Buildings={}, BuildingsAndDistricts={}} end
                local workers = holy.workers
                return {FoodPerTurn=30, FoodPerTurnToolTip=text, BuildingsNum=3,
                    ProductionPerTurnToolTip='+4.5 from Worked Tiles',
                    GoldPerTurnToolTip='+4 from Worked Tiles[NEWLINE]+1 from Districts',
                    SciencePerTurnToolTip='+6 from Population[NEWLINE]+4 from Worked Tiles',
                    CulturePerTurnToolTip='+8 from Worked Tiles',
                    FaithPerTurnToolTip='+9 from Worked Tiles',
                    Buildings={{Name='Shrine'},{Name=name},{Name=name}},
                    BuildingsAndDistricts={{Buildings={{Type='SHRINE'},
                        {Type=kind,isBuilt=true,Citizens=workers},
                        {Type='BUILDING_CSC_SUBSIDY_DISTRICT_HOLY_SITE_2',isBuilt=true,Citizens=workers}}}}}
            end
        """)
        vm.execute((MOD / "Lua_UI/Notifications_Suk_MCUIS/CSC_ServicePresentation.lua").read_text(encoding="utf-8-sig"))
        vm.execute("""
            install()
            install()
            local text = '+6 from Buildings[NEWLINE]+24 from Worked Tiles'
            local d = GetCityData(city, text)
            assert(d.FoodPerTurn==30 and d.BuildingsNum==1 and #d.Buildings==1)
            assert(#d.BuildingsAndDistricts[1].Buildings==1)
            assert(d.FoodPerTurnToolTip=='+6 from Buildings[NEWLINE]+12 from Worked Tiles[NEWLINE]+12 from Specialists')
            assert(d.ProductionPerTurnToolTip=='+2.5 from Worked Tiles[NEWLINE]+2 from Specialists')
            assert(d.GoldPerTurnToolTip=='+4 from Specialists[NEWLINE]+1 from Districts')
            assert(d.SciencePerTurnToolTip=='+6 from Population[NEWLINE]+2 from Worked Tiles[NEWLINE]+2 from Specialists')
            assert(d.CulturePerTurnToolTip=='+1 from Worked Tiles[NEWLINE]+7 from Specialists')
            assert(d.FaithPerTurnToolTip=='+9 from Specialists')
            holy.workers = 0
            assert(GetCityData(city, text).FaithPerTurnToolTip=='+9 from Worked Tiles')
            assert(GetCityData(city, text, true).FoodPerTurnToolTip==
                '+6 from Buildings[NEWLINE]+18 from Worked Tiles[NEWLINE]+6 from Specialists')
            assert(GetCityData(city, '+6 from Worked Tiles', true).FoodPerTurnToolTip=='+6 from Specialists')
            assert(GetCityData(city, '+24 custom').FoodPerTurnToolTip=='+24 custom')
            assert(GetCityData(city, '+1 from Worked Tiles').FoodPerTurnToolTip=='+1 from Worked Tiles')
            bakers.workers = 0
            assert(GetCityData(city, text).FoodPerTurnToolTip==text)
            local raw = {BuildingTypes={1,2,3}, BuildingNames={'Shrine','Hidden','Temple'},
                BuildingsPillaged={false,false,true}, Yields={YIELD_FOOD=6}}
            local plot = CSC_ServicePresentation.VisiblePlotData(raw)
            assert(#raw.BuildingTypes==3 and #plot.BuildingTypes==2 and plot.BuildingTypes[2]==3)
            assert(plot.BuildingNames[2]=='Temple' and plot.BuildingsPillaged[2] and plot.Yields.YIELD_FOOD==6)
        """)

    def test_subsidy_tiers_count_professions_and_cap_at_two(self):
        import sqlite3
        from population_catalogue_fixture import MOD

        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript((MOD.parent / "project/tools/gameplay_contracts/fixture.sql").read_text())
        db.execute("CREATE TEMP TABLE CSC_CityObservers(Property, Kind)")
        for district, count in (("CITY_CENTER", 1), ("WONDER", 1), ("COMMERCIAL_HUB", 1), ("HOLY_SITE", 3)):
            for i in range(count):
                building = f"BUILDING_CSC_{district}_{i}_SERVICE"
                db.execute("INSERT INTO Buildings(BuildingType, PrereqDistrict) VALUES (?,?)",
                           (building, "DISTRICT_" + district))
                # Two roots can observe the same Service.
                for _ in range(2):
                    db.execute("INSERT INTO CSC_CityObservers VALUES (?, 'SERVICE')", ("CSC_HOST_" + building,))
        sql = (MOD / "Data/CSC_IndustryPolicyEffects.sql").read_text(encoding="utf-8-sig")
        db.executescript(sql[sql.index("CREATE TEMP TABLE CSC_Subsidies"):sql.index("DROP TABLE CSC_Subsidies")])
        rows = db.execute("""SELECT PrereqDistrict, COUNT(*), SUM(YieldChange)
            FROM Buildings JOIN Building_CitizenYieldChanges USING(BuildingType)
            JOIN Buildings_XP2 USING(BuildingType) JOIN CivilopediaPageExcludes ON PageId=BuildingType
            WHERE YieldType='YIELD_FOOD' AND InternalOnly=1 AND Pillage=0 AND CitizenSlots=0
            GROUP BY PrereqDistrict ORDER BY PrereqDistrict""").fetchall()
        self.assertEqual(rows, [("DISTRICT_COMMERCIAL_HUB", 1, 1), ("DISTRICT_HOLY_SITE", 2, 2)])

    def test_regional_markets_extends_sales_only_at_the_customer(self):
        for gold in (True, False):
            db = compile_catalogue(gold=gold)
            self.addCleanup(db.close)
            for population, unique in ((5, False), (10, True), (15, False), (20, True)):
                vm = make_world(db, population, unique)
                vm.execute(GAMEPLAY.read_text(encoding="utf-8-sig"))
                # Two Bakeries and a Tailor sell to the same Market. The Tailor
                # also sells to a Temple. Keep the first Bakery adjacent, move
                # the other three sales out and leave specialty sites alone.
                vm.execute("""
                    local adjacent=Map.GetAdjacentPlot
                    reach=1
                    local function moved(a,b)
                        return (a==20 and b==301) or (a==40 and (b==301 or b==305))
                    end
                    Map.GetAdjacentPlot=function(x,y,d)
                        local p=adjacent(x,y,d)
                        if p and reach>1 and moved(x,p:GetX()) then return nil end
                        return p
                    end
                    Map.GetPlotDistance=function(x,y,a,b)
                        if moved(x,a) then return reach end
                        for i=0,5 do
                            local p=adjacent(x,y,i)
                            if p and p:GetX()==a then return 1 end
                        end
                        return 3
                    end
                """)

                def snapshot(governed, distance):
                    vm.globals().buyer = governed
                    vm.globals().reach = distance
                    vm.execute("""
                        for i,c in ipairs(CITY_LIST) do
                            c.properties.CSC_REGIONAL_MARKETS = (i == buyer) and 1 or nil
                        end
                        CSC_RefreshCustomerPopulationReturns()
                    """)
                    return plain(vm.globals().properties())

                local = snapshot(0, 1)
                self.assertEqual(local[2]["plot"]["CSC_MARKET_GOODS"], 3)
                adjacent = snapshot(3, 1)
                self.assertEqual(adjacent[2]["city"].pop("CSC_REGIONAL_MARKETS"), 1)
                self.assertEqual(adjacent, local)
                distant = snapshot(0, 2)
                self.assertNotEqual(local[1]["city"], distant[1]["city"])
                self.assertNotEqual(local[3]["city"], distant[3]["city"])
                self.assertEqual(snapshot(2, 2)[2], distant[2])
                active = snapshot(3, 2)
                active[2]["city"].pop("CSC_REGIONAL_MARKETS")
                # All ordinary amounts match adjacency, even on the seller
                # with two buyers. Only the adjacent Bakery grants an Amenity.
                local[2]["plot"]["CSC_MARKET_GOODS"] = 1
                self.assertEqual(active, local)
                self.assertEqual(snapshot(0, 2), distant)
                far = snapshot(3, 3)
                far[2]["city"].pop("CSC_REGIONAL_MARKETS")
                self.assertEqual(far, distant)

    def test_only_stage_three_service_rewards_use_the_regional_gate(self):
        # Exercise the shipping attachments for all playable Quarters. These
        # literal native rows precede the late, shared policy generator.
        from population_catalogue_fixture import MOD, NATIVE, statements
        import re
        import sqlite3

        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript((MOD.parent / "project/tools/gameplay_contracts/fixture.sql").read_text())
        db.execute("ALTER TABLE Requirements ADD COLUMN Inverse INTEGER DEFAULT 0")
        for industry in ("BAKERS", "TAILORS", "APOTHECARIES"):
            for stmt in statements((MOD / f"Data/CSC_Q_{industry}.sql").read_text(encoding="utf-8-sig")):
                target = re.match(r"INSERT(?: OR IGNORE)? INTO (\w+)", stmt)
                if target and target[1] in NATIVE and "VALUES" in stmt and "STAGE_3" in stmt:
                    db.execute(stmt)
        script = (MOD / "Data/CSC_IndustryPolicyEffects.sql").read_text(encoding="utf-8-sig")
        before = dict(db.execute("SELECT ModifierId, OwnerRequirementSetId FROM Modifiers"))
        db.executescript(script[script.index("CREATE TEMP TABLE CSC_RegionalRoots"):])
        for industry in ("BAKERS", "TAILORS", "APOTHECARIES"):
            key = "CSC_REGIONAL_" + industry
            def rules(gate):
                return {r[0] for r in db.execute(
                    "SELECT RequirementId FROM RequirementSetRequirements WHERE RequirementSetId=?", (gate,))}
            effects = db.execute("SELECT ModifierId,OwnerRequirementSetId FROM Modifiers "
                                 "WHERE SubjectRequirementSetId=?", (key + "_VENUE",)).fetchall()
            self.assertEqual(len(effects), 2)
            for effect, owner in effects:
                self.assertNotIn("SERVICE_ATTACH", effect)
                self.assertEqual(owner, key + "_SUPPLY")
                expected = rules(before[effect])
                expected.remove("REQ_CSC_" + industry + "_HAS_ADJ_STAGE_3_SERVICE_CUSTOMER")
                self.assertEqual(rules(owner), expected)
                self.assertEqual(len(expected), 2)
            self.assertEqual(rules(key + "_VENUE"), {key + "_LOCAL", key + "_REMOTE"})
            distant = rules(key + "_DISTANT")
            self.assertIn("REQ_CSC_SECOND_RING", distant)
            self.assertIn(key + "_OPEN", distant)
            self.assertEqual(len(distant), 4)

    def test_exhibition_and_previews(self):
        db = compile_catalogue()
        self.addCleanup(db.close)
        vm = make_world(db)
        route_fixture.bind(vm)
        vm.execute("""
            Locale = {Lookup=function(k,a) return k .. (a or "") end}
            Game = {GetLocalPlayer=function() return 1 end}
            GameInfo.Policies={POLICY_CSC_NATIONAL_MARKET={Index=1}}
            for channel in GameInfo.CSC_TradeRouteChannels() do
                GameInfo.Buildings[channel.ProducerBuildingType].Name=channel.ProducerBuildingType
            end
            Players={}
            for i=1,2 do
                Players[i]={GetCities=function()return {FindID=function(_,id)return CITY_LIST[id]end}end,
                    GetProperty=function()return 0 end,
                    GetCulture=function()return {IsPolicyActive=function()return market end}end}
            end
            for _,c in ipairs(CITY_LIST) do
                function c:GetName()return "City"..self.id end
                function c:GetTrade()return {GetOutgoingRoutes=function()return routes end}end
            end
        """)
        for file in ("CSC_ExhibitionGoods.lua", "CSC_ExhibitionSupport.lua"):
            vm.execute((route_fixture.MOD/"Lua_UI/TradeRoutes"/file).read_text())
        vm.execute("""
            function GetYieldsForRoute(origin,destination,reverse)
                return {TooltipText=reverse and "destination" or "origin",Amount=3}
            end
        """)
        vm.execute((route_fixture.MOD/"Lua_UI/TradeRoutes/CSC_ExhibitionChooser.lua").read_text())
        vm.execute("""
            local E=CSC_ExhibitionGoods
            local a,b,c,t=(table.unpack or unpack)(CITY_LIST)
            local center=Map.GetPlot(c:GetX(),0)
            local function check(n)
                E.Publish(c,center)
                assert((center:GetProperty("CSC_EXHIBITED_GOODS") or 0)==n)
                for _,bit in ipairs({1,2,4,8}) do
                    assert((center:GetProperty("CSC_EXHIBITED_GOODS_BIT_"..bit)or 0)==math.floor(n/bit)%2)
                end
            end
            local function preview(dest,expected,word)
                local text,gain=E.Preview(c,dest)
                assert(gain==expected,text)
                if word then assert(text:find(word),text)else assert(text=="",text)end
            end
            a.properties.CSC_BAKERS_CAFE_SUPPLIED=1
            b.properties.CSC_BAKERS_CAFE_SUPPLIED=1
            preview(a,0)
            c.properties.CSC_GREAT_EXHIBITIONS=1
            c.properties.CSC_BAKERS_IMPORT_CONSUMER_ROUTE=1
            c.properties.CSC_ACTIVE_SERVICES=5
            check(0)
            preview(a,5,"NEW")
            local result=GetYieldsForRoute(c,a)
            assert(result.TooltipText:find("origin") and result.TooltipText:find("NEW") and result.Amount==3)
            assert(GetYieldsForRoute(c,a,true).TooltipText=="destination")
            routes={{DestinationCityPlayer=1,DestinationCityID=1}}
            c.properties.CSC_BAKERS_IMPORT_SPECIALTY_ROUTE=1
            check(1)
            preview(a,0,"RETAINED")
            preview(b,0,"DUPLICATE")
            local rows=E.Read(c)
            E.Describe(c,rows)
            for _,r in ipairs(rows)do if r.present then assert(r.source:find("City1"))end end
            c.properties.CSC_BAKERS_IMPORT_SPECIALTY_ROUTE=2
            check(1)
            district(c,"CSC_BAKERS_QUARTER",600)
            building(c,"CSC_BAKERS_CAFE",600)
            c.properties.CSC_BAKERS_CAFE_SUPPLIED=1
            check(1)
            preview(a,0)
            market=true
            preview(a,0,"DUPLICATE")
            a.owner=2
            preview(a,0)
            c.properties.CSC_BAKERS_IMPORT_SPECIALTY_ROUTE=0
            check(1)
            c.buildings[GameInfo.Buildings.BUILDING_CSC_BAKERS_CAFE.Index].pillaged=true
            check(0)
            c.districts[GameInfo.Districts.DISTRICT_CSC_BAKERS_QUARTER.Index]=nil
            t.owner=2
            t.properties.CSC_TAILORS_FASHION_HOUSE_SUPPLIED=1
            building(t,"CSC_BAKERS_CAFE",601)
            t.properties.CSC_BAKERS_CAFE_SUPPLIED=1
            preview(t,10,"NEW")
            for ch in GameInfo.CSC_TradeRouteChannels()do
                if ch.ChannelId=="TAILORS_FASHION_HOUSE" or ch.ChannelId=="BAKERS_CAFE" then
                    c.properties[ch.ImportProperty]=1
                end
            end
            check(2)
            c.properties.CSC_GREAT_EXHIBITIONS=0
            check(0)
            preview(t,0)
        """)


if __name__ == "__main__":
    unittest.main()
