-- A city may attach one signed feature clue to redirect a mapped customer
-- from a completed Quarter's last working Base. The feature threshold and
-- Amount -1 contribute one unit of private adjacency at the required count.
-- The Lua review confirms an owned alternative with equal or better real
-- yields and rejects clues that would also penalise that alternative.
CREATE TEMP TABLE CSC_AI_LiteWorkingBaseGuards AS
WITH Hosts(District) AS (
    SELECT DISTINCT DistrictType FROM District_Adjacencies
    WHERE YieldChangeId GLOB 'CSC_AI_CUSTOMER_*'
), Counts(TilesRequired) AS (VALUES (2), (3), (4), (5), (6))
SELECT 'CSC_AI_GUARD_' || District || '__' || FeatureType || '_AT_' || TilesRequired AS Rule,
       District, FeatureType, TilesRequired
FROM Hosts CROSS JOIN Features CROSS JOIN Counts;

INSERT INTO Requirements (RequirementId, RequirementType)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_AI_LiteWorkingBaseGuards;
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_AI_LiteWorkingBaseGuards
UNION ALL SELECT Rule, 'PropertyMinimum', 1 FROM CSC_AI_LiteWorkingBaseGuards;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_LiteWorkingBaseGuards;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_AI_LiteWorkingBaseGuards;
INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT Rule, 'MODIFIER_CSC_VOC_FEATURE', Rule FROM CSC_AI_LiteWorkingBaseGuards;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT Rule, 'DistrictType', District FROM CSC_AI_LiteWorkingBaseGuards
UNION ALL SELECT Rule, 'FeatureType', FeatureType FROM CSC_AI_LiteWorkingBaseGuards
UNION ALL SELECT Rule, 'TilesRequired', TilesRequired FROM CSC_AI_LiteWorkingBaseGuards
UNION ALL SELECT Rule, 'YieldType', 'YIELD_CSC_AI_PLACEMENT' FROM CSC_AI_LiteWorkingBaseGuards
UNION ALL SELECT Rule, 'Amount', -1 FROM CSC_AI_LiteWorkingBaseGuards
UNION ALL SELECT Rule, 'Description', 'LOC_CSC_AI_PLACEMENT_NAME' FROM CSC_AI_LiteWorkingBaseGuards;
DROP TABLE CSC_AI_LiteWorkingBaseGuards;
