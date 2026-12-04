-- Signed versions of the existing stock customer clues. City Lua activates
-- at most four records for one safe Service footprint in a review. Sharing
-- the original native arguments preserves the ordinary district scoring;
-- only private adjacency receives one point per matching neighbor.
CREATE TEMP TABLE CSC_AI_LiteServiceSiteRules AS
WITH Signs(Prefix, Amount) AS (VALUES ('P_', 1), ('N_', -1))
SELECT m.ModifierId AS Source,
       'CSC_AI_SERVICE_SITE_' || SUBSTR(m.ModifierId, 22, INSTR(SUBSTR(m.ModifierId, 22), '__') + 1)
           || Signs.Prefix || SUBSTR(m.ModifierId, 23 + INSTR(SUBSTR(m.ModifierId, 22), '__')) AS Rule,
       m.ModifierType AS ModifierType,
       Signs.Amount AS Amount
FROM Modifiers m CROSS JOIN Signs
WHERE m.ModifierId GLOB 'CSC_AI_CUSTOMER_HINT_*' AND m.ModifierId NOT GLOB '*_PLUS_[23]';

INSERT INTO Requirements (RequirementId, RequirementType)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_AI_LiteServiceSiteRules;
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_AI_LiteServiceSiteRules
UNION ALL SELECT Rule, 'PropertyMinimum', 1 FROM CSC_AI_LiteServiceSiteRules;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_LiteServiceSiteRules;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_AI_LiteServiceSiteRules;
INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT Rule, ModifierType, Rule FROM CSC_AI_LiteServiceSiteRules;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT s.Rule, a.Name, CASE WHEN a.Name = 'Amount' THEN s.Amount ELSE a.Value END
FROM CSC_AI_LiteServiceSiteRules s JOIN ModifierArguments a ON a.ModifierId = s.Source;
DROP TABLE CSC_AI_LiteServiceSiteRules;
