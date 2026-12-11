-- AI Lite with RHAI5. Load after the common CSC connector. Build the
-- private placement and building rules from the loaded Quarter catalogue.
-- The companion gameplay script selects rules through city properties.
-- The AI uses these values for comparisons. They pay no economic yield.

-- RHAI5 can be enabled with its district planner switched off. Its SQL
-- loads at 844. Use its actual strategy and setting here, just as Lua does.
-- With no planner, leave the shared CSC connector alone. In particular,
-- do not add Builder job edges, leader preferences or strategies that
-- would call a missing listener. Unattached modifier definitions are inert.
CREATE TEMP TABLE CSC_AI_WorkshopPlanner AS
SELECT 1 AS Enabled
WHERE EXISTS (SELECT 1 FROM Strategies WHERE StrategyType = 'RH_MICRO_DPLAN_NUDGE')
  AND EXISTS (SELECT 1 FROM GlobalParameters WHERE Name = 'RH_DPLAN_ENABLED' AND CAST(Value AS INTEGER) = 1);

-- Quarter siting. The lightweight city review opens one
-- center-plot gate per missing Quarter with no prospective Base supplier.
-- Civ consumes the rule on its own district comparison; real payouts use
-- the separate gameplay adjacency definitions.
INSERT OR IGNORE INTO Types (Type, Kind)
VALUES ('MODIFIER_CSC_AI_NO_BASE_TERRAIN', 'KIND_MODIFIER');
INSERT OR IGNORE INTO DynamicModifiers (ModifierType, CollectionType, EffectType)
VALUES ('MODIFIER_CSC_AI_NO_BASE_TERRAIN', 'COLLECTION_OWNER', 'EFFECT_TERRAIN_ADJACENCY');

CREATE TEMP TABLE CSC_AI_NoBaseRules AS
SELECT DISTINCT q.DistrictType AS Quarter, t.TerrainType AS Terrain,
       'CSC_AI_NO_BASE_' || q.DistrictType AS Gate,
       'CSC_AI_NO_BASE_' || q.DistrictType || '__' || t.TerrainType AS Rule
FROM CSC_QuarterMaterialAdjacencyConfig m
JOIN Districts q ON q.DistrictType = 'DISTRICT_CSC_' || m.QuarterKey || '_QUARTER'
CROSS JOIN Terrains t
WHERE m.SourceTag = 'CLASS_CSC_' || m.QuarterKey || '_BASE'
  AND m.SourceFilter = '' AND m.AdjacencyType = 'FROM_RINGS_TYPETAG_RESOURCE';

INSERT OR IGNORE INTO Requirements (RequirementId, RequirementType)
SELECT DISTINCT Gate, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_AI_NoBaseRules;
INSERT OR IGNORE INTO RequirementArguments (RequirementId, Name, Value)
SELECT DISTINCT Gate, 'PropertyName', Gate FROM CSC_AI_NoBaseRules UNION ALL
SELECT DISTINCT Gate, 'PropertyMinimum', 1 FROM CSC_AI_NoBaseRules;
INSERT OR IGNORE INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT DISTINCT Gate, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_NoBaseRules;
INSERT OR IGNORE INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT DISTINCT Gate, Gate FROM CSC_AI_NoBaseRules;
INSERT OR IGNORE INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT Rule, 'MODIFIER_CSC_AI_NO_BASE_TERRAIN', Gate FROM CSC_AI_NoBaseRules;
-- Each neighbor contributes once, across all terrain types. The proposed
-- discouragement is six private yield units on a six-neighbor site.
INSERT OR IGNORE INTO ModifierArguments (ModifierId, Name, Value)
SELECT Rule, 'DistrictType', Quarter FROM CSC_AI_NoBaseRules UNION ALL
SELECT Rule, 'TerrainType', Terrain FROM CSC_AI_NoBaseRules UNION ALL
SELECT Rule, 'TilesRequired', 1 FROM CSC_AI_NoBaseRules UNION ALL
SELECT Rule, 'Amount', -1 FROM CSC_AI_NoBaseRules UNION ALL
SELECT Rule, 'YieldType', 'YIELD_CSC_AI_PLACEMENT' FROM CSC_AI_NoBaseRules UNION ALL
SELECT Rule, 'Description', 'LOC_CSC_AI_PLACEMENT_NAME' FROM CSC_AI_NoBaseRules;
DROP TABLE CSC_AI_NoBaseRules;

