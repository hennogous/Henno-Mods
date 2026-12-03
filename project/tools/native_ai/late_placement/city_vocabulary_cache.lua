-- AI Lite experiment. Reuse an exhaustive vocabulary search only when its
-- ordered input rows are identical. The caller still surveys the city and
-- publishes the same native plot flags on the ordinary review schedule.
local vocabularyMemo = {}
local vocabularyHits, vocabularySearches, vocabularyReportedTurn = 0, 0, -1

local function searchRows(sites, profile)
    local rows = {}
    local function add(geometry, supplied, score)
        -- Keep only the facts read by findCue and its pattern scorer. The
        -- clue counts are immutable within the surveyed geometry. Retain
        -- no Plot or City objects across reviews, nor any live legality.
        rows[#rows+1] = {
            index=geometry.index, unknown=geometry.unknown, neighbors=geometry.neighbors,
            clues=geometry.clues, supplied=supplied, rank=score
        }
    end
    local quarterLandscape = landscape[profile.district.Index] or {}
    for _, site in ipairs(sites) do
        local supplied = site.baseCount > 0
        add(site.geometry, supplied, supplied and rank(site,quarterLandscape) or nil)
    end
    for _, site in ipairs(sites.frontierAll or {}) do
        add(site.geometry, site.supplied, nil)
    end
    return rows
end

local function sameSearchRows(left, right)
    if #left ~= #right then return false end
    for i, a in ipairs(left) do
        local b = right[i]
        if a.index ~= b.index or a.unknown ~= b.unknown or a.neighbors ~= b.neighbors
                or a.supplied ~= b.supplied or a.rank ~= b.rank then return false end
        -- Presence matters in the selector. Check both directions so an
        -- added or removed clue invalidates the search even at equal counts.
        for key, count in pairs(a.clues) do
            if b.clues[key] ~= count then return false end
        end
        for key in pairs(b.clues) do
            if a.clues[key] == nil then return false end
        end
    end
    return true
end

local function memoizedCue(sites, city, player, profile, turn)
    local key = table.concat({player,city:GetID(),profile.district.Index},':')
    local previous = vocabularyMemo[key]
    local rows = searchRows(sites,profile)
    -- Owned rows can nominate a target. Frontier rows can veto one. Keep
    -- that boundary, even when both sets contain the same physical plots.
    if previous and previous.owned == #sites and sameSearchRows(rows,previous.rows) then
        vocabularyHits = vocabularyHits + 1
    else
        vocabularySearches = vocabularySearches + 1
        local cue, good = findCue(sites,profile)
        previous = {owned=#sites,rows=rows,cue=cue,good=good}
        vocabularyMemo[key] = previous
    end
    if turn % 25 == 0 and turn ~= vocabularyReportedTurn then
        vocabularyReportedTurn = turn
        print('CSC_VOCAB_MEMO',turn,vocabularyHits,vocabularySearches)
    end
    return previous.cue,previous.good
end
