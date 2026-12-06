-- RHAI5's direct district planner adds private adjacency to its type score.
-- Preserve the neutral cue, with at most +2 extra private units for a supplied
-- footprint with an operating mapped buyer. An exact native clue is required
-- across owned and frontier alternatives. This pass never alters the general
-- customer cues or warms an additional city review.
local neutralCue = findCue
findCue = function(sites, profile)
    local cue, supplied = neutralCue(sites, profile)
    local alternatives, selected = {}, nil
    local quarterLandscape = landscape[profile.district.Index] or {}
    for _, site in ipairs(sites) do
        alternatives[#alternatives+1] = site.geometry
        if site.baseCount > 0 and site.operatingBuyer and (not cue.target or site.geometry.index == cue.target) then
            local score = rank(site, quarterLandscape)
            if not selected or score > selected.score
                    or score == selected.score and site.geometry.index < selected.geometry.index then
                selected = {geometry=site.geometry, score=score}
            end
        end
    end
    if not selected then return cue, supplied end
    for _, site in ipairs(sites.frontierAll or {}) do
        alternatives[#alternatives+1] = site.geometry
    end

    local target = selected.geometry
    local best
    for clue, count in pairs(target.clues) do
        -- The neutral floor and an added terrain rule would share the
        -- same native descriptor. Keep the extra cue off that family.
        if count == 1 and not clue:match('^TERRAIN_') then
            local exact = true
            for _, rival in ipairs(alternatives) do
                if rival.index ~= target.index and ((rival.clues[clue] or 0) > 0
                        or rival.unknown > 0 and clue ~= 'RIVER') then
                    exact = false
                    break
                end
            end
            if exact and (not best or clue < best) then best = clue end
        end
    end
    if not best then return cue, supplied end

    local result, rules = {}, {}
    for key, value in pairs(cue) do result[key] = value end
    local combined = false
    for i, rule in ipairs(cue.rules or {}) do
        if rule == 'P_'..best then
            -- One native descriptor combines the neutral +6 and local +2.
            rules[i], combined = 'L_'..best, true
        else
            rules[i] = rule
        end
    end
    if not combined then rules[#rules+1] = 'B_'..best end
    result.rules, result.target, result.gain = rules, target.index, 2
    result.margin = (cue.margin or 0)+2
    return result, supplied
end
