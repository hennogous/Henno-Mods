"""Verify that the two sandbox readers inspect identical items and turns."""
import unittest

from lupa.lua51 import LuaRuntime

from lite_queue_audit import HERE, read, summarize


class QueueAudit(unittest.TestCase):
    def test_compare_two_kinds_and_a_zero(self):
        lines = []
        for context in ('UI', 'Gameplay'):
            vm = LuaRuntime()
            vm.globals().auditContext = context
            vm.globals().emit = lines.append
            vm.execute("""
                local function print(...)
                    local t={}
                    for i,v in ipairs({...}) do t[i]=tostring(v) end
                    emit(table.concat(t,'\\t'))
                end
                local function it(rows)
                    local i=0
                    return function() i=i+1;if rows[i] then return i,rows[i] end end
                end
                local function d(id)
                    return {IsComplete=function()return false end,GetType=function()return id end}
                end
                local ds={d(6),d(7)}
                local districts={GetNumDistricts=function()return #ds end,
                    GetDistrictByIndex=function(_,i)return ds[i+1] end,Members=function()return it(ds)end}
                local queue={GetDistrictProgress=function(_,ix)return ix==6 and 15 or 0 end,
                    GetBuildingProgress=function()return 1 end,
                    GetCurrentProductionTypeHash=function()return 77 end,
                    CurrentlyBuilding=function()return 'MARKET' end,
                    HasDistrictProductionProgress=function(_,a,b)return b==6 end,
                    HasBuildingProductionProgress=function(_,a,b)return b==8 end}
                local city={GetID=function()return 2 end,GetBuildQueue=function()return queue end,
                    GetDistricts=function()return districts end}
                local Game={GetCurrentGameTurn=function()return 110 end}
                local GameInfo={Buildings={MARKET={Index=8},[77]={Index=8}}}
                local Players={[1]={GetCities=function()return {Members=function()return it({city})end}end}}
                local auditSeats={[1]=true}
            """ + read(HERE/'observe_lite_queue.lua'))
        report = summarize(lines)
        self.assertEqual(report['counts']['District'], dict(positive=1, zero=1, one_mismatch=1, two_mismatch=0))
        self.assertEqual(report['counts']['Building']['one_mismatch'], 1)
        self.assertEqual(report['counts']['Building']['two_mismatch'], 0)
        self.assertEqual(summarize(lines[:-1])['counts']['District'], dict(incomplete=2))

    def test_never_join_across_turns(self):
        lines = ['CSC_QUEUE_API\t5\tGameplay\t1\t2\tDistrict\t6\t-\tfalse\ttrue',
                 'CSC_QUEUE_API\t6\tUI\t1\t2\tDistrict\t6\t10\t-\t-',
                 'CSC_QUEUE_API_END\t5\tGameplay','CSC_QUEUE_API_END\t6\tUI']
        self.assertEqual(summarize(lines)['counts']['District'], dict(incomplete=2))