CREATE TEMP TABLE CSC_AI_ReliefWeight(Amount INTEGER); INSERT INTO CSC_AI_ReliefWeight VALUES (6);
-- Offset the terrain deduction with a city-specific positive cue. Each
-- rule can be switched independently for a particular Quarter.
CREATE TEMP TABLE CSC_AI_Relief AS
SELECT m.ModifierId AS Original,
       'CSC_AI_PAIR_' || d.Value || '__R_' || t.Value AS Rule
FROM Modifiers m
JOIN ModifierArguments d ON d.ModifierId=m.ModifierId AND d.Name='DistrictType'
JOIN ModifierArguments t ON t.ModifierId=m.ModifierId AND t.Name='TerrainType'
WHERE m.ModifierType='MODIFIER_CSC_AI_NO_BASE_TERRAIN';
INSERT INTO Requirements (RequirementId,RequirementType)
SELECT Rule,'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_AI_Relief;
INSERT INTO RequirementArguments (RequirementId,Name,Value)
SELECT Rule,'PropertyName',Rule FROM CSC_AI_Relief UNION ALL
SELECT Rule,'PropertyMinimum',1 FROM CSC_AI_Relief;
INSERT INTO RequirementSets (RequirementSetId,RequirementSetType)
SELECT Rule,'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_Relief;
INSERT INTO RequirementSetRequirements (RequirementSetId,RequirementId)
SELECT Rule,Rule FROM CSC_AI_Relief;
INSERT INTO Modifiers (ModifierId,ModifierType,SubjectRequirementSetId)
SELECT Rule,'MODIFIER_CSC_AI_NO_BASE_TERRAIN',Rule FROM CSC_AI_Relief;
INSERT INTO ModifierArguments (ModifierId,Name,Value)
SELECT r.Rule,a.Name,CASE WHEN a.Name='Amount' THEN w.Amount ELSE a.Value END
FROM CSC_AI_Relief r JOIN ModifierArguments a ON a.ModifierId=r.Original
CROSS JOIN CSC_AI_ReliefWeight w;
DROP TABLE CSC_AI_Relief;
DROP TABLE CSC_AI_ReliefWeight;

-- Site selection. Each city-center property activates one
-- signed private-yield rule for one missing Quarter. Static resource-class
-- and named customer adjacencies continue to come from the shipping SQL.
CREATE TEMP TABLE CSC_VocabKinds(Kind TEXT PRIMARY KEY, Argument TEXT);
INSERT INTO CSC_VocabKinds VALUES
    ('TERRAIN','TerrainType'),('FEATURE','FeatureType'),('IMPROVEMENT','ImprovementType'),
    ('DISTRICT',NULL),('RIVER',NULL);
INSERT OR IGNORE INTO Types(Type,Kind)
SELECT 'MODIFIER_CSC_VOC_' || Kind,'KIND_MODIFIER' FROM CSC_VocabKinds;
INSERT INTO DynamicModifiers(ModifierType,CollectionType,EffectType)
SELECT 'MODIFIER_CSC_VOC_' || Kind,'COLLECTION_OWNER','EFFECT_' || Kind || '_ADJACENCY'
FROM CSC_VocabKinds;

CREATE TEMP TABLE CSC_VocabRules AS
WITH Quarters(District) AS (
    SELECT DISTINCT 'DISTRICT_CSC_' || QuarterKey || '_QUARTER'
    FROM CSC_QuarterMaterialAdjacencyConfig
    WHERE SourceTag='CLASS_CSC_' || QuarterKey || '_BASE' AND SourceFilter=''
      AND AdjacencyType='FROM_RINGS_TYPETAG_RESOURCE'
), Clues(Kind,Clue) AS (
    SELECT 'TERRAIN', TerrainType FROM Terrains UNION ALL
    SELECT 'FEATURE', FeatureType FROM Features UNION ALL
    SELECT 'IMPROVEMENT', ImprovementType FROM Improvements UNION ALL
    SELECT 'DISTRICT','ANY_DISTRICT' UNION ALL SELECT 'RIVER','RIVER'
), Signs(Sign,Amount) AS (VALUES ('P',6),('N',-6),('F',-1),('U',5),('D',-7))
SELECT 'CSC_AI_VOC_' || District || '__' || Sign || '_' || Clue AS Rule,
       District, Kind, Argument, Clue, Amount
