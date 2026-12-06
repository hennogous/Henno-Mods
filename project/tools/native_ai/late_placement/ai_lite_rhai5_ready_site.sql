-- Clone the existing non-terrain descriptors for one exact +2 city cue.
-- Use separate IDs so changing a ready site can retire this preference
-- independently of the ordinary signed rules and their six-hex floor.
CREATE TEMP TABLE CSC_AILiteRHAIReadyDescriptors AS
WITH Amounts(Code, Amount) AS (VALUES ('__B_', 2), ('__L_', 8))
SELECT ModifierId AS SourceId, REPLACE(ModifierId, '__P_', Code) AS ModifierId, ModifierType, Amount
FROM Modifiers CROSS JOIN Amounts WHERE ModifierId GLOB 'CSC_AI_VOC_*__P_*'
    AND ModifierType <> 'MODIFIER_CSC_VOC_TERRAIN';

INSERT INTO Requirements (RequirementId, RequirementType)
SELECT ModifierId, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_AILiteRHAIReadyDescriptors;
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT ModifierId, 'PropertyName', ModifierId FROM CSC_AILiteRHAIReadyDescriptors
UNION ALL SELECT ModifierId, 'PropertyMinimum', '1' FROM CSC_AILiteRHAIReadyDescriptors;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT ModifierId, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AILiteRHAIReadyDescriptors;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT ModifierId, ModifierId FROM CSC_AILiteRHAIReadyDescriptors;
INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT ModifierId, ModifierType, ModifierId FROM CSC_AILiteRHAIReadyDescriptors;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT r.ModifierId, a.Name, CASE WHEN a.Name = 'Amount' THEN r.Amount ELSE a.Value END
FROM CSC_AILiteRHAIReadyDescriptors r JOIN ModifierArguments a ON a.ModifierId = r.SourceId;

DROP TABLE CSC_AILiteRHAIReadyDescriptors;
