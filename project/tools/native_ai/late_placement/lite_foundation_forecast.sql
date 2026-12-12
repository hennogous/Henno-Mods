-- Short Workshop replay only, identical in both arms. One extra private
-- forecast slot keeps the normal producer and customer offers independent.
-- +960 is a sensitivity test. In Valencia a future Mill's +48 moved the
-- submitted Quarter contract by about 255 points. Only the replay can
-- establish the response earlier in the game and in other cities.
CREATE TEMP TABLE CSC_TestFoundation AS
SELECT DISTINCT BuildingType, 'CSC_TEST_FOUNDATION_' || BuildingType AS Rule
FROM CSC_AI_LightInvestments
WHERE Stage = 2 AND Role = 'producer' AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 1);

INSERT INTO Requirements (RequirementId, RequirementType)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_TestFoundation;
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_TestFoundation
UNION ALL SELECT Rule, 'PropertyMinimum', '1' FROM CSC_TestFoundation;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_TestFoundation;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_TestFoundation
UNION ALL SELECT Rule, 'CSC_AI_READY_' || BuildingType || '_MISSING' FROM CSC_TestFoundation
UNION ALL SELECT Rule, 'CSC_AI_READY_COMPUTER' FROM CSC_TestFoundation;
INSERT INTO Modifiers (ModifierId, ModifierType, OwnerRequirementSetId)
SELECT Rule, 'MODIFIER_BUILDING_YIELD_CHANGE', Rule FROM CSC_TestFoundation;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT Rule, 'BuildingType', BuildingType FROM CSC_TestFoundation
UNION ALL SELECT Rule, 'YieldType', 'YIELD_CSC_AI_PLACEMENT' FROM CSC_TestFoundation
UNION ALL SELECT Rule, 'Amount', '960' FROM CSC_TestFoundation;
DROP TABLE CSC_TestFoundation;
