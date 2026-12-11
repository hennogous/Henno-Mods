-- Only the preparation selector calls this, after checking supply, a
-- matching customer and the city's legal unfinished Quarter. The native
-- district adjacency also counts other owners' districts. Count the
-- revealed ring once per qualifying review, including City Centers.
-- Changes between reviews can move the preview until the next survey.
local function priorityRule(district,pid)
    local count=0
    for direction=0,5 do
        local plot=Map.GetAdjacentPlot(district:GetX(),district:GetY(),direction)
        if plot and PlayersVisibility[pid]:IsRevealed(plot:GetX(),plot:GetY())
                and plot:GetDistrictType()>=0 then count=count+1 end
    end
    -- A mapped partner normally guarantees one contact. Leave the
    -- ordinary cue in place on a transient map/visibility mismatch.
    if count==0 then return 'P_ANY_DISTRICT' end
    return 'R'..count..'_ANY_DISTRICT'
end
