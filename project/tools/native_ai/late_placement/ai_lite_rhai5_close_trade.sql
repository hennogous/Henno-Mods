-- Matched replay only. Test a larger local valuation when exactly one
-- trading building is missing. Use new modifier IDs so a saved +12 on
-- an existing attachment cannot masquerade as the new amount.
CREATE TEMP TABLE CSC_RH_ClosingRules AS
SELECT DISTINCT 'CSC_AI_CLOSE_' || i.BuildingType AS Rule,
                'CSC_AI_READY_' || i.BuildingType AS Existing, i.BuildingType
FROM CSC_AI_LightInvestments i
JOIN Modifiers m ON m.ModifierId = 'CSC_AI_READY_' || i.BuildingType
WHERE (i.Role = 'producer' AND i.Stage IN (2, 3)) OR (i.Role = 'customer' AND i.Stage = 2);

-- The ordinary property uses 0 for off and 1 for a forecast. At 2 both
-- rules apply. The original missing-building and AI gates end the bonus
-- on completion or human takeover even between scheduled city reviews.
INSERT INTO Requirements(RequirementId, RequirementType)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_RH_ClosingRules;
INSERT INTO RequirementArguments(RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Existing FROM CSC_RH_ClosingRules
UNION ALL SELECT Rule, 'PropertyMinimum', '2' FROM CSC_RH_ClosingRules;
INSERT INTO RequirementSets(RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_RH_ClosingRules;
INSERT INTO RequirementSetRequirements(RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_RH_ClosingRules
UNION ALL SELECT Rule, Existing || '_MISSING' FROM CSC_RH_ClosingRules
UNION ALL SELECT Rule, 'CSC_AI_READY_COMPUTER' FROM CSC_RH_ClosingRules;
INSERT INTO Modifiers(ModifierId, ModifierType, OwnerRequirementSetId)
SELECT Rule, 'MODIFIER_BUILDING_YIELD_CHANGE', Rule FROM CSC_RH_ClosingRules;
INSERT INTO ModifierArguments(ModifierId, Name, Value)
SELECT Rule, 'BuildingType', BuildingType FROM CSC_RH_ClosingRules
UNION ALL SELECT Rule, 'YieldType', 'YIELD_CSC_AI_PLACEMENT' FROM CSC_RH_ClosingRules
UNION ALL SELECT Rule, 'Amount', '96' FROM CSC_RH_ClosingRules;
DROP TABLE CSC_RH_ClosingRules;
