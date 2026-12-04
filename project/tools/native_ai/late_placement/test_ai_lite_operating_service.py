"""Check that customer-first ranking uses real Service recipients and supply."""
from pathlib import Path
import unittest

from lupa.lua51 import LuaRuntime


class OperatingService(unittest.TestCase):
    def setUp(self):
        source = Path(__file__).with_name('ai_lite_operating_service.lua').read_text(encoding='utf-8-sig')
        fixture = """
            local function benefit(kind,recipient,era)
                return {kind=kind,era=era,subject={buildings={[recipient]=true}}}
            end
            local mappings={
                SACRISTAN={quarter='TAILORS',stage=3,effects={benefit('YIELD_PERCENT','TEMPLE')}},
                DOCKMASTER={quarter='TAILORS',stage=2,effects={benefit('NAVAL_PRODUCTION_PERCENT','LIGHTHOUSE','RENAISSANCE')}},
                STAGE4={quarter='TAILORS',stage=4,effects={benefit('TOURISM','STUDIO')}}}
            local hosts={TEMPLE={Index=1,PrereqDistrict='HOLY_SITE'},
                         LIGHTHOUSE={Index=2,PrereqDistrict='HARBOR'},
                         STUDIO={Index=3,PrereqDistrict='THEATER'}, MARKET={Index=4,PrereqDistrict='COMMERCIAL_HUB'}}
            GameInfo={Districts={DISTRICT_CSC_TAILORS_QUARTER={Index=8},HOLY_SITE={Index=9},
                        HARBOR={Index=10},THEATER={Index=11},COMMERCIAL_HUB={Index=12}},
                      Buildings=hosts,Eras={RENAISSANCE={Index=3}}}
            CSC_AI_EconomyFacts={ServiceCatalogue=function() return {byService=mappings} end}
            function include() end
            local servicePolicy={partnerValue=function() return 7 end}
            local localEra,material,receiver,works,owner
            local operatingBuyer=function() return works and 1 or 0 end
            local inspectRing=function() return material end
            Map={GetAdjacentPlot=function(_,_,dir) return dir==0 and receiver or nil end}
            Players={[5]={GetEra=function() return localEra end}}
            local profile={district=GameInfo.Districts.DISTRICT_CSC_TAILORS_QUARTER}
            local city={GetID=function() return 21 end}
        """
        driver = """
            return function(host,active,era,base,baseJob,spec,specJob,resource,buyerOwner)
                local receiverID=GameInfo.Districts[host].Index
                owner,works,localEra=buyerOwner,active,era
                material={baseWorking=base,baseJob=baseJob,specWorking=spec,specJob=specJob}
                receiver={GetDistrictType=function() return receiverID end,GetIndex=function() return 10 end,
                          GetOwner=function() return owner end}
                local candidate={plot={GetX=function() return 0 end,GetY=function() return 1 end,
                                     GetResourceType=function() return resource end}}
                return servicePolicy.partnerValue(candidate,profile,{districts={receiverID},materials={true}},5,city,{})
            end
        """
        self.rate = LuaRuntime().execute(fixture + source + driver)

    def test_only_the_real_operating_service_recipient_gets_the_premium(self):
        self.assertEqual(self.rate('HOLY_SITE', True, 3, 1, False, 0, False, -1, 5), 31)
        self.assertEqual(self.rate('COMMERCIAL_HUB', True, 3, 1, False, 0, False, -1, 5), 7)
        self.assertEqual(self.rate('HOLY_SITE', False, 3, 1, False, 0, False, -1, 5), 7)
        self.assertEqual(self.rate('HOLY_SITE', True, 3, 1, False, 0, False, -1, 6), 7)

    def test_an_actionable_supplier_gets_a_smaller_premium(self):
        self.assertEqual(self.rate('HOLY_SITE', True, 3, 0, True, 0, False, -1, 5), 19)
        self.assertEqual(self.rate('HOLY_SITE', True, 3, 0, False, 0, False, -1, 5), 7)
        self.assertEqual(self.rate('HOLY_SITE', True, 3, 1, False, 0, False, 4, 5), 7)

    def test_stage_four_needs_specialty_and_naval_value_respects_era(self):
        self.assertEqual(self.rate('THEATER', True, 3, 1, False, 0, False, -1, 5), 7)
        self.assertEqual(self.rate('THEATER', True, 3, 1, False, 0, True, -1, 5), 19)
        self.assertEqual(self.rate('HARBOR', True, 3, 1, False, 0, False, -1, 5), 31)
        self.assertEqual(self.rate('HARBOR', True, 4, 1, False, 0, False, -1, 5), 7)
