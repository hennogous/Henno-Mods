-- Grand Eras (6T Core). Run after JNR's boost migration (12000), customer
-- changes (13000) and special tree unlock population (15000).

-- Only research changes. Preserve costs, both Mill options and each Quarter's
-- independent Stage 3 and Stage 4 construction paths from its Stage 2 building.
UPDATE Buildings SET PrereqCivic = 'CIVIC_6T_MERCHANT_LEAGUES' WHERE BuildingType = 'BUILDING_CSC_BAKERS_BAKERY';
UPDATE Buildings SET PrereqCivic = 'CIVIC_6T_ESTATES' WHERE BuildingType = 'BUILDING_CSC_TAILORS_TAILOR';
UPDATE Buildings SET PrereqTech = 'TECH_6T_CALENDAR' WHERE BuildingType = 'BUILDING_CSC_APOTHECARIES_HERBALIST';
UPDATE Buildings SET PrereqTech = NULL, PrereqCivic = 'CIVIC_6T_MONASTICISM' WHERE BuildingType = 'BUILDING_CSC_APOTHECARIES_APOTHECARY';
UPDATE Buildings SET PrereqTech = 'TECH_6T_ALCHEMY', PrereqCivic = NULL WHERE BuildingType = 'BUILDING_CSC_APOTHECARIES_ALCHEMIST';

-- Cloth Halls follows the Tailor. Pharmacopoeias stays at The Enlightenment
-- even though the Alchemist moves onto the technology tree.
UPDATE Policies SET PrereqCivic = 'CIVIC_6T_ESTATES' WHERE PolicyType = 'POLICY_CSC_CLOTH_HALLS';

-- Merchant Leagues opens the Bakery and its Market trade. Journeymen
-- stays at Guilds, after both Merchant Leagues and Estates.
UPDATE Policies SET PrereqCivic = 'CIVIC_6T_MERCHANT_LEAGUES' WHERE PolicyType = 'POLICY_CSC_MARKET_RIGHTS';

-- The shared Service checks also gate the corresponding art properties.
-- Conservation covers all Café customers, including Leugi's Conservatory.
UPDATE RequirementArguments SET Value = 'CIVIC_CONSERVATION'
WHERE RequirementId = 'REQ_CSC_STAGE_4_EFFECT_TECH_OR_CIVIC' AND Name = 'CivicType';

UPDATE RequirementArguments SET Value = 'CIVIC_6T_PATRONAGE'
WHERE RequirementId = 'REQ_CSC_TAILORS_PLAYER_HAS_DIVINE_RIGHT' AND Name = 'CivicType';

UPDATE RequirementArguments SET Value = 'CIVIC_6T_CONSECRATION'
WHERE RequirementId = 'REQ_CSC_APOTHECARIES_PLAYER_HAS_MYSTICISM' AND Name = 'CivicType';

UPDATE RequirementArguments SET Value = 'TECH_METAL_CASTING'
WHERE RequirementId = 'REQ_CSC_APOTHECARIES_PLAYER_HAS_GUNPOWDER' AND Name = 'TechnologyType';

UPDATE RequirementArguments SET Value = 'TECH_6T_MEDICINE'
WHERE RequirementId = 'REQ_CSC_APOTHECARIES_PLAYER_HAS_CHEMISTRY' AND Name = 'TechnologyType';

-- Li's action and its shared unlock label follow the Pharmacologist.
UPDATE ModifierArguments SET Value = 'TECH_6T_MEDICINE'
WHERE ModifierId = 'MOD_CSC_GP_LI_EUREKA' AND Name = 'TechType';

-- Removing the vanilla Water Mill can cascade away the Construction boost
-- before 6T moves it to Spinning Wheel. Leave Construction and any surviving
-- third-party objective alone. A surviving vanilla mill objective becomes
-- the same two-workshop Eureka as the missing-row case.
UPDATE Boosts
SET BoostClass = 'BOOST_TRIGGER_HAVE_X_BUILDINGS',
    BuildingType = 'BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP',
    NumItems = 2,
    TriggerDescription = 'LOC_CSC_6T_SPINNING_WHEEL_TRIGGER',
    TriggerLongDescription = 'LOC_CSC_6T_SPINNING_WHEEL_STORY'
WHERE TechnologyType = 'TECH_6T_SPINNING_WHEEL' AND BuildingType = 'BUILDING_WATER_MILL';

