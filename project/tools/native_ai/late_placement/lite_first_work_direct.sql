-- Controller-only sensitivity test on an existing Workshop foundation.
-- RH_DPL.Adj sums raw adjacency, while Civ weights private yields. Both
-- test arms have the same catalogue. Only the treatment sets the plot flag.
-- One point at weight 1024 probes a large change in Civ's district request
-- with a small raw signal. Valencia's earlier +12 on the weight-one yield
-- moved a submitted bid by 186. This is deliberately a diagnostic scale.
INSERT INTO Types (Type, Kind)
VALUES ('YIELD_CSC_TEST_WORKSITE', 'KIND_YIELD');
INSERT INTO Yields (YieldType, Name, IconString, OccupiedCityChange, DefaultValue)
SELECT 'YIELD_CSC_TEST_WORKSITE', Name, IconString, OccupiedCityChange, 1024
FROM Yields WHERE YieldType = 'YIELD_CSC_AI_PLACEMENT';
INSERT INTO AiFavoredItems (ListType, Item, Favored, Value)
SELECT ListType, 'YIELD_CSC_TEST_WORKSITE', Favored, Value
FROM AiFavoredItems WHERE ListType = 'DefaultYieldBias' AND Item = 'YIELD_CSC_AI_PLACEMENT';

-- A single rule for the current number of adjacent districts aims to pay
-- exactly one point. Lua checks the preview because hidden plots and the
-- timing of new foundations can change what Civ counts on a particular turn.
CREATE TEMP TABLE CSC_TestWorksites AS
WITH Contacts(N) AS (VALUES (1),(2),(3),(4),(5),(6))
SELECT DISTINCT 'CSC_TEST_WORKSITE_' || DistrictType || '_' || N AS Rule, DistrictType, N
FROM CSC_AI_LightInvestments CROSS JOIN Contacts
WHERE Stage = 2 AND Role = 'producer' AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 1);
INSERT INTO Requirements (RequirementId, RequirementType)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_TestWorksites;
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_TestWorksites UNION ALL
SELECT Rule, 'PropertyMinimum', 1 FROM CSC_TestWorksites;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_TestWorksites;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_TestWorksites;
INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT Rule, 'MODIFIER_CSC_VOC_DISTRICT', Rule FROM CSC_TestWorksites;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT Rule, 'DistrictType', DistrictType FROM CSC_TestWorksites UNION ALL
SELECT Rule, 'YieldType', 'YIELD_CSC_TEST_WORKSITE' FROM CSC_TestWorksites UNION ALL
SELECT Rule, 'Description', 'LOC_CSC_AI_PLACEMENT_NAME' FROM CSC_TestWorksites UNION ALL
SELECT Rule, 'Amount', 1 FROM CSC_TestWorksites UNION ALL
SELECT Rule, 'TilesRequired', N FROM CSC_TestWorksites;
DROP TABLE CSC_TestWorksites;
