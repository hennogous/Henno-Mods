"""Cross-owner CSC payouts and UI parity; no native game connection."""
from pathlib import Path
import re
import sqlite3
import unittest

from test_multiplayer_hardening import world, load

ROOT = Path(__file__).resolve().parents[4]


def source_lua(text):
    return re.sub(r'\s*:\s*(?:number|table|string|boolean)\b', '', text)


class InternationalTradeTests(unittest.TestCase):
    def setUp(self):
        self.lua = world()
        import sys
        sys.path.insert(0,str(ROOT/'project/tools/transactions'))
        from route_fixture import bind
        bind(self.lua, database=getattr(self, 'route_database', None))
        self.lua.execute('''
            GameInfo.Policies={POLICY_CSC_EXPORT_BOUNTIES={Index=100}};
            seller.owner=1;
            localSeller=addCity(12,10);foreignOrigin=addCity(13,10);foreignOrigin.owner=1;
            function supply(c)
                addBuilding(c,'BUILDING_CSC_BAKERS_BAKERY');
                addBuilding(c,'BUILDING_CSC_BAKERS_CAFE');
                addBuilding(c,'BUILDING_CSC_TAILORS_TAILOR');
                addBuilding(c,'BUILDING_CSC_TAILORS_FASHION_HOUSE');
                for _,key in ipairs({'CSC_BAKERS_BAKERY_SUPPLIED','CSC_BAKERS_CAFE_SUPPLIED',
                    'CSC_TAILORS_TAILOR_SUPPLIED','CSC_TAILORS_FASHION_HOUSE_SUPPLIED'}) do
                    c.properties[key]=1;
                end;
            end;
            supply(seller);supply(localSeller);
            function player(id)
                return {GetID=function()return id;end,
                    GetCulture=function()return {IsPolicyActive=function(_,card)
                        return card==100 and exporter==id end}end,
                    GetTrade=function()return {GetInternationalYieldModifier=function()return 2;end};end,
                    GetCities=function()
                        return {FindID=function(_,cityID)
                            for _,c in ipairs(fashionCities)do if c.owner==id and c.id==cityID then return c;end;end;
                        end,Members=function()
                            local i=0;return function()
                                repeat i=i+1 until not fashionCities[i]or fashionCities[i].owner==id;
                                if fashionCities[i]then return i,fashionCities[i];end;
                            end;
                        end};
                    end};
            end;
            Players[0]=player(0);Players[1]=player(1);
            PlayerManager.GetAlive=function()return {Players[0],Players[1]};end;
            domestic={OriginCityPlayer=0,OriginCityID=2,DestinationCityPlayer=0,DestinationCityID=12};
            international={OriginCityPlayer=0,OriginCityID=2,DestinationCityPlayer=1,DestinationCityID=9};
            customer.routes={domestic,international};
            foreignOrigin.routes={{DestinationCityPlayer=0,DestinationCityID=12}};
            include=function()end;
        ''')
        load(self.lua, 'TradeRoutes/CSC_TradeRouteInteractions_Gameplay.lua')
        load(self.lua, 'TradeRoutes/CSC_TradeRouteInteractions.lua')

    def test_industry_cards_use_distinct_goods_and_the_sellers_policy(self):
        lua = self.lua
        lua.execute('Events.TradeRouteActivityChanged.Fire();routeUpdate(0);deliver()')
        self.assertEqual(lua.eval("customer:GetProperty('CSC_ARMY_GOODS')"), 2)
        self.assertEqual(lua.eval("foreignOrigin:GetProperty('CSC_ARMY_GOODS') or 0"), 0)
        self.assertEqual(lua.eval("localSeller:GetProperty('CSC_FOREIGN_SALES')"), 4)
        self.assertEqual(lua.eval("seller:GetProperty('CSC_FOREIGN_SALES_BIT_4')"), 1)
        self.assertEqual(lua.eval("seller:GetProperty('CSC_FOREIGN_SALES_TAILORS')"), 2)
        load(lua, 'TradeRoutes/CSC_BTS_TradeRoutePreviewSupport.lua')
        lua.execute('''
            FOOD_INDEX=0;PRODUCTION_INDEX=1;GOLD_INDEX=2;SCIENCE_INDEX=3;CULTURE_INDEX=4;FAITH_INDEX=5
            function preview(owner,route)
                exporter=owner
                local yields={}
                CSC_BTS_ApplyBakersTradeRoutePreview(route,yields,nil,false,'Destination')
                return yields[GOLD_INDEX]
            end
        ''')
        self.assertEqual(lua.eval('preview(1,international)'),16)
        self.assertEqual(lua.eval('preview(0,international)'),4)
        self.assertEqual(lua.eval('preview(0,domestic)'),4)
        lua.execute('customer.routes={international};Events.TradeRouteActivityChanged.Fire();routeUpdate(0);deliver()')
        self.assertEqual(lua.eval("customer:GetProperty('CSC_ARMY_GOODS')"),0)
        lua.execute('customer.routes={};Events.TradeRouteActivityChanged.Fire();routeUpdate(0);deliver()')
        self.assertEqual(lua.eval("seller:GetProperty('CSC_FOREIGN_SALES')"),0)
        self.assertEqual(lua.eval("seller:GetProperty('CSC_FOREIGN_SALES_BIT_4')"),0)

    def test_cross_owner_routes_pay_both_players_and_stack_with_domestic_routes(self):
        lua = self.lua
        lua.execute('Events.TradeRouteActivityChanged.Fire();routeUpdate(0)')
        self.assertTrue(lua.eval('(function()for _,q in ipairs(queue)do if q.sender~=0 then return false;end;end;return true;end)()'))
        self.assertTrue(lua.eval('(function()for _,q in ipairs(queue)do if q.params.CityPlayerID==1 then return true;end;end;return false;end)()'))
        lua.execute('deliver()')
        for channel in ('CSC_BAKERS_IMPORT_CONSUMER', 'CSC_BAKERS_IMPORT_SPECIALTY',
                        'CSC_TAILORS_IMPORT_TAILOR', 'CSC_TAILORS_IMPORT_FASHION_HOUSE'):
            self.assertEqual(lua.eval(f"customer:GetProperty('{channel}_ROUTE')"), 2)
            self.assertEqual(lua.eval(f"customer:GetProperty('{channel}_ROUTE_BIT_2')"), 1)
            self.assertEqual(lua.eval(f"foreignOrigin:GetProperty('{channel}_ROUTE')"), 1)
        for channel in ('CSC_BAKERS_EXPORT_BAKERY', 'CSC_BAKERS_EXPORT_CAFE',
                        'CSC_TAILORS_EXPORT_TAILOR', 'CSC_TAILORS_EXPORT_FASHION_HOUSE'):
            self.assertEqual(lua.eval(f"seller:GetProperty('{channel}_ROUTE_BIT_1')"), 1)
            self.assertEqual(lua.eval(f"localSeller:GetProperty('{channel}_ROUTE_BIT_2')"), 1)
        lua.execute('customer.routes={domestic};Events.TradeRouteActivityChanged.Fire();routeUpdate(0);deliver()')
        self.assertEqual(lua.eval("seller:GetProperty('CSC_BAKERS_EXPORT_BAKERY_ROUTE')"), 0)
        self.assertEqual(lua.eval("customer:GetProperty('CSC_BAKERS_IMPORT_CONSUMER_ROUTE')"), 1)

    def test_bts_native_getters_keep_csc_amounts_equal_despite_international_multiplier(self):
        lua = self.lua
        load(lua, 'TradeRoutes/CSC_BTS_TradeRoutePreviewSupport.lua')
        lua.execute('''
            GameInfo.Yields={};
            for i,name in ipairs({'FOOD','PRODUCTION','GOLD','SCIENCE','CULTURE','FAITH'})do
                GameInfo.Yields[i-1]={Name=name,IconString='[ICON_'..name..']'};
            end;
            Game.GetTradeManager=function()return setmetatable({}, {__index=function()
                return function()return {1,1,1,1,1,1};end;
            end});end;
            GetDestinationCityName=function()return 'Destination';end;
            CSC_BTS_FormatSignedTooltipAmount=tostring;
        ''')
        text = (ROOT / 'Civ Supply Chains/Lua_UI/TradeRoutes/TradeSupport.lua').read_text(encoding='utf-8-sig')
        getters = text[text.index('function GetYieldsForOriginCity('):text.index('function GetYieldForOriginCity(')]
        lua.execute(source_lua(getters))
        for route, native in (('domestic', 3), ('international', 6)):
            lua.execute(f"oy,ot=GetYieldsForOriginCity({route},true,false);dy,dt=GetYieldsForDestinationCity({route},true,false)")
            self.assertEqual(lua.eval('oy[FOOD_INDEX]') - native, 2)
            self.assertEqual(lua.eval('oy[CULTURE_INDEX]') - native, 2)
            self.assertEqual(lua.eval('dy[PRODUCTION_INDEX]') - native, 4)
            self.assertEqual(lua.eval('dy[GOLD_INDEX]') - native, 4)
            self.assertEqual(lua.eval(f'CSC_BTS_GetQuarterImportAmenityAmount({route})'), 4)
            self.assertIn('+2 [ICON_Food]', lua.eval('ot[FOOD_INDEX]'))
            self.assertIn('+2 [ICON_Culture]', lua.eval('ot[CULTURE_INDEX]'))
            self.assertIn('+4 [ICON_Gold]', lua.eval('dt[GOLD_INDEX]'))
            self.assertIn('4 [ICON_Amenities]', lua.eval('ot[FAITH_INDEX]'))

    def test_bailly_native_yields_and_flat_quarter_imports_are_each_counted_once(self):
        # The fixture stands in for Marco Polo's native international channels.
        # Execute both real BTS getters, their cache callback and the active panel.
        lua = self.lua
        load(lua, 'TradeRoutes/CSC_BTS_TradeRoutePreviewSupport.lua')
        lua.execute("""
            GameInfo.Yields={}
            for i,name in ipairs({'FOOD','PRODUCTION','GOLD','SCIENCE','CULTURE','FAITH'}) do
                local info={Index=i-1, Name=name, YieldType='YIELD_'..name, IconString='[ICON_'..name..']'}
                GameInfo.Yields[i-1]=info
                GameInfo.Yields[info.YieldType]=info
            end
            GameInfo.GreatPersonIndividuals={GREAT_PERSON_INDIVIDUAL_CSC_HARRY_BAILLY={Index=92,Hash=-123}}
            Events.UnitGreatPersonActivated={Add=function(f) activated=f end}
            m_Cache={stale=true}
            Game.GetTradeManager=function()return setmetatable({}, {__index=function(_,method)
                return function(_,a,_,b)
                    local y={0,0,0,0,0,0}
                    if a~=b and method=='CalculateOriginYieldsFromModifiers' then y[1]=1 end
                    if a~=b and method=='CalculateDestinationYieldsFromModifiers' then y[5]=1 end
                    return y
                end
            end})end
            GetDestinationCityName=function()return 'Destination' end
            CSC_BTS_FormatSignedTooltipAmount=tostring
            Players[0].GetTrade=function()return {GetInternationalYieldModifier=function()return 1 end} end
            Players[1].GetTrade=Players[0].GetTrade
        """)
        root = ROOT / 'Civ Supply Chains/Lua_UI/TradeRoutes'
        bts = (root / 'TradeSupport.lua').read_text(encoding='utf-8-sig')
        lua.execute(bts[bts.index('local cscActivationPending'):bts.index('function GetRouteKey(')])
        lua.execute('activated(1,1,1,90)')
        self.assertTrue(lua.eval('m_Cache.stale'))
        for identity in (92, -123):
            lua.execute(f'm_Cache.stale=true; activated(1,1,1,{identity})')
            self.assertIsNone(lua.eval('m_Cache.stale'))
        lua.execute(source_lua(bts[bts.index('function GetYieldsForOriginCity('):bts.index('function GetYieldForOriginCity(')]))
        for route, bonus in [('domestic', 0), ('international', 1)]:
            lua.execute(f'oy=GetYieldsForOriginCity({route},true,false); dy=GetYieldsForDestinationCity({route},true,false)')
            self.assertEqual(lua.eval('oy[FOOD_INDEX]'), 2 + bonus)
            self.assertEqual(lua.eval('dy[CULTURE_INDEX]'), bonus)
            self.assertEqual(lua.eval('oy[CULTURE_INDEX]'), 2)
        panel = (root / 'UnitPanel.lua').read_text(encoding='utf-8-sig')
        lua.execute(source_lua(panel[:panel.index('local ANIMATION_SPEED')] +
                               panel[panel.index('function TradeUnitView('):panel.index('function AddTradeResourceEntry(')]))
        lua.execute("""
            Game.GetLocalPlayer=function()return 0 end
            Round=function(v)return v end
            Controls={TradeResourceList={DestroyAllChildren=function()end},
                TradeYieldGrid={SetHide=function()end},TradeUnitContainer={SetHide=function()end}}
            shown={}
            AddTradeResourceEntry=function(info,value) shown[info.YieldType]=value end
            AddTradeIconEntry=function()end
            international.TraderUnitID=1234
            international.OriginYields={{YieldIndex=0,Amount=1}}
            TradeUnitView({IsTradeUnit=true,UnitID=1234})
        """)
        self.assertEqual(lua.eval('shown.YIELD_FOOD'), 3)
        self.assertEqual(lua.eval('shown.YIELD_CULTURE'), 2)

    def test_unit_panel_and_preview_keep_origin_exclusions_for_foreign_routes(self):
        lua = self.lua
        load(lua, 'TradeRoutes/CSC_BTS_TradeRoutePreviewSupport.lua')
        text = (ROOT / 'Civ Supply Chains/Lua_UI/TradeRoutes/UnitPanel.lua').read_text(encoding='utf-8-sig')
        lua.execute(source_lua(text[:text.index('local ANIMATION_SPEED')]))
        for target in ('seller', 'localSeller'):
            self.assertEqual(lua.eval(f'CSC_UnitPanel_GetBakersTradeRouteCount(customer,{target})'), 2)
            self.assertEqual(lua.eval(f'CSC_UnitPanel_GetTailorsTradeRouteCount(customer,{target})'), 2)
        lua.execute("addDistrict(customer,'DISTRICT_CSC_BAKERS_QUARTER',1,0)")
        self.assertEqual(lua.eval('CSC_UnitPanel_GetBakersTradeRouteCount(customer,seller)'), 0)
        self.assertEqual(lua.eval('CSC_BTS_GetBakersTradeRouteState(international)'), (False, False))
        self.assertEqual(lua.eval('CSC_GetBakersTradeRouteState(customer,seller)'), (False, False))
        self.assertEqual(lua.eval('CSC_UnitPanel_GetTailorsTradeRouteCount(customer,seller)'), 2)
        lua.execute('seller.properties.CSC_TAILORS_TAILOR_SUPPLIED=0;seller.properties.CSC_TAILORS_FASHION_HOUSE_SUPPLIED=0')
        self.assertEqual(lua.eval('CSC_UnitPanel_GetTailorsTradeRouteCount(customer,seller)'), 0)
        self.assertEqual(lua.eval('CSC_BTS_GetTailorsTradeRouteState(international)'), (False, False))
        self.assertEqual(lua.eval('CSC_GetTailorsTradeRouteState(customer,seller)'), (False, False))

    def test_suia_reclassifies_domestic_and_foreign_imports_together_without_changing_total(self):
        lua = self.lua
        lua.execute('CSC_RefreshBakersTradeRouteProperties();deliver()')
        c = sqlite3.connect(':memory:')
        c.executescript('CREATE TABLE CSC_RouteStackBits(Bit INTEGER);INSERT INTO CSC_RouteStackBits VALUES(2),(4),(8),(16);')
        from route_fixture import copy_read_model
        copy_read_model(c)
        c.executescript((ROOT / 'Civ Supply Chains/ModSupport/ModSupport_SUIA.sql').read_text())
        columns = [column[1] for column in c.execute('PRAGMA table_info(CSC_TradeRouteYieldPresentation)')]
        rows = [dict(zip(columns, row)) for row in c.execute('SELECT * FROM CSC_TradeRouteYieldPresentation')]
        lua.globals().presentationRows = lua.table_from([lua.table_from(row) for row in rows])
        lua.execute('''
            GameInfo.CSC_TradeRouteYieldPresentation=function()
                local i=0;return function()i=i+1;return presentationRows[i];end;
            end;
            UI.GetHeadSelectedCity=function()return customer;end;
            TTManager={GetTypeControlTable=function()end};
            InstanceManager={new=function()return {};end};
            Locale.Lookup=function(key,arg)
                local label=key=='LOC_CITY_YIELD_FROM_GAMEEFFECTS_TOOLTIP'and 'from Modifiers'or 'from Outgoing Trade Routes';
                return tostring(arg.Value)..' '..label;
            end;
            Locale.ToNumber=function(value)return tostring(value);end;
        ''')
        text = (ROOT / 'Civ Supply Chains/UI/Common/Additions/Suk_YieldTT.lua').read_text(encoding='utf-8-sig')
        helpers = text[:text.index('local sTooltip_Base_Cache')]
        api = lua.execute(helpers + '\nreturn {amount=CSC_GetOutgoingRouteYieldAmount,reclassify=CSC_ReclassifyOutgoingRouteYield}')
        for name in ('Food', 'Culture'):
            amount = api.amount(name)
            self.assertEqual(amount, 4)  # Two channels on each of two distinct routes.
            entries = lua.table_from([lua.table_from(['7', '', 'from Modifiers']), lua.table_from(['3', '', 'from Outgoing Trade Routes'])])
            api.reclassify(entries, amount)
            self.assertEqual(float(entries[1][1]), 3)
            self.assertEqual(float(entries[2][1]), 7)


if __name__ == '__main__':
    unittest.main()
