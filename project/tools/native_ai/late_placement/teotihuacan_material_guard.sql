-- Diagnostic-only Industrial Zone rules for the matched Teotihuacan replay.
-- Each descriptor contributes one negative private unit only at its threshold.
-- Reuse the qualified six-weight yield to scale after native count rounding.
-- The paired Lua survey verifies the two footprints before enabling the rules.
CREATE TEMP TABLE CSC_AI_TeotihuacanMaterialGuard AS
SELECT 'CSC_AI_TRIAL_IZ_RICE' AS Rule, 'MODIFIER_CSC_VOC_FEATURE' AS ModifierType,
       'FeatureType' AS ClueType, 'FEATURE_FLOODPLAINS_GRASSLAND' AS Clue, 3 AS TilesRequired
UNION ALL
SELECT 'CSC_AI_TRIAL_IZ_FLAX', 'MODIFIER_CSC_VOC_TERRAIN', 'TerrainType', 'TERRAIN_PLAINS_MOUNTAIN', 2;

INSERT INTO Requirements (RequirementId, RequirementType)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_AI_TeotihuacanMaterialGuard;

INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_AI_TeotihuacanMaterialGuard
UNION ALL SELECT Rule, 'PropertyMinimum', 1 FROM CSC_AI_TeotihuacanMaterialGuard;

INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_TeotihuacanMaterialGuard;

INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_AI_TeotihuacanMaterialGuard;

INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT Rule, ModifierType, Rule FROM CSC_AI_TeotihuacanMaterialGuard;

INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT Rule, ClueType, Clue FROM CSC_AI_TeotihuacanMaterialGuard
UNION ALL SELECT Rule, 'DistrictType', 'DISTRICT_INDUSTRIAL_ZONE' FROM CSC_AI_TeotihuacanMaterialGuard
UNION ALL SELECT Rule, 'TilesRequired', TilesRequired FROM CSC_AI_TeotihuacanMaterialGuard
UNION ALL SELECT Rule, 'YieldType', 'YIELD_CSC_AI_CUSTOMER_SITE' FROM CSC_AI_TeotihuacanMaterialGuard
UNION ALL SELECT Rule, 'Amount', -1 FROM CSC_AI_TeotihuacanMaterialGuard
UNION ALL SELECT Rule, 'Description', 'LOC_CSC_AI_PLACEMENT_NAME' FROM CSC_AI_TeotihuacanMaterialGuard;

DROP TABLE CSC_AI_TeotihuacanMaterialGuard;
