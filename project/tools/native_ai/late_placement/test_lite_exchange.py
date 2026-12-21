"""Use the actual Lite planner with deterministic city and district fixtures."""
import unittest

from lupa.lua51 import LuaRuntime

from test_lite_lifecycle import SITE_GATES, section


MODEL = section('-- Exchange planning.', '-- The ordinary turn pass rotates')
SETUP = """
local servicePolicy={}
local stored,plots={},{}
local siteYield={[12]=1,[14]=2}
local city={GetID=function()return 7 end,GetOwner=function()return 1 end,
    GetProperty=function(_,k)return stored[k]end,
    SetProperty=function(_,k,v)stored[k]=v end}
local owner=city
local function tile(i,kind)
    local p={GetIndex=function()return i end,GetX=function()return i end,GetY=function()return 0 end,
        GetOwner=function()return 1 end,GetDistrictType=function()return kind end}
    plots[i]=p
    return p
end
local q=tile(9,2)
local supplier=tile(10,-1)
local a,b=tile(12,-1),tile(14,-1)
local active,pillaged,admitted,remote,exists=true,false,true,false,false
local d={GetX=q.GetX,GetY=q.GetY,IsComplete=function()return true end,
    IsPillaged=function()return pillaged end}
local districts={GetDistrict=function(_,ix)if active and ix==2 and not remote then return d end end}
city.GetDistricts=function()return districts end
local other={GetID=function()return 21 end,GetOwner=city.GetOwner,
    GetDistricts=function()return {GetDistrict=function()return d end}end}
local Cities={GetPlotPurchaseCity=function()return remote and other or owner end}
local Map={GetPlot=function(x)return plots[x]end,GetPlotByIndex=function(i)return plots[i]end}
local host={Index=6,Hash=600}
local GameInfo={Districts=setmetatable({[6]=host},{__call=function()
    local available=true
    return function()if available then available=false;return host end end
end})}
local replacements={[6]=3}
local profiles={[2]={}}
local serviceHosts={[2]={[3]=3}}
local sellers={[2]={[3]={[101]=2,[102]=3}}}
local function readySeller(_,_,_,_,sources)
    assert(sources[102] and not sources[101]);return true
end
local ring={baseWorking=1,specWorking=0,base=1,basePlot=supplier,open={[12]=true,[14]=true},hosts={}}
local function inspectRing()return ring end
local function visitNeighboringQuarters(_,_,_,_,visit)if remote then visit(2,q)end end
local function canSiteHost(site)return site.plot:GetDistrictType()<0 end
function servicePolicy.canPlanDistrict()return not exists end
local function canCityProduce()return admitted end
local function prepareCustomerSite()return false end
local ordinaryYields={'GOLD'}
local function ordinaryAdjacency(row)return {GOLD=siteYield[row.geometry.index]} end
local ExposedMembers={CSC_Adjacency={GetDistrictAdjacency=true,CanProduceItem=true}}
local function print()end
local function assess(turn,plans)
    local s={candidates={{plot=a,index=12},{plot=b,index=14}}}
    servicePolicy.beginExchange(city,1,s)
    servicePolicy.selectExchange(city,1,s,plans or {})
    servicePolicy.finishExchange(city,1,turn,s)
    return s
end
"""