INSERT INTO Boosts
    (
        TechnologyType,
        Boost,
        BoostClass,
        BuildingType,
        NumItems,
        TriggerDescription,
        TriggerLongDescription
    )
SELECT
        'TECH_6T_SPINNING_WHEEL',
        40,
        'BOOST_TRIGGER_HAVE_X_BUILDINGS',
        'BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP',
        2,
        'LOC_CSC_6T_SPINNING_WHEEL_TRIGGER',
        'LOC_CSC_6T_SPINNING_WHEEL_STORY'
WHERE NOT EXISTS (SELECT 1 FROM Boosts WHERE TechnologyType = 'TECH_6T_SPINNING_WHEEL');

-- Retain third-party alternatives such as the Brewery objective. The native
-- boost flag, amount and story still belong to the original research row.
UPDATE Boosts
SET BoostClass = 'BOOST_TRIGGER_NONE_LATE_GAME_CRITICAL_TECH',
    TriggerDescription = 'LOC_CSC_' || SUBSTR(TechnologyType, 6) || '_TRIGGER',
    TriggerLongDescription = 'LOC_CSC_' || SUBSTR(TechnologyType, 6) || '_STORY',
    BoostingCivicType = NULL,
    NumItems = 1
WHERE BoostClass = 'BOOST_TRIGGER_CULTURVATE_CIVIC' AND RequirementSetId IS NULL
    AND TriggerDescription = 'LOC_BOOST_TRIGGER_' || SUBSTR(TechnologyType, 6)
    AND (
        (TechnologyType = 'TECH_6T_ALCHEMY' AND BoostingCivicType = 'CIVIC_DIVINE_RIGHT')
        OR (TechnologyType = 'TECH_6T_REFRIGERATION' AND BoostingCivicType = 'CIVIC_PROFESSIONAL_SPORTS')
    );

UPDATE Boosts
SET BoostClass = 'BOOST_TRIGGER_NONE_LATE_GAME_CRITICAL_TECH',
    TriggerDescription = 'LOC_CSC_6T_CONSUMERISM_TRIGGER',
    TriggerLongDescription = 'LOC_CSC_6T_CONSUMERISM_STORY',
    BuildingType = NULL,
    NumItems = 1
WHERE CivicType = 'CIVIC_6T_CONSUMERISM' AND BoostClass = 'BOOST_TRIGGER_HAVE_X_BUILDINGS'
    AND TriggerDescription = 'LOC_BOOST_TRIGGER_6T_CONSUMERISM' AND RequirementSetId IS NULL
    AND BuildingType = 'BUILDING_SEAPORT' AND NumItems = 2;

-- The Herbalist can already experiment with both improved inputs before
-- Alchemy unlocks the Alchemist. Reuse its material test without a customer.
INSERT INTO Modifiers
        (   ModifierId,                  ModifierType,                            OwnerRequirementSetId   )
VALUES  (   'MOD_CSC_BOOST_6T_ALCHEMY',  'MODIFIER_SINGLE_CITY_ADJUST_PROPERTY',  'REQSET_CSC_APOTHECARIES_STAGE_4_SUPPLY_PREREQ'   );

INSERT INTO ModifierArguments
        (   ModifierId,                  Name,       Value   )
VALUES  (   'MOD_CSC_BOOST_6T_ALCHEMY',  'Key',      'CSC_BOOST_6T_ALCHEMY'   ),
        (   'MOD_CSC_BOOST_6T_ALCHEMY',  'Amount',   1   );

INSERT INTO BuildingModifiers
        (   BuildingType,   ModifierId   )
SELECT 'BUILDING_CSC_APOTHECARIES_HERBALIST', 'MOD_CSC_BOOST_6T_ALCHEMY'
WHERE EXISTS (SELECT 1 FROM Boosts WHERE TechnologyType = 'TECH_6T_ALCHEMY'
    AND TriggerDescription = 'LOC_CSC_6T_ALCHEMY_TRIGGER');

-- Dockmaster Production is an explicit era x promotion class matrix.
-- Copy just the Classical attachments and effects for the new era, retaining
-- the same Lighthouse, supply, amount and class. Do not copy the Admiral point.
CREATE TEMP TABLE CSC_6T_Dockmaster AS
SELECT ModifierId AS SourceId, REPLACE(ModifierId, '_CLASSICAL_', '_6T_POST_CLASSICAL_') AS TargetId
FROM Modifiers
WHERE ModifierId GLOB 'MOD_CSC_TAILORS_STAGE_2_DOCKMASTER_ATTACH_CLASSICAL_NAVAL_*'
   OR ModifierId GLOB 'MOD_CSC_TAILORS_DOCKMASTER_EFFECT_CLASSICAL_NAVAL_*';

