"""Use the actual Lite planner with deterministic city and district fixtures."""
import unittest

from lupa.lua51 import LuaRuntime

from test_lite_lifecycle import section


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
local ring={baseWorking=1,base=1,basePlot=supplier,open={[12]=true,[14]=true},hosts={}}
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
    servicePolicy.finishExchange(city,1,turn,s,plans or {})
    return s
end
"""


class Exchange(unittest.TestCase):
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
            siteYield[12]=3
            admitted=false
            s=assess(75)
            assert(s.focus==nil and s.waitingExchange.target==14)
            -- Recreate all planner functions and caches, leaving only saved city properties.
        """ + MODEL + """
            admitted=true
            ring.basePlot=tile(25,-1)
            s=assess(80)
            assert(s.focus.target==14 and s.focus.supplier==25 and s.focus.since==70)
            siteYield[12]=4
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
