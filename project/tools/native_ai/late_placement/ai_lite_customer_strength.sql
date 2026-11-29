-- AI Lite can raise a customer clue to two or three private adjacency units.
-- Each amount has its own city property, so switching grades retires the old
-- effect. The private yield, eligible districts and clue vocabulary come from
-- the ordinary customer rules. Player-facing yields are unchanged.
CREATE TEMP TABLE CSC_AI_GradedCustomerClues AS
WITH Grades(Amount) AS (VALUES (2), (3))
SELECT M.ModifierId AS BaseRule, M.ModifierId || '_PLUS_' || G.Amount AS Rule,
       M.ModifierType, G.Amount
FROM Modifiers M CROSS JOIN Grades G
WHERE M.ModifierId GLOB 'CSC_AI_CUSTOMER_HINT_*';

INSERT INTO Requirements (RequirementId, RequirementType)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_AI_GradedCustomerClues;
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_AI_GradedCustomerClues
UNION ALL SELECT Rule, 'PropertyMinimum', 1 FROM CSC_AI_GradedCustomerClues;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_GradedCustomerClues;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_AI_GradedCustomerClues;
INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT Rule, ModifierType, Rule FROM CSC_AI_GradedCustomerClues;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT G.Rule, A.Name, CASE WHEN A.Name = 'Amount' THEN G.Amount ELSE A.Value END
FROM CSC_AI_GradedCustomerClues G JOIN ModifierArguments A ON A.ModifierId = G.BaseRule;
DROP TABLE CSC_AI_GradedCustomerClues;
