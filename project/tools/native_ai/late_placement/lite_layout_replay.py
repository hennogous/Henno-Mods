"""Revisit the cities that founded Quarters during a saved game's replay window."""
from pathlib import Path

from driver import load, lua, require, sha


def recovered_opening(source, receipt):
    """Keep the original save, opening and policy together after a controller recovery."""
    recovery = load(receipt)
    resumed = load(source/'resumed.json')
    prior = Path(resumed['prior']).resolve(strict=True)
    saved = Path(recovery['save']).resolve(strict=True)
    require(prior.parent == source.resolve().parent and saved.parent == prior
            and saved.name == f"interrupted-T{resumed['turn']}.Civ6Save"
            and sha(saved) == recovery['save_sha256'] == resumed['save_sha256'],
            'Replay must use the save actually loaded by this game')
    original, continued = load(prior/'protocol.json'), load(source/'protocol.json')
    for key in ('seed', 'shared_save', 'rhai5', 'gameplay_sha256', 'active_sha256'):
        require(original[key] == continued[key], 'Recovery changed '+key)
    return saved, resumed['turn'], resumed['save_sha256']


def foundation_cases(source, start, end):
    """Observe all new Quarters in the window, including cities that chose a poor site."""
    seats = set(load(source/'source.json')['original_ai'])
    cases = set()
    with (source/'Lua.log').open(encoding='utf-8-sig', errors='replace') as stream:
        for line in stream:
            if 'CSC_QUARTER_WATCH_SITE\t' not in line:
                continue
            fields = line.rstrip().split('CSC_QUARTER_WATCH_SITE\t', 1)[1]
            row = dict(value.split('=', 1) for value in fields.split('\t') if '=' in value)
            turn, player = int(row['turn']), int(row['player'])
            if row['event'] == 'foundation' and player in seats and start < turn <= end:
                cases.add((player, int(row['city']), row['quarterType'], int(row['plot']), turn))
    require(cases, 'No original foundation recorded during the requested replay')
    return [list(case) for case in sorted(cases)]


def trace_reviews(script, cases):
    """Observe the original rank. Check clue feasibility on scratch copies after the live choice."""
    selector = {}
    for pid, cid, district, *_ in cases:
        selector.setdefault(pid, {}).setdefault(cid, {})[district] = True
    boundary = b"    print('CSC_FLOOR_REVIEW',turn,player,city:GetID(),district,"
    require(script.count(boundary) == 1, 'Expected one active vocabulary trace point')
    trace = """
    do
        local watch=__CITIES__
        if watch[player] and watch[player][city:GetID()] and watch[player][city:GetID()][district] then
            for i,site in ipairs(sites) do
                local index=site.plot:GetIndex()
                local alternative=-1
                if site.baseCount>0 and site.hasSpecialty and not site.protected then
                    -- Keep all rivals and their clues. Raise only the local sorting
                    -- priority of this copy to ask whether a safe pattern exists.
                    -- findCue does not publish or update the normal search memo.
                    local shadow={}
                    for k,v in pairs(sites) do shadow[k]=v end
                    local preferred={}
                    for k,v in pairs(site) do preferred[k]=v end
                    preferred.partnerValue=(site.partnerValue or 0)+1000000
                    shadow[i]=preferred
                    local isolated=findCue(shadow,profile)
                    alternative=isolated.target==index and isolated.gain or 0
                end
                print('CSC_LAYOUT_REVIEW',turn,player,city:GetID(),district,index,
                    site.baseCount,tostring(site.hasSpecialty==true),site.customerRank,
                    rank(site,landscape[profile.district.Index] or {}),cue.target or -1,alternative)
            end
        end
    end
""".replace('__CITIES__', lua(selector)).encode()
    return script.replace(boundary, trace + boundary)


def describe_replay(log, cases):
    """Keep the original outcome and replay choice alongside the last pre-placement review."""
    events, reviews, surveys = {}, {}, {}
    for line in log.splitlines():
        if 'CSC_QUARTER_WATCH_SITE\t' in line:
            fields = line.rstrip().split('CSC_QUARTER_WATCH_SITE\t', 1)[1]
            row = dict(value.split('=', 1) for value in fields.split('\t') if '=' in value)
            if row['event'] == 'foundation':
                key = int(row['player']), int(row['city']), row['quarterType']
                events.setdefault(key, []).append((int(row['turn']), int(row['plot'])))
        elif 'CSC_LAYOUT_REVIEW\t' in line:
            t,p,c,q,plot,base,spec,customer,rank,target,alternative = line.split('CSC_LAYOUT_REVIEW\t',1)[1].split()
            rows = reviews.setdefault((int(p),int(c),q),{}).setdefault(int(t),[])
            rows.append(dict(plot=int(plot),base=int(base),specialty=spec=='true',customer=int(customer),
                             rank=int(rank),target=int(target),alternative_gain=int(alternative)))
        elif 'PlotInfo: CSC_LAYOUT_SITE\t' in line:
            t,p,c,q,plot,owner,assigned,district,legal,base,spec,target,border,wait = line.rstrip().split('CSC_LAYOUT_SITE\t',1)[1].split('\t')
            rows = surveys.setdefault((int(p),int(c),q),{}).setdefault(int(t),[])
            rows.append(dict(plot=int(plot),owner=int(owner),assigned_city=int(assigned),district=int(district),
                             can_have_district=legal=='true',base=base,specialty=spec,
                             target=int(target),next_border=border,expansion_turns=wait))
    result = []
    for pid,cid,q,plot,original_turn in cases:
        key = pid,cid,q
        starts = events.get(key,[])
        # A city can lose or replace a district. Use the first replay
        # foundation and retain all starts so a divergence is visible.
        limit = starts[0][0] if starts else original_turn
        row = dict(player=pid,city=cid,quarter=q,original=[original_turn,plot],replay=starts)
        for label, timeline in [('survey',surveys.get(key,{})),('review',reviews.get(key,{}))]:
            stamp = max((t for t in timeline if t < limit), default=None)
            row[label+'_turn'] = stamp
            row[label] = timeline[stamp] if stamp is not None else []
        result.append(row)
    return result
