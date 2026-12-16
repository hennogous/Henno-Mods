"""Verify the settlement replay cannot replace the ordinary planning pass."""
import unittest
from lupa.lua51 import LuaRuntime
from lite_first_request import variant
from rhai5_delivery import LUA
from test_lite_service_unlock import LUA as SOURCE


class FirstRequestTests(unittest.TestCase):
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
