-- The gameplay scanners publish facts even while cards are out of government.
-- Native PolicyModifiers own yield payouts. National Market requests a new
-- route snapshot when government changes because it changes eligibility.
CREATE TEMP TABLE CSC_CardSteps (
    Step TEXT PRIMARY KEY,
    Card TEXT,  -- NULL for Pingala's local Tourism steps.
    Property TEXT NOT NULL,
    Minimum INTEGER NOT NULL,
    ModifierType TEXT NOT NULL,
    Amount INTEGER,
    Argument TEXT,
    Value TEXT
);

-- Each supplying Quarter counts, including two selling the same goods.
INSERT INTO CSC_CardSteps
SELECT 'MARKET_' || N, 'MARKET_RIGHTS', 'CSC_MARKET_GOODS', N,
       'MODIFIER_PLAYER_DISTRICTS_ADJUST_DISTRICT_AMENITY', 1, NULL, NULL
FROM (SELECT 1 AS N UNION ALL SELECT 2 UNION ALL SELECT 3);

-- Plot worker count is the actual staffing of a Quarter, not its capacity.
-- Binary amounts also support extra slots from other mods.
CREATE TEMP TABLE CSC_CardBits (Bit INTEGER PRIMARY KEY);
INSERT INTO CSC_CardBits
VALUES (1), (2), (4), (8), (16), (32), (64), (128);

INSERT INTO CSC_CardSteps
SELECT 'WORKER_' || YieldType || '_' || Bit, 'JOURNEYMEN', 'CSC_QUARTER_WORKERS_BIT_' || Bit, 1,
       'MODIFIER_PLAYER_DISTRICTS_ADJUST_YIELD_CHANGE', Amount * Bit, 'YieldType', YieldType
FROM CSC_CardBits CROSS JOIN
    (SELECT 'YIELD_PRODUCTION' AS YieldType, 2 AS Amount UNION ALL SELECT 'YIELD_GOLD', 1)
WHERE Bit <= 128;

-- Great Exhibitions counts each specialty once, whether made or imported.
-- Mechanics’ Institutes still counts distinct Service districts.
INSERT INTO CSC_CardSteps
SELECT 'EXHIBITION_' || Bit, NULL, 'CSC_EXHIBITED_GOODS_BIT_' || Bit, 1,
       'MODIFIER_PLAYER_DISTRICTS_ADJUST_TOURISM_CHANGE', 5 * Bit, NULL, NULL
FROM CSC_CardBits WHERE Bit <= 128
UNION ALL
SELECT 'INSTITUTE_' || Bit, 'MECHANICS_INSTITUTES', 'CSC_SERVICE_HOSTS_BIT_' || Bit, 1,
       'MODIFIER_PLAYER_DISTRICTS_ADJUST_YIELD_CHANGE', 2 * Bit, 'YieldType', 'YIELD_SCIENCE'
FROM CSC_CardBits WHERE Bit <= 128;

-- Each eligible purchase contributes one bonus, including an Industry or
-- Corporation. The Quarter plot holds the count bits (up to 18 in two rings).
-- Gate the policy there, then pay the actual buying building just as the
-- ordinary material input does. City Details can thus report one building
-- total without adding an unexplained non-adjacency district yield.
CREATE TEMP TABLE CSC_SchoolPurchases AS
SELECT 'SCHOOL_' || T.TransactionId || '_' || Bit AS Step,
       T.TransactionId || '_INPUT_BIT_' || Bit AS Property,
       T.ProducerBuildingType AS BuildingType, Y.YieldType, Bit AS Amount
FROM CSC_MaterialTransactions T JOIN CSC_MaterialTransactionYields Y USING (TransactionId)
CROSS JOIN CSC_CardBits WHERE Y.LegKey = 'INPUT_ORDINARY' AND Bit <= 16;

INSERT INTO CSC_CardSteps
SELECT Step, 'INDUSTRIAL_SCHOOLS', Property, 1, 'MODIFIER_CSC_PLAYER_DISTRICTS_ATTACH_MODIFIER',
       NULL, 'ModifierId', 'MOD_CSC_CARD_' || Step || '_BUILDING'
FROM CSC_SchoolPurchases;

