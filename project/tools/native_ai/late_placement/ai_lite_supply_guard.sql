-- AI Lite protects the last visible local input with a finite private site
-- deduction. The gameplay review activates a row only for a producible
-- district, a threatened site and at least one legal alternative. Wonders
-- use a building-site evaluator and are outside this district experiment.
CREATE TEMP TABLE CSC_AI_LiteGuardRules AS
WITH Clues(Kind, Clue, Argument) AS (
    SELECT 'TERRAIN', TerrainType, 'TerrainType' FROM Terrains UNION ALL
    SELECT 'FEATURE', FeatureType, 'FeatureType' FROM Features UNION ALL
    SELECT 'IMPROVEMENT', ImprovementType, 'ImprovementType' FROM Improvements UNION ALL
    SELECT 'DISTRICT', 'ANY_DISTRICT', NULL UNION ALL SELECT 'RIVER', 'RIVER', NULL
)
SELECT 'CSC_AI_GUARD_' || DistrictType || '__' || Clue AS Rule, DistrictType, Kind, Clue, Argument
FROM Districts CROSS JOIN Clues WHERE RequiresPlacement = 1
AND DistrictType NOT IN ('DISTRICT_CITY_CENTER', 'DISTRICT_WONDER');
INSERT INTO Requirements (RequirementId, RequirementType)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_AI_LiteGuardRules;
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_AI_LiteGuardRules
UNION ALL SELECT Rule, 'PropertyMinimum', 1 FROM CSC_AI_LiteGuardRules;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_LiteGuardRules;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_AI_LiteGuardRules;
INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT Rule, 'MODIFIER_CSC_VOC_' || Kind, Rule FROM CSC_AI_LiteGuardRules;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT Rule, 'DistrictType', DistrictType FROM CSC_AI_LiteGuardRules
UNION ALL SELECT Rule, 'YieldType', 'YIELD_CSC_AI_PLACEMENT' FROM CSC_AI_LiteGuardRules
UNION ALL SELECT Rule, 'Amount', -6 FROM CSC_AI_LiteGuardRules
UNION ALL SELECT Rule, 'Description', 'LOC_CSC_AI_PLACEMENT_NAME' FROM CSC_AI_LiteGuardRules
UNION ALL SELECT Rule, Argument, Clue FROM CSC_AI_LiteGuardRules WHERE Argument IS NOT NULL;
DROP TABLE CSC_AI_LiteGuardRules;
