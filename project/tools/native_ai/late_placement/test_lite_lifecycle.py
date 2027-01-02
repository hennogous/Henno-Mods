"""Small game-state fixtures for the actual shared Lite survey and selector."""
import sqlite3
import unittest
from pathlib import Path

from lupa.lua51 import LuaRuntime


MOD = Path(__file__).resolve().parents[4] / 'Civ Supply Chains'
LUA = (MOD / 'Lua_UI/AI/CSC_AI_Lite.lua').read_text(encoding='utf8')
SQL = (MOD / 'Data/CSC_Q_ALL_AI_Lite.sql').read_text(encoding='utf8')


def section(start, stop):
    a = LUA.index(start)
    return LUA[a:LUA.index(stop, a + 1)]


# Isolated publishers have no game database. Run their real property
# writer in legacy mode. test_lite_site_gates supplies generated SQL codes.
SITE_GATES = 'local GameInfo=GameInfo or {}\n' + section(
    'local siteGates = {}', '\ndo\n-- The map supplies sites.')


class LiteLifecycle(unittest.TestCase):
    def test_investments_share_one_supplier_read_and_respect_stage_and_owner(self):
        LuaRuntime().execute("""
            local function value(x)return function()return x end end
            local stock={HasBuilding=function(_,id)return id==1 end}
            local home={GetID=value(3),GetBuildings=value(stock)}
            local buyer={GetID=value(8),GetOwner=value(2)}
            local Map={}
            local PlayersVisibility={[2]={IsRevealed=value(true)}}
            local player={GetID=value(2)}
            local Cities={GetPlotPurchaseCity=value(buyer)}
            local replacements={[14]=4}
            local ExposedMembers={CSC_Adjacency={CanProduceItem=true}}
            local profile={district={Hash=7,Index=7,DistrictType='Q'}}
            local investments={[7]={}}
            local builder='BUILDER'
            local function hasLocalWorker()return false end
            local function row(i,role,stage)
                investments[7][i]={building={Index=i,Hash=i,BuildingType='I'..i},
                                   role=role,stage=stage,host=stage}
            end
            row(1,'producer',2);row(2,'producer',3);row(3,'producer',4)
            row(4,'customer',3);row(5,'customer',4)
            local asked,queries
            local function request(p,c,t,k)
                assert(not asked[k])
                asked[k]=c:GetID()
            end
            local servicePolicy={wantDistrict=request}
            local function canCityProduce(_,s,p,c,k)
                assert(not queries[k])
                queries[k]=c
                return k~=1
            end
            local function unlockProducer()error('producer already exists or is legal')end
        """ + section('function servicePolicy.requestInvestments(', '-- AI Lite can describe several') + """
            local ring={base=0,baseWorking=0,spec=0,specWorking=0,
                        hosts={{GetDistrictType=value(3)},{GetDistrictType=value(14)}}}
            local function run(d)
                asked,queries={},{}
                servicePolicy.requestInvestments(home,player,99,profile,ring,d,{}, {GetX=value(1),GetY=value(1)})
            end
            run(true);assert(not next(queries) and not next(asked))
            ring.base=1;ring.baseJob=true
            run(nil);assert(asked.Q==3 and not asked.I4 and not queries[1])
            run(true);assert(asked.I4==8 and asked.I2==3 and asked.BUILDER==3 and not queries[3])
            ring.baseWorking=1;ring.spec=1;ring.specJob=true
            run(true);assert(asked.BUILDER==3 and not asked.I3 and not asked.I5)
            ring.specWorking=1
            run(true);assert(not asked.BUILDER and asked.I3==3 and asked.I5==8 and queries[5]==8)
            -- Both hosts are distant. Only the Stage 3 buyer gets a request,
            -- and only while the buyer's city has the established Governor.
            local sites=ring.hosts
            ring.hosts={}
            for _,plot in ipairs(sites)do
                plot.GetX=value(3);plot.GetY=value(1);plot.GetOwner=value(2)
            end
            Map.GetPlotXYWithRangeCheck=function(_,_,dx,dy)if dy==0 then return sites[dx]end end
            Map.GetPlotDistance=value(2)
            buyer.GetProperty=function(_,key)assert(key=='CSC_REGIONAL_MARKETS');return 1 end
            run(true);assert(asked.I4==8 and not asked.I5)
            run(nil);assert(not asked.Q and not asked.I4)
            buyer.GetProperty=value(0)
            run(true);assert(not asked.I4 and not asked.I5)
        """)

    def test_only_standalone_filters_new_coast_plans_on_lakes(self):
        trial=LuaRuntime().execute("""
            return function(workshop)
            local GameInfo={Districts=function()
                local rows={{Index=7,Coast=1},{Index=12,Coast=true},{Index=5,Coast=0}}
                return function()return table.remove(rows,1)end
            end}
        """ + section('local function flag(value)', 'local function canCityProduce(') + """
            local lake,allowed,reads=true,true,0
            local plot={CanHaveDistrict=function(_,d,p,c)
                assert(p==3 and c==9);reads=reads+1;return allowed
            end,IsLake=function()assert(allowed);return lake end}
            local site={plot=plot}
            local keep=workshop==1
            assert(canSiteHost(site,7,3,9)==keep)
            assert(canSiteHost(site,7,3,9)==keep and reads==1)
            assert(canPlanPlot(plot,12,3,9)==keep)
            assert(canPlanPlot(plot,5,3,9))
            lake=false
            assert(canSiteHost({plot=plot},7,3,9) and canPlanPlot(plot,12,3,9))
            allowed=false
            assert(not canPlanPlot(plot,7,3,9))
            end
        """)
        trial(0)
        trial(1)

    def test_building_refresh_yields_to_pending_placement_and_preserves_review_age(self):
        LuaRuntime().execute("""
            local props={last=41}
            local city={GetProperty=function(_,k)return props[k]end,
                GetID=function()return 7 end,
                SetProperty=function()error('spatial review age changed')end}
            local patternKey='bundle'
            local ordered={{district={Index=10}},{district={Index=12}}}
            local steps={}
            local function print()end
            local function reviewIndustry(c,pid,t,i,profile,s)
                assert(c==city and t==45 and pid==2 and s.visibleResources and s.links)
                steps[#steps+1]=i
            end
            local servicePolicy={
                readBuildingPlan=function()steps[#steps+1]='read' end,
                selectBuildings=function()steps[#steps+1]='select' end,
                finishBuildings=function()steps[#steps+1]='finish' end}
        """ + section('local function reviewBuildings(', 'local function singlePlayer()') + """
            for _,key in ipairs({'CSC_AI_LITE_EXCHANGE_owner','bundleCOUNT','CSC_AI_LIGHT_CUSTOMER_HASH'}) do
                props[key]=2
                assert(not reviewBuildings(city,city,2,45) and #steps==0)
                props[key]=nil
            end
            assert(reviewBuildings(city,city,2,45))
            assert(table.concat(steps,',')=='read,10,12,select,finish')
        """)

    def test_growth_uses_real_capacity_and_preserves_preparation(self):
        LuaRuntime().execute("""
            local workshop=0
            local cap={used=1,allowed=2,population=4}
            local values={}
            local c={GetProperty=function(_,k)return values[k]end,
                     SetProperty=function(_,k,v)values[k]=v end}
            local CityManager={GetCity=function()return c end}
            local GameInfo={GlobalParameters={DISTRICT_POPULATION_REQUIRED_PER={Value='3'}}}
            local ExposedMembers={CSC_Adjacency={GetDistrictCapacity=function()return cap end}}
            local function eligibleSeat()return true end
            local reasons={}
            local function wakeCity(_,why)reasons[#reasons+1]=why end
        """ + section('local function populationChanged(', '-- Firaxis supplies') + """
            populationChanged(1,2)
            cap.population=5; populationChanged(1,2)
            assert(#reasons==1)
            cap.population=6; cap.used=2; populationChanged(1,2)
            assert(reasons[2]=='before_slot')
            cap.population=7; cap.allowed=3; populationChanged(1,2)
            assert(reasons[3]=='population_with_open_slot')
            cap.population=8; populationChanged(1,2); assert(#reasons==3)
            workshop=1; populationChanged(1,2); assert(#reasons==4)
        """)

    def test_map_events_override_coalesced_building_work_in_either_order(self):
        LuaRuntime().execute("""
            local workshop,lastReview,reviewInterval=0,'last',12
            local Game={GetCurrentGameTurn=function()return 50 end}
            local props={}
            local city={GetOwner=function()return 1 end,GetID=function()return 8 end,
                GetProperty=function(_,k)return props[k]end,SetProperty=function(_,k,v)props[k]=v end}
        """ + section('local function wakeCity(', 'function servicePolicy.wakeDisplacedExchange') + """
            props.last=48
            wakeCity(city,'mapped_building');assert(props.last==48)
            wakeCity(city,'supplier_state');assert(props.last==38)
            wakeCity(city,'neighbor_building');assert(props.last==38)
            assert(props.CSC_AI_LITE_URGENT_1==50)
            props.last=48
            wakeCity(city,'mapped_building_queue');assert(props.last==38)
            props.last=48;workshop=1
            wakeCity(city,'mapped_building');assert(props.last==38)
        """)

    def test_customer_first_probe_releases_on_supply_capacity_or_loss_of_cue(self):
        from lite_customer_first import build
        both,customer=[build(LUA.encode(),flag) for flag in (False,True)]
        self.assertEqual(both.replace(b'local hold=false', b'local hold=true'),customer)
        for script in (both,customer):
            LuaRuntime().compile(script)
        probe=Path(__file__).with_name('lite_customer_first.lua').read_text(encoding='utf8')
        LuaRuntime().execute("""
            local buyerByHost={[4]={[8]={}}}
            local replacements={[9]=8}
            local function operatingBuyer(p,rows)return rows and 12 or 0 end
        """ + probe + """
            local pair={quarter=4,step='layout',source=12,host=8,target=13}
            local ring={baseWorking=0,baseJob=true,hosts={}}
            local cap={used=1,allowed=1}
            local snap={actualCustomer={host=8,plot=13},customerCapacity=cap,
                        chosenExchange=pair,supplierRings={[4]={[12]=ring}}}
            local function check() return customerFirstWindow({},3,snap,{[4]=12}) end
            assert(check()==pair)
            cap.allowed=2; assert(check()==pair)
            cap.allowed=3; assert(not check())
            cap.allowed=1
            ring.baseWorking=1; assert(not check())
            ring.baseWorking=0; ring.baseJob=false; assert(not check())
            ring.baseJob=true; snap.actualCustomer.plot=14; assert(not check())
            snap.actualCustomer.plot=13; pair.step='quarter'; assert(not check())
            pair.step='layout'; assert(check()==pair)
            ring.hosts={{GetDistrictType=function()return 9 end}}; assert(not check())
        """)

    def test_only_local_ordinary_buyer_parents_receive_preparation_rules(self):
        begin=SQL.index('CREATE TEMP TABLE CSC_AI_PairedInvestments')
        end=SQL.index('DROP TABLE CSC_AI_LiteClosingRules;',begin)
        with sqlite3.connect(':memory:') as db:
            db.executescript("""
                CREATE TABLE CSC_AI_LightInvestments(BuildingType,DistrictType,Role,Stage);
                CREATE TABLE CSC_AI_LiteProfile(Workshop);
                INSERT INTO CSC_AI_LiteProfile VALUES (0);
                CREATE TABLE BuildingPrereqs(Building,PrereqBuilding);
                CREATE TABLE BuildingReplaces(CivUniqueBuildingType,ReplacesBuildingType);
                CREATE TABLE DistrictReplaces(CivUniqueDistrictType,ReplacesDistrictType);
                CREATE TABLE Buildings(BuildingType,PrereqDistrict,IsWonder,MustPurchase);
                CREATE TABLE Requirements(RequirementId PRIMARY KEY,RequirementType,Inverse);
                CREATE TABLE RequirementArguments(RequirementId,Name,Value);
                CREATE TABLE RequirementSets(RequirementSetId PRIMARY KEY,RequirementSetType);
                CREATE TABLE RequirementSetRequirements(RequirementSetId,RequirementId);
                CREATE TABLE Modifiers(ModifierId PRIMARY KEY,ModifierType,OwnerRequirementSetId);
                CREATE TABLE ModifierArguments(ModifierId,Name,Value,PRIMARY KEY(ModifierId,Name));
                INSERT INTO CSC_AI_LightInvestments VALUES
                    ('Temple','Site','customer',3),('Temple','Site','customer',3),
                    ('Late','Site','customer',4),('Mill','Quarter','producer',2);
                INSERT INTO BuildingPrereqs VALUES ('Temple','Shrine'),('Temple','Foreign'),
                    ('Temple','Faith'),('Temple','Wonder'),('Late','Other'),('Mill','Marker');
                INSERT INTO BuildingReplaces VALUES ('Special','Shrine');
                INSERT INTO DistrictReplaces VALUES ('Unique','Site');
                INSERT INTO Buildings VALUES ('Shrine','Site',0,0),('Special','Unique',0,0),
                    ('Foreign','Other',0,0),('Faith','Site',0,1),('Wonder','Site',1,0),
                    ('Other','Site',0,0),('Marker','Quarter',0,0);
            """)
            db.executescript(SQL[begin:end])
            self.assertEqual(sorted(db.execute('SELECT * FROM CSC_AI_LiteBuyerSteps')),
                             [('Late','Other'),('Temple','Shrine'),('Temple','Special')])
            self.assertEqual(sorted(db.execute("""SELECT ModifierId,Value FROM ModifierArguments
                WHERE Name='Amount' AND (ModifierId LIKE '%Other' OR ModifierId LIKE '%Late')""")),
                [('CSC_AI_CLOSE_Late','96'),('CSC_AI_READY_Late','48'),('CSC_AI_READY_Other','48')])
            self.assertEqual(sorted(db.execute("""SELECT ModifierId,Value FROM ModifierArguments
                WHERE Name='Amount' AND (ModifierId LIKE '%Shrine' OR ModifierId LIKE '%Special')""")),
                [('CSC_AI_READY_Shrine','48'),('CSC_AI_READY_Special','48')])

    def test_quarter_layout_credits_a_real_customer_footprint_and_retires_weak_second_cues(self):
        LuaRuntime().execute("""
            local servicePolicy={nativeDistrictType=function(_,d)return d.Index==12 end}
            local profiles={[5]={},[6]={}}
            local replacements={[12]=2}
            local partners={[5]={[7]=true}}
            local serviceHosts={[5]={[2]=3,[4]=4}}
            local workshop,lake=0,false
            local districts={{Index=2},{Index=4},{Index=12,Coast=1}}
            local GameInfo={Districts=function()
                local i=0;return function()i=i+1;return districts[i] end end}
            local second,hasHost,range,legal,calls=false,false,2,true,0
            local city={GetDistricts=function()
                return {HasDistrict=function(_,i)return i==6 and second or i==12 and hasHost end} end,
                GetID=function()return 4 end,GetX=function()return 0 end,GetY=function()return 0 end,
                GetOwner=function()return 1 end}
            local Cities={GetPlotPurchaseCity=function()return city end}
            local Map={GetPlotDistance=function()return range end}
            local tile={GetIndex=function()return 15 end,GetX=function()return 2 end,IsLake=function()return lake end,
                GetY=function()return 1 end,CanHaveDistrict=function(_,ix,pid,cid)
                    assert(ix==12 and pid==1 and cid==4);calls=calls+1;return legal end}
            local profile={district={Index=5},customers={[1]=true}}
            local function grade(host,tiles,base,spec,snapshot)
                local item={baseCount=base or 1,hasSpecialty=spec,partnerValue=0,
                    geometry={districts=host,openOwned=tiles}}
                servicePolicy.gradeQuarterLayout(item,profile,1,city,snapshot or {})
                return item.partnerValue,item.skipLayoutCue or false
            end
        """ + section('local function flag(value)', '-- Candidate records belong')
            + section('function servicePolicy.missingDistrict(', 'function servicePolicy.canPlanDistrict(')
            + section('-- Before founding a Quarter,', 'local patternIds=') + """
            local value,skip=grade({},{});assert(value==0 and not skip)
            second=true
            value,skip=grade({},{});assert(value==0 and skip)
            for _,host in ipairs({1,7,12}) do
                value,skip=grade({host},{});assert(value==16 and not skip)
            end
            local snapshot={}
            assert(grade({},{tile},1,false,snapshot)==16)
            assert(grade({},{tile},1,false,snapshot)==16 and calls==1)
            workshop=0
            assert(grade({},{tile},1,true,snapshot)==24 and calls==1)
            assert(grade({1,7},{tile},1,true,snapshot)==24)
            assert(grade({},{},1,true)==0)
            workshop=1
            assert(grade({1},{},1,true)==16)
            legal=false
            value,skip=grade({},{tile});assert(value==0 and skip and calls==2)
            legal=true;hasHost=true
            value,skip=grade({},{tile});assert(value==0 and skip and calls==2)
            hasHost=false;range=4
            value,skip=grade({},{tile});assert(value==0 and skip and calls==2)
            value,skip=grade({},{},2);assert(not skip)
            value,skip=grade({},{},1,true);assert(not skip)
            workshop=0;range=2;lake=true
            value,skip=grade({},{tile});assert(value==0 and skip)
            value,skip=grade({12},{tile});assert(value==16 and not skip)
        """)

    def test_completed_owned_wonder_prepares_the_correct_seller(self):
        LuaRuntime().execute("""
            local producer={Index=3,Hash=3,BuildingType='ARTIST'}
            local venues={[2]={[6]=producer}}
            local producerChoices={[2]={[3]=producer}}
            local prerequisites={}
            local city={GetID=function()return 7 end,GetBuildings=function()return {} end}
            local function canCityProduce(_,_,_,_,id)return id==3 end
            local owner,complete,already=1,false,false
            local function operating()return already end
            local plot={GetIndex=function()return 71 end,GetX=function()return 1 end,GetY=function()return 2 end}
            local host={GetOwner=function()return owner end,GetIndex=function()return 72 end,
                GetWonderType=function()return 6 end,IsWonderComplete=function()return complete end}
            local Map={GetAdjacentPlot=function(x,y,d) if d==2 then return host end end}
        """ + section('    -- The city can pursue another spatial layout', 'local function sourceReady(') + """
            local function plan()
                local snapshot={}
                inspectVenues(city,1,{},snapshot,plot,2)
                return buildingSlots(snapshot)
            end
            assert(not plan())
            complete=true
            assert(plan().name=='ARTIST' and plan().band==4 and plan().target==72)
            owner=2;assert(not plan())
            owner=1;already=true;assert(not plan())
        """)

    def test_stage_three_pair_prepares_the_next_legal_step_and_then_closes(self):
        LuaRuntime().execute("""
            local function item(id,name)return {Index=id,Hash=id,BuildingType=name} end
            local workshop,tailor,temple=item(1,'WORKSHOP'),item(2,'TAILOR'),item(3,'TEMPLE')
            local shrine=item(4,'SHRINE')
            local link={seller=tailor,buyer=temple,stage=3,paired=true,producers={[1]=workshop}}
            local prerequisites={[2]={1}}
            local legal,owned,damaged={},{},{}
            local function canCityProduce(_,_,_,_,id)return legal[id] end
            local function operating(_,building)return owned[building.Index] and not damaged[building.Index] end
            local function city(id)
                return {GetID=function()return id end,GetBuildings=function()
                    return {HasBuilding=function(_,i)return owned[i] end} end}
            end
            local source,buyer=city(1),city(2)
            local function plot(ix)return {GetIndex=function()return ix end} end
        """ + section('    -- The city can pursue another spatial layout', 'local function sourceReady(') + """
            local function inspect(c,complete,hostReady,ring)
                local s={}
                inspectPair(c,1,{},s,source,plot(40),complete,buyer,plot(41),{link},hostReady~=false,ring)
                return buildingSlots(s)
            end
            legal[1]=true;legal[3]=true
            assert(inspect(source,true).name=='WORKSHOP')
            assert(inspect(buyer,true).name=='TEMPLE')
            assert(not inspect(buyer,false))
            legal[1]=false
            assert(not inspect(buyer,true))
            owned[1]=true;legal[2]=true
            assert(inspect(source,true).name=='TAILOR')
            owned[2]=true
            assert(inspect(buyer,true).band==4)
            damaged[2]=true
            assert(not inspect(buyer,true))
            owned[2]=false;owned[3]=true
            local direct=inspect(source,true)
            assert(direct.name=='TAILOR' and direct.band==4)
            link.stage=4
            assert(not inspect(source,true,true,{specWorking=0}))
            assert(inspect(source,true,true,{specWorking=1}).band==4)
            owned[3]=false;owned[2]=true;damaged[2]=false
            assert(not inspect(buyer,true,true,{specWorking=0}))
            assert(inspect(buyer,true,true,{specWorking=1}).band==4)
            link.stage=3;owned[2]=false
            owned[3]=false;legal[3]=false
            assert(not inspect(source,true))

            -- An eligible parent lets both owners start. Never promote
            -- the parent at closing strength even with an active seller.
            link.parents={shrine};link.service=true;legal[4]=true
            assert(inspect(source,true).name=='TAILOR')
            assert(inspect(buyer,true).name=='SHRINE' and inspect(buyer,true).band==2)
            assert(inspect(source,true,false).band==1 and not inspect(buyer,true,false))
            assert(inspect(buyer,false).band==1 and not inspect(source,false))
            owned[2]=true;damaged[2]=false
            assert(inspect(buyer,true).band==3)
            owned[4]=true
            assert(not inspect(buyer,true))
            legal[3]=true
            assert(inspect(buyer,true).name=='TEMPLE' and inspect(buyer,true).band==4)
            damaged[2]=true;assert(not inspect(buyer,true))
        """)

    def test_neighboring_customer_resolves_its_host_to_a_plot(self):
        # A district handle carries an ID and coordinates but has no plot
        # index. Use the actual survey and pair reader through slot selection.
        LuaRuntime().execute("""
            local function item(ix,name)return {Index=ix, Hash=ix, BuildingType=name} end
            local seller,buyer=item(1,'TAILOR'),item(2,'TEMPLE')
            local byHost={[3]={[7]={{seller=seller,buyer=buyer,stage=3,paired=true}}}}
            local pairedHosts,replacements,profiles={[3]=true},{},{[7]={}}
            local function yes()return true end
            local function no()return false end
            local function one()return 1 end
            local function two()return 2 end
            local function three()return 3 end
            local function seven()return 7 end
            local function hostPlot()return 41 end
            local function sellerPlot()return 40 end
            local host={GetType=three,GetID=three,GetX=two,GetY=two,IsComplete=yes,IsPillaged=no}
            local district={GetX=one,GetY=two,IsComplete=yes,IsPillaged=no}
            local q={GetIndex=sellerPlot,GetX=one,GetY=two,GetOwner=one,GetDistrictType=seven}
            local h={GetIndex=hostPlot}
            local source={GetID=one,GetOwner=one,
                GetBuildings=function()return {HasBuilding=yes,IsPillaged=no,GetBuildingLocation=sellerPlot} end,
                GetDistricts=function()return {GetDistrict=function()return district end} end}
            local city={GetID=two,GetBuildings=function()return {HasBuilding=no} end,
                GetDistricts=function()return {GetNumDistricts=one,GetDistrictByIndex=function()return host end} end}
            local Cities={GetPlotPurchaseCity=function(plot)assert(plot==q);return source end}
            local Map={GetPlot=function(x,y)assert(x==2 and y==2);return h end,
                GetAdjacentPlot=function(x,y,dir)if dir==0 then return q end end}
            local ExposedMembers={CSC_Adjacency={CanProduceItem=yes}}
            local function inspectRing()return {baseWorking=1} end
            local canCityProduce=yes
            local prerequisites={}
        """ + section('    local function operating(stock,item,plot)', '    function servicePolicy.offerLocalTrades(')
            + section('    local function neighboringSellers(', '    -- Saved attachments stay bound') + """
            local survey={}
            neighboringSellers(city,1,survey)
            local picked=buildingSlots(survey)
            assert(picked.name=='TEMPLE' and picked.band==4)
            h=nil
            survey={}
            neighboringSellers(city,1,survey)
            assert(not buildingSlots(survey))
        """)

    def test_multiple_receivers_retain_the_handoff_without_stacking(self):
        LuaRuntime().execute("""
            local sourceKey,targetKey='source','target'
        """ + section('    -- The city can pursue another spatial layout', '    -- For a supplied exchange,') + """
            local center={GetProperty=function(o,k)return o[k]end,SetProperty=function(o,k,v)o[k]=v end}
            local bakery,shop={BuildingType='BAKERY'},{BuildingType='SHOP'}
            local service={service=true,stage=3}
            local ordinary={service=false,stage=3}
            local function choose(old)
                local s={buildingSource=center.source,buildingTarget=center.target,priorExchange=old}
                offer(s,bakery,4,service,15,20,20)
                offer(s,bakery,4,service,15,20,20)
                offer(s,shop,4,service,8,7,7)
                return s
            end
            local s=choose({source=8,target=7})
            assert(buildingSlots(s).name=='SHOP')
            offer(s,bakery,4,service,15,30,30)
            local a,b=buildingSlots(s)
            assert(a.name=='BAKERY' and a.services==2 and a.partners==2 and b.name=='SHOP')
            remember(center,a.source,a.target)
            s=choose()
            assert(buildingSlots(s).name=='BAKERY')
            s={buildingSource=15,buildingTarget=20}
            offer(s,shop,2,service,8,7,7)
            offer(s,bakery,4,ordinary,15,20,20)
            assert(buildingSlots(s).name=='BAKERY')
            remember(center,nil,nil)
            assert(not center.source and not center.target and not buildingSlots({}))
        """)

    def test_shared_site_uses_only_tied_supplied_customers_with_headroom(self):
        # Exercise the shipped search and clue maths together. Both sites
        # have the same single clue, so isolation is impossible.
        check=LuaRuntime().execute("""
            local traceLite=true
            local workshop,servicePolicy=0,{}
            local name='CSC_AI_SERVICE_SITE_WEIGHTED_HUB__P_A_AT_1'
            local patternIds={[name]=name}
            local DB={MakeHash=function(id)return id end}
            local GameInfo={Districts=function()
                local hosts={{Index=3,DistrictType='HUB'}}
                return function() return table.remove(hosts,1) end
            end}
            local replacements={}
            local city={GetID=function()return 2 end,
                GetDistricts=function()return {HasDistrict=function()return false end} end,
                GetProperty=function()end,SetProperty=function()end}
            local function canCityProduce()return true end
            local function canSiteHost()return true end
            local function openCustomerSite(site,_,_,reservations)
                return not site.resource and not reservations[site.index]
            end
            local function siteAllowance(plot)return plot.room end
            local Game={GetCurrentGameTurn=function()return 12 end}
            local function print()end
        """ + section('local ordinaryYields=', 'local function joinsPreservedQuarter(') +
            section('    function servicePolicy.saleCoversGap(', '    function servicePolicy.finishBuildings(') +
            section('function servicePolicy.sharedCustomerSite(', '-- Clear the previous bundle') +
            section('local function solveCustomerPattern(', 'local function makeWeightedCustomerSolver(') +
            'local function makeWeightedCustomerSolver()return nil,0,0 end\n' +
            section('local function followsCursor(', 'local function customerPatternPlan(') + """
            return function(mode)
                local function site(index,count)
                    return {index=index,plot={room=1},geometry={index=index,known=true,
                        unknown=0,clues={A=count}}}
                end
                local a,b=site(10,1),site(11,1)
                local snap={candidates={a,b},frontier={},coastalFrontier={}}
                local targets={[10]=6,[11]=6}
                local reserved={}
                local pair=mode=='paired' or mode=='paired_quiet'
                traceLite=mode~='paired_quiet'
                if pair then
                    a.geometry.clues.A=2
                    snap.links={[3]={[10]={working=true,source=7},[11]={working=true,source=7}}}
                end
                if mode=='frontier' then snap.candidates[2]=nil;snap.frontier[1]=b end
                if mode=='deposit' then b.resource=true end
                if mode=='reserved' then reserved[11]=true end
                if mode=='fog' then b.geometry.known=false;b.geometry.unknown=1 end
                if mode=='early' then targets[10]=5;targets[11]=5 end
                if mode=='unrelated' then targets[11]=nil end
                if mode=='limit' then b.plot.room=0 end
                if mode=='excess' then b.geometry.clues.A=2 end
                if mode=='stronger' then targets[11]=nil end
                local faith=mode=='holy_site'
                if mode=='trace' or mode=='quiet' or faith then
                    traceLite=mode~='quiet'
                    targets[11]=nil
                    snap.focus={host=3,target=10,step='customer'}
                end
                local ui={GetDistrictAdjacency=function(_,_,index)
                    if mode=='missing' and index==11 then return end
                    local y={}
                    for _,key in ipairs(ordinaryYields) do y[key]=0 end
                    if pair then y.YIELD_GOLD=1 end
                    -- Civ's preview already includes terrain, features and
                    -- civilization-specific modifiers. A private clue must
                    -- never disguise a stronger natural Faith alternative.
                    if faith then
                        y.YIELD_FAITH=index==10 and 3 or 4
                        y.YIELD_CSC_AI_CUSTOMER_SITE=index==10 and 2 or 0
                    end
                    if index==11 then
                        if mode=='weaker' then y.YIELD_GOLD=-1 end
                        if mode=='stronger' or mode=='different' then y.YIELD_GOLD=1 end
                        if mode=='trace' or mode=='quiet' then y.YIELD_GOLD=1 end
                        if mode=='different' then y.YIELD_FOOD=-1 end
                    end
                    return {available=true,plotDistrict=-1,yields=y}
                end}
                local best=searchCustomerSites(city,1,snap,{[3]=targets},reserved,ui)
                if mode=='trace' or mode=='quiet' or faith then
                    assert(not best)
                    return snap.customerBlock,snap.customerRival
                end
                if pair then return best.target,best.pattern.weight,best.pattern.sharedSite,best.confident end
                if best then return best.target,best.pattern.gain,best.pattern.peers[1] end
            end
        """)
        self.assertEqual(check('tie'),(10,1,11))
        self.assertEqual(check('paired'),(10,6,11,False))
        self.assertEqual(check('paired_quiet'),(10,6,11,False))
        self.assertEqual(check('trace'),('stronger_site',11))
        self.assertEqual(check('holy_site'),('stronger_site',11))
        self.assertEqual(check('quiet'),(None,None))
        for case in ('frontier','deposit','reserved','fog','early','unrelated','limit',
                     'excess','stronger','weaker','different','missing'):
            with self.subTest(case=case):
                self.assertIsNone(check(case))

    def test_failed_customer_search_gives_another_district_and_plot_a_turn(self):
        LuaRuntime().execute("""
            local hosts={{Index=3,DistrictType='HUB'},{Index=7,DistrictType='HARBOR'}}
            local GameInfo={Districts=function()
                local i=0
                return function() i=i+1;return hosts[i] end
            end}
            local replacements={}
            local properties={}
            local function cityHandle()
                return {GetID=function()return 2 end,
                    GetDistricts=function()return {HasDistrict=function()return false end} end,
                    GetProperty=function(_,k)return properties[k] end,
                    SetProperty=function(_,k,v)properties[k]=v end}
            end
            local function canCityProduce()return true end
            local function canSiteHost()return true end
            local function openCustomerSite()return true end
            local function siteAllowance()return 1 end
            local function ordinaryAdjacency()return 2 end
            local function noWorse()return true,false end
            local calls=0
            local function solveCustomerPattern(rows,t)
                calls=calls+1
                if t.site.index==11 then return {terms={{}}} end
            end
            local function makeWeightedCustomerSolver()return nil,0,0 end
            local Game={GetCurrentGameTurn=function()return 12 end}
            local function print()end
            local desired={[3]={[10]=6,[11]=6},[7]={[10]=6,[11]=6}}
            local snapshot={candidates={},frontier={},coastalFrontier={}}
            for _,index in ipairs({10,11}) do
                table.insert(snapshot.candidates,{index=index,geometry={index=index,known=true}})
            end
        """ + section('local function followsCursor(', 'local function customerPatternPlan(') + """
            local function review(owner)
                calls=0
                local best,searched=searchCustomerSites(cityHandle(),owner,snapshot,desired,{}, {})
                assert(searched and calls==1)
                return best
            end
            assert(not review(1) and properties.CSC_AI_LITE_CUSTOMER_RETRY_1_HOST==3)
            assert(not review(1) and properties.CSC_AI_LITE_CUSTOMER_RETRY_1_HOST==7)
            local best=review(1); assert(best.host.Index==3 and best.target==11)
            assert(review(1).target==11)
            assert(not review(2) and properties.CSC_AI_LITE_CUSTOMER_RETRY_2_HOST==3)
            -- The first focused review can fall back to another plot.
            -- The failed plot must regain its turn after a geography
            -- change, even if the second plot still has a safe clue.
            desired[7]=nil
            snapshot.focus={host=3,target=10}
            assert(review(2).target==11)
            assert(not properties.CSC_AI_LITE_CUSTOMER_RETRY_2_HOST)
            assert(not properties.CSC_AI_LITE_CUSTOMER_RETRY_2_3)
            solveCustomerPattern=function(rows,t)calls=calls+1;return {terms={{}}}end
            assert(review(2).target==10)
            solveCustomerPattern=function()calls=calls+1 end
            snapshot.focus=nil
            -- The same host can be the sole legal option. Earlier failed
            -- plots remain legal when we wrap after higher plot indices.
            desired[7]=nil; desired[3][11]=nil
            assert(not review(1) and properties.CSC_AI_LITE_CUSTOMER_RETRY_1_3==10)
        """)

    def test_a_usable_backup_outranks_two_deposits_with_only_one_legal_job(self):
        LuaRuntime().execute("""
            local servicePolicy={partnerValue=function()return 0 end}
            local validHosts,stageThreeHostRank={[1]={[8]={[6]=true}}},{}
            local plot={GetImprovementType=function()return -1 end}
            local raw={id=8,plot=plot}
            local profile={district={Index=1},resources={[8]=true}}
            local ring={baseWorking=0,baseJobs=1}
            local calls=0
            local function inspectRing(p,q,pid,snapshot,jobs)
                assert(p==plot and q==profile and jobs)
                calls=calls+1
                return ring
            end
        """ + section('local function supplyValue(', 'local prerequisites={}') + """
            local function score(...)
                return supplyValue({plot=plot},profile,{materials={...},districts={}},1,{})
            end
            workshop=0
            assert(score(raw)==0 and calls==0)
            assert(score(raw,raw)==12 and calls==1)
            ring.baseJobs=2
            assert(score(raw,raw)==20)
            ring.baseWorking=1;ring.baseJobs=1
            assert(score(raw,raw)==20)
            workshop=1
            assert(score(raw,raw)==12 and calls==3)
        """)

    def test_quarter_ranks_an_actual_service_host_above_an_ordinary_trading_partner(self):
        vm=LuaRuntime()
        vm.execute("""
            local servicePolicy={partnerValue=function()return 0 end}
            local investments={[10]={{role='customer',stage=3,host=1},{role='customer',stage=3,host=2}}}
            local validHosts,replacements={},{[20]=2}
            local GameInfo={Districts={DISTRICT_CSC_TEST_QUARTER={Index=10},
                ONE={Index=1,DistrictType='ONE'},TWO={Index=2,DistrictType='TWO'}},
                Buildings={A={PrereqDistrict='ONE'},B={PrereqDistrict='TWO'}}}
            local function service(stage,buyer)
                return {quarter='TEST',stage=stage,effects={{subject={buildings={[buyer]=true}}}}}
            end
            local CSC_AI_EconomyFacts={ServiceCatalogue=function()return {byService={
                unrelatedStage=service(2,'A'),stageThree=service(3,'B')}} end}
        """ + section('local stageThreeHostRank=', 'local prerequisites=') +
            section('local serviceHosts={}', 'local patternKey=') + """
            local function rank(...)
                return supplyValue(nil,{district={Index=10}}, {districts={...},materials={}})
            end
            assert(rank(1)==40 and rank(2)==56 and rank(20)==56)
            assert(rank(1,2,20)==56 and rank(3)==0)
        """)

    def test_customer_site_is_prepared_only_for_the_applicable_capacity_window(self):
        vm=LuaRuntime()
        vm.execute("""
            local workshop=1
            local servicePolicy={canPlanDistrict=function()return unlocked end}
            local GameInfo={GlobalParameters={DISTRICT_POPULATION_REQUIRED_PER={Value='3'}}}
            local city={GetID=function()return 7 end}
            local host={}
            local reads=0
            local cap={used=2,allowed=2,population=4,turnsToGrowth=8}
            local ui={GetDistrictCapacity=function() reads=reads+1;return cap end}
        """ + section('local reviewInterval =', 'local function searchCustomerSites(') + """
            local snapshot={}
            unlocked=false; assert(not prepareCustomerSite(city,1,host,ui,snapshot) and reads==0)
            unlocked=true; assert(prepareCustomerSite(city,1,host,ui,snapshot))
            assert(prepareCustomerSite(city,1,host,ui,snapshot) and reads==1)
            workshop=0; assert(not prepareCustomerSite(city,1,host,ui,{}))
            cap.population=6; assert(prepareCustomerSite(city,1,host,ui,{}))
            cap.turnsToGrowth=14; assert(not prepareCustomerSite(city,1,host,ui,{}))
            cap.used=1; cap.turnsToGrowth=8
            assert(not prepareCustomerSite(city,1,host,ui,{}))
            workshop=1; assert(prepareCustomerSite(city,1,host,ui,{}))
            unlocked=false; assert(not prepareCustomerSite(city,1,host,ui,{}))
            unlocked=true; cap.used=3; assert(not prepareCustomerSite(city,1,host,ui,{}))
            assert(not prepareCustomerSite(city,1,host,{},{}))
        """)

    def test_working_customer_site_renews_demand_in_each_planners_slot_window(self):
        vm=LuaRuntime()
        vm.execute("""
            local calls={}
            local Players={[1]={}}
            local ExposedMembers={CSC_Adjacency={}}
            local servicePolicy={review=function()end,wantDistrict=function(_,_,_,kind)
                calls[#calls+1]=kind end}
            local city={GetID=function()return 7 end}
            local host={Hash=123,DistrictType='DISTRICT_HOLY_SITE'}
            local function reviewCustomerSites()end
            local function requestStandingCustomer()end
            function servicePolicy.readBuildingPlan()end
            function servicePolicy.selectBuildings()end
            local function customerPatternPlan()
                return {host=host,pattern={},target=32,rank=rank,confident=workshop==0 and precise}
            end
            local function clearCustomer() end
            local function publishCustomerPattern()return published end
            local function canCityProduce()return admitted end
            local function print() end
        """ + section('-- The city has one investment review.',
                      'servicePolicy.deferFirstReview=true') + """
            local function review()servicePolicy.review(city,{},1,21,{},{});return #calls end
            workshop=1; rank=6; published=true; admitted=false; assert(review()==0)
            workshop=0; precise=false; assert(review()==0)
            precise=true; assert(review()==1 and calls[1]=='DISTRICT_HOLY_SITE')
            published=false; admitted=true; assert(review()==1)
            workshop=1; published=true; assert(review()==2)
            rank=5; assert(review()==2)
            workshop=0; admitted=false; assert(review()==2)
        """)

    def test_customer_layout_can_precede_improvement_when_a_mapped_job_is_available(self):
        LuaRuntime().execute("""
            local profiles={[1]={}}
            local serviceHosts={[1]={[20]=3,[21]=4}}
            local ring={baseWorking=0,specWorking=0,baseJob=false,specJob=false,open={[40]=true,[41]=true}}
            local function inspectRing(_,_,_,_,needsJobs) assert(needsJobs); return ring end
        """ + section('local function addCustomerSites(', 'local function openCustomerSite(') + """
            local function ranks()
                local working,early={},{}
                addCustomerSites(working,early,1,{},0,{}, {[41]=true})
                local function at(host)
                    local choice=working[host] or early[host] or {}
                    assert(not choice[41]); return choice[40] or 0
                end
                return at(20)*10+at(21)
            end
            assert(ranks()==0)
            ring.baseJob=true; assert(ranks()==50)
            ring.specJob=true; assert(ranks()==55)
            ring.baseWorking=1; assert(ranks()==65)
            ring.specWorking=1; assert(ranks()==66)
        """)

    def test_early_layout_keeps_existing_customer_clues_and_one_search_budget(self):
        LuaRuntime().execute("""
            ExposedMembers={CSC_Adjacency={GetDistrictAdjacency=true,CanProduceItem=true}}
            local serviceHosts={[1]=true}
            local city={GetID=function()return 1 end,GetDistricts=function()return {
                GetDistrict=function()return {IsPillaged=function()return false end,
                    GetX=function()return 0 end,GetY=function()return 0 end} end} end}
            local Map={GetPlot=function()return {} end}
            local function addCustomerSites(working,early)working.tag='working';early.tag='early' end
            local function visitNeighboringQuarters()end
            local function searchCustomerSites(_,_,_,sites)
                if sites.tag=='working' then return existing,searched end
                return 'early'
            end
        """ + section('local function customerPatternPlan(', '-- The city has one investment review.') + """
            local function plan(clue)return customerPatternPlan(city,1,{singleCustomerSite=clue},{}) end
            assert(plan()=='early' and plan(true)==nil)
            searched=true; assert(plan()==nil)
            existing='working'; assert(plan()=='working')
        """)

    def test_foundation_and_supplier_changes_reach_the_right_purchase_cities(self):
        vm=LuaRuntime()
        vm.execute("""
            local function owner()return 1 end
            local function city(id)
                return {GetID=function()return id end,GetOwner=owner,
                        GetX=function()return 0 end,GetY=function()return 0 end}
            end
            local producer,customer,farmer,unrelated=city(1),city(2),city(3),city(4)
            local function plot(belongs,d,res)
                local saved={}
                return {GetDistrictType=function()return d end,GetResourceType=function()return res end,
                    GetOwner=owner,city=belongs,GetX=function()return 0 end,GetY=function()return 1 end,
                    SetProperty=function(_,k,v)saved[k]=v end,GetProperty=function(_,k)return saved[k] end}
            end
            local q=plot(producer,10,-1)
            local ring={plot(customer,12,-1),plot(farmer,-1,21),plot(unrelated,-1,22)}
            Map={GetPlot=function()return q end,GetAdjacentPlot=function(x,y,i)return ring[i+1] end}
            Cities={GetPlotPurchaseCity=function(p)return p.city end}
            CityManager={GetCity=function()return producer end}
            Game={GetCurrentGameTurn=function()return 72 end}
            local validHosts={[10]={[21]={},[22]={}}}
            local buyerHosts={[10]={[12]=true}}
            local profiles={[10]={}}
            local replacements,Players={},{}
            local function visibleResource(p,id)return id==21 end
            local function eligibleSeat(pid)return pid==1 end
            local fired={}
            local function wakeCity(c,reason)fired[c:GetID()]=reason end
            local clears=0
            local function update()clears=clears+1 end
        """ + section('local function wakePartners(', 'local function buildingChanged(') + """
            districtAdded(1,7,1,0,1,10)
            assert(clears==1 and fired[1]=='quarter_founded' and fired[2]=='neighbor_producer')
            assert(fired[3]=='supplier_custody' and not fired[4])
            fired={}
            districtAdded(1,7,1,0,1,10)
            assert(clears==1 and not next(fired))
            wakePartners(q,1,false)
            assert(fired[2] and not fired[3])
            wakePartners(q,1,true)
            assert(fired[3] and not fired[4])
        """)

    def test_working_supplier_guard_needs_equivalent_legal_land(self):
        vm=LuaRuntime()
        vm.execute("""
            local servicePolicy,guardIds={},{}
            local rule='CSC_AI_GUARD_DISTRICT_COMMERCIAL_HUB__TERRAIN_TUNDRA_HILLS_AT_4'
            guardIds[rule]=rule
            DB={MakeHash=function(s)return s end}
            local function visibleResource(p,res)return res==9 end
            local player={GetTechs=function()return {HasTech=function()return unlocked end} end}
            Players={[1]=player}
            GameInfo={Technologies={CURRENCY={Index=1}}}
            ExposedMembers={CSC_Adjacency={GetDistrictAdjacency=function(pid,cid,plot,d)
                return {available=true,plotDistrict=-1,yields={YIELD_FOOD=0,YIELD_PRODUCTION=0,
                    YIELD_GOLD=plot==1 and 3 or gold,YIELD_SCIENCE=0,YIELD_CULTURE=0,YIELD_FAITH=0}}
            end}}
        """ + section('local ordinaryYields=', '-- Local building forecasts for both Lite profiles.') + """
            local city={GetID=function()return 5 end,GetDistricts=function()
                return {HasDistrict=function()return false end} end}
            local host={DistrictType='DISTRICT_COMMERCIAL_HUB',Index=11,PrereqTech='CURRENCY'}
            servicePolicy.nativeDistrictType=function()return true end
            local function check()
                local first={owned=true,threatened=true,site={workingSupplierRisk=true},
                    geometry={index=1,known=true,clues={TERRAIN_TUNDRA_HILLS=4}}}
                local second={owned=true,site={plot={GetResourceType=function()return res end}},
                    geometry={index=2,known=true,clues={TERRAIN_TUNDRA_HILLS=count}}}
                if servicePolicy.canPlanDistrict(city,1,host) then
                    return servicePolicy.guardWithAlternative(city,1,host,{first,second},{visibleResources={}})
                end
            end
            unlocked=true;res=-1;gold=3;count=3
            assert(check()=='TERRAIN_TUNDRA_HILLS_AT_4')
            res=8;assert(check())
            res=9;assert(not check())
            res=-1;gold=2;assert(not check())
            gold=3;count=4;assert(not check())
            count=3;unlocked=false;assert(not check())
        """)

    def test_raw_supplier_guard_keeps_a_competitive_partner_site_across_admission(self):
        LuaRuntime().execute("""
            local servicePolicy,guardIds={},{}
            local rule='CSC_AI_GUARD_HUB__RIVER'
            guardIds[rule]=true
            local DB={MakeHash=function(s)return s end}
            local Players={[1]={}}
            local function visibleResource(_,resource)return resource>=0 end
            local partners={[10]={[11]=true}}
            local host={Index=11,Hash=101,DistrictType='HUB'}
            local guardingDistricts={host,{Index=12,Hash=102,DistrictType='UNRELATED'}}
            local function plot(x)
                return {GetX=function()return x end,GetY=function()return 0 end,
                    GetResourceType=function()return x==1 and 9 or alternativeResource end}
            end
            local supplier={index=1,plot=plot(1),suppliers={[43]=10},geometry={index=1,known=true,clues={RIVER=1}}}
            local adjacent={index=2,plot=plot(2),geometry={index=2,known=true,clues={}}}
            local rival={index=3,plot=plot(3),geometry={index=3,known=true,clues={RIVER=1}}}
            local snapshot={candidates={supplier,adjacent,rival},frontier={},coastalFrontier={},visibleResources={}}
            local function threatened()return {[1]=supplier} end
            local function canSiteHost()return true end
            local function canCityProduce(_,_,_,_,hash)return admitted and hash==host.Hash end
            local function setGuards(_,_,wanted)result=wanted end
            local function print()end
            local city={GetID=function()return 5 end}
            local center={GetProperty=function()return 0 end}
            local Map={GetAdjacentPlot=function(x,y,d)
                if x==2 and d==0 then return {GetIndex=function()return neighbor end} end
            end}
            local ExposedMembers={CSC_Adjacency={CanProduceItem=function()return false end,
                GetDistrictAdjacency=function(_,_,tile)
                    return {available=true,plotDistrict=-1,yields={YIELD_FOOD=0,YIELD_PRODUCTION=0,
                        YIELD_GOLD=tile==1 and 3 or tile==3 and 1 or gold,YIELD_SCIENCE=0,YIELD_CULTURE=0,YIELD_FAITH=0}}
                end}}
            local workshop=1
            servicePolicy.previousGuards=function()return {}end
        """ + section('local function guardClue(', '-- Startup receipt')
            + section('local ordinaryYields=', '-- Local building forecasts for both Lite profiles.') + """
            servicePolicy.canPlanDistrict=function(_,_,district)
                assert(district==host)
                return unlocked
            end
            servicePolicy.prepareDistrictSite=function()return imminent end
            local function guarded()
                servicePolicy.guardSupply(city,center,1,43,snapshot)
                assert(#result<=1)
                return result[1]==rule
            end
            unlocked=true;neighbor=43;alternativeResource=-1;gold=3
            assert(guarded())
            admitted=true; assert(guarded())
            neighbor=77; assert(not guarded())
            neighbor=43; admitted=false
            neighbor=77;assert(not guarded())
            neighbor=43;gold=2;assert(not guarded())
            gold=3;alternativeResource=8;assert(not guarded())
            alternativeResource=-1;unlocked=false;assert(not guarded())
            workshop=0;imminent=false;assert(not guarded())
            imminent=true;assert(guarded())
        """)

    def test_last_base_guards_only_a_close_alternative_for_the_same_quarter(self):
        LuaRuntime().execute("""
            local servicePolicy,guardIds={},{CSC_AI_GUARD_HUB__TERRAIN_PLAINS_AT_3=true}
            local DB={MakeHash=function(k)return k end}
            local Players={[1]={}}
            local partners={[10]={[11]=true}}
            local function visibleResource(_,res)return res>=0 end
            local city={GetID=function()return 7 end}
            local host={Index=11,DistrictType='HUB'}
            local values,calls={3,2,1},{}
            local ExposedMembers={CSC_Adjacency={GetDistrictAdjacency=function(_,_,tile)
                calls[tile]=(calls[tile] or 0)+1
                return {available=true,plotDistrict=-1,yields={YIELD_FOOD=0,YIELD_PRODUCTION=0,
                    YIELD_GOLD=values[tile],YIELD_SCIENCE=0,YIELD_CULTURE=0,YIELD_FAITH=0}}
            end}}
            local adjacent,material=43,-1
            local Map={GetAdjacentPlot=function(x,y,d)
                if x==2 and d==0 then return {GetIndex=function()return adjacent end} end
            end}
        """ + section('local ordinaryYields=', '-- Local building forecasts for both Lite profiles.') + """
            local function row(i,n)
                local p={GetResourceType=function()return material end,
                    GetX=function()return i end,GetY=function()return 1 end}
                return {owned=i<3,site={index=i,plot=p},
                    geometry={index=i,known=true,clues={TERRAIN_PLAINS=n}}}
            end
            local snapshot={visibleResources={}}
            local function test(count,unseen)
                local risk,nextSite,frontier=row(1,3),row(2,1),row(3,count)
                risk.threatened=true
                risk.site.lastBase={[43]=10}
                frontier.geometry.known=not unseen
                frontier.geometry.unknown=unseen or 0
                return servicePolicy.guardLastBase(city,1,host,{nextSite,frontier,risk},snapshot)
            end
            local clue,target,anchor,gap,spill=test(3)
            assert(clue=='TERRAIN_PLAINS_AT_3' and target==1 and anchor==2 and gap==1 and spill==1)
            assert(not test(6)) -- Would deduct two.
            assert(not test(2,1) and test(1,1)) -- Fog can only veto a reachable threshold.
            values[3]=2;assert(not test(3)) -- Do not weaken an equal alternative.
            values[3]=1;values[2]=1;assert(not test(0))
            values[2]=2;adjacent=99;assert(not test(0))
            adjacent=43;material=5;assert(not test(0))
            material=-1;snapshot.actualCustomer={host=11};assert(not test(0))
            snapshot.actualCustomer=nil;snapshot.singleCustomerSite={host='HUB'};assert(not test(0))
            snapshot.singleCustomerSite=nil
            -- A deduction can protect an exchange with a competitive
            -- nonadjacent fallback. Never count another reserved tile.
            adjacent=99
            local function fallback()
                local risk=row(1,3)
                risk.threatened=true
                risk.site.lastBase={[43]=10}
                local s={visibleResources={},chosenExchange=snapshot.chosenExchange}
                servicePolicy.considerExactGuard(city,1,host,{row(2,1),row(3,3),risk},s)
                return s.exactGuard
            end
            assert(fallback().anchor==2 and fallback().gap==1)
            snapshot.chosenExchange={source=2};assert(not fallback())
            snapshot.chosenExchange=nil;values[2]=1;assert(not fallback())
            values[2]=2;material=5;assert(not fallback())
            material=-1
            local preview=row(2,1)
            preview.cachePreview=true
            calls[2]=0
            local ui=ExposedMembers.CSC_Adjacency
            ordinaryAdjacency(preview,ui,1,7,11)
            ordinaryAdjacency({site=preview.site,geometry=preview.geometry},ui,1,7,11)
            assert(calls[2]==1)
        """)

    def test_deduction_retires_before_a_customer_clue_reuses_the_native_key(self):
        LuaRuntime().execute("""
            local id='CSC_AI_GUARD_HUB__TERRAIN_GRASS_AT_3'
            local servicePolicy,guardIds,stored={},{[id]=id},{}
            local DB={MakeHash=function(s)return s end}
            local calls={}
            local c={GetProperty=function(_,k)return stored[k]end,
                SetProperty=function(_,k,v)stored[k]=v;if k==id then calls[#calls+1]=v end end,
                AttachModifierByID=function()end,GetOwner=function()return 1 end}
        """ + SITE_GATES + section("local slot='CSC_AI_LITE_GUARD_SLOT_", '-- A deposit is at risk') + """
            local snapshot={}
            setGuards(c,c,{id})
            servicePolicy.reserveCustomerClue(c,snapshot,'HUB','TERRAIN_PLAINS')
            assert(stored[id]==1)
            servicePolicy.reserveCustomerClue(c,snapshot,'HUB','TERRAIN_GRASS')
            assert(stored[id]==0 and snapshot.customerKeys.CSC_AI_GUARD_HUB__TERRAIN_GRASS)
            setGuards(c,c,{})
            assert(#calls==2)
            setGuards(c,c,{id})
            assert(stored[id]==1 and #calls==3)
        """)

    def test_safe_guard_survives_queue_hold_and_rechecks_shared_input(self):
        LuaRuntime().execute("""
            local servicePolicy,guardIds={},{}
            local host={Index=7,Hash=77,DistrictType='DISTRICT_TEST'}
            local guardingDistricts={host}
            local DB={MakeHash=function(s)return s end}
            local stored={}
            local center={GetProperty=function(_,k)return stored[k]end,
                SetProperty=function(_,k,v)stored[k]=v end}
            local city={GetID=function()return 4 end,GetOwner=function()return 1 end,
                GetProperty=center.GetProperty,SetProperty=center.SetProperty,AttachModifierByID=function()end}
            local function print()end
            local prefix='CSC_AI_GUARD_DISTRICT_TEST__'
            for _,clue in ipairs({'RIVER','TERRAIN_PLAINS'})do guardIds[prefix..clue]=prefix..clue end
            local function site(n,clue,dependents)
                return {index=n,geometry={index=n,known=true,clues=clue and {[clue]=1} or {}},
                        suppliers={},workingSupplierRisk=dependents>0,workingDependents=dependents}
            end
            local a,b,c=site(1,'RIVER',1),site(2,'TERRAIN_PLAINS',2),site(3,nil,0)
            local snapshot={candidates={a,b,c},frontier={},coastalFrontier={}}
            local function threatened()return {[1]=a,[2]=b}end
            local function canSiteHost()return true end
            local available,early=true,false
            local function canCityProduce()return available end
            local ExposedMembers={CSC_Adjacency={CanProduceItem=true}}
            function servicePolicy.canPlanDistrict()return true end
            function servicePolicy.prepareDistrictSite()return early end
            function servicePolicy.guardWithAlternative()error('expensive fallback during hold')end
        """ + SITE_GATES + section("local slot='CSC_AI_LITE_GUARD_SLOT_", '-- A deposit is at risk')
            + section('local function guardClue(', '-- Startup receipt') + """
            local function check(expected)
                servicePolicy.guardSupply(city,center,1,63,snapshot)
                for _,clue in ipairs({'RIVER','TERRAIN_PLAINS'}) do
                    assert((stored[prefix..clue]==1)==(expected==clue))
                end
            end
            check('TERRAIN_PLAINS')
            available=false;check('TERRAIN_PLAINS')
            c.geometry.clues.TERRAIN_PLAINS=1; check('RIVER')
            c.geometry.clues.RIVER=1;check(nil)
            c.geometry.clues={};check(nil)
            early=true;check('TERRAIN_PLAINS')
            early=false
            a.workingDependents=0; a.workingSupplierRisk=false
            c.geometry.clues.TERRAIN_PLAINS=1;check(nil)
        """)

    def test_unrelated_district_guard_preserves_strong_alternatives(self):
        vm=LuaRuntime()
        vm.execute("""
            local servicePolicy,guardIds={},{CSC_AI_GUARD_DISTRICT_INDUSTRIAL_ZONE__FEATURE_FOREST=true}
            DB={MakeHash=function(s)return s end}; Players={[1]={}}
            local function visibleResource(_,res)return res>=0 end
            local levels={4,4,3};local reads={}
            ExposedMembers={CSC_Adjacency={GetDistrictAdjacency=function(_,_,plot)
                reads[plot]=(reads[plot] or 0)+1
                return {available=true,plotDistrict=-1,yields={YIELD_FOOD=0,YIELD_PRODUCTION=levels[plot],
                    YIELD_GOLD=0,YIELD_SCIENCE=0,YIELD_CULTURE=0,YIELD_FAITH=0}}
            end}}
        """ + section('local ordinaryYields=', '-- Local building forecasts for both Lite profiles.') + """
            local city={GetID=function()return 7 end}
            local host={DistrictType='DISTRICT_INDUSTRIAL_ZONE',Index=3}
            local function makeRow(index,count,working)
                return {owned=true,threatened=working,site={workingSupplierRisk=working,
                    plot={GetResourceType=function()return -1 end}},
                    geometry={index=index,known=true,clues={FEATURE_FOREST=count}}}
            end
            local function check(spill,known)
                local a,b,c=makeRow(1,1,true),makeRow(2,0),makeRow(3,spill)
                c.geometry.known=known
                return servicePolicy.guardWithAlternative(city,1,host,{c,b,a},{visibleResources={}})
            end
            local clue,plot,alternative=check(1,true)
            assert(clue=='FEATURE_FOREST' and plot==1 and alternative==2)
            assert(reads[1]==1 and reads[2]==1 and reads[3]==1)
            levels[3]=4;assert(not check(1,true))
            levels[3]=3;assert(not check(2,true) and not check(1,false))
            levels[2]=3;assert(not check(1,true))
        """)

    def test_profiles_come_from_mod_selection_and_planner_setting(self):
        # Stale Workshop settings in the global database must never select
        # its policy when the mod's own action didn't supply the marker.
        gate = SQL[:SQL.index('-- Site selection.')]
        for marker in (False, True):
            for strategy in (False, True):
                for enabled in (False, True):
                    db = sqlite3.connect(':memory:')
                    self.addCleanup(db.close)
                    db.executescript('CREATE TABLE GlobalParameters(Name,Value); CREATE TABLE Strategies(StrategyType);')
                    if marker:
                        db.execute("INSERT INTO GlobalParameters VALUES ('CSC_AI_LITE_RHAI5',1)")
                    if strategy:
                        db.execute("INSERT INTO Strategies VALUES ('RH_MICRO_DPLAN_NUDGE')")
                    db.execute("INSERT INTO GlobalParameters VALUES ('RH_DPLAN_ENABLED',?)",(int(enabled),))
                    db.executescript(gate)
                    expected = [(0,)] if not marker else ([(1,)] if strategy and enabled else [])
                    self.assertEqual(db.execute('SELECT Workshop FROM CSC_AI_LiteProfile').fetchall(),expected)

    def test_local_terrain_floor_covers_rivals_and_reacts_to_fog_and_border_changes(self):
        LuaRuntime().execute("""
            local workshop=0
            local city={GetID=function()return 7 end,GetName=function()return 'X' end,
                        GetX=function()return 0 end,GetY=function()return 0 end}
            local profile={district={DistrictType='Q',Coast=0}}
            local pairPolicy={}
            local types={{TerrainType='TERRAIN_TUNDRA'},{TerrainType='TERRAIN_GRASS'},
                         {TerrainType='TERRAIN_PLAINS'},{TerrainType='TERRAIN_COAST'}}
            local GameInfo={Terrains=setmetatable(types,{__call=function()
                local i=0
                return function()i=i+1;return types[i]end
            end})}
            local unknown,edgeType,reads=false,4,0
            local hiddenThird,channel,other=false,false,false
            local PlayersVisibility={[1]={IsRevealed=function(_,x,y)
                return (not unknown or x~=4) and not (hiddenThird and x==3 and y==1)
            end}}
            local Map={GetPlotXYWithRangeCheck=function(x,y,dx,dy,r)
                assert(r==4);reads=reads+1
                if dy~=0 or dx<0 or dx>4 then return end
                return {GetX=function()return dx end,GetY=function()return dy end,
                        GetTerrainType=function()
                            assert(dx~=4 or not unknown)
                            return dx==4 and edgeType or 2
                        end}
            end,GetPlotDistance=function(_,_,x)return x end,
            GetAdjacentPlot=function(x,y,dir)
                assert(x==4 and y==0)
                if dir>1 then return end
                return {GetX=function()return 3 end,GetY=function()return dir end,
                        IsWater=function()
                            assert(not hiddenThird or dir==0)
                            return (dir==0 and channel) or (dir==1 and other)
                        end}
            end}
            local function print()end
            local saved={floor=true,target=42,rules={'P_TERRAIN_GRASS','N_TERRAIN_PLAINS','P_RIVER'}}
            local function memoizedCue()return saved,1 end
        """ + section('local function floorTerrains(', 'local activeByPlot,') + """
            local edge={geometry={known=true,count={TERRAIN_COAST=2}}}
            local sites={{geometry={known=true,count={TERRAIN_GRASS=2}}},
                         {geometry={known=true,count={TERRAIN_PLAINS=1}}},
                         frontierAll={edge},frontierWeak={edge}}
            local function rules(snapshot)
                local cue=pairPolicy.choose(sites,city,1,profile,55,snapshot or {})
                assert(not saved.terrains)
                return table.concat(effectiveRules(cue),',')
            end
            local expected='P_RIVER,F_TERRAIN_COAST,U_TERRAIN_GRASS,D_TERRAIN_PLAINS'
            local snapshot={}
            assert(rules(snapshot)==expected and rules(snapshot)==expected and reads==81)
            -- The only fog is beyond an excluded site. All legal sites'
            -- own adjacent terrain is known.
            unknown=true
            assert(rules()==expected..',F_TERRAIN_TUNDRA')
            -- The two possible inward footprints must BOTH be revealed
            -- water. A future water Quarter must ignore the land cache.
            channel=true
            assert(rules()==expected..',F_TERRAIN_TUNDRA')
            other=true
            local coastal={}
            assert(rules(coastal)=='P_RIVER,U_TERRAIN_GRASS,D_TERRAIN_PLAINS')
            profile.district.Coast=true
            assert(rules(coastal)==expected..',F_TERRAIN_TUNDRA')
            profile.district.Coast=false
            hiddenThird=true
            assert(rules()==expected..',F_TERRAIN_TUNDRA')
            hiddenThird=false;channel=false;other=false
            unknown=false;edgeType=1
            edge.geometry.count={TERRAIN_TUNDRA=2}
            assert(rules()=='P_RIVER,U_TERRAIN_GRASS,D_TERRAIN_PLAINS,F_TERRAIN_TUNDRA')
            workshop=1
            assert(rules()==expected..',F_TERRAIN_TUNDRA')
            workshop=0; saved={floor=true}
            assert(rules()=='X_TERRAIN_GRASS,X_TERRAIN_TUNDRA')
            sites={frontierAll={},frontierWeak={}}
            unknown=true
            assert(rules()=='F_TERRAIN_COAST,F_TERRAIN_GRASS,F_TERRAIN_PLAINS,F_TERRAIN_TUNDRA')
        """)

    def test_no_base_price_keeps_the_ordinary_signed_pattern_and_frontier(self):
        vm=LuaRuntime()
        vm.execute("""
            local pairPolicy={}
            local city={GetID=function()return 4 end,GetName=function()return 'X' end}
            local profile={district={DistrictType='Q'}}
            local GameInfo={Terrains=function()
                local i=0
                return function() i=i+1;if i==1 then return {TerrainType='TERRAIN_GRASS'} end end
            end}
            local saved={floor=true}
            local function print()end
            local function memoizedCue()return saved,0 end
        """ + section('local function floorTerrains(', 'local activeByPlot,') + """
            local frontier={geometry={known=true}}
            local sites={{},frontierAll={frontier},frontierWeak={frontier}}
            local function pick()
                local cue=pairPolicy.choose(sites,city,1,profile,32)
                return effectiveRules(cue)[1]
            end
            workshop=0
            assert(pick()=='X_TERRAIN_GRASS' and not saved.noBase)
            sites.futureBase=true
            assert(pick()=='F_TERRAIN_GRASS' and not saved.noBase)
            sites.futureBase=nil
            frontier.geometry.known=false
            assert(pick()=='F_TERRAIN_GRASS')
            frontier.geometry.known=true
            sites.frontierWeak={}
            assert(pick()=='F_TERRAIN_GRASS')
            sites.frontierAll={}
            workshop=1
            assert(pick()=='F_TERRAIN_GRASS')
            workshop=0
            saved={floor=true,target=42,rules={'P_TERRAIN_GRASS'},gain=12,margin=6}
            assert(pick()=='U_TERRAIN_GRASS')
            sites.incomplete=true
            assert(pick()==nil)
        """)

    def test_binding_changes_survive_reload_with_no_republication_of_unchanged_rules(self):
        vm=LuaRuntime()
        vm.execute("""
            workshop=0
            pairPolicy={}
            profile={district={DistrictType='Q'}}
            properties={}
            writes={}
            bound={}
            city={GetProperty=function(_,k)return properties[k]end,
                SetProperty=function(_,k,v)properties[k]=v end,
                AttachModifierByID=function(_,k)
                    assert(not bound[k]);bound[k]=true
                end}
            center={GetIndex=function()return 7 end,GetProperty=city.GetProperty,
                SetProperty=function(_,k,v)
                    writes[k]=(writes[k] or 0)+1;properties[k]=v
                end}
            GameInfo={Modifiers=function()
                local k
                return function()
                    k=next(bound,k)
                    if k then return {ModifierId=k} end
                end
            end}
            effectiveRules=function(cue)return cue or {} end
            function apply(cue)pairPolicy.update(city,center,5,profile,cue,20,'owner') end
            key='CSC_AI_VOC_Q__'
        """)
        publisher=section('local activeByPlot,', '-- Native production preferences.')
        vm.execute(publisher)
        vm.execute("apply({'F_GRASS','F_PLAINS'})")
        vm.execute(publisher)  # Lose the Lua cache while keeping saved properties.
        vm.execute("""
            apply({'F_GRASS','F_COAST'})
            assert(writes[key..'F_GRASS']==1 and writes.owner==1)
            assert(properties[key..'F_PLAINS']==0 and properties[key..'F_COAST']==1)
            apply(nil)
            assert(properties[key..'F_COAST']==0 and properties[key..'F_GRASS']==0)
            apply({'F_PLAINS'})
            assert(properties[key..'F_PLAINS']==1 and writes.owner==1)
        """)

    def test_loaded_city_retires_earlier_price_before_the_new_one_activates(self):
        LuaRuntime().execute("""
            local pairPolicy={}
            local key='CSC_AI_VOC_Q'
            local old=key..'__B_TERRAIN_GRASS'
            local new=key..'__X_TERRAIN_GRASS'
            local properties={[key..'_ACTIVE']=1,[old]=1}
            local center={GetIndex=function()return 4 end,
                GetProperty=function(_,id)return properties[id] end,
                SetProperty=function(_,id,value)
                    if id==new and value==1 then assert(properties[old]==0) end
                    properties[id]=value
                end}
            local count=0
            local city={GetProperty=center.GetProperty,SetProperty=center.SetProperty,
                AttachModifierByID=function(_,id)assert(id==new);count=count+1 end}
            local GameInfo={Modifiers=function()
                local list={{ModifierId=old},{ModifierId=new}}
                return function()return table.remove(list,1)end
            end}
            local function effectiveRules(cue)
                return cue and {'X_TERRAIN_GRASS'} or {}
            end
        """ + section('local activeByPlot,', '-- Native production preferences.') + """
            for turn=1,2 do
                pairPolicy.update(city,center,1,{district={DistrictType='Q'}},{noBase=true},turn,'OWNER')
            end
            assert(count==1 and properties[new]==1 and properties[old]==0)
            pairPolicy.update(city,center,1,{district={DistrictType='Q'}},nil,3,'OWNER')
            assert(properties[new]==0 and properties[old]==0)
        """)

    def test_no_base_ground_rules_load_for_standalone_only(self):
        for workshop in (0,1):
            db=sqlite3.connect(':memory:')
            self.addCleanup(db.close)
            db.executescript("""
                CREATE TABLE CSC_AI_LiteProfile(Workshop);
                CREATE TABLE CSC_QuarterMaterialAdjacencyConfig(QuarterKey,SourceTag,SourceFilter,AdjacencyType);
                INSERT INTO CSC_QuarterMaterialAdjacencyConfig VALUES ('TEST','CLASS_CSC_TEST_BASE','','FROM_RINGS_TYPETAG_RESOURCE');
                CREATE TABLE Terrains(TerrainType);
                INSERT INTO Terrains VALUES('TERRAIN_PLAINS');
                CREATE TABLE Features(FeatureType);
                CREATE TABLE Improvements(ImprovementType);
            """)
            db.execute('INSERT INTO CSC_AI_LiteProfile VALUES (?)',(workshop,))
            db.executescript(SQL[SQL.index('CREATE TEMP TABLE CSC_VocabKinds'):SQL.index('INSERT OR IGNORE INTO Types')])
            db.executescript(SQL[SQL.index('CREATE TEMP TABLE CSC_VocabRules'):SQL.index('INSERT INTO Requirements')])
            self.assertEqual(db.execute("SELECT Kind,Amount FROM CSC_VocabRules WHERE Rule GLOB '*__B_*'").fetchall(),
                             [] if workshop else [('TERRAIN',-2)])
            self.assertEqual(db.execute("SELECT Kind,Amount FROM CSC_VocabRules WHERE Rule GLOB '*__X_*'").fetchall(),
                             [] if workshop else [('TERRAIN',-4)])

    def test_hidden_deposit_looks_like_empty_land_until_revealed(self):
        vm = LuaRuntime()
        vm.compile(LUA)
        vm.execute(section('local function visibleResource(', 'local function geometry(') +
                   section('local function openCustomerSite(', 'local function visitNeighboringQuarters(') + """
            GameInfo={Resources={[9]={PrereqTech='REFINING'}}, Technologies={REFINING={Index=42}}}
            local revealed=false
            Players={[1]={GetTechs=function()return {HasTech=function(_,id)return id==42 and revealed end} end}}
            local function allowed(id,reserved)
                local site={index=7,plot={GetResourceType=function()return id end}}
                return openCustomerSite(site,1,{visibleResources={}},{[7]=reserved})
            end
            assert(allowed(-1) and allowed(9) and not allowed(9,true))
            revealed=true
            assert(allowed(-1) and not allowed(9))
        """)

    def test_last_raw_and_last_working_supplier_even_across_city_boundary(self):
        vm = LuaRuntime()
        vm.execute(section('local function threatened(', 'local function guardClue(') + """
            local q={GetDistrictType=function()return 3 end,GetIndex=function()return 10 end,
                     GetOwner=function()return 1 end}
            local p={GetResourceType=function()return 4 end,GetImprovementType=function()return 5 end,
                     IsImprovementPillaged=function()return pillaged end,
                     GetX=function()return 1 end,GetY=function()return 1 end}
            Map={GetAdjacentPlot=function(x,y,d)if d==2 then return q end end}
            Players={[1]={}}
            visibleResource=function()return true end
            validHosts={[3]={[4]={[5]=true}}}
            profiles={[3]={resources={[4]=true},specialty={},district={Index=3}}}
            local reads=0
            inspectRing=function(_,_,_,_,jobs)
                assert(jobs==(workshop==0))
                reads=reads+1
                return ring
            end
            local function protected()
                local state={candidates={{plot=p,index=20}},visibleResources={}}
                local first=threatened({},1,state)
                assert(first==threatened({},1,state))
                return first[20]~=nil
            end
            ring={base=2,baseWorking=1,spec=0,specWorking=0}
            assert(protected() and reads==1)
            ring.baseWorking=2
            assert(not protected())
            pillaged=true
            ring.baseWorking=1
            assert(not protected())
            ring.base=1;ring.baseWorking=0
            assert(protected())
            workshop=0
            ring.base=2;ring.baseJobs=1
            ring.basePlot={GetIndex=function()return 20 end}
            assert(protected())
            ring.baseJobs=2
            assert(not protected())
            ring.baseJobs=1;ring.baseWorking=1
            assert(not protected())
            ring.baseWorking=0;workshop=1
            assert(not protected())
            ring.baseJobs=0;workshop=0
            profiles[3].resources={};profiles[3].specialty={[4]=true}
            ring.spec=2;ring.specWorking=1;pillaged=false
            assert(protected())
            ring.specWorking=2
            assert(not protected())
            ring.spec=1;ring.specWorking=0;pillaged=true
            assert(protected())
            ring.spec=2;ring.specJobs=1
            ring.specPlot={GetIndex=function()return 20 end}
            assert(protected())
            ring.base=0
            assert(not protected())
        """)

    def test_protected_site_cannot_be_target_or_receive_spill_on_a_cache_hit(self):
        vm = LuaRuntime()
        vm.execute("""
            local landscape={}
            local function rank(site) return site.value end
        """ + section('local function family(key)', 'function pairPolicy.choose(') + """
            local city={GetID=function()return 1 end}
            local profile={district={Index=1}}
            local function choose(sites) return memoizedCue(sites,city,1,profile,9) end
            local function site(i,value,clues)
                return {geometry={index=i,clues=clues,neighbors=6,unknown=0},baseCount=1,value=value}
            end
            local a,b=site(1,20,{RIVER=1}),site(2,10,{TERRAIN_HILLS=1})
            assert(choose({a,b}).target==1)
            a.protected=true
            assert(choose({a,b}).target==2)
            assert(choose({a,b}).target==2 and vocabularyHits==1)
            local twin=site(3,30,{RIVER=1})
            assert(not choose({a,twin}).target)
            assert(not choose({a}).floor)
            a.baseCount=0
            assert(choose({a}).floor)
            a.baseCount=1;a.protected=false
            assert(choose({a}).target==1)
            a.skipLayoutCue=true
            assert(not choose({a,twin}).target and not choose({a}).floor)
            a.skipLayoutCue=false
            assert(choose({a}).target==1)
        """)
