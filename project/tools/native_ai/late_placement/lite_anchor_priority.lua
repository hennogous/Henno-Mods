-- Controller-only trial. The planned Quarter can have the same or a
-- smaller site cue than an alternative industry. Test a one-step discount
-- on that second site while the plan has working supply and a real host.
-- Leave the alternative in the native comparison and keep its location.
local function anchorPriority(snapshot,pid,profile,sites,cue,proposals)
    local link=snapshot.chosenExchange
    local ix=profile.district.Index
    if not link or link.step~='quarter' or not link.working or link.quarter==ix
            or not cue or not cue.target or cue.gain~=12 then return end
    local lead=proposals[link.quarter]
    if not lead or lead.target~=link.source or lead.gain~=12 then return end
    local rings=snapshot.supplierRings and snapshot.supplierRings[ix]
    local ring=rings and rings[cue.target]
    if not ring or ring.base~=1 then return end
    -- City Centers need no district placement plan, but their Granaries
    -- are real buyers. Check the actual host's city, including neighbors.
    for _,plot in ipairs(ring.hosts) do
        local kind=plot:GetDistrictType()
        local family=replacements[kind] or kind
        if (serviceHosts[ix] or {})[family] then return end
        local rows=buyerByHost[ix] or {}
        local buyerCity=Cities.GetPlotPurchaseCity(plot)
        for _,host in ipairs({kind,family}) do
            if rows[host] then
                if operatingBuyer(plot,rows[host])>0 or not buyerCity then return end
                -- The UI's currentBuilding returns nil while training a
                -- Settler. Ask the gameplay queue for the current type
                -- so a known unit order can be distinguished from no data.
                local queue=buyerCity:GetBuildQueue()
                local queued=queue and queue.CurrentlyBuilding and queue:CurrentlyBuilding()
                if not queued then return end
                print('CSC_TEST_ANCHOR_ORDER',Game.GetCurrentGameTurn(),pid,buyerCity:GetID(),cue.target,queued)
                for _,r in ipairs(rows[host]) do
                    if queued==r.building.BuildingType then return end
                end
            end
            if kind==family then break end
        end
    end
    -- Removing a single +6 contribution cannot make any rival stronger.
    -- Recheck the target's lead, including unowned and fogged competitors.
    -- Never change a memoized bundle or drop any of its deductions.
    if cue.margin<6 then return end
    for _,site in ipairs(sites) do
        if site.geometry.index==cue.target then
            for i,rule in ipairs(cue.rules) do
                local clue=rule:match('^P_(.+)$')
                if clue and site.geometry.clues[clue]==1 then
                    local rules={}
                    for j,r in ipairs(cue.rules) do
                        if i~=j then rules[#rules+1]=r end
                    end
                    return {rules=rules,floor=cue.floor,target=cue.target,gain=6},rule
                end
            end
        end
    end
end
