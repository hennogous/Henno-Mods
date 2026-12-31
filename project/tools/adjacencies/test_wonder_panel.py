"""City Breakdown must not use button methods on stock Wonder grids."""
import unittest

from lupa.lua51 import LuaRuntime

from test_parity import CODE, untype


PANEL = CODE.parent / "WonderServices" / "CSC_WonderServiceCityBreakdown.lua"


class WonderPanelTest(unittest.TestCase):
    def test_two_hosts_and_reused_rows(self):
        lua = LuaRuntime()
        # Model Civ's separate wrappers for the same control in GetChildren
        # and SortChildren. Equality works across calls, table key lookup fails.
        lua.execute("""
            local mt = {__eq=function(a,b) return a.row == b.row end}
            local function wrap(row)
                return setmetatable({row=row, IsHidden=function() return row.hidden end}, mt)
            end
            local rows = {{name='Broadway'}, {name='Bolshoi'}, {name='unused', hidden=true}}
            local stack = {}
            function stack:GetChildren()
                local result = {}
                for i,row in ipairs(rows) do result[i] = wrap(row) end
                return result
            end
            function stack:SortChildren(less)
                table.sort(rows, function(a,b) return less(wrap(a),wrap(b)) end)
            end
            function stack:CalculateSize() end
            function stack:ReprocessAnchoring() end
            function visible()
                local result = {}
                for _,row in ipairs(rows) do
                    if not row.hidden then table.insert(result,row.name) end
                end
                return table.concat(result,'|')
            end
            local pool = {}
            InstanceManager = {new=function() return pool end}
            function pool:ResetInstances()
                for _,instance in ipairs(self) do instance.Top.row.hidden = true end
                self.used = 0
            end
            function pool:GetInstance()
                self.used = self.used + 1
                if not self[self.used] then
                    local row = {}
                    table.insert(rows,row)
                    local top = wrap(row)
                    top.SetToolTipString = function() end
                    top.RegisterCallback = function() end
                    self[self.used] = {Top=top, Icon={SetIcon=function() end},
                        BuildingName={SetText=function(_,name) row.name=name end}}
                end
                self[self.used].Top.row.hidden = false
                return self[self.used]
            end
            include = function() end
            Locale = {Lookup=function(name) return name end}
            Mouse = {}
            ToolTipHelper = {GetBuildingToolTip=function() return '' end}
            local defs = {}
            for i,key in ipairs({'BOLSHOI','BROADWAY'}) do
                local kind = 'BUILDING_CSC_TAILORS_STAGE_4_SERVICE_'..key
                defs[kind] = {Index=i,Name=key,BuildingType=kind}
            end
            GameInfo = {Buildings=defs}
            local city = {GetOwner=function() return 0 end}
            city.GetBuildings = function() return {
                IsPillaged=function() return false end,
                HasBuilding=function(_,id) return enabled[id] end
            } end
            UI = {GetHeadSelectedCity=function() return city end}
            local function event()
                local e = {}
                e.Add = function(fn) e.callback = fn end
                e.Remove = function(fn) assert(e.callback == fn); e.callback = nil end
                return e
            end
            LuaEvents = {CityPanelOverview_Opened=event(), CityPanel_LiveCityDataChanged=event(),
                Suk_CityPanelOverview_Wonders=event()}
            Events = {CitySelectionChanged=event(), ResearchCompleted=event(),
                GovernmentPolicyChanged=event(), GovernmentPolicyObsoleted=event(),
                GreatWorkCreated=event(), GreatWorkMoved=event()}
            function pool:DestroyInstances() end
            ContextPtr = {
                LookUpControl=function() return stack end,
                SetInitHandler=function(_,fn) fn() end,
                SetShutdown=function(_,fn) shutdown=fn end,
                SetRefreshHandler=function(_,fn) refresh=fn end,
                SetHide=function() end,
                RequestRefresh=function() refresh() end,
            }
            function rebuild()
                -- Native CityPanelOverview appends its two Grids again,
                -- leaving the Service buttons ahead of their hosts.
                table.sort(rows, function(a,b)
                    local order = {BROADWAY=1, BOLSHOI=2, Broadway=3, Bolshoi=4, unused=5}
                    return order[a.name] < order[b.name]
                end)
                local notify = LuaEvents.CityPanel_LiveCityDataChanged.callback
                if notify then notify({City=city},true) end
            end
        """)
        # Supply known gameplay locations. The panel must sort by the native
        # host order, which here is the reverse of the Service registration.
        source = untype(PANEL.read_text(encoding="utf-8-sig"))
        lua.execute(source + """
            CollectCompletedWonders = function() return {{PlotIndex=893},{PlotIndex=834}} end
            FindServicePlot = function(_,kind)
                return kind:find('BOLSHOI') and 834 or 893
            end
        """)
        for first, second, expected in [
            (True, True, "Broadway|BROADWAY|Bolshoi|BOLSHOI"),
            (True, False, "Broadway|Bolshoi|BOLSHOI"),
            (False, False, "Broadway|Bolshoi"),
            (False, True, "Broadway|BROADWAY|Bolshoi"),
            (True, True, "Broadway|BROADWAY|Bolshoi|BOLSHOI"),
        ]:
            lua.globals().enabled = lua.table_from([first, second])
            lua.globals().LuaEvents.CityPanelOverview_Opened.callback()
            self.assertEqual(lua.globals().visible(), expected)
            lua.globals().rebuild()
            self.assertEqual(lua.globals().visible(), expected)
        lua.execute("""
            shutdown()
            for _,events in ipairs({Events,LuaEvents}) do
                for _,e in pairs(events) do assert(e.callback == nil) end
            end
        """)
