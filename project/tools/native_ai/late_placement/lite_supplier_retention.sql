-- Controller-only trial. Improvement value enters both Builder selection
-- and the cost of clearing an intact improvement for a district or Wonder.
-- Delay the extra two private units until the relevant Stage 2 civic.
-- Workshop reads positive edges without consulting their civic. Do not
-- let even an inactive row reach its district planner.
CREATE TEMP TABLE CSC_TestRetention AS
WITH Unlocks AS (
    SELECT a.NotificationQuarter AS QuarterKey, MIN(arg.Value) AS Civic
    FROM CSC_AbilityAttachModifiers a
    JOIN Modifiers m ON m.ModifierId = a.ModifierId
    JOIN RequirementSetRequirements r ON r.RequirementSetId = m.OwnerRequirementSetId
    JOIN RequirementArguments arg ON arg.RequirementId = r.RequirementId AND arg.Name = 'CivicType'
    JOIN Civics c ON c.CivicType = arg.Value
    WHERE a.AbilityIconTarget GLOB 'BUILDING_CSC_*_STAGE_2_SERVICE*'
    GROUP BY a.NotificationQuarter
    HAVING COUNT(DISTINCT arg.Value) = 1
)
SELECT DISTINCT 'CSC_TEST_RETAIN_' || u.QuarterKey || '__' || i.ImprovementType AS Rule,
       i.ImprovementType, j.AdjacentDistrict, u.Civic
FROM Unlocks u
JOIN Adjacency_YieldChanges j ON j.AdjacentDistrict = 'DISTRICT_CSC_' || u.QuarterKey || '_QUARTER'
JOIN Improvement_Adjacencies i ON i.YieldChangeId = j.ID
JOIN CSC_AI_LightSupply s ON s.QuarterKey = u.QuarterKey AND s.ImprovementType = i.ImprovementType
WHERE j.ID GLOB 'CSC_AI_SUPPLY_JOB_*' AND s.MaterialClass = 'CLASS_CSC_' || u.QuarterKey || '_BASE'
    AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 0);

INSERT INTO Adjacency_YieldChanges
        (   ID,   Description,   YieldType,   YieldChange,   TilesRequired,   AdjacentDistrict,   PrereqCivic   )
SELECT Rule, 'LOC_CSC_AI_PLACEMENT_NAME', 'YIELD_CSC_AI_PLACEMENT', 2, 1, AdjacentDistrict, Civic
FROM CSC_TestRetention ORDER BY Rule;

INSERT INTO Improvement_Adjacencies
        (   ImprovementType,   YieldChangeId   )
SELECT ImprovementType, Rule FROM CSC_TestRetention ORDER BY Rule;

DROP TABLE CSC_TestRetention;
