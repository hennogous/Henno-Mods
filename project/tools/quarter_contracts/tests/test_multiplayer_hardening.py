"""Offline execution only: mutation traces, local lifecycle and queued operations.

Run with the existing isolated lupa dependency on PYTHONPATH. No game connections.
"""
from pathlib import Path
import re
import unittest
import sys
from lupa import LuaRuntime

ROOT = Path(__file__).resolve().parents[4]
LUA = ROOT / 'Civ Supply Chains/Lua_UI'
FIXTURES = Path(__file__).with_name('fixtures')


def load(lua, name):
    if name=='CustomerPopulationReturns/CSC_CustomerPopulationReturns.lua':
        sys.path.insert(0,str(ROOT/'project/tools/transactions'))
        from population_catalogue_fixture import bind_population
        bind_population(lua)
    if name=='WonderServices/CSC_WonderServicePlacement.lua':
        sys.path.insert(0,str(ROOT/'project/tools/transactions'))
        from population_catalogue_fixture import bind_wonder_hosts
        bind_wonder_hosts(lua)
    if name=='ArtProperties/CSC_ArtProperties.lua':
        lua.execute("include = include or function() end")
        lua.execute((LUA/'TradeRoutes/CSC_ExhibitionGoods.lua').read_text())
        lua.execute("GameInfo.CSC_TradeRouteChannelFacts=fixtureInfo({}); GameInfo.CSC_TradeRouteChannels=fixtureInfo({})")
    if name.startswith('TradeRoutes/')and lua.eval('CSC_TradeRouteCore == nil'):
        sys.path.insert(0,str(ROOT/'project/tools/transactions'))
        from route_fixture import bind
        bind(lua)
    lua.execute(re.sub(r'\s*:\s*(?:number|table|string|boolean)\b', '',
                       (LUA / name).read_text(encoding='utf-8-sig')))


def world(reverse=False):
    lua = LuaRuntime(unpack_returned_tuples=True)
    for name in ('cafe_stage4_world.lua', 'fashion_house_world.lua'):
        lua.execute((FIXTURES / name).read_text(encoding='utf-8-sig'))
    lua.execute('''
        function events()
            return setmetatable({}, {__index=function(t,k)
                local callbacks={}; local e={};
                e.Add=function(f) callbacks[#callbacks+1]=f; end;
                e.Fire=function(...) for _,f in ipairs(callbacks) do f(...); end; end;
                rawset(t,k,e); return e;
            end});
        end
        Events=events(); GameEvents=events(); trace={}; queue={}; turn=10;
        localID=0;hostID=0;network=true;
        Game.GetLocalPlayer=function()return localID;end;
        Game.GetCurrentGameTurn=function()return turn;end;
        GameConfiguration.IsNetworkMultiplayer=function()return network;end;
        Network={GetGameHostPlayerID=function()return hostID;end};
        Players[2]=Players[0]; -- second client/host can submit for target owner 0
        local nativePlot=Map.GetPlot;
        Map.GetPlot=function(x,y)
            local p=nativePlot(x,y);
            if not p.logged then
                p.logged=true;local setter=p.SetProperty;
                p.SetProperty=function(self,k,v)
                    trace[#trace+1]='plot:'..self:GetIndex()..':'..k..'='..tostring(v);
                    setter(self,k,v);
                end;
            end;
            return p;
        end;
        local nativeCity=addCity;
        addCity=function(id,pop)
            local c=nativeCity(id,pop);local setter=c.SetProperty;
            c.SetProperty=function(self,k,v)
                trace[#trace+1]='city:'..self.id..':'..k..'='..tostring(v);
                setter(self,k,v);
            end;
            return c;
        end;
        UI.RequestPlayerOperation=function(sender,op,params)
            assert(op==PlayerOperations.EXECUTE_SCRIPT);
            queue[#queue+1]={sender=sender,params=params};
        end;
        function deliver()
            local pending=queue;queue={};
            for _,request in ipairs(pending) do
                GameEvents.CSC_SetBakersTradeRouteProperties.Fire(request.sender,request.params);
            end;
        end;
        function writes()return table.concat(trace,'\\n');end;
        seller=addCity(9,15);customer=addCity(2,10);
        addDistrict(seller,'DISTRICT_CSC_TAILORS_QUARTER',0,0);
        addBuilding(seller,'BUILDING_CSC_TAILORS_FASHION_HOUSE');
        addBuilding(seller,'BUILDING_CSC_TAILORS_TAILOR');
        seller.properties.CSC_TAILORS_TAILOR_SUPPLIED=1;
        seller.properties.CSC_TAILORS_FASHION_HOUSE_SUPPLIED=1;
        seller.properties.CSC_TAILORS_STAGE_2_EFFECT_PRODUCTION=1;
        addDistrict(customer,'DISTRICT_THEATER',1,0);
        addBuilding(customer,'BUILDING_AMPHITHEATER');
        addWonder(customer,'BUILDING_BROADWAY',0,1);
        hasOpera=true;
        customer.routes={{DestinationCityPlayer=0,DestinationCityID=9}};
        trace={};
    ''')
    if reverse:
        lua.execute('''
            local nativePairs=pairs;
            pairs=function(t)
                local keys={};for k in nativePairs(t) do keys[#keys+1]=k;end;
                table.sort(keys,function(a,b)return tostring(a)>tostring(b);end);
                local i=0;return function()i=i+1;local k=keys[i];if k~=nil then return k,t[k];end;end;
            end;
            Players[0].GetCities=(function(base)return function()
                local m=base();local members=m.Members;
                m.Members=function()
                    local all={};for _,c in members()do table.insert(all,1,c);end;
                    local i=0;return function()i=i+1;if all[i]then return i,all[i];end;end;
                end;
                return m;
            end;end)(Players[0].GetCities);
        ''')
    return lua


