"""Run the actual Lua selector and flag lifecycle on small, auditable city layouts."""
from pathlib import Path
import unittest
from lupa.lua51 import LuaRuntime

from lightweight_guidance import (paired_layout_source, rhai5_material_cluster_modules,
                                  rhai5_ready_cue_modules, vocabulary_source)


class CityVocabulary(unittest.TestCase):
    def setUp(self):
        self.vm=LuaRuntime()
        self.vm.execute("""
        pairPolicy={update=function()end};landscape={};rank=function(s)return s.rank end
        print=function()end;GameInfo={Terrains=function()
            local i=0;return function()i=i+1;if i==1 then return {TerrainType='TERRAIN_GRASS'} end end end}
        function properties()
            local values={}
            return {SetProperty=function(_,k,v)values[k]=v end,GetProperty=function(_,k)return values[k]end}
        end
        city=properties();center=properties();city.GetID=function()return 4 end;city.GetName=function()return 'City' end
        center.GetIndex=function()return 2 end
        attachments=0;city.AttachModifierByID=function()attachments=attachments+1 end
        profile={district={Index=1,DistrictType='TEST'}};key='CSC_AI_VOC_TEST'
        function site(i,base,clues)
            return {rank=base,baseCount=base,geometry={index=i,clues=clues,unknown=0,neighbors=6}}
        end
        function choose(s)return pairPolicy.choose(s,city,1,profile,10)end
        function apply(cue)pairPolicy.update(city,center,1,profile,cue,10,'owner')end
        """)
        self.vm.execute(Path(__file__).with_name('city_vocabulary.lua').read_text())

    def test_district_penalty_only_cancels_a_clue_on_owned_footprints(self):
        for cache in (False, True):
            self.vm.execute(vocabulary_source(cache))
            self.vm.execute("""
            local t=site(1,1,{FEATURE_FOREST=2})
            local other=site(2,0,{FEATURE_FOREST=1,ANY_DISTRICT=1})
            local rows={t,other}
            local cue=choose(rows)
            assert(cue.gain==12 and cue.rules[2]=='N_ANY_DISTRICT')
            -- Identical rival, different ownership. Civ withholds the
            -- district deduction until purchase. The floor is safe now.
            rows[2]=nil
            rows.frontierAll={{geometry=other.geometry,supplied=false}}
            cue=choose(rows)
            assert(cue.gain==6 and cue.floor and #cue.rules==1)
            assert(choose(rows).gain==6)
            -- An owned rival can still select a district deduction. Don't
            -- subtract it again from an unowned rival with the same clues.
            rows[2]=site(3,0,{FEATURE_FOREST=2,ANY_DISTRICT=1})
            cue=choose(rows)
            assert(cue.floor and cue.gain==6 and cue.margin==6)
            rows.frontierAll=nil
            rows[2]=other
            assert(choose(rows).gain==12)
            """)

    def test_frontier_can_gain_a_district_reward_after_purchase(self):
        self.vm.execute("""
        local rows={site(1,1,{ANY_DISTRICT=1})}
        rows.frontierAll={{geometry=site(2,0,{ANY_DISTRICT=1}).geometry,supplied=false}}
        assert(not choose(rows).target)
        """)

    def test_feature_signal_and_retirement(self):
        self.vm.execute("""
        local s={site(1,1,{TERRAIN_GRASS=6,FEATURE_FOREST=2}),site(2,0,{TERRAIN_GRASS=6})}
        local cue=choose(s); assert(cue.target==1 and cue.gain==12 and #cue.rules==1)
        assert(cue.rules[1]=='P_FEATURE_FOREST')
        apply(cue);apply(cue);assert(attachments==1 and center:GetProperty(key..'__P_FEATURE_FOREST')==1)
        apply(nil);assert(center:GetProperty(key..'__P_FEATURE_FOREST')==0)
        assert(not center:GetProperty(key..'_TARGET') and not center:GetProperty(key..'_REVIEW'))
        apply({floor=true,rules={'P_TERRAIN_GRASS'}})
        assert(center:GetProperty(key..'__U_TERRAIN_GRASS')==1 and not center:GetProperty(key..'__F_TERRAIN_GRASS'))
        apply({floor=true});assert(center:GetProperty(key..'__U_TERRAIN_GRASS')==0 and center:GetProperty(key..'__F_TERRAIN_GRASS')==1)
        """)

    def test_ambiguous_owned_and_fog_frontier(self):
        self.vm.execute("""
        local s={site(10,1,{FEATURE_FOREST=1,IMPROVEMENT_FARM=1}),
                 site(11,0,{FEATURE_FOREST=1,IMPROVEMENT_FARM=1})}
        assert(not choose(s).target and not choose(s).floor)
        s[2]=nil
        -- An unknown hex can simultaneously contain both attributes.
        s.frontierAll={{supplied=false,geometry={index=22,clues={},unknown=1,neighbors=6}}}
        assert(not choose(s).target)
        s[1].geometry.clues={RIVER=1}
        assert(choose(s).target==10)
        assert(choose({site(11,0,{RIVER=1})}).floor)
        """)

    def test_unseen_owned_neighbor_withdraws_existing_floor(self):
        self.vm.execute("""
        local empty=choose({site(11,0,{RIVER=1})})
        assert(empty.floor)
        apply(empty)
        assert(center:GetProperty(key..'__F_TERRAIN_GRASS')==1)
        local deferred=choose({incomplete=true})
        assert(not deferred.floor and not deferred.target)
        apply(deferred)
        assert(center:GetProperty(key..'__F_TERRAIN_GRASS')==0)
        local complete=choose({site(10,1,{RIVER=1}),site(11,0,{})})
        assert(complete.target==10)
        """)

    def test_first_review_after_reload_retires_old_flags(self):
        self.vm.execute("""
        local mod=key..'__P_FEATURE_FOREST'
        center:SetProperty(key..'_ACTIVE',1);center:SetProperty(mod,1)
        GameInfo.Modifiers=function()
            local i=0;return function()i=i+1;if i==1 then return {ModifierId=mod} end end
        end
        apply(nil)
        assert(center:GetProperty(mod)==0 and not center:GetProperty(key..'_ACTIVE'))
        assert(attachments==0)
        """)

    def test_three_distinct_families_jointly_identify_the_footprint(self):
        self.vm.execute("""
        local rows={site(1,1,{TERRAIN_GRASS=6,RIVER=1,FEATURE_FOREST=1,IMPROVEMENT_FARM=1}),
                    site(2,0,{TERRAIN_GRASS=6,RIVER=1}),
                    site(3,0,{TERRAIN_GRASS=6,FEATURE_FOREST=1}),
                    site(4,0,{TERRAIN_GRASS=6,IMPROVEMENT_FARM=1})}
        local cue=choose(rows)
        assert(cue.floor and #cue.rules==3 and cue.target==1 and cue.gain==12 and cue.margin==12)
        """)

    def test_neutral_cue_moves_relative_site_value_without_a_type_raise(self):
        self.vm.execute(vocabulary_source(True, True))
        self.vm.execute("""
        local rows={site(1,1,{RIVER=1}),site(2,0,{RIVER=1,FEATURE_FOREST=1}),site(3,0,{})}
        local cue=choose(rows)
        assert(cue.floor and cue.target==1 and cue.gain==0 and cue.margin==6)
        assert(#cue.rules==2 and cue.rules[1]=='P_RIVER' and cue.rules[2]=='N_FEATURE_FOREST')
        apply(cue)
        assert(center:GetProperty(key..'__P_RIVER')==1 and center:GetProperty(key..'__F_TERRAIN_GRASS')==1)
        apply(nil)
        assert(center:GetProperty(key..'__P_RIVER')==0 and center:GetProperty(key..'__F_TERRAIN_GRASS')==0)
        """)

    def test_neutral_cue_never_uses_a_positive_fallback(self):
        self.vm.execute(vocabulary_source(False, True))
        self.vm.execute("""
        local rows={site(1,1,{FEATURE_FOREST=2}),site(2,0,{})}
        assert(not choose(rows).target and not choose(rows).floor)
        assert(choose({site(2,0,{})}).floor)
        rows[1].geometry.clues={FEATURE_FOREST=1}
        rows.frontierAll={{geometry=site(3,0,{FEATURE_FOREST=1}).geometry,supplied=false}}
        rows.frontierAll[1].geometry.unknown=2
        assert(not choose(rows).target)
        """)

    def test_ready_buyer_reprices_the_memoized_target_and_retires_its_bonus(self):
        self.vm.execute(rhai5_ready_cue_modules()[2])
        self.vm.execute("""
        local rows={site(1,1,{RIVER=1}),site(2,0,{})}
        assert(choose(rows).gain==0)
        rows[1].operatingBuyer=true
        local cue=choose(rows)
        assert(cue.target==1 and cue.gain==2 and #cue.rules==1 and cue.rules[1]=='L_RIVER')
        apply(cue)
        assert(center:GetProperty(key..'__L_RIVER')==1)
        rows[1].operatingBuyer=false
        apply(choose(rows))
        assert(center:GetProperty(key..'__L_RIVER')==0 and center:GetProperty(key..'__P_RIVER')==1)
        """)

    def test_ready_buyer_bonus_requires_an_unambiguous_nonterrain_clue(self):
        self.vm.execute(rhai5_ready_cue_modules()[2])
        self.vm.execute("""
        local target=site(1,1,{FEATURE_FOREST=1});target.operatingBuyer=true
        local rows={target,site(2,0,{})}
        assert(choose(rows).gain==2)
        rows.frontierAll={{geometry=site(3,0,{}).geometry,supplied=false}}
        rows.frontierAll[1].geometry.unknown=1
        assert((choose(rows).gain or 0)==0)
        rows.frontierAll=nil
        target.geometry.clues={TERRAIN_GRASS=1}
        assert(choose(rows).gain==0)
        """)

    def test_cluster_cue_updates_cache_and_protects_unqualified_rivals(self):
        self.vm.execute(rhai5_material_cluster_modules()[1])
        self.vm.execute("""
        local target=site(1,2,{RIVER=1})
        local rival=site(2,1,{RIVER=1,TERRAIN_GRASS_HILLS=1})
        local rows={target,rival}
        assert(choose(rows).gain==0)
        target.materialCluster=true
        local cue=choose(rows)
        assert(cue.target==1 and cue.gain==6 and cue.margin==6)
        assert(cue.rules[1]=='P_RIVER' and cue.rules[2]=='N_TERRAIN_GRASS_HILLS')
        rows.frontierAll={{geometry=site(3,1,{RIVER=1}).geometry,supplied=true}}
        assert((choose(rows).gain or 0)==0)
        """)

    def test_neutral_site_does_not_hide_a_safe_positive_cluster(self):
        self.vm.execute(rhai5_material_cluster_modules()[1])
        self.vm.execute("""
        local coastal=site(10,1,{RIVER=1})
        coastal.rank=40
        local cluster=site(12,2,{FEATURE_FOREST=1})
        cluster.rank=20;cluster.materialCluster=true
        local rows={coastal,cluster,site(14,0,{})}
        local cue=choose(rows)
        assert(cue.target==12 and cue.gain==6)
        -- A weak frontier tile with the same clue vetoes the lift. The
        -- ordinary economic ranking decides which neutral offer survives.
        rows.frontierAll={{geometry=site(16,0,{FEATURE_FOREST=1}).geometry,supplied=false}}
        cue=choose(rows)
        assert(cue.target==10 and cue.gain==0)
        """)

    def test_cluster_needs_distinct_owned_materials_and_a_mapped_footprint(self):
        self.vm.execute("""
        servicePolicy={nativeDistrictType=function()return true end}
        partners={[1]={[7]=true}}; investments={}; replacements={}
        GameInfo.Districts=function()
            local rows={{Index=7,DistrictType='DISTRICT_HARBOR'}}; local i=0
            return function()i=i+1;return rows[i] end
        end
        Players={[1]={}}
        function visibleResource(_,resource)return resource>=0 end
        local host={GetID=function()return 4 end,GetOwner=function()return 1 end,
            GetDistricts=function()return {HasDistrict=function()return false end} end}
        Cities={GetPlotPurchaseCity=function()return host end}
        coastOwner=1; legal=true; resource=-1
        local coast={GetOwner=function()return coastOwner end,GetResourceType=function()return resource end,
            GetDistrictType=function()return -1 end,GetIndex=function()return 8 end,
            CanHaveDistrict=function(_,kind,who,cityID) return legal and kind==7 and who==1 and cityID==4 end}
        Map={GetAdjacentPlot=function(x,y,i)if i==0 then return coast end end}
        profile.resources={[5]=true};profile.specialty={[5]=true,[6]=true}
        siteUnderTest={baseCount=1,hasSpecialty=true,geometry={districts={},materials={{id=5}}},
            plot={GetResourceType=function()return -1 end,GetX=function()return 2 end,GetY=function()return 2 end}}
        function qualified()return servicePolicy.rhai5MaterialCluster(siteUnderTest,profile,1,{visibleResources={}})end
        """)
        self.vm.execute(rhai5_material_cluster_modules()[2])
        self.assertFalse(self.vm.eval('qualified()'))
        self.vm.execute('siteUnderTest.geometry.materials[2]={id=6}')
        self.assertTrue(self.vm.eval('qualified()'))
        self.vm.execute('legal=false')
        self.assertFalse(self.vm.eval('qualified()'))
        self.vm.execute('legal=true;resource=5')
        self.assertFalse(self.vm.eval('qualified()'))
        self.vm.execute('resource=-1;coastOwner=2;siteUnderTest.geometry.districts={7}')
        self.assertTrue(self.vm.eval('qualified()'))

    def test_single_base_extension_recognises_an_established_mapped_customer(self):
        self.vm.execute("""
        servicePolicy={}; partners={}; replacements={[14]=7}
        investments={[1]={{role='customer',host=7},{role='customer',host=0},
            {role='customer',host=5},{role='producer',host=8}}}
        local districts={[0]={DistrictType='DISTRICT_CITY_CENTER'},[5]={DistrictType='DISTRICT_WONDER'},
            [7]={DistrictType='DISTRICT_HOLY_SITE'},[8]={DistrictType='DISTRICT_CSC_TAILORS_QUARTER'}}
        GameInfo.Districts=setmetatable(districts,{__call=function()return function()end end})
        Players={[1]={}}; function visibleResource(_,resource)return resource>=0 end
        resource=-1
        candidate={baseCount=1,geometry={districts={14},materials={{id=6}}},
            plot={GetResourceType=function()return resource end}}
        function qualifies()return servicePolicy.rhai5MaterialCluster(candidate,profile,1,{visibleResources={}}) end
        """)
        self.vm.execute(rhai5_material_cluster_modules()[2])
        self.assertFalse(self.vm.eval('qualifies()'))
        self.vm.execute(rhai5_material_cluster_modules(established_customer=True)[2])
        self.assertTrue(self.vm.eval('qualifies()'))
        self.assertTrue(self.vm.eval('candidate.establishedCustomerOnly'))
        self.vm.execute('candidate.geometry.districts={0,5,8,17}')
        self.assertFalse(self.vm.eval('qualifies()'))
        self.vm.execute('candidate.geometry.districts={7}; resource=3')
        self.assertFalse(self.vm.eval('qualifies()'))
        self.vm.execute('resource=-1; candidate.baseCount=0')
        self.assertFalse(self.vm.eval('qualifies()'))

    def test_only_the_selected_extension_site_is_reported(self):
        self.vm.execute("""
            servicePolicy={rhai5MaterialCluster=function()return true end}
            investments={}; records=0
            print=function(label,turn,pid,cid,district,plot)
                assert(label=='CSC_RHAI5_HOST_LAYOUT' and plot==9 and turn==10)
                records=records+1
            end
            pairPolicy.choose=function() return {gain=gain,target=target} end
            sites={site(8,2,{}),site(9,1,{})}; sites[2].establishedCustomerOnly=true
        """)
        self.vm.execute(Path(__file__).with_name('ai_lite_rhai5_established_customer.lua').read_text())
        self.vm.execute("""
            gain=6;target=8;assert(choose(sites).target==8 and records==0)
            target=9;assert(choose(sites).target==9 and records==1)
            gain=0;assert(choose(sites).gain==0 and records==1)
        """)

    def test_candidate_reuses_only_identical_ordered_searches(self):
        self.vm.execute('referenceChoose=pairPolicy.choose\n'+vocabulary_source(True))
        self.vm.execute("""
        local function signature(c)
            return table.concat({c.target or -1,c.rival or -1,c.gain or -1,c.margin or -1,c.rank or -1,
                                 c.quality or -1,tostring(c.floor),table.concat(c.rules or {},',')},'/')
        end
        local function rows(variant)
            local s = {site(1,1,{RIVER=1,FEATURE_FOREST=1}),site(2,0,{FEATURE_FOREST=1})}
            s.frontierAll = {{geometry=site(3,0,{FEATURE_FOREST=1}).geometry,supplied=false}}
            if variant==1 then s[1].rank=3 end
            if variant==2 then s.frontierAll[1].geometry.unknown=2 end
            if variant==3 then s.frontierAll[1].geometry.clues.RIVER=1 end
            if variant==4 then s.frontierAll[1].supplied=true end
            if variant==5 then s[3]=site(3,0,{FEATURE_FOREST=1});s.frontierAll={} end
            if variant==6 then s.incomplete=true end
            return s
        end
        local hits, misses
        print=function(marker,_,h,m) if marker=='CSC_VOCAB_MEMO' then hits,misses=h,m end end
        local function check(variant, turn)
            local s=rows(variant)
            local expected=referenceChoose(s,city,1,profile,turn)
            local actual=pairPolicy.choose(s,city,1,profile,turn)
            assert(signature(expected)==signature(actual))
        end
        check(0,25);assert(hits==0 and misses==1)
        check(0,50);assert(hits==1 and misses==1)
        for variant=1,5 do
            check(variant,50+variant*25)
            assert(hits==1 and misses==variant+1)
        end
        check(6,200)
        check(5,225);assert(hits==2 and misses==6)
        """)

    def test_redundant_base_trial_only_moves_sites_with_a_mapped_customer(self):
        self.vm.execute("""
        GameInfo.CSC_AdjacencyRules=function()return function()end end
        plot={GetRiverCrossingCount=function()return 0 end,IsHills=function()return false end}
        """)
        for enabled,key in ((False,'stockRank'),(True,'trialRank')):
            self.vm.globals()[key]=self.vm.execute(paired_layout_source(enabled)+'\nreturn rank')
        self.vm.execute("""
        local site={plot=plot,materialTerrain={TERRAIN_GRASS=true},baseCount=1,customerRank=2}
        assert(trialRank(site,{})==stockRank(site,{}))
        site.baseCount=2
        assert(trialRank(site,{})==stockRank(site,{})+20)
        site.baseCount=3
        assert(trialRank(site,{})==stockRank(site,{})+20)
        for _, prospective in ipairs({0,1}) do
            site.customerRank=prospective
            assert(trialRank(site,{})==stockRank(site,{}))
        end
        """)
