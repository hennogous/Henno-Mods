-- AI Lite. The connector has already created the private yield and the
-- transaction catalogue. ModInUse supplies a marker when the Workshop
-- planner is present. SQL and Lua read the same single profile for this
-- game. Keep its requests inactive when the user disabled that planner.
CREATE TABLE CSC_AI_LiteProfile (Workshop INTEGER PRIMARY KEY);
INSERT INTO CSC_AI_LiteProfile
        (   Workshop   )
SELECT 0 WHERE NOT EXISTS (SELECT 1 FROM GlobalParameters WHERE Name = 'CSC_AI_LITE_RHAI5')
UNION ALL
SELECT 1 WHERE EXISTS (SELECT 1 FROM GlobalParameters WHERE Name = 'CSC_AI_LITE_RHAI5')
    AND EXISTS (SELECT 1 FROM Strategies WHERE StrategyType = 'RH_MICRO_DPLAN_NUDGE')
    AND EXISTS (SELECT 1 FROM GlobalParameters WHERE Name = 'RH_DPLAN_ENABLED' AND CAST(Value AS INTEGER) = 1);

-- Site selection. Each city-center property activates one
-- signed private-yield rule for one missing Quarter. Static resource-class
-- and named customer adjacencies continue to come from the shipping SQL.
CREATE TEMP TABLE CSC_VocabKinds(Kind TEXT PRIMARY KEY, Argument TEXT);
INSERT INTO CSC_VocabKinds VALUES
    ('TERRAIN','TerrainType'),('FEATURE','FeatureType'),('IMPROVEMENT','ImprovementType'),
    ('DISTRICT',NULL),('RIVER',NULL);
INSERT OR IGNORE INTO Types
        (   Type,   Kind   )
SELECT 'MODIFIER_CSC_VOC_' || Kind,'KIND_MODIFIER' FROM CSC_VocabKinds;
INSERT INTO DynamicModifiers
        (   ModifierType,   CollectionType,   EffectType   )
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
), Signs(Sign,Amount) AS (
    VALUES ('P',6),('N',-6),('F',-1),('U',5),('D',-7)
    -- Standalone only. Keep the former B definition so a loaded city
    -- can find and retire its saved property. Repricing an already active
    -- modifier did not change Roxburgh's decision on reload. Switching to
    -- X changed the observed private preview from -11 to -23 and the city
    -- chose an Entertainment Complex over an unsupplied Quarter. Use one
    -- price per terrain, never stack these with the ordinary -1 floor.
    UNION ALL SELECT 'B', -2 FROM CSC_AI_LiteProfile WHERE Workshop = 0
    UNION ALL SELECT 'X', -4 FROM CSC_AI_LiteProfile WHERE Workshop = 0
)
SELECT 'CSC_AI_VOC_' || District || '__' || Sign || '_' || Clue AS Rule,
       District, Kind, Argument, Clue, Amount
FROM Quarters CROSS JOIN Clues JOIN CSC_VocabKinds USING(Kind) CROSS JOIN Signs
WHERE Sign IN ('P','N') OR Kind='TERRAIN';
INSERT INTO Requirements
        (   RequirementId,   RequirementType   )
SELECT Rule,'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_VocabRules;
INSERT INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT Rule,'PropertyName',Rule FROM CSC_VocabRules UNION ALL
SELECT Rule,'PropertyMinimum',1 FROM CSC_VocabRules;
INSERT INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT Rule,'REQUIREMENTSET_TEST_ALL' FROM CSC_VocabRules;
INSERT INTO RequirementSetRequirements
        (   RequirementSetId,   RequirementId   )
SELECT Rule,Rule FROM CSC_VocabRules;
INSERT INTO Modifiers
        (   ModifierId,   ModifierType,   SubjectRequirementSetId   )
SELECT Rule,'MODIFIER_CSC_VOC_' || Kind,Rule FROM CSC_VocabRules;
INSERT INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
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
WHERE EXISTS (SELECT 1 FROM CSC_AI_LiteProfile);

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
WHERE EXISTS (SELECT 1 FROM CSC_AI_LiteProfile);
-- The tested Base rows already distinguish selective families. Add only
-- missing families (including Specialty) at one private unit per Quarter.
INSERT OR IGNORE INTO Adjacency_YieldChanges
        (   ID,   Description,   YieldType,   YieldChange,   TilesRequired,   AdjacentDistrict   )
SELECT DISTINCT 'CSC_AI_SUPPLY_JOB_' || q.DistrictType || '__' || s.ImprovementType,
       'LOC_CSC_AI_PLACEMENT_NAME', 'YIELD_CSC_AI_PLACEMENT', 1, 1, q.DistrictType
FROM CSC_AI_LightSupply s JOIN Districts q ON q.DistrictType = 'DISTRICT_CSC_' || s.QuarterKey || '_QUARTER';
INSERT OR IGNORE INTO Improvement_Adjacencies
        (   ImprovementType,   YieldChangeId   )
SELECT DISTINCT s.ImprovementType, 'CSC_AI_SUPPLY_JOB_' || q.DistrictType || '__' || s.ImprovementType
FROM CSC_AI_LightSupply s JOIN Districts q ON q.DistrictType = 'DISTRICT_CSC_' || s.QuarterKey || '_QUARTER';

-- Standalone Lite, Problems 2.2 and 3.2. Civ values the improvement a
-- new district or Wonder would remove. Add two private units per adjacent
-- Quarter to the existing Builder signal, gated by its Stage 2 Service
-- civic. At Meroë this lowered Broadway's bid on a shared Farm by 44.
-- The native rule sees improvement types, so it also reaches ordinary
-- Farms near that Quarter. It cannot distinguish Wheat from empty land.
-- Exclude RHAI5 here. Its planner also credits future improvements when
-- choosing districts and reads positive edges even before the civic.
CREATE TEMP TABLE CSC_AI_LiteRetention AS
WITH Unlocks AS (
    SELECT a.NotificationQuarter AS QuarterKey, MIN(arg.Value) AS Civic
    FROM CSC_AbilityAttachModifiers a
    JOIN Modifiers m ON m.ModifierId = a.ModifierId
    JOIN RequirementSetRequirements r ON r.RequirementSetId = m.OwnerRequirementSetId
    JOIN RequirementArguments arg ON arg.RequirementId = r.RequirementId AND arg.Name = 'CivicType'
    JOIN Civics c ON c.CivicType = arg.Value
    WHERE a.AbilityIconTarget GLOB 'BUILDING_CSC_*_STAGE_2_SERVICE*'
    GROUP BY a.NotificationQuarter
    HAVING COUNT(DISTINCT arg.Value) = 1
)
-- Multiple deposits, sellers or effects can name the same improvement.
-- Register one edge per industry and improvement. Skip ambiguous unlocks.
SELECT DISTINCT 'CSC_AI_RETAIN_' || u.QuarterKey || '__' || i.ImprovementType AS Rule,
       i.ImprovementType, j.AdjacentDistrict, u.Civic