class Exchange(unittest.TestCase):
    def test_planned_supplier_is_the_deposit_that_makes_a_job_possible(self):
        # The first deposit has an incompatible improvement. The second
        # can start a job or be repaired. The third may already supply it.
        LuaRuntime().execute("""
            local function zero()return 0 end
            local center={GetIndex=zero,GetX=zero,GetY=zero}
            local profile={district={Index=2},resources={[8]=true},specialty={[9]=true}}
            local validHosts={[2]={[8]={[6]=true},[9]={[6]=true}}}
            local GameInfo={Improvements={[6]={}}}
            local PlayersVisibility={{IsRevealed=function()return true end}}
            local Players={{}}
            local function visibleResource()return true end
            local ImprovementBuilder={CanHaveImprovement=function(p,ix,pid)
                return ix==6 and pid==1 and p.canBuild
            end}
            local plots={}
            local function deposit(dir,resource,imp,damaged)
                plots[dir]={GetX=zero,GetY=zero,canBuild=true,
                    GetIndex=function()return dir+10 end,
                    GetResourceType=function()return resource end,
                    GetOwner=function()return 1 end,GetDistrictType=function()return -1 end,
                    GetImprovementType=function()return imp end,
                    IsImprovementPillaged=function()return damaged end}
            end
            local Map={GetAdjacentPlot=function(x,y,d)return plots[d]end}
        """ + section('local function inspectRing(', 'local replacements={}') + """
            deposit(0,8,7,false);deposit(1,8,-1,false);deposit(2,8,-1,false)
            deposit(3,9,-1,false);plots[3].canBuild=false
            deposit(4,9,6,true)
            local function review()return inspectRing(center,profile,1,{},true)end
            local r=review()
            assert(r.baseJob and r.baseJobs==2 and r.basePlot==plots[1] and r.baseWorking==0)
            assert(r.specJob and r.specJobs==1 and r.specPlot==plots[4] and r.specWorking==0)
            assert(not r.baseRecovery and not r.specRecovery)
            local function recovery()
                -- Match the strategy pass. A low-cost supply count precedes
                -- the legality check and must not hide a rebuild opportunity.
                local snapshot={recovery=true}
                local count=inspectRing(center,profile,1,snapshot,false)
                local jobs=inspectRing(center,profile,1,snapshot,true)
                assert(count.baseWorking==jobs.baseWorking)
                assert(jobs==inspectRing(center,profile,1,snapshot,true))
                return jobs
            end
            r=recovery()
            assert(r.baseRecovery.plot==11 and r.baseRecovery.job==6 and not r.baseRecovery.repair)
            assert(r.specRecovery.plot==14 and r.specRecovery.repair)
            deposit(2,8,6,true)
            assert(recovery().baseRecovery.plot==12)
            deposit(2,8,6,false);deposit(5,9,6,false)
            r=review()
            assert(r.basePlot==plots[2] and r.specPlot==plots[5])
            plots[2],plots[5],plots[4]=nil,nil,nil
            plots[1].canBuild=false
            r=review()
            assert(not r.baseJob and r.basePlot==plots[0] and r.specPlot==plots[3])
            assert(not recovery().baseRecovery)
        """)

    def test_saved_footprints_wake_on_harvest_or_cross_city_displacement(self):
        LuaRuntime().execute(SETUP + MODEL + """
            local displaced=servicePolicy.exchangeDisplaced
            profiles[2].resources={[9]=true}
            local resource=9
            supplier.GetResourceType=function()return resource end
            assert(not displaced(city,1))
            assess(200)
            assert(stored.CSC_AI_LITE_EXCHANGE_target==14)
            assert(not displaced(city,1))
            assert(not displaced(city,3))
            resource=-1
            assert(displaced(city,1))
            resource=9
            b.GetDistrictType=function()return 6 end
            assert(not displaced(city,1)) -- actual planned customer
            b.GetDistrictType=function()return 13 end
            assert(displaced(city,1)) -- Wonder used the host site
            b.GetDistrictType=function()return -1 end
            supplier.GetOwner=function()return 3 end
            assert(displaced(city,1))
            supplier.GetOwner=function()return 1 end
            q.GetDistrictType=function()return 8 end
            assert(displaced(city,1))
            assert(stored.CSC_AI_LITE_EXCHANGE_since==200)
        """)

    def test_trial_withdraws_only_when_a_completed_seller_needs_the_slot(self):
        from lite_working_input import build
        # A saved choice points to one Farm. The competing Quarter may
        # consume the other. The ordinary last-copy rule misses that case.
        source=section('local function inspectRing(', '-- The ordinary turn pass rotates')
        model=build(source.encode()).decode().split('-- Exchange planning.',1)[1]
        model=model[model.index('\n')+1:]
        LuaRuntime().execute(SETUP + model + """
            local chosen={quarter=2,source=9,target=12,step='customer',completedSeller=true}
            local ring={basePlot=supplier,base=2,baseWorking=2,workingBases={[10]=true,[11]=true}}
            local cap={used=2,allowed=3}
            local s={chosenExchange=chosen,supplierRings={[2]={[9]=ring}},customerCapacity=cap}
            local check=servicePolicy.exchangeConflict
            assert(check(s,3,11)=='working_base')
            assert(check(s,3,10)=='working_base' and not check(s,3,14))
            chosen.completedSeller=false;assert(not check(s,3,11))
            chosen.completedSeller=true;cap.allowed=4;assert(not check(s,3,11))
            cap.allowed=2;assert(check(s,3,11)=='working_base')
            chosen.step='layout';assert(not check(s,3,11))
        """)

    def test_conflicting_quarter_cannot_spend_an_unfounded_partners_only_input(self):
        LuaRuntime().execute(SETUP + MODEL + """
            local chosen={quarter=2,source=9,target=12,step='layout'}
            local ring={basePlot=supplier,base=1,baseWorking=0}
            local rival={basePlot=supplier,base=1,baseWorking=1}
            local s={chosenExchange=chosen,supplierRings={[2]={[9]=ring},[3]={[14]=rival}}}
            local check=servicePolicy.exchangeConflict
            assert(check(s,3,10)=='base' and check(s,3,12)=='customer')
            assert(check(s,3,9)=='quarter' and not check(s,2,9))
            assert(not check(s,3,14)) -- Two sellers can share an input.
            ring.base=2;ring.baseWorking=1
            assert(check(s,3,10)=='base')
            ring.baseWorking=2
            assert(not check(s,3,10))
            ring.baseWorking=0;ring.baseJobs=1
            assert(check(s,3,10)=='base_job')
            ring.baseJobs=2
            assert(not check(s,3,10))
            ring.specPlot=supplier;ring.spec=1;ring.specWorking=0
            assert(check(s,3,10)=='specialty')
            ring.spec=2;ring.specJobs=1
            assert(check(s,3,10)=='specialty_job')
            ring.specJobs=2
            assert(not check(s,3,10))
            ring.spec=2;ring.specWorking=2
            assert(not check(s,3,10))
            rival.basePlot=q
            assert(check(s,3,14)=='dependent')
            s.chosenExchange=nil;s.waitingExchange=chosen
            assert(check(s,3,12)=='customer')
            s.waitingExchange=nil
            assert(not check(s,3,12))
        """)

    def test_customer_terrain_can_change_the_quarter_cue_before_either_is_founded(self):
        LuaRuntime().execute(SETUP + """
            local landscape={}
            local calls=0
            local function ordinaryAdjacency(row)
                calls=calls+1
                local value=siteYield[row.geometry.index]
                if value then return {GOLD=value} end
            end
        """ + section('local function rank(site, spec)', '-- City survey cache.') + MODEL + """
            local profile={district={Index=2}}
            local function candidate(i,target,tag)
                local plot=tile(i,-1)
                plot.GetRiverCrossingCount=function()return 0 end
                plot.IsHills=function()return false end
                return {plot=plot,baseCount=1,materialTerrain={GRASS=true},partnerValue=16,customerRank=0,
                        geometry={index=i,neighbors=6,unknown=0,clues={[tag]=2},openOwned={target}}}
            end
            local function survey()
                local s={candidates={{plot=a,index=12},{plot=b,index=14}},threats={},
                         projected={[2]={[8]={target=12,host=6},[9]={target=14,host=6}}}}
                return s,{candidate(8,a,'FEATURE_A'),candidate(9,b,'FEATURE_B')}
            end
            local function choose(s,items)
                servicePolicy.compareOpenings(city,1,profile,items,s,70)
                return findCue(items,profile).target
            end
            local s,items=survey()
            assert(findCue(items,profile).target==8)
            assert(choose(s,items)==9 and calls==2)
            assert(s.projected[2][9].target==14 and items[2].partnerValue==24)
            -- A promised district can affect the Quarter's location
            -- before its unlock. The separate admission test stays closed.
            local canPlan=servicePolicy.canPlanDistrict
            servicePolicy.missingDistrict=canPlan
            servicePolicy.canPlanDistrict=function()return false end
            workshop=0
            s,items=survey()
            assert(choose(s,items)==9 and calls==4)
            assert(not servicePolicy.canPlanDistrict(city,1,host))
            workshop=1
            s,items=survey()
            assert(choose(s,items)==8 and calls==4)
            workshop=0;exists=true
            s,items=survey()
            assert(choose(s,items)==8 and calls==4)
            exists=false;servicePolicy.canPlanDistrict=canPlan
            -- An overlapping footprint is read once per review. Rerunning
            -- with new game state may reverse the preference.
            s,items=survey()
            items[2].geometry.openOwned={a,b}
            siteYield[12]=3
            assert(choose(s,items)==8 and calls==6 and s.projected[2][9].target==12)
            s,items=survey()
            siteYield[14]=5
            s.threats[14]={}
            assert(choose(s,items)==8 and calls==7)
            s,items=survey()
            items[1].partnerValue=40
            assert(choose(s,items)==8 and calls==7)
            s,items=survey()
            exists=true
            assert(choose(s,items)==8 and calls==7)
            exists=false
            s,items=survey()
            s.openingReads=23
            assert(choose(s,items)==8 and calls==8 and s.openingReads==24)
            assert(items[1].partnerValue==16 and items[2].partnerValue==16)
            s,items=survey()
            items[2].protected=true
            assert(choose(s,items)==8 and calls==8)
            s,items=survey()
            siteYield[12]=nil
            assert(choose(s,items)==9 and calls==10 and items[2].partnerValue==28)
        """)

    def test_invested_supplier_requires_a_real_operating_producer_and_a_legal_successor(self):
        LuaRuntime().execute(SETUP + """
            local prerequisites={[102]={101}}
            local stageByBuilding={PARENT=2}
            local damaged,location=false,9
            GameInfo.Buildings={[102]={Hash=70},[101]={BuildingType='PARENT'}}
            city.GetBuildings=function()
                return {HasBuilding=function(_,i)return i==101 end,
                    IsPillaged=function()return damaged end,GetBuildingLocation=function()return location end}
            end
        """ + MODEL + """
            local plan=assess(125).chosenExchange
            local function eligible()
                return servicePolicy.investedSeller(plan,1,ExposedMembers.CSC_Adjacency,{})
            end
            assert(eligible())
            remote=true;assert(not eligible())
            remote=false;damaged=true;assert(not eligible())
            damaged=false;location=12;assert(not eligible())
            location=9;admitted=false;assert(not eligible())
            admitted=true;plan.working=false;assert(not eligible())
            plan.working=true;stageByBuilding.PARENT=nil;assert(not eligible())
        """)

    def test_supplier_guard_survives_a_failed_customer_search_only_while_exact(self):
        LuaRuntime().execute("""
            local servicePolicy,DB,patternKey={},{MakeHash=function(k)return k end},'bundle'
            local ids,props={},{}
            for i,term in ipairs({'P_TERRAIN_PLAINS_AT_2','P_TERRAIN_TUNDRA_AT_4',
                    'N_TERRAIN_GRASS_AT_2','N_TERRAIN_GRASS_HILLS_AT_1','N_TERRAIN_TUNDRA_AT_5'}) do
                local id='CSC_AI_SERVICE_SITE_WEIGHTED_HUB__'..term
                ids[i]={ModifierId=id}
                props['bundle'..i]=id
                props[id]=1
            end
            props.bundleCOUNT=5
            local GameInfo={Modifiers=function()
                local i=0
                return function()i=i+1;return ids[i] end
            end}
            local city={GetID=function()return 3 end,GetProperty=function(_,k)return props[k]end,
                SetProperty=function(_,k,v)props[k]=v end}
            local function makeWeightedCustomerSolver()error('second solver search')end
            local reserved=0
            function servicePolicy.reserveCustomerClue(_,_,kind)
                assert(kind=='HUB');reserved=reserved+1
            end
        """ + SITE_GATES + section('local patternIds={}', 'function servicePolicy.clear(city,center)') + """
            local risk={site={index=3017},geometry={known=true,clues={TERRAIN_TUNDRA=5,TERRAIN_GRASS_HILLS=1}}}
            local rival={geometry={known=true,clues={TERRAIN_TUNDRA=5}}}
            local guard={host={DistrictType='HUB',Index=6},target=risk,rows={risk,rival}}
            local snapshot={retryGuardHost=6,exactGuard=guard}
            assert(servicePolicy.finishGuard(city,city,5,130,snapshot))
            assert(props.bundleCOUNT==5 and reserved==5)
            guard.host.DistrictType='HARBOR';assert(not recheckGuard(city,guard))
            guard.host.DistrictType='HUB'
            rival.geometry.known=false;assert(not recheckGuard(city,guard))
            rival.geometry.known=true
            risk.geometry.clues.TERRAIN_GRASS_HILLS=0;assert(not recheckGuard(city,guard))
            risk.geometry.clues.TERRAIN_GRASS_HILLS=1
            rival.geometry.clues.TERRAIN_TUNDRA=4
            assert(not servicePolicy.finishGuard(city,city,5,131,snapshot))
            assert(not props.bundleCOUNT)
            for _,r in ipairs(ids) do assert(props[r.ModifierId]==0) end
        """)

    def test_graded_clue_must_identify_exactly_one_target_and_retire_on_handoff(self):
        LuaRuntime().execute("""
            local id='CSC_AI_CUSTOMER_HINT_HUB__TERRAIN_GRASS_PLUS_3'
            local ids={[id]=id}
            local servicePolicy,DB,patternKey={},{MakeHash=function(k)return k end},'bundle'
            local GameInfo={Modifiers=function()
                local rows={{ModifierId=id}}
                return function()return table.remove(rows,1)end
            end}
            local props,bindings={},0
            local city={GetID=function()return 3 end,GetProperty=function(_,k)return props[k]end,
                SetProperty=function(_,k,v)props[k]=v end,
                AttachModifierByID=function(_,name)assert(name==id);bindings=bindings+1 end}
            local function print()end
        """ + section('local function solveCustomerPattern(', 'local function makeWeightedCustomerSolver(')
            + SITE_GATES + section('local patternIds={}', 'function servicePolicy.clear(city,center)') + """
            local target={premium='HUB',geometry={clues={TERRAIN_GRASS=1},unknown=0}}
            local rival={frontier=true,geometry={clues={},unknown=0}}
            local function solve()return solveCustomerPattern({target,rival},target)end
            local pattern=solve()
            assert(pattern.gain==3 and #pattern.terms==1 and pattern.terms[1].id==id)
            local host={DistrictType='HUB'}
            assert(publishCustomerPattern(city,city,1,host,pattern,7,125))
            assert(publishCustomerPattern(city,city,1,host,pattern,7,126))
            assert(bindings==1 and props[id]==1)
            servicePolicy.retirePattern(city,city,1)
            assert(props[id]==0 and not props.bundleCOUNT)
            props[id]=1 -- Ordinary single hint takes over the same key.
            publishCustomerPattern(city,city,1)
            assert(props[id]==1)
            rival.geometry.unknown=1;assert(not solve())
            rival.geometry.unknown=0;rival.geometry.clues.TERRAIN_GRASS=1;assert(not solve())
            rival.frontier=false;rival.sharedPoint=true;assert(solve().gain==1)
            rival.geometry.clues={};ids[id]=nil;assert(solve().gain==1)
            ids[id]=id;target.geometry.clues.TERRAIN_GRASS=2;assert(solve().gain==2)
        """)

    def test_published_modifier_moves_to_the_better_site_and_withdraws_on_foundation(self):
        # Exercise the actual single-clue pass, multi-clue solver and city
        # property writer in sequence. Both sites offer distinct, safe clues.
        fixture = SETUP + """
            local Players={[1]={}}
            host.DistrictType='HUB'
            profiles[2].district={Index=2};profiles[2].customers={[6]=true}
            local partners={[2]={[6]=host}}
            districts.HasDistrict=function(_,ix)return (ix==2 and active) or exists end
            local key='single'
            local patternKey='signed'
            local function clearCustomer() stored.single=nil end
            function servicePolicy.requestInvestments()end
            function servicePolicy.offerLocalTrades()end
            local function customerCue()error('second publisher competed with the plan')end
            function servicePolicy.readBuildingPlan()end
            function servicePolicy.selectBuildings()end
            local function requestStandingCustomer()end
            local function siteAllowance()return active and 3 or 1 end
            local function openCustomerSite()return true end
            local function noWorse(l,r)return l.GOLD>=r.GOLD,l.GOLD>r.GOLD end
            local DB={MakeHash=function(k)return k end}
            city.AttachModifierByID=function()end
            local first='CSC_AI_SERVICE_SITE_HUB__P_A'
            local second='CSC_AI_SERVICE_SITE_HUB__P_B'
            GameInfo.Modifiers=function()
                local m={{ModifierId=first},{ModifierId=second}}
                return function()return table.remove(m,1)end
            end
            local Game={GetCurrentGameTurn=function()return 60 end}
            servicePolicy.wantDistrict=function()assert(active,'speculative city-wide boost')end
            local function makeWeightedCustomerSolver()return nil,0,0 end
        """
        LuaRuntime().execute(fixture +
            section('local function reviewIndustry(',
                    '-- AI Lite gives a customer site') +
            section('local function solveCustomerPattern(', 'local function makeWeightedCustomerSolver(') +
            SITE_GATES + section('local patternIds={}', 'function servicePolicy.clear(city,center)') +
            section('local function addCustomerSites(', '-- The city can only plan') +
            section('local function followsCursor(', 'servicePolicy.deferFirstReview=true') +
            MODEL + """
                local function site(plot,clue)
                    local index=plot:GetIndex()
                    return {plot=plot,index=index,geometry={index=index,known=true,unknown=0,clues={[clue]=1}}}
                end
                local function review(t)
                    local s={candidates={site(a,'A'),site(b,'B')},frontier={},coastalFrontier={}}
                    servicePolicy.beginExchange(city,1,s)
                    local plans={}
                    if not active then
                        plans[2]=9
                        s.projected[2]={[9]={host=6,target=12}}
                    end
                    servicePolicy.selectExchange(city,1,s,plans)
                    servicePolicy.review(city,city,1,t,s,plans)
                    servicePolicy.finishExchange(city,1,t,s)
                    return s.actualCustomer and s.actualCustomer.plot,s.chosenExchange and s.chosenExchange.step
                end
                assert(review(60)==14 and stored[second]==1 and stored.single==nil)
                siteYield[12]=2
                assert(review(65)==14 and stored.CSC_AI_LITE_EXCHANGE_since==60)
                siteYield[12]=3
                assert(review(70)==12 and stored.CSC_AI_LITE_EXCHANGE_target==12)
                assert(stored[first]==1 and stored[second]==0)
                exists=true
                assert(not review(71) and stored[first]==0 and not stored.CSC_AI_LITE_EXCHANGE_target)
                -- A new opening should keep the seller while replacing
                -- the first possible footprint with the stronger one.
                active,exists=false,false
                siteYield[12]=1
                local plot,step=review(72)
                assert(plot==14 and step=='layout' and stored[second]==1)
                assert(stored.CSC_AI_LITE_EXCHANGE_source==9 and stored.CSC_AI_LITE_EXCHANGE_target==14)
                admitted=false
                assert(not review(73) and stored[second]==0)
                assert(stored.CSC_AI_LITE_EXCHANGE_target==14 and stored.CSC_AI_LITE_EXCHANGE_since==72)
                admitted=true
                -- On equal yields the previous miss rotates to the other
                -- safe site. Carry that actual publication through reload.
                siteYield[12]=2
                stored.CSC_AI_LITE_CUSTOMER_RETRY_1_HOST=6
                stored.CSC_AI_LITE_CUSTOMER_RETRY_1_6=14
                assert(review(74)==12 and stored.CSC_AI_LITE_EXCHANGE_target==12)
                active=true
                plot,step=review(75)
                assert(plot==12 and step=='customer')
                assert(stored.CSC_AI_LITE_EXCHANGE_since==74)
            """)

    def test_customer_footprint_preempts_even_a_connected_quarter(self):
        grade = section('    function servicePolicy.gradeQuarterLayout(', '\nend\n\nlocal patternIds')
        LuaRuntime().execute(SETUP + grade + """
            local p={district={Index=2},customers={[6]=true}}
            local s={hasQuarter=true,focus={target=12,ready=true}}
            local function item(i)
                return {geometry={districts={6},index=i},partnerValue=0}
            end
            local contested,free=item(12),item(14)
            servicePolicy.gradeQuarterLayout(contested,p,1,city,s)
            servicePolicy.gradeQuarterLayout(free,p,1,city,s)
            assert(contested.skipLayoutCue and not free.skipLayoutCue and free.partnerValue==16)
        """)

    def test_new_customer_wakes_both_cities_once_even_after_load(self):
        callbacks = section('local function wakeCustomerNeighbors(', 'local function buildingChanged(')
        LuaRuntime().execute(SETUP + """
            local buyerHosts={[2]={[3]=true}}
            local CityManager={GetCity=function()return city end}
            local function eligibleSeat()return true end
            local wakes={}
            local function wakeCity(c,reason)wakes[#wakes+1]={c:GetID(),reason}end
            a.GetDistrictType=function()return 6 end
            a.GetProperty=city.GetProperty;a.SetProperty=city.SetProperty
            Map.GetAdjacentPlot=function()return q end
            remote=true
        """ + callbacks + """
            districtAdded(1,111,7,12,0,6)
            districtAdded(1,111,7,12,0,6)
            assert(#wakes==2 and wakes[1][1]==7 and wakes[2][1]==21)
            b.GetDistrictType=function()return 999 end
            b.GetProperty=city.GetProperty;b.SetProperty=city.SetProperty
            city:SetProperty('CSC_AI_LITE_EXCHANGE_target',14)
            districtAdded(1,113,7,14,0,999)
            assert(#wakes==3 and wakes[3][2]=='exchange_displaced')
        """)

    def test_retains_link_on_growth_reloads_changes_supplier_and_releases(self):
        LuaRuntime().execute(SETUP + MODEL + """
            local s=assess(70)
            assert(s.focus.target==14 and s.focus.ready and s.focus.since==70)
            siteYield[12]=2
            admitted=false
            s=assess(75)
            assert(s.focus==nil and s.waitingExchange.target==14)
            -- Recreate all planner functions and caches, leaving only saved city properties.
        """ + MODEL + """
            admitted=true
            ring.basePlot=tile(25,-1)
            s=assess(80)
            assert(s.focus.target==14 and s.focus.supplier==25 and s.focus.since==70)
            siteYield[12]=3
            s=assess(81)
            assert(s.focus.target==12 and s.focus.since==81)
            a.GetDistrictType=function()return 999 end
            assert(assess(82).focus.target==14)
            ring.baseWorking=0;ring.baseJob=true
            assert(not assess(83).focus.ready)
            ring.baseJob=false;ring.base=0
            assert(not assess(84).focus and not next(stored))
        """)

    def test_customer_first_cross_city_and_transfer(self):
        LuaRuntime().execute(SETUP + MODEL + """
            active=false;exists=true
            b.GetDistrictType=function()return 6 end
            ring.hosts={b}
            assess(10,{[2]=9})
            local s=assess(20,{[2]=9})
            assert(s.priorExchange.since==10 and s.priorExchange.host==6)
            -- The actual foundation takes over from the speculative plan.
            active=true
            assert(not assess(21).focus and not next(stored))
            exists=false;remote=true;ring.hosts={}
            s=assess(25)
            assert(s.focus.seller==21 and s.focus.target==12)
            stored.CSC_AI_LITE_EXCHANGE_owner=9
            s=assess(30)
            assert(not s.priorExchange and s.focus.since==30)
            pillaged=true
            assert(not assess(35).focus and not next(stored))
        """)

    def test_existing_buyer_beats_a_speculative_customer_before_publication(self):
        LuaRuntime().execute(SETUP + MODEL + """
            local site=tile(28,-1)
            local shrine=tile(31,6)
            profiles[4]={};serviceHosts[4]={[3]=3}
            local function decide(operating)
                ring.hosts={shrine}
                local s={candidates={{plot=a,index=12},{plot=b,index=14}}}
                servicePolicy.beginExchange(city,1,s)
                s.operatingBuyers={[4]={[31]=operating}}
                servicePolicy.selectExchange(city,1,s,{[4]=28})
                return s
            end
            -- A working producer keeps the advantage until the rival
            -- buyer is operating and the supply/adjacency balance shifts.
            assert(decide(0).chosenExchange.step=='customer')
            siteYield[14]=0;siteYield[12]=0
            local s=decide(8)
            assert(s.preferQuarter and not s.focus and s.chosenExchange.source==28)
            servicePolicy.finishExchange(city,1,88,s)
            assert(stored.CSC_AI_LITE_EXCHANGE_target==31)
            admitted=false
            assert(decide(8).chosenExchange.step=='quarter')
        """)

    def test_saved_link_tracks_the_publishers_alternative(self):
        LuaRuntime().execute(SETUP + MODEL + """
            local s={candidates={{plot=a,index=12},{plot=b,index=14}}}
            servicePolicy.beginExchange(city,1,s)
            servicePolicy.selectExchange(city,1,s,{})
            assert(s.focus.target==14)
            s.actualCustomer={host=6,plot=12}
            servicePolicy.finishExchange(city,1,67,s)
            assert(stored.CSC_AI_LITE_EXCHANGE_target==12)
        """)

    def test_protect_one_input_among_the_seventeen_scone_hub_sites(self):
        # T130. The Flax and both safe river sites have five Tundra
        # neighbors. Include all the unowned options in the cancellation.
        LuaRuntime().execute("local unpack=unpack or table.unpack\n" +
            section('local weightedMissMemo=', '-- Compile the same authored Service') + """
            local rows={}
            local keys={'TERRAIN_GRASS','TERRAIN_GRASS_HILLS','TERRAIN_PLAINS','TERRAIN_TUNDRA',
                        'TERRAIN_TUNDRA_HILLS','TERRAIN_SNOW','TERRAIN_COAST','FEATURE_FOREST','FEATURE_MARSH'}
            local rings={
                {1,1,3,1,0,0,0,0,1},{2,0,2,2,0,0,0,1},{2,0,0,4,0,0,0,0,1},
                {0,1,0,5},{0,0,0,5,1},{1,0,0,5},{1,1,0,4,0,0,0,1},
                {0,0,0,3,1,2},{0,0,0,2,1,3},{0,0,0,5,1,0,0,3},{0,0,0,5,0,1,0,1},
                {0,0,0,3,1,2},{0,0,0,1,1,4},{0,0,0,2,1,2,1,1},{0,0,0,3,0,2,1,1},
                {0,0,0,1,1,4},{0,0,0,0,1,4,1}}
            for i,counts in ipairs(rings) do
                local clues={}
                for j,n in ipairs(counts) do if n>0 then clues[keys[j]]=n end end
                rows[i]={geometry={known=true,clues=clues}}
            end
            local target=rows[4]
            local positive=makeWeightedCustomerSolver(rows,'HUB')
            assert(not positive(target))
            local solve=makeWeightedCustomerSolver(rows,'HUB',true)
            local guard=solve(target)
            assert(guard.gain==-1 and #guard.terms==5)
            for i,row in ipairs(rows) do
                local total=0
                for _,term in ipairs(guard.terms) do
                    assert(term.id:find(term.negative and '__N_' or '__P_'))
                    total=total+(term.negative and -1 or 1)*math.floor((row.geometry.clues[term.clue] or 0)/term.tiles)
                end
                assert(total==(i==4 and -1 or 0))
            end
            rows[17].geometry.known=false
            assert(not makeWeightedCustomerSolver(rows,'HUB',true))
        """)

    def test_exact_rescue_cancels_every_rival_and_forgets_changed_geometry(self):
        LuaRuntime().execute("local unpack=unpack or table.unpack\n" +
            section('local weightedMissMemo=', '-- Compile the same authored Service') + """
            -- The target touches A. Neighbors touch AB, BC, CD, ... .
            -- Only alternating signs can cancel every rival, so the exact
            -- number of terms is known without consulting the search.
            local function chain(n)
                local rows={{geometry={known=true,clues={TERRAIN_1=1}}}}
                for i=2,n do
                    rows[i]={geometry={known=true,clues={
                        ['TERRAIN_'..(i-1)]=1,['TERRAIN_'..i]=1}},frontier=true}
                end
                return rows
            end
            for n=1,6 do
                local rows=chain(n)
                local solve,k,initial=makeWeightedCustomerSolver(rows,'HUB')
                local pattern,work=solve(rows[1])
                assert(k==n and pattern.gain==1 and #pattern.terms==n)
                assert((work>initial)==(n>=5))
                for i,row in ipairs(rows) do
                    local sum=0
                    for _,term in ipairs(pattern.terms) do
                        local hits=row.geometry.clues[term.clue] or 0
                        sum=sum+(term.negative and -1 or 1)*math.floor(hits/term.tiles)
                    end
                    assert(sum==(i==1 and 1 or 0))
                end
            end
            local rows=chain(7)
            for review=1,2 do
                local solve,k,initial=makeWeightedCustomerSolver(rows,'HUB')
                local pattern,work=solve(rows[1])
                assert(not pattern and (work==initial)==(review==2))
            end
            rows[7].geometry.clues={}
            local solve=makeWeightedCustomerSolver(rows,'HUB')
            assert(#solve(rows[1]).terms==6)
            rows[2].geometry.known=false
            assert(not makeWeightedCustomerSolver(rows,'HUB'))
            assert(not makeWeightedCustomerSolver(chain(31),'HUB'))
        """)

    def test_higher_gain_is_limited_to_eligible_exchanges(self):
        LuaRuntime().execute(section('local function solveCustomerPattern(',
                                    'local function makeWeightedCustomerSolver(') + """
            local t={geometry={unknown=0,clues={A=2,B=1}}}
            local r={geometry={unknown=0,clues={C=1}}}
            assert(solveCustomerPattern({t,r},t).gain==2)
            t.ready=true;t.headroom=3
            assert(solveCustomerPattern({t,r},t).gain==3)
            t.headroom=1
            assert(solveCustomerPattern({t,r},t).gain==1)
            t.headroom=0
            assert(not solveCustomerPattern({t,r},t))
        """)
