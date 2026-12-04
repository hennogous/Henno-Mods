-- Signed versions of the existing stock customer clues. City Lua activates
-- at most four records for one safe Service footprint in a review. Sharing
-- the original native arguments preserves the ordinary district scoring;
-- only private adjacency changes. The two-neighbor positive switch extends
-- the same vocabulary with one point for each complete pair of matches.
CREATE TEMP TABLE CSC_AI_LiteServiceSiteRules AS
WITH Signs(Prefix, Amount, TilesRequired) AS (VALUES ('P_', 1, 1), ('N_', -1, 1), ('P_', 1, 2))
SELECT m.ModifierId AS Source,
       'CSC_AI_SERVICE_SITE_' || SUBSTR(m.ModifierId, 22, INSTR(SUBSTR(m.ModifierId, 22), '__') + 1)
           || Signs.Prefix || SUBSTR(m.ModifierId, 23 + INSTR(SUBSTR(m.ModifierId, 22), '__'))
           || CASE WHEN Signs.TilesRequired = 2 THEN '_AT_2' ELSE '' END AS Rule,
       m.ModifierType AS ModifierType,
       Signs.Amount AS Amount,
       Signs.TilesRequired AS TilesRequired
FROM Modifiers m CROSS JOIN Signs
WHERE m.ModifierId GLOB 'CSC_AI_CUSTOMER_HINT_*' AND m.ModifierId NOT GLOB '*_PLUS_[23]'
    AND (Signs.TilesRequired = 1 OR m.ModifierType <> 'MODIFIER_CSC_VOC_RIVER');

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
FROM CSC_AI_LiteServiceSiteRules s JOIN ModifierArguments a ON a.ModifierId = s.Source
UNION ALL SELECT Rule, 'TilesRequired', TilesRequired FROM CSC_AI_LiteServiceSiteRules WHERE TilesRequired > 1;
DROP TABLE CSC_AI_LiteServiceSiteRules;
