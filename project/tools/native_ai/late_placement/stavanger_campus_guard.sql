-- Diagnostic-only variant of the stock Campus feature guard. One raw
-- private unit distinguishes the working Rice from the equal Science site.
INSERT INTO Requirements (RequirementId, RequirementType)
VALUES ('CSC_AI_TRIAL_STAVANGER_RICE', 'REQUIREMENT_PLOT_PROPERTY_MATCHES');

INSERT INTO RequirementArguments (RequirementId, Name, Value)
VALUES ('CSC_AI_TRIAL_STAVANGER_RICE', 'PropertyName', 'CSC_AI_TRIAL_STAVANGER_RICE'),
       ('CSC_AI_TRIAL_STAVANGER_RICE', 'PropertyMinimum', '1');

INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
VALUES ('CSC_AI_TRIAL_STAVANGER_RICE', 'REQUIREMENTSET_TEST_ALL');

INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
VALUES ('CSC_AI_TRIAL_STAVANGER_RICE', 'CSC_AI_TRIAL_STAVANGER_RICE');

INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
VALUES ('CSC_AI_TRIAL_STAVANGER_RICE', 'MODIFIER_CSC_VOC_FEATURE', 'CSC_AI_TRIAL_STAVANGER_RICE');

INSERT INTO ModifierArguments (ModifierId, Name, Value)
VALUES ('CSC_AI_TRIAL_STAVANGER_RICE', 'DistrictType', 'DISTRICT_CAMPUS'),
       ('CSC_AI_TRIAL_STAVANGER_RICE', 'FeatureType', 'FEATURE_JUNGLE'),
       ('CSC_AI_TRIAL_STAVANGER_RICE', 'TilesRequired', 2),
       ('CSC_AI_TRIAL_STAVANGER_RICE', 'YieldType', 'YIELD_CSC_AI_PLACEMENT'),
       ('CSC_AI_TRIAL_STAVANGER_RICE', 'Amount', -1),
       ('CSC_AI_TRIAL_STAVANGER_RICE', 'Description', 'LOC_CSC_AI_PLACEMENT_NAME');
