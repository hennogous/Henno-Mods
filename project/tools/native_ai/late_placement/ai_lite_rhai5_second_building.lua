-- RHAI5 compatibility trial. In a city hosting two exchanges, the missing
-- producer for one can compete with the missing customer building for the
-- other. Reuse the normal legal building checks and one city review. The
-- native queue sees the existing private yield once on each qualifying item.
do
    local secondaryKey = 'CSC_AI_LITE_SECOND_READY_BUILDING'
    local ordinaryBuyer = servicePolicy.readyBuyer
    function servicePolicy.readyBuyer(city,pid,snapshot)
        local producer = snapshot.readyProducer
        snapshot.readyProducer = nil
        ordinaryBuyer(city,pid,snapshot)
        local buyer = snapshot.readyProducer
        snapshot.secondaryBuilding = nil
        if not buyer then
            snapshot.readyProducer = producer
        elseif producer then
            -- Preserve the original merit and stable tie-break for the first
            -- slot. Only a direct seller earns the second offer; a possible
            -- prerequisite still competes through the normal single slot.
            local producerFirst = producer.merit>buyer.merit or
                (producer.merit==buyer.merit and producer.building<=buyer.building)
            snapshot.readyProducer = producerFirst and producer or buyer
            if producer.merit>=7 and producer.building~=buyer.building then
                snapshot.secondaryBuilding = producerFirst and buyer.building or producer.building
            end
        end
    end

    local function publishSecondary(city,center,wanted)
        local old = center:GetProperty(secondaryKey)
        if not old and not wanted then return end
        -- The primary writer runs first. An item can move between slots on
        -- the same review. Keep its rule on while either slot still owns it.
        if old and old~=wanted and old~=center:GetProperty(producerTypeKey) then
            center:SetProperty(propertyPrefix..old,0)
        end
        if wanted then
            local rule = propertyPrefix..wanted
            if city:GetProperty(rule..'_BOUND')~=1 then
                city:AttachModifierByID(rule)
                city:SetProperty(rule..'_BOUND',1)
            end
            if center:GetProperty(rule)~=1 then center:SetProperty(rule,1) end
        end
        if old~=wanted then
            center:SetProperty(secondaryKey,wanted)
            print('CSC_LITE_SECOND_READY_BUILDING',Game.GetCurrentGameTurn(),center:GetIndex(),wanted or '-')
        end
    end

    local review,clear = servicePolicy.review,servicePolicy.clear
    function servicePolicy.review(city,center,pid,turn,snapshot,plans)
        review(city,center,pid,turn,snapshot,plans)
        publishSecondary(city,center,snapshot.secondaryBuilding)
    end
    function servicePolicy.clear(city,center)
        clear(city,center)
        publishSecondary(city,center,nil)
    end
end
