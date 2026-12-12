-- Controller only. A selected layout identifies one action on a sole
-- supplier. The game's Improvements list prices a TYPE across the player.
-- Limit the trigger to the observed city so we can measure that spill and
-- distinguish it from another city renewing the preference. No Builder
-- is created, assigned, redirected or given extra charges.
do
    local enabled=false
    local function register(name)
        local event='CSC_AI_WANT_'..name
        local observed={}
        GameEvents[event].Add(function(pid)
            if not servicePolicy.isSinglePlayer() then return false end
            local p=Players[pid]
            if not p or p:IsHuman() or Game:GetProperty('CSC_AI_OriginalHuman_'..pid)~=0 then return false end
            local turn=Game.GetCurrentGameTurn()
            local untilTurn=p:GetProperty(event) or -1
            if untilTurn<turn then return false end
            local plot=Map.GetPlotByIndex(p:GetProperty(event..'_PLOT'))
            local active=plot and plot:GetOwner()==pid and plot:GetDistrictType()<0
                and plot:GetResourceType()==p:GetProperty(event..'_RESOURCE')
                and plot:GetImprovementType()<0
            if active and observed[pid]~=turn then
                observed[pid]=turn
                print('CSC_TEST_SUPPLIER_JOB_QUERY',turn,pid,name,plot:GetIndex(),enabled)
            end
            return enabled and active==true
        end)
    end
    local registered={}
    for row in GameInfo.CSC_AI_LightSupply() do
        local name=row.ImprovementType
        if not registered[name] then register(name);registered[name]=true end
    end
    print('CSC_TEST_SUPPLIER_JOB_READY',enabled)

    function servicePolicy.testSupplierJob(city,pid,turn,snapshot,plan)
        if not plan or city:GetName()~='LOC_CITY_NAME_KAWA' or plan.seller~=city:GetID() then return end
        local q=Map.GetPlotByIndex(plan.source)
        local ring=inspectRing(q,profiles[plan.quarter],pid,snapshot,true)
        if ring.base~=1 or ring.baseWorking>0 or not ring.baseJob then return end
        local plot=ring.basePlot
        if plot:GetIndex()~=plan.supplier or plot:GetImprovementType()>=0 then return end
        local p=Players[pid]
        local resource=plot:GetResourceType()
        local jobs=validHosts[plan.quarter][resource]
        local picked
        -- Use only an unlocked improvement that actually supplies the
        -- producer. Stable row order breaks a tie between equivalent jobs.
        for ix in pairs(jobs or {}) do
            local row=GameInfo.Improvements[ix]
            local tech=row.PrereqTech and GameInfo.Technologies[row.PrereqTech]
            local civic=row.PrereqCivic and GameInfo.Civics[row.PrereqCivic]
            if (not tech or p:GetTechs():HasTech(tech.Index)) and (not civic or p:GetCulture():HasCivic(civic.Index))
                    and ImprovementBuilder.CanHaveImprovement(plot,ix,pid) and (not picked or ix<picked) then
                picked=ix
            end
        end
        if not picked then return end
        local name=GameInfo.Improvements[picked].ImprovementType
        local event='CSC_AI_WANT_'..name
        -- Eight Online turns cover the observed foundation-to-harvest
        -- window. Both arms publish identical facts and log reads. Only
        -- the treatment returns true at the native strategy query.
        p:SetProperty(event..'_PLOT',plan.supplier)
        p:SetProperty(event..'_RESOURCE',resource)
        p:SetProperty(event,turn+7)
        print('CSC_TEST_SUPPLIER_JOB_OFFER',turn,pid,city:GetID(),plan.source,plan.supplier,name,enabled)
    end
end