FROM Quarters CROSS JOIN Clues JOIN CSC_VocabKinds USING(Kind) CROSS JOIN Signs
WHERE Sign IN ('P','N') OR Kind='TERRAIN';
INSERT INTO Requirements(RequirementId,RequirementType)
SELECT Rule,'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_VocabRules;
INSERT INTO RequirementArguments(RequirementId,Name,Value)
SELECT Rule,'PropertyName',Rule FROM CSC_VocabRules UNION ALL
SELECT Rule,'PropertyMinimum',1 FROM CSC_VocabRules;
INSERT INTO RequirementSets(RequirementSetId,RequirementSetType)
SELECT Rule,'REQUIREMENTSET_TEST_ALL' FROM CSC_VocabRules;
INSERT INTO RequirementSetRequirements(RequirementSetId,RequirementId)
SELECT Rule,Rule FROM CSC_VocabRules;
INSERT INTO Modifiers(ModifierId,ModifierType,SubjectRequirementSetId)
SELECT Rule,'MODIFIER_CSC_VOC_' || Kind,Rule FROM CSC_VocabRules;
INSERT INTO ModifierArguments(ModifierId,Name,Value)
SELECT Rule,'DistrictType',District FROM CSC_VocabRules UNION ALL
SELECT Rule,'YieldType','YIELD_CSC_AI_PLACEMENT' FROM CSC_VocabRules UNION ALL
SELECT Rule,'Description','LOC_CSC_AI_PLACEMENT_NAME' FROM CSC_VocabRules UNION ALL
SELECT Rule,'Amount',Amount FROM CSC_VocabRules UNION ALL
SELECT Rule,Argument,Clue FROM CSC_VocabRules WHERE Argument IS NOT NULL;
DROP TABLE CSC_VocabRules;
DROP TABLE CSC_VocabKinds;

-- Builder jobs use the same stock improvement-to-district adjacency
-- shape as the Farm next to Korea's Seowon. Here the yield has no currency
-- conversion. Its role is to raise the hypothetical improvement's site value
-- before Civ chooses the improvement type and reserves a Builder job.
CREATE TEMP TABLE CSC_AI_SupplierJobEdges AS
WITH FirstSuppliers AS (
    SELECT DISTINCT q.DistrictType AS Quarter, host.ImprovementType AS Improvement
    FROM CSC_MaterialTransactions t
    JOIN CSC_QuarterFlowBuildings flow ON flow.BuildingType = t.ProducerBuildingType AND flow.Stage = 2
    JOIN CSC_MaterialTransactionInputHosts host ON host.TransactionId = t.TransactionId
    JOIN TypeTags material ON material.Tag = t.MaterialClass
    JOIN Improvement_ValidResources v ON v.ResourceType = material.Type AND v.ImprovementType = host.ImprovementType
    JOIN Districts q ON q.DistrictType = 'DISTRICT_CSC_' || t.QuarterKey || '_QUARTER'
    WHERE t.MaterialClass = 'CLASS_CSC_' || t.QuarterKey || '_BASE'
), SpecificFamilies AS (
    SELECT districts.DistrictType AS Quarter, rule.AdjacentImprovement AS Improvement
    FROM District_Adjacencies districts
    JOIN Adjacency_YieldChanges rule ON rule.ID = districts.YieldChangeId
    WHERE rule.ID GLOB 'CSC_AI_SUPPLIER_*' AND rule.TilesRequired = 1
)
SELECT f.Quarter, f.Improvement, CASE WHEN s.Improvement IS NULL THEN 1 ELSE 2 END AS Amount
FROM FirstSuppliers f LEFT JOIN SpecificFamilies s USING (Quarter, Improvement)
WHERE EXISTS (SELECT 1 FROM CSC_AI_WorkshopPlanner);

