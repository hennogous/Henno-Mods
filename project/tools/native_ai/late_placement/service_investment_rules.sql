-- Stock strategy conditions are evaluated per player. The gameplay listener
-- opens one ordinary Buildings list when that exact building can connect a
-- supplied Quarter to an adjacent customer. A separate Units list recruits
-- Builders while a reviewed chain has outstanding work and no local worker.
-- Resolve both material classes from the same improvement/transaction
-- bindings that pay the producer. Use these rows for the live readiness
-- check and the private job adjacency that stock Builders can evaluate.
CREATE TABLE CSC_AI_LightSupply AS
SELECT DISTINCT t.QuarterKey, t.MaterialClass, tag.Type AS ResourceType, h.ImprovementType
FROM CSC_MaterialTransactions t
JOIN CSC_MaterialTransactionInputHosts h USING (TransactionId)
JOIN TypeTags tag ON tag.Tag = t.MaterialClass
JOIN Improvement_ValidResources v ON v.ResourceType = tag.Type AND v.ImprovementType = h.ImprovementType;
-- The tested Base rows already distinguish selective families. Add only
-- missing families (including Specialty) at one private unit per Quarter.
INSERT OR IGNORE INTO Adjacency_YieldChanges(ID, Description, YieldType, YieldChange, TilesRequired, AdjacentDistrict)
SELECT DISTINCT 'CSC_AI_SUPPLY_JOB_' || q.DistrictType || '__' || s.ImprovementType,
       'LOC_CSC_AI_PLACEMENT_NAME', 'YIELD_CSC_AI_PLACEMENT', 1, 1, q.DistrictType
FROM CSC_AI_LightSupply s JOIN Districts q ON q.DistrictType = 'DISTRICT_CSC_' || s.QuarterKey || '_QUARTER';
INSERT OR IGNORE INTO Improvement_Adjacencies(ImprovementType, YieldChangeId)
SELECT DISTINCT s.ImprovementType, 'CSC_AI_SUPPLY_JOB_' || q.DistrictType || '__' || s.ImprovementType
FROM CSC_AI_LightSupply s JOIN Districts q ON q.DistrictType = 'DISTRICT_CSC_' || s.QuarterKey || '_QUARTER';

CREATE TABLE CSC_AI_LightInvestments (
    QuarterKey TEXT, Stage INTEGER, Role TEXT, BuildingType TEXT, DistrictType TEXT,
    PRIMARY KEY (QuarterKey, Stage, Role, BuildingType, DistrictType)
);
WITH RECURSIVE Partners(QuarterKey, Stage, Role, BuildingType, DistrictType) AS (
    SELECT f.QuarterKey, f.Stage, 'producer', f.BuildingType, b.PrereqDistrict
    FROM CSC_QuarterFlowBuildings f JOIN Buildings b USING (BuildingType)
    UNION
    SELECT c.QuarterKey, c.ProducerStage, 'customer', c.BuildingType, c.DistrictType
    FROM CSC_QuarterCustomerBuildings c WHERE c.ProducerStage BETWEEN 2 AND 4
    UNION
    SELECT f.QuarterKey, f.Stage, 'customer', t.CustomerBuildingType, t.CustomerDistrictType
    FROM CSC_Stage3CustomerTransactions t JOIN CSC_QuarterFlowBuildings f
        ON f.BuildingType = t.SellerBuildingType
    UNION
    SELECT p.QuarterKey, p.Stage, p.Role, r.CivUniqueBuildingType, b.PrereqDistrict
    FROM Partners p JOIN BuildingReplaces r ON r.ReplacesBuildingType = p.BuildingType
    JOIN Buildings b ON b.BuildingType = r.CivUniqueBuildingType
)
INSERT INTO CSC_AI_LightInvestments
SELECT p.* FROM Partners p JOIN Buildings b USING (BuildingType)
WHERE b.IsWonder = 0 AND b.MustPurchase = 0 AND p.DistrictType <> 'DISTRICT_WONDER';

