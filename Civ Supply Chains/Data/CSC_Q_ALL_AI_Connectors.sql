-- Stock AI reads these district/site and Builder preferences with or without
-- CE. Load at 800011, after optional resource removals and CSC's late
-- reconciliation of improvements that can supply each transaction. The
-- advanced single-player planner can also supply site-specific economic bids.
--
-- The private yield gives a customer district a co-location signal. It
-- grants no ordinary currency conversion. The yield itself is global, so its
-- effects on automatic human allocation still need separate qualification.
INSERT OR IGNORE INTO Types
        (   Type,                       Kind   )
VALUES  (   'YIELD_CSC_AI_PLACEMENT',   'KIND_YIELD'   );

INSERT OR IGNORE INTO Yields
        (   YieldType,                  Name,                          IconString,   OccupiedCityChange,   DefaultValue   )
VALUES  (   'YIELD_CSC_AI_PLACEMENT',   'LOC_CSC_AI_PLACEMENT_NAME',   '',           0,                    1   );

-- 25 is a +25% native yield-weight bias, not 25 score points or a Q8 bid.
INSERT INTO AiFavoredItems
        (   ListType,   Item,   Favored,   Value   )
SELECT 'DefaultYieldBias', 'YIELD_CSC_AI_PLACEMENT', 0, 25
WHERE NOT EXISTS (
    SELECT 1 FROM AiFavoredItems
    WHERE ListType = 'DefaultYieldBias' AND Item = 'YIELD_CSC_AI_PLACEMENT'
);

CREATE TEMP TABLE CSC_AI_CustomerEdges (
    Customer TEXT NOT NULL,
    Quarter TEXT NOT NULL,
    PRIMARY KEY (Customer, Quarter)
);

-- Derive partner districts from the gameplay transaction definitions below.
-- The ordinary customer catalogue covers the fixed transactions; population-
-- scaled Stage3 transactions have their own gameplay registry and must also
-- participate. Neither registry is copied into a separately maintained AI map.
-- One signal per district/Quarter edge avoids
-- stacking +1 for every building stage. City Centers are settlement decisions;
-- Wonder placement has its own native consumer and is not covered by this row.
-- Existing future-footprint Lua guidance remains separate, with no yield from
-- an unbuilt customer in the Quarter economic ledger.
INSERT OR IGNORE INTO CSC_AI_CustomerEdges
        (   Customer,   Quarter   )
SELECT m.DistrictType, q.DistrictType
FROM CSC_QuarterCustomerBuildings m
JOIN Districts q ON q.DistrictType = 'DISTRICT_CSC_' || m.QuarterKey || '_QUARTER'
WHERE m.ProducerStage BETWEEN 2 AND 4
AND m.DistrictType NOT IN ('DISTRICT_CITY_CENTER', 'DISTRICT_WONDER');

-- Population-scaled sales (for example Bakery -> Market) are intentionally
-- absent from CSC_QuarterCustomerBuildings. Omitting this registry silently
-- removed the Commercial Hub and Holy Site incentives after that migration.
-- Use the defined seller/recipient districts, including future Quarters and
-- optional mod rows. The primary key merges overlap with other stages.
INSERT OR IGNORE INTO CSC_AI_CustomerEdges
        (   Customer,   Quarter   )
SELECT m.CustomerDistrictType, m.SellerDistrictType
FROM CSC_Stage3CustomerTransactions m
JOIN Districts q ON q.DistrictType = m.SellerDistrictType
JOIN Districts customer ON customer.DistrictType = m.CustomerDistrictType
WHERE m.CustomerDistrictType NOT IN ('DISTRICT_CITY_CENTER', 'DISTRICT_WONDER');

-- Gameplay sales tags also describe spatial customers without a specific
-- building transaction (for example City Lights urban districts). Derive the
-- Quarter key from its standard gameplay district name, so a new Quarter or
-- tag-only partner requires no parallel AI list. substr strips the13-character
-- DISTRICT_CSC_ prefix and8-character _QUARTER suffix. Only loaded districts enter;
-- missing optional-mod types therefore create no dangling native rules.
-- Providers use the reverse flow direction but share this co-location signal.
-- Their overlap with sales and transaction rows merges at the edge primary key.
INSERT OR IGNORE INTO CSC_AI_CustomerEdges
        (   Customer,   Quarter   )