FROM Unlocks u
JOIN Adjacency_YieldChanges j ON j.AdjacentDistrict = 'DISTRICT_CSC_' || u.QuarterKey || '_QUARTER'
JOIN Improvement_Adjacencies i ON i.YieldChangeId = j.ID
JOIN CSC_AI_LightSupply s ON s.QuarterKey = u.QuarterKey AND s.ImprovementType = i.ImprovementType
WHERE j.ID GLOB 'CSC_AI_SUPPLY_JOB_*' AND s.MaterialClass = 'CLASS_CSC_' || u.QuarterKey || '_BASE'
    AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 0);

INSERT INTO Adjacency_YieldChanges
    (
        ID,
        Description,
        YieldType,
        YieldChange,
        TilesRequired,
        AdjacentDistrict,
        PrereqCivic
    )
SELECT
        Rule,
        'LOC_CSC_AI_PLACEMENT_NAME',
        'YIELD_CSC_AI_PLACEMENT',
        2,
        1,
        AdjacentDistrict,
        Civic
FROM CSC_AI_LiteRetention ORDER BY Rule;

INSERT INTO Improvement_Adjacencies
        (   ImprovementType,   YieldChangeId   )
SELECT ImprovementType, Rule FROM CSC_AI_LiteRetention ORDER BY Rule;

DROP TABLE CSC_AI_LiteRetention;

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
  AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile);

CREATE TEMP TABLE CSC_AI_LightRequests AS
SELECT DISTINCT BuildingType AS Item, 'Buildings' AS System, 0 AS Weight
FROM CSC_AI_LightInvestments
UNION ALL SELECT 'UNIT_BUILDER', 'Units', 10 FROM CSC_AI_LiteProfile;
INSERT INTO Types
        (   Type,   Kind   )
SELECT 'CSC_AI_WANT_' || Item, 'KIND_VICTORY_STRATEGY' FROM CSC_AI_LightRequests;
INSERT INTO Strategies
        (   StrategyType,   NumConditionsNeeded   )
SELECT 'CSC_AI_WANT_' || Item, 1 FROM CSC_AI_LightRequests;
INSERT INTO StrategyConditions
        (   StrategyType,   ConditionFunction,   StringValue   )
SELECT 'CSC_AI_WANT_' || Item, 'Call Lua Function', 'CSC_AI_WANT_' || Item FROM CSC_AI_LightRequests;
INSERT INTO AiListTypes
        (   ListType   )
SELECT 'CSC_AI_WANT_' || Item FROM CSC_AI_LightRequests;
INSERT INTO AiLists
        (   ListType,   System   )
SELECT 'CSC_AI_WANT_' || Item, System FROM CSC_AI_LightRequests;
INSERT INTO Strategy_Priorities
        (   StrategyType,   ListType   )
SELECT 'CSC_AI_WANT_' || Item, 'CSC_AI_WANT_' || Item FROM CSC_AI_LightRequests;
INSERT INTO AiFavoredItems
        (   ListType,   Item,   Favored,   Value   )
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
INSERT INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_LightCustomerClues;
INSERT INTO Modifiers
        (   ModifierId,   ModifierType,   SubjectRequirementSetId   )
SELECT Rule, 'MODIFIER_CSC_VOC_' || Kind, Rule FROM CSC_AI_LightCustomerClues;
INSERT INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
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
INSERT INTO CSC_AI_LiteInvestmentTypes
        (   Item,   System   )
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

INSERT INTO Types
        (   Type,   Kind   )
SELECT 'CSC_AI_WANT_' || Item, 'KIND_VICTORY_STRATEGY' FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO Strategies
        (   StrategyType,   NumConditionsNeeded   )
SELECT 'CSC_AI_WANT_' || Item, 1 FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO StrategyConditions
        (   StrategyType,   ConditionFunction,   StringValue   )
SELECT 'CSC_AI_WANT_' || Item, 'Call Lua Function', 'CSC_AI_WANT_' || Item FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO AiListTypes
        (   ListType   )
SELECT 'CSC_AI_WANT_' || Item FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO AiLists
        (   ListType,   System   )
SELECT 'CSC_AI_WANT_' || Item, System FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO Strategy_Priorities
        (   StrategyType,   ListType   )
SELECT 'CSC_AI_WANT_' || Item, 'CSC_AI_WANT_' || Item FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO AiFavoredItems
        (   ListType,   Item,   Favored,   Value   )
SELECT 'CSC_AI_WANT_' || Item, Item, 1, 0 FROM CSC_AI_LiteInvestmentTypes;

-- AI Lite protects the last visible local input with a finite private site
-- deduction. This catalogue is for non-Quarter districts with a legal
-- alternative. Quarter clues incorporate protection directly. A Workshop
-- city can also prepare a one-point deduction before capacity opens.
-- Wonders use a separate building-site evaluator.
CREATE TEMP TABLE CSC_AI_LiteGuardRules AS
WITH Clues(Kind, Clue, Argument) AS (
    SELECT 'TERRAIN', TerrainType, 'TerrainType' FROM Terrains UNION ALL
    SELECT 'FEATURE', FeatureType, 'FeatureType' FROM Features UNION ALL
    SELECT 'IMPROVEMENT', ImprovementType, 'ImprovementType' FROM Improvements UNION ALL
    SELECT 'DISTRICT', 'ANY_DISTRICT', NULL UNION ALL SELECT 'RIVER', 'RIVER', NULL
)
SELECT 'CSC_AI_GUARD_' || DistrictType || '__' || Clue AS Rule, DistrictType, Kind, Clue, Argument
FROM Districts CROSS JOIN Clues WHERE RequiresPlacement = 1
AND DistrictType NOT IN ('DISTRICT_CITY_CENTER', 'DISTRICT_WONDER')
AND DistrictType NOT IN (
    SELECT 'DISTRICT_CSC_' || QuarterKey || '_QUARTER' FROM CSC_QuarterMaterialAdjacencyConfig
);
INSERT INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_LiteGuardRules;
INSERT INTO Modifiers
        (   ModifierId,   ModifierType,   SubjectRequirementSetId   )
SELECT Rule, 'MODIFIER_CSC_VOC_' || Kind, Rule FROM CSC_AI_LiteGuardRules;
INSERT INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT Rule, 'DistrictType', DistrictType FROM CSC_AI_LiteGuardRules
UNION ALL SELECT Rule, 'YieldType', 'YIELD_CSC_AI_PLACEMENT' FROM CSC_AI_LiteGuardRules
UNION ALL SELECT Rule, 'Amount', -6 FROM CSC_AI_LiteGuardRules
UNION ALL SELECT Rule, 'Description', 'LOC_CSC_AI_PLACEMENT_NAME' FROM CSC_AI_LiteGuardRules
UNION ALL SELECT Rule, Argument, Clue FROM CSC_AI_LiteGuardRules WHERE Argument IS NOT NULL;
DROP TABLE CSC_AI_LiteGuardRules;

