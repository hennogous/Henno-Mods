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


def job_variant(payload, player, quarter, enabled):
    """Test the job separately from the earlier Units preference.

    Compare the same completed Quarter, a working buyer and a locally
    available seller. Use the existing industry/improvement preference.
    Never contribute an unfinished investment to a research count.
    """
    require(all(type(i) is int and i >= 0 for i in (player, quarter))
            and type(enabled) is bool, 'Select one player and Quarter plot')
    source = payload[LUA].decode()
    anchor = '                        countLinks(city,pid,ix,d,links,state,snapshot)'
    require('CSC_PREPARE_INPUT' not in source, 'Use the pre-preparation pin for an untreated control')
    require(source.count(anchor) == 1, 'Check the research snapshot')
    probe = f"""
                        -- Replay only. This snapshot already requires a
                        -- complete, healthy Quarter. Restrict the extra
                        -- preview to one observed seller and keep ordinary
                        -- repair demand and research tests unchanged.
                        if pid=={player} then
                            local q=Map.GetPlot(d:GetX(),d:GetY())
                            local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
                            if q:GetIndex()=={quarter} and ui and ui.CanProduceItem then
                                local ring=inspectRing(q,profiles[ix],pid,snapshot,true)
                                local job=ring.baseWorking==0 and ring.baseRecovery
                                local key=job and recovery[ix] and recovery[ix][job.job]
                                if key and not state[key] then
                                    for _,link in ipairs(links) do
                                        if not state[link.topic] and link.base==1 and link.spec==0
                                                and (not link.lastEra or player:GetEra()<=link.lastEra)
                                                and not city:GetBuildings():HasBuilding(link.producer.Index)
                                                and canCityProduce(ui,snapshot,pid,city:GetID(),link.producer.Hash) then
                                            for dir=0,5 do
                                                if recipient(Map.GetAdjacentPlot(q:GetX(),q:GetY(),dir),pid,link.customer) then
                                                    print('CSC_TEST_JOB_LEAD',turn,pid,q:GetIndex(),job.plot,key,link.service,{str(enabled).lower()})
                                                    if {str(enabled).lower()} then state[key]=1 end
                                                    break
                                                end
                                            end
                                        end
                                    end
                                end
                            end
                        end"""
    if '\r\n' in source:
        probe = probe.replace('\n', '\r\n')
    return {**payload, LUA: source.replace(anchor, anchor+probe).encode()}
