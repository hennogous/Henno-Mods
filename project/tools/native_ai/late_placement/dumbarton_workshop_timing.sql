-- Diagnostic-only copy of the ordinary city-local Textile Workshop rule.
-- Deliver the same +4 while the authored buyer is about to finish. The
-- inverse ordinary gate hands the same yield over without double counting.
INSERT INTO Requirements (RequirementId, RequirementType, Inverse)
VALUES ('CSC_AI_TRIAL_EARLY_WORKSHOP', 'REQUIREMENT_PLOT_PROPERTY_MATCHES', 0),
       ('CSC_AI_TRIAL_EARLY_WORKSHOP_ORDINARY_OFF', 'REQUIREMENT_PLOT_PROPERTY_MATCHES', 1);

INSERT INTO RequirementArguments (RequirementId, Name, Value)
VALUES ('CSC_AI_TRIAL_EARLY_WORKSHOP', 'PropertyName', 'CSC_AI_TRIAL_EARLY_WORKSHOP'),
       ('CSC_AI_TRIAL_EARLY_WORKSHOP', 'PropertyMinimum', '1'),
       ('CSC_AI_TRIAL_EARLY_WORKSHOP_ORDINARY_OFF', 'PropertyName', 'CSC_AI_READY_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP'),
       ('CSC_AI_TRIAL_EARLY_WORKSHOP_ORDINARY_OFF', 'PropertyMinimum', '1');

INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
VALUES ('CSC_AI_TRIAL_EARLY_WORKSHOP', 'REQUIREMENTSET_TEST_ALL');

INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT 'CSC_AI_TRIAL_EARLY_WORKSHOP', RequirementId
FROM RequirementSetRequirements
WHERE RequirementSetId = 'CSC_AI_READY_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP'
    AND RequirementId <> 'CSC_AI_READY_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP'
UNION ALL SELECT 'CSC_AI_TRIAL_EARLY_WORKSHOP', 'CSC_AI_TRIAL_EARLY_WORKSHOP'
UNION ALL SELECT 'CSC_AI_TRIAL_EARLY_WORKSHOP', 'CSC_AI_TRIAL_EARLY_WORKSHOP_ORDINARY_OFF';

INSERT INTO Modifiers (ModifierId, ModifierType, OwnerRequirementSetId)
SELECT 'CSC_AI_TRIAL_EARLY_WORKSHOP', ModifierType, 'CSC_AI_TRIAL_EARLY_WORKSHOP'
FROM Modifiers WHERE ModifierId = 'CSC_AI_READY_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP';

INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT 'CSC_AI_TRIAL_EARLY_WORKSHOP', Name, Value
FROM ModifierArguments WHERE ModifierId = 'CSC_AI_READY_BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP';
