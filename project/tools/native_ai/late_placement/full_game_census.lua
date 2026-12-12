-- Passive full-game census, promoted from the existing endpoint comparison.
-- Reads physical suppliers, Quarter/customer buildings, native source properties
-- and empire output. It never publishes bids, changes game facts or issues orders.
-- The caller supplies original AI seats and an exact sample turn. Keep these
-- rows compatible with the archived baseline so like-for-like totals can be read.
assert(CSC_ENDPOINT_EXPECTED_TURN and Game.GetCurrentGameTurn() == CSC_ENDPOINT_EXPECTED_TURN)
local keys = {
    BAKERS = {"GROWTH", "HOUSING", "TOURISM"},
    TAILORS = {"PRODUCTION", "FAITH", "TOURISM"},
}
-- Keep the three historical property columns on new maps. The independent
-- live Service observer checks recipients and active effects each turn.
if GameInfo.Districts.DISTRICT_CSC_APOTHECARIES_QUARTER then
    keys.APOTHECARIES = {"FAITH", "HEALING", "SCIENCE"}
end
local count = 0
local function emit(kind, ...)
    local fields = {...}
    for index, value in ipairs(fields) do fields[index] = tostring(value) end
    print("CSC_ENDPOINT_" .. kind .. "\t" .. table.concat(fields, "\t"))
    count = count + 1
end
local profiles = {}
for key, effects in pairs(keys) do
    local district = assert(GameInfo.Districts["DISTRICT_CSC_" .. key .. "_QUARTER"])
    profiles[district.DistrictType] = {key=key, effects=effects, sales={}, producers={}, customers={}}
end
local function profile(key)
    return profiles["DISTRICT_CSC_" .. key .. "_QUARTER"]
end
local districtReplacements, buildingReplacements = {}, {}
local populationExchanges = {}
local function addReplacement(list, original, unique)
    list[original] = list[original] or {}
    table.insert(list[original], unique)
end
for row in GameInfo.DistrictReplaces() do
    addReplacement(districtReplacements, row.ReplacesDistrictType, row.CivUniqueDistrictType)
end
for row in GameInfo.BuildingReplaces() do
    addReplacement(buildingReplacements, row.ReplacesBuildingType, row.CivUniqueBuildingType)
end
if CSC_MILESTONE_EXCHANGE_CENSUS then
    -- Read the published payout quantity in both directions. Use the
    -- physical pair from the census and keep its
    -- property values as raw evidence alongside independent Service effects.
    local outputs = {}
    for row in GameInfo.CSC_BuildingTransactionYields() do
        if row.AmountProperty then
            local legs = outputs[row.TransactionId] or {}
            legs[row.Recipient] = row.AmountProperty
            outputs[row.TransactionId] = legs
        end
    end
    for row in GameInfo.CSC_BuildingTransactions() do
        local legs = outputs[row.TransactionId]
        if legs and legs.SOURCE and legs.PARTNER and row.SpatialRule == 'ADJACENT_OWNED' then
            local source = populationExchanges[row.SourceBuildingType] or {}
            local requiresHost = row.PartnerDistrictMustFunction
            local record = {row = row, legs = legs, requiresHost = requiresHost == true or requiresHost == 1}
            source[row.PartnerBuildingType] = record
            for _, unique in ipairs(buildingReplacements[row.PartnerBuildingType] or {}) do
                source[unique] = record
            end
            populationExchanges[row.SourceBuildingType] = source
        end
    end
end
for row in GameInfo.CSC_QuarterFlowBuildings() do
    local p = profile(row.QuarterKey)
    if p then p.producers[row.BuildingType] = row.Stage end
end
local function addCustomer(p, stage, host, building)
    if not p or not stage or not GameInfo.Districts[host] or not GameInfo.Buildings[building] then return end
    local function register(district, typeName)
        p.customers[district] = p.customers[district] or {}
        local stages = p.customers[district]
        stages[stage] = stages[stage] or {}
        stages[stage][typeName] = true
    end
    local function registerFamily(district, typeName)
        if not district then return end
        register(district, typeName)
        for _, unique in ipairs(districtReplacements[district] or {}) do register(unique, typeName) end
    end
    registerFamily(host, building)
    for _, unique in ipairs(buildingReplacements[building] or {}) do
        registerFamily(assert(GameInfo.Buildings[unique]).PrereqDistrict, unique)
    end
