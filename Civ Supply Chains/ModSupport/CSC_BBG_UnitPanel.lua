-- BBG 7.5.1 replaces TradeUnitView after loading the expansion panel.
-- Keep the same expansion chain (which includes CSC's UnitPanel.lua) and
-- fold Messenger into CSC's selected Trader display before it renders.
include("UnitPanel_Expansion2");

function CSC_UnitPanel_AddMessengerYields(destination, yields)
    -- BBG pays the origin city separately from the native route. Only
    -- the local player's established Amani in a city-state qualifies.
    local owner = destination:GetOwner();
    local player = Players[owner];
    if not player or not player:IsMinor() then return; end

    for _, governor in ipairs(destination:GetAllAssignedGovernors()) do
        if governor:GetOwner() == Game.GetLocalPlayer()
            and governor:GetName() == "LOC_GOVERNOR_THE_AMBASSADOR_NAME"
            and governor:IsEstablished() then
            for _, key in ipairs({"YIELD_FOOD", "YIELD_PRODUCTION"}) do
                local index = GameInfo.Yields[key].Index;
                yields[index] = (yields[index] or 0) + 2;
            end
            return;
        end
    end
end