-- Reuse the forward material-family classification from CSC's gameplay data.
-- A selective resource-only family receives two private units per neighboring
-- Quarter. Others receive one. A Farm can compete on empty terrain; a Tailors
-- Plantation can serve unrelated luxuries. Both must remain eligible because
-- Flax Farms and Cotton Plantations supply that Quarter's Stage 2 buyer.
-- The improvement still needs ordinary build eligibility, a slot and a Builder.
INSERT OR IGNORE INTO Adjacency_YieldChanges
        (   ID,   Description,   YieldType,   YieldChange,   TilesRequired,   AdjacentDistrict   )
SELECT 'CSC_AI_SUPPLY_JOB_' || Quarter || '__' || Improvement, 'LOC_CSC_AI_PLACEMENT_NAME',
       'YIELD_CSC_AI_PLACEMENT', Amount, 1, Quarter
FROM CSC_AI_SupplierJobEdges ORDER BY Quarter, Improvement;

INSERT OR IGNORE INTO Improvement_Adjacencies
        (   ImprovementType,   YieldChangeId   )
SELECT Improvement, 'CSC_AI_SUPPLY_JOB_' || Quarter || '__' || Improvement
FROM CSC_AI_SupplierJobEdges ORDER BY Quarter, Improvement;

DROP TABLE CSC_AI_SupplierJobEdges;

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
JOIN Improvement_ValidResources v ON v.ResourceType = tag.Type AND v.ImprovementType = h.ImprovementType
WHERE EXISTS (SELECT 1 FROM CSC_AI_WorkshopPlanner);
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
WHERE b.IsWonder = 0 AND b.MustPurchase = 0 AND p.DistrictType <> 'DISTRICT_WONDER'
  AND EXISTS (SELECT 1 FROM CSC_AI_WorkshopPlanner);

CREATE TEMP TABLE CSC_AI_LightRequests AS
SELECT DISTINCT BuildingType AS Item, 'Buildings' AS System, 0 AS Weight
FROM CSC_AI_LightInvestments
UNION ALL SELECT 'UNIT_BUILDER', 'Units', 10 FROM CSC_AI_WorkshopPlanner;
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

-- AI Lite uses the stock strategy system to register interest in a district
-- or its producer's unlock. Gameplay Lua opens a player's list only when
-- a particular city identifies a supplied layout. The city placement cue
-- still identifies the site; strategies are evaluated for the whole player.
CREATE TABLE CSC_AI_LiteInvestmentTypes (
    Item TEXT PRIMARY KEY, System TEXT NOT NULL
);
INSERT INTO CSC_AI_LiteInvestmentTypes (Item, System)
SELECT DistrictType, 'Districts' FROM CSC_AI_LightInvestments
WHERE DistrictType NOT IN ('DISTRICT_CITY_CENTER', 'DISTRICT_WONDER')
UNION
-- Placement tests the actual host's legality. A unique district can
-- inherit the buyer unchanged, so BuildingReplaces alone misses its name.
-- Register that name for the same player strategy and let Lua request it
-- only after a city has found a legal site for this specific district.
SELECT r.CivUniqueDistrictType, 'Districts'
FROM DistrictReplaces r
JOIN CSC_AI_LightInvestments i ON i.DistrictType = r.ReplacesDistrictType
WHERE i.Role = 'customer' AND i.DistrictType NOT IN ('DISTRICT_CITY_CENTER', 'DISTRICT_WONDER')
UNION
SELECT b.PrereqTech, 'Technologies' FROM CSC_AI_LightInvestments i
JOIN Buildings b USING (BuildingType) WHERE i.Role = 'producer' AND b.PrereqTech IS NOT NULL
UNION
SELECT b.PrereqCivic, 'Civics' FROM CSC_AI_LightInvestments i
JOIN Buildings b USING (BuildingType) WHERE i.Role = 'producer' AND b.PrereqCivic IS NOT NULL;

