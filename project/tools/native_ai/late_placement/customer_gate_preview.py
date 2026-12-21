"""Zero-turn diagnostic of the actual +1 customer adjacency used by the stock AI."""
import re

from driver import require, write_json


def last_hints(arm, turn):
    """Identify the most recent completed review per city before this checkpoint."""
    active = {}
    pending = {}
    with (arm/'Lua.log').open(encoding='utf-8-sig', errors='replace') as stream:
        for line in stream:
            if 'CSC_LIGHT_CUSTOMER\t' in line:
                t, p, c, host, plot, clue, _ = line.split('CSC_LIGHT_CUSTOMER\t', 1)[1].split()
                pending[int(t), int(p), int(c)] = (host, int(plot), clue)
            elif 'CSC_LOCAL_CUE_REVIEW\t' in line:
                t, p, c, _, _ = map(int, line.split('CSC_LOCAL_CUE_REVIEW\t', 1)[1].split())
                if t <= turn:
                    active.pop((p, c), None)
                    hint = pending.pop((t, p, c), None)
                    if hint:
                        active[p, c] = (t, *hint)
    return active


def inspect(controller, arm, out, turn):
    hints=sorted(last_hints(arm,turn).items())
    measure(controller,out,turn,hints,'CSC_AI_CUSTOMER_HINT_','customer',require_site=True)


def inspect_supply(controller,out,turn,*,writer=None):
    """Read up to three persisted supply rules after saving the game."""
    raw=controller.cmd("""
local ids={}
for m in GameInfo.Modifiers() do
 if m.ModifierId:sub(1,13)=='CSC_AI_GUARD_' then ids[DB.MakeHash(m.ModifierId)]=m.ModifierId end
end
for _,p in ipairs(PlayerManager.GetAliveMajors()) do for _,c in p:GetCities():Members() do
 local center=Map.GetPlot(c:GetX(),c:GetY())
 for i=1,center:GetProperty('CSC_AI_LITE_GUARD_SLOT_COUNT') or 0 do
  local rule=ids[center:GetProperty('CSC_AI_LITE_GUARD_SLOT_'..i)]
  if rule and center:GetProperty(rule)==1 then print('ACTIVE_SUPPLY_GUARD',p:GetID(),c:GetID(),rule) end
 end
end end
""",'CSC_AI_BakersGameplay','list-saved-supply-guards')
    matches=sorted(re.findall(r'ACTIVE_SUPPLY_GUARD\s+(\d+)\s+(\d+)\s+CSC_AI_GUARD_(DISTRICT_\w+?)__(\w+)',raw))
    samples=[((int(p),int(c)),(None,h,None,k)) for p,c,h,k in matches[:3]]
    # Supply sampling runs only after the timed game and its save are complete.
    # Record a failed preview beside that result and stop touching the map.
    measure(controller,out,turn,samples,'CSC_AI_GUARD_','supply',require_site=False,
            after_save=True,writer=writer)


def inspect_shared(controller,out,turn,script):
    """After the endpoint save only, exercise the exact pinned Lua writer.

    Ordinary customer hints and supplier deductions use different shared
    predicates. Keep the individual rule and real Gold alongside the native
    private-yield preview. Only inspect cities with a live saved slot.
    """
    # Stop before the next top-level do block, including on CRLF pins.
    script = script.replace('\r\n','\n')
    start = script.index('local siteGates = {}')
    writer = script[start:script.index('\ndo\n-- The map supplies sites.',start)]
    raw = controller.cmd("""
local hints={}
for row in GameInfo.CSC_AI_LiteGateCodes() do
    if row.Rule:sub(1,21)=='CSC_AI_CUSTOMER_HINT_' then hints[DB.MakeHash(row.Rule)]=row.Rule end
end
for _,p in ipairs(PlayerManager.GetAliveMajors()) do for _,c in p:GetCities():Members() do
    local center=Map.GetPlot(c:GetX(),c:GetY())
    local id=hints[center:GetProperty('CSC_AI_LIGHT_CUSTOMER_HASH')]
    if id and center:GetProperty(id)==1 then print('ACTIVE_CUSTOMER_HINT',p:GetID(),c:GetID(),id) end
end end
""",'CSC_AI_BakersGameplay','list-active-customer-hints')
    matches = re.findall(r'ACTIVE_CUSTOMER_HINT\s+(\d+)\s+(\d+)\s+CSC_AI_CUSTOMER_HINT_(DISTRICT_\w+?)__(\w+)',raw)
    samples = [((int(p),int(c)),(None,h,None,k)) for p,c,h,k in sorted(matches)[:5]]
    measure(controller,out,turn,samples,'CSC_AI_CUSTOMER_HINT_','customers',
            require_site=False,after_save=True,writer=writer)
    inspect_supply(controller,out,turn,writer=writer)


