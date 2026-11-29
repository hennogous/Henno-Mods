-- Matched Xochicalco experiment. These two native records are dormant until
-- the city's trial script attaches them. Each should contribute -1 private
-- point at six neighboring Plains and zero at five. The two records test
-- whether Civ rounds each contribution independently in this stock build.
CREATE TEMP TABLE CSC_CampusThresholdParts (Rule TEXT PRIMARY KEY);
INSERT INTO CSC_CampusThresholdParts VALUES
    ('CSC_AI_TRIAL_CAMPUS_PLAINS_FIRST'), ('CSC_AI_TRIAL_CAMPUS_PLAINS_SECOND');

INSERT INTO Requirements (RequirementId, RequirementType)
VALUES ('CSC_AI_TRIAL_CAMPUS_ENABLED', 'REQUIREMENT_PLOT_PROPERTY_MATCHES');
INSERT INTO RequirementArguments (RequirementId, Name, Value) VALUES
    ('CSC_AI_TRIAL_CAMPUS_ENABLED', 'PropertyName', 'CSC_AI_TRIAL_CAMPUS_ENABLED'),
    ('CSC_AI_TRIAL_CAMPUS_ENABLED', 'PropertyMinimum', '1');
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
VALUES ('CSC_AI_TRIAL_CAMPUS_ENABLED', 'REQUIREMENTSET_TEST_ALL');
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
VALUES ('CSC_AI_TRIAL_CAMPUS_ENABLED', 'CSC_AI_TRIAL_CAMPUS_ENABLED');

INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT Rule, 'MODIFIER_CSC_VOC_TERRAIN', 'CSC_AI_TRIAL_CAMPUS_ENABLED' FROM CSC_CampusThresholdParts;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT Rule, 'DistrictType', 'DISTRICT_CAMPUS' FROM CSC_CampusThresholdParts
UNION ALL SELECT Rule, 'YieldType', 'YIELD_CSC_AI_PLACEMENT' FROM CSC_CampusThresholdParts
UNION ALL SELECT Rule, 'TerrainType', 'TERRAIN_PLAINS' FROM CSC_CampusThresholdParts
UNION ALL SELECT Rule, 'Amount', -1 FROM CSC_CampusThresholdParts
UNION ALL SELECT Rule, 'TilesRequired', 6 FROM CSC_CampusThresholdParts
UNION ALL SELECT Rule, 'Description', 'LOC_CSC_AI_PLACEMENT_NAME' FROM CSC_CampusThresholdParts;
DROP TABLE CSC_CampusThresholdParts;
