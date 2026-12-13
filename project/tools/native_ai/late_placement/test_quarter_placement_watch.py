"""Verify observational attribution without making a game decision or score write."""
import json
from pathlib import Path
import unittest
from lupa.lua51 import LuaRuntime
from driver import lua
from placement_watch_results import parse

SOURCE=Path(__file__).with_name('quarter_placement_watch.lua').read_text(encoding='utf-8')


class PlacementWatch(unittest.TestCase):
    def setUp(self):
        self.vm=LuaRuntime()
        self.vm.execute('''
rows={};print=function(...)local t={...};for i,v in ipairs(t)do t[i]=tostring(v)end;rows[#rows+1]=table.concat(t,'\t')end
turn=150;complete=false;trace='{"records":[]}'
local function event()return {Add=function(f)return f end}end
Events={DistrictAddedToMap=event(),DistrictBuildProgressChanged=event()}
Events.UnitOperationStarted={Add=function(f)onOperation=f end}
UnitOperationTypes={HARVEST_RESOURCE=42}
CSC_OBSERVE_SUPPLIER_LOSS={[1]=true}
Events.DistrictAddedToMap.Add=function(f)added=f end
Events.DistrictBuildProgressChanged.Add=function(f)progress=f end
GameEvents={OnGameTurnStarted={Add=function(f)poll=f end}}
Game={GetCurrentGameTurn=function()return turn end}
district={IsComplete=function()return complete end}
plot={GetIndex=function()return 1062 end,IsRiver=function()return false end,IsHills=function()return false end}
Map={GetPlot=function()return plot end,GetAdjacentPlots=function()return {}end}
local empty={Members=function()return function()end end}
city={GetDistricts=function()return {GetNumDistricts=function()return 0 end}end}
Players={[1]={GetCities=function()return empty end,GetDistricts=function()return {FindID=function()return district end}end}}
CityManager={GetCity=function()return city end}
PlayerManager={GetAlive=function()return {}end}
GameInfo={Resources={},Improvements={}}
GameInfo.Districts=function()
 local entries={{Index=6,DistrictType='DISTRICT_COMMERCIAL_HUB'},{Index=71,DistrictType='DISTRICT_TEST'}}
 local index=0
 return function()index=index+1;return entries[index]end
end
GameInfo.Districts=setmetatable({
 DISTRICT_CSC_APOTHECARIES_QUARTER={Index=72,DistrictType='DISTRICT_CSC_APOTHECARIES_QUARTER'}
},{__call=GameInfo.Districts})
GameInfo.CSC_QuarterFlowBuildings=function()
 local remaining=2
 return function()
  remaining=remaining-1
  if remaining>=0 then return {QuarterKey='APOTHECARIES'} end
 end
end
CSC_AI_DistrictBridge={Publish=function(...)args={...};return accepted,'receipt'end}
accepted=true
CSC_Adjacency={}
CSC_AI_QuarterPlacement={StageTwoProfiles=function()return {{district={Index=37,DistrictType='TAILORS'}}}end,
ReadSuppliers=function()return {base={{working=true}},specialty={}}end}
CSC_AI_QuarterAdjacencyValue=function()return {production=1,gold=0,total=1,current={production=1,gold=0},details={}}end
CE_AIDistrictScoresStatus=function()return '{"generation":3,"trace_count":1}'end
CE_AIDistrictScoresTraceRead=function()return trace end
''')
        self.vm.execute(SOURCE)

    def output(self):return '\n'.join(self.vm.globals().rows.values())

    def test_lite_industry_is_visible_before_full_registers_it(self):
        self.vm.execute('added(1,42,327684,26,14,72)')
        rows=[r for r in self.output().splitlines() if 'CSC_QUARTER_WATCH_SITE\t' in r]
        self.assertEqual(len(rows),1)
        self.assertIn('quarterType=DISTRICT_CSC_APOTHECARIES_QUARTER',rows[0])
        self.assertNotIn('CSC_QUARTER_WATCH_OTHER_DISTRICT',self.output())

    def test_supplier_watch_names_districts_from_the_loaded_ruleset(self):
        entries = [line for line in self.output().splitlines() if line.startswith('CSC_QUARTER_WATCH_DISTRICT_INDEX\t')]
        pairs = [dict(field.split('=', 1) for field in entry.split('\t')[1:]) for entry in entries]
        self.assertEqual({row['index']: row['districtType'] for row in pairs},
                         {'6': 'DISTRICT_COMMERCIAL_HUB', '71': 'DISTRICT_TEST'})

    def test_customer_receipts_support_link_identity_and_separate_reload(self):
        self.vm.execute("""
            added(1,42,327684,26,14,6)
            added(1,42,327684,26,14,6)
            progress(1,42,327684,26,14,6)
            complete=true
            progress(1,42,327684,26,14,6)
            progress(1,42,327684,26,14,6)
            progress(1,43,327684,26,14,71)
            added(2,44,327684,26,14,6)
        """)
        rows=[dict(f.split('=',1) for f in line.split('\t')[1:])
              for line in self.output().splitlines() if 'CSC_QUARTER_WATCH_OTHER_DISTRICT' in line]
        self.assertEqual([r['event'] for r in rows],['foundation','completion','first-observed'])
        self.assertEqual((rows[0]['districtID'],rows[0]['plot'],rows[1]['complete']),('42','1062','true'))
        self.assertNotIn('FAULT',self.output())

    def test_supply_recovery_requires_adjacent_turns_and_identifies_replacement(self):
        self.vm.execute("""
        district.GetID=function()return 42 end
        district.GetX=function()return 26 end
        district.GetY=function()return 14 end
        district.GetType=function()return 37 end
        city.GetID=function()return 327684 end
        city.GetDistricts=function()return {GetNumDistricts=function()return 1 end,
            GetDistrictByIndex=function()return district end}end
        Players[1].GetID=function()return 1 end
        Players[1].GetCities=function()return {Members=function()return ipairs({city})end}end
        PlayerManager.GetAlive=function()return {Players[1]}end
        Map.GetPlotByIndex=function()return {
          GetResourceType=function()return -1 end,GetDistrictType=function()return -1 end,
          GetOwner=function()return 1 end,IsImprovementPillaged=function()return false end,
          GetWonderType=function()return 19 end,GetImprovementType=function()return -1 end}end
        CSC_AI_QuarterPlacement.ReadSuppliers=function()
          local deposit=turn==150 and 1061 or (turn==152 or turn==153 or turn==156) and 1063
          return {base=deposit and {{plot=deposit,working=true,resource='WHEAT'}} or {},specialty={}}
        end
        for _,t in ipairs({150,151,152,153,154,156})do turn=t;poll()end
        """)
        log=self.output()
        self.assertNotIn('FAULT',log)
        online=[line for line in log.splitlines() if 'CSC_QUARTER_WATCH_SUPPLIER_ONLINE' in line]
        self.assertEqual(len(online),1)
        for field in ('turn=152','supplier=1063','districtID=42','class=base'):
            self.assertIn(field,online[0])
        self.assertIn('wonderAfter=19',log)

    def test_harvest_receipt_only_for_visible_unit_on_watched_seat(self):
        self.vm.execute("""
        Players[1].GetUnits=function()return {FindID=function(_,id)
            if id==8 then return {GetX=function()return 3 end,GetY=function()return 4 end}end
        end}end
        onOperation(2,8,42);onOperation(1,8,17);onOperation(1,9,42);onOperation(1,8,42)
        """)
        rows = self.output().splitlines()
        self.assertTrue(any(line.startswith('CSC_QUARTER_WATCH_HARVEST_OBSERVER\t') for line in rows))
        receipts = [line for line in rows if line.startswith('CSC_QUARTER_WATCH_HARVEST\t')]
        self.assertEqual(len(receipts),1)
        self.assertIn('plot=1062',receipts[0])
        self.assertIn('unit=8',receipts[0])

    def publish(self,version=4,bid=100):
        return self.vm.execute('return CSC_AI_DistrictBridge.Publish('+str(version)+',74,46,38,{1},'
            +lua([dict(player=1,city=327684,district=37,plot=1062,finalQ8=bid,adjacency=1)])+',"extra")')

    def test_publish_preserves_arguments_and_result(self):
        self.assertEqual(self.publish(),(True,'receipt'))
        self.assertEqual(self.vm.globals().args[7],'extra')
        self.vm.execute('accepted=false')
        self.assertEqual(self.publish(5,999),(False,'receipt'))
        self.vm.execute('added(1,42,327684,26,14,37)')
        self.assertIn('bidQ8=100',self.output())
        self.assertNotIn('bidQ8=999',self.output())

    def test_vanilla_best_reaches_planning_observer_before_quarter_filter(self):
        self.vm.execute('CSC_AI_PLANNING_WATCH={Native=function(row) vanilla=row end}')
        self.vm.globals().trace=json.dumps(dict(records=[dict(k='best',version=4,generation=3,
            player=1,city=327684,district=4,plot=1062,base=900,result=900,reason=0,
            eligible=1,reservationId=17,phase=2,existingDistrict=0)]),separators=(',',':'))
        self.vm.execute('CSC_QUARTER_PLACEMENT_WATCH.Drain()')
        record=self.vm.globals().vanilla
        self.assertEqual(record.district,4)
        self.assertEqual(record.result,900)
        self.assertEqual(record.observedTurn,150)
        self.assertEqual(record.nativeOrdinal,1)
        self.assertIsNone(record.existingDistrict)
        self.assertNotIn('CSC_QUARTER_WATCH_BEST',self.output())

    def test_foundation_and_completion_are_each_recorded_once(self):
        self.publish()
        self.vm.execute('added(1,42,327684,26,14,37);added(1,42,327684,26,14,37);complete=true;progress(1,42,327684,26,14,37);progress(1,42,327684,26,14,37)')
        self.assertEqual(self.output().count('event=foundation'),1)
        self.assertEqual(self.output().count('event=completion'),1)
        self.assertIn('millForecastTotal=1',self.output())
        self.assertNotIn('FAULT',self.output())

    def test_later_write_is_not_attributed_to_an_earlier_selection(self):
        self.publish()
        def row(kind,result):
            return dict(k=kind,version=4,generation=3,player=1,city=327684,district=37,
                        plot=1062,base=999,result=result,reason=0,eligible=1)
        self.vm.globals().trace=json.dumps(dict(records=[row('best',999),row('final',100),row('best',100)]),separators=(',',':'))
        self.publish(5)
        best=[line for line in self.output().splitlines()if line.startswith('CSC_QUARTER_WATCH_BEST')]
        self.assertEqual(len(best),2)
        self.assertNotIn('lastWriteQ8',best[0])
        self.assertIn('lastWriteQ8=100',best[1])
        self.assertIn('result=999',best[0])

    def test_instant_completion_and_rebuilt_district_have_separate_lifecycles(self):
        self.vm.execute('complete=true;added(1,42,327684,26,14,37);progress(1,42,327684,26,14,37)')
        self.assertEqual(self.output().count('event=foundation'),1)
        self.assertEqual(self.output().count('event=completion'),1)
        self.vm.execute('complete=false;added(1,43,327684,26,14,37);complete=true;progress(1,43,327684,26,14,37)')
        self.assertEqual(self.output().count('event=foundation'),2)
        self.assertEqual(self.output().count('event=completion'),2)

    def test_capture_is_not_a_new_foundation_even_if_native_id_changes(self):
        self.vm.execute('complete=true;added(1,42,327684,26,14,37);Players[2]=Players[1];added(2,99,10,26,14,37)')
        self.assertEqual(self.output().count('event=foundation'),1)
        self.assertEqual(self.output().count('event=ownership-change'),1)

    def test_stale_event_is_explicitly_deferred_not_called_a_foundation(self):
        self.vm.execute('Players[1].GetDistricts=function()return {FindID=function()return nil end}end;added(1,42,327684,26,14,37)')
        self.assertIn('CSC_QUARTER_WATCH_DEFERRED',self.output())
        self.assertNotIn('event=foundation',self.output())
        self.assertNotIn('FAULT',self.output())

    def test_observer_failure_does_not_prevent_policy_publication(self):
        self.vm.execute('CE_AIDistrictScoresStatus=function()error("reader unavailable")end')
        self.assertEqual(self.publish(),(True,'receipt'))
        self.assertIn('CSC_QUARTER_WATCH_FAULT',self.output())

    def test_result_distinguishes_loaded_and_first_observed_from_foundations(self):
        self.publish()
        self.vm.execute('added(1,42,327684,26,14,37);complete=true;progress(1,42,327684,26,14,37)')
        result=parse(self.output())
        self.assertEqual(result['summary']['foundation']['below3'],1)
        self.assertEqual(result['summary']['completion']['below3'],1)
        self.assertEqual(result['summary']['loaded']['count'],0)
        with self.assertRaisesRegex(AssertionError,'fault'):parse(self.output()+'\nCSC_QUARTER_WATCH_FAULT\terror=missing')
        partial=parse(self.output()+'\nCSC_QUARTER_WATCH_FAULT\terror=missing',allow_faults=True)
        self.assertFalse(partial['measurementComplete'])
        self.assertEqual(len(partial['faults']),1)

    def test_managed_defaults_and_consumer_phases_preserve_native_order(self):
        self.vm.execute('''
CSC_AI_DistrictBridge.Publish(4,74,46,38,{1},{},nil,nil,nil,nil,nil,nil,nil,nil,nil,nil,nil,nil,nil,
 {{player=1,district=37,fallbackQ8=-262144}})
''')
        records=[dict(k=kind,version=4,generation=3,player=1,city=327684,district=37,plot=plot,
                      base=999,result=result,reason=0,eligible=1,reservationId=17,phase=phase,existingDistrict=0)
                 for kind,plot,result,phase in [('final',1062,-262144,2),('location',1062,-262144,3),
                                                ('request',1062,-262144,5),('pv',-1,0,4),('best',1062,-262144,2)]]
        self.vm.globals().trace=json.dumps(dict(records=records),separators=(',',':'))
        self.vm.execute('CSC_QUARTER_PLACEMENT_WATCH.Drain()')
        output=self.output()
        self.assertIn('CSC_QUARTER_WATCH_LOCATION',output)
        self.assertIn('CSC_QUARTER_WATCH_REQUEST',output)
        aggregate=next(line for line in output.splitlines()if line.startswith('CSC_QUARTER_WATCH_VALUE'))
        self.assertIn('aggregate=true',aggregate)
        self.assertNotIn('existingDistrict=',aggregate)
        best=next(line for line in output.splitlines()if line.startswith('CSC_QUARTER_WATCH_BEST'))
        for field in ('fallback=true','bidQ8=-262144','reservationId=17','phase=2','lastWriteOrdinal=1','nativeOrdinal=5'):
            self.assertIn(field,best)

    def test_clean_but_interrupted_run_is_not_a_complete_measurement(self):
        partial=parse(self.output())
        self.assertTrue(partial['observerFaultFree'])
        self.assertFalse(partial['measurementComplete'])
        self.assertFalse(partial['journalDrained'])
        self.assertTrue(parse(self.output()+'\nCSC_QUARTER_WATCH_DRAINED')['measurementComplete'])


if __name__=='__main__':unittest.main()