INSERT INTO Types (Type, Kind)
SELECT 'CSC_AI_WANT_' || Item, 'KIND_VICTORY_STRATEGY' FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO Strategies (StrategyType, NumConditionsNeeded)
SELECT 'CSC_AI_WANT_' || Item, 1 FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO StrategyConditions (StrategyType, ConditionFunction, StringValue)
SELECT 'CSC_AI_WANT_' || Item, 'Call Lua Function', 'CSC_AI_WANT_' || Item FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO AiListTypes (ListType)
SELECT 'CSC_AI_WANT_' || Item FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO AiLists (ListType, System)
SELECT 'CSC_AI_WANT_' || Item, System FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO Strategy_Priorities (StrategyType, ListType)
SELECT 'CSC_AI_WANT_' || Item, 'CSC_AI_WANT_' || Item FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO AiFavoredItems (ListType, Item, Favored, Value)
SELECT 'CSC_AI_WANT_' || Item, Item, 1, 0 FROM CSC_AI_LiteInvestmentTypes;

-- AI Lite protects the last visible local input with a finite private site
-- deduction. The gameplay review activates a row only for a producible
-- district, a threatened site and at least one legal alternative. Wonders
-- use a building-site evaluator and are handled separately.
CREATE TEMP TABLE CSC_AI_LiteGuardRules AS
WITH Clues(Kind, Clue, Argument) AS (
    SELECT 'TERRAIN', TerrainType, 'TerrainType' FROM Terrains UNION ALL
    SELECT 'FEATURE', FeatureType, 'FeatureType' FROM Features UNION ALL
    SELECT 'IMPROVEMENT', ImprovementType, 'ImprovementType' FROM Improvements UNION ALL
    SELECT 'DISTRICT', 'ANY_DISTRICT', NULL UNION ALL SELECT 'RIVER', 'RIVER', NULL
)
SELECT 'CSC_AI_GUARD_' || DistrictType || '__' || Clue AS Rule, DistrictType, Kind, Clue, Argument
FROM Districts CROSS JOIN Clues WHERE RequiresPlacement = 1
AND DistrictType NOT IN ('DISTRICT_CITY_CENTER', 'DISTRICT_WONDER');
INSERT INTO Requirements (RequirementId, RequirementType)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_AI_LiteGuardRules;
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_AI_LiteGuardRules
UNION ALL SELECT Rule, 'PropertyMinimum', 1 FROM CSC_AI_LiteGuardRules;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_LiteGuardRules;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_AI_LiteGuardRules;
INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT Rule, 'MODIFIER_CSC_VOC_' || Kind, Rule FROM CSC_AI_LiteGuardRules;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT Rule, 'DistrictType', DistrictType FROM CSC_AI_LiteGuardRules
UNION ALL SELECT Rule, 'YieldType', 'YIELD_CSC_AI_PLACEMENT' FROM CSC_AI_LiteGuardRules
UNION ALL SELECT Rule, 'Amount', -6 FROM CSC_AI_LiteGuardRules
UNION ALL SELECT Rule, 'Description', 'LOC_CSC_AI_PLACEMENT_NAME' FROM CSC_AI_LiteGuardRules
UNION ALL SELECT Rule, Argument, Clue FROM CSC_AI_LiteGuardRules WHERE Argument IS NOT NULL;
DROP TABLE CSC_AI_LiteGuardRules;

-- The local forecast is a private yield read by Civ's building evaluator.
-- Up to two legal buildings receive 48 units each. A supplied exchange
-- can prepare its Stage 2 buyer while the Quarter is still a foundation.
-- Direct exchanges take priority over preparations. The paired Workshop
-- games used this amount on both sides so an absent buyer could compete
-- with a Mill. These units only inform valuation. Each building shares
-- one switch across all its transactions, so repeated demand cannot stack.
CREATE TEMP TABLE CSC_AI_LiteProducerRules AS
SELECT DISTINCT BuildingType, 'CSC_AI_READY_' || BuildingType AS Rule, '48' AS Amount
FROM CSC_AI_LightInvestments
WHERE (Role = 'producer' AND Stage IN (2, 3)) OR (Role = 'customer' AND Stage = 2);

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
UNION ALL SELECT Rule, 'Amount', Amount FROM CSC_AI_LiteProducerRules;
-- Only Lua attaches these rules to an eligible city. The city center
-- property selects its building. The ownership requirement ends the
-- forecast immediately after construction, before the next city review.
DROP TABLE CSC_AI_LiteProducerRules;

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

