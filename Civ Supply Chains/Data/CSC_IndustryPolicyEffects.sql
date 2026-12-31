-- The gameplay scanners publish facts even while cards are out of government.
-- Native PolicyModifiers own every payout, so changing a slot never needs
-- another route scan, a citizen reassignment or a turn boundary.
CREATE TEMP TABLE CSC_CardSteps (
    Step TEXT PRIMARY KEY,
    Card TEXT NOT NULL,
    Property TEXT NOT NULL,
    Minimum INTEGER NOT NULL,
    ModifierType TEXT NOT NULL,
    Amount INTEGER,
    Argument TEXT,
    Value TEXT
);

-- A Market buys each industry once for this purpose, regardless of how
-- many neighboring cities supply it. Three distinct goods is the cap.
INSERT INTO CSC_CardSteps
SELECT 'MARKET_' || N, 'MARKET_RIGHTS', 'CSC_MARKET_GOODS', N,
       'MODIFIER_PLAYER_DISTRICTS_ADJUST_DISTRICT_AMENITY', 1, NULL, NULL
FROM (SELECT 1 AS N UNION ALL SELECT 2 UNION ALL SELECT 3);

-- Only one flag per Quarter, even for multiple active venues.
INSERT INTO CSC_CardSteps
VALUES  (   'EXHIBITION',   'GREAT_EXHIBITIONS',   'CSC_SPECIALTY_SERVICE',   1,
            'MODIFIER_PLAYER_DISTRICTS_ADJUST_TOURISM_CHANGE',   6,   NULL,   NULL   );

-- Plot worker count is the actual staffing of a Quarter, not its capacity.
-- Binary amounts also support extra slots from other mods.
CREATE TEMP TABLE CSC_CardBits (Bit INTEGER PRIMARY KEY);
INSERT INTO CSC_CardBits
VALUES (1), (2), (4), (8), (16), (32), (64), (128), (256), (512), (1024),
       (2048), (4096), (8192), (16384), (32768);

INSERT INTO CSC_CardSteps
SELECT 'WORKER_' || YieldType || '_' || Bit, 'JOURNEYMEN', 'CSC_QUARTER_WORKERS_BIT_' || Bit, 1,
       'MODIFIER_PLAYER_DISTRICTS_ADJUST_YIELD_CHANGE', Amount * Bit, 'YieldType', YieldType
FROM CSC_CardBits CROSS JOIN
    (SELECT 'YIELD_PRODUCTION' AS YieldType, 2 AS Amount UNION ALL SELECT 'YIELD_GOLD', 1)
WHERE Bit <= 128;

-- Up to 4096 observed routes times two goods from each of eight Quarters.
INSERT INTO CSC_CardBits VALUES (65536);
INSERT INTO CSC_CardSteps
SELECT 'EXPORT_' || Bit, 'EXPORT_BOUNTIES', 'CSC_FOREIGN_SALES_BIT_' || Bit, 1,
       'MODIFIER_PLAYER_DISTRICTS_ADJUST_YIELD_CHANGE', 3 * Bit, 'YieldType', 'YIELD_GOLD'
FROM CSC_CardBits;
DROP TABLE CSC_CardBits;

-- Domain alone would include Settlers, Builders and other civilians.
-- Only combat units, including unique replacements and siege, qualify.
INSERT INTO CSC_CardSteps
SELECT 'ARMY_' || N || '_' || UnitType, 'ARMY_COMMISSARIAT', 'CSC_ARMY_GOODS', N,
       'MODIFIER_PLAYER_CITIES_ADJUST_UNIT_PRODUCTION', 10, 'UnitType', UnitType
FROM Units CROSS JOIN (SELECT 1 AS N UNION ALL SELECT 2 UNION ALL SELECT 3)
WHERE Domain = 'DOMAIN_LAND' AND FormationClass = 'FORMATION_CLASS_LAND_COMBAT' AND CanTrain = 1;

