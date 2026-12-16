"""Replay-only reuse of one signed supplier deduction on competing hosts.

The winning host still owns the city's single solver call. Reuse its
already rounded expression only if the other district independently
qualified, would overwrite the same last Base, and gets exactly -1 on
that plot and zero everywhere else. Use the existing publication slots
so cleanup on the next review includes both sets of IDs.
"""
from driver import require
from rhai5_delivery import LUA


def review_on_load(payload, player, city, turn):
    """Matched diagnostic only. Both arms review the same city on the saved turn.

    The T175 control can diverge before the T201 request. On the T200 save
    the previous review is already baked in. Rebuild that opportunity once
    using normal survey inputs, eligibility and arbitration. Never name a
    desired district or a plot here. Keep normal rotation in both arms.
    """
    require(all(type(v) is int and v >= 0 for v in (player, city, turn)), 'Invalid review window')
    code = payload[LUA].decode().replace('\r\n', '\n')
    loop = 'for _, player in ipairs(PlayerManager.GetAliveMajors()) do reviewPlayer(player,turn) end'
    require(code.count(loop)==1, 'Expected one normal Lite review pass')
    extra = f"""
        if turn=={turn} and workshop==0 and originalComputer(Players[{player}],{player},turn) then
            local checked=CityManager.GetCity({player},{city})
            if checked and checked:GetOwner()=={player} and checked:GetProperty(lastReview)~=turn then
                reviewCity(checked,Map.GetPlot(checked:GetX(),checked:GetY()),{player},turn)
                print('CSC_GUARD_LOAD_REVIEW',turn,{player},{city})
            end
        end"""
    return {**payload, LUA:code.replace(loop,loop+extra).encode()}


COPY = """
-- The two districts can have different legal sites, including on the
-- frontier. Re-evaluate the complete signed sum against the second set.
-- Never reuse an ID across hosts or publish only part of an expression.
local function otherGuard(pattern,guard,candidates)
    if not candidates or pattern.gain~=-1 then return end
    local best,extra
    for _,other in ipairs(candidates) do
        if other.host.Index~=guard.host.Index and other.target.site.index==guard.target.site.index
                and (not best or other.gap<best.gap
                    or other.gap==best.gap and other.host.Index<best.host.Index) then
            local exact=true
            for _,row in ipairs(other.rows) do
                if not row.geometry.known then exact=false;break end
                local sum=0
                for _,term in ipairs(pattern.terms) do
                    local n=math.floor((row.geometry.clues[term.clue] or 0)/term.tiles)
                    sum=sum+(term.negative and -n or n)
                end
                if sum~=(row==other.target and -1 or 0) then exact=false;break end
            end
            if exact then
                local copied={}
                for i,term in ipairs(pattern.terms) do
                    local prefix='CSC_AI_SERVICE_SITE_WEIGHTED_'..other.host.DistrictType..'__'
                    local id=prefix..(term.negative and 'N_' or 'P_')..term.clue..'_AT_'..term.tiles
                    if patternIds[DB.MakeHash(id)]~=id then exact=false;break end
                    copied[i]={id=id,clue=term.clue,tiles=term.tiles,negative=term.negative}
                end
                if exact then best,extra=other,copied end
            end
        end
    end
    return best,extra
end
"""


