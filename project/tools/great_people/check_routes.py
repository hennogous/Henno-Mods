"""Pioneer route checks with real SQL and Lua, simulated Firaxis objects.

Run with Lupa on PYTHONPATH and the same pre-roster database as check.py.
"""
from pathlib import Path
import sqlite3
import sys

from check import ROOT, load_gameplay, script

sys.path.insert(0, str(ROOT / 'project/tools/quarter_contracts/tests'))
from test_international_trade_routes import InternationalTradeTests, source_lua
from test_multiplayer_hardening import load


def check_routes(db, ordinary_gold):
    db.row_factory = sqlite3.Row
    # Reuse the two-player harness. This run includes Apothecaries, optional
    # integrations and the new action-driven channel from the loaded snapshot.
    fixture = InternationalTradeTests()
    fixture.route_database = db
    fixture.setUp()
    lua = fixture.lua
    lua.globals().ordinary_gold = ordinary_gold
    lua.execute("""
        active=0
        Players[0].GetProperty=function(_,key) if key=='CSC_GP_GENROKU_ACTIVE' then return active end end
        Players[1].GetProperty=function()return 0 end
        GameInfo.Districts.DISTRICT_CSC_APOTHECARIES_QUARTER={Index=969}
        for _,c in ipairs({seller,localSeller}) do
            for _,kind in ipairs({'APOTHECARY','ALCHEMIST'}) do
                addBuilding(c,'BUILDING_CSC_APOTHECARIES_'..kind)
                c.properties['CSC_APOTHECARIES_'..kind..'_SUPPLIED']=1
            end
        end
        function refresh()
            Events.TradeRouteActivityChanged.Fire()
            routeUpdate(0)
            deliver()
        end
        refresh()
        assert((customer:GetProperty('CSC_GP_GENROKU_IMPORT') or 0)==0)
        active=1
        -- The live UI player returned nil after the native modifier fired.
        -- Keep the gameplay reader separate from that stale UI projection.
        local gate=assert(ExposedMembers.CSC_ReadDomesticRouteGate)
        assert(gate(0,'GP_GENROKU')==1 and gate(1,'GP_GENROKU')==0)
        ExposedMembers.CSC_ReadDomesticRouteGate=function(id,channel)
            if id==0 and channel=='GP_GENROKU' then return active end
            return 0
        end
        Players[0].GetProperty=function()return nil end
        Events.UnitGreatPersonActivated.Fire(0,11,22,33)
        routeUpdate(0)
        deliver()
        assert(customer:GetProperty('CSC_GP_GENROKU_IMPORT')==1)
        assert(localSeller:GetProperty('CSC_GP_GENROKU_EXPORT')==1)
        assert(localSeller:GetProperty('CSC_APOTHECARIES_EXPORT_APOTHECARY_ROUTE')==2)
        assert((foreignOrigin:GetProperty('CSC_GP_GENROKU_IMPORT') or 0)==0)
        assert((seller:GetProperty('CSC_GP_GENROKU_EXPORT') or 0)==0)
        R=CSC_TradeRouteCore
        D=assert(R.ReadDefinitions(GameInfo))
        local facts=ExposedMembers.CSC_TradeRoutes.GetFacts()
        local found=0
        for _,stream in ipairs(assert(R.Forecast(facts,D,0,1))) do
            if stream.channel=='GP_GENROKU' then
                assert(stream.amount==1)
                found=found+1
            end
        end
        assert(found==2)
        local bonus=assert(D.byId.GP_GENROKU)
        assert(#bonus.bits==13)
        for _,n in ipairs({1,2,31,32,33,63,128,255,1024,4096,0}) do
            customer.routes={}
            foreignOrigin.routes={}
            for i=1,n do customer.routes[i]=domestic end
            refresh()
            assert(customer:GetProperty(bonus.importProperty)==n)
            assert(localSeller:GetProperty(bonus.exportProperty)==n)
            local earned={ORIGIN=0,DESTINATION=0}
            for _,p in ipairs(bonus.payouts) do
                local origin=p.recipient=='ORIGIN'
                local city=origin and customer or localSeller
                local property=origin and bonus.importProperty or bonus.exportProperty
                if city:GetProperty(property..'_BIT_'..p.bit)==1 then
                    earned[p.recipient]=earned[p.recipient]+p.amount
                end
            end
            assert(earned.ORIGIN==n and earned.DESTINATION==n)
        end
        customer.routes={domestic,international}
        refresh()
        local ap=GameInfo.Buildings.BUILDING_CSC_APOTHECARIES_APOTHECARY.Index
        local supply='CSC_APOTHECARIES_APOTHECARY_SUPPLIED'
        localSeller.properties[supply]=0
        refresh()
        assert(customer:GetProperty(bonus.importProperty)==0)
        localSeller.properties[supply]=1
        localSeller.pillagedBuildings[ap]=true
        refresh()
        assert(customer:GetProperty(bonus.importProperty)==0)
        localSeller.pillagedBuildings[ap]=nil
        customer.districts[969]={}
        refresh()
        assert(customer:GetProperty(bonus.importProperty)==0)
        customer.districts[969]=nil
        refresh()
        assert(customer:GetProperty(bonus.importProperty)==1)
    """)
    load(lua, 'TradeRoutes/CSC_BTS_TradeRoutePreviewSupport.lua')
    lua.execute("""
        GameInfo.Yields={}
        for i,name in ipairs({'FOOD','PRODUCTION','GOLD','SCIENCE','CULTURE','FAITH'}) do
            local row={Index=i-1, Name=name, YieldType='YIELD_'..name, IconString='[ICON_'..name..']'}
            GameInfo.Yields[i-1]=row
            GameInfo.Yields[row.YieldType]=row
        end
        GameInfo.GreatPersonIndividuals={
            GREAT_PERSON_INDIVIDUAL_CSC_FRANCESCO_DATINI={Index=31,Hash=-31},
            GREAT_PERSON_INDIVIDUAL_CSC_YAEZAKIYA_GENROKU={Index=33,Hash=-33}}
        Game.GetTradeManager=function()return setmetatable({}, {__index=function(_,method)
            return function(_,a,_,b)
                local y={0,0,0,0,0,0}
                if a~=b and method=='CalculateOriginYieldsFromModifiers' then y[2]=1 end
                return y
            end
        end})end
        GetDestinationCityName=function()return 'Destination' end
        CSC_BTS_FormatSignedTooltipAmount=tostring
        Players[0].GetTrade=function()return {GetInternationalYieldModifier=function()return 1 end} end
        Players[1].GetTrade=Players[0].GetTrade
    """)
    bts = script('Lua_UI/TradeRoutes/TradeSupport.lua')
    lua.execute(bts[bts.index('local cscActivationPending'):bts.index('function GetRouteKey(')])
    lua.execute(source_lua(bts[bts.index('function GetYieldsForOriginCity('):bts.index('function GetYieldForOriginCity(')]))
    panel = script('Lua_UI/TradeRoutes/UnitPanel.lua')
    lua.execute(source_lua(panel[:panel.index('local ANIMATION_SPEED')] +
                           panel[panel.index('function TradeUnitView('):panel.index('function AddTradeResourceEntry(')]))
    lua.execute("""
        for _,id in ipairs({31,-31,33,-33}) do
            m_Cache={stale=true}
            Events.UnitGreatPersonActivated.Fire(0,1,1,id)
            assert(not m_Cache.stale)
            m_Cache.interim=true
            Events.GameCoreEventPublishComplete.Fire()
            assert(not m_Cache.interim)
            m_Cache.fresh=true
            Events.GameCoreEventPublishComplete.Fire()
            assert(m_Cache.fresh)
        end
        Round=function(v)return v end
        Controls={TradeResourceList={DestroyAllChildren=function()end},
            TradeYieldGrid={SetHide=function()end},TradeUnitContainer={SetHide=function()end}}
        AddTradeResourceEntry=function(info,value) shown[info.YieldType]=value end
        AddTradeIconEntry=function()end
        international.TraderUnitID=1234
        international.OriginYields={{YieldIndex=1,Amount=1}}
        domestic.TraderUnitID=1235
        domestic.OriginYields={}
        for _,route in ipairs({domestic,international}) do
            local extra=route==domestic and 1 or 0
            active=0
            local old=GetYieldsForDestinationCity(route,true,false)
            active=1
            local oy,ot=GetYieldsForOriginCity(route,true,false)
            local dy,dt=GetYieldsForDestinationCity(route,true,false)
            assert(oy[SCIENCE_INDEX]==2+extra)
            assert(dy[GOLD_INDEX]==old[GOLD_INDEX]+extra)
            if not ordinary_gold then assert(dy[GOLD_INDEX]==extra) end
            assert(oy[PRODUCTION_INDEX]==1-extra)
            assert(string.find(ot[SCIENCE_INDEX],'+'..(2+extra)..' [ICON_Science]',1,true))
            shown={}
            TradeUnitView({IsTradeUnit=true,UnitID=route.TraderUnitID})
            assert(shown.YIELD_SCIENCE==oy[SCIENCE_INDEX])
            assert((shown.YIELD_PRODUCTION or 0)==oy[PRODUCTION_INDEX])
        end
    """)
    print(f'PASS (ordinary Gold={ordinary_gold}): activation, mixed owners, both medicine stages, lost supply, pillage, counters through 4096, '
          'AI route forecast, BTS, Trader and simulated native Datini yield')


if __name__ == '__main__':
    db = load_gameplay(Path(sys.argv[1]))
    has_gold = bool(db.execute("""SELECT 1 FROM CSC_TradeRoutePayoutBindings
                                  WHERE ChannelId!='GP_GENROKU' AND LegKey='EXPORT_GOLD'""").fetchone())
    check_routes(db, has_gold)
    if has_gold:
        # Model the optional Gold companions being absent from the reader.
        # No unrelated rows or game files are modified outside this memory DB.
        db.executescript("""
            DELETE FROM CSC_TradeRoutePayouts WHERE ChannelId!='GP_GENROKU' AND LegKey='EXPORT_GOLD';
            DELETE FROM CSC_TradeRoutePayoutBindings WHERE ChannelId!='GP_GENROKU' AND LegKey='EXPORT_GOLD';
        """)
        db.executescript(script('Data/CSC_Q_ALL_TradeRouteReader.sql'))
        check_routes(db, False)
