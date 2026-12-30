-- Loaded by Firaxis' NotificationPanel_ include chain, independently of
-- CSC's optional Service alerts. The timeline owns all card presentation.
local register = RegisterHandlers;
local bakers = DB.MakeHash("NOTIFICATION_CSC_SPLENDID_BAKERS");

function RegisterHandlers()
    register();
    local handlers = MakeDefaultHandlers();
    handlers.AddSound = "ALERT_POSITIVE";
    handlers.Activate = function(entry, notificationID, activatedByUser)
        if entry and activatedByUser and entry.m_PlayerID == Game.GetLocalPlayer() then
            LuaEvents.CSC_ShowSplendidBakers();
            entry.m_kHandlers.TryDismiss(entry);
        end
    end
    g_notificationHandlers[bakers] = handlers;
end
