"""Replay a recorded World Congress slot change with the same Lite build.

The study supplies the signed opening and the original deployment hashes.
Compare district yields as well as native effect churn. The only permitted
overlay is the bundled adjacency implementation. Leave subscribed files
and real gameplay state alone, and restore the installed package on exit.
"""
import argparse
from contextlib import closing
from pathlib import Path
import re
import shutil
import sqlite3
from types import SimpleNamespace

from driver import (HeldProcess, launch, load, make_probe_controller, native_inventory,
                    read, require, restore_preferences, sha, write_json)
from economy_factorial import development_package_files, native_profile, select_stack
from lightweight_guidance import observers, verify_modules
from lite_release import LiteRelease
from mature_guidance_replay import replace
from rhai5_delivery import MANIFEST
from rhai5_saved_building_replay import ReplaySession


FILES = ('CSC_AdjacencyModifiers.sql', 'CSC_AdjacencyCore.lua', 'CSC_PolicyCardEstimates.lua')
WATCH = """
local function survey()
    local t=Game.GetCurrentGameTurn()
    for _,player in ipairs(PlayerManager.GetAliveMajors()) do
        for _,city in player:GetCities():Members() do
            local districts=city:GetDistricts()
            for i=0,districts:GetNumDistricts()-1 do
                local d=districts:GetDistrictByIndex(i)
                local district=GameInfo.Districts[d:GetType()]
                local rules=CSC_Adjacency.ByDistrict[district.DistrictType]
                if rules and d:IsComplete() then
                    local p=Map.GetPlot(d:GetX(),d:GetY())
                    for _,r in ipairs(rules) do
                        if r.ModifierOwner=='PolicyModifiers' then
                            local amount=p:GetProperty('CSC_ADJ_'..r.ID..'_ENCODED_AMOUNT') or 0
                            local value=d:GetYield(GameInfo.Yields[r.YieldType].Index)
                            print('CSC_POLICY_SAMPLE',t,player:GetID(),p:GetIndex(),r.ID,amount,value)
                        end
                    end
                end
            end
        end
    end
end
GameEvents.OnGameTurnStarted.Add(survey)
print('CSC_POLICY_WATCH_READY')
"""


def check_steps(c, out):
    """Isolate the policy increment after the measured window, without saving.

    The ordinary return uses its own magnitude flags. Vary only the count
    supplied to the card on a real Hub with Economic Union. A second command
    lets the engine reconcile the change before reading the native yield.
    """
    context = 'CSC_AI_BakersGameplay'
    setup = """
local plot=Map.GetPlotByIndex(1614)
local city=Cities.GetPlotPurchaseCity(plot)
local id=GameInfo.Districts.DISTRICT_COMMERCIAL_HUB.Index
assert(city:GetOwner()==1 and plot:GetDistrictType()==id)
local district=city:GetDistricts():GetDistrict(id)
local key='CSC_ADJ_CSC_BAKERS_COMMERCIAL_HUB_FOOD_FROM_QUARTER_TOTAL'
local food=GameInfo.Yields.YIELD_FOOD.Index
local culture=Players[1]:GetCulture()
assert(culture:IsPolicyActive(GameInfo.Policies.POLICY_ECONOMIC_UNION.Index))
assert(not culture:IsPolicyActive(GameInfo.Policies.POLICY_TOWN_CHARTERS.Index))
"""
    def observe(label):
        response=c.cmd(setup+"print('CSC_POLICY_VALUE',plot:GetProperty(key),district:GetYield(food))",
                       context,'read-'+label)
        hit=re.search(r'CSC_POLICY_VALUE\s+(\d+)\s+([-\d.]+)',response)
        require(hit, 'Missing Hub reading')
        return int(hit[1]),float(hit[2])

    initial=observe('initial')
    results=[]
    try:
        for i,count in enumerate((0,1,2,3,4,5,6,0)):
            c.cmd(setup+f"plot:SetProperty(key,{count})",context,f'count-{i}')
            results.append(observe(f'count-{i}'))
    finally:
        c.cmd(setup+f"plot:SetProperty(key,{initial[0]})",context,'restore-count')
    final=observe('restored')
    write_json(out/'step-test.json',dict(initial=initial,steps=results,final=final))
    require(initial==final and [n for n,_ in results]==[0,1,2,3,4,5,6,0] and
            all(y==results[0][1]+n for n,y in results), 'Check Economic Union yield deltas')