-- Count neighboring buyers of each type on the seller's plot. A single
-- improvement can sell to six different Quarters. Count the ordinary
-- Production leg once, never the M&C increments. Use the same native
-- material requirement (including optional replacements such as Kelp).
CREATE TEMP TABLE CSC_CraftSellers AS
SELECT T.TransactionId, T.ProducerBuildingType, B.SubjectRequirementSetId
FROM CSC_MaterialTransactions AS T JOIN CSC_QuarterFlowBuildings AS F
    ON F.BuildingType = T.ProducerBuildingType AND F.Stage = 2
JOIN CSC_MaterialTransactionBindings AS B USING (TransactionId)
WHERE B.LegKey = 'RETURN_PRODUCTION_ORDINARY';

INSERT INTO CSC_CardSteps
SELECT 'CRAFT_' || TransactionId || '_' || N, 'RURAL_CRAFTS', ProducerBuildingType || '_CSC_BUYERS', N,
       'MODIFIER_PLAYER_ADJUST_PLOT_YIELD', 1, 'YieldType', 'YIELD_PRODUCTION'
FROM CSC_CraftSellers CROSS JOIN
    (SELECT 1 AS N UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6);

-- Share identical gates across yields and unit types.
CREATE TEMP TABLE CSC_CardGates AS
SELECT DISTINCT Property, Minimum, 'CSC_CARD_' || Property || '_' || Minimum AS Gate FROM CSC_CardSteps;

INSERT INTO Requirements
        (   RequirementId,   RequirementType   )
SELECT 'REQ_' || Gate, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_CardGates;

INSERT INTO RequirementArguments
        (   RequirementId,   Name,   Value   )
SELECT 'REQ_' || Gate, 'PropertyName', Property FROM CSC_CardGates
UNION ALL SELECT 'REQ_' || Gate, 'PropertyMinimum', Minimum FROM CSC_CardGates;

INSERT INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT 'REQSET_' || Gate, 'REQUIREMENTSET_TEST_ALL' FROM CSC_CardGates;

INSERT INTO RequirementSetRequirements
        (   RequirementSetId,   RequirementId   )
SELECT 'REQSET_' || Gate, 'REQ_' || Gate FROM CSC_CardGates;

-- The count already encodes adjacency, producer ownership and damage.
-- Preserve the transaction's resource requirements at the selling plot.
-- The card belongs to the player, so it has no building plot to test
-- adjacency against. Quarter files use different IDs for that same test.
INSERT OR IGNORE INTO RequirementSetRequirements
        (   RequirementSetId,   RequirementId   )
SELECT 'REQSET_' || G.Gate, R.RequirementId
FROM CSC_CraftSellers AS S
JOIN CSC_CardGates AS G ON G.Property = S.ProducerBuildingType || '_CSC_BUYERS'
JOIN RequirementSetRequirements AS R ON R.RequirementSetId = S.SubjectRequirementSetId
JOIN Requirements AS Q ON Q.RequirementId = R.RequirementId
WHERE Q.RequirementType <> 'REQUIREMENT_PLOT_ADJACENT_TO_OWNER';
DROP TABLE CSC_CraftSellers;

INSERT INTO Modifiers
        (   ModifierId,   ModifierType,   SubjectRequirementSetId   )
SELECT 'MOD_CSC_CARD_' || Step, ModifierType, 'REQSET_' || Gate
FROM CSC_CardSteps JOIN CSC_CardGates USING (Property, Minimum);

INSERT INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT 'MOD_CSC_CARD_' || Step, 'Amount', Amount FROM CSC_CardSteps WHERE Amount IS NOT NULL
UNION ALL SELECT 'MOD_CSC_CARD_' || Step, Argument, Value FROM CSC_CardSteps WHERE Argument IS NOT NULL;

INSERT INTO PolicyModifiers
        (   PolicyType,   ModifierId   )
SELECT 'POLICY_CSC_' || Card, 'MOD_CSC_CARD_' || Step FROM CSC_CardSteps;

DROP TABLE CSC_CardGates;
DROP TABLE CSC_CardSteps;
