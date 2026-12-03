-- Native customer guard trial. Keep the existing named gameplay partner
-- rows as the catalogue. A city may attach one signed terrain clue per
-- mapped customer district after its ordinary single-count guard fails.
-- Amount -1 is divided by the matching-tile threshold in the native reader.
-- Lua checks the full legal footprint set before activating any rule.
CREATE TEMP TABLE CSC_AI_LiteCustomerGuardThresholds AS
WITH Hosts(District) AS (
    SELECT DISTINCT DistrictType FROM District_Adjacencies
    WHERE YieldChangeId GLOB 'CSC_AI_CUSTOMER_*'
), Counts(TilesRequired) AS (VALUES (2), (3), (4), (5), (6))
SELECT 'CSC_AI_GUARD_' || District || '__' || TerrainType || '_AT_' || TilesRequired AS Rule,
       District, TerrainType, TilesRequired
FROM Hosts CROSS JOIN Terrains CROSS JOIN Counts;

INSERT INTO Requirements (RequirementId, RequirementType)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_AI_LiteCustomerGuardThresholds;
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_AI_LiteCustomerGuardThresholds
UNION ALL SELECT Rule, 'PropertyMinimum', 1 FROM CSC_AI_LiteCustomerGuardThresholds;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_LiteCustomerGuardThresholds;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_AI_LiteCustomerGuardThresholds;
INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT Rule, 'MODIFIER_CSC_VOC_TERRAIN', Rule FROM CSC_AI_LiteCustomerGuardThresholds;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT Rule, 'DistrictType', District FROM CSC_AI_LiteCustomerGuardThresholds
UNION ALL SELECT Rule, 'TerrainType', TerrainType FROM CSC_AI_LiteCustomerGuardThresholds
UNION ALL SELECT Rule, 'TilesRequired', TilesRequired FROM CSC_AI_LiteCustomerGuardThresholds
UNION ALL SELECT Rule, 'YieldType', 'YIELD_CSC_AI_PLACEMENT' FROM CSC_AI_LiteCustomerGuardThresholds
UNION ALL SELECT Rule, 'Amount', -1 FROM CSC_AI_LiteCustomerGuardThresholds
UNION ALL SELECT Rule, 'Description', 'LOC_CSC_AI_PLACEMENT_NAME' FROM CSC_AI_LiteCustomerGuardThresholds;
DROP TABLE CSC_AI_LiteCustomerGuardThresholds;