SELECT t.Type, q.DistrictType
FROM Districts q
JOIN TypeTags t ON t.Tag IN (
    'CLASS_CSC_' || substr(q.DistrictType, 14, length(q.DistrictType) - 21) || '_SALES',
    'CLASS_CSC_' || substr(q.DistrictType, 14, length(q.DistrictType) - 21) || '_GOODS_PROVIDER'
)
JOIN Districts partner ON partner.DistrictType = t.Type
WHERE q.DistrictType GLOB 'DISTRICT_CSC_*_QUARTER'
AND t.Type NOT IN ('DISTRICT_CITY_CENTER', 'DISTRICT_WONDER');

INSERT OR IGNORE INTO CSC_AI_CustomerEdges
        (   Customer,   Quarter   )
SELECT r.CivUniqueDistrictType, e.Quarter
FROM CSC_AI_CustomerEdges e
JOIN DistrictReplaces r ON r.ReplacesDistrictType = e.Customer;

-- Attach +1 private yield per adjacent mapped Quarter to the partner
-- district's score input. Only the advanced planner can quote the loss of
-- an exact supplier here. The lightweight run measures how often Civ
-- covers the last supplier when offered this co-location incentive.
-- AI-C168 isolates this SQL link after a saved-world load: it changes the
-- native final Harbor values and competing Water Entertainment values on
-- the same footprints. It is therefore not a fixed, purely additive bid;
-- native forecasts and alternative-land valuation still process the input.
-- SQL rows alone prove loading, not consumption or a changed choice. The
-- earlier Harbor case retains its Theater winner. The matched Commercial Hub
-- replay (16 November) switches to the adjacent site with the default +1;
-- increasing to +4/+8 raises its value but does not improve that site choice.
INSERT OR IGNORE INTO Adjacency_YieldChanges
        (   ID,   Description,   YieldType,   YieldChange,   TilesRequired,   AdjacentDistrict   )
SELECT
    'CSC_AI_CUSTOMER_' || Customer || '__' || Quarter,
    'LOC_CSC_AI_PLACEMENT_NAME',
    'YIELD_CSC_AI_PLACEMENT',
    1,
    1,
    Quarter
FROM CSC_AI_CustomerEdges;

INSERT OR IGNORE INTO District_Adjacencies
        (   DistrictType,   YieldChangeId   )
SELECT Customer, 'CSC_AI_CUSTOMER_' || Customer || '__' || Quarter
FROM CSC_AI_CustomerEdges;

-- The customer may already be standing when Civ first considers a Quarter.
-- Give the Quarter one location cue on that side as well. Each posted rule
-- describes one real partner family or loaded replacement. City Centers and
-- generic Wonder tiles are excluded by the edge table above. This modest
-- private yield does not assume a completed buyer, supplier or Service.
INSERT OR IGNORE INTO Adjacency_YieldChanges
        (   ID,   Description,   YieldType,   YieldChange,   TilesRequired,   AdjacentDistrict   )
SELECT  'CSC_AI_QUARTER_' || Quarter || '__' || Customer,
        'LOC_CSC_AI_PLACEMENT_NAME', 'YIELD_CSC_AI_PLACEMENT', 1, 1, Customer
FROM CSC_AI_CustomerEdges;

INSERT OR IGNORE INTO District_Adjacencies
        (   DistrictType,   YieldChangeId   )
SELECT  Quarter, 'CSC_AI_QUARTER_' || Quarter || '__' || Customer
FROM CSC_AI_CustomerEdges;

DROP TABLE CSC_AI_CustomerEdges;

