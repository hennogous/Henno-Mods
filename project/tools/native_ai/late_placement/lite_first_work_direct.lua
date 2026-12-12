-- Diagnostic only. Called from the first-work experiment after its legal
-- site, real supplier, buyer and original district checks. Re-read the
-- contact count while an offer lives, even when the seller never changes.
-- Retire the last rule before enabling another one. The caller also runs
-- this with nil when the site is lost, starts work or stops qualifying.
local function displayWorksite(city,center,candidate)
    local pid,cid=city:GetOwner(),city:GetID()
    local name='CSC_TEST_WORKSITE_RULE'
    local previous=center:GetProperty(name)
    local rule
    if candidate then
        local site=Map.GetPlotByIndex(candidate.plot)
        local contacts=0
        for dir=0,5 do
            local plot=Map.GetAdjacentPlot(site:GetX(),site:GetY(),dir)
            if plot and PlayersVisibility[pid]:IsRevealed(plot:GetX(),plot:GetY())
                    and plot:GetDistrictType()>=0 then contacts=contacts+1 end
        end
        if contacts>0 then
            rule='CSC_TEST_WORKSITE_'..GameInfo.Districts[candidate.district].DistrictType..'_'..contacts
        end
        -- Log the *previously visible* value and the UI clock before
        -- publishing. A property change on this tick can lag in the UI.
        local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
        local peek=ui and ui.GetDistrictAdjacency and ui.GetDistrictAdjacency(pid,cid,candidate.plot,candidate.district)
        local raw=peek and peek.yields and peek.yields.YIELD_CSC_TEST_WORKSITE
        print('CSC_TEST_WORKSITE_PREVIEW',Game.GetCurrentGameTurn(),pid,cid,candidate.plot,candidate.id,
              contacts,tostring(previous),tostring(peek and peek.turn),tostring(raw))
    end
    if previous==rule then return end
    if previous then center:SetProperty(previous,0) end
    center:SetProperty(name,rule)
    if rule then
        if not city:GetProperty(rule..'_BOUND') then
            city:AttachModifierByID(rule)
            city:SetProperty(rule..'_BOUND',1)
        end
        center:SetProperty('CSC_AI_LOCAL_CUE_OWNER',pid)
        center:SetProperty(rule,enabled and 1 or 0)
    end
end
