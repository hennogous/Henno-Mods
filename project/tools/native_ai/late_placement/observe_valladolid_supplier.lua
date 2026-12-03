-- Read-only fixture for Valladolid's Flax repair and competing Builder jobs.
-- PlotInfo observes the turn boundary. UnitOperations and the behavior tree
-- log record orders inside the turn, where the controller may change hands.
local playerId, quarterIndex = 4, 2322
local suppliers = {2323, 2397} -- Flax Farm and Cattle on the pinned opening
local builder = GameInfo.Units['UNIT_BUILDER'].Index
local lastTurn

local function operationField(unit, method, ...)
    local reader = unit[method]
    if type(reader) ~= 'function' then return '-' end
    local ok, value = pcall(reader, unit, ...)
    if ok and type(value) == 'number' then return value end
    return '-'
end

function CSC_OBSERVE_VALLADOLID_SUPPLIER()
    local turn = Game.GetCurrentGameTurn()
    if turn < 117 or turn > 165 or turn == lastTurn then return end
    lastTurn = turn
    local player = Players[playerId]
    local quarter = Map.GetPlotByIndex(quarterIndex)
    local city = Cities.GetPlotPurchaseCity(quarter)
    local districtType = quarter:GetDistrictType()
    local pillaged = city and districtType >= 0 and city:GetDistricts():IsPillaged(districtType) or false
    print('CSC_VALLADOLID_SUPPLIER_CITY', turn, quarter:GetOwner(), city and city:GetID() or -1,
        districtType, pillaged)
    for _, index in ipairs(suppliers) do
        local plot = Map.GetPlotByIndex(index)
        local occupants = {}
        for _, unit in ipairs(Units.GetUnitsInPlot(plot) or {}) do
            occupants[#occupants + 1] = unit:GetOwner() .. '/' .. unit:GetID() .. '/' .. unit:GetType()
        end
        table.sort(occupants)
        print('CSC_VALLADOLID_SUPPLIER_TILE', turn, index, plot:GetOwner(), plot:GetResourceType(),
            plot:GetImprovementType(), plot:IsImprovementPillaged(), table.concat(occupants, ','))
    end
    if not player then return end
    for _, unit in player:GetUnits():Members() do
        if unit:GetType() == builder then
            print('CSC_VALLADOLID_SUPPLIER_BUILDER', turn, unit:GetID(), unit:GetX(), unit:GetY(),
                unit:GetBuildCharges(), unit:GetMovesRemaining(), operationField(unit, 'GetOperationType'),
                operationField(unit, 'GetOperationParameter', UnitOperationTypes.PARAM_X),
                operationField(unit, 'GetOperationParameter', UnitOperationTypes.PARAM_Y))
        end
    end
end

Events.TurnBegin.Add(CSC_OBSERVE_VALLADOLID_SUPPLIER)
print('CSC_VALLADOLID_SUPPLIER_READY')
