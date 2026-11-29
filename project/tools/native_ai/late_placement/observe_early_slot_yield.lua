-- Diagnostic replay only. Compare the proposed customer plot with a legal
-- owned alternative that lacks the new clue. Read them on either side of
-- the property change. Neither reading participates in site selection.
function servicePolicy.previewReadback(pid,city,best,snapshot)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    local district=GameInfo.Districts[best.host]
    local function read(index)
        if not index or not ui or not ui.GetDistrictAdjacency then return nil end
        local row=ui.GetDistrictAdjacency(pid,city:GetID(),index,district.Index)
        return row and row.yields and row.yields.YIELD_CSC_AI_PLACEMENT
    end
    local alternative
    -- The survey sorts by plot index. Both reads use that same snapshot.
    for _,s in ipairs(snapshot.candidates) do
        if s.index~=best.plot and s.legal and s.legal[district.Index] and s.geometry
                and s.geometry.known and not s.geometry.clues[best.clue] then
            alternative=s.index
            break
        end
    end
    return {target=read(best.plot),alternative=alternative,comparison=read(alternative)}
end

-- A Quarter clue can already be active when the city reaches population
-- 3, 6 or 9. Preserve equal before/after values as evidence of a standing
-- signal. Compare the preferred tile with its closest rival from the same
-- survey. Later native submissions and actual construction are joined offline.
local function previewCapacity(pid,city,snapshot)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.GetDistrictCapacity then return end
    if snapshot.earlyTraceCapacity==nil then
        snapshot.earlyTraceCapacity=ui.GetDistrictCapacity(pid,city:GetID()) or false
    end
    local capacity=snapshot.earlyTraceCapacity
    if servicePolicy.isOneCitizenEarly(capacity) then return capacity end
end

-- Record cities where we prepared no customer signal, too. This separates
-- a missing layout from a mapped host whose stock site clue was ambiguous.
function servicePolicy.observeSlotCustomers(city,pid,turn,snapshot,mapped,available,prospective,clues)
    local c=previewCapacity(pid,city,snapshot)
    if c then print('CSC_LITE_SLOT_CUSTOMERS',turn,pid,city:GetID(),city:GetName(),c.population,
        c.used,c.allowed,c.turnsToGrowth,mapped,available,prospective,clues) end
end

function servicePolicy.observeEarlyQuarter(city,pid,profile,cue,snapshot,turn,before)
    local capacity=previewCapacity(pid,city,snapshot)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not capacity or not ui or not ui.GetDistrictAdjacency then return end
    local function score(plot)
        if not plot or plot<0 then return '-' end
        local row=ui.GetDistrictAdjacency(pid,city:GetID(),plot,profile.district.Index)
        return row and row.yields and row.yields.YIELD_CSC_AI_PLACEMENT or '-'
    end
    local target,rival=score(cue.target),score(cue.rival)
    if not before then return {target=target,rival=rival} end
    print('CSC_LITE_EARLY_QUARTER',turn,pid,city:GetID(),city:GetName(),capacity.population,
        profile.district.DistrictType,cue.target,before.target,target,cue.rival or -1,before.rival,rival)
end