class MultiplayerHardeningTests(unittest.TestCase):
    def test_service_cards_distinguish_occupations_districts_and_wonders(self):
        lua = world()
        lua.execute('''
            include=function()end
            GameInfo.CSC_MaterialTransactions=fixtureInfo({})
            GameInfo.CSC_QuarterWonderServices=fixtureInfo({{ActivationProperty='WONDER_READY'}})
            GameInfo.Buildings=fixtureInfo({
                {BuildingType='BUILDING_CSC_A_SERVICE',PrereqDistrict='DISTRICT_HOLY_SITE'},
                {BuildingType='BUILDING_CSC_B_SERVICE',PrereqDistrict='DISTRICT_HOLY_SITE'},
                {BuildingType='BUILDING_CSC_C_SERVICE',PrereqDistrict='DISTRICT_WONDER'},
            })
        ''')
        load(lua, 'ArtProperties/CSC_ArtProperties.lua')
        lua.execute('''
            local host=customer.properties
            local function check(districts,services)
                CSC_RefreshCityArtProperties(customer)
                assert((customer.center:GetProperty('CSC_SERVICE_HOSTS') or 0)==districts)
                assert((customer.center:GetProperty('CSC_ACTIVE_SERVICES') or 0)==services)
                assert((customer.center:GetProperty('CSC_EXHIBITED_GOODS') or 0)==0)
            end
            -- Two sources for one occupation still count once.
            host.CSC_HOST_BUILDING_CSC_A_SERVICE=2
            check(1,1)
            host.CSC_HOST_BUILDING_CSC_B_SERVICE=1
            check(1,2)
            host.CSC_GREAT_EXHIBITIONS=1
            check(1,2)
            host.CSC_HOST_BUILDING_CSC_C_SERVICE=1
            host.WONDER_READY=1
            check(1,3)
            host.CSC_HOST_BUILDING_CSC_A_SERVICE=0
            host.CSC_HOST_BUILDING_CSC_B_SERVICE=0
            check(0,1)
            host.CSC_GREAT_EXHIBITIONS=0
            check(0,1)
            host.WONDER_READY=0
            check(0,0)
        ''')

    def test_removing_liangs_quarter_clears_distant_sales_for_the_correct_industry(self):
        lua = world()
        lua.execute('''
            GameInfo.Buildings.BUILDING_CSC_BAKERS_CAFE.PrereqDistrict='DISTRICT_CSC_BAKERS_QUARTER'
            GameInfo.Buildings.BUILDING_CSC_TAILORS_FASHION_HOUSE.PrereqDistrict='DISTRICT_CSC_TAILORS_QUARTER'
            GameInfo.CSC_QuarterFlowBuildings=fixtureInfo({
                {QuarterKey='BAKERS', Stage=4, BuildingType='BUILDING_CSC_BAKERS_CAFE'},
                {QuarterKey='TAILORS', Stage=4, BuildingType='BUILDING_CSC_TAILORS_FASHION_HOUSE'},
            })
            local districts=seller:GetDistricts()
            districts.GetDistrictByType=function(_,i)
                local d=districts:GetDistrict(i)
                d.IsComplete=function()return true end
                return d
            end
            seller.GetDistricts=function()return districts end
            site=Map.GetPlot(0,0)
            site.GetOwner=function()return 0 end
            site.GetDistrictType=function()return seller.districts[5] and 5 or -1 end
            site.GetWorkerCount=function()return 0 end
            supplier=Map.GetPlot(2,0)
            supplier.GetOwner=site.GetOwner
            supplier.GetImprovementType=function()return 1 end
            supplier.IsImprovementPillaged=function()return false end
            Map.GetAdjacentPlot=function()return nil end
            CSC_Adjacency={PlotsInBand=function(p,min,max)
                assert(p==site and min==2 and max==2)
                return {supplier}
            end}
        ''')
        load(lua, 'ArtProperties/CSC_ArtProperties.lua')
        lua.execute('''
            local buyers='BUILDING_CSC_TAILORS_FASHION_HOUSE_CSC_BUYERS'
            seller.properties.CSC_PUTTING_OUT=1
            Events.GovernorPromoted.Fire(0)
            assert(supplier:GetProperty(buyers)==1)
            assert(supplier:GetProperty(buyers..'_REMOTE')==site:GetIndex())
            -- Stale city-center properties must not pay a later district.
            site:SetProperty('CSC_EXHIBITED_GOODS',1)
            site:SetProperty('CSC_EXHIBITED_GOODS_BIT_1',1)
            seller.districts[5]=nil
            Events.DistrictRemovedFromMap.Fire(0,5,9,0,0)
            assert(site:GetProperty('CSC_PUTTING_OUT')==0)
            assert(site:GetProperty('CSC_EXHIBITED_GOODS_BIT_1')==0)
            assert(supplier:GetProperty(buyers)==0)
            assert(supplier:GetProperty(buyers..'_REMOTE')==-1)
        ''')

    def test_regional_service_survives_repair_lag_but_needs_local_supply(self):
        lua = world()
        lua.execute('''
            GameInfo.CSC_MaterialTransactions=fixtureInfo({})
            GameInfo.CSC_QuarterWonderServices=fixtureInfo({})
            GameInfo.Districts.DISTRICT_HOLY_SITE={Index=7}
            GameInfo.DistrictReplaces=fixtureInfo({})
            GameInfo.Buildings=fixtureInfo({
                {Index=14,BuildingType='BUILDING_CSC_TAILORS_TAILOR',PrereqDistrict='DISTRICT_CSC_TAILORS_QUARTER'},
                {Index=15,BuildingType='BUILDING_CSC_TAILORS_STAGE_3_SERVICE',PrereqDistrict='DISTRICT_HOLY_SITE'},
            })
            GameInfo.CSC_QuarterFlowBuildings=fixtureInfo({
                {QuarterKey='TAILORS',Stage=3,BuildingType='BUILDING_CSC_TAILORS_TAILOR'},
            })
            addDistrict(customer,'DISTRICT_HOLY_SITE',1,1)
            local districts=customer:GetDistricts()
            districts.GetDistrictByType=function(_,i)
                return {IsComplete=function()return true end, IsPillaged=function()return false end}
            end
            customer.GetDistricts=function()return districts end
            venue=Map.GetPlot(1,1)
            local producer=Map.GetPlot(0,0)
            producer.GetOwner=function()return 0 end
            producer.GetDistrictType=function()return 5 end
            Map.GetAdjacentPlot=function(x,y,i)if i==3 then return producer end end
            Cities={GetPlotPurchaseCity=function(p)assert(p==producer);return seller end}
        ''')
        load(lua, 'ArtProperties/CSC_ArtProperties.lua')
        lua.execute('''
            local function check(expected)
                CSC_RefreshCityArtProperties(customer)
                assert((venue:GetProperty('CSC_REGIONAL_TAILORS_OPEN') or 0)==expected)
            end
            seller.properties.CSC_REGIONAL_TAILORS_SUPPLIED=1
            check(0)
            -- A repaired Temple can still have a zero host count in this
            -- callback. A stale grant after losing supply is the inverse.
            customer.properties.CSC_REGIONAL_MARKETS=1
            check(1)
            customer.properties.CSC_HOST_BUILDING_CSC_TAILORS_STAGE_3_SERVICE=1
            seller.properties.CSC_REGIONAL_TAILORS_SUPPLIED=0
            check(0)
            seller.properties.CSC_REGIONAL_TAILORS_SUPPLIED=1
            check(1)
            customer.properties.CSC_REGIONAL_MARKETS=0
            check(0)
        ''')

    def test_regional_markets_does_not_change_specialty_sales(self):
        lua = world()
        load(lua, 'CustomerPopulationReturns/CSC_CustomerPopulationReturns.lua')
        lua.execute('''
            local function check(count)
                Events.GovernorChanged.Fire(0)
                -- The Amphitheater and Broadway buy separately across a city boundary.
                assert(customer:GetProperty('CSC_TAILORS_STAGE_4_AMPHITHEATER_CULTURE_RETURN')==count)
                assert(seller:GetProperty('CSC_TAILORS_STAGE_4_FASHION_HOUSE_RETURN')==2*count)
            end
            check(2)
            customer.properties.CSC_REGIONAL_MARKETS=1
            check(2)
            customer.population=15
            check(3)
            customer.population=8
            check(1)
            customer.properties.CSC_REGIONAL_MARKETS=0
            seller.properties.CSC_REGIONAL_MARKETS=1
            check(1)
        ''')

    def test_pillage_refreshes_the_defenders_other_cities_after_sql_settles(self):
        lua = world()
        lua.execute('''
            UnitOperationTypes={PILLAGE=1216730916}
            local unit={GetX=function() return 1 end,GetY=function() return 0 end}
            UnitManager={GetUnit=function(pid,id)
                assert(pid==1)
                if id==42 then return unit end
            end}
            Map.GetPlot(1,0).GetOwner=function() return 0 end
        ''')
        load(lua, 'ArtProperties/CSC_ArtProperties.lua')
        lua.execute('''
            local key='CSC_TAILORS_STAGE_4_EFFECT_TOURISM'
            seller.properties[key]=1
            -- The customer is in a different city. During this callback the
            -- native modifier still reports the Service as active.
            GameEvents.BuildingPillageStateChanged.Fire(0,2,13,true)
            assert(seller:GetProperty(key..'_ART')==1)
            seller.properties[key]=0
            trace={}
            Events.UnitOperationStarted.Fire(0,42,123)
            Events.UnitOperationStarted.Fire(1,41,UnitOperationTypes.PILLAGE)
            assert(writes()=='')
            Events.UnitOperationStarted.Fire(1,42,UnitOperationTypes.PILLAGE)
            assert(seller:GetProperty(key..'_ART')==0)
            trace={}
            Events.UnitOperationStarted.Fire(1,42,UnitOperationTypes.PILLAGE)
            assert(writes()=='')
            seller.properties[key]=1
            Events.CityProductionUpdated.Fire(0,2,13,0,65535)
            assert(seller:GetProperty(key..'_ART')==1)
        ''')

    def test_art_follows_supplier_events_and_delayed_effects_without_unit_operations(self):
        lua = world()
        load(lua, 'ArtProperties/CSC_ArtProperties.lua')
        lua.execute('''
            local key='CSC_TAILORS_STAGE_2_EFFECT_PRODUCTION'
            trace={}
            Events.UnitOperationSegmentComplete.Fire(0,0)
            Events.UnitOperationDeactivated.Fire(0,0)
            Events.UnitOperationsCleared.Fire(0,0)
            assert(writes()=='')
            Map.GetPlot(0,0).GetOwner=function() return 0 end
            Events.ImprovementChanged.Fire(0,0,1,0)
            assert(seller:GetProperty(key..'_ART')==1)
            seller:SetProperty(key,0)
            GameEvents.PlayerTurnStarted.Fire(0)
            assert(seller:GetProperty(key..'_ART')==0)
        ''')

    def test_wonder_service_ready_on_repair_before_city_refresh(self):
        lua = world()
        load(lua, 'WonderServices/CSC_WonderServicePlacement.lua')
        lua.execute('''
            local key='CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_READY'
            local building=GameInfo.Buildings.BUILDING_CSC_TAILORS_FASHION_HOUSE.Index
            local host=Map.GetPlot(0,1)
            Events.WonderCompleted.Fire()
            assert(host:GetProperty(key)==1)
            local observed
            GameEvents.BuildingPillageStateChanged.Add(function()
                observed=host:GetProperty(key)
            end)
            for _,damaged in ipairs({true,false}) do
                seller.pillagedBuildings[building]=damaged
                GameEvents.BuildingPillageStateChanged.Fire(0,seller:GetID(),building,damaged)
                assert(observed==(damaged and 0 or 1))
            end
            assert(#placementCalls==1)
        ''')

    def test_wonder_owner_refresh_retains_foreign_markers(self):
        lua = world()
        load(lua, 'WonderServices/CSC_WonderServicePlacement.lua')
        lua.execute('''
            local key='CSC_TAILORS_STAGE_4_SERVICE_BROADWAY_READY'
            local host=Map.GetPlot(0,1)
            Players[1]={GetID=function() return 1 end,
                        GetCities=function() return {Members=function() return ipairs({}) end} end}
            PlayerManager.GetAlive=function() return {Players[1],Players[0]} end
            -- The first event on load must establish a complete snapshot.
            GameEvents.PlayerTurnStarted.Fire(1)
            assert(host:GetProperty(key)==1 and #placementCalls==1)
            local old=Players[0].GetCities
            Players[0].GetCities=function() error('unrelated owner visited') end
            Events.ImprovementChanged.Fire(0,0,2,1)
            GameEvents.PlayerTurnStarted.Fire(1)
            Players[0].GetCities=old
            assert(host:GetProperty(key)==1)
            seller:SetProperty('CSC_TAILORS_FASHION_HOUSE_SUPPLIED',0)
            Events.BuildingChanged.Fire(0,0,2,0)
            assert(host:GetProperty(key)==0 and customer:GetProperty(key..'_ESTABLISHED')==1)
            seller:SetProperty('CSC_TAILORS_FASHION_HOUSE_SUPPLIED',1)
            Events.CivicCompleted.Fire(0)
            assert(host:GetProperty(key)==1 and #placementCalls==1)
            PlayerManager.GetAlive=function() return {Players[1]} end
            Events.CityRemovedFromMap.Fire(0,customer:GetID())
            assert(host:GetProperty(key)==0,'lost owner left an active Wonder marker')
        ''')

    def routes(self, reverse=False):
        lua = world(reverse)
        load(lua, 'TradeRoutes/CSC_TradeRouteInteractions_Gameplay.lua')
        load(lua, 'TradeRoutes/CSC_TradeRouteInteractions.lua')
        return lua

    def test_imported_exhibit_waits_for_published_building_state(self):
        lua = self.routes()
        load(lua, 'TradeRoutes/CSC_ExhibitionGoods.lua')
        lua.execute("""
            customer.properties.CSC_GREAT_EXHIBITIONS=1
            local function exhibits(n)
                assert(customer.center:GetProperty('CSC_EXHIBITED_GOODS')==n)
                assert(customer.center:GetProperty('CSC_EXHIBITED_GOODS_BIT_1')==n)
            end
            CSC_RefreshBakersTradeRouteProperties()
            deliver()
            exhibits(1)
            for _,amount in ipairs({0,1}) do
                GameEvents.BuildingPillageStateChanged.Fire(0,9,1,amount==0)
                -- The first frame still sees the previous native supply.
                routeUpdate(0)
                assert(#queue==0)
                seller.properties.CSC_TAILORS_FASHION_HOUSE_SUPPLIED=amount
                Events.GameCoreEventPublishComplete.Fire()
                routeUpdate(0)
                exhibits(1-amount)
                deliver()
                exhibits(amount)
            end
        """)

    def test_grand_eras_route_discoveries(self):
        lua = world()
        lua.execute("""
            local rows={
                {TechnologyType='TECH_6T_REFRIGERATION', TriggerDescription='LOC_CSC_6T_REFRIGERATION_TRIGGER'},
                {CivicType='CIVIC_6T_CONSUMERISM', TriggerDescription='LOC_CSC_6T_CONSUMERISM_TRIGGER'}
            }
            for _,r in ipairs(rows) do r.BoostClass='BOOST_TRIGGER_NONE_LATE_GAME_CRITICAL_TECH' end
            GameInfo.Boosts=function()
                local i=0
                return function() i=i+1 return rows[i] end
            end
            GameInfo.Technologies={TECH_6T_REFRIGERATION={Index=17}}
            GameInfo.Civics.CIVIC_6T_CONSUMERISM={Index=18}
            -- The two importers have the same local ID in different empires.
            foreign=addCity(6,10);foreign.owner=1;foreign.id=2
            Players[1]={GetID=function()return 1 end}
            grants={}
            function owner(id,cities)
                local player=Players[id]
                player.GetCities=function()return {Members=function()return ipairs(cities)end}end
                player.IsMajor=function()return true end
                player.IsAlive=function()return true end
                local function research(index)
                    local key=id..'/'..index
                    return {
                        HasTech=function()return false end, HasCivic=function()return false end,
                        HasBoostBeenTriggered=function()return grants[key]end,
                        TriggerBoost=function(_,i,source)
                            assert(i==index and source==0 and not grants[key])
                            grants[key]=true
                        end
                    }
                end
                local culture,tech=research(18),research(17)
                player.GetCulture=function()return culture end
                player.GetTechs=function()return tech end
            end
            owner(0,{seller,customer});owner(1,{foreign})
            PlayerManager.GetAlive=function()return {Players[1],Players[0]}end
            seller.properties.CSC_TAILORS_TAILOR_SUPPLIED=0
            seller.properties.CSC_TAILORS_FASHION_HOUSE_SUPPLIED=0
            seller.properties.CSC_BAKERS_CAFE_SUPPLIED=1
            seller.properties.CSC_BAKERS_BAKERY_SUPPLIED=1
            customer.routes[2]=customer.routes[1]
        """)
        load(lua, 'TradeRoutes/CSC_TradeRouteInteractions_Gameplay.lua')
        load(lua, 'TradeRoutes/CSC_TradeRouteInteractions.lua')
        lua.execute("""
            function refresh() CSC_RefreshBakersTradeRouteProperties();deliver() end
            refresh()
            assert(seller:GetProperty('CSC_BAKERS_IMPORTING_CITIES')==1 and next(grants)==nil)
            -- Moving the route cannot pool a past customer with the current one.
            foreign.routes={customer.routes[1]};customer.routes={};refresh()
            assert(next(grants)==nil)
            addDistrict(customer,'DISTRICT_CSC_BAKERS_QUARTER',4,4)
            customer.routes={foreign.routes[1]};refresh()
            assert(next(grants)==nil)
            customer.districts={}
            seller.properties.CSC_BAKERS_CAFE_SUPPLIED=0
            seller.properties.CSC_BAKERS_BAKERY_SUPPLIED=0
            Events.ImprovementChanged.Fire(8,10);routeUpdate(0);deliver()
            assert(seller:GetProperty('CSC_BAKERS_IMPORTING_CITIES')==0 and next(grants)==nil)
            seller.properties.CSC_BAKERS_CAFE_SUPPLIED=1
            seller.properties.CSC_BAKERS_BAKERY_SUPPLIED=1
            Events.ImprovementChanged.Fire(8,10);routeUpdate(0)
            assert(next(grants)==nil)
            local stale=queue[#queue]
            deliver()
            assert(grants['0/17'] and not grants['1/17'] and not grants['0/18'] and not grants['1/18'])
            -- Remove domestic demand. The foreign city now imports two
            -- different chains from just one destination, on one route.
            customer.routes={};seller.properties.CSC_TAILORS_TAILOR_SUPPLIED=1
            Events.ImprovementAddedToMap.Fire(10,10);routeUpdate(0);deliver()
            assert(grants['1/18'] and not grants['0/18'])
            seller.properties.CSC_TAILORS_TAILOR_SUPPLIED=0;refresh()
            seller.properties.CSC_TAILORS_TAILOR_SUPPLIED=1;customer.routes={foreign.routes[1]};refresh()
            assert(grants['0/18'] and not grants['1/17'])
            GameEvents.CSC_SetBakersTradeRouteProperties.Fire(stale.sender,stale.params)
        """)

    def test_delivery_damage_is_local_to_the_producer_and_city(self):
        lua = world()
        lua.execute('''
            endpoints={'CSC_BAKERS_WIND_MILL','CSC_TAILORS_TEXTILE_WORKSHOP',
                       'CSC_APOTHECARIES_HERBALIST','CSC_BAKERS_WATER_MILL'}
            for i,key in ipairs(endpoints) do
                GameInfo.Buildings['BUILDING_'..key]={Index=900+i}
            end
        ''')
        load(lua, 'ArtProperties/CSC_ArtProperties.lua')
        lua.execute('''
            local function damage(i,on)
                seller.buildings[900+i]=true
                seller.pillagedBuildings[900+i]=on
                GameEvents.BuildingPillageStateChanged.Fire(seller:GetOwner(),seller:GetID(),900+i,on)
            end
            local function check(expected)
                for i,key in ipairs(endpoints) do
                    local prop=key..'_PILLAGED_ART'
                    assert((seller:GetProperty(prop) or 0)==expected[i],prop)
                    assert((customer:GetProperty(prop) or 0)==0,prop)
                end
            end
            damage(4,true)
            check({0,0,0,0})
            seller.buildings[904]=nil
            damage(1,true)
            check({1,0,0,0})
            damage(2,true)
            damage(3,true)
            check({1,1,1,0})
            damage(1,false)
            check({0,1,1,0})
            seller.buildings[902]=nil
            damage(3,false)
            check({0,0,0,0})
        ''')

    def test_loading_is_read_only_until_synchronized_event(self):
        for name in ('CustomerPopulationReturns/CSC_CustomerPopulationReturns.lua',
                     'ArtProperties/CSC_ArtProperties.lua',
                     'WonderServices/CSC_WonderServicePlacement.lua'):
            with self.subTest(script=name):
                lua = world()
                load(lua, name)
                lua.execute('Events.LoadGameViewStateDone.Fire();Events.LoadScreenClose.Fire();Events.PlayerTurnActivated.Fire(0)')
                self.assertEqual(lua.eval('writes()'), '')
                self.assertEqual(lua.eval('#placementCalls'), 0)
                lua.execute('GameEvents.PlayerTurnStarted.Fire(0)')
                self.assertNotEqual(lua.eval('writes()'), '')
                before = lua.eval('writes()')
                lua.execute('GameEvents.OnGameTurnStarted.Fire(10)')
                self.assertEqual(lua.eval('writes()'), before, 'repeat refresh must be idempotent')

    def test_population_art_and_wonder_write_traces_ignore_iteration_order(self):
        for name in ('CustomerPopulationReturns/CSC_CustomerPopulationReturns.lua',
                     'ArtProperties/CSC_ArtProperties.lua',
                     'WonderServices/CSC_WonderServicePlacement.lua'):
            traces = []
            for reverse in (False, True):
                lua = world(reverse)
                # Two independent Stage 3 rows exercise registry/property ordering.
                lua.execute('''
                    local rows={};
                    for _,id in ipairs({'Z','A'})do rows[#rows+1]={TransactionId=id,
                        SellerDistrictType='DISTRICT_CSC_TAILORS_QUARTER',SellerBuildingType='BUILDING_CSC_TAILORS_TAILOR',
                        CustomerDistrictType='DISTRICT_THEATER',CustomerBuildingType='BUILDING_AMPHITHEATER',
                        SellerPopulationProperty='TEST_POP_'..id,SellerReturnAmountProperty='TEST_RETURN_'..id,
                        CustomerYieldAmountProperty='TEST_CUSTOMER_'..id,EngineAmountPerPopulation=.125};end;
                    GameInfo.CSC_Stage3CustomerTransactions=function()local i=0;return function()i=i+1;return rows[i];end;end;
                ''')
                load(lua, name)
                lua.execute('GameEvents.PlayerTurnStarted.Fire(0)')
                if name.startswith('WonderServices/'):
                    # Each simulated peer must grant precisely the mapped Service
                    # on Broadway's tile, even when city iteration is reversed.
                    self.assertTrue(lua.eval('''#placementCalls == 1
                        and placementCalls[1].city == customer:GetID()
                        and placementCalls[1].building == GameInfo.Buildings.BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY.Index
                        and placementCalls[1].plot == customer:GetBuildings():GetBuildingLocation(GameInfo.Buildings.BUILDING_BROADWAY.Index)'''))
                # Exercise cleanup as well as normal writes.
                lua.execute('customer.buildings={};GameEvents.PlayerTurnStarted.Fire(0)')
                traces.append(lua.eval('writes()'))
            self.assertTrue(traces[0], name)
            self.assertEqual(*traces, name)

    def test_only_host_submits_local_player_operations_in_city_order(self):
        lua = self.routes(True)
        self.assertEqual(lua.eval('#queue'), 0, 'script loading must not submit snapshots')
        lua.execute('localID=2;Events.LoadGameViewStateDone.Fire();routeUpdate(0)')
        self.assertEqual(lua.eval('#queue'), 0, 'joining nonhost must not submit')
        lua.execute('localID=0;Events.LoadGameViewStateDone.Fire();routeUpdate(0)')
        self.assertEqual(lua.eval('#queue'), 2)
        self.assertEqual(lua.eval('queue[1].params.CityID'), 2)
        self.assertEqual(lua.eval('queue[2].params.CityID'), 9)
        self.assertTrue(lua.eval('queue[1].sender==0 and queue[2].sender==0'))
        self.assertEqual(lua.eval('writes()'), '', 'UI cannot mutate properties directly')
        lua.execute('deliver()')
        self.assertEqual(lua.eval("seller:GetProperty('CSC_TAILORS_EXPORT_TAILOR_ROUTE_BIT_1')"), 1)
        self.assertEqual(lua.eval("customer:GetProperty('CSC_TAILORS_IMPORT_FASHION_HOUSE_ROUTE')"), 1)

    def test_duplicate_and_stale_revision_requests_are_noops(self):
        lua = self.routes()
        lua.execute('CSC_RefreshBakersTradeRouteProperties();saved=queue[1];deliver();trace={}')
        lua.execute('GameEvents.CSC_SetBakersTradeRouteProperties.Fire(saved.sender,saved.params)')
        self.assertEqual(lua.eval('writes()'), '')
        lua.execute('saved.params.Revision=999;GameEvents.CSC_SetBakersTradeRouteProperties.Fire(saved.sender,saved.params)')
        self.assertEqual(lua.eval('writes()'), '')

    def test_inflight_route_change_is_reconciled_after_acknowledgement(self):
        lua = self.routes()
        lua.execute('CSC_RefreshBakersTradeRouteProperties();customer.routes={};deliver();routeUpdate(1);deliver()')
        self.assertEqual(lua.eval("seller:GetProperty('CSC_TAILORS_EXPORT_TAILOR_ROUTE')"), 0)
        self.assertEqual(lua.eval("customer:GetProperty('CSC_TAILORS_IMPORT_TAILOR_ROUTE')"), 0)
        lua.execute('trace={};routeUpdate(1);deliver()')
        self.assertEqual(lua.eval('writes()'), '')

    def test_wrong_turn_city_owner_id_or_malformed_payload_is_rejected_atomically(self):
        for change in ('p.Turn=p.Turn-1', 'p.CityID=999', 'p.CityPlayerID=2',
                       'p.ExportTailorRoute=-1', 'p.ExportTailorRoute=.5',
                       'p.ExportTailorRoute=0/0', 'p.ExportTailorRoute=math.huge',
                       'p.HasBakersQuarter=2', 'p.ImportConsumerRoute=nil'):
            with self.subTest(change=change):
                lua = self.routes()
                lua.execute('CSC_RefreshBakersTradeRouteProperties();p=queue[1].params;' + change)
                lua.execute('queue={};GameEvents.CSC_SetBakersTradeRouteProperties.Fire(0,p)')
                self.assertEqual(lua.eval('writes()'), '')

    def test_host_migration_and_hotseat_use_the_current_local_sender(self):
        lua = self.routes()
        lua.execute('hostID=2;Events.MultiplayerHostMigrated.Fire(2);routeUpdate(0)')
        self.assertEqual(lua.eval('#queue'), 0)
        lua.execute('localID=2;Events.MultiplayerHostMigrated.Fire(2);routeUpdate(0)')
        self.assertEqual(lua.eval('#queue'), 2)
        self.assertTrue(lua.eval('queue[1].sender==2 and queue[1].params.CityPlayerID==0'))
        lua.execute('deliver();customer.routes={};network=false;localID=0;CSC_RefreshBakersTradeRouteProperties();deliver()')
        self.assertEqual(lua.eval("customer:GetProperty('CSC_TAILORS_IMPORT_TAILOR_ROUTE')"), 0)

    def test_route_operations_deliver_identical_traces_on_two_peers(self):
        peers = [self.routes(reverse) for reverse in (False, True)]
        peers[0].execute('CSC_RefreshBakersTradeRouteProperties()')
        for request in peers[0].globals().queue.values():
            payload = dict(request.params.items())
            for lua in peers:
                lua.globals().GameEvents.CSC_SetBakersTradeRouteProperties.Fire(
                    request.sender, lua.table_from(payload))
        self.assertEqual(peers[0].eval('writes()'), peers[1].eval('writes()'))

    def test_ui_property_bursts_are_coalesced_and_bit_inputs_are_not_trusted(self):
        lua = self.routes()
        lua.execute('for i=1,20 do Events.CityPropertyChanged.Fire(0,9) end')
        self.assertEqual(lua.eval('#queue'), 0)
        lua.execute('routeUpdate(0)')
        self.assertEqual(lua.eval('#queue'), 2)
        lua.execute('queue[2].params.ExportTailorRoute=2;queue[2].params.ExportTailorRouteBit16=1;deliver()')
        self.assertEqual(lua.eval("seller:GetProperty('CSC_TAILORS_EXPORT_TAILOR_ROUTE_BIT_2')"), 1)
        self.assertEqual(lua.eval("seller:GetProperty('CSC_TAILORS_EXPORT_TAILOR_ROUTE_BIT_16') or 0"), 0)

    def test_sparse_player_ids_are_not_treated_as_a_count_range(self):
        for script, refresh in (
            ('CustomerPopulationReturns/CSC_CustomerPopulationReturns.lua', 'CSC_RefreshCustomerPopulationReturns'),
            ('ArtProperties/CSC_ArtProperties.lua', 'CSC_RefreshAllArtProperties'),
            ('TradeRoutes/CSC_TradeRouteInteractions.lua', 'CSC_RefreshBakersTradeRouteProperties'),
        ):
            with self.subTest(script=script):
                lua = world()
                lua.execute('''
                    Players[5]={GetID=function()return 5;end,GetCities=Players[0].GetCities,
                        GetCulture=Players[0].GetCulture};
                    PlayerManager.GetAlive=function()return {Players[5]};end;
                    seller.owner=5;customer.owner=5;customer.routes[1].DestinationCityPlayer=5;
                ''')
                if 'TradeRoutes' in script:
                    load(lua, 'TradeRoutes/CSC_TradeRouteInteractions_Gameplay.lua')
                load(lua, script)
                lua.globals()[refresh]()
                lua.execute('deliver()')
                self.assertNotEqual(lua.eval('writes()'), '')

    def test_adjacency_startup_and_cleanup_ignore_native_collection_order(self):
        traces = []
        for reverse in (False, True):
            lua = world(reverse)
            lua.execute('''
                local sites={};local plots={};
                for _,index in ipairs({50,10,30}) do
                    local p={index=index,props={}};
                    function p:GetIndex()return self.index;end;
                    sites[#sites+1]=p;plots[index]=p;
                end;
                if REVERSE then sites[1],sites[3]=sites[3],sites[1];end;
                local districts={};
                for _,p in ipairs(sites)do
                    districts[#districts+1]={GetType=function()return 0;end,
                        GetX=function()return p.index;end,GetY=function()return 0;end,
                        IsComplete=function()return true;end};
                end;
                local city={GetID=function()return 7;end,GetDistricts=function()return {
                    GetNumDistricts=function()return #districts;end,
                    GetDistrictByIndex=function(_,i)return districts[i+1];end};end};
                PlayerManager.GetAliveMajors=function()return {{GetID=function()return 0;end,
                    GetCities=function()return {Members=function()local i=0;return function()
                        i=i+1;if i==1 then return i,city;end;end;end};end}};end;
                GameInfo.Districts={[0]={DistrictType='TEST'}};
                Map.GetPlot=function(x,y)return plots[x];end;
                Map.GetPlotByIndex=function(index)return plots[index];end;
                CSC_Adjacency={Rules={{ID='A',AdjacencyType='FIXED'},{ID='Z',AdjacencyType='FIXED'}}};
                local A=CSC_Adjacency;A.ByDistrict={TEST=A.Rules};
                A.Initialize=function()end;A.Eligible=function()return true;end;A.Count=function()return 1;end;
                A.Write=function(p,r,value)if p.props[r.ID]~=value then
                    trace[#trace+1]=p.index..':'..r.ID..'='..value;p.props[r.ID]=value;
                end;end;
                include=function()end;removeDistricts=function()districts={};end;
                trace={};
            '''.replace('REVERSE', 'true' if reverse else 'false'))
            load(lua, 'Adjacencies/CSC_AdjacencyGameplay.lua')
            lua.execute('Events.LoadGameViewStateDone.Fire();Events.LoadScreenClose.Fire()')
            self.assertEqual(lua.eval('writes()'), '')
            lua.execute('GameEvents.PlayerTurnStarted.Fire(0);removeDistricts();GameEvents.OnGameTurnStarted.Fire(10)')
            traces.append(lua.eval('writes()'))
        self.assertEqual(*traces)
        self.assertEqual(traces[0], '\n'.join(f'{i}:{r}={v}' for v in (1,0) for i in (10,30,50) for r in ('A','Z')))


if __name__ == '__main__':
    unittest.main()