end
for row in GameInfo.CSC_QuarterCustomerBuildings() do
    addCustomer(profile(row.QuarterKey), row.ProducerStage, row.DistrictType, row.BuildingType)
end
for row in GameInfo.CSC_Stage3CustomerTransactions() do
    addCustomer(profiles[row.SellerDistrictType], 3, row.CustomerDistrictType, row.CustomerBuildingType)
end
for row in GameInfo.CSC_QuarterWonderSales() do
    if profile(row.QuarterKey) then
        addCustomer(profile(row.QuarterKey), row.ProducerStage, "DISTRICT_WONDER", row.BuildingType)
    end
end
for _, p in pairs(profiles) do
    for row in GameInfo.Districts() do
        local host = row.DistrictType
        if CSC_Adjacency.HasTag("CLASS_CSC_" .. p.key .. "_SALES", host) then
            p.sales[host] = true
            for _, replacement in ipairs(districtReplacements[host] or {}) do p.sales[replacement] = true end
        end
    end
end
local compatible = {}
for row in GameInfo.Improvement_ValidResources() do
    compatible[row.ResourceType] = compatible[row.ResourceType] or {}
    compatible[row.ResourceType][assert(GameInfo.Improvements[row.ImprovementType]).Index] = true
end
local function buildingAt(city, typeName, plot)
    local index = assert(GameInfo.Buildings[typeName]).Index
    local buildings = city:GetBuildings()
    if not buildings:HasBuilding(index) or buildings:GetBuildingLocation(index) ~= plot then return 0 end
    return buildings:IsPillaged(index) and 1 or 2
end
local serviceBuildings = {}
for row in GameInfo.Buildings() do
    if keys[row.BuildingType:match("^BUILDING_CSC_(%u+)_STAGE_[234]_SERVICE")] then
        table.insert(serviceBuildings, row)
    end
end
local function observeNumber(object, method)
    local getter = object[method]
    if type(getter) == "function" then
        local ok, value = pcall(getter, object)
        if ok and type(value) == "number" then return value end
    end
    return "unavailable"