CREATE TEMP TABLE CSC_AI_LightRequests AS
SELECT DISTINCT BuildingType AS Item, 'Buildings' AS System, 0 AS Weight
FROM CSC_AI_LightInvestments
UNION ALL SELECT 'UNIT_BUILDER', 'Units', 10;
INSERT INTO Types(Type, Kind)
SELECT 'CSC_AI_WANT_' || Item, 'KIND_VICTORY_STRATEGY' FROM CSC_AI_LightRequests;
INSERT INTO Strategies(StrategyType, NumConditionsNeeded)
SELECT 'CSC_AI_WANT_' || Item, 1 FROM CSC_AI_LightRequests;
INSERT INTO StrategyConditions(StrategyType, ConditionFunction, StringValue)
SELECT 'CSC_AI_WANT_' || Item, 'Call Lua Function', 'CSC_AI_WANT_' || Item FROM CSC_AI_LightRequests;
INSERT INTO AiListTypes(ListType)
SELECT 'CSC_AI_WANT_' || Item FROM CSC_AI_LightRequests;
INSERT INTO AiLists(ListType, System)
SELECT 'CSC_AI_WANT_' || Item, System FROM CSC_AI_LightRequests;
INSERT INTO Strategy_Priorities(StrategyType, ListType)
SELECT 'CSC_AI_WANT_' || Item, 'CSC_AI_WANT_' || Item FROM CSC_AI_LightRequests;
INSERT INTO AiFavoredItems(ListType, Item, Favored, Value)
SELECT 'CSC_AI_WANT_' || Item, Item, 1, Weight FROM CSC_AI_LightRequests;
DROP TABLE CSC_AI_LightRequests;

-- For customers the normal district comparison retains its own adjacency.
-- One optional extra private unit describes a supplied or planned partner.
-- Generate positive switches only; every other footprint keeps its score.
CREATE TEMP TABLE CSC_AI_LightCustomerClues AS
WITH Partners(District) AS (
    SELECT DISTINCT d.DistrictType FROM District_Adjacencies d
    WHERE d.YieldChangeId GLOB 'CSC_AI_CUSTOMER_*'
), Clues(Kind, Clue, Argument) AS (
    SELECT 'TERRAIN', TerrainType, 'TerrainType' FROM Terrains UNION ALL
    SELECT 'FEATURE', FeatureType, 'FeatureType' FROM Features UNION ALL
    SELECT 'IMPROVEMENT', ImprovementType, 'ImprovementType' FROM Improvements UNION ALL
    SELECT 'RIVER', 'RIVER', NULL UNION ALL SELECT 'DISTRICT', 'ANY_DISTRICT', NULL
)
SELECT 'CSC_AI_CUSTOMER_HINT_' || District || '__' || Clue AS Rule, District, Kind, Clue, Argument
FROM Partners CROSS JOIN Clues;
INSERT INTO Requirements(RequirementId, RequirementType)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_AI_LightCustomerClues;
INSERT INTO RequirementArguments(RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_AI_LightCustomerClues
UNION ALL SELECT Rule, 'PropertyMinimum', 1 FROM CSC_AI_LightCustomerClues;
INSERT INTO RequirementSets(RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_LightCustomerClues;
INSERT INTO RequirementSetRequirements(RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_AI_LightCustomerClues;
INSERT INTO Modifiers(ModifierId, ModifierType, SubjectRequirementSetId)
SELECT Rule, 'MODIFIER_CSC_VOC_' || Kind, Rule FROM CSC_AI_LightCustomerClues;
INSERT INTO ModifierArguments(ModifierId, Name, Value)
SELECT Rule, 'DistrictType', District FROM CSC_AI_LightCustomerClues
UNION ALL SELECT Rule, 'YieldType', 'YIELD_CSC_AI_PLACEMENT' FROM CSC_AI_LightCustomerClues
UNION ALL SELECT Rule, 'Description', 'LOC_CSC_AI_PLACEMENT_NAME' FROM CSC_AI_LightCustomerClues
UNION ALL SELECT Rule, 'Amount', 1 FROM CSC_AI_LightCustomerClues
UNION ALL SELECT Rule, Argument, Clue FROM CSC_AI_LightCustomerClues WHERE Argument IS NOT NULL;
DROP TABLE CSC_AI_LightCustomerClues;
