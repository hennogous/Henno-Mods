"""Exercise the RHAI5 opening cue independently of a live game or CE."""
from pathlib import Path
from hashlib import sha256
import json
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from lupa.lua51 import LuaRuntime

from rhai5_saved_building_replay import compare, opening_policy, unfinished_districts
from lightweight_guidance import ready_producer_sql
from rhai5_workshop_profile import compose, ORIGINAL


HERE = Path(__file__).parent


class FirstBuildingTest(unittest.TestCase):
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