INSERT INTO Modifiers (ModifierId, ModifierType)
SELECT 'MOD_CSC_CARD_' || Step || '_BUILDING', 'MODIFIER_BUILDING_YIELD_CHANGE'
FROM CSC_SchoolPurchases;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT 'MOD_CSC_CARD_' || Step || '_BUILDING', 'BuildingType', BuildingType FROM CSC_SchoolPurchases
UNION ALL SELECT 'MOD_CSC_CARD_' || Step || '_BUILDING', 'YieldType', YieldType FROM CSC_SchoolPurchases
UNION ALL SELECT 'MOD_CSC_CARD_' || Step || '_BUILDING', 'Amount', Amount FROM CSC_SchoolPurchases;
DROP TABLE CSC_SchoolPurchases;

-- Guild Charters uses the two Veterancy modifiers, including alternative Mills.
CREATE TEMP TABLE CSC_ConstructionCards AS
SELECT 'MOD_CSC_CARD_GUILD_' || Kind || '_' || DistrictType AS Id, DistrictType,
       'MODIFIER_PLAYER_CITIES_ADJUST_' || Kind || '_PRODUCTION' AS Effect
FROM Districts CROSS JOIN (SELECT 'BUILDING' AS Kind UNION ALL SELECT 'DISTRICT')
WHERE DistrictType IN (SELECT 'DISTRICT_CSC_' || QuarterKey || '_QUARTER' FROM CSC_QuarterFlowBuildings);
INSERT INTO Modifiers (ModifierId, ModifierType) SELECT Id, Effect FROM CSC_ConstructionCards;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT Id, 'Amount', 20 FROM CSC_ConstructionCards
UNION ALL SELECT Id, 'DistrictType', DistrictType FROM CSC_ConstructionCards;
INSERT INTO PolicyModifiers (PolicyType, ModifierId)
SELECT 'POLICY_CSC_GUILD_CHARTERS', Id FROM CSC_ConstructionCards;
DROP TABLE CSC_ConstructionCards;

-- Count neighboring buyers of each type on the seller's plot. One additional
-- sale is possible to the Quarter in Liang’s established city at distance two. Count the ordinary
-- Production leg once, never the M&C increments. Use the same native
-- material requirement (including optional replacements such as Kelp).
CREATE TEMP TABLE CSC_CraftSellers AS
SELECT T.TransactionId, T.ProducerBuildingType, B.SubjectRequirementSetId
FROM CSC_MaterialTransactions AS T JOIN CSC_QuarterFlowBuildings AS F
    ON F.BuildingType = T.ProducerBuildingType AND F.Stage IN (2, 4)
JOIN CSC_MaterialTransactionBindings AS B USING (TransactionId)
WHERE B.LegKey = 'RETURN_PRODUCTION_ORDINARY';

INSERT INTO CSC_CardSteps
SELECT 'CRAFT_' || TransactionId || '_' || N, 'RURAL_CRAFTS', ProducerBuildingType || '_CSC_BUYERS', N,
       'MODIFIER_PLAYER_ADJUST_PLOT_YIELD', 1, 'YieldType', 'YIELD_PRODUCTION'
FROM CSC_CraftSellers CROSS JOIN
    (SELECT 1 AS N UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7);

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
SELECT 'POLICY_CSC_' || Card, 'MOD_CSC_CARD_' || Step FROM CSC_CardSteps WHERE Card IS NOT NULL;

-- Like Magnus's Production below, the local requirement is published only
-- where the Governor is established. Changing policy slots has no effect.
INSERT INTO TraitModifiers (TraitType, ModifierId)
SELECT 'TRAIT_LEADER_MAJOR_CIV', 'MOD_CSC_CARD_' || Step FROM CSC_CardSteps WHERE Card IS NULL;
DROP TABLE CSC_CardBits;

-- Stage 3 normally pays Production and optional Gold from the same rate.
-- Keep those rates intact. A separate Production-only rate covers the
-- share sold to customers in Reyna's city, including across city borders.
-- Match the existing per-population encoding (15 bits, units of 1/256).
-- Markets and other customers of one producer share a single rate.
CREATE TEMP TABLE CSC_CreditRates AS
WITH RECURSIVE Bits(Bit) AS (
    SELECT 1 UNION ALL SELECT 2 * Bit FROM Bits WHERE Bit < 16384
)
SELECT DISTINCT SellerReturnAmountProperty || '_CREDIT_BIT_' || Bit AS Flag, Bit
FROM CSC_Stage3CustomerTransactions CROSS JOIN Bits;

