"""Check the actual AI Lite clue selector against safe and ambiguous supplier layouts."""
from pathlib import Path
import unittest

from lupa.lua51 import LuaRuntime


class SupplyGuard(unittest.TestCase):
    def setUp(self):
        source=Path(__file__).with_name('ai_lite_supply_guard.lua').read_text()
        self.lua=LuaRuntime()
        self.lua.execute("GameInfo={Districts=function()return function()end end,Modifiers=function()return function()end end};servicePolicy={}")
        self.choose=self.lua.execute(source+'\nreturn guardClue')

    def selected(self,rows):
        return self.choose(self.lua.eval('function() return {'+rows+'} end')())

    def test_single_clue_spares_the_alternative(self):
        rows="""{threatened=true,geometry={known=true,clues={HILL=1,RIVER=1}}},
                {geometry={known=true,clues={RIVER=1}}}"""
        self.assertEqual(self.selected(rows),'HILL')

    def test_abstains_on_identical_sites_or_no_alternative(self):
        target="{threatened=true,geometry={known=true,clues={HILL=1}}}"
        self.assertIsNone(self.selected(target))
        self.assertIsNone(self.selected(target+",{geometry={known=true,clues={HILL=1}}}"))

    def test_unknown_frontier_and_finite_band(self):
        self.assertIsNone(self.selected("""{threatened=true,geometry={known=true,clues={HILL=2}}},
                                        {geometry={known=true,clues={}}}"""))
        self.assertEqual(self.selected("""{threatened=true,geometry={known=true,clues={HILL=1,RIVER=1}}},
                                         {geometry={known=false,clues={}}}"""),'RIVER')

    def test_threshold_keeps_equal_alternatives_and_refuses_stronger_collateral(self):
        self.lua.execute("""
            partners={[36]={[6]=true}}
            city={GetID=function()return 4 end}
            host={Index=6}
            tiedGold=1; weakerGold=0; linked=true
            ExposedMembers={CSC_Adjacency={GetDistrictAdjacency=function(pid,cid,index,district)
                local gold=index==3 and weakerGold or index==2 and tiedGold or 1
                return {available=true,plotDistrict=-1,yields={YIELD_FOOD=0,YIELD_PRODUCTION=0,
                    YIELD_GOLD=gold,YIELD_SCIENCE=0,YIELD_CULTURE=0,YIELD_FAITH=0}}
            end}}
            Map={GetAdjacentPlot=function(x,y,d)
                if x==2 and d==0 and linked then return {GetIndex=function()return 50 end} end
            end}
            function row(index,count)
                return {owned=true,geometry={index=index,known=true,clues={TERRAIN_PLAINS=count}},
                    site={plot={GetX=function()return index end,GetY=function()return 0 end}}}
            end
            function check()
                local risk=row(1,6);risk.threatened=true;risk.site.suppliers={[50]=36}
                return servicePolicy.guardThreshold(city,2,host,{risk,row(2,4),row(3,6)})
            end
        """)
        source=Path(__file__).with_name('ai_lite_customer_guard_threshold.lua').read_text()
        self.lua.execute(source)
        self.assertEqual(self.lua.eval('check()'),'TERRAIN_PLAINS_AT_6')
        self.lua.execute('weakerGold=2')
        self.assertIsNone(self.lua.eval('check()'))
        self.lua.execute('weakerGold=0;tiedGold=0')
        self.assertIsNone(self.lua.eval('check()'))
        self.lua.execute('tiedGold=1;linked=false')
        self.assertIsNone(self.lua.eval('check()'))

    def test_rhai5_early_guard_uses_only_an_isolated_working_supplier_rule(self):
        from lightweight_guidance import supply_guard_source
        self.lua.execute("""
            DB={MakeHash=function(id)return id end}
            district={DistrictType='DISTRICT_COMMERCIAL_HUB',Index=6,PrereqTech='TECH_CURRENCY'}
            local rule='CSC_AI_GUARD_DISTRICT_COMMERCIAL_HUB__TERRAIN_TUNDRA_HILLS_AT_4'
            GameInfo.Modifiers=function()
                local used=false
                return function()
                    if used then return end
                    used=true
                    return {ModifierId=rule}
                end
            end
            GameInfo.Technologies={TECH_CURRENCY={Index=10}}
            researched=true; hasDistrict=false; working=true; rivalHills=2; rivalGold=3; known=true
            Players={[4]={GetTechs=function()return {HasTech=function()return researched end} end}}
            city={GetID=function()return 65536 end,
                GetDistricts=function()return {HasDistrict=function()return hasDistrict end} end}
            ExposedMembers={CSC_Adjacency={GetDistrictAdjacency=function(pid,cid,index,district)
                local gold=index==620 and 3 or rivalGold
                return {available=true,plotDistrict=-1,yields={YIELD_FOOD=0,YIELD_PRODUCTION=0,
                    YIELD_GOLD=gold,YIELD_SCIENCE=0,YIELD_CULTURE=0,YIELD_FAITH=0}}
            end}}
            function check()
                local supplier={owned=true,threatened=true,site={workingSupplierRisk=working},
                    geometry={index=620,known=true,clues={TERRAIN_TUNDRA_HILLS=4}}}
                local alternative={owned=true,site={plot={GetResourceType=function()return -1 end}},
                    geometry={index=548,known=known,clues={TERRAIN_TUNDRA_HILLS=rivalHills}}}
                if servicePolicy.rhai5CanPlanDistrict(city,4,district) then
                    return servicePolicy.rhai5SupplyGuard(city,4,district,{supplier,alternative})
                end
            end
        """)
        self.lua.execute(supply_guard_source(True,rhai5_early_supply_guard=True))
        self.lua.execute('servicePolicy.nativeDistrictType=function()return true end')
        self.assertEqual(self.lua.eval('check()'),'TERRAIN_TUNDRA_HILLS_AT_4')
        for field,value,reset in (('researched','false','true'),('hasDistrict','true','false'),
                                  ('working','false','true'),('rivalHills','4','2'),
                                  ('rivalGold','2','3'),('known','false','true')):
            with self.subTest(field=field):
                self.lua.execute(f'{field}={value}')
                self.assertIsNone(self.lua.eval('check()'))
                self.lua.execute(f'{field}={reset}')

    def test_feature_guard_keeps_an_equal_owned_alternative_for_working_base(self):
        self.lua.execute("""
            partners={[37]={[6]=true}}
            city={GetID=function()return 4 end}; host={Index=6}
            substituteGold=3; collateralGold=2; working=true; owned=true; known=true
            ExposedMembers={CSC_Adjacency={GetDistrictAdjacency=function(pid,cid,index,district)
                local gold=index==1929 and 3 or index==2004 and substituteGold or collateralGold
                return {available=true,plotDistrict=-1,yields={YIELD_FOOD=0,YIELD_PRODUCTION=0,
                    YIELD_GOLD=gold,YIELD_SCIENCE=0,YIELD_CULTURE=0,YIELD_FAITH=0}}
            end}}
            function check()
                local risk={owned=true,threatened=true,site={workingBaseSuppliers=working and {[37]=true} or nil},
                    geometry={index=1929,known=true,clues={FEATURE_FLOODPLAINS_PLAINS=4,TERRAIN_PLAINS=5}}}
                local safe={owned=owned,site={},
                    geometry={index=2004,known=known,clues={FEATURE_FLOODPLAINS_PLAINS=3,TERRAIN_PLAINS=6}}}
                local spill={owned=true,site={},
                    geometry={index=2003,known=true,clues={FEATURE_FLOODPLAINS_PLAINS=4,TERRAIN_PLAINS=6}}}
                return servicePolicy.guardWorkingBase(city,3,host,{risk,safe,spill})
            end
        """)
        folder=Path(__file__).parent
        threshold=(folder/'ai_lite_customer_guard_threshold.lua').read_text()
        feature=(folder/'ai_lite_working_base_guard.lua').read_text()
        self.lua.execute(threshold+'\n'+feature)
        self.assertEqual(self.lua.eval('check()'),'FEATURE_FLOODPLAINS_PLAINS_AT_4')
        for field,value,reset in (('working','false','true'),('owned','false','true'),
                                  ('known','false','true'),('substituteGold','2','3'),
                                  ('collateralGold','3','2')):
            with self.subTest(field=field):
                self.lua.execute(f'{field}={value}')
                self.assertIsNone(self.lua.eval('check()'))
                self.lua.execute(f'{field}={reset}')

    def test_operating_supplier_guard_extends_coverage_without_spill(self):
        self.lua.execute("""
            include=function()end
            flag=function(value)return value==true or value==1 end
            CSC_AI_EconomyFacts={ServiceCatalogue=function()return {byProducer={},replacements={}} end}
            GameInfo.Features={FEATURE_JUNGLE={NaturalWonder=0}}
            replacements={}
            city={GetID=function()return 4 end}; host={Index=6}
            safeScience=2; spill=1; spillScience=0; spillOwned=false; safeResource=-1; known=true
            ExposedMembers={CSC_Adjacency={GetDistrictAdjacency=function(pid,cid,index,district)
                local science=index==1 and 2 or index==2 and safeScience or spillScience
                return {available=true,plotDistrict=-1,yields={YIELD_FOOD=0,YIELD_PRODUCTION=0,
                    YIELD_GOLD=0,YIELD_SCIENCE=science,YIELD_CULTURE=0,YIELD_FAITH=0}}
            end}}
            function check(oldCue)
                local target={owned=true,threatened=true,site={operatingSupplierRisk=true},
                    geometry={index=1,known=true,clues={FEATURE_JUNGLE=2}}}
                local safe={owned=true,site={plot={GetResourceType=function()return safeResource end}},
                    geometry={index=2,known=true,clues={RIVER=1}}}
                local other={owned=spillOwned,site={plot={GetResourceType=function()return -1 end}},
                    geometry={index=3,known=known,clues={IMPROVEMENT_MINE=1,FEATURE_JUNGLE=spill}}}
                local cue,supplier=servicePolicy.operatingGuardClue(city,2,host,{target,safe,other},oldCue)
                if cue then return cue,supplier end
                return nil
            end
        """)
        folder=Path(__file__).parent
        threshold=(folder/'ai_lite_customer_guard_threshold.lua').read_text()
        district_types=(folder/'ai_lite_native_districts.lua').read_text()
        feature=(folder/'ai_lite_operating_supply_guard.lua').read_text()
        self.lua.execute('\n'.join((threshold,district_types,feature)))
        check=self.lua.globals().check
        self.assertEqual(check('IMPROVEMENT_MINE'),('FEATURE_JUNGLE_AT_2',1))
        self.assertIsNone(check('FEATURE_JUNGLE'))
        for field,value,reset in (('spill',2,1),('safeScience',1,2),('safeResource',4,-1),
                                  ('known','false','true')):
            with self.subTest(field=field):
                self.lua.execute(f'{field}={value}')
                self.assertIsNone(check('IMPROVEMENT_MINE'))
                self.lua.execute(f'{field}={reset}')

        from lightweight_guidance import supply_guard_source
        self.lua.execute(supply_guard_source(True, operating_supply_guard=True, allow_weaker_guard_matches=True))
        self.lua.execute('spill=2;spillOwned=true')
        self.assertEqual(check('IMPROVEMENT_MINE'),('FEATURE_JUNGLE_AT_2',1))
        for field,value,reset in (('spillScience',2,0),('spillScience',3,0),('spillOwned','false','true'),
                                  ('spill',4,2),('safeScience',1,2),('known','false','true')):
            with self.subTest(field=field):
                self.lua.execute(f'{field}={value}')
                self.assertIsNone(check('IMPROVEMENT_MINE'))
                self.lua.execute(f'{field}={reset}')

    def test_operating_supplier_risk_reads_current_material_and_buyer_gates(self):
        self.lua.execute("""
            include=function()end
            profile={district={Index=37},resources={[6]=true},specialty={[7]=true}}
            effect={source='Producer',quarter='BAKERS',stage=3,service='Innkeeper',
                owner={tags={CLASS_CSC_BAKERS_BASE=1},techs={},civics={Civic=true}},
                subject={buildings={Buyer=true},districts={Hub=true}}}
            CSC_AI_EconomyFacts={ServiceCatalogue=function()
                return {byProducer={Producer={effect}},replacements={}}
            end}
            GameInfo.Buildings={Producer={Index=1,PrereqDistrict='Quarter'},Buyer={Index=2,PrereqDistrict='Hub'}}
            GameInfo.Districts={Quarter=profile.district,Hub={DistrictType='Hub'},[11]={DistrictType='Hub'}}
            GameInfo.Civics={Civic={Index=2}}
            replacements={}
            validHosts={[37]={[6]={[5]=true},[7]={[5]=true}}}
            civicReady=true; buyerReady=true; inputPillaged=false; substituteBase=1
            Players={[2]={GetCulture=function()return {HasCivic=function()return civicReady end}end}}
            local producerBuilding={HasBuilding=function()return true end,IsPillaged=function()return false end,
                GetBuildingLocation=function()return 100 end}
            local quarterDistrict={GetX=function()return 3 end,GetY=function()return 4 end,
                IsComplete=function()return true end,IsPillaged=function()return false end}
            local producer={GetPopulation=function()return 10 end,GetBuildings=function()return producerBuilding end,
                GetDistricts=function()return {GetDistrict=function()return quarterDistrict end}end}
            local buyer={GetPopulation=function()return 10 end}
            local quarter={GetX=function()return 3 end,GetY=function()return 4 end,GetIndex=function()return 100 end}
            local host={GetDistrictType=function()return 11 end}
            Cities={GetPlotPurchaseCity=function(plot) return plot==quarter and producer or buyer end}
            operatingBuyer=function(plot,rows) if plot==host and buyerReady and rows[1].building.Index==2 then
                return 8 end;return 0 end
            local input={GetImprovementType=function()return 5 end,IsImprovementPillaged=function()return inputPillaged end}
            function check(resource)
                local ring={baseWorking=substituteBase,specWorking=1,hosts={host}}
                return servicePolicy.operatingSupplierRisk(input,quarter,profile,2,ring,resource)
            end
        """)
        folder=Path(__file__).parent
        self.lua.execute((folder/'ai_lite_operating_supply_guard.lua').read_text())
        check=self.lua.globals().check
        self.assertTrue(check(6))
        self.assertFalse(check(7))
        for field,value,reset in (('civicReady','false','true'),('buyerReady','false','true'),
                                  ('inputPillaged','true','false'),('substituteBase','2','1')):
            with self.subTest(field=field):
                self.lua.execute(f'{field}={value}')
                self.assertFalse(check(6))
                self.lua.execute(f'{field}={reset}')
        self.lua.execute('effect.stage=4;effect.owner.tags.CLASS_CSC_BAKERS_SPEC=1')
        self.lua.execute((folder/'ai_lite_operating_supply_guard.lua').read_text())
        self.assertTrue(check(7))

    def test_native_district_family_uses_only_the_seats_actual_replacement(self):
        self.lua.execute("""
            local function tableRows(data)
                return function()
                    local i=0
                    return function() i=i+1;return data[i] end
                end
            end
            local function seat(civ,leader)
                return {GetCivilizationTypeName=function()return civ end,GetLeaderTypeName=function()return leader end}
            end
            campus={Index=6}
            observatory={Index=8,TraitType='OBSERVATORY'}
            hansa={Index=9,TraitType='HANSA'}
            industrial={Index=10}
            replacements={[8]=6,[9]=10}
            PlayerConfigurations={[2]=seat('NORWAY','NORWAY_LEADER'),[3]=seat('MAYA','MAYA_LEADER'),
                [4]=seat('GERMANY','GERMANY_ALT')}
            GameInfo.Districts=tableRows({campus,observatory,hansa,industrial})
            GameInfo.CivilizationTraits=tableRows({{CivilizationType='MAYA',TraitType='OBSERVATORY'}})
            GameInfo.LeaderTraits=tableRows({{LeaderType='GERMANY_LEADER',TraitType='HANSA'}})
            GameInfo.Leaders={GERMANY_ALT={InheritFrom='GERMANY_LEADER'}}
        """)
        self.lua.execute(Path(__file__).with_name('ai_lite_native_districts.lua').read_text())
        self.assertTrue(self.lua.eval('servicePolicy.nativeDistrictType(2,campus)'))
        self.assertFalse(self.lua.eval('servicePolicy.nativeDistrictType(2,observatory)'))
        self.assertTrue(self.lua.eval('servicePolicy.nativeDistrictType(3,observatory)'))
        self.assertFalse(self.lua.eval('servicePolicy.nativeDistrictType(3,campus)'))
        self.assertTrue(self.lua.eval('servicePolicy.nativeDistrictType(4,hansa)'))
        self.assertFalse(self.lua.eval('servicePolicy.nativeDistrictType(4,industrial)'))