-- One local step towards a customer, e.g. Shrine before Temple. Include
-- unique variants of the parent, but never borrow a prerequisite from a
-- different district family. Lua verifies the actual adjacent trade and
-- asks the owning city which variant it can produce. Keep parents out of
-- LightInvestments so they cannot qualify as buyers or gain an empire-wide
-- preference, a Service or a closing bonus by virtue of this relationship.
-- Standalone also follows an established Stage 4 pair. Leave the Workshop
-- profile's supported stages unchanged. Reuse this set for prerequisites,
-- ordinary forecasts and closing grades so they cannot drift apart.
CREATE TEMP TABLE CSC_AI_PairedInvestments
    (
    BuildingType TEXT NOT NULL,
    DistrictType TEXT NOT NULL,
    Stage INTEGER NOT NULL,
    Role TEXT NOT NULL
    );
INSERT INTO CSC_AI_PairedInvestments
        (   BuildingType,   DistrictType,   Stage,   Role   )
SELECT BuildingType, DistrictType, Stage, Role FROM CSC_AI_LightInvestments
WHERE Stage IN (2, 3) OR (Stage = 4 AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 0));

CREATE TABLE CSC_AI_LiteBuyerSteps AS
WITH Parents AS (
    SELECT DISTINCT i.BuildingType AS Buyer, i.DistrictType, p.PrereqBuilding AS Parent
    FROM CSC_AI_PairedInvestments i JOIN BuildingPrereqs p ON p.Building = i.BuildingType
    WHERE i.Role = 'customer'
), Variants AS (
    SELECT Buyer, DistrictType, Parent FROM Parents
    UNION
    SELECT p.Buyer, p.DistrictType, r.CivUniqueBuildingType
    FROM Parents p JOIN BuildingReplaces r ON r.ReplacesBuildingType = p.Parent
)
SELECT DISTINCT v.Buyer, v.Parent
FROM Variants v JOIN Buildings b ON b.BuildingType = v.Parent
LEFT JOIN DistrictReplaces d ON d.CivUniqueDistrictType = v.DistrictType
LEFT JOIN DistrictReplaces h ON h.CivUniqueDistrictType = b.PrereqDistrict
WHERE COALESCE(d.ReplacesDistrictType, v.DistrictType) = COALESCE(h.ReplacesDistrictType, b.PrereqDistrict)
  AND b.IsWonder = 0 AND b.MustPurchase = 0;

-- The local forecast is a private yield read by Civ's building evaluator.
-- Up to two legal buildings receive 48 units each. A supplied exchange
-- can prepare its Stage 2 buyer while the Quarter is still a foundation.
-- Shared preparation can start on the completed side of a supplied pair.
-- Direct exchanges take priority over preparations. The paired Workshop
-- games used this amount on both sides so an absent buyer could compete
-- with a Mill. These units only inform valuation. Each building shares
-- one switch across all its transactions, so repeated demand cannot stack.
CREATE TEMP TABLE CSC_AI_LiteProducerRules AS
SELECT DISTINCT i.BuildingType AS BuildingType, 'CSC_AI_READY_' || i.BuildingType AS Rule, '48' AS Amount
FROM CSC_AI_PairedInvestments i
UNION
SELECT Parent, 'CSC_AI_READY_' || Parent, '48' FROM CSC_AI_LiteBuyerSteps;

INSERT INTO Requirements
        (   RequirementId,   RequirementType,   Inverse   )
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES', 0 FROM CSC_AI_LiteProducerRules
UNION ALL SELECT Rule || '_MISSING', 'REQUIREMENT_CITY_HAS_BUILDING', 1 FROM CSC_AI_LiteProducerRules
UNION ALL SELECT 'CSC_AI_READY_COMPUTER', 'REQUIREMENT_PLAYER_IS_HUMAN', 1;
INSERT INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT Rule, 'PropertyName', Rule FROM CSC_AI_LiteProducerRules
UNION ALL SELECT Rule, 'PropertyMinimum', '1' FROM CSC_AI_LiteProducerRules
UNION ALL SELECT Rule || '_MISSING', 'BuildingType', BuildingType FROM CSC_AI_LiteProducerRules
-- A pillaged building still satisfies HasBuilding. The inverse requirement
-- should stay open for a legal repair, then close when the building works
-- again. Only the mapped trading buildings qualify. A prerequisite such as
-- a Shrine keeps its ordinary missing-building test unless itself mapped.
UNION ALL SELECT DISTINCT 'CSC_AI_READY_' || BuildingType || '_MISSING', 'MustBeFunctioning', '1'
FROM CSC_AI_PairedInvestments WHERE Role IN ('producer', 'customer');
INSERT INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_LiteProducerRules;
INSERT INTO RequirementSetRequirements
        (   RequirementSetId,   RequirementId   )
SELECT Rule, Rule FROM CSC_AI_LiteProducerRules
UNION ALL SELECT Rule, Rule || '_MISSING' FROM CSC_AI_LiteProducerRules
UNION ALL SELECT Rule, 'CSC_AI_READY_COMPUTER' FROM CSC_AI_LiteProducerRules;
INSERT INTO Modifiers
        (   ModifierId,   ModifierType,   OwnerRequirementSetId   )
SELECT Rule, 'MODIFIER_BUILDING_YIELD_CHANGE', Rule FROM CSC_AI_LiteProducerRules;
INSERT INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT Rule, 'BuildingType', BuildingType FROM CSC_AI_LiteProducerRules
UNION ALL SELECT Rule, 'YieldType', 'YIELD_CSC_AI_PLACEMENT' FROM CSC_AI_LiteProducerRules
UNION ALL SELECT Rule, 'Amount', Amount FROM CSC_AI_LiteProducerRules;
-- Only Lua attaches these rules to an eligible city. The city center
-- property selects its building. The ownership requirement ends the
-- forecast immediately after construction or repair, before the next city review.
DROP TABLE CSC_AI_LiteProducerRules;

-- A property value of 2 marks the last missing or damaged trading building. A new
-- attachment shares the first rule's missing-building and original-AI
-- checks. Closing a trade adds 96 private units to the normal 48. The
-- game in turn decides whether to choose, purchase or build that item.
CREATE TEMP TABLE CSC_AI_LiteClosingRules AS
SELECT DISTINCT 'CSC_AI_CLOSE_' || i.BuildingType AS Rule,
                'CSC_AI_READY_' || i.BuildingType AS Existing, i.BuildingType AS BuildingType
FROM CSC_AI_PairedInvestments i
JOIN Modifiers m ON m.ModifierId = 'CSC_AI_READY_' || i.BuildingType;

-- The ordinary property uses 0 for off and 1 for a forecast. At 2 both
-- rules apply. The original missing-building and AI gates end the bonus
-- on completion or human takeover even between scheduled city reviews.
INSERT INTO Requirements
        (   RequirementId,   RequirementType   )
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_AI_LiteClosingRules;
INSERT INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT Rule, 'PropertyName', Existing FROM CSC_AI_LiteClosingRules
UNION ALL SELECT Rule, 'PropertyMinimum', '2' FROM CSC_AI_LiteClosingRules;
INSERT INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_LiteClosingRules;
INSERT INTO RequirementSetRequirements
        (   RequirementSetId,   RequirementId   )
