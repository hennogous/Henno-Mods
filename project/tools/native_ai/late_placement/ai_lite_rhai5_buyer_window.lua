-- Replay only. In six supplied cities the buyer cue appeared before the
-- first recorded Mill request and the Granary never got a request by 200.
-- Waiting for completion can miss the city's ordinary building comparison.
-- Test the same +96 increment as close_trade, now on the first buyer only,
-- including preparation. The control receives identical dormant SQL.
do
    local buyers={}
    for _,rows in pairs(investments) do
        for _,row in ipairs(rows) do
            if row.role=='customer' and row.stage==2 then
                buyers[row.building.BuildingType]=true
            end
        end
    end

    local function strengthen(city,center,turn,item)
        if not buyers[item] then return end
        -- The paired writers already resolve legal supply, prerequisites,
        -- local ownership and competing exchanges. Only their two active
        -- building switches qualify. The same writers clear retired offers.
        local key=propertyPrefix..item
        if center:GetProperty(key)~=1 then return end
        local rule='CSC_AI_CLOSE_'..item
        if city:GetProperty(rule..'_BOUND')~=1 then
            city:AttachModifierByID(rule)
            city:SetProperty(rule..'_BOUND',1)
        end
        center:SetProperty(key,2)
        print('CSC_LITE_BUYER_WINDOW',turn,center:GetIndex(),item)
    end

    local review=servicePolicy.review
    function servicePolicy.review(city,center,pid,turn,snapshot,plans)
        review(city,center,pid,turn,snapshot,plans)
        strengthen(city,center,turn,snapshot.readyProducer and snapshot.readyProducer.building)
        strengthen(city,center,turn,snapshot.secondaryBuilding)
    end
end
