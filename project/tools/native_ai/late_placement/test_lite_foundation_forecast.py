import sqlite3
import unittest

from lupa.lua51 import LuaRuntime

from lite_foundation_forecast import HERE, LABELS, matched, read


class FoundationForecast(unittest.TestCase):
    def test_comparison_keeps_replacements_separate(self):
        offer=dict(turn=22,producer='MILL',rank=2)
        original=dict(player=1,city='A',kind='BAKERS',plot=1549,start=18,
                      offers=[offer],selected=None,first_production=None,finished=None,released=71)
        replacement=dict(original,plot=1600,start=72,offers=[],released=None,first_production=74)
        early=dict(original,first_production=42,finished=43,released=None)
        results={LABELS[0]:dict(foundations=[original,replacement]),
                 LABELS[1]:dict(foundations=[early])}
        comparison=matched(results)
        self.assertEqual(comparison['unmatched'],[1,0])
        self.assertEqual(comparison['pairs'][0]['first_production'],[None,42])
        self.assertTrue(comparison['pairs'][0]['same_first_offer'])
        early['offers']=[dict(offer,turn=27)]
        self.assertFalse(matched(results)['pairs'][0]['same_first_offer'])

    def test_requirements_use_only_workshop_first_producers(self):
        for workshop in (0,1):
            db=sqlite3.connect(':memory:')
            db.executescript("""
                CREATE TABLE CSC_AI_LiteProfile(Workshop);
                CREATE TABLE CSC_AI_LightInvestments(BuildingType,Stage,Role);
                INSERT INTO CSC_AI_LightInvestments VALUES
                    ('MILL',2,'producer'),('MILL',2,'producer'),('MILL',3,'producer'),
                    ('BAKERY',3,'producer'),('GRANARY',2,'customer');
                CREATE TABLE Requirements(RequirementId PRIMARY KEY, RequirementType);
                CREATE TABLE RequirementArguments(RequirementId, Name, Value);
                CREATE TABLE RequirementSets(RequirementSetId PRIMARY KEY, RequirementSetType);
                CREATE TABLE RequirementSetRequirements(RequirementSetId,RequirementId);
                CREATE TABLE Modifiers(ModifierId PRIMARY KEY,ModifierType,OwnerRequirementSetId);
                CREATE TABLE ModifierArguments(ModifierId,Name,Value);
            """)
            db.execute('INSERT INTO CSC_AI_LiteProfile VALUES (?)',(workshop,))
            db.executescript(read(HERE/'lite_foundation_forecast.sql'))
            rows=dict(db.execute('SELECT Name,Value FROM ModifierArguments'))
            self.assertEqual(rows,dict(BuildingType='MILL',YieldType='YIELD_CSC_AI_PLACEMENT',
                                       Amount='960') if workshop else {})
            self.assertEqual(db.execute('SELECT COUNT(*) FROM RequirementSetRequirements').fetchone()[0],
                             workshop*3)
            db.close()

    def test_real_foundation_gate_and_retirement(self):
        for enabled in ('false','true'):
            source=read(HERE/'lite_foundation_forecast.lua').replace('local enabled=false','local enabled='+enabled)
            LuaRuntime().execute("""
                local testEnabled="""+enabled+"""
                local workshop=1
                local function print()end
                local function noop()end
                local servicePolicy={review=noop,clear=noop,advanceChain=noop,isSinglePlayer=function()return true end}
                local q={GetIndex=function()return 22 end, IsRiver=function()return false end}
                local function coord()return 2 end
                local d={GetX=coord,GetY=coord,GetID=function()return 41 end,IsComplete=function()return false end,
                    IsPillaged=function()return false end,GetProperty=function(_,k)if k=='RH_DPL_OURS' then return 1 end end}
                local player={GetID=coord,GetTechs=function()return {HasTech=function()return false end}end}
                local Players={[2]=player}
                local function getDistrict()return d end
                local queue={CurrentlyBuilding=function()return 'OTHER' end}
                local function store(t)
                    local state={}
                    t.GetProperty=function(_,k)return state[k]end
                    t.SetProperty=function(_,k,v)state[k]=v end
                    return t
                end
                local attached=0
                local city=store({GetID=coord,GetOwner=coord,GetX=coord,GetY=coord,
                    GetDistricts=function()return {GetDistrict=getDistrict}end,
                    GetBuildings=function()return {HasBuilding=function()return false end}end,
                    GetBuildQueue=function()return queue end,
                    AttachModifierByID=function()attached=attached+1 end})
                local host={GetX=coord,GetY=coord,GetDistrictType=function()return 1 end}
                local buyer={GetID=coord,GetOwner=coord,GetBuildings=city.GetBuildings,
                    GetDistricts=function()return {GetDistrict=function()
                        return {GetX=coord,GetY=coord,IsComplete=function()return true end,IsPillaged=d.IsPillaged}
                    end}end}
                local center=store({})
                local Map={GetPlot=function(x,y)return q end}
                local Cities={GetPlotPurchaseCity=function()return buyer end}
                local CityManager={GetCity=function()return city end}
                local Game={GetCurrentGameTurn=coord}
                local cb
                local Events={CityProductionChanged={Add=function(f)cb=f end}}
                local ExposedMembers={CSC_Adjacency={CanProduceItem=noop}}
                local link={firstPair=true,seller={BuildingType='MILL',Index=3,PrereqTech='TECH'},
                    buyer={Index=4,Hash=4}}
                local profiles={[5]={district={DistrictType='QUARTER',Index=5,Hash=5}}}
                local byHost={[1]={[5]={link}}}
                local GameInfo={Technologies={TECH={Index=7}},Buildings={[6]={BuildingType='BUILDING_CSC_BAKERS_RIVER_ACCESS'}}}
                local replacements,prerequisites={},{}
                local legal,ready=true,false
                local function operating()return ready end
                local function canCityProduce(_,_,_,_,hash)return hash==5 or legal end
                local function better(c,old)return not old or c.rank>old.rank end
                local ring={baseWorking=1,hosts={host}}
                local function inspectRing()return ring end
            """+source+"""
                local function review()
                    local snapshot={}
                    servicePolicy.advanceChain(city,player,24,profiles[5],ring,d,snapshot)
                    servicePolicy.review(city,center,2,24,snapshot,{})
                    return center:GetProperty('CSC_TEST_FOUNDATION_SELLER')
                end
                local function active()return center:GetProperty('CSC_TEST_FOUNDATION_SELLER')end
                legal=false;assert(review()==nil)
                ready=true;prerequisites[3]={6};assert(review()==nil)
                prerequisites[3]=nil;assert(review()=='MILL')
                assert(center:GetProperty('CSC_TEST_FOUNDATION_MILL')==(testEnabled and 1 or 0))
                ready=false;legal=true;assert(review()=='MILL' and attached==1)
                servicePolicy.checkFoundation(city,center,2);assert(active())
                ring.baseWorking=0;servicePolicy.checkFoundation(city,center,2);assert(not active())
                ring.baseWorking=1;assert(review())
                d.GetID=function()return 42 end
                servicePolicy.checkFoundation(city,center,2);assert(not active())
                assert(review())
                queue.CurrentlyBuilding=function()return 'QUARTER' end
                Map.GetPlot=function()return center end
                cb(2,2);assert(not active() and not review())
                queue.CurrentlyBuilding=function()return 'OTHER' end
                queue.HasDistrictProductionProgress=function()return true end
                assert(not review())
                queue.HasDistrictProductionProgress=nil
                Map.GetPlot=function()return q end
                assert(review())
                servicePolicy.clear(city,center);assert(not active() and attached==1)
            """)