SELECT Rule, Rule FROM CSC_AI_LiteClosingRules
UNION ALL SELECT Rule, Existing || '_MISSING' FROM CSC_AI_LiteClosingRules
UNION ALL SELECT Rule, 'CSC_AI_READY_COMPUTER' FROM CSC_AI_LiteClosingRules;
INSERT INTO Modifiers
        (   ModifierId,   ModifierType,   OwnerRequirementSetId   )
SELECT Rule, 'MODIFIER_BUILDING_YIELD_CHANGE', Rule FROM CSC_AI_LiteClosingRules;
INSERT INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT Rule, 'BuildingType', BuildingType FROM CSC_AI_LiteClosingRules
UNION ALL SELECT Rule, 'YieldType', 'YIELD_CSC_AI_PLACEMENT' FROM CSC_AI_LiteClosingRules
UNION ALL SELECT Rule, 'Amount', '96' FROM CSC_AI_LiteClosingRules;
DROP TABLE CSC_AI_LiteClosingRules;
DROP TABLE CSC_AI_PairedInvestments;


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

INSERT INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_GradedCustomerClues;
INSERT INTO Modifiers
        (   ModifierId,   ModifierType,   SubjectRequirementSetId   )
SELECT Rule, ModifierType, Rule FROM CSC_AI_GradedCustomerClues;
INSERT INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT G.Rule, A.Name, CASE WHEN A.Name = 'Amount' THEN G.Amount ELSE A.Value END
FROM CSC_AI_GradedCustomerClues G JOIN ModifierArguments A ON A.ModifierId = G.BaseRule;
DROP TABLE CSC_AI_GradedCustomerClues;

-- Customer placement guard. Keep the existing named gameplay partner
-- rows as the catalogue. After a single-count clue fails, Lua can
-- activate one threshold per customer. Civ divides Amount -1 by the
-- threshold after counting neighbors. The separate six-weight yield
-- prices a complete district pair without penalizing one neighbor.
-- A generic district count takes no TerrainType argument.
CREATE TEMP TABLE CSC_AI_LiteCustomerGuardThresholds AS
WITH Hosts(District) AS (
    SELECT DISTINCT DistrictType FROM District_Adjacencies
    WHERE YieldChangeId GLOB 'CSC_AI_CUSTOMER_*'
), Counts(TilesRequired) AS (VALUES (2), (3), (4), (5), (6))
SELECT 'CSC_AI_GUARD_' || District || '__' || TerrainType || '_AT_' || TilesRequired AS Rule,
       District, TerrainType, TilesRequired, 'MODIFIER_CSC_VOC_TERRAIN' AS ModifierType,
       'YIELD_CSC_AI_PLACEMENT' AS SiteYield
FROM Hosts CROSS JOIN Terrains CROSS JOIN Counts
UNION ALL
SELECT 'CSC_AI_GUARD_' || District || '__ANY_DISTRICT_AT_2',
       District, NULL, 2, 'MODIFIER_CSC_VOC_DISTRICT', 'YIELD_CSC_AI_CUSTOMER_SITE'
FROM Hosts WHERE EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 0);

INSERT INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_LiteCustomerGuardThresholds;
INSERT INTO Modifiers
        (   ModifierId,   ModifierType,   SubjectRequirementSetId   )
SELECT Rule, ModifierType, Rule FROM CSC_AI_LiteCustomerGuardThresholds;
INSERT INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT Rule, 'DistrictType', District FROM CSC_AI_LiteCustomerGuardThresholds
UNION ALL SELECT Rule, 'TerrainType', TerrainType FROM CSC_AI_LiteCustomerGuardThresholds WHERE TerrainType IS NOT NULL
UNION ALL SELECT Rule, 'TilesRequired', TilesRequired FROM CSC_AI_LiteCustomerGuardThresholds
UNION ALL SELECT Rule, 'YieldType', SiteYield FROM CSC_AI_LiteCustomerGuardThresholds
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

INSERT INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_LiteServiceSiteRules;
INSERT INTO Modifiers
        (   ModifierId,   ModifierType,   SubjectRequirementSetId   )
SELECT Rule, ModifierType, Rule FROM CSC_AI_LiteServiceSiteRules;
INSERT INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT s.Rule, a.Name, CASE WHEN a.Name = 'Amount' THEN s.Amount ELSE a.Value END
FROM CSC_AI_LiteServiceSiteRules s JOIN ModifierArguments a ON a.ModifierId = s.Source
UNION ALL SELECT Rule, 'TilesRequired', TilesRequired FROM CSC_AI_LiteServiceSiteRules WHERE TilesRequired > 1;

-- Stock terrain and feature descriptors for the bounded exact site search.
-- Their unit amounts keep native count rounding intact. A separate yield
-- prices the signed result at the weight that moved Dumbarton's Holy Site.
INSERT INTO Types
        (   Type,                           Kind   )
VALUES  (   'YIELD_CSC_AI_CUSTOMER_SITE',   'KIND_YIELD'   );

INSERT INTO Yields
        (   YieldType,   Name,   IconString,   OccupiedCityChange,   DefaultValue   )
SELECT 'YIELD_CSC_AI_CUSTOMER_SITE', Name, IconString, OccupiedCityChange, 6
FROM Yields WHERE YieldType = 'YIELD_CSC_AI_PLACEMENT';

INSERT INTO AiFavoredItems
        (   ListType,   Item,   Favored,   Value   )
SELECT ListType, 'YIELD_CSC_AI_CUSTOMER_SITE', Favored, Value
FROM AiFavoredItems WHERE ListType = 'DefaultYieldBias' AND Item = 'YIELD_CSC_AI_PLACEMENT';

-- A single complete pair can be the only way to distinguish a good site.
-- In Texcoco a weight of 18 moved the Hub where 12 did not. Raising Amount
-- instead paid half the offer to *one* neighbor. Keep both signs at one
-- and price the result after the game has counted whole pairs. Lite uses
-- the existing six-point yield for patterns that already give 2–3 units.
INSERT INTO Types
        (   Type,   Kind   )
SELECT 'YIELD_CSC_AI_SITE_PRIORITY', 'KIND_YIELD' FROM CSC_AI_LiteProfile WHERE Workshop = 0;

INSERT INTO Yields
        (   YieldType,   Name,   IconString,   OccupiedCityChange,   DefaultValue   )
SELECT 'YIELD_CSC_AI_SITE_PRIORITY', Name, IconString, OccupiedCityChange, 18
FROM Yields WHERE YieldType = 'YIELD_CSC_AI_PLACEMENT'
    AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 0);

INSERT INTO AiFavoredItems
        (   ListType,   Item,   Favored,   Value   )
SELECT ListType, 'YIELD_CSC_AI_SITE_PRIORITY', Favored, Value
FROM AiFavoredItems WHERE ListType = 'DefaultYieldBias' AND Item = 'YIELD_CSC_AI_PLACEMENT'
    AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 0);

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
     -- Long terrain runs can distinguish a threatened input from river
     -- alternatives in the same biome. Only the exact supplier guard
     -- uses five or six neighbors. Keep feature descriptors unchanged.
     Thresholds (TilesRequired) AS (VALUES (1), (2), (3), (4), (5), (6))
