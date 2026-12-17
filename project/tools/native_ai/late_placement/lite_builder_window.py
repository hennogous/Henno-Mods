"""Short replay only. Test Builder demand before a Quarter can buy inputs.

The normal producer-driven request stays intact in both arms. With the
switch enabled, a founded Quarter can bring the same player-wide Units
preference forward while work on the district is under way. Measure the
strategy, the contracts it competes for and the improvement separately.
"""
from driver import require
from rhai5_delivery import LUA


def variant(payload, player, quarter, enabled):
    require(all(type(i) is int and i >= 0 for i in (player, quarter))
            and type(enabled) is bool, 'Select one player and Quarter plot')
    source = payload[LUA].decode()
    anchor = '    local ring=inspectRing(site,profile,pid,snapshot,d~=nil)'
    require(source.count(anchor) == 1, 'Check the founded Quarter review')
    probe = f"""
    -- Diagnostic only. Avoid extra scans in other cities. The ring already
    -- checks visibility, ownership, technology and a valid improvement or
    -- repair. Keep the live six-tile test for a nearby Builder with charges.
    if pid=={player} and site:GetIndex()=={quarter} and d and not d:IsComplete() and not d:IsPillaged() then
        local owner=Players[pid]
        local nearby=hasLocalWorker(owner,site)
        local wanted=ring.baseWorking==0 and ring.baseJob and not nearby
        local expiry=owner:GetProperty('CSC_AI_WANT_'..builder) or -1
        local publish=wanted and {str(enabled).lower()}
        print('CSC_TEST_BUILDER_LEAD',turn,pid,city:GetID(),site:GetIndex(),
            ring.baseWorking,ring.baseJob,nearby,expiry,publish)
        if publish then request(owner,city,turn,builder) end
    end"""
    if '\r\n' in source:
        probe = probe.replace('\n', '\r\n')
    return {**payload, LUA: source.replace(anchor, anchor+probe).encode()}
