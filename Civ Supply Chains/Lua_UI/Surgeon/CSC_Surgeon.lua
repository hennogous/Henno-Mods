-- The active Surgeon effect contributes 10 HP per supplied Apothecary to
-- the Encampment city's property. The persistent Service building alone
-- grants no healing. Read membership at the start of the owner's turn so
-- moving a unit between cities cannot earn a second treatment.
local function HealPatients(playerID)
    local player = Players[playerID]
    if not player then return end

    local turn = Game.GetCurrentGameTurn()
    if player:GetProperty("CSC_SURGEON_LAST_TURN") == turn then return end
    local patients = {}
    for _, unit in player:GetUnits():Members() do
        if unit:GetDamage() > 0 then
            local plot = Map.GetPlot(unit:GetX(), unit:GetY())
            if plot and plot:GetOwner() == playerID then
                local city = Cities.GetPlotPurchaseCity(plot)
                if city and city:GetOwner() == playerID then
                    local amount = city:GetProperty("CSC_APOTHECARIES_SURGEON_HEALING") or 0
                    if amount > 0 then
                        table.insert(patients, {unit = unit, amount = amount})
                    end
                end
            end
        end
    end

    -- Damage changes trigger observers. Apply them in stable unit order and
    -- persist the turn before the first change to guard re-entry and reload.
    if #patients == 0 then return end
    table.sort(patients, function(a, b) return a.unit:GetID() < b.unit:GetID() end)
    player:SetProperty("CSC_SURGEON_LAST_TURN", turn)
    for _, patient in ipairs(patients) do
        patient.unit:ChangeDamage(-math.min(patient.amount, patient.unit:GetDamage()))
    end
end

GameEvents.PlayerTurnStarted.Add(HealPatients)
