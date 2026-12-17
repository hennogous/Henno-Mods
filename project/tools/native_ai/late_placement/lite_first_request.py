"""Short diagnostic only. Move the first Quarter signals relative to settlement.

Use the same pinned opening in all arms. The normal arm observes the player's
turn end and leaves Lite unchanged. The early arm publishes only the Quarter
portion of an ordinary review then. The omitted arm suppresses just those
signals in the following review. The founding arm tries the first event
with a complete starting ring, since the engine can start City Analysis
within CityBuild::DoFoundCity. Compare the native submission with the
preview and the later foundation. No district order or site is prescribed.
"""
from driver import require
from rhai5_delivery import LUA


def seller_preview(payload, player, city, first, *, through=None):
    """Replay only. Reuse an idle building slot on a supplied opening.

    The private building forecast applies to the whole city, including
    weaker locations for this Quarter. Test only a clear winning pattern
    with working Base. Check both the nomination and the physical tile.
    """
    require(all(type(v) is int and v>=0 for v in (player,city,first)), 'Invalid seller trial')
    through = first if through is None else through
    require(type(through) is int and first<=through<=first+11, 'Use one normal review interval')
    code = payload[LUA].decode().replace('\r\n','\n')
    stage = '        update(chosen,chosenCenter,id,profile,cue,turn)'
    publish = '\n        publish(city,center,first and first.name,second and second.name,'
    require(code.count(stage)==code.count(publish)==1, 'Check opening and building handoff')
    code=code.replace(stage, stage+f"""
        -- Diagnostic. Use the actual post-conflict publication and the
        -- ring already inspected for this layout. A rival, tied price,
        -- inaccessible input or an unowned footprint cannot qualify.
        if workshop==0 and id=={player} and chosen:GetID()=={city} and turn>={first} and turn<={through} then
            local plan=snapshot.chosenExchange
            local cached=snapshot.supplierRings and snapshot.supplierRings[ix]
            local ring=cached and cue and cached[cue.target]
            if plan and (plan.step=='quarter' or plan.step=='layout') and plan.quarter==ix
                    and plan.seller==chosen:GetID() and ring and ring.baseWorking>0
                    and plan.source==cue.target and cue.gain>=12 and cue.margin>=6 then
                snapshot.testSeller=plan
            end
        end""")
    # The forecast is the existing normal grade. Clear via the normal
    # publisher on the next review, including if another district won.
    return {**payload, LUA:code.replace(publish,"""
        local trial=snapshot.testSeller
        if trial and not second and not center:GetProperty(constructionKey) then
            local q=Map.GetPlotByIndex(trial.source)
            local best
            if q and q:GetOwner()==pid and q:GetDistrictType()<0 then
                for _,row in ipairs(investments[trial.quarter] or {}) do
                    local item=row.building
                    if row.role=='producer' and row.stage==2 and producerUnlocked(Players[pid],city,q,item)
                            and (not best or item.BuildingType<best) then best=item.BuildingType end
                end
            end
            if best and (not first or first.name~=best) then
                local offer={name=best,band=1}
                if first then second=offer else first=offer end
                print('CSC_TEST_FIRST_SELLER',turn,pid,city:GetID(),trial.source,best)
            end
        end"""+publish).encode()}