INSERT INTO Modifiers
        (   ModifierId,   ModifierType,   OwnerRequirementSetId,   SubjectRequirementSetId   )
SELECT d.TargetId, m.ModifierType, m.OwnerRequirementSetId, m.SubjectRequirementSetId
FROM CSC_6T_Dockmaster d JOIN Modifiers m ON m.ModifierId = d.SourceId;

INSERT INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT d.TargetId, a.Name,
       CASE a.Name
           WHEN 'ModifierId' THEN REPLACE(a.Value, '_CLASSICAL_', '_6T_POST_CLASSICAL_')
           WHEN 'EraType' THEN 'ERA_6T_POST_CLASSICAL'
           ELSE a.Value
       END
FROM CSC_6T_Dockmaster d JOIN ModifierArguments a ON a.ModifierId = d.SourceId;

INSERT INTO BuildingModifiers
        (   BuildingType,   ModifierId   )
SELECT b.BuildingType, d.TargetId
FROM CSC_6T_Dockmaster d JOIN BuildingModifiers b ON b.ModifierId = d.SourceId;

DROP TABLE CSC_6T_Dockmaster;

-- 6T clears ordinary research descriptions. Its custom unlocks use the
-- existing Service icon, localized tooltip and Civilopedia page. Joining
-- Buildings includes the Horticulturist only when the Garden patch ran.
INSERT INTO CivicSpecialUnlockables
        (   Unlockable,   PrereqCivic,   Description,   Background,   Icon,   Civilopedia   )
SELECT b.BuildingType, s.Civic, b.Description, 'OTHER', b.BuildingType, b.BuildingType
FROM Buildings b
JOIN (
    SELECT 'BUILDING_CSC_BAKERS_STAGE_2_SERVICE' AS Service, 'CIVIC_FEUDALISM' AS Civic
    UNION ALL SELECT 'BUILDING_CSC_BAKERS_STAGE_3_SERVICE', 'CIVIC_MEDIEVAL_FAIRES'
    UNION ALL SELECT 'BUILDING_CSC_BAKERS_STAGE_4_SERVICE_ENTER', 'CIVIC_CONSERVATION'
    UNION ALL SELECT 'BUILDING_CSC_BAKERS_STAGE_4_SERVICE_WATER', 'CIVIC_CONSERVATION'
    UNION ALL SELECT 'BUILDING_CSC_BAKERS_STAGE_4_SERVICE_GARDEN', 'CIVIC_CONSERVATION'
    UNION ALL SELECT 'BUILDING_CSC_TAILORS_STAGE_2_SERVICE', 'CIVIC_NAVAL_TRADITION'
    UNION ALL SELECT 'BUILDING_CSC_TAILORS_STAGE_3_SERVICE', 'CIVIC_6T_PATRONAGE'
    UNION ALL SELECT 'BUILDING_CSC_TAILORS_STAGE_4_SERVICE', 'CIVIC_OPERA_BALLET'
    UNION ALL SELECT 'BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BOLSHOI', 'CIVIC_OPERA_BALLET'
    UNION ALL SELECT 'BUILDING_CSC_TAILORS_STAGE_4_SERVICE_BROADWAY', 'CIVIC_OPERA_BALLET'
    UNION ALL SELECT 'BUILDING_CSC_TAILORS_STAGE_4_SERVICE_SYDNEY', 'CIVIC_OPERA_BALLET'
    UNION ALL SELECT 'BUILDING_CSC_APOTHECARIES_STAGE_2_SERVICE', 'CIVIC_6T_CONSECRATION'
) s ON s.Service = b.BuildingType;

INSERT INTO TechSpecialUnlockables
        (   Unlockable,   PrereqTech,   Description,   Background,   Icon,   Civilopedia   )
SELECT b.BuildingType, s.Tech, b.Description, 'OTHER', b.BuildingType, b.BuildingType
FROM Buildings b
JOIN (
    SELECT 'BUILDING_CSC_APOTHECARIES_STAGE_3_SERVICE' AS Service, 'TECH_METAL_CASTING' AS Tech
    UNION ALL SELECT 'BUILDING_CSC_APOTHECARIES_STAGE_4_SERVICE', 'TECH_6T_MEDICINE'
) s ON s.Service = b.BuildingType;