def variant(payload, player, city, first, *, share_six=False):
    """Isolate a diagnostic to one district-owning city in a matched replay."""
    require(all(type(v) is int and v >= 0 for v in (player, city, first)), 'Invalid guard trial')
    code = payload[LUA].decode().replace('\r\n', '\n')

    def replace(old, new):
        nonlocal code
        require(code.count(old) == 1, 'Unexpected guard publisher near '+old)
        code = code.replace(old, new)

    # Capture why an apparently similar host never reached the reuse step.
    # Reading only the decisions already taken keeps the trial comparable.
    point = 'if available or early or hold then'
    replace(point, f"""if atRisk and pid=={player} and cid=={city} and turn>={first}
                    and servicePolicy.weightedHosts[replacements[d.Index] or d.Index] then
                print('CSC_GUARD_ADMISSION',turn,pid,cid,d.DistrictType,
                    working,mappedRaw,available,early,hold,snapshot.canProtect)
            end
            """+point)
    receipt = """for _,entry in ipairs(snapshot.guardCandidates or {}) do
                print('CSC_GUARD_CANDIDATE',turn,pid,city:GetID(),entry.host.DistrictType,
                    entry.target.site.index,entry.gap)
            end
            """
    # Keep one record per district and target. Many compatible alternatives
    # can witness the same loss. Every record has already passed the normal
    # one-point limit and exclusions for resources and the chosen exchange.
    point = 'local best=snapshot.exactGuard'
    replace(point, f"""if workshop==0 and pid=={player} and cid=={city}
                and Game.GetCurrentGameTurn()>={first} and snapshot.canProtect then
            local list=snapshot.guardCandidates or {{}}
            snapshot.guardCandidates=list
            local found
            for _,g in ipairs(list) do
                if g.target==target and g.host.Index==host.Index then found=g;break end
            end
            if found then
                found.gap=math.min(found.gap,gap)
            else
                list[#list+1]={{target=target,host=host,rows=rows,gap=gap}}
            end
        end
        """+point)
    marker = 'function servicePolicy.finishGuard(city,center,pid,turn,snapshot)'
    replace(marker, COPY+'\n'+marker)
    point = 'return publishCustomerPattern(city,center,pid,host,pattern,guard.target.site.index,turn)'
    replace(point, receipt+"""local sibling,terms=otherGuard(pattern,guard,snapshot.guardCandidates)
            if sibling then
                for _,term in ipairs(terms) do
                    servicePolicy.reserveCustomerClue(center,snapshot,sibling.host.DistrictType,term.clue)
                    pattern.terms[#pattern.terms+1]=term
                end
                print('CSC_GUARD_REUSE',turn,pid,city:GetID(),host.DistrictType,
                    sibling.host.DistrictType,guard.target.site.index,sibling.gap,#terms)
            end
            """+point)
    # A failed positive search may retain one prior host if it still fits.
    # Read that host alone. The publisher retires all other saved terms.
    replace('if count<1 or count>6 then return end\n    local terms={}',
            'if count<1 or count>12 then return end\n    local terms={}')
    replace('if not id or id:sub(1,#prefix)~=prefix or center:GetProperty(id)~=1 then return end',
            '''if not id or center:GetProperty(id)~=1 then return end
        if id:sub(1,#prefix)==prefix then''')
    replace("""        terms[i]={id=id,clue=clue,tiles=tonumber(tiles),negative=sign=='N'}
    end""", """        terms[#terms+1]={id=id,clue=clue,tiles=tonumber(tiles),negative=sign=='N'}
        end
    end
    if #terms<1 or #terms>6 then return end""")
    if share_six:
        # Atzcapotzalco had three simultaneous threats to one working
        # supplier. Reprice all independently eligible hosts that fit in
        # the ordinary six terms. Always test against the *original* two
        # terms, never the growing publication list. No second solve.
        replace('if count<1 or count>12 then return end', 'if count<1 or count>6 then return end')
        replace('local sibling,terms=otherGuard(pattern,guard,snapshot.guardCandidates)',
                """local source={gain=pattern.gain,terms={}}
            for i,term in ipairs(pattern.terms) do source.terms[i]=term end
            local choices={}
            for _,entry in ipairs(snapshot.guardCandidates or {}) do
                choices[#choices+1]=entry
            end
            while #source.terms>0 and #pattern.terms+#source.terms<=6 do
                local sibling,terms=otherGuard(source,guard,choices)
                if not sibling then break end
                -- Remove by identity, not candidate order. The helper
                -- chooses smallest ordinary gap, then stable host ID.
                for i,entry in ipairs(choices) do
                    if entry==sibling then table.remove(choices,i);break end
                end""")
        replace('            if sibling then\n                for _,term in ipairs(terms) do',
                '                for _,term in ipairs(terms) do')
    return {**payload, LUA: code.encode()}