-- The stock adjacency reader can recognize a neighboring improvement, but
-- cannot match our resource tags at a hypothetical district site. Prefer
-- improvement families that frequently work this Quarter's materials. Read
-- the actual resource/improvement mappings after optional mods have loaded.
-- Each family gets at most one signal even when it serves both material classes.
CREATE TEMP TABLE CSC_AI_MaterialSites AS
WITH MaterialKinds AS (
    SELECT DISTINCT m.QuarterKey, t.Type AS ResourceType,
           CASE WHEN m.SourceTag = 'CLASS_CSC_' || m.QuarterKey || '_BASE' THEN 1 ELSE 0 END AS IsBase
    FROM CSC_QuarterMaterialAdjacencyConfig m
    JOIN TypeTags t ON t.Tag = m.SourceTag
    WHERE m.SourceFilter = '' AND m.AdjacencyType = 'FROM_RINGS_TYPETAG_RESOURCE'
      AND m.SourceTag IN ('CLASS_CSC_' || m.QuarterKey || '_BASE', 'CLASS_CSC_' || m.QuarterKey || '_SPEC')
), Families AS (
    SELECT ImprovementType, COUNT(DISTINCT ResourceType) AS ResourceCount
    FROM Improvement_ValidResources
    GROUP BY ImprovementType
)
SELECT q.DistrictType AS Quarter, i.ImprovementType AS Improvement,
       CASE WHEN EXISTS (SELECT 1 FROM Improvement_ValidTerrains v WHERE v.ImprovementType = i.ImprovementType)
              OR EXISTS (SELECT 1 FROM Improvement_ValidFeatures v WHERE v.ImprovementType = i.ImprovementType)
            THEN 2 ELSE 1 END AS TilesRequired
FROM MaterialKinds m
JOIN Districts q ON q.DistrictType = 'DISTRICT_CSC_' || m.QuarterKey || '_QUARTER'
JOIN Improvement_ValidResources v ON v.ResourceType = m.ResourceType
JOIN Improvements i ON i.ImprovementType = v.ImprovementType
JOIN Families f ON f.ImprovementType = v.ImprovementType
WHERE i.Buildable = 1 AND i.Workable = 1
GROUP BY q.DistrictType, i.ImprovementType, f.ResourceCount
-- These are tuning thresholds on resource TYPES, not estimates of map
-- abundance. At least one Base must fit. One third Base admits Pastures;
-- one half Base or Spec combined admits a Bakers plantation. Farms can
-- stand on bare terrain, so they require a pair before awarding one point.
HAVING COUNT(DISTINCT CASE WHEN m.IsBase = 1 THEN m.ResourceType END) > 0
   AND (3 * COUNT(DISTINCT CASE WHEN m.IsBase = 1 THEN m.ResourceType END) >= f.ResourceCount
        OR 2 * COUNT(DISTINCT m.ResourceType) >= f.ResourceCount);

INSERT OR IGNORE INTO Adjacency_YieldChanges
        (   ID,   Description,   YieldType,   YieldChange,   TilesRequired,   AdjacentImprovement   )
SELECT 'CSC_AI_SUPPLIER_' || Quarter || '__' || Improvement,
       'LOC_CSC_AI_PLACEMENT_NAME', 'YIELD_CSC_AI_PLACEMENT', 1, TilesRequired, Improvement
FROM CSC_AI_MaterialSites;

INSERT OR IGNORE INTO District_Adjacencies
        (   DistrictType,   YieldChangeId   )
SELECT Quarter, 'CSC_AI_SUPPLIER_' || Quarter || '__' || Improvement
FROM CSC_AI_MaterialSites;

DROP TABLE CSC_AI_MaterialSites;

-- Before a Builder arrives, Civ can score the class of a neighboring raw
-- resource. Use each Quarter's actual Base tags to decide which classes
-- are informative. The private award enters the ordinary district-site
-- comparison and scales with the number of matching neighbors. On the two
-- Continental benchmark maps this improved supplied Bakers placements.
-- Tailors receive a weaker cue because most bonus resources cannot feed them.
CREATE TEMP TABLE CSC_AI_UndevelopedMaterialClasses AS
WITH Base AS (
    SELECT DISTINCT m.QuarterKey, r.ResourceType, r.ResourceClassType
    FROM CSC_QuarterMaterialAdjacencyConfig m
    JOIN TypeTags t ON t.Tag = m.SourceTag
    JOIN Resources r ON r.ResourceType = t.Type
    WHERE m.SourceFilter = '' AND m.AdjacencyType = 'FROM_RINGS_TYPETAG_RESOURCE'
      AND m.SourceTag = 'CLASS_CSC_' || m.QuarterKey || '_BASE'
), ClassSizes AS (
    SELECT ResourceClassType, COUNT(*) AS ClassSize
    FROM Resources GROUP BY ResourceClassType
), QuarterSizes AS (
    SELECT QuarterKey, COUNT(*) AS BaseSize
    FROM Base GROUP BY QuarterKey
)
SELECT q.DistrictType AS Quarter, b.ResourceClassType AS Class,
       CASE WHEN 2 * COUNT(*) >= c.ClassSize THEN 2 ELSE 1 END AS Amount