INSERT INTO Requirements (RequirementId, RequirementType)
SELECT 'REQ_' || Flag, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_CreditRates;
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT 'REQ_' || Flag, 'PropertyName', Flag FROM CSC_CreditRates
UNION ALL SELECT 'REQ_' || Flag, 'PropertyMinimum', 1 FROM CSC_CreditRates;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT 'REQSET_' || Flag, 'REQUIREMENTSET_TEST_ALL' FROM CSC_CreditRates;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT 'REQSET_' || Flag, 'REQ_' || Flag FROM CSC_CreditRates;
INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT 'MOD_' || Flag, 'MODIFIER_SINGLE_CITY_ADJUST_CITY_YIELD_PER_POPULATION', 'REQSET_' || Flag
FROM CSC_CreditRates;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT 'MOD_' || Flag, 'YieldType', 'YIELD_PRODUCTION' FROM CSC_CreditRates
UNION ALL SELECT 'MOD_' || Flag, 'Amount', Bit / 256.0 FROM CSC_CreditRates;
INSERT INTO DistrictModifiers (DistrictType, ModifierId)
SELECT 'DISTRICT_CITY_CENTER', 'MOD_' || Flag FROM CSC_CreditRates;
DROP TABLE CSC_CreditRates;

DROP TABLE CSC_CardGates;
DROP TABLE CSC_CardSteps;

-- Preserve promotion IDs, prerequisites and icons. Detach only the Firaxis
-- effects on these four nodes. Other users of the modifier rows are unaffected.
CREATE TEMP TABLE CSC_GovernorBenefits (Promotion TEXT, Property TEXT);
INSERT INTO CSC_GovernorBenefits VALUES
    ('GOVERNOR_PROMOTION_ZONING_COMMISSIONER', 'CSC_PUTTING_OUT'),
    ('GOVERNOR_PROMOTION_RESOURCE_MANAGER_INDUSTRIALIST', 'CSC_DIVISION_OF_LABOUR'),
    ('GOVERNOR_PROMOTION_MERCHANT_TAX_COLLECTOR', 'CSC_CONSUMER_CREDIT'),
    ('GOVERNOR_PROMOTION_MERCHANT_CURATOR', 'CSC_GREAT_EXHIBITIONS');

-- Gathering Storm assigns MERCHANT_CURATOR to Pingala.
DELETE FROM GovernorPromotionModifiers
WHERE GovernorPromotionType IN (SELECT Promotion FROM CSC_GovernorBenefits)
  AND ModifierId IN (
    'ZONING_COMMISSIONER_FASTER_DISTRICT_CONSTRUCTION',
    'INDUSTRIALIST_COAL_POWER_PLANT_PRODUCTION',
    'INDUSTRIALIST_NUCLEAR_POWER_PLANT_PRODUCTION',
    'INDUSTRIALIST_OIL_POWER_PLANT_PRODUCTION',
    'INDUSTRIALIST_RESOURCE_POWER_PROVIDED',
    'TAX_COLLECTOR_ADJUST_CITIZEN_GPT',
    'CURATOR_DOUBLE_LANDSCAPE_TOURISM', 'CURATOR_DOUBLE_MUSIC_TOURISM',
    'CURATOR_DOUBLE_PORTRAIT_TOURISM', 'CURATOR_DOUBLE_RELIGIOUS_TOURISM',
    'CURATOR_DOUBLE_SCULPTURE_TOURISM', 'CURATOR_DOUBLE_WRITING_TOURISM'
  );

-- Each property belongs to the city while its Governor is established.
INSERT INTO Modifiers (ModifierId, ModifierType)
SELECT 'MOD_' || Property, 'MODIFIER_SINGLE_CITY_ADJUST_PROPERTY' FROM CSC_GovernorBenefits;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT 'MOD_' || Property, 'Key', Property FROM CSC_GovernorBenefits
UNION ALL SELECT 'MOD_' || Property, 'Amount', 1 FROM CSC_GovernorBenefits;
INSERT INTO GovernorPromotionModifiers (GovernorPromotionType, ModifierId)
SELECT Promotion, 'MOD_' || Property FROM CSC_GovernorBenefits;
DROP TABLE CSC_GovernorBenefits;

