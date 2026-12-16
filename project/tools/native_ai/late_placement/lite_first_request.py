"""Short diagnostic only. Move the first Quarter signals relative to settlement.

Use the same pinned opening in all arms. The normal arm observes the player's
turn end and leaves Lite unchanged. The early arm publishes only the Quarter
portion of an ordinary review then. The omitted arm suppresses just those
signals in the following review. Compare the native submission with the
preview and the later foundation. No district order or site is prescribed.
"""
from driver import require
from rhai5_delivery import LUA


def variant(payload, player, city, settlement, mode):
    require(all(type(v) is int and v >= 0 for v in (player, city, settlement)),
            'Invalid settlement trial seat')
    require(mode in ('normal', 'early', 'omit'), 'Unknown settlement trial')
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
