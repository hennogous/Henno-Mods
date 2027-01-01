"""Governor interactions with the shipping transaction and route catalogues."""
import unittest

import route_fixture
from test_population_catalogue import GAMEPLAY, compile_catalogue, make_world, plain


class GovernorEconomy(unittest.TestCase):
    def test_credit_follows_customer_and_leaves_seller_gold_rate_alone(self):
        for gold in (True, False):
            db = compile_catalogue(gold=gold)
            self.addCleanup(db.close)
            for population, unique in ((5, False), (10, True), (15, False), (20, True)):
                vm = make_world(db, population, unique)
                vm.execute(GAMEPLAY.read_text(encoding="utf-8-sig"))

                def snapshot(governed):
                    vm.globals().buyer = governed
                    vm.execute("""
                        for i,c in ipairs(CITY_LIST) do
                            c.properties.CSC_CONSUMER_CREDIT = (i == buyer) and 1 or nil
                        end
                        CSC_RefreshCustomerPopulationReturns()
                    """)
                    return [c["city"] for c in plain(vm.globals().properties())]

                base = snapshot(0)
                self.assertEqual(snapshot(1)[2], base[2])
                on = snapshot(3)
                for i in (0, 1, 3):
                    rates = [k for k in base[i] if k.endswith("_AMOUNT_Q8")]
                    self.assertEqual(len(rates), 1)
                    rate = rates[0]
                    self.assertEqual(on[i][rate + "_CREDIT"], base[i][rate])
                    self.assertEqual({k:v for k,v in on[i].items() if "_CREDIT" not in k}, base[i])
                customer = [k for k in base[2] if k.endswith("_AMOUNT_Q8")]
                self.assertEqual(len(customer), 3)
                for k in customer:
                    self.assertLessEqual(abs(on[2][k] - 2*base[2][k]), 1)
                for k in base[2]:
                    if "STAGE_4" in k:
                        self.assertEqual(on[2][k], base[2][k])
                self.assertEqual(snapshot(0), base)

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
