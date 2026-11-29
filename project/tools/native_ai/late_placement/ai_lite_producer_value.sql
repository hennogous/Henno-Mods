-- AI Lite trial. A completed Quarter can tell Civ's building evaluator that a
-- functioning customer and supplier are waiting for one particular building.
-- The original trial attaches the definition to the Quarter district; the
-- city trial attaches it from Lua only to an eligible city. Its plot switch
-- is on the Quarter or city center respectively. An independent native
-- requirement withdraws the adjustment when the city owns the building.
-- The city-attachment trial seeds this temporary table before loading the
-- rules. Empty keeps the original district-attached producer comparison.
CREATE TEMP TABLE IF NOT EXISTS CSC_AI_LiteCityBuildingTrial(Enabled INTEGER PRIMARY KEY);
CREATE TEMP TABLE CSC_AI_LiteProducerRules AS
SELECT DISTINCT BuildingType, DistrictType, 'CSC_AI_READY_' || BuildingType AS Rule
FROM CSC_AI_LightInvestments WHERE Role = 'producer' AND Stage IN (2, 3)
UNION
SELECT DISTINCT BuildingType, 'DISTRICT_CITY_CENTER', 'CSC_AI_READY_' || BuildingType
FROM CSC_AI_LightInvestments WHERE Role = 'customer' AND Stage = 2
AND EXISTS (SELECT 1 FROM CSC_AI_LiteCityBuildingTrial);

INSERT INTO Requirements(RequirementId, RequirementType, Inverse)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES', 0 FROM CSC_AI_LiteProducerRules
UNION ALL SELECT Rule || '_MISSING', 'REQUIREMENT_CITY_HAS_BUILDING', 1 FROM CSC_AI_LiteProducerRules
UNION ALL SELECT 'CSC_AI_READY_COMPUTER', 'REQUIREMENT_PLAYER_IS_HUMAN', 1;
INSERT INTO RequirementArguments(RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_AI_LiteProducerRules
UNION ALL SELECT Rule, 'PropertyMinimum', '1' FROM CSC_AI_LiteProducerRules
UNION ALL SELECT Rule || '_MISSING', 'BuildingType', BuildingType FROM CSC_AI_LiteProducerRules;
INSERT INTO RequirementSets(RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_LiteProducerRules;
INSERT INTO RequirementSetRequirements(RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_AI_LiteProducerRules
UNION ALL SELECT Rule, Rule || '_MISSING' FROM CSC_AI_LiteProducerRules
UNION ALL SELECT Rule, 'CSC_AI_READY_COMPUTER' FROM CSC_AI_LiteProducerRules;
INSERT INTO Modifiers(ModifierId, ModifierType, OwnerRequirementSetId)
SELECT Rule, 'MODIFIER_BUILDING_YIELD_CHANGE', Rule FROM CSC_AI_LiteProducerRules;
INSERT INTO ModifierArguments(ModifierId, Name, Value)
SELECT Rule, 'BuildingType', BuildingType FROM CSC_AI_LiteProducerRules
UNION ALL SELECT Rule, 'YieldType', 'YIELD_CSC_AI_PLACEMENT' FROM CSC_AI_LiteProducerRules
-- Four private yield units are a trial value. A matched zero-amount arm
-- issues identical signals and leaves the city's normal production choices open.
UNION ALL SELECT Rule, 'Amount', '4' FROM CSC_AI_LiteProducerRules;
INSERT INTO DistrictModifiers(DistrictType, ModifierId)
SELECT DistrictType, Rule FROM CSC_AI_LiteProducerRules
WHERE NOT EXISTS (SELECT 1 FROM CSC_AI_LiteCityBuildingTrial);
-- In city mode the definitions stay unattached until Lua finds a real
-- exchange. The Quarter's own hypothetical modifier list stays unchanged.
DROP TABLE CSC_AI_LiteProducerRules;
DROP TABLE CSC_AI_LiteCityBuildingTrial;