end
local production = assert(GameInfo.Yields.YIELD_PRODUCTION).Index
for _, pid in ipairs(CSC_ENDPOINT_PLAYERS) do
    local player = assert(Players[pid])
    emit("PLAYER", pid, player:IsAlive())
    if player:IsAlive() then
        local treasury = player:GetTreasury()
        emit("TREASURY", pid, treasury:GetGoldBalance(),
            observeNumber(treasury, "GetGoldYield"), observeNumber(treasury, "GetTotalMaintenance"))
        for _, city in player:GetCities():Members() do
            emit("CITY", pid, city:GetID(), city:GetPopulation(), city:GetYield(production),
                observeNumber(city:GetGrowth(), "GetFoodSurplus"))
            for _, row in ipairs(serviceBuildings) do
                if city:GetBuildings():HasBuilding(row.Index) then
                    emit("SERVICE_BUILDING", pid, city:GetID(), row.BuildingType,
                        city:GetBuildings():IsPillaged(row.Index))
                end
            end
            local districts = city:GetDistricts()
            for index = 0, districts:GetNumDistricts()-1 do
                local district = districts:GetDistrictByIndex(index)
                local p = profiles[GameInfo.Districts[district:GetType()].DistrictType]
                if p then
                    local plot = Map.GetPlot(district:GetX(), district:GetY())
                    local id = plot:GetIndex()
                    local properties = {}
                    for i, effect in ipairs(p.effects) do
                        properties[i] = city:GetProperty("CSC_" .. p.key .. "_STAGE_" .. (i+1) .. "_EFFECT_" .. effect) or 0
                    end
                    emit("QUARTER", p.key, pid, city:GetID(), id, district:IsComplete(),
                        district:IsPillaged(), plot:IsRiver(), properties[1], properties[2], properties[3])
                    -- Passive adjacency evidence for placement-quality audits.
                    -- Current uses actual loaded rules, not a policy bid. The
                    -- prospective local Mill is reported separately; neither
                    -- column assumes a future customer or proves a Service.
                    if CSC_AI_QuarterAdjacencyValue then
                        local value=CSC_AI_QuarterAdjacencyValue(
                            GameInfo.Districts[district:GetType()].DistrictType,plot,city,pid,true)
                        local complete=district:IsComplete()
                        emit("ADJACENCY",p.key,pid,city:GetID(),id,
                            complete and value.current.production or 0,
                            complete and value.current.gold or 0,value.production,value.gold)
                    end
                    local runningProducer = {}
                    for typeName, stage in pairs(p.producers) do
                        local status = buildingAt(city, typeName, id)
                        if status > 0 then emit("PRODUCER", id, stage, typeName, status) end
                        if CSC_MILESTONE_EXCHANGE_CENSUS and status == 2
                            and district:IsComplete() and not district:IsPillaged() then
                            runningProducer[stage] = typeName
                        end
                    end
                    for _, near in ipairs(Map.GetAdjacentPlots(plot:GetX(), plot:GetY())) do
                        if near:GetOwner() == pid then
                            local nearID = near:GetIndex()
                            local resource = GameInfo.Resources[near:GetResourceType()]
                            if resource and near:GetDistrictType() == -1
                                and CSC_Adjacency.ResourceVisible(pid, resource.Index)
                                and PlayersVisibility[pid]:IsRevealed(near:GetX(), near:GetY()) then
                                for _, class in ipairs({"BASE", "SPEC"}) do
                                    if CSC_Adjacency.HasTag("CLASS_CSC_" .. p.key .. "_" .. class, resource.ResourceType) then
                                        local valid = compatible[resource.ResourceType] or {}
                                        emit("MATERIAL", id, nearID, class, resource.ResourceType,
                                            valid[near:GetImprovementType()] == true and not near:IsImprovementPillaged())
                                    end
                                end
                            end
                            local host = GameInfo.Districts[near:GetDistrictType()]
                            if host then
                                local hostType = host.DistrictType
                                if p.sales[hostType] then emit("SALES", id, nearID, hostType) end
                                local buyer = Cities.GetPlotPurchaseCity(near)
                                -- Exact host construction and pillage are separate.
                                -- Legacy CUSTOMER's complete column below means
                                -- complete AND unpillaged, and SALES has no such
                                -- column. Keep it compatible while adding these
                                -- facts so offline material/customer joint counts
                                -- can include built-but-pillaged adjacency without
                                -- inventing completion for an unfinished footprint.
                                if buyer and buyer:GetOwner() == pid
                                    and (p.sales[hostType] or p.customers[hostType]) then
                                    local hostDistricts = buyer:GetDistricts()
                                    for i = 0, hostDistricts:GetNumDistricts()-1 do
                                        local d = hostDistricts:GetDistrictByIndex(i)
                                        if d:GetX() == near:GetX() and d:GetY() == near:GetY() then
                                            emit("CUSTOMER_HOST", id, nearID, hostType,
                                                d:IsComplete(), d:IsPillaged())
                                            break
                                        end
                                    end
                                end
                                for stage, types in pairs(p.customers[hostType] or {}) do
                                    local status, complete = 0, false
                                    if buyer and buyer:GetOwner() == pid then
                                        local hostDistricts = buyer:GetDistricts()
                                        for i = 0, hostDistricts:GetNumDistricts()-1 do
                                            local d = hostDistricts:GetDistrictByIndex(i)
                                            if d:GetX() == near:GetX() and d:GetY() == near:GetY() then
                                                complete = d:IsComplete() and not d:IsPillaged()
                                                break
                                            end
                                        end
                                        for typeName in pairs(types) do
                                            local present = buildingAt(buyer, typeName, nearID)
                                            status = math.max(status, present)
                                            local contracts = populationExchanges[runningProducer[stage]]
                                            local transaction = contracts and contracts[typeName]
                                            if present == 2 and transaction and (complete or not transaction.requiresHost) then
                                                local sourceAmount = city:GetProperty(transaction.legs.SOURCE) or 0
                                                local buyerAmount = buyer:GetProperty(transaction.legs.PARTNER) or 0
                                                local step = transaction.row.PopulationStep
                                                if sourceAmount > 0 and buyerAmount > 0 and (not step or buyer:GetPopulation() >= step) then
                                                    emit("POPULATION_EXCHANGE", id, nearID, stage,
                                                        transaction.row.TransactionId, sourceAmount, buyerAmount)
                                                end
                                            end
                                        end
                                    end
                                    emit("CUSTOMER", id, nearID, stage, hostType, complete, status)
                                end
                            end
                        end
                    end
                end
            end
        end
    end
end
print("CSC_ENDPOINT_END\t" .. Game.GetCurrentGameTurn() .. "\t" .. count)
