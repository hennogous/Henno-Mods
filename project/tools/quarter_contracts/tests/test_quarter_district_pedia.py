import unittest
from pathlib import Path

try:
    from lupa.lua51 import LuaRuntime
except ImportError:
    LuaRuntime = None


ROOT = Path(__file__).resolve().parents[4]
SCRIPT = ROOT / "Civ Supply Chains/Lua_UI/Pedia/CivilopediaPage_CSC_QuarterDistricts.lua"
BAKERS = "DISTRICT_CSC_BAKERS_QUARTER"
TAILORS = "DISTRICT_CSC_TAILORS_QUARTER"


@unittest.skipIf(LuaRuntime is None, "requires the isolated Lua 5.1 test dependency")
class QuarterDistrictPediaTests(unittest.TestCase):
    def setUp(self):
        self.lua = LuaRuntime()
        self.lua.execute("""
            local function rows(items)
                return function()
                    local i = 0
                    return function() i = i + 1; return items[i] end
                end
            end
            local districts = {}
            GameInfo = {
                Districts = setmetatable({}, { __call = rows(districts) }),
                Leaders = { WILFRID = { InheritFrom = 'LEADER_DEFAULT' } },
                CivilizationTraits = rows({ { CivilizationType = 'CANADA', TraitType = 'CANADIAN' } }),
                LeaderTraits = rows({ { LeaderType = 'WILFRID', TraitType = 'WILFRID_TRAIT' } }),
                ExcludedDistricts = rows({ { DistrictType = 'DISTRICT_EXTRA', TraitType = 'WILFRID_TRAIT' } }),
            }
            local tags, replacements = {}, {}
            GameInfo.TypeTags = rows(tags)
            GameInfo.DistrictReplaces = rows(replacements)
            function AddDistrict(kind, name, trait, internal)
                local row = { DistrictType = kind, Name = name, TraitType = trait, InternalOnly = internal }
                districts[#districts + 1] = row
                GameInfo.Districts[kind] = row
            end
            function AddTag(kind, tag)
                tags[#tags + 1] = { Type = kind, Tag = 'CLASS_CSC_' .. tag }
            end
            function AddReplacement(base, unique)
                replacements[#replacements + 1] = { ReplacesDistrictType = base, CivUniqueDistrictType = unique }
            end
            function SetPlayer(civilization, leader)
                playerId = civilization and 0 or -1
                PlayerConfigurations[0] = {
                    GetCivilizationTypeName = function() return civilization end,
                    GetLeaderTypeName = function() return leader end,
                }
            end
            PlayerConfigurations = {}
            Game = { GetLocalPlayer = function() return playerId end }
            Locale = {
                Lookup = function(name) return name end,
                Compare = function(a, b) if a == b then return 0 elseif a < b then return -1 else return 1 end end,
            }
            function GetChapterBody() return { 'Stock chapter' } end
            function AddChapter() return 'stock' end
            function AddParagraphs() return 'stock' end
            function ResetPageContent() return 'reset' end
            SetPlayer('ROME', 'TRAJAN')
        """)
        self.lua.globals().include = lambda name: self.lua.execute(
            (SCRIPT.parent.parent/'Notifications_Suk_MCUIS'/f'{name}.lua').read_text(encoding='utf-8-sig'))
        self.lua.execute(SCRIPT.read_text(encoding="utf-8"))

    def chapter(self, page, chapter):
        result = self.lua.globals().GetChapterBody("DISTRICTS", page, chapter)
        return result[1] if result else None

    def test_hanging_indents_in_both_columns_and_reset(self):
        self.lua.execute("""
            local key = 'LOC_PEDIA_CONCEPTS_PAGE_CSC_QUARTERS_CHAPTER_CONSTRUCTION_PARA_1'
            local title = 'LOC_CSC_QUARTER_CONSTRUCTION_TITLE'
            local section, page = 'CONCEPTS', 'CSC_QUARTERS'
            function GetCurrentPage() return section, page end
            function AddHeader(h) assert(h == title) end
            function AddParagraph(k) assert(k == 'plain') end
            Locale.Lookup = function(k)
                assert(k == key)
                return '[ICON_Bullet] Long rule[NEWLINE][COLOR:DarkBlue]    [ICON_Bullet][ENDCOLOR] Note'
            end
            local rows, group = {}, nil
            Controls = {LeftColumnStack = {}, PageChaptersStack = {}}
            InstanceManager = {}
            function InstanceManager:new(style, root)
                local pool = {}
                function pool:ResetInstances() rows = {} end
                function pool:GetInstance(parent)
                    if root == 'Root' then
                        group = {parent = parent, SetSizeY = function(self,y) self.height = y end}
                        return {Root = group, TextStack = {SetHide = function() end}}
                    end
                    assert(parent == group)
                    local c = {}
                    function c:SetOffsetVal(x,y) self.x, self.y = x,y end
                    function c:SetWrapWidth(w) self.right = self.x + w end
                    function c:SetText(text) rows[text] = self end
                    function c:GetSizeY() return self == rows['Long rule'] and 34 or 17 end
                    return {Paragraph = c}
                end
                return pool
            end
            local function check(parent, right)
                assert(group.parent == parent and group.height == 51)
                assert(rows.Note.x > rows['Long rule'].x and rows.Note.y == 34)
                assert(rows.Note.right == right and rows['Long rule'].right == right)
                assert(ResetPageContent() == 'reset' and not next(rows))
            end
            AddParagraphs({key, 'plain'})
            check(Controls.PageChaptersStack, 712)
            section, page = 'DISTRICTS', 'DISTRICT_CSC_TAILORS_QUARTER'
            AddChapter(title, {key})
            check(Controls.LeftColumnStack, 440)
            assert(AddChapter('Materials', {'[ICON_BULLET] Cotton'}) == 'stock')
            section, page = 'BUILDINGS', 'BUILDING_LIBRARY'
            assert(AddChapter('History', {key}) == 'stock')
            assert(AddParagraphs({key}) == 'stock')
        """)

    def test_base_lists_use_tags_and_leave_other_chapters_to_stock_renderer(self):
        self.lua.execute("""
            AddDistrict('DISTRICT_CITY_CENTER', 'City Center')
            AddDistrict('DISTRICT_INTERNAL', 'Internal district', nil, true)
            AddTag('DISTRICT_CITY_CENTER', 'BAKERS_SALES')
            AddTag('DISTRICT_INTERNAL', 'BAKERS_SALES')
            AddTag('MISSING_DISTRICT', 'BAKERS_SALES')
        """)
        self.assertEqual(self.chapter(BAKERS, "CSCSALES"), "[ICON_BULLET][ICON_DISTRICT_CITY_CENTER] City Center")
        self.assertIsNone(self.chapter(BAKERS, "CSCGOODS"))
        self.assertEqual(self.chapter(BAKERS, "CSCBASE"), "Stock chapter")
        self.assertEqual(self.chapter("DISTRICT_HARBOR", "CSCSALES"), "Stock chapter")

    def test_city_lights_replacements_follow_the_active_player(self):
        self.lua.execute("""
            AddDistrict('DISTRICT_RURALCOMMUNITYA', 'Farming Town')
            AddDistrict('DISTRICT_COREX_FRONTIER_TOWN', 'Frontier Town', 'CANADIAN')
            AddDistrict('DISTRICT_EXTRA', 'Extra Town')
            AddDistrict('DISTRICT_COREX_VENICE_01', 'Venetian Borough', 'MINOR_CIV_ANTIOCH_TRAIT')
            AddReplacement('DISTRICT_RURALCOMMUNITYA', 'DISTRICT_COREX_FRONTIER_TOWN')
            for _, quarter in ipairs({ 'BAKERS', 'TAILORS' }) do
                AddTag('DISTRICT_RURALCOMMUNITYA', quarter .. '_GOODS_PROVIDER')
                AddTag('DISTRICT_COREX_FRONTIER_TOWN', quarter .. '_GOODS_PROVIDER')
                AddTag('DISTRICT_COREX_FRONTIER_TOWN', quarter .. '_SALES_FOOD')
                AddTag('DISTRICT_EXTRA', quarter .. '_GOODS_PROVIDER')
                AddTag('DISTRICT_COREX_VENICE_01', quarter .. '_SALES')
            end
        """)
        for page in (BAKERS, TAILORS):
            with self.subTest(page=page):
                self.lua.globals().SetPlayer("ROME", "TRAJAN")
                goods = self.chapter(page, "CSCGOODS")
                self.assertIn("Farming Town", goods)
                self.assertNotIn("Frontier Town", goods)
                self.lua.globals().SetPlayer("CANADA", "WILFRID")
                self.assertEqual(self.chapter(page, "CSCGOODS"), "[ICON_BULLET][ICON_DISTRICT_COREX_FRONTIER_TOWN] Frontier Town")
                self.assertIsNone(self.chapter(page, "CSCSALES"))
                self.lua.globals().SetPlayer(None, None)
                goods = self.chapter(page, "CSCGOODS")
                self.assertIn("Farming Town", goods)
                self.assertIn("Frontier Town", goods)
