-- Diagnostic replay only. Sample the stock UI's private adjacency on the
-- proposed customer footprint immediately before and after its clue changes.
-- The reading has no influence on city selection or production.
function servicePolicy.previewReadback(pid,city,best)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    local district=GameInfo.Districts[best.host]
    local row=ui and ui.GetDistrictAdjacency and ui.GetDistrictAdjacency(pid,city:GetID(),best.plot,district.Index)
    return row and row.yields and row.yields.YIELD_CSC_AI_PLACEMENT
end
