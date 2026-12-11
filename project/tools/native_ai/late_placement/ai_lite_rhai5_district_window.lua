-- Diagnostic only. A working supplier and an operating partner already
-- earned this unfinished Quarter a type preference in the resume pass.
-- Test the other half of RH's priority at the next production comparison.
-- All RH properties are read-only. No queue changes or economic payouts.
do
    -- The control records the same opportunities and returns false to Civ.
    local publish=true
    local key='CSC_AI_RH_START'
    local function clearWindow(player,turn)
        -- RH_m028's WarEco, serious danger and foundation switches take
        -- precedence. Its nine named favorites each carry their own +50.
        -- Civ may return zero Lua values for a missing property. A local
        -- normalizes that to nil so tonumber still receives one argument.
        local dangerTurn=player:GetProperty('RH_SD_T')
        if (tonumber(dangerTurn) or -10)>=turn-1
                or player:GetProperty('RH_DPL_NUDGE')==1 then return false end
        for i=1,9 do
            if player:GetProperty('RH_DPL_FAV_'..i)==1 then return false end
        end
        local warTier=player:GetProperty('RH_WAR_TIER')
        local tier=tonumber(warTier)
        if tier then return tier<2 end
        local dip=player:GetDiplomacy()
        if not dip then return false end
        for _,id in ipairs(PlayerManager.GetAliveMajorIDs()) do
            if id~=player:GetID() and dip:IsAtWarWith(id) then return false end
        end
        return true
    end

    local function waiting(city,district,q)
        if not district or district:IsComplete() or district:IsPillaged()
                or district:GetProperty('RH_DPL_OURS')~=1
                or district:GetProperty('RH_DPL_PR')~=nil then return false end
        local queue=city:GetBuildQueue()
        -- Started() in RH_m028 records the current item even when this
        -- gameplay context lacks the UI's numeric district progress.
        if not queue or not queue.CurrentlyBuilding or queue:CurrentlyBuilding()==q.DistrictType then return false end
        if queue.HasDistrictProductionProgress and queue:HasDistrictProductionProgress(q.Index) then return false end
        return true
    end

    local function wanted(pid)
        if not servicePolicy.isSinglePlayer or not servicePolicy.isSinglePlayer() then return false end
        local p=Players[pid]
        local turn=Game.GetCurrentGameTurn()
        if not p or p:IsHuman() or Game:GetProperty('CSC_AI_OriginalHuman_'..pid)~=0
                or (p:GetProperty(key) or -1)<turn then return false end
        local city=CityManager.GetCity(pid,p:GetProperty(key..'_CITY'))
        local q=GameInfo.Districts[p:GetProperty(key..'_TYPE')]
        if not city or not q then return false end
        local d=city:GetDistricts():GetDistrict(q.Index)
        return waiting(city,d,q) and d:GetID()==p:GetProperty(key..'_ID') and clearWindow(p,turn)
    end
    local seen={}
    GameEvents.CSC_AI_RH_START.Add(function(pid)
        local active=wanted(pid)
        local turn=Game.GetCurrentGameTurn()
        if active and seen[pid]~=turn then
            print('CSC_LITE_DISTRICT_READ',turn,pid,Players[pid]:GetProperty(key..'_CITY'),tostring(publish))
            seen[pid]=turn
        end
        return publish and active
    end)
    GameEvents.CSC_AI_RH_STOP.Add(function(pid) return not (publish and wanted(pid)) end)

    function servicePolicy.tryDistrictWindow(player,city,turn,district,q)
        if not waiting(city,district,q) or not clearWindow(player,turn) then return end
        -- Six turns (half the standard Lite request) give Civ several
        -- decision opportunities. Persist the target across save/load.
        -- A single foundation cannot renew forever or crowd out another.
        if district:GetProperty(key) or wanted(player:GetID()) then return end
        player:SetProperty(key..'_CITY',city:GetID())
        player:SetProperty(key..'_TYPE',q.Index)
        player:SetProperty(key..'_ID',district:GetID())
        player:SetProperty(key,turn+5)
        district:SetProperty(key,turn)
        print('CSC_LITE_DISTRICT_WINDOW',turn,player:GetID(),city:GetID(),q.DistrictType)
    end
end