FROM Base b
JOIN Districts q ON q.DistrictType = 'DISTRICT_CSC_' || b.QuarterKey || '_QUARTER'
JOIN ClassSizes c ON c.ResourceClassType = b.ResourceClassType
JOIN QuarterSizes s ON s.QuarterKey = b.QuarterKey
GROUP BY q.DistrictType, b.ResourceClassType, c.ClassSize, s.BaseSize
-- A broad class is a useful proxy only if it contains multiple mapped Base
-- types and covers at least half the Quarter's Base catalogue. A minimum
-- one-in-six class share admits Flax/Sheep for Tailors on the standalone
-- map while rejecting the luxury class for a single Cotton mapping. These
-- fractions describe eligible resource types, not actual world abundance.
HAVING COUNT(*) >= 2 AND 2 * COUNT(*) >= s.BaseSize AND 6 * COUNT(*) >= c.ClassSize;

INSERT OR IGNORE INTO Adjacency_YieldChanges
        (   ID,   Description,   YieldType,   YieldChange,   TilesRequired,   AdjacentResourceClass   )
SELECT 'CSC_AI_DEPOSIT_' || Quarter || '__' || Class, 'LOC_CSC_AI_PLACEMENT_NAME',
       'YIELD_CSC_AI_PLACEMENT', Amount, 1, Class
FROM CSC_AI_UndevelopedMaterialClasses ORDER BY Quarter, Class;

INSERT OR IGNORE INTO District_Adjacencies
        (   DistrictType,   YieldChangeId   )
SELECT Quarter, 'CSC_AI_DEPOSIT_' || Quarter || '__' || Class
FROM CSC_AI_UndevelopedMaterialClasses ORDER BY Quarter, Class;

DROP TABLE CSC_AI_UndevelopedMaterialClasses;

-- Add 10 to the Builder unit request priority if no other rule already
-- specifies it. This affects recruitment. The Lua supplier bid affects the
-- improvement job, and Civ still assigns the worker and routes it.
INSERT INTO AiFavoredItems
        (   ListType,   Item,   Favored,   Value   )
SELECT 'UnitPriorityBoosts', 'UNIT_BUILDER', 1, 10
WHERE EXISTS (SELECT 1 FROM AiLists WHERE ListType = 'UnitPriorityBoosts' AND System = 'Units')
AND NOT EXISTS (
    SELECT 1 FROM AiFavoredItems WHERE ListType = 'UnitPriorityBoosts' AND Item = 'UNIT_BUILDER'
);

-- On stock XP2, the two Build Unit nodes in Build City Improvement leave
-- Required City unbound. BuildFromCityNode already defaults to -1 when
-- reading that input. Keep any explicit city binding chosen by another mod.

-- Experimental stock city adjacency. The lightweight city review opens one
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
-- Trial-only positive partner to no_base_city_rules.sql. The driver supplies
-- one private-yield weight for the replay. Each city attaches at most one
-- of these independently gated terrain records for each missing Quarter.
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

-- Experimental no-CE placement. Each city-center property activates one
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

-- Qualification overlay. Use the same stock improvement-to-district adjacency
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
FROM FirstSuppliers f LEFT JOIN SpecificFamilies s USING (Quarter, Improvement);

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
-- use a building-site evaluator and are outside this district experiment.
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

CREATE TEMP TABLE CSC_AI_LiteCityBuildingTrial(Enabled INTEGER PRIMARY KEY); INSERT INTO CSC_AI_LiteCityBuildingTrial VALUES(1);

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
