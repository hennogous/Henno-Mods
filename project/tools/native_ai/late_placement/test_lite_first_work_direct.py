import sqlite3
import unittest
from contextlib import closing

from lupa.lua51 import LuaRuntime
from lite_first_work_direct import HERE, read


class FirstWorkDirect(unittest.TestCase):
    def test_one_raw_unit_on_an_independent_channel_per_contact_count(self):
        with closing(sqlite3.connect(':memory:')) as db:
            db.executescript("""
                CREATE TABLE Types(Type PRIMARY KEY, Kind);
                CREATE TABLE Yields(YieldType PRIMARY KEY, Name, IconString, OccupiedCityChange, DefaultValue);
                INSERT INTO Yields VALUES ('YIELD_CSC_AI_PLACEMENT','PRIVATE','',0,1);
                CREATE TABLE AiFavoredItems(ListType,Item,Favored,Value);
                INSERT INTO AiFavoredItems VALUES ('DefaultYieldBias','YIELD_CSC_AI_PLACEMENT',0,25);
                CREATE TABLE CSC_AI_LiteProfile(Workshop);
                INSERT INTO CSC_AI_LiteProfile VALUES (1);
                CREATE TABLE CSC_AI_LightInvestments(DistrictType,Stage,Role);
                INSERT INTO CSC_AI_LightInvestments VALUES
                    ('Q',2,'producer'),('Q',2,'producer'),('HUB',2,'customer'),('Q2',3,'producer');
                CREATE TABLE Requirements(RequirementId PRIMARY KEY, RequirementType);
                CREATE TABLE RequirementArguments(RequirementId, Name, Value);
                CREATE TABLE RequirementSets(RequirementSetId PRIMARY KEY, RequirementSetType);
                CREATE TABLE RequirementSetRequirements(RequirementSetId,RequirementId);
                CREATE TABLE Modifiers(ModifierId PRIMARY KEY,ModifierType,SubjectRequirementSetId);
                CREATE TABLE ModifierArguments(ModifierId,Name,Value);
            """)
            db.executescript(read(HERE/'lite_first_work_direct.sql'))
            self.assertEqual(db.execute("""SELECT DefaultValue,Value FROM Yields
                JOIN AiFavoredItems ON YieldType=Item WHERE Item='YIELD_CSC_TEST_WORKSITE'""").fetchall(),
                [(1024,25)])
            for n in range(1,7):
                args = dict(db.execute('SELECT Name,Value FROM ModifierArguments WHERE ModifierId=?',
                                       ('CSC_TEST_WORKSITE_Q_'+str(n),)))
                self.assertEqual((args['DistrictType'],args['Amount'],args['TilesRequired']),('Q',1,n))
            self.assertEqual(db.execute('SELECT COUNT(*) FROM Modifiers').fetchone()[0],6)

    def test_retire_when_contacts_change_and_when_site_loses_eligibility(self):
        for enabled in ('false','true'):
            LuaRuntime().execute("""
                local enabled=""" + enabled + """
                local count,attached=1,0
                local function print()end
                local function one()return 1 end
                local plot={GetX=one,GetY=one,GetDistrictType=one}
                local GameInfo={Districts={[8]={DistrictType='Q'}}}
                local Game={GetCurrentGameTurn=one}
                local PlayersVisibility={{IsRevealed=function()return true end}}
                local Map={GetPlotByIndex=function()return plot end,
                    GetAdjacentPlot=function(x,y,d) if d<count then return plot end end}
                local site={district=8,plot=12,id=24}
                local function set(t,k,v)t[k]=v end
                local function get(t,k)return t[k]end
                local center={SetProperty=set,GetProperty=get}
                local city={GetOwner=one,GetID=one,SetProperty=set,GetProperty=get,
                    AttachModifierByID=function()attached=attached+1 end}
            """ + read(HERE/'lite_first_work_direct.lua') + """
                local value=enabled and 1 or 0
                displayWorksite(city,center,site)
                displayWorksite(city,center,site)
                assert(center.CSC_TEST_WORKSITE_Q_1==value and attached==1)
                count=3
                displayWorksite(city,center,site)
                assert(center.CSC_TEST_WORKSITE_Q_1==0 and center.CSC_TEST_WORKSITE_Q_3==value)
                displayWorksite(city,center,nil)
                assert(center.CSC_TEST_WORKSITE_Q_3==0 and center.CSC_TEST_WORKSITE_RULE==nil)
                count=1
                displayWorksite(city,center,site)
                assert(center.CSC_TEST_WORKSITE_Q_1==value and attached==2)
            """)