-- Customer placement guard. Keep the existing named gameplay partner
-- rows as the catalogue. A city may attach one signed terrain clue per
-- mapped customer district after its ordinary single-count guard fails.
-- Amount -1 is divided by the matching-tile threshold in the native reader.
-- Lua checks the full legal footprint set before activating any rule.
CREATE TEMP TABLE CSC_AI_LiteCustomerGuardThresholds AS
WITH Hosts(District) AS (
    SELECT DISTINCT DistrictType FROM District_Adjacencies
    WHERE YieldChangeId GLOB 'CSC_AI_CUSTOMER_*'
), Counts(TilesRequired) AS (VALUES (2), (3), (4), (5), (6))
SELECT 'CSC_AI_GUARD_' || District || '__' || TerrainType || '_AT_' || TilesRequired AS Rule,
       District, TerrainType, TilesRequired
FROM Hosts CROSS JOIN Terrains CROSS JOIN Counts;

INSERT INTO Requirements (RequirementId, RequirementType)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_AI_LiteCustomerGuardThresholds;
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_AI_LiteCustomerGuardThresholds
UNION ALL SELECT Rule, 'PropertyMinimum', 1 FROM CSC_AI_LiteCustomerGuardThresholds;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_LiteCustomerGuardThresholds;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_AI_LiteCustomerGuardThresholds;
INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT Rule, 'MODIFIER_CSC_VOC_TERRAIN', Rule FROM CSC_AI_LiteCustomerGuardThresholds;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT Rule, 'DistrictType', District FROM CSC_AI_LiteCustomerGuardThresholds
UNION ALL SELECT Rule, 'TerrainType', TerrainType FROM CSC_AI_LiteCustomerGuardThresholds
UNION ALL SELECT Rule, 'TilesRequired', TilesRequired FROM CSC_AI_LiteCustomerGuardThresholds
UNION ALL SELECT Rule, 'YieldType', 'YIELD_CSC_AI_PLACEMENT' FROM CSC_AI_LiteCustomerGuardThresholds
UNION ALL SELECT Rule, 'Amount', -1 FROM CSC_AI_LiteCustomerGuardThresholds
UNION ALL SELECT Rule, 'Description', 'LOC_CSC_AI_PLACEMENT_NAME' FROM CSC_AI_LiteCustomerGuardThresholds;
DROP TABLE CSC_AI_LiteCustomerGuardThresholds;

-- Signed versions of the existing stock customer clues. City Lua activates
-- at most three records for one safe Service footprint in a review. Sharing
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

-- Stock terrain and feature descriptors for the bounded exact site search.
-- Their unit amounts keep native count rounding intact. A separate yield
-- prices the signed result at the weight that moved Dumbarton's Holy Site.
INSERT INTO Types (Type, Kind)
VALUES ('YIELD_CSC_AI_CUSTOMER_SITE', 'KIND_YIELD');

INSERT INTO Yields (YieldType, Name, IconString, OccupiedCityChange, DefaultValue)
SELECT 'YIELD_CSC_AI_CUSTOMER_SITE', Name, IconString, OccupiedCityChange, 6
FROM Yields WHERE YieldType = 'YIELD_CSC_AI_PLACEMENT';

INSERT INTO AiFavoredItems (ListType, Item, Favored, Value)
SELECT ListType, 'YIELD_CSC_AI_CUSTOMER_SITE', Favored, Value
FROM AiFavoredItems WHERE ListType = 'DefaultYieldBias' AND Item = 'YIELD_CSC_AI_PLACEMENT';

