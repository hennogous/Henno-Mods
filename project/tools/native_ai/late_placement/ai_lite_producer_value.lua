-- AI Lite trial. The city already has a working supplier and a customer
-- building next door. Tell Civ what it stands to gain from the next legal
-- producer. The native building evaluator reads its local private yield;
-- ordinary production, purchases, and previously selected builds still compete.
local propertyPrefix='CSC_AI_READY_'
local producerPlotKey='CSC_AI_LITE_READY_PLOT'
local producerTypeKey='CSC_AI_LITE_READY_BUILDING'

-- Multiple producers can share a stage. Only an authored transaction from
-- this seller to the operating buyer qualifies. A civilization's building
-- replacement inherits its parent's transaction when the host is eligible.
local sellerForBuyer,baseBuilding={},{}
for t in GameInfo.CSC_BuildingTransactions() do
    if t.SpatialRule=='ADJACENT_OWNED' then
        local source=GameInfo.Buildings[t.SourceBuildingType]
        local buyer=GameInfo.Buildings[t.PartnerBuildingType]
        if source and buyer then
            sellerForBuyer[buyer.Index]=sellerForBuyer[buyer.Index] or {}
            sellerForBuyer[buyer.Index][source.Index]=true
        end
    end
end
for r in GameInfo.BuildingReplaces() do
    local parent=GameInfo.Buildings[r.ReplacesBuildingType]
    local child=GameInfo.Buildings[r.CivUniqueBuildingType]
    if parent and child then baseBuilding[child.Index]=parent.Index end
end
local function operatingBuyers(rows,ring,pid)
    local sellers={}
    for _,plot in ipairs(ring.hosts) do
        local kind=plot:GetDistrictType()
        local city=Cities.GetPlotPurchaseCity(plot)
        if city and city:GetOwner()==pid then
            local district=city:GetDistricts():GetDistrict(kind)
            if district and district:IsComplete() and not district:IsPillaged()
                    and district:GetX()==plot:GetX() and district:GetY()==plot:GetY() then
                local buildings=city:GetBuildings()
                for _,r in ipairs(rows) do
                    if r.role=='customer' and r.stage<=3 and (r.host==kind or r.host==replacements[kind]) then
                        local ix=r.building.Index
                        if buildings:HasBuilding(ix) and not buildings:IsPillaged(ix)
                                and buildings:GetBuildingLocation(ix)==plot:GetIndex() then
                            for seller in pairs(sellerForBuyer[ix] or {}) do sellers[seller]=true end
                            for seller in pairs(sellerForBuyer[baseBuilding[ix]] or {}) do sellers[seller]=true end
                        end
                    end
                end
            end
        end
    end
    return sellers
end

local previousAdvance=servicePolicy.advanceChain
function servicePolicy.advanceChain(city,player,turn,profile,ring,district,snapshot)
    previousAdvance(city,player,turn,profile,ring,district,snapshot)
    if not district or not district:IsComplete() or district:IsPillaged() or ring.baseWorking==0 then return end
    local rows=investments[profile.district.Index] or {}
    local pid=player:GetID()
    local sellers=operatingBuyers(rows,ring,pid)
    if not next(sellers) then return end
    local ui=ExposedMembers and ExposedMembers.CSC_Adjacency
    if not ui or not ui.CanProduceItem then return end
    local buildings=city:GetBuildings()
    local needed={}
    for _,r in ipairs(rows) do
        if r.role=='producer' and sellers[r.building.Index] and not buildings:HasBuilding(r.building.Index) then
            -- A Mill or Textile Workshop can be the next step towards a later
            -- exchange. Use Firaxis's actual prerequisite alternatives. Once
            -- any alternative is present it no longer needs this extra bid.
            local parents=prerequisites[r.building.Index] or {}
            local present=false
            for _,ix in ipairs(parents) do if buildings:HasBuilding(ix) then present=true;break end end
            if not present then for _,ix in ipairs(parents) do needed[ix]=true end end
        end
    end
    for _,r in ipairs(rows) do
        if r.role=='producer' and r.stage<=3 and not buildings:HasBuilding(r.building.Index) then
            local direct=sellers[r.building.Index]
            if (direct or needed[r.building.Index]) and canCityProduce(ui,snapshot,pid,city:GetID(),r.building.Hash) then
                -- One extra valuation per city. Finishing an exchange takes
                -- precedence over preparing a prerequisite. Prefer the
                -- earlier stage, then the stable building type on equal merit.
                local merit=(direct and 10 or 0)-r.stage
                local best=snapshot.readyProducer
                if not best or merit>best.merit or (merit==best.merit and r.building.BuildingType<best.building) then
                    snapshot.readyProducer={merit=merit,building=r.building.BuildingType,
                        plot=Map.GetPlot(district:GetX(),district:GetY()):GetIndex()}
                end
            end
        end
    end
end

local function setProducer(city,center,best)
    local oldPlot=center:GetProperty(producerPlotKey)
    local oldBuilding=center:GetProperty(producerTypeKey)
    local at=best and best.plot
    local building=best and best.building
    if at and servicePolicy.cityBuildingValue then at=center:GetIndex() end
    if at==oldPlot and building==oldBuilding and
            (not at or not servicePolicy.cityBuildingValue or city:GetProperty(propertyPrefix..building..'_BOUND')==1) then return end
    if oldPlot and oldBuilding then
        local p=Map.GetPlotByIndex(oldPlot)
        if p then p:SetProperty(propertyPrefix..oldBuilding,0) end
    end
    if at then
        local rule=propertyPrefix..building
        if servicePolicy.cityBuildingValue and city:GetProperty(rule..'_BOUND')~=1 then
            -- Only a city with a real eligible exchange ever receives this
            -- modifier. A saved attachment reopens via its center property.
            city:AttachModifierByID(rule)
            city:SetProperty(rule..'_BOUND',1)
        end
        Map.GetPlotByIndex(at):SetProperty(rule,1)
    end
    center:SetProperty(producerPlotKey,at)
    center:SetProperty(producerTypeKey,building)
    if at then center:SetProperty('CSC_AI_LOCAL_CUE_OWNER',center:GetOwner()) end
    print('CSC_LITE_READY_PRODUCER',Game.GetCurrentGameTurn(),center:GetIndex(),at or -1,building or '-')
end
local priorClear=servicePolicy.clear
function servicePolicy.clear(city,center)
    priorClear(city,center)
    setProducer(city,center,nil)
end
local priorReview=servicePolicy.review
function servicePolicy.review(city,center,pid,turn,snapshot,plans)
    priorReview(city,center,pid,turn,snapshot,plans)
    if servicePolicy.readyBuyer then servicePolicy.readyBuyer(city,pid,snapshot) end
    setProducer(city,center,snapshot.readyProducer)
end
print('CSC_LITE_READY_PRODUCER_RULES')
