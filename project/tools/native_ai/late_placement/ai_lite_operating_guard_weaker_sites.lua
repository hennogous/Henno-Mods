-- Optional fallback for a one-unit supplier deduction that cannot isolate
-- one native site. The caller has already found a safe owned substitute
-- with at least the same ordinary adjacency. Every other affected site
-- must be strictly weaker, so the substitute will stay clear of the cue.
local function weakerGuardMatches(target,rows,clue,threshold,ui,pid,cid,district)
    local ordinary=ordinaryAdjacency(target,ui,pid,cid,district)
    if not ordinary then return end

    local affected=0
    for _,other in ipairs(rows) do
        local count=other.geometry.clues[clue] or 0
        -- Native signed division can apply the deduction more than once.
        -- Keep the raw yield change at one on every affected site.
        if count>=2*threshold then return end
        if other~=target and count>=threshold then
            -- A frontier site's ordinary preview can change after purchase.
            if not other.owned then return end
            local alternative=ordinaryAdjacency(other,ui,pid,cid,district)
            if not alternative then return end
            local dominates,stronger=noWorse(ordinary,alternative)
            if not dominates or not stronger then return end
            affected=affected+1
        end
    end
    return affected
end