CREATE TEMP TABLE CSC_AI_WeightedServiceSiteRules AS
-- Discover ordinary hosts from the same Service anchors as the Lua
-- catalogue. This avoids creating descriptors for trade-only customers.
WITH RECURSIVE ServiceGates (RequirementSetId) AS (
    SELECT m.SubjectRequirementSetId
    FROM CSC_AbilityAttachModifiers a JOIN Modifiers m USING (ModifierId)
    WHERE a.AbilityIconTarget GLOB 'BUILDING_CSC_*_STAGE_?_SERVICE*' AND m.SubjectRequirementSetId IS NOT NULL
    UNION
    SELECT a.Value
    FROM ServiceGates g JOIN RequirementSetRequirements r USING (RequirementSetId)
    JOIN RequirementArguments a USING (RequirementId)
    WHERE a.Name = 'RequirementSetId'),
     ServiceHosts (DistrictType) AS (
    SELECT DISTINCT b.PrereqDistrict
    FROM ServiceGates g JOIN RequirementSetRequirements r USING (RequirementSetId)
    JOIN RequirementArguments a USING (RequirementId) JOIN Buildings b ON b.BuildingType = a.Value
    WHERE a.Name = 'BuildingType' AND b.PrereqDistrict <> 'DISTRICT_CITY_CENTER'),
     HostTypes (DistrictType) AS (
    SELECT DistrictType FROM ServiceHosts
    UNION SELECT CivUniqueDistrictType FROM DistrictReplaces WHERE ReplacesDistrictType IN ServiceHosts),
     Signs (Prefix, Amount) AS (VALUES ('P_', 1), ('N_', -1)),
     Thresholds (TilesRequired) AS (VALUES (1), (2), (3), (4))
SELECT m.ModifierId AS Source,
       'CSC_AI_SERVICE_SITE_WEIGHTED_' || SUBSTR(m.ModifierId, 22, INSTR(SUBSTR(m.ModifierId, 22), '__') + 1)
           || Signs.Prefix || SUBSTR(m.ModifierId, 23 + INSTR(SUBSTR(m.ModifierId, 22), '__'))
           || '_AT_' || Thresholds.TilesRequired AS Rule,
       m.ModifierType AS ModifierType,
       Signs.Amount AS Amount,
       Thresholds.TilesRequired AS TilesRequired
FROM Modifiers m CROSS JOIN Signs CROSS JOIN Thresholds
WHERE m.ModifierId GLOB 'CSC_AI_CUSTOMER_HINT_*' AND m.ModifierId NOT GLOB '*_PLUS_[23]'
    AND m.ModifierType IN ('MODIFIER_CSC_VOC_TERRAIN', 'MODIFIER_CSC_VOC_FEATURE')
    AND SUBSTR(m.ModifierId, 22, INSTR(SUBSTR(m.ModifierId, 22), '__') - 1) IN HostTypes;

INSERT INTO Requirements (RequirementId, RequirementType)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_AI_WeightedServiceSiteRules;
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_AI_WeightedServiceSiteRules
UNION ALL SELECT Rule, 'PropertyMinimum', 1 FROM CSC_AI_WeightedServiceSiteRules;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_WeightedServiceSiteRules;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_AI_WeightedServiceSiteRules;
INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT Rule, ModifierType, Rule FROM CSC_AI_WeightedServiceSiteRules;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT s.Rule, a.Name, CASE a.Name
    WHEN 'Amount' THEN s.Amount
    WHEN 'YieldType' THEN 'YIELD_CSC_AI_CUSTOMER_SITE'
    ELSE a.Value END
FROM CSC_AI_WeightedServiceSiteRules s JOIN ModifierArguments a ON a.ModifierId = s.Source
UNION ALL SELECT Rule, 'TilesRequired', TilesRequired
FROM CSC_AI_WeightedServiceSiteRules WHERE TilesRequired > 1;

DROP TABLE CSC_AI_WeightedServiceSiteRules;

-- Give major leaders an ordinary preference for first producers. The
-- native Buildings selector reads the sign of Favored. All cities can
-- receive this preference. Only a qualifying city gets a local forecast.
INSERT INTO AiListTypes
        (   ListType   )
VALUES  (   'CSC_AI_RH_FIRST_PRODUCERS'   );

INSERT INTO AiLists
        (   ListType,   LeaderType,   System   )
VALUES  (   'CSC_AI_RH_FIRST_PRODUCERS',   'TRAIT_LEADER_MAJOR_CIV',   'Buildings'   );

INSERT INTO AiFavoredItems
        (   ListType,   Item,   Favored,   Value   )
SELECT DISTINCT 'CSC_AI_RH_FIRST_PRODUCERS', BuildingType, 1, 0
FROM CSC_AI_LightInvestments
WHERE Role = 'producer' AND Stage = 2;

DROP TABLE CSC_AI_WorkshopPlanner;