-- The native promotion requirement can stay stale when promoting Liang
-- in place. Mirror her established city modifier onto the buying Quarter.
-- Its plot is the building owner's plot for demand and the subject for supply. Copy the full input, demand and payment
-- graph after optional hosts are registered. Supply and placement stay local.
INSERT INTO Requirements (RequirementId, RequirementType) VALUES
    ('REQ_CSC_PROCUREMENT', 'REQUIREMENT_PLOT_PROPERTY_MATCHES'),
    ('REQ_CSC_SECOND_RING', 'REQUIREMENT_PLOT_ADJACENT_TO_OWNER');
INSERT INTO RequirementArguments (RequirementId, Name, Value) VALUES
    ('REQ_CSC_PROCUREMENT', 'PropertyName', 'CSC_PUTTING_OUT'),
    ('REQ_CSC_PROCUREMENT', 'PropertyMinimum', 1),
    ('REQ_CSC_SECOND_RING', 'MinDistance', 2),
    ('REQ_CSC_SECOND_RING', 'MaxDistance', 2);
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
VALUES ('REQSET_CSC_PROCUREMENT', 'REQUIREMENTSET_TEST_ALL');
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
VALUES ('REQSET_CSC_PROCUREMENT', 'REQ_CSC_PROCUREMENT');

CREATE TEMP TABLE CSC_Procurement AS
SELECT DISTINCT B.RootModifierId AS Root, M.ModifierType, M.OwnerRequirementSetId AS OwnerGate,
       M.SubjectRequirementSetId AS Gate, B.ChildModifierId AS Child, Y.Recipient
FROM CSC_MaterialTransactionBindings B
JOIN CSC_MaterialTransactionYields Y USING (TransactionId, LegKey)
JOIN Modifiers M ON M.ModifierId = B.RootModifierId;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT DISTINCT Gate || '_RING2', 'REQUIREMENTSET_TEST_ALL' FROM CSC_Procurement;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT DISTINCT P.Gate || '_RING2',
       CASE WHEN R.RequirementType = 'REQUIREMENT_PLOT_ADJACENT_TO_OWNER'
            THEN 'REQ_CSC_SECOND_RING' ELSE R.RequirementId END
FROM CSC_Procurement P JOIN RequirementSetRequirements S ON S.RequirementSetId = P.Gate
JOIN Requirements R USING (RequirementId)
UNION SELECT Gate || '_RING2', 'REQ_CSC_PROCUREMENT' FROM CSC_Procurement WHERE Recipient = 'PRODUCER';
INSERT INTO Modifiers (ModifierId, ModifierType, OwnerRequirementSetId, SubjectRequirementSetId)
SELECT Root || '_RING2', ModifierType,
       CASE WHEN Recipient = 'PRODUCER' THEN OwnerGate ELSE 'REQSET_CSC_PROCUREMENT' END,
       Gate || '_RING2' FROM CSC_Procurement;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT Root || '_RING2', 'ModifierId', Child FROM CSC_Procurement;
INSERT INTO ImprovementModifiers (ImprovementType, ModifierId)
SELECT I.ImprovementType, P.Root || '_RING2' FROM CSC_Procurement P
JOIN ImprovementModifiers I ON I.ModifierId = P.Root WHERE P.Recipient = 'PRODUCER';
INSERT INTO BuildingModifiers (BuildingType, ModifierId)
SELECT B.BuildingType, P.Root || '_RING2' FROM CSC_Procurement P
JOIN BuildingModifiers B ON B.ModifierId = P.Root WHERE P.Recipient = 'IMPROVEMENT';
DROP TABLE CSC_Procurement;