SELECT m.ModifierId AS Source,
       'CSC_AI_SERVICE_SITE_WEIGHTED_' || SUBSTR(m.ModifierId, 22, INSTR(SUBSTR(m.ModifierId, 22), '__') + 1)
           || Signs.Prefix || SUBSTR(m.ModifierId, 23 + INSTR(SUBSTR(m.ModifierId, 22), '__'))
           || '_AT_' || Thresholds.TilesRequired AS Rule,
       m.ModifierType AS ModifierType,
       Signs.Amount AS Amount,
       Thresholds.TilesRequired AS TilesRequired,
       'YIELD_CSC_AI_CUSTOMER_SITE' AS SiteYield
FROM Modifiers m CROSS JOIN Signs CROSS JOIN Thresholds
WHERE m.ModifierId GLOB 'CSC_AI_CUSTOMER_HINT_*' AND m.ModifierId NOT GLOB '*_PLUS_[23]'
    AND m.ModifierType IN ('MODIFIER_CSC_VOC_TERRAIN', 'MODIFIER_CSC_VOC_FEATURE')
    AND (Thresholds.TilesRequired <= 4 OR m.ModifierType = 'MODIFIER_CSC_VOC_TERRAIN')
    AND SUBSTR(m.ModifierId, 22, INSTR(SUBSTR(m.ModifierId, 22), '__') - 1) IN HostTypes
-- Reuse the ordinary signed vocabulary, including river, improvement
-- and district counts. Only actual Service hosts and their replacements
-- receive these extra definitions. Lua attaches only the chosen terms.
UNION ALL
SELECT s.Source, REPLACE(s.Rule, 'CSC_AI_SERVICE_SITE_', 'CSC_AI_SERVICE_SITE_PRIORITY_'),
       s.ModifierType, s.Amount, s.TilesRequired, 'YIELD_CSC_AI_SITE_PRIORITY'
FROM CSC_AI_LiteServiceSiteRules s
WHERE EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 0)
    AND SUBSTR(s.Source, 22, INSTR(SUBSTR(s.Source, 22), '__') - 1) IN HostTypes
UNION ALL
SELECT s.Source, REPLACE(s.Rule, 'CSC_AI_SERVICE_SITE_', 'CSC_AI_SERVICE_SITE_WEIGHTED_')
           || CASE WHEN s.TilesRequired = 1 THEN '_AT_1' ELSE '' END,
       s.ModifierType, s.Amount, s.TilesRequired, 'YIELD_CSC_AI_CUSTOMER_SITE'
FROM CSC_AI_LiteServiceSiteRules s
WHERE EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 0)
    AND s.ModifierType NOT IN ('MODIFIER_CSC_VOC_TERRAIN', 'MODIFIER_CSC_VOC_FEATURE')
    AND SUBSTR(s.Source, 22, INSTR(SUBSTR(s.Source, 22), '__') - 1) IN HostTypes;
DROP TABLE CSC_AI_LiteServiceSiteRules;

INSERT INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_WeightedServiceSiteRules;
INSERT INTO Modifiers
        (   ModifierId,   ModifierType,   SubjectRequirementSetId   )
SELECT Rule, ModifierType, Rule FROM CSC_AI_WeightedServiceSiteRules;
INSERT INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT s.Rule, a.Name, CASE a.Name
    WHEN 'Amount' THEN s.Amount
    WHEN 'YieldType' THEN s.SiteYield
    ELSE a.Value END
FROM CSC_AI_WeightedServiceSiteRules s JOIN ModifierArguments a ON a.ModifierId = s.Source
UNION ALL SELECT Rule, 'TilesRequired', TilesRequired
FROM CSC_AI_WeightedServiceSiteRules WHERE TilesRequired > 1;

DROP TABLE CSC_AI_WeightedServiceSiteRules;

-- Shared switches for customer advice and supplier protection.
-- Civ loads every Requirement before the first turn, even for modifiers
-- that Lua never attaches. One unique check per district / feature / price
-- took minutes on a modded map. Keep each modifier, its arguments and its
-- TEST_ALL set intact. Share the plot-property checks within those sets.
-- The Lua publisher reads the assigned codes, so it never has to reproduce
-- SQLite's row order. Negative codes identify guards. Others start at zero.
CREATE TABLE CSC_AI_LiteGateCodes (
    Rule TEXT PRIMARY KEY,
    Code INTEGER NOT NULL
);

CREATE TEMP TABLE CSC_LiteGateOrder (
    Ordinal INTEGER PRIMARY KEY,
    Rule TEXT NOT NULL,
    Host TEXT
);
INSERT INTO CSC_LiteGateOrder
        (   Rule   )
SELECT ModifierId FROM Modifiers
WHERE ModifierId GLOB 'CSC_AI_CUSTOMER_HINT_*' OR ModifierId GLOB 'CSC_AI_SERVICE_SITE_*'
ORDER BY ModifierId COLLATE BINARY;

INSERT INTO CSC_AI_LiteGateCodes
        (   Rule,   Code   )
SELECT Rule, Ordinal - 1 FROM CSC_LiteGateOrder;
DELETE FROM CSC_LiteGateOrder;

-- One guard per district in a city. Three decimal digits select a clue
-- within a block of 1,000. Use independent blocks for each host and any
-- overflow. A new Workshop district cannot borrow another district's clue.
INSERT INTO CSC_LiteGateOrder
        (   Rule,   Host   )
SELECT ModifierId, Value FROM ModifierArguments
WHERE ModifierId GLOB 'CSC_AI_GUARD_*' AND Name = 'DistrictType'
ORDER BY Value COLLATE BINARY, ModifierId COLLATE BINARY;

CREATE TEMP TABLE CSC_LiteGuardHosts (
    HostNumber INTEGER PRIMARY KEY,
    Host TEXT NOT NULL UNIQUE,
    FirstOrdinal INTEGER NOT NULL
);
INSERT INTO CSC_LiteGuardHosts
        (   Host,   FirstOrdinal   )
SELECT Host, MIN(Ordinal) FROM CSC_LiteGateOrder GROUP BY Host ORDER BY Host COLLATE BINARY;

INSERT INTO CSC_AI_LiteGateCodes
        (   Rule,   Code   )
SELECT Rule, -1 - (HostNumber - 1) * 1000 - (Ordinal - FirstOrdinal) % 1000
                - ((Ordinal - FirstOrdinal) / 1000) * 1000 * (SELECT COUNT(*) FROM CSC_LiteGuardHosts)
FROM CSC_LiteGateOrder JOIN CSC_LiteGuardHosts USING (Host);
DROP TABLE CSC_LiteGuardHosts;
DROP TABLE CSC_LiteGateOrder;

-- Generate the small shared dictionary first so that all foreign keys
-- already exist when we connect the sets. One block covers 94,249 rules.
CREATE TEMP TABLE CSC_LiteGateNames (Gate TEXT PRIMARY KEY);
INSERT INTO CSC_LiteGateNames
        (   Gate   )
WITH RECURSIVE N(I) AS (VALUES (0) UNION ALL SELECT I + 1 FROM N WHERE I < 306),
     Customers(Page) AS (SELECT DISTINCT Code / 94249 FROM CSC_AI_LiteGateCodes WHERE Code >= 0),
     Guards(Page) AS (SELECT DISTINCT (-1 - Code) / 1000 FROM CSC_AI_LiteGateCodes WHERE Code < 0)
