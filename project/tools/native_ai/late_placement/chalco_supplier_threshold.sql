-- Diagnostic-only stock modifier. In the matched Chalco survey six adjacent
-- Plains distinguished its Flax from both equally good +1 Gold Hub sites.
-- Contribute -2 private points once at that threshold. The weaker +0 Gold
-- site also has six Plains. Ordinary Gold and the district tax stay intact.
INSERT INTO Requirements (RequirementId, RequirementType)
VALUES ('CSC_AI_TRIAL_CHALCO_FLAX', 'REQUIREMENT_PLOT_PROPERTY_MATCHES');
INSERT INTO RequirementArguments (RequirementId, Name, Value) VALUES
    ('CSC_AI_TRIAL_CHALCO_FLAX', 'PropertyName', 'CSC_AI_TRIAL_CHALCO_FLAX'),
    ('CSC_AI_TRIAL_CHALCO_FLAX', 'PropertyMinimum', '1');
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
VALUES ('CSC_AI_TRIAL_CHALCO_FLAX', 'REQUIREMENTSET_TEST_ALL');
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
VALUES ('CSC_AI_TRIAL_CHALCO_FLAX', 'CSC_AI_TRIAL_CHALCO_FLAX');

INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
VALUES ('CSC_AI_TRIAL_CHALCO_FLAX', 'MODIFIER_CSC_VOC_TERRAIN', 'CSC_AI_TRIAL_CHALCO_FLAX');
INSERT INTO ModifierArguments (ModifierId, Name, Value) VALUES
    ('CSC_AI_TRIAL_CHALCO_FLAX', 'DistrictType', 'DISTRICT_COMMERCIAL_HUB'),
    ('CSC_AI_TRIAL_CHALCO_FLAX', 'YieldType', 'YIELD_CSC_AI_PLACEMENT'),
    ('CSC_AI_TRIAL_CHALCO_FLAX', 'TerrainType', 'TERRAIN_PLAINS'),
    ('CSC_AI_TRIAL_CHALCO_FLAX', 'Amount', '-2'),
    ('CSC_AI_TRIAL_CHALCO_FLAX', 'TilesRequired', '6'),
    ('CSC_AI_TRIAL_CHALCO_FLAX', 'Description', 'LOC_CSC_AI_PLACEMENT_NAME');
