-- Lightweight trial in CSC's normal gameplay context. The two preceding Lua
-- modules read owned district sites and select one exact terrain cue per
-- Quarter. This adapter changes the stock city modifier's plot property.
-- Civ evaluates its private yield at the next ordinary district comparison.
local ordered = {}
for _, profile in pairs(profiles) do ordered[#ordered+1] = profile end
table.sort(ordered,function(a,b) return a.district.DistrictType < b.district.DistrictType end)
local reviewInterval = 12
local lastReview = 'CSC_AI_LOCAL_REVIEW_TURN'
local ownerKey = 'CSC_AI_LOCAL_CUE_OWNER'

local function singlePlayer()
    if GameConfiguration and type(GameConfiguration.IsAnyMultiplayer) == 'function' and type(GameConfiguration.IsHotseat) == 'function' then
        return GameConfiguration.IsAnyMultiplayer() == false and GameConfiguration.IsHotseat() == false
    end
    local ui = ExposedMembers and ExposedMembers.CSC_Adjacency
    return ui and type(ui.IsSinglePlayer) == 'function' and ui.IsSinglePlayer() == true
end

local function activeKey(profile)
    return 'CSC_AI_LOCAL_ACTIVE_' .. profile.district.DistrictType
end
if servicePolicy then servicePolicy.isSinglePlayer=singlePlayer end

local function update(city, center, player, profile, cue, turn)
    if pairPolicy then return pairPolicy.update(city,center,player,profile,cue,turn,ownerKey) end
    local district = profile.district.DistrictType
    local key = activeKey(profile)
    local previous = center:GetProperty(key)
    local rule = cue and ('CSC_AI_SITE_' .. district .. '__' .. cue.terrain .. '_' .. cue.cutoff)
    local bound = rule and ('CSC_AI_BOUND_' .. rule)
    if previous == rule and (not rule or city:GetProperty(bound) == 1) then return end
    if previous then center:SetProperty(previous,0) end
    center:SetProperty(key,nil)
    if rule then
        -- Attach once per city instance. Both the attachment marker and
        -- the center property survive a save/reload. Reusing a previous
        -- layout reopens the existing gate without stacking a second award.
        if city:GetProperty(bound) ~= 1 then
            city:AttachModifierByID(rule)
            city:SetProperty(bound,1)
        end
        center:SetProperty(ownerKey,player)
        center:SetProperty(rule,1)
        center:SetProperty(key,rule)
    end
    print('CSC_LOCAL_CUE_CHANGE',turn,player,city:GetID(),district,previous or '-',rule or '-',
        cue and cue.hits or 0,cue and cue.total or 0,cue and cue.customerRank or 0)
end

local function reviewCity(chosen,chosenCenter,id,turn)
    local evaluated, matched = 0, 0
    local snapshot
    local plans={}
    for _, profile in ipairs(ordered) do
        local cue
        if not chosen:GetDistricts():HasDistrict(profile.district.Index) then
            snapshot = snapshot or citySites(chosen,id)
            local sites = ownedSites(chosen,id,profile,snapshot)
            evaluated = evaluated + #sites
            if pairPolicy then
                cue = pairPolicy.choose(sites,chosen,id,profile,turn)
            else
                cue = selectMaterialCue(sites,terrainKeys)
            end
            if cue then matched = matched + 1 end
            if servicePolicy and cue and cue.target then plans[profile.district.Index]=cue.target end
        end
        -- The diagnostic replay reads the two competing Quarter plots at a
        -- pre-growth review. Ordinary AI Lite installs no diagnostic reader.
        local observe=servicePolicy and servicePolicy.observeEarlyQuarter
        local before=observe and cue and cue.target and observe(chosen,id,profile,cue,snapshot,turn)
        update(chosen,chosenCenter,id,profile,cue,turn)
        if before then observe(chosen,id,profile,cue,snapshot,turn,before) end
    end
    if servicePolicy then
        snapshot=snapshot or citySites(chosen,id)
        servicePolicy.review(chosen,chosenCenter,id,turn,snapshot,plans)
        if servicePolicy.guardSupply then servicePolicy.guardSupply(chosen,chosenCenter,id,turn,snapshot) end
    end
    chosen:SetProperty(lastReview,turn)
    print('CSC_LOCAL_CUE_REVIEW',turn,id,chosen:GetID(),evaluated,matched)
end

local function reviewPlayer(player, turn)
    local id = player:GetID()
    -- Record initial humans while the original seats are intact. Autoplay
    -- can subsequently report the observer seat as an AI. Unknown old
    -- saves keep the database guidance until seat identity is established.
    local seatKey = 'CSC_AI_OriginalHuman_' .. id
    local original = Game:GetProperty(seatKey)
    if original == nil and turn <= 1 then
        original = player:IsHuman() and 1 or 0
        Game:SetProperty(seatKey,original)
    end
    local eligible = original == 0 and not player:IsHuman()
    if player:GetProperty('CSC_AI_LOCAL_PASS_TURN') == turn then return end
    player:SetProperty('CSC_AI_LOCAL_PASS_TURN',turn)

    local chosen, chosenCenter, oldest
    for _, city in player:GetCities():Members() do
        local center = Map.GetPlot(city:GetX(),city:GetY())
        local previousOwner = center:GetProperty(ownerKey)
        if previousOwner ~= nil and (previousOwner ~= id or not eligible) then
            -- Plot properties remain after conquest. Withdraw the old plan
            -- before the new owner's normal decisions, including human seats.
            for _, profile in ipairs(ordered) do update(city,center,id,profile,nil,turn) end
            if servicePolicy then servicePolicy.clear(city,center) end
            if servicePolicy and servicePolicy.clearProtection then servicePolicy.clearProtection(city,center) end
            center:SetProperty(ownerKey,nil)
        end
        if eligible then
            local reviewed = city:GetProperty(lastReview) or -reviewInterval
            if turn-reviewed >= reviewInterval and
                    (not chosen or reviewed < oldest or (reviewed == oldest and center:GetIndex() < chosenCenter:GetIndex())) then
                chosen,chosenCenter,oldest = city,center,reviewed
            end
        end
    end
    if not chosen then return end
    -- The ordinary pass always serves the oldest due city. A consequential
    -- change can justify one additional scan in the responsive trial.
    reviewCity(chosen,chosenCenter,id,turn)
    if servicePolicy and servicePolicy.reviewUrgentCity then
        servicePolicy.reviewUrgentCity(player,turn,chosen)
    end
end

local disabled = false
local function advance()
    if disabled or not singlePlayer() then return end
    local turn = Game.GetCurrentGameTurn()
    local clock = os and os.clock
    local started = clock and clock()
    local ok, message = pcall(function()
        for _, player in ipairs(PlayerManager.GetAliveMajors()) do reviewPlayer(player,turn) end
    end)
    if started then print('CSC_LOCAL_CUE_LUA_MICROS',turn,math.floor((clock()-started)*1000000+0.5)) end
    if not ok then
        disabled = true
        print('CSC_LOCAL_CUE_FAULT',turn,message)
        -- A partial review can leave an old terrain gate active. Withdraw
        -- existing gates before handing these cities back to database guidance.
        for _, player in ipairs(PlayerManager.GetAliveMajors()) do
            for _, city in player:GetCities():Members() do
                local center = Map.GetPlot(city:GetX(),city:GetY())
                for _, profile in ipairs(ordered) do
                    pcall(update,city,center,player:GetID(),profile,nil,turn)
                end
                if servicePolicy then pcall(servicePolicy.clear,city,center) end
                if servicePolicy and servicePolicy.clearProtection then pcall(servicePolicy.clearProtection,city,center) end
            end
        end
    end
end
GameEvents.OnGameTurnStarted.Add(advance)
if pairPolicy and pairPolicy.guardFrontier and Events and Events.CityTileOwnershipChanged then
    Events.CityTileOwnershipChanged.Add(function(pid,cid)
        if disabled or not singlePlayer() or Game:GetProperty('CSC_AI_OriginalHuman_'..pid)~=0 then return end
        local city=CityManager.GetCity(pid,cid)
        if not city then return end
        -- Make this city eligible on the next planning pass. Coalesce several
        -- acquisitions and preserve the one-city-per-player scan budget.
        local due=Game.GetCurrentGameTurn()-reviewInterval
        local reviewed=city:GetProperty(lastReview)
        if reviewed and reviewed>due then city:SetProperty(lastReview,due) end
    end)
end
if pairPolicy and Events then
    -- City-center properties can outlive a reservation or an owner. Clear
    -- both slots as soon as a Quarter occupies its site or a city changes
    -- hands. No city-wide search is needed for either event.
    if Events.DistrictAddedToMap then Events.DistrictAddedToMap.Add(function(pid,did,cid,x,y,kind)
        if not singlePlayer() then return end
        local city = CityManager.GetCity(pid,cid)
        local plot = Map.GetPlot(x,y)
        local profile = profiles[plot and plot:GetDistrictType() or kind]
        if city and profile then
            update(city,Map.GetPlot(city:GetX(),city:GetY()),pid,profile,nil,Game.GetCurrentGameTurn())
        end
    end) end
    if Events.CityTransfered then Events.CityTransfered.Add(function(pid,cid)
        if not singlePlayer() then return end
        local city = CityManager.GetCity(pid,cid)
        if not city then return end
        local center = Map.GetPlot(city:GetX(),city:GetY())
        for _,profile in ipairs(ordered) do update(city,center,pid,profile,nil,Game.GetCurrentGameTurn()) end
        if servicePolicy then servicePolicy.clear(city,center) end
        if servicePolicy and servicePolicy.clearProtection then servicePolicy.clearProtection(city,center) end
        center:SetProperty(ownerKey,nil)
    end) end
end
if Events and Events.LoadScreenClose then Events.LoadScreenClose.Add(advance) end
-- The normal game-load callback runs before the controller starts autoplay.
-- Capture the original seats here as well as at the first turn boundary.
if not (servicePolicy and servicePolicy.deferFirstReview) then advance() end
print('CSC_LOCAL_CUE_INSTALLED',#ordered)
