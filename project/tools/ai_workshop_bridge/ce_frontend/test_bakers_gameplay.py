"""Check live-script wiring against a cross-city Bakers supplier fixture."""

from pathlib import Path
import unittest

from lupa.lua51 import LuaRuntime


SOURCE = Path(__file__).resolve().parents[4] / 'Civ Supply Chains/Lua_UI/AI'


def gameplay_source(name):
    directory = SOURCE.parent / 'TradeRoutes' if name.startswith('CSC_TradeRoute') else SOURCE
    return (directory / f'{name}.lua').read_text(encoding='utf-8')


FIXTURE = r'''
local function iterator(rows)
    local i = 0
    return function() i = i + 1; return rows[i] end
end
local function info(rows)
    return setmetatable(rows, {__call = function() return iterator(rows) end})
end
local bakers = {Index=3,DistrictType='DISTRICT_CSC_BAKERS_QUARTER'}
local center = {Index=0,DistrictType='DISTRICT_CITY_CENTER'}
local cattle = {Index=4,ResourceType='RESOURCE_CATTLE'}
local pastureKind = {Index=5}
local alternateKind = {Index=6}
GameInfo = {
    Districts=info({center,{Index=1},{Index=2},bakers,DISTRICT_CSC_BAKERS_QUARTER=bakers,
        DISTRICT_CITY_CENTER=center}),
    Resources={[4]=cattle,RESOURCE_CATTLE=cattle},
    Improvements={[5]=pastureKind, [6]=alternateKind,
        IMPROVEMENT_PASTURE=pastureKind, IMPROVEMENT_FIXTURE=alternateKind},
    Buildings={
        BUILDING_GRANARY={Index=8,Hash=108,PrereqDistrict='DISTRICT_CITY_CENTER'},
        BUILDING_CSC_BAKERS_WATER_MILL={Index=9,Hash=109,PrereqDistrict=bakers.DistrictType},
        BUILDING_CSC_BAKERS_WIND_MILL={Index=10,Hash=110,PrereqDistrict=bakers.DistrictType},
        BUILDING_FIXTURE_GRANARY={Index=11,Hash=111,PrereqDistrict='DISTRICT_CITY_CENTER'},
    },
    BuildingReplaces=info({
        {ReplacesBuildingType='BUILDING_GRANARY',CivUniqueBuildingType='BUILDING_FIXTURE_GRANARY'},
    }),
    DistrictReplaces=info({}),
    CSC_QuarterFlowBuildings=info({
        {QuarterKey='BAKERS',Stage=2,BuildingType='BUILDING_CSC_BAKERS_WIND_MILL'},
        {QuarterKey='BAKERS',Stage=2,BuildingType='BUILDING_CSC_BAKERS_WATER_MILL'},
    }),
    CSC_QuarterCustomerBuildings=info({
        {QuarterKey='BAKERS',ProducerStage=2,BuildingType='BUILDING_GRANARY'},
    }),
    Improvement_ValidResources=info({
        {ResourceType='RESOURCE_CATTLE',ImprovementType='IMPROVEMENT_PASTURE'},
        {ResourceType='RESOURCE_CATTLE',ImprovementType='IMPROVEMENT_FIXTURE'},
    }),
}
CSC_Adjacency = {
    ByDistrict={},
    Initialize=function() end,
    ResourceVisible=function() return true end,
    HasTag=function(tag, resource) return tag=='CLASS_CSC_BAKERS_BASE' and resource=='RESOURCE_CATTLE' end,
}
local quarter = {GetType=function() return 3 end, GetX=function() return 10 end, GetY=function() return 10 end,
    GetIndex=function() return 100 end, IsComplete=function() return true end, IsPillaged=function() return false end}
local districts = {GetNumDistricts=function() return 1 end, GetDistrictByIndex=function() return quarter end}
city = {GetDistricts=function() return districts end, GetProperty=function() return 1 end,
    GetID=function() return 42 end}
local cities = {Members=function()
    local once = false
    return function() if not once then once = true; return 1,city end end
end}
local function player(id, human)
    return {GetID=function() return id end, IsHuman=function() return human end,
        GetTeam=function() return 9 end, GetCities=function() return cities end}
end
Players = {[0]=player(0,true), [3]=player(3,false)}
PlayerManager = {GetAliveMajors=function() return {Players[0],Players[3]} end}
PlayersVisibility = {[3]={IsRevealed=function() return true end}}
pasture = {GetIndex=function() return 101 end, GetX=function() return 11 end, GetY=function() return 10 end,
    GetResourceType=function() return 4 end, GetOwner=function() return 3 end, GetDistrictType=function() return -1 end,
    GetImprovementType=function() return improvement end, IsImprovementPillaged=function() return pillaged end,
    CanHaveDistrict=function(_, district, owner, cityID) return district==1 and owner==3 and cityID==42 end}
improvement, pillaged = 5, false
Map = {GetPlot=function() return quarter end, GetPlotByIndex=function() return pasture end,
    GetAdjacentPlots=function() return {pasture} end, GetGridSize=function() return 40,30 end}
Cities = {GetPlotPurchaseCity=function() return {GetOwner=function() return 3 end,GetID=function() return 42 end} end}
-- The native wrapper's third argument is player ID; team 9 deliberately differs.
ImprovementBuilder = {CanHaveImprovement=function(_, _, playerID) assert(playerID==3); return true end}
local properties = {}
turn = 1
Game = {GetCurrentGameTurn=function() return turn end,GetProperty=function(_,k) return properties[k] end,
    SetProperty=function(_,k,v) properties[k]=v end}
ExposedMembers = {}
-- The native entry queries the advanced setting before it loads the CE
-- publisher. A save from before that option existed returns nil here.
GameConfiguration = {GetValue=function()return nil end}
GameEvents = {OnGameTurnStarted={Add=function(callback) boundary=callback end}}
Events = {}
version, packet = 0, nil
CE_AIDistrictScoresBegin = function(v) version=v; packet={}; builders={}; wonderStages=0; return 1 end
CE_AIDistrictScoresAllow = function(id) assert(id==3); return 1 end
CE_AIDistrictScoresEntry = function(...) packet[#packet+1]={...}; return 1 end
CE_AIDistrictScoresCommit = function() return 1 end
CE_AIDistrictScoresDisable = function() packet=nil; return 1 end
CE_AIDistrictScoresStatus = function() return '{"ready":1,"faults":0,"version":'..version..'}' end
'''


