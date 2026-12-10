-- Diagnostic only. Test the stock Buildings preference at the leader
-- trait, separately from the city-local first-building forecast. The
-- native selector reads the sign of Favored. Value is not a percentage.
-- This reaches all cities, so check construction in unsupplied cities too.
INSERT INTO AiListTypes
        (   ListType   )
VALUES  (   'CSC_AI_RH_FIRST_PRODUCERS'   );

INSERT INTO AiLists
        (   ListType,   LeaderType,   System   )
VALUES  (   'CSC_AI_RH_FIRST_PRODUCERS',   'TRAIT_LEADER_MAJOR_CIV',   'Buildings'   );

INSERT INTO AiFavoredItems
        (   ListType,   Item,   Favored,   Value   )
SELECT DISTINCT 'CSC_AI_RH_FIRST_PRODUCERS', BuildingType, 1, 0
FROM CSC_AI_LightInvestments
WHERE Role = 'producer' AND Stage = 2;