def replay(source, pin, variant, replacement, probe=False):
    pins = load(source.parent.parent/'study.json')['pins']
    install = Path(pins['packages']['csc']['path'])
    user, saves, binary = (Path(pins[k]) for k in ('userdata','saves','binary'))
    expected = pins['packages']['csc']['files']
    saved = source/'building-replay-saves/source-175.Civ6Save'
    stamp = load(saved.with_name('receipt-175.json'))
    require(sha(saved)==stamp['sha256'] and stamp['turn']==175 and
            stamp['native_owner']==load(source/'session-owner.json'), 'Checkpoint identity changed')
    require(not native_inventory() and development_package_files(install)==expected, 'Check installed CSC and controller')
    require(native_profile(binary)==(pins['executable_sha256'],pins['core_sha256']), 'Game version changed')
    protocol = load(source/'protocol.json')
    require(not protocol.get('rhai5') and protocol['shared_save']==stamp['opening_sha256'], 'Expected standalone save')
    out = source/'policy-expiry'/variant
    out.mkdir(parents=True)
    release = LiteRelease(install/MANIFEST,out,pin)
    require(release.identity==protocol['lite_release'], 'Use original Lite pin')
    adj = install/'Lua_UI/Adjacencies'
    before = {name:(adj/name).read_bytes() for name in FILES}
    trial = {name:(replacement/name).read_bytes() for name in FILES} if replacement else before
    for name in FILES:
        (out/name).write_bytes(trial[name])
    c = make_probe_controller(out,user_root=user)
    c.study_endpoint=185
    seats=load(source/'source.json')['original_ai']
    c.observer_warning_senders=seats
    c.allow_observer_warning_dismissal=c.allow_observer_first_meet_dismissal=True
    c.allow_observer_congress_review=c.allow_one_more_turn=True
    session=ReplaySession(out,c,inventory=native_inventory,hold=HeldProcess,write=write_json)
    slot=saves/f'CSC_Congress_{stamp["sha256"][:12]}.Civ6Save'
    require(not slot.exists(),'Existing replay slot')
    shutil.copyfile(saved,slot)
    try:
        require(sha(slot)==stamp['sha256'],'Save copy differs')
        for name in FILES:
            if trial[name]!=before[name]:
                require((adj/name).read_bytes()==before[name], 'Concurrent deployment')
                replace(adj/name,trial[name])
        release.install()
        session.start(lambda:launch(SimpleNamespace(binary=binary),out))
        session.wait_context('MainMenu',600)
        select_stack(session,out,[pins['packages']['csc']['id']])
        session.load_once(slot,sha256=stamp['sha256'],native_directory=saves,turn=175,
            contexts=('GameCore_Tuner','PlotInfo','CSC_AI_Lite'),eligibility=lambda:sha(slot)==stamp['sha256'],timeout=600)
        verify_modules(session,None,out,pins['core_sha256'])
        with closing(sqlite3.connect((user/'Cache/DebugGameplay.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
            release.verify(db,False,read(user/'Logs/Lua.log'))
            rules=db.execute("""SELECT PolicyType,ModifierId FROM PolicyModifiers
                WHERE ModifierId LIKE '%CSC_ADJ_%' ORDER BY PolicyType,ModifierId""").fetchall()
            require(rules,'Missing policy rules')
            write_json(out/'policies.json',rules)
        observers(c,seats)
        require('CSC_POLICY_WATCH_READY' in c.cmd(WATCH,'CSC_AI_BakersGameplay','observe-policy-yields'),
                'Missing district readings')
        c.play_replay(185)
        if probe:
            check_steps(c,out)
    finally:
        try:
            if session.owner is not None and session.owner.poll() is None:
                session.close(restore_preferences=lambda:restore_preferences(c,out) if
                    (out/'original-preferences.json').is_file() else None,menu_timeout=600)
        finally:
            if not native_inventory():
                for name in FILES:
                    if before[name]!=trial[name] and (adj/name).read_bytes()==trial[name]:
                        replace(adj/name,before[name])
                release.restore()
                if slot.is_file() and sha(slot)==stamp['sha256']:
                    slot.unlink()
                for name in ('Lua.log','GameEffects.log','AI_GovtPolicies.csv','net_message_debug.log','Database.log'):
                    if (user/'Logs'/name).is_file():
                        shutil.copy2(user/'Logs'/name,out/name)
    require(session.closed and load(out/'preferences-restored.json')['verified']
            and development_package_files(install)==expected, 'Check restoration')
    log=read(out/'Lua.log')
    require('CSC_POLICY_SAMPLE' in log and 'CSC_LOCAL_CUE_FAULT' not in log and
            'Runtime Error' not in log, 'Check runtime')
    marks={int(t):float(s) for t,s in re.findall(r'CSC_GUIDANCE_CLOCK\s+(\d+)\s+([\d.]+)',log)}
    write_json(out/'elapsed.json',{t:marks[t+1]-s for t,s in marks.items() if t+1 in marks})
    print('Restored', variant, len(rules), 'policy entries, turn 181 seconds',marks[182]-marks[181])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('pin',type=Path)
    parser.add_argument('variant')
    parser.add_argument('--replacement',type=Path)
    parser.add_argument('--probe',action='store_true',help='Test Hub count thresholds on the 121226117 save after timing')
    args=parser.parse_args()
    require(args.variant.isalnum(), 'Use a short run name')
    replay(args.source,args.pin,args.variant,args.replacement,args.probe)
