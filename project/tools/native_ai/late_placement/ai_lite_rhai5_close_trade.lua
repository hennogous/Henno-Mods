-- Replay only. The ordinary two-slot selector has already checked the
-- working supply and actual building across the exchange. Capture its
-- choices BEFORE paired_start fills free slots with preparatory work.
-- At +48, observed Granary contracts were often around 700–1,450.
-- Another 96 private units tests whether a completed trade can compete
-- with mid-range orders. Civ still chooses, pays for and builds the item.
do
    local ready=servicePolicy.readyBuyer
    function servicePolicy.readyBuyer(city,pid,snapshot)
        ready(city,pid,snapshot)
        local first=snapshot.readyProducer
        -- The shared selector ranks direct Stage 2/3 trades 8/7. Its
        -- prerequisite offers are negative. At this point the second
        -- slot accepts only direct trades, never a prerequisite.
        if first and first.merit>=7 then snapshot.closeFirst=first.building end
        snapshot.closeSecond=snapshot.secondaryBuilding
    end

    local function grade(city,center,building,direct,turn)
        if not building then return end
        local key=propertyPrefix..building
        local value=center:GetProperty(key)
        if not value or value<1 then return end
        local rule='CSC_AI_CLOSE_'..building
        if direct and city:GetProperty(rule..'_BOUND')~=1 then
            city:AttachModifierByID(rule)
            city:SetProperty(rule..'_BOUND',1)
        end
        -- The ordinary writers already clear retired switches on slot
        -- changes or capture. Also downgrade an unchanged building if
        -- its partner disappeared and it now qualifies only as preparation.
        local wanted=direct and 2 or 1
        if value~=wanted then
            center:SetProperty(key,wanted)
            print('CSC_LITE_TRADE_GRADE',turn,center:GetIndex(),building,wanted)
        end
    end

    local review=servicePolicy.review
    function servicePolicy.review(city,center,pid,turn,snapshot,plans)
        review(city,center,pid,turn,snapshot,plans)
        local first=snapshot.readyProducer and snapshot.readyProducer.building
        local second=snapshot.secondaryBuilding
        grade(city,center,first,first==snapshot.closeFirst,turn)
        grade(city,center,second,second==snapshot.closeSecond,turn)
    end
end
