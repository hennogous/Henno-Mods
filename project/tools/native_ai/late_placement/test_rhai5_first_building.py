"""Exercise the RHAI5 opening cue independently of a live game or CE."""
from pathlib import Path
from hashlib import sha256
import json
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from lupa.lua51 import LuaRuntime

from rhai5_saved_building_replay import compare, opening_policy, supply_history, unfinished_districts
from lightweight_guidance import ready_producer_sql
from rhai5_workshop_profile import compose, ORIGINAL


HERE = Path(__file__).parent


class FirstBuildingTest(unittest.TestCase):
    def test_trade_observer_follows_neighbor_buyer_without_a_city_offer(self):
        body=(HERE/'observe_building_competition.lua').read_text(encoding='utf8')
        LuaRuntime().execute("""
            local quarters={[10]=true}
            local tradeHosts={[12]=true}
            local q={GetX=function()return 1 end,GetY=function()return 2 end}
            local source={GetID=function()return 7 end,GetDistricts=function()
                return {GetDistrict=function(_,kind)if kind==10 then return q end end} end}
            local player={GetID=function()return 1 end,GetCities=function()return {
                Members=function()return ipairs({source}) end} end}
            local function plot(owner,kind,city)
                return {GetOwner=function()return owner end,GetDistrictType=function()return kind end,
                    buyer={GetOwner=function()return owner end,GetID=function()return city end}}
            end
            local ring={plot(1,12,8),plot(2,12,9),plot(1,13,10)}
            local Map={GetAdjacentPlot=function(x,y,d)return ring[d+1] end}
            local Cities={GetPlotPurchaseCity=function(p)return p.buyer end}
        """ + body[body.index('local function followTradeCities'):body.index('local function inspect()')] + """
            local tracked={}
            followTradeCities(player,tracked)
            assert(tracked[7] and tracked[8] and not tracked[9] and not tracked[10])
        """)

    def test_buyer_window_only_strengthens_selected_first_customers(self):
        # Exercise both slot orders and an inactive switch. Use synthetic
        # names so the trial depends entirely on the transaction catalogue.
        vm=LuaRuntime()
        vm.execute("""
            propertyPrefix='CSC_AI_READY_'
            investments={[4]={
                {role='customer',stage=2,building={BuildingType='UniqueBuyer'}},
                {role='customer',stage=3,building={BuildingType='LaterBuyer'}},
                {role='producer',stage=2,building={BuildingType='Producer'}}}}
            center={GetProperty=function(o,k)return o[k]end,GetIndex=function()return 23 end,
                    SetProperty=function(o,k,v)o[k]=v end}
            city={GetProperty=center.GetProperty,SetProperty=center.SetProperty,
                  AttachModifierByID=function(o,k)o[k]=(o[k] or 0)+1 end}
            servicePolicy={review=function(_,c,_,_,s)
                c.CSC_AI_READY_UniqueBuyer=s.visible and 1 or 0
                c.CSC_AI_READY_LaterBuyer=1
                c.CSC_AI_READY_Producer=1
            end}
            print=function()end
            function run(first,second,on)
                servicePolicy.review(city,center,1,85,{
                    readyProducer=first and {building=first},
                    secondaryBuilding=second,visible=on}, {})
                return center.CSC_AI_READY_UniqueBuyer,center.CSC_AI_READY_LaterBuyer,
                       center.CSC_AI_READY_Producer,city.CSC_AI_CLOSE_UniqueBuyer
            end
        """)
        vm.execute((HERE/'ai_lite_rhai5_buyer_window.lua').read_text(encoding='utf-8'))
        check=vm.eval('run')
        self.assertEqual(check('Producer','UniqueBuyer',True),(2,1,1,1))
        self.assertEqual(check('UniqueBuyer','LaterBuyer',True),(2,1,1,1))
        self.assertEqual(check('UniqueBuyer',None,False),(0,1,1,1))
        self.assertEqual(check(None,None,False),(0,1,1,1))

    def test_trade_grade_stays_with_the_direct_exchange(self):
        # Wrap the two-slot selector before the ordinary pair preparation.
        # The same building can move between roles without changing slots.
        vm=LuaRuntime()
        vm.execute("""
            propertyPrefix='CSC_AI_READY_'
            center={GetProperty=function(o,k)return o[k]end, GetIndex=function()return 9 end,
                    SetProperty=function(o,k,v)o[k]=v end}
            city={GetProperty=center.GetProperty,SetProperty=center.SetProperty,
                  AttachModifierByID=function(o,key)o[key]=(o[key] or 0)+1 end}
            servicePolicy={readyBuyer=function(_,_,s)
                if s.rank then s.readyProducer={building='Mill',merit=s.rank} end
                if s.directBuyer then s.secondaryBuilding='Buyer' end
            end}
            function servicePolicy.review(city,center,pid,turn,s)
                servicePolicy.readyBuyer(city,pid,s)
                center.CSC_AI_READY_Mill=center.CSC_AI_READY_Mill or 1
                center.CSC_AI_READY_Buyer=1
            end
            print=function()end
        """)
        vm.execute((HERE/'ai_lite_rhai5_close_trade.lua').read_text(encoding='utf-8'))
        vm.execute("""
            local before=servicePolicy.readyBuyer
            function servicePolicy.readyBuyer(city,pid,s)
                before(city,pid,s)
                s.readyProducer=s.readyProducer or {building='Mill',merit=-4}
                s.secondaryBuilding=s.secondaryBuilding or 'Buyer'
            end
            function run(rank,direct)
                servicePolicy.review(city,center,1,12,{rank=rank,directBuyer=direct},{})
                return center.CSC_AI_READY_Mill,center.CSC_AI_READY_Buyer
            end
        """)
        self.assertEqual(vm.eval('run(nil,false)'),(1,1))
        self.assertEqual(vm.eval('run(7,true)'),(2,2))
        self.assertEqual(vm.eval('run(8,false)'),(2,1))
        self.assertEqual(vm.eval('run(-2,false)'),(1,1))
        self.assertEqual(vm.eval('run(7,true)'),(2,2))
        self.assertEqual(vm.eval('city.CSC_AI_CLOSE_Mill'),1)
        self.assertEqual(vm.eval('city.CSC_AI_CLOSE_Buyer'),1)

    def test_trade_grade_reuses_existing_building_eligibility(self):
        with sqlite3.connect(':memory:') as db:
            db.executescript("""
                CREATE TABLE CSC_AI_LightInvestments(Role,Stage,BuildingType);
                CREATE TABLE Modifiers(ModifierId PRIMARY KEY,ModifierType,OwnerRequirementSetId);
                CREATE TABLE ModifierArguments(ModifierId,Name,Value,PRIMARY KEY(ModifierId,Name));
                CREATE TABLE Requirements(RequirementId PRIMARY KEY,RequirementType);
                CREATE TABLE RequirementArguments(RequirementId,Name,Value);
                CREATE TABLE RequirementSets(RequirementSetId PRIMARY KEY,RequirementSetType);
                CREATE TABLE RequirementSetRequirements(RequirementSetId,RequirementId);
                INSERT INTO CSC_AI_LightInvestments VALUES
                   ('producer',2,'Mill'),('producer',3,'Bakery'),('producer',4,'Cafe'),
                   ('customer',2,'Buyer'),('customer',2,'Buyer'),('customer',3,'Temple');
                INSERT INTO Modifiers(ModifierId)
                SELECT DISTINCT 'CSC_AI_READY_'||BuildingType FROM CSC_AI_LightInvestments;
            """)
            db.executescript((HERE/'ai_lite_rhai5_close_trade.sql').read_text(encoding='utf-8'))
            self.assertEqual(dict(db.execute("SELECT ModifierId,Value FROM ModifierArguments WHERE Name='Amount'")),
                             {'CSC_AI_CLOSE_'+s:'96' for s in ('Mill','Bakery','Buyer')})
            self.assertEqual(set(db.execute("""SELECT RequirementId FROM RequirementSetRequirements
                    WHERE RequirementSetId='CSC_AI_CLOSE_Mill'""")),
                    {('CSC_AI_CLOSE_Mill',),('CSC_AI_READY_Mill_MISSING',),('CSC_AI_READY_COMPUTER',)})
            self.assertEqual(dict(db.execute("""SELECT Name,Value FROM RequirementArguments
                    WHERE RequirementId='CSC_AI_CLOSE_Mill'""")),
                    dict(PropertyName='CSC_AI_READY_Mill',PropertyMinimum='2'))

    def test_last_live_base_can_use_a_competitive_unconnected_alternative(self):
        vm=LuaRuntime()
        vm.execute("""
            servicePolicy={}
            Game={GetCurrentGameTurn=function()return 90 end}
            Map={GetPlotByIndex=function(plot)assert(plot==80) return q end}
            Cities={GetPlotPurchaseCity=function()return sellerCity end}
            profiles={[2]={resources={[11]=true}}}
            investments={[2]={}}
            partners={[2]={[6]=true}}
            ordinaryYields={'GOLD'}
            ExposedMembers={CSC_Adjacency={GetDistrictAdjacency=true}}
            function ordinaryAdjacency(row)return {GOLD=row.gold} end
            q={GetX=function()return 1 end,GetY=function()return 3 end,
                IsComplete=function()return true end,IsPillaged=function()return false end}
            stock={HasBuilding=function()return true end,IsPillaged=function()return damage end,
                   GetBuildingLocation=function()return 80 end}
            sellerCity={GetOwner=function()return 1 end,GetDistricts=function()return {
                        GetDistrict=function()return q end} end,GetBuildings=function()return stock end}
            function inspectRing()return {base=base,baseWorking=1} end
            function operatingBuyers()return buyer and {[9]=true} or {} end
            function row(gold,clues)
                return {owned=true,gold=gold,geometry={known=true,clues=clues}}
            end
            target=row(4,{F=1,A=1,RIVER=1})
            target.site={plot={GetResourceType=function()return 11 end},suppliers={[80]=2},index=11}
            target.threatened=target.site
            escape=row(2,{RIVER=1})
            weak=row(0,{A=1})
            function test()
                return servicePolicy.liveGuard({GetID=function()return 12 end},1,
                    {Index=6,DistrictType='CUSTOMER'},{target,escape,weak},{})
            end
            base=1;buyer=true;print=function()end
        """)
        vm.execute((HERE/'ai_lite_rhai5_live_supplier.lua').read_text(encoding='utf-8'))
        vm.execute("""
            assert(test()=='F')
            escape.gold=1; assert(not test())
            escape.gold=2; escape.owned=false; assert(not test())
            escape.owned=true; weak.gold=2; weak.geometry.clues.F=1; assert(not test())
            weak.gold=0; weak.geometry.clues.F=2; assert(test()=='A')
            weak.geometry.known=false; assert(not test())
            weak.geometry.known=true; damage=true; assert(not test())
            damage=false; base=2; assert(not test())
            base=1; buyer=false; assert(not test())
        """)

    def test_one_district_window_respects_rh_and_stops_on_progress(self):
        anchor=(HERE/'ai_lite_rhai5_resume.lua').read_bytes()
        idle,sql=opening_policy(anchor,b'','windowIdle')
        active,other=opening_policy(anchor,b'','districtWindow')
        self.assertEqual(sql,other)
        self.assertIn(b"'PSEUDOYIELD_DISTRICT', 1, 50",sql)
        self.assertEqual(idle.replace(b'local publish=false',b'local publish=true'),active)
        for code,enabled in ((idle,False),(active,True)):
            vm=LuaRuntime()
            vm.execute("""
                servicePolicy={isSinglePlayer=function()return not network end}
                GameEvents={CSC_AI_RH_START={Add=function(f) start=f end},
                            CSC_AI_RH_STOP={Add=function(f) stop=f end}}
                turn=100
                Game={GetCurrentGameTurn=function()return turn end,GetProperty=function()return 0 end}
                q={Index=31,DistrictType='BAKERS'}
                GameInfo={Districts={[31]=q}}
                function obj(id)
                    return {GetProperty=function(s,k)return s[k]end,SetProperty=function(s,k,v)s[k]=v end,
                            GetID=function()return id end}
                end
                p,c,d=obj(1),obj(2),obj(3)
                -- A missing native property can return zero values.
                p.GetProperty=function(s,k) if s[k]~=nil then return s[k] end end
                p.GetDiplomacy=function()return nil end
                p.IsHuman=function()return false end
                p.RH_WAR_TIER=1
                d.IsComplete=function()return false end
                d.IsPillaged=function()return false end
                d.RH_DPL_OURS=1
                c.GetBuildQueue=function()return {
                    CurrentlyBuilding=function()return current end,
                    HasDistrictProductionProgress=function()return progress end} end
                c.GetDistricts=function()return {GetDistrict=function()return d end} end
                Players={[1]=p}
                CityManager={GetCity=function(pid,cid)assert(pid==1 and cid==2) return c end}
                print=function()end
            """)
            vm.execute(code.decode())
            vm.globals().enabled=enabled
            vm.execute("""
                function review()servicePolicy.tryDistrictWindow(p,c,turn,d,q)end
                assert(not start(1) and stop(1))
                p.RH_WAR_TIER=nil; review(); assert(not p.CSC_AI_RH_START)
                p.RH_WAR_TIER=1
                p.RH_DPL_NUDGE=1; review(); assert(not p.CSC_AI_RH_START)
                p.RH_DPL_NUDGE=0; p.RH_DPL_FAV_9=1; review(); assert(not p.CSC_AI_RH_START)
                p.RH_DPL_FAV_9=nil; p.RH_WAR_TIER=2; review(); assert(not p.CSC_AI_RH_START)
                p.RH_WAR_TIER=0; review(); assert(start(1)==enabled and stop(1)~=enabled)
                network=true; assert(stop(1)); network=false
                turn=101; p.RH_SD_T=100; assert(stop(1))
                turn=102; assert(start(1)==enabled)
                current='BAKERS'; assert(stop(1))
                current='NONE'; progress=true; assert(stop(1))
                progress=false; d.RH_DPL_PR=1; assert(stop(1))
                d.RH_DPL_PR=nil; turn=105; assert(start(1)==enabled)
                turn=106; review(); assert(stop(1) and p.CSC_AI_RH_START==105)
            """)

    def test_completed_quarter_marks_only_its_first_live_completion_due(self):
        vm=LuaRuntime()
        vm.execute("""
            Events={DistrictBuildProgressChanged={Add=function(callback) fire=callback end}}
            profiles={[36]={}}
            eligibleSeat=function(p)return p==1 end
            local district={GetType=function()return 36 end,GetX=function()return 2 end,
                GetY=function()return 3 end,IsComplete=function()return complete end}
            local city={GetProperty=function(c,k)return c[k]end,SetProperty=function(c,k,v)c[k]=v end}
            Players={[1]={GetDistricts=function()return {FindID=function()return district end}end}}
            CityManager={GetCity=function(_,id)if id==8 then return city end end}
            Game={GetCurrentGameTurn=function()return 110 end}
            Map={GetPlot=function()return district end}
            calls,neighbors=0,0
            function wakeCity(c,why) assert(c==city and why=='quarter_completed'); calls=calls+1 end
            function wakeBuyers(q,p) assert(q==district and p==1); neighbors=neighbors+1 end
            print=function()end
        """)
        source=(HERE/'ai_lite_rhai5_completion.lua').read_text(encoding='utf-8')
        vm.execute(source)
        vm.execute("""
            fire(1,12,8,2,3,36,0,0,100)
            complete=true
            fire(1,12,8,2,3,36,0,0,99)
            fire(1,12,8,2,3,17,0,0,100)
            fire(2,12,8,2,3,36,0,0,100)
            fire(1,12,8,4,3,36,0,0,100)
            assert(calls==0)
            fire(1,12,8,2,3,36,0,0,100)
            assert(calls==1 and neighbors==1)
        """)
        vm.execute(source)
        vm.execute("""
            fire(1,12,8,2,3,36,0,0,100)
            assert(calls==1)
            fire(1,13,8,2,3,36,0,0,100)
            assert(calls==2 and neighbors==2)
        """)

    def test_two_offers_fill_an_empty_pair_and_respect_immediate_trades(self):
        # An unbuilt Mill beside a legal Granary can supply its own city
        # or another. Only the reviewed city gets a signal. A real Bakery
        # closing a trade keeps its place, even when a competing pair exists.
        vm=LuaRuntime()
        vm.execute("""
            function val(v) return function() return v end end
            profiles={[1]={district={Index=1}}}
            investments={[1]={
                {role='customer',stage=2,host=4,building={Index=7,Hash=77,BuildingType='Buyer'}},
                {role='producer',stage=2,building={Index=3,Hash=33,BuildingType='Mill'}},
                {role='producer',stage=2,building={Index=2,Hash=22,BuildingType='Other'}}}}
            sellerForBuyer={[6]={[3]=true}};baseBuilding={[7]=6};replacements={[5]=4}
            servicePolicy={advanceChain=function()end,readyBuyer=function()end}
            ExposedMembers={CSC_Adjacency={CanProduceItem=val(true)}}
            cross=false;sourceID=10;legal=true;working=1
            function canCityProduce(ui,snap,pid,cid,hash)
                if hash==77 then return legal and cid==(cross and 11 or 10) end
                return hash==33 and cid==10
            end
            function district(kind,x)
                return {GetType=val(kind),GetDistrictType=val(kind),GetOwner=val(2),
                    GetX=val(x),GetY=val(0),GetIndex=val(x),
                    IsPillaged=function()return damaged end,IsComplete=function()return not unfinished end}
            end
            q=district(1,7);h=district(5,8)
            function town(id,host)
                local d={GetDistrict=function(_,kind) if kind==1 then return q else return h end end,
                    GetNumDistricts=val(1),GetDistrictByIndex=val(host)}
                return {GetX=host.GetX,GetY=host.GetY,GetID=val(id),GetDistricts=val(d),GetOwner=val(2),
                    GetBuildings=val({HasBuilding=function(_,ix)return already==ix end})}
            end
            home=town(10,h); neighbor=town(11,h)
            Map={GetPlot=function(x)return x==7 and q or h end,GetAdjacentPlot=function(x,y,i)if i==0 then return q end end}
            Cities={GetPlotPurchaseCity=function(p)if p==h and cross then return neighbor end;return home end}
            function inspectRing()return {baseWorking=working,hosts={h}} end
            function review(buyer,primary,secondary)
                local state={readyProducer=primary and {building=primary,merit=8},secondaryBuilding=secondary}
                if not buyer then
                    servicePolicy.advanceChain(home,{GetID=val(2)},100,profiles[1],inspectRing(),q,state)
                end
                servicePolicy.readyBuyer(buyer and neighbor or home,2,state)
                return state.readyProducer and state.readyProducer.building or '-',state.secondaryBuilding or '-'
            end
        """)
        vm.execute((HERE/'ai_lite_rhai5_paired_start.lua').read_text())
        self.assertEqual(vm.eval('review(false)'),('Mill','Buyer'))
        self.assertEqual(vm.eval('review(false,"Bakery")'),('Bakery','Mill'))
        self.assertEqual(vm.eval('review(false,"Bakery","Buyer")'),('Bakery','Buyer'))
        vm.execute('cross=true')
        self.assertEqual(vm.eval('review(false)'),('Mill','-'))
        self.assertEqual(vm.eval('review(true)'),('Buyer','-'))
        for setup in ('legal=false','legal=true;working=0','working=1;already=7','already=3',
                      'already=nil;damaged=true','damaged=false;unfinished=true'):
            vm.execute(setup)
            for buyer in ('true','false'):
                self.assertEqual(vm.eval('review('+buyer+')'),('-','-'))
        vm.execute("""
            servicePolicy={advanceChain=function()end,readyBuyer=function()end,prepareBeforeCompletion=true}
            q.IsComplete=val(false);h.IsComplete=val(true)
            profiles[1].district.Hash=55
            function canCityProduce(ui,snap,pid,cid,hash)
                return hash==77 or (hash==55 and cid==10 and legalQuarter)
            end
            legalQuarter=true;cross=false
        """)
        vm.execute((HERE/'ai_lite_rhai5_paired_start.lua').read_text())
        self.assertEqual(vm.eval('review(false)'),('Buyer','-'))
        vm.execute('cross=true')
        self.assertEqual(vm.eval('review(false)'),('-','-'))
        self.assertEqual(vm.eval('review(true)'),('Buyer','-'))
        vm.execute('legalQuarter=false')
        self.assertEqual(vm.eval('review(true)'),('-','-'))

    def test_restore_uses_the_existing_slot_only_for_actionable_repairs(self):
        anchor=(HERE/'ai_lite_rhai5_resume.lua').read_text().encode()
        idle,sql=opening_policy(anchor,b'','repairIdle')
        repair,other=opening_policy(anchor,b'','repairSeller')
        self.assertEqual((idle,other),(anchor,sql))
        with sqlite3.connect(':memory:') as db:
            db.executescript("""
                CREATE TABLE CSC_AI_LightInvestments(BuildingType,Role,Stage);
                CREATE TABLE Requirements(RequirementId,RequirementType,Inverse);
                CREATE TABLE RequirementArguments(RequirementId,Name,Value,PRIMARY KEY(RequirementId,Name));
                INSERT INTO CSC_AI_LightInvestments VALUES
                    ('Mill','producer',2),('Mill','producer',2),('Bakery','producer',3),('Market','customer',3);
                INSERT INTO Requirements SELECT DISTINCT 'CSC_AI_READY_'||BuildingType||'_MISSING',
                    'REQUIREMENT_CITY_HAS_BUILDING',1 FROM CSC_AI_LightInvestments;
            """)
            db.executescript(sql.decode())
            self.assertEqual(set(db.execute('SELECT * FROM RequirementArguments')),
                {('CSC_AI_READY_'+item+'_MISSING','MustBeFunctioning','1') for item in ('Mill','Bakery')})
        vm=LuaRuntime()
        vm.execute("""
            function val(v) return function() return v end end
            servicePolicy={advanceChain=function() end}
            investments={[1]={
                {role='producer',stage=3,building={Index=3,Hash=33,BuildingType='Bakery'}},
                {role='producer',stage=2,building={Index=2,Hash=22,BuildingType='Mill'}}}}
            prerequisites={[3]={2}}
            Map={GetPlot=val({GetIndex=val(1122)})}
            ExposedMembers={CSC_Adjacency={CanProduceItem=val(true)}}
            legal=33; supply=1; workingBuyer=true; damage={[3]=true}; location=1122
            function canCityProduce(ui,snapshot,pid,cid,hash) return legal==hash end
            function operatingBuyers() return workingBuyer and {[3]=true} or {} end
            local buildings={HasBuilding=val(true),IsPillaged=function(_,ix)return damage[ix] end,
                GetBuildingLocation=function() return location end}
            local city={GetID=val(9),GetBuildings=val(buildings)}
            local district={GetX=val(7),GetY=val(4),IsPillaged=function()return ruined end,IsComplete=val(true)}
            function choose()
                local state={readyProducer={merit=8,building='New'}}
                servicePolicy.advanceChain(city,{GetID=val(2)},225,{district={Index=1}},
                    {baseWorking=supply,hosts={1}},district,state)
                return state.readyProducer.building
            end
        """)
        vm.execute(repair[len(anchor):].decode())
        self.assertEqual(vm.eval('choose()'),'Bakery')
        for setup in ('workingBuyer=false','workingBuyer=true;supply=0','supply=1;ruined=true',
                      'ruined=false;location=100','location=1122;legal=22'):
            vm.execute(setup)
            self.assertEqual(vm.eval('choose()'),'New')
        vm.execute('damage[2]=true')
        self.assertEqual(vm.eval('choose()'),'Mill')
        vm.execute('damage[3]=false')
        self.assertEqual(vm.eval('choose()'),'New')

    def test_later_customer_steps_share_definitions_and_local_signals(self):
        anchor=(HERE/'ai_lite_rhai5_resume.lua').read_text().encode()
        base,sql=opening_policy(anchor,b'','laterIdle')
        active,other=opening_policy(anchor,b'','laterBuyer')
        self.assertEqual(base,anchor)
        self.assertEqual(sql,other)
        with sqlite3.connect(':memory:') as db:
            db.executescript("""
                CREATE TABLE CSC_AI_LightInvestments(QuarterKey,Role,Stage,DistrictType,BuildingType);
                CREATE TABLE CSC_BuildingTransactions(QuarterKey,SourceBuildingType,PartnerBuildingType,SpatialRule);
                CREATE TABLE BuildingReplaces(CivUniqueBuildingType,ReplacesBuildingType);
                CREATE TABLE DistrictReplaces(CivUniqueDistrictType,ReplacesDistrictType);
                CREATE TABLE BuildingPrereqs(Building,PrereqBuilding);
                CREATE TABLE Buildings(BuildingType,PrereqDistrict,IsWonder,MustPurchase);
                CREATE TABLE Modifiers(ModifierId PRIMARY KEY,ModifierType,OwnerRequirementSetId);
                CREATE TABLE ModifierArguments(ModifierId,Name,Value,PRIMARY KEY(ModifierId,Name));
                CREATE TABLE Requirements(RequirementId PRIMARY KEY,RequirementType,Inverse);
                CREATE TABLE RequirementArguments(RequirementId,Name,Value);
                CREATE TABLE RequirementSets(RequirementSetId PRIMARY KEY,RequirementSetType);
                CREATE TABLE RequirementSetRequirements(RequirementSetId,RequirementId);
                INSERT INTO CSC_AI_LightInvestments VALUES
                    ('Q','producer',3,'Quarter','Seller'),('Q','customer',3,'Host','Buyer'),
                    ('Q','customer',3,'UniqueHost','UniqueBuyer'),('Q','customer',3,'Host','Unrelated');
                INSERT INTO CSC_BuildingTransactions VALUES
                    ('Q','Seller','Buyer','ADJACENT_OWNED'),('Q','Seller','Unrelated','SAME_CITY');
                INSERT INTO BuildingReplaces VALUES ('UniqueBuyer','Buyer'),('UniqueParent','Parent');
                INSERT INTO DistrictReplaces VALUES ('UniqueHost','Host');
                INSERT INTO BuildingPrereqs VALUES ('Buyer','Parent'),('UniqueBuyer','Parent'),('Buyer','Foreign');
                INSERT INTO Buildings VALUES ('Buyer','Host',0,0),('UniqueBuyer','UniqueHost',0,0),
                    ('Parent','Host',0,0),('UniqueParent','UniqueHost',0,0),('Foreign','Other',0,0),
                    ('Unrelated','Host',0,0);
            """)
            db.executescript(sql.decode())
            self.assertEqual(db.execute('SELECT COUNT(*) FROM CSC_AI_RH_CustomerSteps').fetchone(),(6,))
            self.assertEqual(dict(db.execute("SELECT substr(ModifierId,14),Value FROM ModifierArguments WHERE Name='Amount'")),
                             dict(Buyer='48',UniqueBuyer='48',Parent='48',UniqueParent='48'))
        vm=LuaRuntime()
        vm.execute("""
            function val(x)return function()return x end end
            profiles={[3]={}};replacements={[5]=4}
            GameInfo={Districts={Host={Index=4},DISTRICT_CSC_Q_QUARTER={Index=3}},
                Buildings={Buyer={Index=2,Hash=22,BuildingType='Buyer'},Parent={Index=1,Hash=11,BuildingType='Parent'}}}
            GameInfo.CSC_AI_RH_CustomerSteps=function()
                local rows={{QuarterKey='Q',DistrictType='Host',Buyer='Buyer',Step='Parent',Depth=1},
                            {QuarterKey='Q',DistrictType='Host',Buyer='Buyer',Step='Buyer',Depth=0}}
                local i=0;return function()i=i+1;return rows[i] end
            end
            servicePolicy={readyBuyer=function()end}
            ExposedMembers={CSC_Adjacency={CanProduceItem=true}}
            canCityProduce=function(_,_,pid,cid,hash)
                assert(pid==1 and cid==15);return hash==11 or buyerLegal
            end
            inspectRing=function()return {baseWorking=supply} end
            q={GetX=val(0),GetY=val(1),GetIndex=val(32),GetOwner=val(1),GetDistrictType=val(3),
                IsComplete=val(true),IsPillaged=function()return damaged end}
            host={GetX=val(0),GetY=val(0),GetType=val(5),IsComplete=val(true),IsPillaged=val(false)}
            city={GetID=val(15),GetBuildings=val({HasBuilding=function(_,ix)return ix==2 and owned end}),
                GetDistricts=val({GetNumDistricts=val(1),GetDistrictByIndex=val(host)})}
            Cities={GetPlotPurchaseCity=val({GetOwner=function()return owner end,GetDistricts=val({GetDistrict=val(q)})})}
            Map={GetAdjacentPlot=function(_,_,d)if d==2 then return q end end}
            owner=1;supply=1
            function nextStep(offer)
                local s={readyProducer=offer}
                servicePolicy.readyBuyer(city,1,s)
                return s.readyProducer and s.readyProducer.building
            end
        """)
        vm.execute(active[len(anchor):].decode())
        vm.execute("""
            assert(nextStep()=='Parent')
            buyerLegal=true;assert(nextStep()=='Buyer')
            assert(nextStep({building='Earlier'})=='Earlier')
            owned=true;assert(not nextStep());owned=false
            damaged=true;assert(not nextStep());damaged=false
            supply=0;assert(not nextStep());supply=1
            owner=8;assert(not nextStep())
        """)

    def test_observer_records_active_district_name_on_first_read(self):
        vm=LuaRuntime()
        vm.execute("""
            function val(x)return function()return x end end
            function once(x)
                return function()
                    local first=true
                    return function() if first then first=false;return x end end
                end
            end
            local row={Hash=99,Index=5,DistrictType='DISTRICT_TEST'}
            GameInfo={CSC_AI_LightInvestments=once({Role='producer',BuildingType='MILL',DistrictType=row.DistrictType}),
                Districts=setmetatable({DISTRICT_TEST=row,[5]=row},{__call=once(row)}),
                Buildings=once(nil),Units=once(nil),Projects=once(nil),Modifiers={},
                Yields={YIELD_CSC_AI_PLACEMENT={Index=8}}}
            Game={GetCurrentGameTurn=val(100)}
            ExposedMembers={CSC_Adjacency={CanProduceItem=val(true)}}
            Events={TurnBegin={Add=function()end}}
            local d={GetID=val(50),GetX=val(2),GetY=val(3),IsComplete=val(false)}
            local city={GetID=val(7),GetName=val('TOWN'),GetX=val(3),GetY=val(4),
                GetDistricts=val({GetDistrict=val(d)}),GetBuildings=val({}),
                GetCityAI=val({GetBuildRecommendations=val({})}),
                GetBuildQueue=val({GetCurrentProductionTypeHash=val(99),GetDistrictProgress=val(2),GetDistrictCost=val(30)})}
            Map={GetPlot=val({GetIndex=val(99),GetProperty=val(nil),GetAdjacencyYield=val(6)})}
            local cities={Members=function()return ipairs({city}) end}
            PlayerManager={GetAliveMajors=val({{GetID=val(1),GetCities=val(cities)}})}
            CSC_OBSERVE_EMPTY_PAIRS=true;CSC_OBSERVE_FOUNDATIONS=true
            print=function(key,...)
                if key=='CSC_SELLER_FOUNDATION' then sample={...} end
                if key=='CSC_BUILDING_COMPETITION_FAULT' then error(select(2,...)) end
            end
        """)
        vm.execute((HERE/'observe_building_competition.lua').read_text())
        self.assertEqual(vm.eval('sample[10]'),'DISTRICT_TEST')
        self.assertEqual(vm.eval('sample[11]'),'6')
        self.assertEqual(vm.eval('sample[12]'),50)
        vm.execute("""
            CSC_OBSERVE_REPAIRS=true
            local mill={BuildingType='MILL',Index=1,Hash=17}
            GameInfo.Buildings=setmetatable({MILL=mill},{__call=once(mill)})
            GameInfo.Modifiers.CSC_AI_READY_MILL=true
            for _,city in PlayerManager.GetAliveMajors()[1]:GetCities():Members() do
                city.GetBuildings=val({HasBuilding=val(true),IsPillaged=val(true)})
                city.GetBuildingPotentialYield=val(0)
            end
            local log=print
            print=function(key,...)
                if key=='CSC_DAMAGED_BUILDING' then damage={...} end
                log(key,...)
            end
        """)
        vm.execute((HERE/'observe_building_competition.lua').read_text())
        self.assertEqual(vm.eval('damage[5]'),'MILL')
        self.assertEqual(vm.eval('damage[6]'),-1)

    def test_worker_observer_keeps_damage_and_recruitment_separate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'Lua.log').write_text(
                'PlotInfo: CSC_FOUNDATION_SUPPLY\t80\t2\t40\t130\t129\t4\t6\trepair\t-1\tfalse\n'
                'PlotInfo: CSC_FOUNDATION_SUPPLY_END\t80\n'
                'CSC: CSC_LITE_FOUNDATION_WORKER\t80\t2\t40\t130\n'
                'CSC: CSC_LIGHT_STRATEGY_QUERY\t81\t2\tUNIT_BUILDER\n'
                'PlotInfo: CSC_FOUNDATION_SUPPLY\t81\t2\t40\t130\t129\t4\t6\tworking\t1\tfalse\n')
            (root/'AI_CityBuild.csv').write_text(
                '80,2,CITY,,,UNIT_BUILDER,Build City Improvement\n'
                '80,0,OBSERVER,,,UNIT_BUILDER,Build City Improvement\n')
            result=supply_history(root,{2},80,81)
            self.assertEqual(result['offers'],[[80,2,40,130]])
            self.assertEqual(result['player_queries'],[[81,2]])
            self.assertEqual(len(result['orders']),1)
            self.assertEqual(result['deposits'][0]['observations'],
                             {80:('repair',-1,6,False),81:('working',1,6,False)})

    def test_foundation_worker_requires_a_real_job_and_absent_worker(self):
        anchor=(HERE/'ai_lite_rhai5_resume.lua').read_text().encode()
        self.assertEqual(opening_policy(anchor,b'sql','normalWorker'),(anchor,b'sql'))
        script,sql=opening_policy(anchor,b'sql','earlyWorker')
        self.assertEqual(sql,b'sql')
        vm=LuaRuntime()
        vm.execute("""
            function val(x)return function()return x end end
            print=function()end
            servicePolicy={advanceChain=function()end}
            builder='UNIT_BUILDER';request=function(_,_,_,item)assert(item==builder);asked=true end
            hasLocalWorker=function()return nearby end
            investments={[9]={{role='customer',stage=2,host=10,building={Index=4,Hash=44}}}}
            ExposedMembers={CSC_Adjacency={CanProduceItem=true}}
            canCityProduce=function(_,_,_,cid,hash)return (cid==50 and hash==33) or
                (cid==60 and hash==44 and not locked) end
            local host={GetDistrictType=val(10),GetX=val(1),GetY=val(2),IsComplete=val(true),
                IsPillaged=function()return damaged end,GetIndex=val(80)}
            local stock={HasBuilding=function()return built end,IsPillaged=val(false),GetBuildingLocation=val(80)}
            Cities={GetPlotPurchaseCity=val({GetOwner=val(1),GetBuildings=val(stock),GetID=val(60),
                GetDistricts=val({GetDistrict=val(host)})})}
            Map={GetPlot=val({GetIndex=val(81)})}
            local d={GetX=val(1),GetY=val(3),IsComplete=function()return finished end,IsPillaged=val(false)}
            function test(working,job)
                asked=false
                servicePolicy.advanceChain({GetID=val(50)},{GetID=val(1)},80,{district={Index=9,Hash=33}},
                    {baseWorking=working,baseJob=job,hosts={host}},d,{})
                return asked
            end
        """)
        vm.execute(script[len(anchor):].decode())
        vm.execute("""
            assert(test(0,true) and not test(1,true) and not test(0,false))
            locked=true;assert(not test(0,true));built=true;assert(test(0,true))
            nearby=true;assert(not test(0,true));nearby=false;damaged=true;assert(not test(0,true))
            damaged=false;finished=true;assert(not test(0,true))
        """)

    def test_preparation_uses_correct_queues_and_preserves_ordinary_closers(self):
        anchor=(HERE/'ai_lite_rhai5_resume.lua').read_text().encode()
        for trial in ('legalBuyer','prepareBuyer','range96'):
            script,sql=opening_policy(anchor,b'unchanged',trial)
            if trial!='range96':
                self.assertEqual(sql,b'unchanged')
            vm=LuaRuntime()
            vm.execute("""
                print=function()end
                servicePolicy={advanceChain=function()end,readyBuyer=function()end}
                investments={[9]={{role='customer',stage=2,host=15,building={Index=2,Hash=22,BuildingType='UNIQUE'}},
                                  {role='producer',stage=2,building={Index=3}}}}
                baseBuilding={[2]=1}; sellerForBuyer={[1]={[3]=true}}; replacements={[16]=15}
                profiles={[9]={district={Index=9,Hash=33,DistrictType='Q'}}}
                operatingBuyers=function()return {} end
                canCityProduce=function(_,_,pid,cid,hash)
                    assert(pid==5 and ((cid==50 and hash==22) or (cid==60 and hash==33)))
                    return hash~=locked
                end
                ExposedMembers={CSC_Adjacency={CanProduceItem=true}}
                pairPolicy={update=function(_,_,_,_,cue) signal=cue.rules[1] end}
                function value(x)return function()return x end end
                host={GetX=value(1),GetY=value(4),GetDistrictType=value(16),GetType=value(16),
                      IsComplete=function()return not missing end,IsPillaged=function()return damaged end}
                q={GetX=value(2),GetY=value(4),GetDistrictType=value(9),GetIndex=value(14),GetOwner=value(5),
                   IsComplete=function()return finished end,IsPillaged=function()return pillage end}
                Map={GetPlot=value({}),GetAdjacentPlot=function(_,_,i)if i==1 then return q end end}
                PlayersVisibility={[5]={IsRevealed=value(true)}}
                function town(id,d)
                    return {GetOwner=function()return owner end,GetID=value(id),GetX=d.GetX,GetY=d.GetY,
                        GetDistricts=value({GetDistrict=value(d),GetNumDistricts=value(1),GetDistrictByIndex=value(d)}),
                        GetBuildings=value({HasBuilding=function()return bought end})}
                end
                buyer=town(50,host);seller=town(60,q);owner=5;working=1
                Cities={GetPlotPurchaseCity=function(p)return p==host and buyer or seller end}
                inspectRing=function()return {baseWorking=working,hosts={host}} end
                function inspect(earlier)
                    signal=nil
                    servicePolicy.advanceChain(seller,{GetID=value(5)},80,profiles[9],inspectRing(),q,{})
                    local s={readyProducer=earlier}
                    servicePolicy.readyBuyer(buyer,5,s)
                    return (signal or '-')..'/'..(s.readyProducer and s.readyProducer.building or '-')
                end
            """)
            vm.execute(script[len(anchor):].decode())
            buyer='UNIQUE' if trial=='prepareBuyer' else '-'
            rule='R1_ANY_DISTRICT' if trial=='range96' else 'P_ANY_DISTRICT'
            self.assertEqual(vm.eval('inspect()'),rule+'/'+buyer)
            self.assertEqual(vm.eval('inspect({building="READY"})'),rule+'/READY')
            if trial=='range96':
                vm.execute('Map.GetAdjacentPlot=function(_,_,i)if i<3 then return host end end')
                self.assertEqual(vm.eval('inspect()'),'R3_ANY_DISTRICT/-')
            for flag in ['damaged','bought','pillage','missing']:
                vm.execute(f'{flag}=true;assert(inspect()=="-/-");{flag}=false')
            vm.execute('owner=8;assert(inspect()=="-/-");owner=5;working=0;assert(inspect()=="-/-");working=1')
            vm.execute('locked=22;assert(inspect()=="-/-");locked=33;assert(inspect()=="-/-");locked=nil')
            vm.execute('finished=true')
            self.assertEqual(vm.eval('inspect()'),'-/'+buyer)

    def test_priority_range_changes_only_new_private_amounts(self):
        anchor=(HERE/'ai_lite_rhai5_resume.lua').read_text().encode()
        scripts=set()
        for arm,total in [('range6',None),('range96',96),('range240',240)]:
            script,sql=opening_policy(anchor,b'',arm)
            scripts.add(script)
            with sqlite3.connect(':memory:') as db:
                db.executescript("""
                    CREATE TABLE CSC_AI_LightInvestments(DistrictType,Role,Stage);
                    INSERT INTO CSC_AI_LightInvestments VALUES ('Q','producer',2),('Q','producer',2),
                        ('CC','customer',2),('LATER','producer',3);
                    CREATE TABLE Modifiers(ModifierId PRIMARY KEY,ModifierType,SubjectRequirementSetId);
                    CREATE TABLE ModifierArguments(ModifierId,Name,Value,PRIMARY KEY(ModifierId,Name));
                    CREATE TABLE Requirements(RequirementId PRIMARY KEY,RequirementType);
                    CREATE TABLE RequirementArguments(RequirementId,Name,Value);
                    CREATE TABLE RequirementSets(RequirementSetId PRIMARY KEY,RequirementSetType);
                    CREATE TABLE RequirementSetRequirements(RequirementSetId,RequirementId);
                    INSERT INTO ModifierArguments VALUES ('CSC_AI_VOC_Q__P_ANY_DISTRICT','Amount',6);
                """)
                db.executescript(sql.decode())
                values=dict(db.execute("SELECT ModifierId,Value FROM ModifierArguments WHERE Name='Amount'"))
                self.assertEqual(values.pop('CSC_AI_VOC_Q__P_ANY_DISTRICT'),6)
                self.assertEqual(values,{f'CSC_AI_VOC_Q__R{n}_ANY_DISTRICT':total//n if total else 6
                                         for n in range(1,7)})
                self.assertEqual(db.execute("SELECT DISTINCT Value FROM ModifierArguments WHERE Name='YieldType'").fetchall(),
                                 [('YIELD_CSC_AI_PLACEMENT',)])
        self.assertEqual(len(scripts),1)

    def test_district_history_keeps_other_bids_and_stops_at_relocation(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            (folder/'AI_CityBuild.csv').write_text(
                '101,1,Town,,,SUBMITTED,NO_UNIT,NO_BUILDING,DISTRICT_HARBOR,VALUE 33\n'
                '102,1,Town,,,DISTRICT_QUARTER,Build City District,CONTRACT 9\n'
                '104,1,Town,,,DISTRICT_HARBOR,Build City District,CONTRACT 10\n')
            (folder/'Lua.log').write_text(''.join(
                f'PlotInfo: CSC_SELLER_FOUNDATION\t{t} 1 33 Town {plot} DISTRICT_QUARTER {complete} '
                f'{progress} 40 {current} 6 23\n' for t,plot,complete,progress,current in [
                (100,17,'false',0,'UNIT_BUILDER'),(101,17,'false',0,'UNIT_BUILDER'),
                (102,17,'false',10,'DISTRICT_QUARTER'),(103,18,'true',40,'UNIT_BUILDER')]))
            site,=unfinished_districts(folder,{1},100,104)
            self.assertEqual([site[k] for k in ('first_in_queue','first_progress','completed','last_same_site')],
                             [102,102,None,102])
            self.assertEqual([r['item'] for r in site['district_choices']],['DISTRICT_HARBOR','DISTRICT_QUARTER'])

    def test_unfinished_trials_separate_preview_from_district_cue(self):
        anchor=(HERE/'ai_lite_rhai5_resume.lua').read_text().encode()
        sql=b'unchanged forecast amounts'
        self.assertEqual(opening_policy(anchor,sql,'afterCompletion'),(anchor,sql))
        for trial in ('beforeCompletion','districtCue'):
            vm=LuaRuntime()
            script,settings=opening_policy(anchor,sql,trial)
            self.assertEqual(settings,sql)
            vm.execute("""
                servicePolicy={advanceChain=function() end,readyBuyer=function() end}
                local function answer() return true end
                local function absent() return false end
                GameInfo={Buildings={[90]={BuildingType='BUILDING_CSC_BAKERS_RIVER_ACCESS'}}}
                prerequisites={[50]={90}}
                investments={[9]={
                    {role='producer',stage=2,building={Index=51,BuildingType='WIND'}},
                    {role='producer',stage=2,building={Index=50,BuildingType='WATER'}}}}
                operatingBuyers=function() return buyer and {[50]=true,[51]=true} or {} end
                Map={GetPlot=function()return {GetIndex=function()return 7 end,
                    IsRiver=function()return river end} end}
                pairPolicy={update=function(_,_,_,_,cue) rule=cue.rules[1] end}
                ExposedMembers={CSC_Adjacency={CanProduceItem=answer}}
                canCityProduce=answer
                local city={GetID=answer,GetX=answer,GetY=answer,
                    GetBuildings=function()return {HasBuilding=absent} end}
                local district={GetX=answer,GetY=answer,IsPillaged=absent,
                    IsComplete=function() return complete end}
                function sample(working,existing)
                    rule=nil
                    local s={readyProducer=existing}
                    servicePolicy.advanceChain(city,{GetID=answer},10,{district={Index=9}},
                        {baseWorking=working,hosts={{}}},district,s)
                    servicePolicy.readyBuyer(city,1,s)
                    return rule or (s.readyProducer and s.readyProducer.building)
                end
                print=function() end
            """)
            vm.execute(script[len(anchor):].decode())
            vm.execute("buyer=false;assert(sample(1)==nil);buyer=true;assert(sample(0)==nil)")
            if trial=='beforeCompletion':
                vm.execute("""river=false;assert(sample(1)=='WIND');river=true;assert(sample(1)=='WATER')
                    assert(sample(1,{building='ACTIVE'})=='ACTIVE')""")
            else:
                vm.execute("assert(sample(1)=='P_ANY_DISTRICT')")
            vm.execute("complete=true;assert(sample(1)==nil)")

    def test_buyer_preference_respects_workshop_lists_and_replacements(self):
        with sqlite3.connect(':memory:') as db:
            db.executescript("""
                CREATE TABLE CSC_AI_LightInvestments(BuildingType,Role,Stage);
                CREATE TABLE AiLists(ListType,LeaderType,System);
                CREATE TABLE AiFavoredItems(ListType,Item,Favored,Value);
                CREATE TABLE AiListTypes(ListType);
                INSERT INTO CSC_AI_LightInvestments VALUES
                    ('Granary','customer',2),('Granary','customer',2),('HarborUnique','customer',2),
                    ('Lighthouse','customer',2),('ExistingVeto','customer',2),
                    ('Market','customer',3),('Mill','producer',2);
                INSERT INTO AiLists VALUES ('Workshop','TRAIT_LEADER_MAJOR_CIV','Buildings');
                INSERT INTO AiFavoredItems VALUES ('Workshop','Lighthouse',1,90),('Workshop','ExistingVeto',0,0);
            """)
            lua,sql=b'saved script',b'-- saved policy\n'
            self.assertEqual(opening_policy(lua,sql,'localBuyer'),(lua,sql))
            script,trial=opening_policy(lua,sql,'favoredBuyer')
            self.assertEqual(script,lua)
            db.executescript(trial.decode())
            self.assertEqual(db.execute("SELECT Item,Favored,Value FROM AiFavoredItems "
                "WHERE ListType='CSC_AI_RH_FIRST_BUYERS' ORDER BY Item").fetchall(),
                [('Granary',1,0),('HarborUnique',1,0)])

    def test_only_new_stage_two_buyer_attachments_change(self):
        with sqlite3.connect(':memory:') as db:
            db.executescript("""
                CREATE TABLE CSC_AI_LightInvestments(BuildingType,Role,Stage);
                CREATE TABLE ModifierArguments(ModifierId,Name,Value);
                INSERT INTO CSC_AI_LightInvestments VALUES
                    ('Granary','customer',2),('UniqueHarborBuilding','customer',2),
                    ('Market','customer',3),('Mill','producer',2),('Mill','customer',2);
                INSERT INTO ModifierArguments
                    SELECT DISTINCT 'CSC_AI_READY_'||BuildingType, 'Amount', '12' FROM CSC_AI_LightInvestments;
            """)
            lua,sql=b'saved script',b'-- saved policy\n'
            self.assertEqual(opening_policy(lua,sql,'buyer12'),(lua,sql))
            actual,trial=opening_policy(lua,sql,'buyer48')
            self.assertEqual(actual,lua)
            # The early comparison must reuse the exact preparation script.
            anchor=(HERE/'ai_lite_rhai5_resume.lua').read_text().encode()
            prepared,original=opening_policy(anchor,sql,'prepareBuyer')
            self.assertEqual(original,sql)
            self.assertEqual(opening_policy(anchor,sql,'prepare48'),(prepared,trial))
            db.executescript(trial.decode())
            self.assertEqual(dict(db.execute("SELECT substr(ModifierId,14), Value FROM ModifierArguments")),
                             dict(Granary='48',UniqueHarborBuilding='48',Market='12',Mill='12'))

    def test_saved_amount_is_not_a_live_dose_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'later'
            root.mkdir()
            (root.parent/'source.json').write_text(json.dumps(dict(original_ai=[1])))
            for name,amount in (('fresh12',12),('fresh48',48)):
                arm=root/name
                arm.mkdir()
                inputs=dict(start=145,end=147,save='same',first_building=name,secondary=False,
                            script='base',source_script='base',sql=name)
                (arm/'inputs.json').write_text(json.dumps(inputs))
                (arm/'result.json').write_text(json.dumps(dict(inputs=inputs)))
                (arm/'preference.json').write_text(json.dumps(dict(later_producers=[['BAKERY']])))
                (arm/'AI_CityBuild.csv').write_text('')
                (arm/'City_BuildQueue.csv').write_text('')
                log=''
                for t,v in ((145,4),(146,amount)):
                    log+=f'PlotInfo: CSC_BUILDING_COMPETITION_SAMPLE\t{t}\n'
                    log+=f'PlotInfo: CSC_BUILDING_COMPETITION\t{t}\t1\t5\tCITY\tBAKERY\tBAKERY\t-\ttrue\t{v}\tfalse\n'
                    log+=f'PlotInfo: CSC_MILESTONE_SERVICE_END\t{t}\t0\t0\n'
                (arm/'Lua.log').write_text(log)
            result=compare(root,('fresh12','fresh48'))
            self.assertEqual(result['matched_producer_amounts'],[
                dict(player=1,city_id=5,city='CITY',building='BAKERY',turns=[146])])
            for previous,name in (('fresh12','buyer12'),('fresh48','buyer48')):
                arm=root/name
                (root/previous).rename(arm)
                inputs=json.loads((arm/'inputs.json').read_text())
                inputs.update(first_building=name)
                (arm/'inputs.json').write_text(json.dumps(inputs))
                (arm/'result.json').write_text(json.dumps(dict(inputs=inputs)))
                (arm/'preference.json').write_text(json.dumps(dict(buyers=[['GRANARY']])))
                log=(arm/'Lua.log').read_text().replace('BAKERY','GRANARY')
                (arm/'Lua.log').write_text(log)
            result=compare(root,('buyer12','buyer48'))
            self.assertEqual(result['eligible_buyers'],1)
            self.assertEqual(result['matched_buyer_amounts'],[
                dict(player=1,city_id=5,city='CITY',building='GRANARY',turns=[146])])
            inputs['surviving_observer']=True
            (arm/'inputs.json').write_text(json.dumps(inputs))
            (arm/'result.json').write_text(json.dumps(dict(inputs=inputs)))
            with self.assertRaisesRegex(RuntimeError,'return-seat policy'):
                compare(root,('buyer12','buyer48'))

    def test_late_range_probe_changes_only_stage_three_sellers(self):
        with sqlite3.connect(':memory:') as db:
            db.executescript("""
                CREATE TABLE CSC_AI_LightInvestments(BuildingType,Role,Stage);
                CREATE TABLE ModifierArguments(ModifierId,Name,Value);
                INSERT INTO CSC_AI_LightInvestments VALUES
                    ('Mill','producer',2),('Bakery','producer',3),('Market','customer',3),
                    ('Tailor','producer',3),('Cafe','producer',4);
                INSERT INTO ModifierArguments
                    SELECT 'CSC_AI_READY_'||BuildingType, 'Amount', '4' FROM CSC_AI_LightInvestments;
            """)
            script,sql=opening_policy(b'unchanged',ready_producer_sql(12),'stage3')
            self.assertEqual(script,b'unchanged')
            db.executescript(sql.decode())
            self.assertEqual(dict(db.execute("SELECT substr(ModifierId,14), Value FROM ModifierArguments")),
                             dict(Mill='12',Bakery='48',Tailor='48',Market='4',Cafe='4'))

    def test_full_game_reuses_replay_policy_and_rejects_drift(self):
        # A small fixture exercises the lock without distributing local saves.
        from driver import read
        lua=read(HERE/'ai_lite_city_building_value.lua').encode()
        sql=b'-- standalone control\n'
        base=dict(mode='native',gameplay_sha256=ORIGINAL[0],active_sha256=ORIGINAL[1])
        ready=sql+ready_producer_sql(12)
        pinned=tuple(sha256(file).hexdigest() for file in (lua,sql))
        with patch('rhai5_workshop_profile.REPAIRED',pinned):
            self.assertEqual(compose(lua,sql,'shared',False,None,base),(lua,sql))
            for trial in ('control','trait','seller','both','followthrough'):
                self.assertEqual(compose(lua,ready,trial,True,12,base),opening_policy(lua,ready,trial))
                with self.assertRaisesRegex(RuntimeError,'Workshop producer'):
                    compose(lua,ready,trial,False,12,base)
            combined,preference=compose(lua,ready,'followthrough',True,12,base)
            self.assertEqual(preference,opening_policy(lua,ready,'trait')[1])
            self.assertEqual(combined.count(b'CSC_LITE_RESUME_INTEREST'),1)
            self.assertNotIn(b'snapshot.firstSeller',combined)
            stronger=sql+ready_producer_sql(48)
            boosted,forecast=compose(lua,stronger,'seller48',True,48,base)
            self.assertEqual(boosted,combined)
            self.assertEqual(forecast,preference.replace(ready_producer_sql(12),ready_producer_sql(48)))
            dual,dual_sql=compose(lua,stronger,'dual48',True,48,base)
            self.assertEqual(dual_sql,forecast)
            self.assertEqual(dual.count(b'CSC_LITE_SECOND_READY_BUILDING'),1)
            self.assertEqual(dual.replace(b'\n'+read(HERE/'ai_lite_rhai5_second_building.lua').encode(),b''),boosted)
            paired,pair_sql=compose(lua,stronger,'paired48',True,48,base)
            self.assertEqual(pair_sql,forecast)
            self.assertEqual(paired.replace(b'\n'+read(HERE/'ai_lite_rhai5_paired_start.lua').encode(),b''),dual)
            matched,matched_sql=opening_policy(boosted,forecast,'pairedStart')
            self.assertEqual(paired,matched)
            self.assertEqual(matched_sql,opening_policy(boosted,forecast,'laterIdle')[1])
            from lightweight_guidance import ready_buyer_sql
            earlier,early_sql=compose(lua,stronger,'prepareBoth',True,48,base)
            self.assertEqual(early_sql,pair_sql+ready_buyer_sql(48))
            self.assertEqual(earlier.replace(b'servicePolicy.prepareBeforeCompletion=true\n',b''),paired)
            graded=compose(lua,stronger,'closeTrade',True,48,base)
            self.assertEqual(graded,opening_policy(boosted,forecast,'closeTrade'))
            self.assertEqual(graded[0].count(b'CSC_LITE_TRADE_GRADE'),1)
            self.assertEqual(graded[1],early_sql+b'\n'+read(HERE/'ai_lite_rhai5_close_trade.sql').encode())
            with self.assertRaisesRegex(RuntimeError,'Workshop producer'):
                compose(lua,stronger,'closeTrade',False,48,base)
            with self.assertRaisesRegex(RuntimeError,'Workshop producer'):
                compose(lua,ready,'seller48',True,12,base)
            with self.assertRaisesRegex(RuntimeError,'Workshop producer'):
                compose(lua,stronger,'seller48',False,48,base)
            with self.assertRaisesRegex(RuntimeError,'outside'):
                compose(lua+b'drift',ready,'both',True,12,base)
            with self.assertRaisesRegex(RuntimeError,'outside'):
                compose(lua,ready+ready_producer_sql(12),'trait',True,12,base)

    def test_trait_comparison_follows_a_legal_seller_without_a_local_cue(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'replay'
            root.mkdir()
            (root.parent/'source.json').write_text(json.dumps(dict(original_ai=[2])))
            for name in ('control','trait','both'):
                arm=root/name
                arm.mkdir()
                inputs=dict(start=100,end=101,save='same',first_building=name,secondary=False,
                            source_script='base',script='cue' if name=='both' else 'base',
                            sql='ordinary' if name=='control' else 'list')
                (arm/'inputs.json').write_text(json.dumps(inputs))
                (arm/'result.json').write_text(json.dumps(dict(inputs=inputs)))
                (arm/'preference.json').write_text(json.dumps(dict(producers=[['MILL']])))
                (arm/'Lua.log').write_text(
                    'PlotInfo: CSC_BUILDING_COMPETITION_SAMPLE\t100\n'
                    'PlotInfo: CSC_BUILDING_COMPETITION\t100\t0\t12\tOBSERVER\tMILL\t-\t-\ttrue\t0\tfalse\n'
                    'PlotInfo: CSC_BUILDING_COMPETITION\t100\t2\t12\tCITY\tMILL\t-\t-\ttrue\t0\tfalse\n'
                    'PlotInfo: CSC_MILESTONE_SERVICE_END\t100\t0\t0\n')
                (arm/'AI_CityBuild.csv').write_text(
                    '100,2,CITY,,CONTRACT 8,SUBMITTED,,MILL,,120\n'
                    '100,2,PURCHASE,,,MILL,Build City Building,CONTRACT 8\n'
                    '100,2,PURCHASE,,,MILL,Build City Building,CONTRACT 9\n'
                    '100,3,PURCHASE,,,MILL,Build City Building,CONTRACT 8\n' if name!='control' else '')
                (arm/'City_BuildQueue.csv').write_text('100,CITY,4,MILL\n' if name=='both' else '')
            result=compare(root,('control','trait'))
            self.assertEqual(result['eligible_first_producers'],1)
            left,right=result['building_comparisons']
            self.assertEqual((left['submissions'],right['primary_turns']),([],0))
            self.assertEqual(right['submissions'],[dict(turn=100,value='120')])
            self.assertEqual(right['purchases'],[dict(turn=100,contract='CONTRACT 8')])
            result=compare(root,('trait','both'))
            self.assertEqual(result['building_comparisons'][1]['physical_queue'],[(100,'MILL')])

    def test_resume_requires_a_supplied_legal_foundation_and_live_partner(self):
        vm=LuaRuntime()
        vm.execute("""
            calls=0; requests=0; owner=2; material=1; legal=true
            servicePolicy={advanceChain=function() calls=calls+1 end,
                wantDistrict=function(_,_,_,name) assert(name=='Quarter');requests=requests+1 end}
            investments={[9]={{role='customer',stage=3,host=10}}}
            replacements={[11]=10}
            ExposedMembers={CSC_Adjacency={CanProduceItem=true}}
            canCityProduce=function(_,_,pid,cid,hash) assert(pid==2 and cid==29 and hash==99);return legal end
            local host={IsComplete=function()return not waiting end,IsPillaged=function()return damaged end,
                GetDistrictType=function()return 11 end,GetX=function()return 1 end,GetY=function()return 2 end}
            Cities={GetPlotPurchaseCity=function()return {GetOwner=function()return owner end,
                GetDistricts=function()return {GetDistrict=function()return host end}end} end}
            local quarter={IsComplete=function()return complete end,IsPillaged=function()return false end}
            function run(expected)
                local before=calls
                servicePolicy.advanceChain({GetID=function()return 29 end},{GetID=function()return 2 end},82,
                    {district={Index=9,Hash=99,DistrictType='Quarter'}},
                    {baseWorking=material,hosts={host,host}},quarter,{})
                assert(requests==expected and calls==before+1)
            end
        """)
        vm.execute((HERE/'ai_lite_rhai5_resume.lua').read_text())
        vm.execute("""
            run(1)
            complete=true;run(1);complete=false
            owner=3;run(1);owner=2
            legal=false;run(1);legal=true
            material=0;run(1);material=1
            waiting=true;run(1);waiting=false
            damaged=true;run(1);damaged=false
            run(2)
        """)

    def test_one_first_step_in_the_right_city_then_yield_to_closers(self):
        vm = LuaRuntime()
        vm.execute("""
            servicePolicy={
                advanceChain=function(_,_,_,_,_,_,s) s.readyProducer=previous end,
                readyBuyer=function(_,_,s) s.readyProducer=closer or s.readyProducer end}
            local seller={Index=1,Hash=101,BuildingType='Mill'}
            local other={Index=3,Hash=103,BuildingType='Alternative'}
            local buyer={Index=2,Hash=102,BuildingType='Customer'}
            investments={[10]={{role='producer',stage=2,building=seller},
                {role='producer',stage=2,building=other},{role='customer',stage=2,building=buyer,host=20}}}
            replacements={[21]=20};baseBuilding={[2]=7};sellerForBuyer={[7]={[1]=true}}
            ExposedMembers={CSC_Adjacency={CanProduceItem=true}}
            local source={GetID=function()return 41 end,GetX=function()return 5 end,GetY=function()return 10 end,
                GetBuildings=function()return {HasBuilding=function()return made end}end}
            local host={IsComplete=function()return not unfinished end,IsPillaged=function()return damaged end,
                GetX=function()return 6 end,GetY=function()return 10 end,GetDistrictType=function()return 21 end}
            local partner={GetID=function()return 42 end,GetOwner=function()return owner end,
                GetDistricts=function()return {GetDistrict=function()return host end}end,
                GetBuildings=function()return {HasBuilding=function()return bought end}end}
            Map={GetPlot=function()return {GetIndex=function()return 9 end}end}
            Cities={GetPlotPurchaseCity=function()return partner end}
            canCityProduce=function(_,_,pid,cid,hash)
                assert(pid==4 and ((cid==41 and hash==101) or (cid==42 and hash==102)))
                return hash~=locked
            end
            owner=4
            function offer(working)
                local s={}
                servicePolicy.advanceChain(source,{GetID=function()return 4 end},81,{district={Index=10}},
                    {baseWorking=working,hosts={host}},host,s)
                servicePolicy.readyBuyer(source,4,s)
                return s.readyProducer and s.readyProducer.building
            end
        """)
        vm.execute((HERE/'ai_lite_rhai5_first_building.lua').read_text())
        vm.execute("""
            assert(offer(1)=='Mill' and offer(0)==nil)
            owner=3;assert(offer(1)==nil);owner=4
            locked=101;assert(offer(1)==nil);locked=102;assert(offer(1)==nil);locked=nil
            made=true;assert(offer(1)==nil);made=false
            bought=true;assert(offer(1)==nil);bought=false
            unfinished=true;assert(offer(1)==nil);unfinished=false
            damaged=true;assert(offer(1)==nil);damaged=false
            previous={building='Prerequisite'};assert(offer(1)=='Prerequisite');previous=nil
            closer={building='Customer'};assert(offer(1)=='Customer')
        """)

    def test_control_unchanged_and_trait_deduplicated_across_industries(self):
        sql=b'-- baseline'
        script=(HERE/'ai_lite_city_building_value.lua').read_text().encode()
        self.assertEqual(opening_policy(script,sql,'control'),(script,sql))
        seller,plain=opening_policy(script,sql,'seller')
        untouched,direct=opening_policy(script,sql,'trait')
        self.assertEqual((untouched,plain),(script,sql))
        self.assertEqual(opening_policy(script,sql,'both'),(seller,direct))
        db=sqlite3.connect(':memory:')
        db.executescript("""
            CREATE TABLE AiListTypes(ListType);
            CREATE TABLE AiLists(ListType,LeaderType,System);
            CREATE TABLE AiFavoredItems(ListType,Item,Favored,Value);
            CREATE TABLE CSC_AI_LightInvestments(BuildingType,Role,Stage);
            INSERT INTO CSC_AI_LightInvestments VALUES
                ('Mill','producer',2),('Mill','producer',2),('Workshop','producer',2),
                ('Granary','customer',2),('Bakery','producer',3);
        """)
        db.executescript(direct.decode())
        self.assertEqual(db.execute('SELECT Item FROM AiFavoredItems ORDER BY 1').fetchall(),
                         [('Mill',),('Workshop',)])
        db.execute('DELETE FROM AiFavoredItems')
        db.executescript(opening_policy(script,sql,'trait3')[1].decode())
        self.assertEqual(db.execute('SELECT Item FROM AiFavoredItems').fetchall(),[('Bakery',)])
