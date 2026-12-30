"""Play both merged route mechanics through the actual shared Lua counter."""
import unittest
from lupa.lua51 import LuaRuntime

import validate as v


class RouteTests(unittest.TestCase):
    def test_domestic_medicine_and_distinct_bakers_buyers(self):
        lua = LuaRuntime()
        lua.execute(v.read(v.MOD / "Lua_UI/TradeRoutes/CSC_TradeRouteCore.lua"))
        lua.execute("""
            local function channel(id, quarter, supply, gate)
                return {id=id,quarter=quarter,district=quarter,supplyProperty=supply,
                        domesticProperty=gate,bits={1,2,4,8,16,32,64,128,256,512,1024,2048,4096}}
            end
            local defs={refrigeration=17,consumerism=18,channels={
                channel('BAKERY','BAKERS','flour'),channel('CAFE','BAKERS','coffee'),
                channel('APOTHECARY','APOTHECARIES','medicine'),
                channel('GP_GENROKU','APOTHECARIES','medicine','CSC_GP_GENROKU_ACTIVE')}}
            local cities={
                ['0:1']={player=0,city=1,properties={flour=1,coffee=1,medicine=1}},
                ['0:2']={player=0,city=2,properties={CSC_GP_GENROKU_ACTIVE=1}},
                ['1:2']={player=1,city=2,properties={CSC_GP_GENROKU_ACTIVE=1}}}
            local domestic={origin='0:2',destination='0:1'}
            local foreign={origin='1:2',destination='0:1'}
            local function count(routes)
                return assert(CSC_TradeRouteCore.Accumulate(routes,cities,defs))['0:1']
            end
            -- Two food deliveries and two routes still represent one importer.
            local one=count({domestic,domestic})
            assert(one.bakersImporters==1 and one.channels.GP_GENROKU.DESTINATION==2)
            local two=count({foreign,domestic})
            assert(two.bakersImporters==2 and two.channels.GP_GENROKU.DESTINATION==1)
            assert(two.channels.APOTHECARY.DESTINATION==2)
            cities['0:2'].properties.CSC_GP_GENROKU_ACTIVE=0
            local expired=count({domestic,foreign})
            assert(expired.bakersImporters==2 and expired.channels.GP_GENROKU.DESTINATION==0)
            -- Removing the 6T objective leaves the domestic modifier available.
            defs.refrigeration=nil
            cities['0:2'].properties.CSC_GP_GENROKU_ACTIVE=1
            local standard=count({domestic,foreign})
            assert(standard.bakersImporters==nil and standard.channels.GP_GENROKU.DESTINATION==1)
        """)
