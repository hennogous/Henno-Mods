"""Use the same compact-floor code as the isolated diagnostic pin."""
from pathlib import Path
from unittest import TestCase

from lupa.lua51 import LuaRuntime

from lite_compact_floor import solver, variant
from rhai5_delivery import LUA


class CompactFloor(TestCase):
    def test_producer_experiment_preserves_signed_and_frontier_offers(self):
        from lite_compact_floor import producer_floor_trial
        from rhai5_delivery import SQL
        import sqlite3
        root=Path(__file__).resolve().parents[4]/'Civ Supply Chains'
        payload={SQL:b'',LUA:(root/LUA).read_bytes()}
        trial=producer_floor_trial(payload,2,7,True)
        self.assertEqual(trial[SQL],producer_floor_trial(payload,2,7,False)[SQL])
        code=trial[LUA].decode()
        vm=LuaRuntime()
        vm.compile(code)
        vm.execute("""
            local workshop,pairPolicy,GameInfo=0,{},{}
            local bound={}
            function GameInfo.CSC_AI_LightInvestments()
                local list={{Stage=2,Role='producer',DistrictType='Q',BuildingType='M'},
                            {Stage=2,Role='producer',DistrictType='Q',BuildingType='A'},
                            {Stage=3,Role='producer',DistrictType='Q',BuildingType='B'}}
                local i=0
                return function() i=i+1;return list[i] end
            end
            local city={GetID=function()return 7 end,
                AttachModifierByID=function(self,id)bound[#bound+1]=id end,
                GetProperty=function(self,id)return self[id] end,
                SetProperty=function(self,id,v)self[id]=v end}
            local center={GetProperty=city.GetProperty,SetProperty=city.SetProperty}
            local function print()end
        """ + code[code.index('function pairPolicy.update('):code.index("    local key='CSC_AI_VOC_'..profile.district.DistrictType",
                                                                      code.index('function pairPolicy.update('))] + """
            return cue
            end
            local function test(q,p)return pairPolicy.update(city,center,p or 2,{district={DistrictType='Q'}},q)end
            local noBase={floor=true,noBase=true}
            assert(test(noBase,1) and test({floor=true}) and #bound==0)
            assert(test({floor=true,target=42,rules={'P'}}))
            assert(not test(noBase) and not test(noBase))
            assert(#bound==2 and bound[1]=='CSC_TEST_ABSENT_A' and center.CSC_TEST_ABSENT_Q==1)
            test(nil)
            assert(center.CSC_TEST_ABSENT_Q==0)
        """)
        with sqlite3.connect(':memory:') as db:
            db.executescript("""
                CREATE TABLE CSC_AI_LiteProfile(Workshop);
                INSERT INTO CSC_AI_LiteProfile VALUES(0);
                CREATE TABLE CSC_AI_LightInvestments(DistrictType,BuildingType,Stage,Role);
                INSERT INTO CSC_AI_LightInvestments VALUES ('Q','P',2,'producer'),('Q','B',2,'customer'),
                    ('Q','M',2,'producer'),('Q','T',3,'producer');
                CREATE TABLE Requirements(RequirementId PRIMARY KEY,RequirementType,Inverse);
                CREATE TABLE RequirementArguments(RequirementId,Name,Value);
                CREATE TABLE RequirementSets(RequirementSetId,RequirementSetType);
                CREATE TABLE RequirementSetRequirements(RequirementSetId,RequirementId);
                CREATE TABLE Modifiers(ModifierId,ModifierType,OwnerRequirementSetId);
                CREATE TABLE ModifierArguments(ModifierId,Name,Value);
            """+trial[SQL].decode())
            self.assertEqual(db.execute("SELECT COUNT(*) FROM Modifiers").fetchone()[0],2)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM Requirements WHERE Inverse=1").fetchone()[0],4)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM RequirementSetRequirements").fetchone()[0],8)

    def test_map_price_distinguishes_barren_sites_from_rejected_layouts(self):
        from lite_compact_floor import price_trial
        from rhai5_delivery import SQL
        root=Path(__file__).resolve().parents[4]/'Civ Supply Chains'
        data=price_trial({key:(root/key).read_bytes() for key in (SQL,LUA)},None,None,12)
        code=data[LUA].decode()
        vm=LuaRuntime()
        vm.compile(code)
        vm.execute("""
            local workshop,pairPolicy=0,{}
            local city={GetID=function()return 99 end}
            local profile={district={DistrictType='Q',Coast=0}}
            local seen={}
            local function print(key)seen[key]=true end
            local function floorTerrains()return nil end
            local function memoizedCue(s)return {floor=s.absent},s.eligible or 0 end
        """ + code[code.index('function pairPolicy.choose('):code.index('local allTerrains={}')] + """
            local s={{},frontierAll={},frontierWeak={}}
            local function choose()seen={};return pairPolicy.choose(s,city,3,profile,3,{})end
            assert(choose().trialPrice and seen.CSC_TRIAL_NO_LAYOUT and not seen.CSC_LITE_NO_BASE)
            s.absent=true
            assert(choose().trialPrice and seen.CSC_LITE_NO_BASE and not seen.CSC_TRIAL_NO_LAYOUT)
            s.frontierAll={{geometry={known=true}}};assert(not choose().trialPrice)
            s.frontierWeak=s.frontierAll;s.frontierAll[1].geometry.known=false
            assert(not choose().trialPrice)
            s.frontierAll[1].geometry.known=true;s.futureBase=true;assert(not choose().trialPrice)
            s.futureBase=false;s.absent=false;s.eligible=1;assert(not choose().floor)
            s.eligible=0;workshop=1;assert(not choose().floor)
        """)

    def test_strong_trial_is_local_and_keeps_good_layouts_eligible(self):
        import sqlite3
        from lite_compact_floor import price_trial
        from rhai5_delivery import SQL
        root=Path(__file__).resolve().parents[4]/'Civ Supply Chains'
        data=price_trial({key:(root/key).read_bytes() for key in (SQL,LUA)},4,17,12)
        sql=data[SQL].decode()
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE CSC_AI_LiteProfile(Workshop);
            INSERT INTO CSC_AI_LiteProfile VALUES(0);
            CREATE TABLE CSC_VocabKinds(Kind,Argument);
            INSERT INTO CSC_VocabKinds VALUES('TERRAIN','TerrainType'),('FEATURE','FeatureType');
            CREATE TABLE CSC_QuarterMaterialAdjacencyConfig(QuarterKey,SourceTag,SourceFilter,AdjacencyType);
            INSERT INTO CSC_QuarterMaterialAdjacencyConfig VALUES('TEST','CLASS_CSC_TEST_BASE','','FROM_RINGS_TYPETAG_RESOURCE');
            CREATE TABLE Terrains(TerrainType);
            INSERT INTO Terrains VALUES('TERRAIN_A');
            CREATE TABLE Features(FeatureType);
            INSERT INTO Features VALUES('FEATURE_A');
            CREATE TABLE Improvements(ImprovementType);
        """)
        start=sql.index('CREATE TEMP TABLE CSC_VocabRules')
        query=sql[start:sql.index('INSERT INTO Requirements',start)]
        db.executescript(query)
        self.assertEqual(db.execute("SELECT Rule,Amount FROM CSC_VocabRules WHERE Rule LIKE '%__Z_%'").fetchall(),
                         [('CSC_AI_VOC_DISTRICT_CSC_TEST_QUARTER__Z_TERRAIN_A',-12)])
        db.executescript('DROP TABLE CSC_VocabRules;UPDATE CSC_AI_LiteProfile SET Workshop=1;'+query)
        self.assertFalse(db.execute("SELECT * FROM CSC_VocabRules WHERE Amount=-12").fetchall())
        code=data[LUA].decode()
        vm=LuaRuntime()
        vm.compile(code)
        vm.execute("""
            local workshop,pairPolicy=0,{}
            local city={GetID=function()return 17 end}
            local profile={district={DistrictType='Q',Coast=0}}
            local function print()end
            local function floorTerrains()return nil end
            local function memoizedCue(s)return {floor=s.absent},s.eligible or 0 end
        """ + code[code.index('function pairPolicy.choose('):code.index('local allTerrains={}')] + """
            local s={{},frontierAll={},frontierWeak={}}
            local function choose(p)return pairPolicy.choose(s,city,p,profile,3,{})end
            assert(choose(4).trialPrice and not choose(3).floor)
            s.eligible=1;assert(not choose(4).floor)
            s.eligible=0;s.absent=true;assert(choose(4).trialPrice and not choose(3).trialPrice)
            s.futureBase=true;assert(not choose(4).trialPrice)
            s.futureBase=false;s.incomplete=true;assert(not choose(4).floor)
        """)

    def test_partial_fog_never_removes_signed_counterweights(self):
        from lite_terrain_coverage import solver as survey
        check,vm=survey(['TERRAIN_A','TERRAIN_B','TERRAIN_C'],partial=True)
        grid=[dict(terrain='TERRAIN_A',distance=3,neighbors=[],water=False),
              dict(terrain='TERRAIN_B',distance=3,neighbors=[],water=False),
              dict(terrain='TERRAIN_C',distance=4,neighbors=[1],water=False,hidden=True)]
        # Include the rival on the frontier. Without that rival this mock
        # selects the separate strong no-Base price on an empty city.
        rings=vm.table_from([{'TERRAIN_A':5,'TERRAIN_B':1},
                             {'TERRAIN_A':3,'TERRAIN_B':3}],recursive=True)
        size,_=check(rings,vm.table_from(grid,recursive=True))
        self.assertEqual(size,2)
        grid[2]['hidden']=False
        size,_=check(rings,vm.table_from(grid,recursive=True))
        self.assertEqual(size,3)

    def test_returning_supplier_retires_deduction_across_reloads(self):
        # Feed the publisher the results of a complete survey, then one
        # with Base and an ordinary supplied-site signal. Reload the Lua
        # state both before and after the ownership change, retaining city
        # attachments as Civ does. Native readback remains a replay check.
        root=Path(__file__).resolve().parents[4]/'Civ Supply Chains'
        source=variant({LUA:(root/LUA).read_bytes()})[LUA].decode()
        publisher=source[source.index('local allTerrains={}'):source.index('-- Native production preferences.')]
        vm=LuaRuntime()
        vm.execute("""
            workshop=0
            pairPolicy={}
            profile={district={DistrictType='Q'}}
            GameInfo={Terrains=function()
                local i=0
                return function()
                    i=i+1
                    if i<=2 then return {TerrainType=i==1 and 'A' or 'B'} end
                end
            end,Modifiers=function()
                local keys={'N_A','N_B','P_A','X_A','X_B'}
                local i=0
                return function()
                    i=i+1
                    if keys[i] then return {ModifierId='CSC_AI_VOC_Q__'..keys[i]} end
                end
            end}
            attached={}
            function create(id)
                local props={}
                local city={GetIndex=function()return id end,
                    GetProperty=function(_,k)return props[k]end,
                    SetProperty=function(_,k,v)props[k]=v end,
                    AttachModifierByID=function(_,k)
                        assert(not attached[id..k])
                        attached[id..k]=true
                    end}
                function city:price()
                    local total=0
                    for rule,price in pairs({N_A=-24,N_B=-12,P_A=24,X_A=-16,X_B=-8}) do
                        if self:GetProperty('CSC_AI_VOC_Q__'..rule)==1 then total=total+price end
                    end
                    return total
                end
                function city:offer(cue)
                    pairPolicy.update(self,self,1,profile,cue,20,'owner')
                end
                return city
            end
            changed,control=create(1),create(2)
            absent={floor=true,noBase=true,reduced=true,terrains={A=true}}
            supplied={floor=false,rules={'P_A'}}
        """)
        vm.execute(publisher)
        vm.execute('changed:offer(absent);control:offer(supplied);assert(changed:price()==-24)')
        vm.execute(publisher)
        vm.execute('changed:offer(supplied);assert(changed:price()==24 and changed:price()==control:price())')
        vm.execute(publisher)
        vm.execute("""
            changed:offer(supplied)
            assert(changed:price()==control:price() and changed:price()==24)
            changed:offer(absent)
            assert(changed:price()==-24)
            changed:offer(nil)
            assert(changed:price()==0)
        """)

    def test_rounding_and_stable_ties(self):
        choose=solver()
        self.assertEqual(choose([{'A':4,'B':2}]),{'A'})
        self.assertEqual(choose([{'A':3,'B':2}]),{'A','B'})
        self.assertEqual(choose([{'B':2,'A':2,'C':2}]),{'A','B'})
        self.assertEqual(choose([{'A':4,'B':2},{'C':4,'B':2}]),{'A','C'})
        self.assertFalse(choose([{}]))

    def test_expanded_gate_preserves_eligible_and_future_supply(self):
        root=Path(__file__).resolve().parents[4]/'Civ Supply Chains'
        source=variant({LUA:(root/LUA).read_bytes()},rejected=True)[LUA].decode()
        vm=LuaRuntime()
        vm.compile(source)
        vm.execute("""
            local workshop,pairPolicy=0,{}
            local city={GetID=function()return 1 end,GetName=function()return 'Trial' end}
            local profile={district={DistrictType='Q',Coast=0}}
            local function print()end
            local function floorTerrains()return nil end
            local function memoizedCue(s)return {floor=false,target=s.target,rules={}},s.eligible or 0 end
        """ + source[source.index('function pairPolicy.choose('):source.index('local allTerrains={}')] + """
            local s={{},frontierAll={},frontierWeak={}}
            local function choose()return pairPolicy.choose(s,city,1,profile,3,{})end
            assert(choose().noBase)
            s.eligible=1;assert(not choose().floor)
            s.target=91;assert(choose().target==91 and not choose().floor)
            s.eligible=0;s.target=nil;s.futureBase=true;assert(not choose().floor)
            s.futureBase=false;s.incomplete=true;assert(not choose().floor)
            s.incomplete=false;s.frontierAll={{geometry={known=true}}};assert(not choose().floor)
            s.frontierWeak=s.frontierAll;assert(choose().noBase)
            s.frontierAll[1].geometry.known=false;assert(not choose().floor)
            s.frontierAll={};s.frontierWeak={};workshop=1;assert(not choose().floor)
        """)

    def test_publisher_updates_observed_terrain_without_leaking_into_real_offers(self):
        root=Path(__file__).resolve().parents[4]/'Civ Supply Chains'
        source=variant({LUA:(root/LUA).read_bytes()})[LUA].decode()
        LuaRuntime().execute("""
            local workshop,pairPolicy=0,{}
            local types={{TerrainType='A'},{TerrainType='B'}}
            local GameInfo={Terrains=setmetatable(types,{__call=function()
                local i=0
                return function() i=i+1 return types[i] end
            end})}
            local function zero()return 0 end
            local city={GetX=zero,GetY=zero,GetID=zero}
            local profile={district={DistrictType='Q',Coast=0}}
            local switch,reads,hidden=false,0,false
            local PlayersVisibility={[1]={IsRevealed=function(_,i)return not (hidden and i==1) end}}
            local function plot(i)
                return {GetX=function()return i end,GetY=zero,
                    IsWater=function()return i~=1 end,
                    GetTerrainType=function()
                        assert(not (hidden and i==1))
                        if i==1 then return 1 end
                        return ((i<=5)~=switch) and 1 or 2
                    end}
            end
            local Map={GetPlotXYWithRangeCheck=function(_,_,dx,dy,r)
                local i=(dy+4)*9+dx+5
                if r==4 and i<=7 then return plot(i) end
                if r==3 and dx==1 and dy==0 then return plot(1) end
            end,GetPlotDistance=function()return 1 end,
            GetAdjacentPlot=function(x,y,d)reads=reads+1 return plot(d+2) end}
            local function print()end
            local function memoizedCue()return {floor=true},0 end
        """ + source[source.index('local function floorTerrains('):source.index('local activeByPlot,')] + """
            local sites={{},frontierAll={},frontierWeak={}}
            local function run()
                return table.concat(effectiveRules(pairPolicy.choose(sites,city,1,profile,3,{})),',')
            end
            assert(run()=='N_A' and reads==6)
            assert(run()=='N_A' and reads==6)
            switch=true
            assert(run()=='N_B' and reads==12)
            sites.futureBase=true
            assert(run()=='F_A,F_B' and reads==12)
            sites.futureBase=false
            hidden=true
            assert(run()=='X_A,X_B' and reads==12)
            workshop=1
            assert(run()=='F_A,F_B' and reads==12)
        """)
