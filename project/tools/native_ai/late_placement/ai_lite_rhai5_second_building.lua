-- RHAI5 compatibility trial. A city can have two Quarters ready to supply
-- an existing customer, or need a producer and a customer building for
-- different exchanges. Publish at most two distinct local building cues.
-- The native queue still chooses one investment from the usual competition.
do
    local secondaryKey = 'CSC_AI_LITE_SECOND_READY_BUILDING'
    local function better(a,b)
        if not a then return b end
        if not b or a.merit>b.merit or (a.merit==b.merit and a.building<=b.building) then return a end
        return b
    end

    -- advanceChain examines each Quarter once per city review. Compare its
    -- best legal producer with earlier Quarters' choices. Keep one runner-up
    -- in the current snapshot, with the original merit and tie-break. This
    -- reuses every supplier, buyer and CanProduce check in the single-slot
    -- policy. A prerequisite can win the primary slot in its usual order.
    local ordinaryAdvance=servicePolicy.advanceChain
    function servicePolicy.advanceChain(city,player,turn,profile,ring,district,snapshot)
        local previous=snapshot.readyProducer
        snapshot.readyProducer=nil
        ordinaryAdvance(city,player,turn,profile,ring,district,snapshot)
        local candidate=snapshot.readyProducer
        local first=better(previous,candidate)
        if previous and candidate and previous.building~=candidate.building then
            local other=first==previous and candidate or previous
            if other.merit>=7 then snapshot.otherReadyProducer=better(snapshot.otherReadyProducer,other) end
        end
        snapshot.readyProducer=first
    end

    local ordinaryBuyer = servicePolicy.readyBuyer
    function servicePolicy.readyBuyer(city,pid,snapshot)
        local producer = snapshot.readyProducer
        snapshot.readyProducer = nil
        ordinaryBuyer(city,pid,snapshot)
        local buyer = snapshot.readyProducer
        local first=better(producer,buyer)
        local second=snapshot.otherReadyProducer
        if first==buyer and producer and producer.merit>=7 and producer.building~=buyer.building then
            second=better(second,producer)
        end
        if first==producer and buyer and buyer.building~=producer.building then second=better(second,buyer) end
        snapshot.readyProducer=first
        snapshot.secondaryBuilding=second and second.building~=first.building and second.building or nil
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
