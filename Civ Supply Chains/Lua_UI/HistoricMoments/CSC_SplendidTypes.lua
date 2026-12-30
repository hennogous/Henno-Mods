-- Shared by the gameplay listener, the Historic Moments screen and the
-- notification panel. Append new Quarters to keep same-turn ordering stable.
-- The negative IDs are local to the screen. Firaxis reserves -1 for no
-- selection and assigns nonnegative IDs to GameCore history entries.
CSC_SplendidQuarters = {};
for index, quarter in ipairs({"BAKERS", "TAILORS", "APOTHECARIES"}) do
    local suffix = "CSC_SPLENDID_" .. quarter;
    CSC_SplendidQuarters[index] = {
        DistrictType = "DISTRICT_CSC_" .. quarter .. "_QUARTER",
        Evaluated = "CSC_" .. quarter .. "_STARTING_ADJACENCY",
        Moment = "MOMENT_" .. suffix,
        Notification = DB.MakeHash("NOTIFICATION_" .. suffix),
        Summary = "LOC_NOTIFICATION_" .. suffix .. "_SUMMARY",
        CardID = -1 - index,
    };
end
