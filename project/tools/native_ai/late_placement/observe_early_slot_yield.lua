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
