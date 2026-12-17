"""Keep the extra Builder request confined to the observed foundation."""
import unittest

from lupa.lua51 import LuaRuntime
from lite_builder_delays import first_window, reservations
from lite_builder_window import variant
from rhai5_delivery import LUA, SQL
from test_lite_service_unlock import LUA as SOURCE


class BuilderWindow(unittest.TestCase):
    def test_match_only_the_first_lookup_in_the_same_job(self):
        prefix = '144, 4, Madrid, Build City Improvement, '
        start = prefix+'SUCCESS, Reserve Plot, Reserving plot 18 21'
        miss = prefix+'FAILURE, Find Available Unit, Seeking: UNIT_BUILDER'
        found = prefix+'SUCCESS, Find Available Unit, Found: UNIT_BUILDER'
        for boundary in (miss.replace('Madrid','Valencia'), miss.replace('144','145'),
                         prefix+'SUCCESS, Decode Trigger, Improve: IMPROVEMENT_FARM'):
            self.assertEqual(list(reservations([start, boundary, found],74)),
                             [(144,4,1572,'reserved')])
        rows = [start, prefix+'SUCCESS, Check Plot, Plot 18 21: Clear', miss, found]
        self.assertEqual(list(reservations(rows,74)),
                         [(144,4,1572,'reserved'),(144,4,1572,'missing')])

    def test_window_excludes_jobs_before_foundation_and_after_day_ten(self):
        jobs = {(1572,'reserved'):[138,144],(1572,'missing'):[144],(1572,'found'):[161],
                (1573,'found'):[145]}
        self.assertEqual(first_window(139,150,251,[1572],jobs),
                         dict(reserved=144,missing=144,found=None))
        jobs[1572,'found'] = [160]
        self.assertEqual(first_window(139,150,251,[1572],jobs)['found'],160)
        self.assertIsNone(first_window(139,150,160,[1572],jobs)['found'])

    def test_only_a_live_unstaffed_job_advances_the_request(self):
        for enabled in (False, True):
            trial = variant({LUA: SOURCE.encode(), SQL: b'unchanged'}, 4, 1571, enabled)
            self.assertEqual(trial[SQL], b'unchanged')
            code = trial[LUA].decode()
            vm = LuaRuntime()
            vm.compile(code)
            start = code.index('    -- Diagnostic only. Avoid extra scans')
            body = code[start:code.index('    end', start)+7]
            result = vm.execute("""
                local function test(pid,plot,exists,complete,pillaged,working,job,near)
                    local print=function() end
                    local d=exists and {IsComplete=function()return complete end,
                                        IsPillaged=function()return pillaged end}
                    local turn,builder=140,'UNIT_BUILDER'
                    local city={GetID=function()return 262147 end}
                    local site={GetIndex=function()return plot end}
                    local Players={[4]={GetProperty=function()end}}
                    local ring={baseWorking=working,baseJob=job}
                    local hasLocalWorker=function()return near end
                    local count=0
                    local function request(p,c,t,item)
                        assert(p==Players[4] and c==city and t==140 and item=='UNIT_BUILDER')
                        count=count+1
                    end
            """ + body + """
                    return count
                end
                local total=0
                for i=0,255 do
                    local function bit(n)return math.floor(i/2^n)%2==1 end
                    local calls=test(bit(0) and 4 or 3,bit(1) and 1571 or 1572,
                        bit(2),bit(3),bit(4),bit(5) and 1 or 0,bit(6),bit(7))
                    if calls>0 then assert(i==71) end
                    total=total+calls
                end
                return total
            """)
            self.assertEqual(result, int(enabled))
