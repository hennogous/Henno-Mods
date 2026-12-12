-- Controller only. Run once in Gameplay and once in PlotInfo while the
-- same replay is paused. These are reads. CheckActiveProduction, despite
-- its name, enters the queue processor and is deliberately absent.
-- auditSeats and auditContext are locals supplied by the controller.
local function value(queue,method,...)
    if not queue[method] then return '-' end
    local ok,result=pcall(queue[method],queue,...)
    if ok and result~=nil then return tostring(result) end
    return '-'
end
local function sample(pid,city,queue,kind,index)
    local field='Has'..kind..'ProductionProgress'
    local amount,one,two='-','-','-'
    if auditContext=='UI' then
        amount=value(queue,'Get'..kind..'Progress',index)
    else
        -- XP2 reads the third Lua stack value, including self. Compare
        -- the common one-index call with a placeholder followed by index.
        one=value(queue,field,index)
        two=value(queue,field,0,index)
    end
    print('CSC_QUEUE_API',Game.GetCurrentGameTurn(),auditContext,pid,city:GetID(),kind,index,amount,one,two)
end
for pid in pairs(auditSeats) do
    local player=Players[pid]
    if player then
        for _,city in player:GetCities():Members() do
            local queue=city:GetBuildQueue()
            local districts=city:GetDistricts()
            local function district(d)
                if d and not d:IsComplete() then sample(pid,city,queue,'District',d:GetType()) end
            end
            if auditContext=='UI' then
                for _,d in districts:Members() do district(d) end
            else
                for i=0,districts:GetNumDistricts()-1 do district(districts:GetDistrictByIndex(i)) end
            end
            -- The two contexts expose different order identities. Only a
            -- matching building index will be joined by the offline reader.
            local current
            if auditContext=='UI' then
                current=tonumber(value(queue,'GetCurrentProductionTypeHash'))
            else
                current=value(queue,'CurrentlyBuilding')
            end
            local b=current and GameInfo.Buildings[current]
            if b then sample(pid,city,queue,'Building',b.Index) end
        end
    end
end
print('CSC_QUEUE_API_END',Game.GetCurrentGameTurn(),auditContext)