def variant(payload, player, city, settlement, mode):
    require(all(type(v) is int and v >= 0 for v in (player, city, settlement)),
            'Invalid settlement trial seat')
    require(mode in ('normal', 'early', 'omit', 'founding'), 'Unknown settlement trial')
    code = payload[LUA].decode().replace('\r\n', '\n')

    def replace(needle, text):
        nonlocal code
        require(code.count(needle) == 1, 'Review settlement probe near ' + needle)
        code = code.replace(needle, text)

    header = 'local function reviewCity(chosen,chosenCenter,id,turn)'
    replace(header, header[:-1] + ',firstOnly)')
    publish = '        update(chosen,chosenCenter,id,profile,cue,turn)'
    if mode == 'omit':
        # A first review has no earlier cue to retire. Preserve the plan
        # itself so that the ordinary building and customer offers still run.
        replace(publish, f"""        if id=={player} and chosen:GetID()=={city} and turn=={settlement+1} then
            print('CSC_TEST_FIRST_OMIT',turn,id,chosen:GetID(),profile.district.DistrictType)
        else
    {publish}
        end""")
    follow = '    if servicePolicy then\n        servicePolicy.review(chosen,chosenCenter,id,turn,snapshot,plans)'
    replace(follow, """    if firstOnly then
        -- No new stored exchange, demand, guard, strategy or review stamp.
        -- Leave next turn's normal scheduling and arbitration in place.
        print('CSC_TEST_FIRST_REVIEW',turn,id,chosen:GetID(),evaluated,matched)
        return
    end
""" + follow)
    insertion = 'local function wakeCity(city,reason)'
    if mode == 'founding':
        # The city object can exist before its owner gets the adjacent land.
        # Record what is readable at each event, then publish once at most.
        replace(insertion, f"""-- Diagnostic for one newly founded AI city. Wait for a complete ring.
do
    local seen=false
    local function tryFirst(pid,cid,event)
        if pid~={player} or cid~={city} or not eligibleSeat(pid) then return end
        local turn=Game.GetCurrentGameTurn()
        if turn~={settlement} then return end
        local c=CityManager.GetCity(pid,cid)
        if not c or c:GetProperty(lastReview)~=nil then return end
        local x,y=c:GetX(),c:GetY()
        local center=Map.GetPlot(x,y)
        if not center or center:GetOwner()~=pid then return end
        local count=0
        for dir=0,5 do
            local p=Map.GetAdjacentPlot(x,y,dir)
            if p and p:GetOwner()==pid then count=count+1 end
        end
        print('CSC_TEST_FOUNDING_EVENT',turn,event,pid,cid,count,c:GetPopulation(),seen)
        if seen or count~=6 or c:GetPopulation()<1 or center:GetDistrictType()<0 then return end
        seen=true
        print('CSC_TEST_FIRST_BOUNDARY',turn,pid,cid,center:GetIndex(),event)
        local ok,err=pcall(reviewCity,c,center,pid,turn,true)
        if not ok then print('CSC_TEST_FIRST_FAULT',turn,tostring(err)) end
    end
    if Events.DistrictAddedToMap then
        Events.DistrictAddedToMap.Add(function(p,d,c) tryFirst(p,c,'DistrictAddedToMap') end)
    end
    local function observe(name)
        if Events[name] then Events[name].Add(function(p,c) tryFirst(p,c,name) end) end
    end
    observe('CityAddedToMap')
    observe('CityPopulationChanged')
    observe('CityTileOwnershipChanged')
end
""" + insertion)
        return {**payload, LUA: code.encode()}
    replace(insertion, f"""-- Diagnostic for one newly founded AI city. Wait for the owner's
-- settlement turn to end so the center and starting ring are present.
do
    local seen=false
    Events.PlayerTurnDeactivated.Add(function(pid)
        local turn=Game.GetCurrentGameTurn()
        if seen or pid~={player} or turn~={settlement} or not eligibleSeat(pid) then return end
        local city=CityManager.GetCity(pid,{city})
        if not city or city:GetProperty(lastReview)~=nil then return end
        seen=true
        local center=Map.GetPlot(city:GetX(),city:GetY())
        print('CSC_TEST_FIRST_BOUNDARY',turn,pid,city:GetID(),center:GetIndex(),'{mode}')
        if '{mode}'=='early' then
            local ok,err=pcall(reviewCity,city,center,pid,turn,true)
            if not ok then print('CSC_TEST_FIRST_FAULT',turn,tostring(err)) end
        end
    end)
end
""" + insertion)
    return {**payload, LUA: code.encode()}