SELECT 'CSC_AL_C' || Page || '_' || X.I || '_' || Y.I
FROM Customers CROSS JOIN N X CROSS JOIN N Y WHERE X.I < 8
UNION ALL
SELECT 'CSC_AL_G' || Page || '_' || X.I || '_' || Y.I
FROM Guards CROSS JOIN N X CROSS JOIN N Y WHERE X.I < 3 AND Y.I < 10;

INSERT INTO Requirements
        (   RequirementId,   RequirementType   )
SELECT Gate, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_LiteGateNames;
INSERT INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT Gate, 'PropertyName', Gate FROM CSC_LiteGateNames
UNION ALL SELECT Gate, 'PropertyMinimum', 1 FROM CSC_LiteGateNames;
DROP TABLE CSC_LiteGateNames;

-- Within each block of 307² customer rules, the code gives a line
-- y = intercept + slope * x modulo 307. The prime modulus means two
-- different lines meet at most once. Six pattern terms plus one ordinary
-- hint can therefore cover at most seven of an inactive rule's eight
-- points. Only the exact requested rules pass all eight checks. Larger
-- catalogues get additional independent blocks, without dropping clues.
-- Keep these coordinates in sync with changeGates in CSC_AI_Lite.lua.
INSERT INTO RequirementSetRequirements
        (   RequirementSetId,   RequirementId   )
WITH Positions(X) AS (VALUES (0), (1), (2), (3), (4), (5), (6), (7)),
     Digits(Position, Divisor) AS (VALUES (0, 1), (1, 10), (2, 100))
SELECT Rule, 'CSC_AL_C' || (Code / 94249) || '_' || X || '_' ||
             ((Code % 307 + (Code / 307 % 307) * X) % 307)
FROM CSC_AI_LiteGateCodes CROSS JOIN Positions WHERE Code >= 0
UNION ALL
SELECT Rule, 'CSC_AL_G' || ((-1 - Code) / 1000) || '_' || Position || '_' ||
             (((-1 - Code) / Divisor) % 10)
FROM CSC_AI_LiteGateCodes CROSS JOIN Digits WHERE Code < 0;

-- Offset the Workshop leader preferences for competing early buildings. The
-- native Buildings selector reads the sign of Favored. All cities can
-- receive this preference. Only a qualifying city gets a local forecast.
INSERT INTO AiListTypes
        (   ListType   )
VALUES  (   'CSC_AI_RH_FIRST_PRODUCERS'   );

INSERT INTO AiLists
        (   ListType,                      LeaderType,                 System   )
VALUES  (   'CSC_AI_RH_FIRST_PRODUCERS',   'TRAIT_LEADER_MAJOR_CIV',   'Buildings'   );

INSERT INTO AiFavoredItems
        (   ListType,   Item,   Favored,   Value   )
SELECT DISTINCT 'CSC_AI_RH_FIRST_PRODUCERS', BuildingType, 1, 0
FROM CSC_AI_LightInvestments
WHERE Role = 'producer' AND Stage = 2
    AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 1);

-- Restore an exchange missing one improvement (standalone, 3.2 and 13.1).
-- Use the same Quarter / improvement edges as normal Builder guidance,
-- including modded hosts. Each extra yield widens Civ's native evaluation
-- arrays even while idle. Keep a rule per edge but share the price.
-- Farms made up 387 of 438 requested job turns in the first audit.
-- Retain a separate strategy per industry for their 20-turn cooldown.
CREATE TABLE CSC_AI_RecoverJobs AS
WITH Jobs AS (
    SELECT DISTINCT a.ID AS Origin, a.AdjacentDistrict AS Host, i.ImprovementType AS Job,
        CASE WHEN i.ImprovementType = 'IMPROVEMENT_FARM' THEN s.QuarterKey || '__' ELSE '' END
            || i.ImprovementType AS RequestKey
    FROM CSC_AI_LightSupply s
    JOIN Improvement_Adjacencies i ON i.ImprovementType = s.ImprovementType
    JOIN Adjacency_YieldChanges a ON a.ID = i.YieldChangeId
        AND a.AdjacentDistrict = 'DISTRICT_CSC_' || s.QuarterKey || '_QUARTER'
    WHERE a.ID GLOB 'CSC_AI_SUPPLY_JOB_*'
        AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 0)
)
SELECT Origin, Host, Job,
    -- A job legal on bare terrain or features gets its own price. Raising
    -- a Pasture should never raise every ordinary Farm or Mine as well.
    -- Resource-only jobs can also help another eligible deposit while
    -- active. Lua still requests the price for a real local exchange.
    'YIELD_CSC_AI_RECOVER_' || CASE
        WHEN EXISTS (SELECT 1 FROM Improvement_ValidResources r WHERE r.ImprovementType = Jobs.Job)
            AND NOT EXISTS (SELECT 1 FROM Improvement_ValidTerrains t WHERE t.ImprovementType = Jobs.Job)
            AND NOT EXISTS (SELECT 1 FROM Improvement_ValidFeatures f WHERE f.ImprovementType = Jobs.Job)
        THEN 'RESOURCE_ONLY' ELSE Job END AS Signal,
    'CSC_AI_RECOVER_' || RequestKey AS Strategy,
    'CSC_AI_RECOVER_BIAS_' || RequestKey AS Bias
FROM Jobs;

CREATE TEMP TABLE CSC_RecoverySignals AS
SELECT DISTINCT Signal, Strategy, Bias FROM CSC_AI_RecoverJobs ORDER BY Signal, Strategy;

INSERT INTO Types
        (   Type,   Kind   )
SELECT DISTINCT Signal, 'KIND_YIELD' FROM CSC_RecoverySignals
UNION ALL SELECT Strategy, 'KIND_VICTORY_STRATEGY' FROM CSC_RecoverySignals;

INSERT INTO Yields
        (   YieldType,   Name,   IconString,   OccupiedCityChange,   DefaultValue   )
SELECT DISTINCT Signal, 'LOC_CSC_AI_PLACEMENT_NAME', '', 0, 1 FROM CSC_RecoverySignals;

-- Four extra private units moved Buhen's repair ahead of a Solar Farm.
-- Lua checks the actual Service unlock. Keeping this yield distinct from
-- the standing retention edge lets the AI withdraw the extra weight alone.
INSERT INTO Adjacency_YieldChanges
        (   ID,   Description,   YieldType,   YieldChange,   TilesRequired,   AdjacentDistrict   )
SELECT 'CSC_EXTRA_' || Origin, 'LOC_CSC_AI_PLACEMENT_NAME', Signal, 4, 1, Host
FROM CSC_AI_RecoverJobs ORDER BY Origin;

INSERT INTO Improvement_Adjacencies
        (   ImprovementType,   YieldChangeId   )
SELECT Job, 'CSC_EXTRA_' || Origin FROM CSC_AI_RecoverJobs ORDER BY Origin;

INSERT INTO Strategies
        (   StrategyType,   NumConditionsNeeded   )
