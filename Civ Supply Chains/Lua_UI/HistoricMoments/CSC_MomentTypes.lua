-- Shared by gameplay, the timeline and the notification panel. The IDs
-- exist only in the timeline. Firaxis uses -1 for no selection and assigns
-- nonnegative IDs to GameCore entries. Keep Splendid first on shared turns.
CSC_QuarterMoments = {};
CSC_SplendidQuarters = {};
CSC_ThrivingQuarters = {};
local quarters = {"BAKERS", "TAILORS", "APOTHECARIES"};

local function Register(series, quarter)
    local suffix = "CSC_" .. series .. "_" .. quarter;
    local card = {
        DistrictType = "DISTRICT_CSC_" .. quarter .. "_QUARTER",
        Moment = "MOMENT_" .. suffix,
        Notification = DB.MakeHash("NOTIFICATION_" .. suffix),
        Summary = "LOC_NOTIFICATION_" .. suffix .. "_SUMMARY",
        CardID = -2 - #CSC_QuarterMoments,
    };
    table.insert(CSC_QuarterMoments, card);
    return card;
end

for index, quarter in ipairs(quarters) do
    local card = Register("SPLENDID", quarter);
    card.Evaluated = "CSC_" .. quarter .. "_STARTING_ADJACENCY";
    CSC_SplendidQuarters[index] = card;
end
for _, quarter in ipairs(quarters) do
    CSC_ThrivingQuarters[quarter] = Register("THRIVING", quarter);
end