def measure(controller,out,turn,hints,prefix,kind,require_site,after_save=False,writer=None):
    cases = []
    for (pid, cid), (review, host, target, clue) in hints:
        require(re.fullmatch(r'DISTRICT_\w+', host) and re.fullmatch(r'\w+', clue), 'Unexpected hint identifier')
        rule = f'{prefix}{host}__{clue}'
        setup = f"""assert(Game.GetCurrentGameTurn()=={int(turn)})
local city=CityManager.GetCity({pid},{cid})
local center=city and Map.GetPlot(city:GetX(),city:GetY())
local rule='{rule}'
"""
        label = f'{kind}-{pid}-{cid}-{host}'
        raw = controller.cmd(setup+"print('CUSTOMER_GATE',center and center:GetProperty(rule) or 0)",
                             'CSC_AI_BakersGameplay', label+'-saved')
        result = dict(player=pid, city=cid, reviewed=review, host=host, target=target, clue=clue)
        cases.append(result)
        gate = re.search(r'CUSTOMER_GATE\s+([01])\b', raw)
        require(gate, 'Missing saved customer gate')
        if gate[1] == '0':
            result['state'] = 'no active saved gate'
            continue

        # PlotInfo reads the native UI adjacency engine on each eligible owned
        # plot. The same city, build, turn and local economy remain in place.
        # Gold stays beside private utility so a river premium remains visible.
        query = setup + f"""
local d=GameInfo.Districts.{host}.Index
local count=0
for dx=-3,3 do for dy=-3,3 do
 local plot=Map.GetPlotXYWithRangeCheck(city:GetX(),city:GetY(),dx,dy,3)
 if plot and plot:GetOwner()=={pid} and plot:GetDistrictType()<0 then
  local owner=Cities.GetPlotPurchaseCity(plot)
  if owner and owner:GetID()=={cid} and plot:CanHaveDistrict(d,{pid},{cid}) then
   count=count+1
   print('CUSTOMER_SITE_VALUE',plot:GetIndex(),plot:GetAdjacencyYield({pid},{cid},d,GameInfo.Yields.YIELD_CSC_AI_PLACEMENT.Index),
         plot:GetAdjacencyYield({pid},{cid},d,GameInfo.Yields.YIELD_GOLD.Index))
  end
 end
end end
print('CUSTOMER_SCAN_DONE',count)
"""
        def values(name):
            raw = controller.cmd(query, 'PlotInfo', label+'-'+name)
            count = re.search(r'CUSTOMER_SCAN_DONE\s+(\d+)', raw)
            sites = {int(p):(float(private), float(gold)) for p, private, gold in
                     re.findall(r'CUSTOMER_SITE_VALUE\s+(\d+)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)', raw)}
            require(count and len(sites) == int(count[1]), 'Incomplete native customer-site readback')
            return sites

        def change(value,action):
            # Old builds used the named flag directly. A shared switch must
            # adjust its point counts as well, exactly as the planner does.
            command = (writer+f'\nsiteGates.set(center,rule,{value})' if writer
                       else f'center:SetProperty(rule,{value})')
            controller.cmd(setup+command,'CSC_AI_BakersGameplay',label+'-'+action)

        before = values('active')
        try:
            change(0,'withdraw')
            off = values('neutral')
        finally:
            change(1,'restore')
        restored = values('restored')
        failure = None
        if before != restored or before.keys() != off.keys():
            failure = 'City previews did not restore at the same turn'
        elif any(gold != off[p][1] for p, (_, gold) in before.items()):
            failure = 'Real Gold changed during the private probe'
        if failure:
            result.update(state='failed', reason=failure, active=before, neutral=off, restored=restored)
            write_json(out/f'{kind}-gates.json', dict(turn=turn,cases=cases))
            if after_save:
                return
            raise RuntimeError(failure)
        result.update(state='restored', sites={p:dict(active=v[0], neutral=off[p][0], gold=v[1])
                                               for p, v in before.items()})
        write_json(out/f'{kind}-gates.json', dict(turn=turn, cases=cases))
    if require_site:
        require(any(r.get('sites') for r in cases), 'No saved customer signal had a legal site available')
    write_json(out/f'{kind}-gates.json', dict(turn=turn, cases=cases))
