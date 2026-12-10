"""Check which stock changes make an existing city review due."""
import unittest

from lupa.lua51 import LuaRuntime

from lightweight_guidance import responsive_reviews_source


class ResponsiveReviews(unittest.TestCase):
    def setUp(self):
        self.make_lua(False)

    def make_lua(self, coalesce_growth_reviews):
        self.lua = LuaRuntime()
        self.lua.execute("""
            local function event()
                local e={}
                e.Add=function(f)e.fire=f end
                return e
            end
            Events={CityPopulationChanged=event(),CityProductionChanged=event(),BuildingChanged=event(),
                ImprovementChanged=event(),ResourceRemovedFromMap=event()}
            GameEvents={OnImprovementPillaged=event()}
            servicePolicy={};human=false; singlePlayer=function()return true end;advance=function()end
            Players={[2]={IsHuman=function()return human end}}
            Game={GetCurrentGameTurn=function()return 55 end,GetProperty=function()return 0 end}
            reviewInterval=12;lastReview='review'
            function city(id)
                return {review=47,GetProperty=function(c,k)return c[k]end,
                    SetProperty=function(c,k,v)c[k]=v end,GetID=function()return id end,GetOwner=function()return 2 end,
                    GetX=function()return id end,GetY=function()return 0 end}
            end
            customer=city(1);producer=city(2)
            customer.GetBuildings=function()return {HasBuilding=function()return true end,IsPillaged=function()return false end}end
            CityManager={GetCity=function()return customer end}
            allowed=2;used=2
            ExposedMembers={CSC_Adjacency={GetDistrictCapacity=function()return {allowed=allowed,used=used}end}}
            investments={{ {building={Index=12,Hash=112}} }};profiles={[36]={}}
            q={GetOwner=function()return 2 end,GetDistrictType=function()return 36 end,GetIndex=function()return 17 end}
            Cities={GetPlotPurchaseCity=function()return producer end}
            resource=9;pillaged=false;visible=true
            validHosts={[36]={[9]={[4]=true}}};visibleResource=function()return visible end
            p={GetOwner=function()return 2 end,GetResourceType=function()return resource end,
                GetImprovementType=function()return 4 end,IsImprovementPillaged=function()return pillaged end,
                GetProperty=function(p,k)return p[k]end,SetProperty=function(p,k,v)p[k]=v end}
            p.GetX=function()return 3 end;p.GetY=function()return 4 end
            p.GetDistrictType=function()return -1 end
            replacements={[72]=7}
            q.GetX=function()return 4 end;q.GetY=function()return 4 end
            investments[36]={{role='customer',stage=2,host=7,building={Index=13,Hash=113}},
                             {role='producer',stage=2,host=36,building={Index=14,Hash=114}}}
            function acrossBorder()
                producer.GetBuildings=customer.GetBuildings
                CityManager.GetCity=function()return producer end
                kind=72;buyerOwner=2
                host={GetOwner=function()return buyerOwner end,GetDistrictType=function()return kind end}
                Cities.GetPlotPurchaseCity=function(plot)return plot==host and customer or producer end
                Map.GetPlot=function(x)return x==4 and q or p end
                Map.GetAdjacentPlot=function(x,y,i)
                    if i==1 then return x==4 and host or q end
                end
            end
            Map={GetPlot=function()return p end,GetPlotByIndex=function()return p end,
                GetAdjacentPlot=function(x,y,i)if i==1 then return q end end}
        """)
        self.lua.execute(responsive_reviews_source(coalesce_growth_reviews))

    def test_slot_and_queue_wake_one_city(self):
        self.lua.execute("Events.CityPopulationChanged.fire(2,1)")
        self.assertEqual(self.lua.eval('customer.review'),47)
        self.lua.execute("allowed=3;Events.CityPopulationChanged.fire(2,1)")
        self.assertEqual(self.lua.eval('customer.review'),43)
        self.lua.execute("customer.review=54;Events.CityProductionChanged.fire(2,1,0,112)")
        self.assertEqual(self.lua.eval('customer.review'),54)
        self.lua.execute("Events.CityProductionChanged.fire(2,1,1,112)")
        self.assertEqual(self.lua.eval('customer.review'),43)
        self.lua.execute("customer.review=54;human=true;Events.CityProductionChanged.fire(2,1,1,12)")
        self.assertEqual(self.lua.eval('customer.review'),54)

    def test_growth_deferral_preserves_new_slots_and_other_wakes(self):
        self.make_lua(True)
        self.lua.execute("""
            allowed=3;Events.CityPopulationChanged.fire(2,1)
            assert(customer.review==43)
            customer.review=54;customer.CSC_AI_LITE_URGENT_2=nil
            Events.CityPopulationChanged.fire(2,1);Events.CityPopulationChanged.fire(2,1)
            assert(customer.review==46 and customer.CSC_AI_LITE_URGENT_2==nil)
            Events.CityProductionChanged.fire(2,1,1,12)
            assert(customer.review==43 and customer.CSC_AI_LITE_URGENT_2==55)

            customer.review=54;customer.CSC_AI_LITE_URGENT_2=nil
            used=3;Events.CityPopulationChanged.fire(2,1)
            assert(customer.review==54 and customer.CSC_AI_LITE_URGENT_2==nil)
            used=2;Events.CityPopulationChanged.fire(2,1)
            assert(customer.review==43 and customer.CSC_AI_LITE_URGENT_2==55)
        """)

    def test_worked_plot_notification_and_pillage(self):
        self.lua.execute("Events.ImprovementChanged.fire(3,4)")
        self.assertEqual(self.lua.eval('producer.review'),43)
        self.lua.execute("producer.review=54;Events.ImprovementChanged.fire(3,4)")
        self.assertEqual(self.lua.eval('producer.review'),54)
        self.lua.execute("pillaged=true;GameEvents.OnImprovementPillaged.fire(55,4)")
        self.assertEqual(self.lua.eval('producer.review'),43)
        self.lua.execute("producer.review=54;visible=false;pillaged=false;Events.ImprovementChanged.fire(3,4)")
        self.assertEqual(self.lua.eval('producer.review'),54)

    def test_seller_and_supply_changes_reach_a_mapped_neighboring_buyer(self):
        self.lua.execute("acrossBorder();Events.BuildingChanged.fire(4,4,14,2,2)")
        self.assertEqual(self.lua.eval('customer.review'),43)
        self.lua.execute("customer.review=54;Events.BuildingChanged.fire(4,4,14,2,2)")
        self.assertEqual(self.lua.eval('customer.review'),54)
        self.lua.execute("Events.ImprovementChanged.fire(3,4)")
        self.assertEqual(self.lua.eval('customer.review'),43)
        self.lua.execute("customer.review=54;pillaged=true;GameEvents.OnImprovementPillaged.fire(55,4)")
        self.assertEqual(self.lua.eval('customer.review'),43)
        self.lua.execute("customer.review=54;kind=8;pillaged=false;Events.ImprovementChanged.fire(3,4)")
        self.assertEqual(self.lua.eval('customer.review'),54)
        self.lua.execute("kind=7;buyerOwner=3;pillaged=true;Events.ImprovementChanged.fire(3,4)")
        self.assertEqual(self.lua.eval('customer.review'),54)

    def test_customer_building_updates_neighboring_producer(self):
        self.lua.execute("Events.BuildingChanged.fire(3,4,20,2,1)")
        self.assertEqual(self.lua.eval('producer.review'),47)
        self.lua.execute("Events.BuildingChanged.fire(3,4,12,2,1)")
        self.assertEqual((self.lua.eval('customer.review'),self.lua.eval('producer.review')),(43,43))
        self.lua.execute("producer.review=54;Events.BuildingChanged.fire(3,4,12,2,1)")
        self.assertEqual(self.lua.eval('producer.review'),54)

    def test_harvest_wakes_mapped_owner_once_after_the_deposit_disappears(self):
        self.lua.execute("Events.ResourceRemovedFromMap.fire(3,4,9)")
        self.assertEqual(self.lua.eval('producer.review'),47)
        self.lua.execute("resource=-1;Events.ResourceRemovedFromMap.fire(3,4,6)")
        self.assertEqual(self.lua.eval('producer.review'),47)
        self.lua.execute("visible=false;Events.ResourceRemovedFromMap.fire(3,4,9)")
        self.assertEqual(self.lua.eval('producer.review'),47)
        self.lua.execute("visible=true;Events.ResourceRemovedFromMap.fire(3,4,9)")
        self.assertEqual(self.lua.eval('producer.review'),43)
        self.lua.execute("producer.review=54;Events.ResourceRemovedFromMap.fire(3,4,9)")
        self.assertEqual(self.lua.eval('producer.review'),54)

    def test_spare_review_only_renews_current_demand_after_urgent_work(self):
        self.lua.execute("""
            third=city(3);fourth=city(4)
            third.review=42;fourth.review=42;producer.review=39
            local cities={fourth,third,producer,customer}
            empire={GetID=function()return 2 end,GetCities=function()
                return {Members=function()return ipairs(cities) end} end}
            extra={}
            function reviewCity(c,center,pid,t) extra[#extra+1]=c:GetID();c.review=t end
            servicePolicy.noteDemand(third,42)
            servicePolicy.noteDemand(fourth,42)
            servicePolicy.noteDemand(producer,38)
            servicePolicy.reviewUrgentCity(empire,53,customer)
            assert(#extra==0)
            producer.CSC_AI_LITE_URGENT_2=52
            servicePolicy.reviewUrgentCity(empire,54,customer)
            assert(#extra==1 and extra[1]==2)
            servicePolicy.reviewUrgentCity(empire,55,customer)
            assert(#extra==2 and extra[2]==3)
            servicePolicy.reviewUrgentCity(empire,56,customer)
            assert(#extra==3 and extra[3]==4)
            servicePolicy.reviewUrgentCity(empire,70,customer)
            assert(#extra==3)
        """)

    def test_optional_slot_honors_oldest_event_and_stable_city_tie(self):
        self.lua.execute("""
            third=city(3);fourth=city(4)
            function reviewCity(c)extra[#extra+1]=c:GetID() end
            local cities={fourth,third,producer,customer}
            empire={GetID=function()return 2 end,GetCities=function()
                return {Members=function()return ipairs(cities) end} end}
            key='CSC_AI_LITE_URGENT_2'
            customer:SetProperty(key,48);producer:SetProperty(key,53)
            third:SetProperty(key,50);fourth:SetProperty(key,50)
            extra={};servicePolicy.reviewUrgentCity(empire,55,customer)
        """)
        self.assertEqual(self.lua.eval('#extra'),1)
        self.assertEqual(self.lua.eval('extra[1]'),3)
        self.assertIsNone(self.lua.eval('customer:GetProperty(key)'))
        self.assertEqual(self.lua.eval('fourth:GetProperty(key)'),50)
