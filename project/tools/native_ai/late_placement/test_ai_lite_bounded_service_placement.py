"""Exercise the two directions of the bounded Lite placement adapter."""
from pathlib import Path
import unittest

from lupa.lua51 import LuaRuntime


class BoundedServicePlacement(unittest.TestCase):
    def setUp(self):
        vm = self.vm = LuaRuntime()
        vm.execute("""
            service={stage=3}
            serviceBuyers={[37]={[6]={Innkeeper=service}}}
            servicePolicy={partnerValue=function()return 0 end}
            GameInfo={Districts={[6]={Index=6,Hash=600}}}
            replacements={}
            profile={district={Index=37},resources={[10]=true},specialty={[20]=true}}
            profiles={[37]=profile}
            legal=true; otherOwned=true; isReserved=false; candidateResource=-1
            readyBase=1; readySpec=0; alternative=2; quarterOwner=9; hasCustomer=false
            local function plot(index,x,kind,resource,owner)
                return {GetIndex=function()return index end,GetX=function()return x end,
                    GetY=function()return 0 end,GetOwner=owner,GetResourceType=resource,IsWater=function()return false end,
                    GetDistrictType=function()return kind end}
            end
            local empty=function()return -1 end
            local sameOwner=function()return 2 end
            local target=plot(101,1,-1,function()return candidateResource end,
                function()return otherOwned and 2 or 3 end)
            local rival=plot(102,2,-1,empty,sameOwner)
            local quarter=plot(200,3,37,empty,sameOwner)
            local future=plot(201,4,-1,empty,sameOwner)
            local districts={HasDistrict=function()return hasCustomer end}
            local city={GetID=function()return 1 end,GetDistricts=function()return districts end}
            local completed={IsComplete=function()return true end,IsPillaged=function()return false end,
                GetX=function()return 3 end,GetY=function()return 0 end}
            local seller={GetID=function()return quarterOwner end,
                GetDistricts=function()return {GetDistrict=function()return completed end}end}
            Players={[2]={GetEra=function()return 3 end}}
            Cities={GetPlotPurchaseCity=function()return seller end}
            Map={GetAdjacentPlot=function(x,y,direction)
                if direction==0 and x==1 then return quarter end
                if direction==0 and x==4 then return target end
            end}
            function canSiteHost(site) return legal or site.index~=101 end
            function canCityProduce() return true end
            function inspectRing() return {baseWorking=readyBase,specWorking=readySpec} end
            function ordinaryAdjacency(row) return row.geometry.index==101 and 2 or alternative end
            function noWorse(left,right) return left>=right,left>right end
            local ui={GetDistrictAdjacency=function()end}
            local function survey()return {candidates={{plot=target,index=101},{plot=rival,index=102}}}end
            function forward()
                local result=servicePolicy.discoverNeighborCustomerSites(city,2,survey(),{[101]=isReserved},ui)
                return result[6] and result[6][101]
            end
            function prospective()
                return servicePolicy.partnerValue({plot=future},profile,{materials={{id=10}}},2,city,survey())
            end
        """)
        vm.execute(Path(__file__).with_name('ai_lite_bounded_service_placement.lua').read_text())

    def test_completed_cross_city_quarter_only_guides_comparable_safe_site(self):
        self.assertEqual(self.vm.eval('forward()'), 6)
        for field, value, reset in (
            ('alternative', 3, 2), ('candidateResource', 20, -1), ('quarterOwner', 1, 9),
            ('readyBase', 0, 1), ('isReserved', 'true', 'false'), ('legal', 'false', 'true'),
        ):
            with self.subTest(field=field):
                self.vm.execute(f'{field}={value}')
                self.assertIsNone(self.vm.eval('forward()'))
                self.vm.execute(f'{field}={reset}')
        self.vm.execute('service.stage=4')
        self.assertIsNone(self.vm.eval('forward()'))
        self.vm.execute('readySpec=1')
        self.assertEqual(self.vm.eval('forward()'), 6)

    def test_future_land_customer_requires_an_owned_deposit_free_legal_footprint(self):
        self.assertEqual(self.vm.eval('prospective()'), 4)
        for field, value, reset in (
            ('candidateResource', 10, -1), ('otherOwned', 'false', 'true'),
            ('legal', 'false', 'true'), ('hasCustomer', 'true', 'false'),
        ):
            with self.subTest(field=field):
                self.vm.execute(f'{field}={value}')
                self.assertEqual(self.vm.eval('prospective()'), 0)
                self.vm.execute(f'{field}={reset}')
