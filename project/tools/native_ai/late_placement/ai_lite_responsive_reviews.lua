-- AI Lite trial. City and map events mark a city's existing review as due.
-- All scans and bid updates still run through reviewPlayer on a game turn.
-- The oldest due city keeps its normal scan. A second slot handles urgent
-- changes first, then an expiring request in another due city.
local function eligibleSeat(pid)
    return pid and pid>=0 and not disabled and singlePlayer()
        and Game:GetProperty('CSC_AI_OriginalHuman_'..pid)==0
        and Players[pid] and not Players[pid]:IsHuman()
end

local function wakeCity(city,reason)
    if not city then return end
    local due=Game.GetCurrentGameTurn()-reviewInterval
    local old=city:GetProperty(lastReview)
    if old and old>due then city:SetProperty(lastReview,due) end
    local key='CSC_AI_LITE_URGENT_'..city:GetOwner()
    if city:GetProperty(key)==nil then
        city:SetProperty(key,Game.GetCurrentGameTurn())
        print('CSC_LITE_REVIEW_DUE',Game.GetCurrentGameTurn(),city:GetOwner(),city:GetID(),reason)
    end
end

-- An empire strategy lives for 12 turns. Mark the requesting city even
-- when another city has already requested the same item. This allows a
-- timely recheck without extending a preference after its reason vanished.
local lastDemand='CSC_AI_LITE_LAST_DEMAND'
function servicePolicy.noteDemand(city,turn)
    if city:GetProperty(lastDemand)~=turn then city:SetProperty(lastDemand,turn) end
end

function servicePolicy.reviewUrgentCity(player,turn,ordinary)
    local pid=player:GetID()
    local key='CSC_AI_LITE_URGENT_'..pid
    if ordinary:GetProperty(key) then ordinary:SetProperty(key,nil) end
    local chosen,oldest,due,prior
    for _,city in player:GetCities():Members() do
        local since=city:GetProperty(key)
        if since and (not chosen or since<oldest or (since==oldest and city:GetID()<chosen:GetID())) then
            chosen,oldest=city,since
        elseif not chosen and city:GetID()~=ordinary:GetID() then
            local reviewed=city:GetProperty(lastReview)
            if reviewed and turn-reviewed>=reviewInterval then
                local demand=city:GetProperty(lastDemand)
                if demand and demand>=reviewed and
                        (not due or reviewed<prior or (reviewed==prior and city:GetID()<due:GetID())) then
                    due,prior=city,reviewed
                end
            end
        end
    end
    if not chosen and due then
        chosen,oldest=due,prior
        print('CSC_LITE_DEMAND_REVIEW',turn,pid,chosen:GetID(),prior)
    end
    if chosen then
        chosen:SetProperty(key,nil)
        reviewCity(chosen,Map.GetPlot(chosen:GetX(),chosen:GetY()),pid,turn)
        print('CSC_LITE_EXTRA_REVIEW',turn,pid,chosen:GetID(),oldest)
    end
end

-- The UI bridge reads the native capacity, including civilization and
-- district exceptions. Growth can open a slot between ordinary scans.
-- Leave a fully zoned city on its existing review schedule.
local function populationChanged(pid,cid)
    if not eligibleSeat(pid) then return end
    local city=CityManager.GetCity(pid,cid)
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if city and ui and ui.GetDistrictCapacity then
        local capacity=ui.GetDistrictCapacity(pid,cid)
        if capacity and capacity.allowed and capacity.used and capacity.allowed>capacity.used then
            wakeCity(city,'population_with_open_slot')
        end
    end
end

-- Firaxis supplies the selected item's index or hash. The loaded gameplay
-- catalogue includes mapped replacements. Improving a buyer in another
-- city can change the producer's opportunity across the city boundary.
local relevant={}
local sourceResources={}
for _,resources in pairs(validHosts) do
    for resource in pairs(resources) do sourceResources[resource]=true end
end
for _,rows in pairs(investments) do
    for _,r in ipairs(rows) do
        relevant[r.building.Index]=r.building.Index
        relevant[r.building.Hash]=r.building.Index
    end
end
local function productionChanged(pid,cid,kind,item)
    if kind==1 and relevant[item] and eligibleSeat(pid) then
        wakeCity(CityManager.GetCity(pid,cid),'mapped_building_queue')
    end
end
-- A buyer can belong to a neighboring city. Its local building valuation
-- depends on the producer and supply on this side of the border. Mark only
-- mapped hosts for review. The normal turn pass still owns all scoring, and
-- wakeCity coalesces repeated events without spending another review slot.
local buyerHosts={}
for quarter,rows in pairs(investments) do
    local hosts={}
    for _,r in ipairs(rows) do
        if r.role=='customer' and r.stage<=3 then hosts[r.host]=true end
    end
    if next(hosts) then buyerHosts[quarter]=hosts end
