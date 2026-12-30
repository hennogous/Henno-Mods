"""Exercise Lite's real session check and startup callbacks across a UI reload."""
from pathlib import Path
from unittest import TestCase

from lupa.lua51 import LuaRuntime


ROOT = Path(__file__).resolve().parents[4] / "Civ Supply Chains/Lua_UI"


class LiteReload(TestCase):
    def setUp(self):
        self.vm = LuaRuntime()
        self.vm.execute("ExposedMembers = {}")
        # The UI and Gameplay have separate globals. Let the exposed function
        # outlive the UI's GameConfiguration, as on a same-process reload.
        self.vm.execute("""
            ui = setmetatable({}, {__index = _G})
            function install(source)
                setfenv(assert(loadstring(source, '@CSC_AdjacencyUI.lua')), ui)()
            end
        """)
        self.vm.globals().install((ROOT / "Adjacencies/CSC_AdjacencyUI.lua").read_text(encoding="utf-8-sig"))
        lite = (ROOT / "AI/CSC_AI_Lite.lua").read_text(encoding="utf-8-sig")
        gate = lite[lite.index("local function singlePlayer()"):lite.index("servicePolicy.isSinglePlayer=singlePlayer")]
        callbacks = lite[lite.index("local disabled = false"):lite.index("-- Register on load and at turn start.")]
        self.vm.execute("""
            reviews, restores = 0, 0
            Game = {GetCurrentGameTurn=function() return 12 end}
            local player = {GetID=function() return 1 end, IsHuman=function() return false end}
            local city = {GetX=function() return 1 end, GetY=function() return 2 end}
            function player:GetCities() return {Members=function() return ipairs({city}) end} end
            PlayerManager = {GetAliveMajors=function() return {player} end}
            Map = {GetPlot=function() return {GetProperty=function() return 1 end} end}
            servicePolicy = {restoreSiteGates=function() restores = restores + 1 end}
            function reviewPlayer() reviews = reviews + 1 end
            GameEvents = {OnGameTurnStarted={Add=function(f) turnStart=f end}}
            Events = {LoadScreenClose={Add=function(f) loadClose=f end}}
            function mode(multi,hotseat)
                return {IsAnyMultiplayer=function() return multi end, IsHotseat=function() return hotseat end}
            end
        """ + gate + callbacks + "\nstartup = advance")

    def test_wait_for_ui_then_restore_sites_once(self):
        self.vm.execute("""
            startup()
            assert(reviews == 0 and restores == 0)
            ui.GameConfiguration = mode(false,false)
            loadClose()
            assert(reviews == 1 and restores == 1)
            turnStart()
            assert(reviews == 2 and restores == 1)
        """)

    def test_unconfirmed_or_shared_session_never_publishes(self):
        self.vm.execute("""
            for _,config in ipairs({{}, mode(nil,false), mode(false,nil),
                                     mode(true,false), mode(false,true)}) do
                ui.GameConfiguration = config
                startup()
                loadClose()
                turnStart()
            end
            assert(reviews == 0 and restores == 0)
        """)
