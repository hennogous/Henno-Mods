"""Verify narrow event updates before the next global pass can repair a miss."""
import unittest

from test_population_catalogue import GAMEPLAY, compile_catalogue, make_world


class PopulationEvents(unittest.TestCase):
    def setUp(self):
        db = compile_catalogue()
        self.addCleanup(db.close)
        self.vm = make_world(db, unique=True)
        self.vm.execute('''
            local function events()
                return setmetatable({}, {__index=function(t,k)
                    local event={}
                    event.Add=function(f) event.fire=f end
                    t[k]=event
                    return event
                end})
            end
            Events, GameEvents = events(), events()
            buyer, seller = CITY_LIST[3], CITY_LIST[1]
            remote = addCity(5,9,37)
            district(remote,'CSC_BAKERS_QUARTER',50)
            building(remote,'CSC_BAKERS_BAKERY',50)
            link(50,301)
            remoteReads, writes = 0, 0
            for _,city in ipairs(CITY_LIST) do
                for _,obj in ipairs({city,Map.GetPlot(city:GetX(),city:GetY())}) do
                    local write=obj.SetProperty
                    obj.SetProperty=function(self,k,v)
                        writes=writes+1
                        write(self,k,v)
                    end
                end
            end
            local read=remote.GetProperty
            remote.GetProperty=function(self,k)
                remoteReads=remoteReads+1
                return read(self,k)
            end
        ''')
        self.vm.execute(GAMEPLAY.read_text(encoding='utf-8-sig'))
        self.vm.execute('''
            assert(writes==0)
            -- The first synchronized callback must reconcile even remote cities.
            GameEvents.PlayerTurnStarted.fire(1)
            assert(writes>0 and remoteReads>0)
            remoteReads,writes=0,0
            function check(remoteExpected)
                assert((remoteReads>0)==remoteExpected,'unexpected owner coverage')
                local before=writes
                CSC_RefreshCustomerPopulationReturns()
                assert(writes==before,'full scan corrected an incomplete event refresh')
                remoteReads,writes=0,0
            end
        ''')

    def test_population_and_owner_isolation(self):
        self.vm.execute('''
            buyer.population=21
            Events.CityPopulationChanged.fire(1,3)
            assert(writes>0)
            check(false)
            seller.population=15
            GameEvents.PlayerTurnStarted.fire(1)
            assert(writes>0)
            check(false)
            Events.CityProductionCompleted.fire(1,3)
            assert(writes==0)
            check(false)
        ''')

    def test_damage_repair_and_last_seller_loss(self):
        self.vm.execute('''
            local index=GameInfo.Buildings.BUILDING_UNIQUE_MARKET.Index
            buyer.buildings[index].pillaged=true
            Events.BuildingChanged.fire(301,0,index,1,3)
            assert(writes>0)
            check(false)
            buyer.buildings[index].pillaged=false
            Events.BuildingAddedToMap.fire(301,0,index,1,3)
            assert(writes>0)
            check(false)
            for _,district in pairs(seller.districts) do district.pillaged=true end
            Events.DistrictPillaged.fire(1,10,1,10,0)
            assert(writes>0)
            check(false)
            CITY_LIST[2].buildings={}
            Events.BuildingRemovedFromMap.fire(20,0,index)
            assert(writes>0)
            check(true)
        ''')

    def test_capture_changes_both_owners_and_clears_old_bits(self):
        self.vm.execute('''
            buyer.owner=37
            Events.CityTransfered.fire(37,3,1)
            assert(writes>0)
            check(true)
            buyer.population=6
            GameEvents.PlayerTurnStarted.fire(37)
            assert(writes>0)
            check(true)
            buyer.owner=1
            Events.CityTransfered.fire(1,3,37)
            assert(writes>0)
            check(true)
        ''')

    def test_ambiguous_events_and_numeric_turn_do_not_select_an_owner(self):
        self.vm.execute('''
            for _,id in ipairs({-1,99}) do
                Events.CityPopulationChanged.fire(id,3)
                check(true)
            end
            Events.BuildingChanged.fire(301,0)
            check(true)
            GameEvents.OnGameTurnStarted.fire(1)
            check(true)
            Events.DistrictRemovedFromMap.fire(1,21,2)
            check(true)
        ''')


if __name__ == '__main__':
    unittest.main()