end
local function wakeBuyers(q,pid)
    local hosts=q and buyerHosts[q:GetDistrictType()]
    if not hosts or q:GetOwner()~=pid then return end
    local own=Cities.GetPlotPurchaseCity(q)
    if not own then return end
    for dir=0,5 do
        local plot=Map.GetAdjacentPlot(q:GetX(),q:GetY(),dir)
        if plot and plot:GetOwner()==pid then
            local kind=plot:GetDistrictType()
            if hosts[kind] or hosts[replacements[kind]] then
                local other=Cities.GetPlotPurchaseCity(plot)
                if other and other:GetOwner()==pid and other:GetID()~=own:GetID() then
                    wakeCity(other,'neighbor_producer')
                end
            end
        end
    end
end
local function buildingChanged(x,y,item,pid,cid)
    local ix=relevant[item]
    if not ix or not eligibleSeat(pid) then return end
    local city=CityManager.GetCity(pid,cid)
    if not city then return end
    local buildings=city:GetBuildings()
    local state=buildings:HasBuilding(ix) and not buildings:IsPillaged(ix) and 1 or 0
    local key='CSC_AI_LITE_BUILDING_STATE_'..ix
    if city:GetProperty(key)==state then return end
    city:SetProperty(key,state)
    wakeCity(city,'mapped_building')
    wakeBuyers(Map.GetPlot(x,y),pid)
    for dir=0,5 do
        local q=Map.GetAdjacentPlot(x,y,dir)
        if q and q:GetOwner()==pid and profiles[q:GetDistrictType()] then
            wakeCity(Cities.GetPlotPurchaseCity(q),'neighbor_building')
        end
    end
end

-- ImprovementChanged can also mean a citizen began working the plot.
-- Wake the Quarter city only when the actual mapped supplier changes
-- between working and down. Track the last observed state on its plot so
-- repeated notifications and a save/reload do not cause extra reviews.
local function supplierChanged(x,y,removed)
    local p=Map.GetPlot(x,y)
    if not p then return end
    local current=p:GetResourceType()
    -- The removal event supplies the former resource after a harvest.
    -- An improvement event then sees an empty plot. A visibility refresh
    -- can report removal while the deposit is still physically present.
    if removed~=nil and current==removed then return end
    local resource=removed or current
    if not sourceResources[resource] then return end
    local pid=p:GetOwner()
    if not eligibleSeat(pid) or not visibleResource(Players[pid],resource,{}) then return end
    for dir=0,5 do
        local q=Map.GetAdjacentPlot(x,y,dir)
        local ix=q and q:GetDistrictType()
        local hosts=validHosts[ix] and validHosts[ix][resource]
        if hosts and q:GetOwner()==pid then
            -- Distinguish a lost deposit from a surviving, unimproved one:
            -- the latter can still support a legal Builder job.
            local state=0
            if removed~=nil then
                state=-1
            elseif hosts[p:GetImprovementType()] and not p:IsImprovementPillaged() then
                state=1
            end
            local key='CSC_AI_LITE_SUPPLIER_STATE_'..q:GetIndex()
            if p:GetProperty(key)~=state then
                p:SetProperty(key,state)
                wakeCity(Cities.GetPlotPurchaseCity(q),removed~=nil and 'supplier_removed' or 'supplier_state')
                wakeBuyers(q,pid)
            end
        end
    end
end
local function improvementChanged(x,y) supplierChanged(x,y,nil) end
if Events.CityPopulationChanged then Events.CityPopulationChanged.Add(populationChanged) end
if Events.CityProductionChanged then Events.CityProductionChanged.Add(productionChanged) end
if Events.BuildingAddedToMap then Events.BuildingAddedToMap.Add(buildingChanged) end
if Events.BuildingChanged then Events.BuildingChanged.Add(buildingChanged) end
if Events.ImprovementAddedToMap then Events.ImprovementAddedToMap.Add(improvementChanged) end
if Events.ImprovementChanged then Events.ImprovementChanged.Add(improvementChanged) end
if Events.ImprovementRemovedFromMap then Events.ImprovementRemovedFromMap.Add(improvementChanged) end
if Events.ResourceRemovedFromMap then
    Events.ResourceRemovedFromMap.Add(function(x,y,resource)
        if resource~=nil then supplierChanged(x,y,resource) end
    end)
end
if GameEvents and GameEvents.OnImprovementPillaged then
    GameEvents.OnImprovementPillaged.Add(function(index)
        local plot=Map.GetPlotByIndex(index)
        if plot then improvementChanged(plot:GetX(),plot:GetY()) end
    end)
end
-- On load, process any saved urgent cities only after installing the same
-- dispatcher that handles the following turns. The pass stamp deduplicates
-- the subsequent LoadScreenClose callback.
advance()
print('CSC_LITE_RESPONSIVE_REVIEWS_READY')