SELECT Strategy, 1 FROM CSC_RecoverySignals;

INSERT INTO StrategyConditions
        (   StrategyType,   ConditionFunction,   StringValue,   ThresholdValue,   Forbidden,   Exclusive   )
SELECT Strategy, 'Call Lua Function', Strategy, 1, 0, 0 FROM CSC_RecoverySignals
UNION ALL SELECT Strategy, 'Call Lua Function', Strategy, 101, 1, 1 FROM CSC_RecoverySignals;

INSERT INTO AiListTypes
        (   ListType   )
SELECT Bias FROM CSC_RecoverySignals;

INSERT INTO AiLists
        (   ListType,   System   )
SELECT Bias, 'Yields' FROM CSC_RecoverySignals;

INSERT INTO Strategy_Priorities
        (   StrategyType,   ListType   )
SELECT Strategy, Bias FROM CSC_RecoverySignals;

-- Cancel the default, then restore the normal private placement weight
-- (100 + 25) during recovery. The yield has no spendable counterpart.
INSERT INTO AiFavoredItems
        (   ListType,   Item,   Favored,   Value   )
SELECT DISTINCT 'DefaultYieldBias', Signal, 0, -100 FROM CSC_RecoverySignals
UNION ALL SELECT Bias, Signal, 0, 125 FROM CSC_RecoverySignals;

DROP TABLE CSC_RecoverySignals;

-- Service research (standalone Lite, Problems 6.1 / 9.1 / 12.1).
-- Read the activation gates, including benefits without a scalar yield
-- (e.g. healing). Each anchor ties a producer to one recipient. The owner's
-- "at least one of these districts" test is witnessed by that same recipient.
-- Following that collection would incorrectly require all alternative venues.
CREATE TEMP TABLE CSC_UnlockArgs AS
WITH RECURSIVE Gates(Root, Side, Gate, Minimum) AS (
    SELECT m.ModifierId, side.Name,
        CASE side.Name WHEN 'owner' THEN m.OwnerRequirementSetId ELSE m.SubjectRequirementSetId END, 1
    FROM CSC_AbilityAttachModifiers a
    JOIN Modifiers m ON m.ModifierId = a.ModifierId
    CROSS JOIN (SELECT 'owner' AS Name UNION ALL SELECT 'buyer') side
    WHERE a.AbilityIconTarget GLOB 'BUILDING_CSC_*_STAGE_[234]_SERVICE*'
        AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 0)
    UNION
    SELECT g.Root, g.Side, child.Value, COALESCE(CAST(n.Value AS INTEGER), g.Minimum)
    FROM Gates g
    JOIN RequirementSetRequirements r ON r.RequirementSetId = g.Gate
    JOIN RequirementArguments child ON child.RequirementId = r.RequirementId AND child.Name = 'RequirementSetId'
    LEFT JOIN RequirementArguments n ON n.RequirementId = r.RequirementId AND n.Name = 'Count'
    LEFT JOIN RequirementArguments c ON c.RequirementId = r.RequirementId AND c.Name = 'CollectionType'
    WHERE c.Value IS NULL OR c.Value = 'COLLECTION_PLAYER_IMPROVEMENTS'
)
SELECT g.Root, g.Side, g.Minimum, a.Name, a.Value
FROM Gates g
JOIN RequirementSetRequirements r ON r.RequirementSetId = g.Gate
JOIN RequirementArguments a ON a.RequirementId = r.RequirementId;

-- One row per authored link. Only accept an unambiguous single research
-- gate and receiver. Unique replacements are resolved on the actual plot.
CREATE TABLE CSC_AI_ServiceResearch
    (
    Service TEXT NOT NULL,
    Producer TEXT NOT NULL,
    Topic TEXT NOT NULL,
    Customer TEXT NOT NULL,
    BaseCount INTEGER NOT NULL,
    SpecCount INTEGER NOT NULL,
    PRIMARY KEY (Service, Producer, Customer, Topic)
    );

INSERT INTO CSC_AI_ServiceResearch
        (   Service,   Producer,   Topic,   Customer,   BaseCount,   SpecCount   )
SELECT DISTINCT a.AbilityIconTarget, b.BuildingType,
    MAX(COALESCE(c.CivicType, t.TechnologyType)) AS Topic,
    MAX(COALESCE(buyer.BuildingType, w.HostType)) AS Customer,
    MAX(CASE WHEN x.Name = 'Tag' AND x.Value = 'CLASS_CSC_' || f.QuarterKey || '_BASE' THEN x.Minimum END) AS BaseCount,
    MAX(CASE WHEN x.Name = 'Tag' AND x.Value = 'CLASS_CSC_' || f.QuarterKey || '_SPEC' THEN x.Minimum ELSE 0 END) AS SpecCount
FROM CSC_UnlockArgs x
JOIN CSC_AbilityAttachModifiers a ON a.ModifierId = x.Root
JOIN BuildingModifiers b ON b.ModifierId = x.Root
JOIN CSC_QuarterFlowBuildings f ON f.BuildingType = b.BuildingType
LEFT JOIN Civics c ON x.Side = 'owner' AND x.Name = 'CivicType' AND c.CivicType = x.Value
LEFT JOIN Technologies t ON x.Side = 'owner' AND x.Name IN ('TechType', 'TechnologyType') AND t.TechnologyType = x.Value
LEFT JOIN Buildings buyer ON x.Side = 'buyer' AND x.Name = 'BuildingType' AND buyer.BuildingType = x.Value
LEFT JOIN CSC_QuarterWonderServices w ON x.Side = 'buyer' AND x.Name = 'PropertyName' AND w.ActivationProperty = x.Value
GROUP BY x.Root, b.BuildingType
HAVING COUNT(DISTINCT COALESCE(c.CivicType, t.TechnologyType)) = 1
    AND COUNT(DISTINCT COALESCE(buyer.BuildingType, w.HostType)) = 1 AND BaseCount > 0;
DROP TABLE CSC_UnlockArgs;

-- Civ reads a topic's attached yield when comparing research. The
-- economic gate requires a civic AND its inverse, so it can never pay out.
-- Keep a separate forecast and two readiness strategies for each topic.
CREATE TEMP TABLE CSC_UnlockTopics AS
SELECT DISTINCT Topic, 'YIELD_CSC_AI_UNLOCK_' || Topic AS Signal, 'MOD_CSC_AI_UNLOCK_' || Topic AS Forecast,
    MIN(400, MAX(64, CAST(COALESCE(c.Cost, t.Cost) / 2 AS INTEGER))) AS Weight
FROM CSC_AI_ServiceResearch
LEFT JOIN Civics c ON c.CivicType = Topic
LEFT JOIN Technologies t ON t.TechnologyType = Topic
ORDER BY Topic;

