-- Shared by gameplay, the timeline and the notification panel. The IDs
-- exist only in the timeline. Firaxis uses -1 for no selection and assigns
-- nonnegative IDs to GameCore entries. Keep Splendid first on shared turns.
CSC_QuarterMoments = {};
CSC_SplendidQuarters = {};
CSC_ThrivingQuarters = {};
local quarters = {"BAKERS", "TAILORS", "APOTHECARIES"};

local function Register(series, quarter)
    local suffix = "CSC_" .. series;
    if quarter then suffix = suffix .. "_" .. quarter; end
    local card = {
        DistrictType = quarter and "DISTRICT_CSC_" .. quarter .. "_QUARTER",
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
-- A first activation may also complete the trio. Put the shared milestone
-- before Thriving on that turn. Only Moment types persist in saved games.
CSC_FirstService = Register("FIRST_SERVICE");
for _, quarter in ipairs(quarters) do
    CSC_ThrivingQuarters[quarter] = Register("THRIVING", quarter);
end