-- Observe the exact live attachments, not the persistent Service buildings.
-- Each producer type has one physical Quarter per city. All buyers and hosts
-- are district subjects, so the attached counter belongs to the receiving city.
CREATE TEMP TABLE CSC_CityObservers AS
SELECT DISTINCT M.ModifierId AS Root, 'CSC_HOST_' || B.Value AS Property, 'SERVICE' AS Kind
FROM Modifiers M JOIN ModifierArguments A ON A.ModifierId = M.ModifierId AND A.Name = 'ModifierId'
JOIN ModifierArguments B ON B.ModifierId = A.Value AND B.Name = 'BuildingType'
JOIN Modifiers C ON C.ModifierId = A.Value AND C.ModifierType = 'MODIFIER_SINGLE_CITY_GRANT_BUILDING_IN_CITY_IGNORE'
WHERE B.Value LIKE 'BUILDING_CSC_%SERVICE%' AND M.ModifierType = 'MODIFIER_CSC_PLAYER_DISTRICTS_ATTACH_MODIFIER'
UNION
SELECT B.RootModifierId || Suffix, B.TransactionId || '_INPUT', 'INPUT'
FROM CSC_MaterialTransactionBindings B JOIN CSC_MaterialTransactionYields Y USING (TransactionId, LegKey)
CROSS JOIN (SELECT '' AS Suffix UNION ALL SELECT '_RING2')
WHERE Y.Recipient = 'PRODUCER';
INSERT INTO Modifiers (ModifierId, ModifierType, OwnerRequirementSetId, SubjectRequirementSetId)
SELECT Root || '_OBSERVE', M.ModifierType, M.OwnerRequirementSetId, M.SubjectRequirementSetId
FROM CSC_CityObservers O JOIN Modifiers M ON M.ModifierId = O.Root;
INSERT INTO Modifiers (ModifierId, ModifierType)
SELECT DISTINCT 'MOD_CSC_OBSERVE_' || Property, 'MODIFIER_SINGLE_CITY_ADJUST_PROPERTY' FROM CSC_CityObservers;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT Root || '_OBSERVE', 'ModifierId', 'MOD_CSC_OBSERVE_' || Property FROM CSC_CityObservers
UNION SELECT 'MOD_CSC_OBSERVE_' || Property, 'Key', Property FROM CSC_CityObservers
UNION SELECT 'MOD_CSC_OBSERVE_' || Property, 'Amount', 1 FROM CSC_CityObservers;
INSERT INTO BuildingModifiers (BuildingType, ModifierId)
SELECT B.BuildingType, Root || '_OBSERVE' FROM CSC_CityObservers JOIN BuildingModifiers B ON B.ModifierId = Root WHERE Kind = 'SERVICE';
INSERT INTO ImprovementModifiers (ImprovementType, ModifierId)
SELECT I.ImprovementType, Root || '_OBSERVE' FROM CSC_CityObservers JOIN ImprovementModifiers I ON I.ModifierId = Root WHERE Kind = 'INPUT';
DROP TABLE CSC_CityObservers;

-- The gameplay mirror counts intact same-Quarter buyers only in Magnus's city.
INSERT INTO Requirements (RequirementId, RequirementType)
VALUES ('REQ_CSC_DIVISION_1', 'REQUIREMENT_PLOT_PROPERTY_MATCHES'), ('REQ_CSC_DIVISION_2', 'REQUIREMENT_PLOT_PROPERTY_MATCHES');
INSERT INTO RequirementArguments (RequirementId, Name, Value)
VALUES ('REQ_CSC_DIVISION_1', 'PropertyName', 'CSC_INTERNAL_SALES'), ('REQ_CSC_DIVISION_1', 'PropertyMinimum', 1),
       ('REQ_CSC_DIVISION_2', 'PropertyName', 'CSC_INTERNAL_SALES'), ('REQ_CSC_DIVISION_2', 'PropertyMinimum', 2);
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
VALUES ('REQSET_CSC_DIVISION_1', 'REQUIREMENTSET_TEST_ALL'), ('REQSET_CSC_DIVISION_2', 'REQUIREMENTSET_TEST_ALL');
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
VALUES ('REQSET_CSC_DIVISION_1', 'REQ_CSC_DIVISION_1'), ('REQSET_CSC_DIVISION_2', 'REQ_CSC_DIVISION_2');
INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT 'MOD_CSC_DIVISION_' || N, 'MODIFIER_PLAYER_DISTRICTS_ADJUST_YIELD_CHANGE', 'REQSET_CSC_DIVISION_' || N
FROM (SELECT 1 N UNION ALL SELECT 2);
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT 'MOD_CSC_DIVISION_' || N, 'Amount', 2 FROM (SELECT 1 N UNION ALL SELECT 2)
UNION ALL SELECT 'MOD_CSC_DIVISION_' || N, 'YieldType', 'YIELD_PRODUCTION' FROM (SELECT 1 N UNION ALL SELECT 2);
INSERT INTO TraitModifiers (TraitType, ModifierId)
VALUES ('TRAIT_LEADER_MAJOR_CIV', 'MOD_CSC_DIVISION_1'), ('TRAIT_LEADER_MAJOR_CIV', 'MOD_CSC_DIVISION_2');