-- A registered yield adds work to ordinary turns, even at zero weight.
-- Let two distant unlocks share that column. Keep their strategy IDs
-- independent so a recent stop on one never delays the other. The AI
-- looks ahead, often quoting Medieval Faires while Feudalism is pending.
-- Require at least four steps on the SHORTEST path in the loaded tree.
-- This left six columns for nine topics in the three-Quarter tests.
-- Keep the two trees separate. Both can receive quotes on the same turn.
CREATE TEMP TABLE CSC_ResearchPairs AS
WITH RECURSIVE
Edges(Child, Parent) AS (
    SELECT Civic, PrereqCivic FROM CivicPrereqs
    UNION SELECT Technology, PrereqTech FROM TechnologyPrereqs
),
Reach(Later, Earlier, Steps) AS (
    SELECT Topic, Parent, 1 FROM CSC_UnlockTopics JOIN Edges ON Child = Topic
    UNION
    -- Saturate at four. UNION then terminates even on a modded cycle.
    SELECT Later, Parent, MIN(4, Steps + 1) FROM Reach JOIN Edges ON Child = Earlier
),
Distant AS (
    SELECT Later, Earlier FROM Reach JOIN CSC_UnlockTopics ON Topic = Earlier
    GROUP BY Later, Earlier HAVING MIN(Steps) = 4
),
-- Pair endpoints only. Reject three-way chains and choose by stable
-- topic name when multiple endpoints could share a column.
Choices AS (
    SELECT Earlier, MIN(Later) AS Later FROM Distant d
    WHERE NOT EXISTS (SELECT 1 FROM Distant x WHERE x.Later = d.Earlier OR x.Earlier = d.Later)
    GROUP BY Earlier
)
SELECT MIN(Earlier) AS Earlier, Later FROM Choices GROUP BY Later;

UPDATE CSC_UnlockTopics
SET Signal = 'YIELD_CSC_AI_UNLOCK_' || (SELECT Earlier FROM CSC_ResearchPairs WHERE Later = Topic)
WHERE Topic IN (SELECT Later FROM CSC_ResearchPairs);
DROP TABLE CSC_ResearchPairs;

INSERT INTO Requirements
        (   RequirementId,   RequirementType,   Inverse   )
SELECT  'REQ_CSC_AI_UNLOCK_HAS',            'REQUIREMENT_PLAYER_HAS_CIVIC',  0 WHERE EXISTS (SELECT 1 FROM CSC_UnlockTopics)
UNION ALL SELECT 'REQ_CSC_AI_UNLOCK_LACKS', 'REQUIREMENT_PLAYER_HAS_CIVIC',  1 WHERE EXISTS (SELECT 1 FROM CSC_UnlockTopics);

INSERT INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT RequirementId, 'CivicType', 'CIVIC_FUTURE_CIVIC'
FROM Requirements WHERE RequirementId IN ('REQ_CSC_AI_UNLOCK_HAS', 'REQ_CSC_AI_UNLOCK_LACKS');

INSERT INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT 'REQSET_CSC_AI_UNLOCK_NEVER', 'REQUIREMENTSET_TEST_ALL' WHERE EXISTS (SELECT 1 FROM CSC_UnlockTopics);

INSERT INTO RequirementSetRequirements
        (   RequirementSetId,   RequirementId   )
SELECT 'REQSET_CSC_AI_UNLOCK_NEVER', RequirementId
FROM Requirements WHERE RequirementId IN ('REQ_CSC_AI_UNLOCK_HAS', 'REQ_CSC_AI_UNLOCK_LACKS');

INSERT INTO Types
        (   Type,   Kind   )
SELECT DISTINCT Signal, 'KIND_YIELD' FROM CSC_UnlockTopics;

INSERT INTO Yields
        (   YieldType,   Name,   IconString,   OccupiedCityChange,   DefaultValue   )
SELECT DISTINCT Signal, 'LOC_CSC_AI_PLACEMENT_NAME', '', 0, 1 FROM CSC_UnlockTopics;

INSERT INTO Modifiers
        (   ModifierId,   ModifierType,   SubjectRequirementSetId   )
SELECT Forecast, 'MODIFIER_PLAYER_CAPITAL_CITY_ADJUST_CITY_YIELD_CHANGE', 'REQSET_CSC_AI_UNLOCK_NEVER'
FROM CSC_UnlockTopics;

-- Private forecast units per ready link. Use half the authored base cost
-- as a scale across eras, with a floor for cheap gates and a ceiling for
-- expensive ones. In the two-theater replay 100 per link bought 3,858
-- civic points together, short of the 11-13k post-government leaders.
-- Civ applies its own priority and timing weights to the forecast.
INSERT INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT Forecast, 'YieldType', Signal FROM CSC_UnlockTopics
UNION ALL SELECT Forecast, 'Amount', Weight FROM CSC_UnlockTopics;

INSERT INTO CivicModifiers
        (   CivicType,   ModifierId   )
SELECT Topic, Forecast FROM CSC_UnlockTopics JOIN Civics ON CivicType = Topic;

INSERT INTO TechnologyModifiers
        (   TechnologyType,   ModifierId   )
SELECT Topic, Forecast FROM CSC_UnlockTopics JOIN Technologies ON TechnologyType = Topic;

-- Cancel the default weight once per yield. Each topic's Lua callback
-- restores 100% for a ready exchange and another 100% for multiple links.
-- 101/102 ask for the inverse condition. If the AI ever quotes both ends
-- of a pair together, the same weight can influence both forecasts.
CREATE TEMP TABLE CSC_UnlockBands AS
SELECT Topic, Signal, Links, 'CSC_AI_UNLOCK_' || Topic || '_' || Links AS Strategy,
    'CSC_AI_UNLOCK_BIAS_' || Topic || '_' || Links AS Bias
FROM CSC_UnlockTopics CROSS JOIN (SELECT 1 AS Links UNION ALL SELECT 2);

INSERT INTO Types
        (   Type,   Kind   )
SELECT Strategy, 'KIND_VICTORY_STRATEGY' FROM CSC_UnlockBands;

INSERT INTO Strategies
        (   StrategyType,   NumConditionsNeeded   )
SELECT Strategy, 1 FROM CSC_UnlockBands;

INSERT INTO StrategyConditions
        (   StrategyType,   ConditionFunction,   StringValue,   ThresholdValue,   Forbidden,   Exclusive   )
SELECT Strategy, 'Call Lua Function', 'CSC_LiteResearch_' || Topic, Links, 0, 0 FROM CSC_UnlockBands
UNION ALL SELECT Strategy, 'Call Lua Function', 'CSC_LiteResearch_' || Topic, 100 + Links, 1, 1 FROM CSC_UnlockBands;

INSERT INTO AiListTypes
        (   ListType   )
SELECT Bias FROM CSC_UnlockBands;

INSERT INTO AiLists
        (   ListType,   System   )
SELECT Bias, 'Yields' FROM CSC_UnlockBands;

INSERT INTO Strategy_Priorities
        (   StrategyType,   ListType   )
SELECT Strategy, Bias FROM CSC_UnlockBands;

INSERT INTO AiFavoredItems
        (   ListType,   Item,   Favored,   Value   )
SELECT DISTINCT 'DefaultYieldBias', Signal, 0, -100 FROM CSC_UnlockTopics
UNION ALL SELECT Bias, Signal, 0, 100 FROM CSC_UnlockBands;

DROP TABLE CSC_UnlockBands;
DROP TABLE CSC_UnlockTopics;
