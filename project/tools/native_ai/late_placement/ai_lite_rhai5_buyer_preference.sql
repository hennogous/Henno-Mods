-- Diagnostic for the Workshop's major-leader Buildings list. Existing
-- local forecasts stay at +12 for the missing customer. Test the native
-- preference sign when a city compares that building against other bids.
-- This is empire-wide, so the replay also counts orders outside linked
-- cities. Keep any explicit RHAI5 major preference, including a veto.
INSERT INTO AiListTypes
        (   ListType   )
VALUES  (   'CSC_AI_RH_FIRST_BUYERS'   );

INSERT INTO AiLists
        (   ListType,   LeaderType,   System   )
VALUES  (   'CSC_AI_RH_FIRST_BUYERS',   'TRAIT_LEADER_MAJOR_CIV',   'Buildings'   );

INSERT INTO AiFavoredItems
        (   ListType,   Item,   Favored,   Value   )
SELECT DISTINCT 'CSC_AI_RH_FIRST_BUYERS', b.BuildingType, 1, 0
FROM CSC_AI_LightInvestments b
WHERE b.Role = 'customer' AND b.Stage = 2
AND NOT EXISTS (
    SELECT 1 FROM AiLists l JOIN AiFavoredItems f USING (ListType)
    WHERE l.System = 'Buildings' AND l.LeaderType = 'TRAIT_LEADER_MAJOR_CIV'
    AND f.Item = b.BuildingType
);