class BakersGameplayTest(unittest.TestCase):
    def test_fallback_scans_once_only_when_its_bids_have_a_consumer(self):
        lua = LuaRuntime()
        lua.execute(FIXTURE)
        lua.globals().print = lambda *args: None
        lua.globals().include = lambda name: lua.execute(gameplay_source(name)) if name!='CSC_AdjacencyCore' else None
        lua.execute(gameplay_source('CSC_AI_BakersGameplay'))
        lua.execute('''
ExposedMembers.CSC_Adjacency={IsSinglePlayer=function()return true end}
local protection={player=3,city=42,district=1,plot=101,delta=-512,protectionQ8=512}
CSC_AI_QuarterPlacement.MaterialDeductions=function()return{protection},{},{},{},{},{}end
local scans=0
CSC_AI_QuarterSiteForecasts=function()
 scans=scans+1;return {{player=3,city=42,district=3,plot=100,delta=256}}
end
CSC_AI_EconomyAdapters.Snapshot=function(_,_,ui)
 if turn==3 then return nil,'unsupported' end
 return {ui=ui,chains={},CustomerOptions=function()return{}end,QuoteCount=function()return 0 end}
end
CSC_AI_EconomyAdapters.QuarterBids=function(_,_,protected,entries)
 assert(protected[101] and #entries==1 and entries[1]==protection)
 if turn==2 then error('simulated quote fault')end
 return entries,{evaluated=0,final=0,unknown=0,streams=0,omissions=0}
end
boundary();assert(scans==0 and #packet==1 and packet[1][5]==-512)
for t=2,3 do
 turn=t;boundary();assert(scans==t-1 and #packet==2)
 local kept={};for _,row in ipairs(packet)do kept[row[4]]=row[5]end
 assert(kept[100]==256 and kept[101]==-512)
end
''')

    def test_network_games_and_unknown_modes_never_publish_on_load_or_turn(self):
        ui = SOURCE.parent / 'Adjacencies/CSC_AdjacencyUI.lua'
        for mode in ('network', 'hotseat', 'missing-query', 'unknown-result'):
            with self.subTest(mode=mode):
                lua = LuaRuntime()
                lua.execute(FIXTURE)
                lua.globals().print = lambda *args: None
                lua.globals().include = lambda name: lua.execute(gameplay_source(name)) if name != 'CSC_AdjacencyCore' else None
                lua.globals().mode = mode
                lua.execute('''
                    GameConfiguration.IsAnyMultiplayer=function()
                        if mode=='unknown-result' then return nil end
                        return mode=='network'
                    end
                    GameConfiguration.IsHotseat=function()return mode=='hotseat' end
                    if mode=='missing-query' then GameConfiguration.IsAnyMultiplayer=nil end
                    Events.LoadScreenClose={Add=function(fn) loadClosed=fn end}
                    writes,disables,reads=0,0,0
                    Game.SetProperty=function() writes=writes+1 end
                    CE_AIDistrictScoresDisable=function() disables=disables+1;packet=nil;return 1 end
                    CE_AIDistrictScoresStatus=function() reads=reads+1;return '{"ready":1,"faults":0,"version":0}' end
                    packet={'previous session'}
                ''')
                lua.execute(ui.read_text(encoding='utf-8'))
                lua.execute(gameplay_source('CSC_AI_BakersGameplay'))
                lua.execute('loadClosed(); turn=2; boundary()')
                self.assertTrue(lua.eval('packet==nil and version==0 and writes==0 and reads==0 and disables>=1'))

    def test_publisher_enables_only_the_finishing_consumer_by_default(self):
        lua = LuaRuntime()
        lua.execute(FIXTURE)
        lua.globals().print = lambda _: None

        def include(name):
            if name != 'CSC_AdjacencyCore':
                lua.execute(gameplay_source(name))

        lua.globals().include = include
        include('CSC_AI_BakersGameplay')
        lua.execute("""
            ExposedMembers.CSC_Adjacency={IsSinglePlayer=function() return true end}
            CSC_AI_QuarterPlacement.MaterialDeductions=function() return {},{},{},{},{},{} end
            CSC_AI_QuarterSiteForecasts=function() return {} end
            CSC_AI_QuarterPlacement.MaterialBuilderOffers=function(_,_,_,_,limit)
                dispatchLimit=limit
                return {},{}
            end
            CE_AIMaterialWorkerFinishOffer=function() return 1 end
            CE_AIMaterialDevelopmentStatus=function()
                return '{"abi":1,"workerReady":1,"workerFinishOnly":1}'
            end
            boundary()
            assert(dispatchLimit==4)
            CSC_AI_TEST_LAST_SUPPLIER_FINISH=false
            turn=2; boundary()
            assert(dispatchLimit==0)
            CSC_AI_TEST_LAST_SUPPLIER_FINISH=nil
            CE_AIMaterialDevelopmentStatus=function() return '{"abi":1,"workerReady":1}' end
            turn=3; boundary()
            assert(dispatchLimit==0)
        """)

    def test_oversized_managed_packet_preserves_defaults_and_highest_positive_offers(self):
        lua=LuaRuntime()
        lua.execute(FIXTURE)
        messages=[]
        lua.globals().print=messages.append
        def include(name):
            if name!='CSC_AdjacencyCore':
                lua.execute(gameplay_source(name))
        lua.globals().include=include
        include('CSC_AI_BakersGameplay')
        lua.execute('''
ExposedMembers.CSC_Adjacency={IsSinglePlayer=function()return true end}
CSC_AI_QuarterPlacement.MaterialDeductions=function()return{},{},{},{},{},{}end
CSC_AI_QuarterSiteForecasts=function()return{{player=3,city=42,district=1,plot=100,delta=256}}end
CSC_AI_EconomyAdapters.Snapshot=function(_,_,ui)return{ui=ui,chains={},QuoteCount=function()return 0 end}end
CSC_AI_EconomyAdapters.DeferredQuarterQ8=-262144
CE_AIDistrictScoresManagedType=function(player,district,default)assert(player==3 and district==3 and default==-262144);managed=true;return 1 end
CE_AIDistrictScoresFinalEntry=function(...)packet[#packet+1]={...};return 1 end
CSC_AI_EconomyAdapters.QuarterBids=function()
 local entries={};for i=1,4097 do entries[i]={player=3,city=i,district=3,plot=100,finalQ8=i,delta=0}end
 entries[#entries+1]={player=3,city=42,district=1,plot=100,delta=-512}
 return entries,{evaluated=4097,final=4097,unknown=0,streams=0,omissions=0,managed=true}
end
boundary()
assert(packet and #packet==4096 and packet[1][5]==-512 and version==1 and managed)
assert(packet[2][5]==4097 and packet[4096][5]==3)
''')
        self.assertTrue(any('CSC_AI_ECONOMY_CAPACITY_TRIM' in message for message in messages))

    def test_paid_customer_site_is_logged_after_commit_and_read_within_receipt_limit(self):
        lua = LuaRuntime()
        lua.execute(FIXTURE)
        messages = []
        lua.globals().print = messages.append

        def include(name):
            if name != 'CSC_AdjacencyCore':
                lua.execute(gameplay_source(name))

        lua.globals().include = include
        include('CSC_AI_BakersGameplay')
        lua.execute('''
ExposedMembers.CSC_Adjacency={IsSinglePlayer=function()return true end}
CSC_AI_QuarterPlacement.MaterialDeductions=function()return{},{},{},{},{},{}end
CSC_AI_QuarterSiteForecasts=function()return{}end
CSC_AI_EconomyAdapters.Snapshot=function(_,_,ui)
    return{ui=ui,chains={},QuoteCount=function()return 0 end}
end
CE_AIDistrictPurchaseCompletionStage=function()return 1 end
CE_AIDistrictPurchaseCompletionStatus=function()return '{"ready":1,"faults":0,"capacity":4096}' end
CE_AIDistrictPurchaseCompletionReceipt=function()return '{}' end
city:GetDistricts().HasDistrict=function(_,district)return district==3 end
CE_AIDistrictScoresReceipt=function()return '{"staged":1,"writes":0}' end
CSC_AI_EconomyAdapters.QuarterBids=function(snapshot)
    snapshot.planCustomerPurchases=true
    local count=turn==1 and 17 or 4096
    local entries={}
    for i=1,count do entries[i]={player=3,city=i,district=2,plot=100,delta=64,customer=true} end
    entries[#entries+1]={player=3,city=42,district=1,plot=101,delta=122,customer=true,customerPurchaseGold=35}
    return entries,{evaluated=0,final=0,unknown=0,streams=0,omissions=0}
end
boundary(); turn=2; boundary()
assert(packet and #packet==4096 and version==2)
''')
        offers = [line for line in messages if 'CSC_AI_CUSTOMER_LAND_OFFER' in line]
        self.assertEqual(len(offers), 1)
        self.assertIn('plot=101 invoice=35 bidQ8=122 version=1', offers[0])
        receipts = [line for line in messages if 'CSC_AI_CUSTOMER_RECEIPT' in line]
        self.assertEqual(len(receipts), 16)
        self.assertIn('version=1 player=3 city=42 district=1 plot=101', receipts[0])

    def test_balanced_two_stage_bid_keeps_publication_order_across_input_permutations(self):
        lua = LuaRuntime()
        lua.execute(FIXTURE)
        lua.globals().print = lambda *args: None
        lua.globals().include = lambda name: lua.execute(gameplay_source(name)) if name != 'CSC_AdjacencyCore' else None
        lua.execute(gameplay_source('CSC_AI_BakersGameplay'))
        lua.execute('''
            ExposedMembers.CSC_Adjacency={IsSinglePlayer=function()return true end}
            CSC_AI_QuarterPlacement.MaterialDeductions=function()return {},{},{},{},{},{} end
            CSC_AI_QuarterSiteForecasts=function()return {} end
            CSC_AI_EconomyAdapters.Snapshot=function(_,_,ui)
                return {ui=ui,chains={},QuoteCount=function()return 0 end}
            end
            CE_AIDistrictScoresFinalEntry=CE_AIDistrictScoresEntry
            CE_AIDistrictScoresEarlyCost=CE_AIDistrictScoresEntry
            local rows={
                {player=3,city=1,district=3,plot=100,finalQ8=200,delta=0},
                {player=3,city=2,district=1,plot=100,earlyCostQ8=64,delta=64},
                {player=3,city=3,district=3,plot=100,finalQ8=400,delta=0},
            }
            for _,order in ipairs({'123','132','213','231','312','321'}) do
                CSC_AI_EconomyAdapters.QuarterBids=function()
                    local offers={}
                    for n in order:gmatch('%d') do offers[#offers+1]=rows[tonumber(n)] end
                    return offers,{evaluated=3,final=2,unknown=0,streams=0,omissions=0}
                end
                boundary()
                assert(packet and #packet==3)
                assert(packet[1][2]==2 and packet[2][2]==3 and packet[3][2]==1,order)
                turn=turn+1
            end
        ''')

    def test_owned_supplier_readiness_distinguishes_unlock_and_repair(self):
        lua = LuaRuntime()
        lua.execute(FIXTURE)
        lua.execute((SOURCE / 'CSC_AI_QuarterPlacement.lua').read_text(encoding='utf-8'))
        lua.execute("""
            for _, id in ipairs({5,6}) do GameInfo.Improvements[id].PrereqTech='TECH_FIXTURE' end
            GameInfo.Technologies={TECH_FIXTURE={Index=12}}
            Players[3].GetTechs=function()
                return {HasTech=function(_, index) return index==12 and unlocked end}
            end
            function supplier()
                local planner=CSC_AI_QuarterPlacement
                return planner.ReadSuppliers(Players[3], Map.GetPlot(), planner.StageTwoProfiles()[1]).base[1]
            end
            improvement, unlocked = -1, false
            assert(supplier() and not supplier().ready and not supplier().working)
            unlocked = true
            assert(supplier().ready and not supplier().working)
            improvement, pillaged, unlocked = 5, true, false
            assert(supplier().ready and not supplier().working)
            pillaged = false
            assert(supplier().ready and supplier().working)
        """)

    def test_optional_native_receipts_are_read_before_the_next_packet(self):
        lua = LuaRuntime()
        lua.execute(FIXTURE)
        messages = []
        lua.globals().print = messages.append

        def include(name):
            if name != 'CSC_AdjacencyCore':
                lua.execute(gameplay_source(name))

        lua.globals().include = include
        include('CSC_AI_BakersGameplay')
        lua.execute("""
            ExposedMembers.CSC_Adjacency={IsSinglePlayer=function() return true end}
            CSC_AI_QuarterPlacement.MaterialDeductions=function()
                return {},{},{{player=3,city=42,building=8,delta=256}},{},{},{}
            end
            CSC_AI_QuarterSiteForecasts=function()
                return {{player=3,city=42,district=2,plot=100,delta=256,customer=true,
                         connectionOrder='plannedSupply',connectionCostQ8=4096}}
            end
            CE_AIBuildingNominationStatus=function()
                return '{"ready":1,"faults":0,"maxBidQ8":1024}'
            end
            CE_AIBuildingNominationBid=function() return 1 end
            local receiptReads=0
            CE_AIDistrictScoresReceipt=function(v,p,c,d,i)
                assert(v==version and p==3 and c==42 and d==2 and i==100)
                receiptReads=receiptReads+1
                return '{"staged":1,"scoreAttempts":0}'
            end
            CE_AIBuildingNominationReceipt=function(v,p,c,b)
                assert(v==version and p==3 and c==42 and b==8)
                return '{"staged":1,"forecasts":1,"comparisons":0}'
            end
            boundary()
            turn=2; boundary()
            assert(receiptReads==1) -- same committed row in the customer and connection logs
        """)
        self.assertTrue(any('CSC_AI_CONNECTION_RECEIPT turn=2 version=1' in line
                            and 'order=plannedSupply costQ8=4096' in line for line in messages))
        self.assertIn('CSC_AI_CUSTOMER_RECEIPT turn=2 version=1 player=3 city=42 district=2 plot=100 '
                      'result={"staged":1,"scoreAttempts":0}', messages)
        self.assertIn('CSC_AI_BUILDING_RECEIPT turn=2 version=1 player=3 city=42 building=8 '
                      'result={"staged":1,"forecasts":1,"comparisons":0}', messages)
        lua.execute("CE_AIDistrictScoresReceipt=function() error('fixture') end; turn=3; boundary()")
        self.assertEqual(lua.eval('version'), 3)
        self.assertTrue(any('readbackError' in line for line in messages))

    def test_tailors_uses_same_builder_and_repair_rules_with_multiple_deposits(self):
        lua = LuaRuntime()
        lua.execute(FIXTURE)
        lua.execute("""
            local tailor = GameInfo.Districts.DISTRICT_CSC_BAKERS_QUARTER
            GameInfo.Districts.DISTRICT_CSC_BAKERS_QUARTER = nil
            tailor.DistrictType = 'DISTRICT_CSC_TAILORS_QUARTER'
            GameInfo.Districts.DISTRICT_CSC_TAILORS_QUARTER = tailor
            GameInfo.Districts.DISTRICT_HARBOR = {Index=2, DistrictType='DISTRICT_HARBOR'}
            GameInfo.Buildings.WORKSHOP = {Index=9, Hash=109, PrereqDistrict=tailor.DistrictType}
            GameInfo.Buildings.LIGHTHOUSE = {Index=8, Hash=108, PrereqDistrict='DISTRICT_HARBOR'}
            local function row(value)
                return function()
                    local used = false
                    return function() if not used then used = true; return value end end
                end
            end
            GameInfo.CSC_QuarterFlowBuildings = row({QuarterKey='TAILORS', Stage=2, BuildingType='WORKSHOP'})
            GameInfo.CSC_QuarterCustomerBuildings = row({QuarterKey='TAILORS', ProducerStage=2, BuildingType='LIGHTHOUSE'})
            GameInfo.Civics = {CIVIC_NAVAL_TRADITION={Index=7}, CIVIC_MERCANTILISM={EraType='ERA_RENAISSANCE'}}
            GameInfo.Eras = {ERA_RENAISSANCE={Index=3}, ERA_INDUSTRIAL={Index=4}}
            GameInfo.Technologies = {TECH_STEAM_POWER={EraType='ERA_INDUSTRIAL'}}
            GameInfo.Units = function()
                local units = {
                    {Hash=121, Domain='DOMAIN_SEA', PromotionClass='PROMOTION_CLASS_NAVAL_MELEE',
                        PrereqTech='TECH_STEAM_POWER'},
                    {Hash=120, Domain='DOMAIN_SEA', PromotionClass='PROMOTION_CLASS_NAVAL_RAIDER',
                        PrereqCivic='CIVIC_MERCANTILISM'},
                }
                local index = 0
                return function()
                    index = index + 1
                    return units[index]
                end
            end
            era, shipLegal, shipVisible, shipChecks, shipQueries = 3, true, true, 0, 0
            Players[3].GetEra = function() return era end
            MilitaryFormationTypes = {STANDARD_MILITARY_FORMATION=1}
            CityManager = {GetCity=function(player, cityID)
                assert(player==3)
                return {GetBuildQueue=function()
                    return {CanProduce=function(_, item, visibleOnly, returnReasons)
                        if type(item)=='number' then return item==108 or item==109 end
                        shipQueries = shipQueries + 1
                        assert(cityID==77 and item.UnitType==120 and item.MilitaryFormationType==1)
                        if visibleOnly then return shipVisible end
                        assert(returnReasons)
                        shipChecks = shipChecks + 1
                        return shipLegal
                    end}
                end}
            end}
            Players[3].GetCulture = function() return {HasCivic=function(_, id) return id==7 end} end
            CSC_Adjacency.HasTag = function(tag) return tag=='CLASS_CSC_TAILORS_BASE' end
            city.GetProperty = function() return 0 end
            city.GetBuildings = function()
                return {HasBuilding=function(_, id) return id==9 and workshop end,
                    IsPillaged=function() return damaged end, GetBuildingLocation=function() return 100 end}
            end
            local harbor = {GetIndex=function() return 99 end, GetOwner=function() return 3 end,
                GetDistrictType=function() return 2 end, GetResourceType=function() return -1 end}
            local alternative = setmetatable({GetIndex=function() return 98 end,
                GetImprovementType=function() return -1 end, IsImprovementPillaged=function() return false end},
                {__index=pasture})
            local getPlot = Map.GetPlotByIndex
            Map.GetPlotByIndex = function(id) return id==98 and alternative or getPlot(id) end
            Map.GetAdjacentPlots = function() return {alternative,pasture,harbor} end
            local getBuyer = Cities.GetPlotPurchaseCity
            Cities.GetPlotPurchaseCity = function(plot)
                if plot~=harbor then return getBuyer(plot) end
                return {GetOwner=function() return 3 end, GetID=function() return 77 end,
                    GetBuildings=function()
                        return {HasBuilding=function(_, id) return id==8 and lighthouse end,
                            IsPillaged=function() return false end, GetBuildingLocation=function() return 99 end}
                    end}
            end
            Map.GetPlot().IsPillaged = function() return damaged end
            workshop, lighthouse, damaged, pillaged = true, true, false, true
        """)
        lua.execute((SOURCE.parent / 'Adjacencies/CSC_AdjacencyUI.lua').read_text(encoding='utf-8'))
        lua.execute((SOURCE / 'CSC_AI_QuarterPlacement.lua').read_text(encoding='utf-8'))
        lua.execute("""
            CSC_AI_EconomyAdapters={
                SupplyValue=function() end,
                StageTwoCustomerValue=function(_,chain,buyer,plot,building)
                    assert(chain.profile.key=='TAILORS' and buyer:GetID()==77 and plot==99 and building.Index==8)
                    return 7712
                end,
            }
            function plan()
                local _, jobs, buildings, repairs = CSC_AI_QuarterPlacement.MaterialDeductions(
                    Players[3], true, 16384, 131072, ExposedMembers.CSC_Adjacency.CanProduceItem, true,{})
                local values = {}
                for _, job in ipairs(jobs) do
                    if job.deltaQ8 then values[job.plot] = job.deltaQ8 end
                end
                return values, buildings, repairs
            end
            jobs, buildings, repairs = plan()
        """)
        self.assertEqual(lua.eval('jobs[101]'), 14336)
        self.assertIsNone(lua.eval('jobs[98]'))
        lua.execute('pillaged=false; lighthouse=false; jobs, buildings, repairs=plan()')
        self.assertEqual(lua.eval('buildings[1].city'), 77)
        self.assertEqual(lua.eval('buildings[1].delta'), 7712)
        lua.execute('local tags=CSC_Adjacency.HasTag; CSC_Adjacency.HasTag=function()return false end;'
                    'jobs, buildings, repairs=plan(); CSC_Adjacency.HasTag=tags')
        self.assertEqual(lua.eval('buildings[1].delta'), 7712)
        lua.execute('lighthouse=true; workshop=false; jobs, buildings, repairs=plan()')
        self.assertEqual(lua.eval('buildings[1].city'), 42)
        self.assertEqual(lua.eval('buildings[1].delta'), 114688)
        self.assertEqual(lua.eval('shipChecks'), 1)
        self.assertEqual(lua.eval('shipQueries'), 2)
        lua.execute('shipLegal=false; jobs, buildings, repairs=plan()')
        self.assertEqual(lua.eval('buildings[1].delta'), 4608)
        self.assertEqual(lua.eval('shipChecks'), 2)
        lua.execute('shipLegal=true; shipVisible=false; jobs, buildings, repairs=plan()')
        self.assertEqual(lua.eval('buildings[1].delta'), 4608)
        self.assertEqual(lua.eval('shipChecks'), 2)
        lua.execute('shipVisible=true; era=4; jobs, buildings, repairs=plan()')
        self.assertEqual(lua.eval('buildings[1].delta'), 4608)
        self.assertEqual(lua.eval('shipChecks'), 2)
        lua.execute('workshop=true; damaged=true; jobs, buildings, repairs=plan()')
        self.assertEqual(lua.eval('repairs[1].district'), 3)
        self.assertEqual(lua.eval('#buildings'), 0)
        lua.execute('pasture.GetImprovementType=function() return -1 end; jobs, buildings, repairs=plan()')
        self.assertEqual(lua.eval('repairs[1].district'), 3)
        self.assertIsNone(lua.eval('jobs[101]'))  # The damaged Quarter must recover first.
        lua.execute('ImprovementBuilder.CanHaveImprovement=function() return false end; jobs, buildings, repairs=plan()')
        self.assertEqual(lua.eval('#repairs'), 0)

    def test_shared_model_resolves_unique_host_and_building(self):
        lua = LuaRuntime()
        lua.execute(FIXTURE)
        lua.execute("""
            local function rows(values)
                return function()
                    local index = 0
                    return function() index = index + 1; return values[index] end
                end
            end
            GameInfo.Districts.DISTRICT_CSC_TAILORS_QUARTER = {Index=9,DistrictType='DISTRICT_CSC_TAILORS_QUARTER'}
            GameInfo.Districts.DISTRICT_HARBOR = {Index=4,DistrictType='DISTRICT_HARBOR'}
            GameInfo.Districts.DISTRICT_DOCKYARD = {Index=5,DistrictType='DISTRICT_DOCKYARD'}
            GameInfo.Buildings = {
                BUILDING_WORKSHOP={Index=19,PrereqDistrict='DISTRICT_CSC_TAILORS_QUARTER'},
                BUILDING_LIGHTHOUSE={Index=20,PrereqDistrict='DISTRICT_HARBOR'},
                BUILDING_UNIQUE_LIGHTHOUSE={Index=21,PrereqDistrict='DISTRICT_DOCKYARD'},
            }
            GameInfo.BuildingReplaces=rows({
                {ReplacesBuildingType='BUILDING_LIGHTHOUSE',CivUniqueBuildingType='BUILDING_UNIQUE_LIGHTHOUSE'},
            })
            GameInfo.DistrictReplaces=rows({
                {ReplacesDistrictType='DISTRICT_HARBOR',CivUniqueDistrictType='DISTRICT_DOCKYARD'},
            })
            GameInfo.CSC_QuarterFlowBuildings=rows({
                {QuarterKey='TAILORS',Stage=2,BuildingType='BUILDING_WORKSHOP'},
            })
            GameInfo.CSC_QuarterCustomerBuildings=rows({
                {QuarterKey='TAILORS',ProducerStage=2,BuildingType='BUILDING_LIGHTHOUSE'},
            })
        """)
        lua.execute((SOURCE / 'CSC_AI_QuarterPlacement.lua').read_text(encoding='utf-8'))
        profile = lua.eval('CSC_AI_QuarterPlacement.StageTwoProfiles()[2]')
        self.assertEqual(profile.producers[1].Index, 19)
        self.assertEqual(profile.customers[4][20].Index, 20)
        self.assertEqual(profile.customers[5][20].Index, 20)
        self.assertEqual(profile.customers[5][21].Index, 21)

    def test_real_publisher_protects_the_city_that_can_cover_the_supplier(self):
        lua = LuaRuntime()
        lua.execute(FIXTURE)
        messages = []
        lua.globals().print = messages.append

        def include(name):
            if name != 'CSC_AdjacencyCore':
                lua.execute(gameplay_source(name))

        lua.globals().include = include
        include('CSC_AI_BakersGameplay')
        self.assertIsNone(lua.eval('packet'))
        # The gameplay script can load before the separate UI context.
        lua.execute('GameConfiguration = {IsAnyMultiplayer=function() return false end, '
                    'IsHotseat=function() return true end}')
        ui = SOURCE.parent / 'Adjacencies/CSC_AdjacencyUI.lua'
        lua.execute(ui.read_text(encoding='utf-8'))
        lua.execute('boundary()')
        self.assertIsNone(lua.eval('packet'))
        lua.execute('GameConfiguration.IsHotseat=function() return false end; boundary()')
        self.assertEqual(lua.eval('table.concat(packet[1], ",")'), '3,42,1,101,-24576')
        self.assertEqual(lua.eval('#builders'), 0)
        lua.execute('boundary()')
        self.assertEqual(lua.eval('version'), 1)
        lua.execute("""
            CE_AIBuilderProtectionStatus=function() return '{"ready":1,"faults":0}' end
            CE_AIBuilderProtectionAllow=function(...) builders[#builders+1]={...}; return 1 end
            CE_AISupplierWonderProtectionStatus=function() return '{"ready":1,"faults":0}' end
            CE_AISupplierWonderProtectionStage=function()
                assert(#builders>0); wonderStages=wonderStages+1; return 1
            end
            turn=2; boundary()
        """)
        self.assertEqual(lua.eval('#builders'), 1)
        self.assertEqual(lua.eval('table.concat(builders[1], ",")'), '3,42,101,5')
        self.assertEqual(lua.eval('wonderStages'), 1)
        lua.execute('turn=3; pillaged=true; boundary()')
        self.assertEqual(lua.eval('table.concat(packet[1], ",")'), '3,42,1,101,-12288')
        self.assertEqual(lua.eval('#builders'), 2)
        self.assertEqual(lua.eval('table.concat(builders[2], ",")'), '3,42,101,6')
        lua.execute("""
            CE_AISupplierWonderProtectionStatus=function() return '{"ready":1,"faults":1}' end
            turn=4; improvement=-1; boundary()
        """)
        self.assertEqual(lua.eval('table.concat(packet[1], ",")'), '3,42,1,101,-12288')
        self.assertEqual(lua.eval('wonderStages'), 0)
        lua.execute("""
            CSC_AI_QuarterSiteForecasts=function(player, profile, chains, readSuppliers, excluded, ui)
                assert(player==Players[3] and profile.key=='BAKERS' and #chains==1)
                assert(readSuppliers==CSC_AI_QuarterPlacement.ReadSuppliers and excluded[101])
                assert(ui==ExposedMembers.CSC_Adjacency)
                return {{player=3,city=42,district=3,plot=100,delta=12288},
                    {player=3,city=42,district=3,plot=102,delta=-65536,weak=true}},
                    {legal=2,noBase=1,coversMaterial=0,noHost=0,bothPending=0,deferCities=0,offered=1,strong=1}
            end
            CE_AIDistrictScoresStatus=function()
                return '{"ready":1,"faults":0,"version":'..version..
                    ',"changed":1,"samples":[[3,42,1,101,12288,0]]}'
            end
            turn=5; boundary()
        """)
        self.assertEqual(lua.eval('table.concat(packet[1], ",")'), '3,42,1,101,-12288')
        self.assertEqual(lua.eval('table.concat(packet[2], ",")'), '3,42,3,100,12288')
        self.assertEqual(lua.eval('table.concat(packet[3], ",")'), '3,42,3,102,-65536')
        self.assertIn('CSC_AI_BAKERS_DISTRICT_SAMPLES turn=5 previousVersion=4 samples=[[3,42,1,101,12288,0]]',
                      messages)
        self.assertIn('CSC_AI_QUARTER_PLAN turn=5 player=3 key=BAKERS legal=2 noBase=1 coversMaterial=0 noHost=0 '
                      'bothPending=0 deferCities=0 offers=1 strong=1 lowAdjacency=0', messages)
        lua.execute("""
            CE_AIDistrictScoresStatus=function()
                local rows = {}
                for i = 1, 33 do rows[i] = '[3,42,1,'..(100+i)..',12288,0]' end
                return '{"ready":1,"faults":0,"version":'..version..
                    ',"changed":33,"samples":['..table.concat(rows, ',')..']}'
            end
            turn=6; boundary()
        """)
        chunks = [line for line in messages if 'CSC_AI_BAKERS_DISTRICT_SAMPLES turn=6 ' in line]
        self.assertEqual([line.count('[3,42,1,') for line in chunks], [16, 16, 1])
        self.assertTrue(all(len(line) < 1500 and line.endswith(']]') for line in chunks))
        lua.execute("CSC_AI_QuarterSiteForecasts=function() error('fixture') end; turn=7; boundary()")
        self.assertEqual(lua.eval('#packet'), 1)
        self.assertEqual(lua.eval('table.concat(packet[1], ",")'), '3,42,1,101,-12288')
        lua.execute("""
            GameInfo.Civics={CIVIC_FEUDALISM={Index=7}}
            Players[3].GetCulture=function() return {HasCivic=function(_, i) return i==7 end} end
            city.GetProperty=function() return 0 end
            city.GetBuildings=function()
                return {HasBuilding=function(_, i) return i==9 end, IsPillaged=function() return false end,
                    GetBuildingLocation=function() return 100 end}
            end
            local customer={GetIndex=function() return 99 end, GetOwner=function() return 3 end,
                GetX=function() return 9 end, GetY=function() return 10 end,
                GetDistrictType=function() return 0 end, GetResourceType=function() return -1 end}
            Map.GetAdjacentPlots=function() return {pasture,customer} end
            local getCity=Cities.GetPlotPurchaseCity
            hasGranary = true
            Cities.GetPlotPurchaseCity=function(plot)
                if plot~=customer then return getCity(plot) end
                return {GetOwner=function() return 3 end, GetID=function() return 77 end, GetBuildings=function()
                    return {HasBuilding=function(_, i) return i==8 and hasGranary end,
                        IsPillaged=function() return granaryPillaged == true end,
                        GetBuildingLocation=function() return 99 end}
                end}
            end
            CE_AIBuilderProtectionBid=function(...) builders[#builders+1]={...}; return 1 end
            CE_AIBuilderProtectionStatus=function()
                return '{"ready":1,"faults":0,"maxBidQ8":'..bidLimit..'}'
            end
            bidLimit=8192; turn=8; boundary()
        """)
        self.assertEqual(lua.eval('table.concat(builders[1], ",")'), '3,42,101,5,8192')
        lua.execute('bidLimit=16384; turn=9; boundary()')
        self.assertEqual(lua.eval('table.concat(builders[1], ",")'), '3,42,101,5,14336')
        lua.execute('improvement=5; pillaged=false; turn=10; boundary()')
        self.assertEqual(lua.eval('table.concat(builders[1], ",")'), '3,42,101,5')
        lua.execute("""
            local begin = CE_AIDistrictScoresBegin
            CE_AIDistrictScoresBegin = function(...)
                nominations = {}
                return begin(...)
            end
            CE_AIBuildingNominationBid = function(...)
                nominations[#nominations+1] = {...}
                return 1
            end
            CE_AIBuildingNominationStatus = function()
                return '{"ready":1,"faults":0,"maxBidQ8":'..nominationLimit..'}'
            end
            nominationLimit = 32768
            city.GetID = function() return 42 end
            city.GetBuildings = function()
                return {HasBuilding=function(_, i) return i==9 and hasMill end,
                    IsPillaged=function() return millPillaged == true end,
                    GetBuildingLocation=function() return 100 end}
            end
            Map.GetPlot().IsRiver = function() return river end
            CityManager = {GetCity=function(player, id)
                assert(player==3 and id==42)
                return {GetBuildQueue=function()
                    return {CanProduce=function(_, hash, visible, immediate)
                        assert(visible==false and immediate==true)
                        return (hash==109 and river) or (hash==110 and machinery)
                    end}
                end}
            end}
            machinery, river, hasMill = true, false, false
            turn=11; boundary()
        """)
        self.assertEqual(lua.eval('#nominations'), 1)
        self.assertEqual(lua.eval('table.concat(nominations[1], ",")'), '3,42,10,32768')
        lua.execute('nominationLimit=131072; river=true; turn=12; boundary()')
        self.assertEqual(lua.eval('#nominations'), 1)
        self.assertEqual(lua.eval('table.concat(nominations[1], ",")'), '3,42,10,114688')
        lua.execute('machinery=false; turn=13; boundary()')
        self.assertEqual(lua.eval('#nominations'), 1)
        self.assertEqual(lua.eval('table.concat(nominations[1], ",")'), '3,42,9,114688')
        lua.execute('hasMill=true; turn=14; boundary()')
        self.assertEqual(lua.eval('#nominations'), 0)
        lua.execute('hasMill=false; pillaged=true; turn=15; boundary()')
        self.assertEqual(lua.eval('#nominations'), 0)
        lua.execute("""
            Players[3].GetCulture = function() return {HasCivic=function() return false end} end
            hasMill, hasGranary = true, false
            CSC_AI_EconomyAdapters={
                Snapshot=function(player,placement,ui)
                    return {ui=ui, Supply=function(plot,profile)return placement.ReadSuppliers(player,plot,profile)end,
                        QuoteCount=function()return 0 end}
                end,
                QuarterBids=function(_,_,_,entries)
                    return entries,{evaluated=0,final=0,unknown=0,streams=0,omissions=0}
                end,
                SupplyValue=function() end,
                StageTwoCustomerValue=function(_,chain,buyer,plot,building)
                    assert(chain.profile.key=='BAKERS' and buyer:GetID()==77 and plot==99)
                    if building.Index==11 then return 9000 end
                end,
                LaterStageInvestments=function() end,
                ServiceResearch=function() end,
            }
            CityManager = {GetCity=function(player, id)
                assert(player==3 and id==77)
                return {GetBuildQueue=function()
                    return {CanProduce=function(_, hash, visible, immediate)
                        assert(visible==false and immediate==true)
                        return hash==111
                    end}
                end}
            end}
            turn=16; boundary()
        """)
        self.assertEqual(lua.eval('#nominations'), 1)
        self.assertEqual(lua.eval('table.concat(nominations[1], ",")'), '3,77,11,9000')
        lua.execute("""
            local getCities = Players[3].GetCities
            local getPlot = Map.GetPlot
            local secondQuarter = setmetatable({
                GetX=function() return 11 end,
                GetIndex=function() return 102 end,
            }, {__index=getPlot()})
            local secondCity = setmetatable({
                GetID=function() return 43 end,
                GetDistricts=function()
                    return {GetNumDistricts=function() return 1 end,
                            GetDistrictByIndex=function() return secondQuarter end}
                end,
                GetBuildings=function()
                    local buildings = city:GetBuildings()
                    buildings.GetBuildingLocation=function() return 102 end
                    return buildings
                end,
            }, {__index=city})
            Map.GetPlot=function(x, y)
                if x==11 then return secondQuarter end
                return getPlot(x,y)
            end
            Players[3].GetCities=function()
                return {Members=function() return ipairs({city,secondCity}) end}
            end
            turn=17; boundary()
            Map.GetPlot = getPlot
            Players[3].GetCities = getCities
        """)
        self.assertEqual(lua.eval('#nominations'), 1)
        self.assertEqual(lua.eval('table.concat(nominations[1], ",")'), '3,77,11,16384')
        lua.execute("""
            CE_AIBuildingNominationQueueBid=function(...)
                nominations[#nominations+1]={...}
                return 1
            end
            CE_AIBuildingNominationStatus=function()
                return '{"ready":1,"faults":0,"maxBidQ8":131072,"queueReady":'..queueReady..'}'
            end
            queueReady=1;turn=18;boundary()
        """)
        self.assertEqual(lua.eval('#nominations'), 1)
        self.assertEqual(lua.eval('table.concat(nominations[1], ",")'), '3,77,11,9000,9000')
        lua.execute('queueReady=0;turn=19;boundary()')
        self.assertEqual(lua.eval('table.concat(nominations[1], ",")'), '3,77,11,9000')
        lua.execute('hasGranary=true; granaryPillaged=true; turn=20; boundary()')
        self.assertEqual(lua.eval('#nominations'), 0)
        lua.execute('hasGranary=false; millPillaged=true; turn=21; boundary()')
        self.assertEqual(lua.eval('#nominations'), 0)
        lua.execute('turn=22; Players[3].IsHuman=function() return true end; boundary()')
        self.assertIsNone(lua.eval('packet'))


if __name__ == '__main__':
    unittest.main()
