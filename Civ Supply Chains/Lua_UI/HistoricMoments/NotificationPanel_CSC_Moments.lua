-- Extend the stock panel independently of CSC's optional Service alerts.
include("CSC_SplendidTypes");
local register = RegisterHandlers;

local function RegisterMoment(quarter)
    local handlers = MakeDefaultHandlers();
    handlers.AddSound = "ALERT_POSITIVE";
    handlers.Activate = function(entry, notificationID, activatedByUser)
        if entry and activatedByUser and entry.m_PlayerID == Game.GetLocalPlayer() then
            LuaEvents.CSC_ShowSplendidQuarter(quarter.Moment);
            entry.m_kHandlers.TryDismiss(entry);
        end
    end
    g_notificationHandlers[quarter.Notification] = handlers;
end

function RegisterHandlers()
    register();
    for _, quarter in ipairs(CSC_SplendidQuarters) do
        RegisterMoment(quarter);
    end
end
