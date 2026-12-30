-- Ordinary global recruitment. Firaxis tests the district before spending a
-- charge. A Service marker can outlive supply, and gating only the effect
-- would still consume the unit. Artists and Prophets use their class actions.
CREATE TEMP TABLE CSC_People (
    Person TEXT PRIMARY KEY,
    Class TEXT NOT NULL,
    Era TEXT NOT NULL,
    Gender TEXT NOT NULL,
    District TEXT
);

INSERT INTO CSC_People
        (   Person,              Class,         Era,             Gender,   District   )
VALUES  (   'LYDIA',             'PROPHET',     'CLASSICAL',     'F',      NULL   ),
        (   'JIANZHEN',          'PROPHET',     'MEDIEVAL',      'M',      NULL   ),
        (   'WANG_ZHEN',         'ENGINEER',    'MEDIEVAL',      'M',      'DISTRICT_CITY_CENTER'   ),
        (   'HARRY_BAILLY',      'MERCHANT',    'MEDIEVAL',      'M',      'DISTRICT_COMMERCIAL_HUB'   ),
        (   'KILIC_ALI',         'ADMIRAL',     'RENAISSANCE',   'M',      'DISTRICT_HARBOR'   ),
        (   'CATERINA_SFORZA',   'GENERAL',     'RENAISSANCE',   'F',      'DISTRICT_ENCAMPMENT'   ),
        (   'LI_SHIZHEN',        'SCIENTIST',   'RENAISSANCE',   'M',      'DISTRICT_CAMPUS'   ),
        (   'ARCIMBOLDO',        'ARTIST',      'RENAISSANCE',   'M',      NULL   ),
        (   'SHARAKU',           'ARTIST',      'INDUSTRIAL',    'M',      NULL   );

INSERT INTO Types
        (   Type,   Kind   )
SELECT 'GREAT_PERSON_INDIVIDUAL_CSC_' || Person, 'KIND_GREAT_PERSON_INDIVIDUAL'
FROM CSC_People ORDER BY Person;

INSERT INTO GreatPersonIndividuals
    (
        GreatPersonIndividualType,
        Name,
        GreatPersonClassType,
        EraType,
        Gender,
        ActionCharges,
        ActionRequiresCompletedDistrictType,
        ActionNameTextOverride,
        ActionEffectTextOverride,
        AreaHighlightRadius,
        ActionRequiresNoMilitaryUnit
    )
SELECT
        'GREAT_PERSON_INDIVIDUAL_CSC_' || Person,
        'LOC_GREAT_PERSON_INDIVIDUAL_CSC_' || Person || '_NAME',
        'GREAT_PERSON_CLASS_' || Class,
        'ERA_' || Era,
        Gender,
        CASE WHEN District IS NULL THEN 0 ELSE 1 END,
        District,
        CASE WHEN Class IN ('GENERAL', 'ADMIRAL') THEN 'LOC_GREATPERSON_ACTION_NAME_RETIRE' END,
        CASE WHEN District IS NOT NULL THEN 'LOC_CSC_GP_' || Person || '_ACTIVE' END,
        CASE WHEN Class IN ('GENERAL', 'ADMIRAL') THEN 2 END,
        CASE WHEN Class = 'ADMIRAL' THEN 1 ELSE 0 END
FROM CSC_People ORDER BY Person;

DROP TABLE CSC_People;

-- Keep the stock strength, movement, era filters and passive summaries.
INSERT INTO GreatPersonIndividualBirthModifiers
        (   GreatPersonIndividualType,                       ModifierId   )
VALUES  (   'GREAT_PERSON_INDIVIDUAL_CSC_KILIC_ALI',         'GREATPERSON_COMBAT_STRENGTH_AOE_RENAISSANCE_SEA'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_KILIC_ALI',         'GREATPERSON_MOVEMENT_AOE_RENAISSANCE_SEA'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_CATERINA_SFORZA',   'GREATPERSON_COMBAT_STRENGTH_AOE_RENAISSANCE_LAND'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_CATERINA_SFORZA',   'GREATPERSON_MOVEMENT_AOE_RENAISSANCE_LAND'   );

-- Restrict Wang's early Granary scaling to cities invested in milling.
-- An extra Mausoleum activation is real. Only one Mill can operate per city.
INSERT INTO RequirementSets
        (   RequirementSetId,              RequirementSetType   )
VALUES  (   'REQSET_CSC_GP_BAKERS_CITY',   'REQUIREMENTSET_TEST_ALL'   );

INSERT INTO Requirements
        (   RequirementId,              RequirementType   )
VALUES  (   'REQ_CSC_GP_BAKERS_CITY',   'REQUIREMENT_CITY_HAS_DISTRICT'   );

INSERT INTO RequirementArguments
        (   RequirementId,              Name,             Value   )
VALUES  (   'REQ_CSC_GP_BAKERS_CITY',   'DistrictType',   'DISTRICT_CSC_BAKERS_QUARTER'   );

INSERT INTO RequirementSetRequirements
        (   RequirementSetId,              RequirementId   )
VALUES  (   'REQSET_CSC_GP_BAKERS_CITY',   'REQ_CSC_GP_BAKERS_CITY'   );

-- Unit grants, boosts and trade benefits follow the Firaxis one-shot flags.
-- Building yields and military production continue to evaluate future cities.
INSERT INTO Modifiers
        (   ModifierId,                     ModifierType,                                                  RunOnce,   Permanent,   SubjectRequirementSetId   )
VALUES  (   'MOD_CSC_GP_GRANARY',           'MODIFIER_PLAYER_CITIES_ADJUST_BUILDING_YIELD_CHANGE',         0,         1,           'REQSET_CSC_GP_BAKERS_CITY'   ),
        (   'MOD_CSC_GP_WATER_MILL',        'MODIFIER_PLAYER_CITIES_ADJUST_BUILDING_YIELD_CHANGE',         0,         1,           NULL   ),
        (   'MOD_CSC_GP_WIND_MILL',         'MODIFIER_PLAYER_CITIES_ADJUST_BUILDING_YIELD_CHANGE',         0,         1,           NULL   ),
        (   'MOD_CSC_GP_BAILLY_CAPACITY',   'MODIFIER_PLAYER_ADJUST_TRADE_ROUTE_CAPACITY',                 1,         1,           NULL   ),
        (   'MOD_CSC_GP_BAILLY_GUEST',      'MODIFIER_SINGLE_CITY_ADJUST_TRADE_ROUTE_YIELD_TO_OTHERS',     1,         1,           NULL   ),
        (   'MOD_CSC_GP_BAILLY_HOST',       'MODIFIER_SINGLE_CITY_ADJUST_TRADE_ROUTE_YIELD_FROM_OTHERS',   1,         1,           NULL   ),
        (   'MOD_CSC_GP_CARAVEL',           'MODIFIER_PLAYER_UNIT_GRANT_UNIT_WITH_EXPERIENCE',             1,         1,           NULL   ),
        (   'MOD_CSC_GP_NAVAL_MELEE',       'MODIFIER_PLAYER_CITIES_ADJUST_MILITARY_UNITS_PRODUCTION',     0,         1,           NULL   ),
        (   'MOD_CSC_GP_MEDIC',             'MODIFIER_SINGLE_CITY_GRANT_UNIT_IN_CITY',                     1,         1,           NULL   ),
        (   'MOD_CSC_GP_LI_EUREKA',         'MODIFIER_PLAYER_GRANT_SPECIFIC_TECH_BOOST',                   1,         1,           NULL   ),
        (   'MOD_CSC_GP_HERBALIST',         'MODIFIER_PLAYER_CITIES_ADJUST_BUILDING_YIELD_CHANGE',         0,         1,           NULL   );

-- Bailly uses Marco Polo's native international route channels. The engine
-- reports these to BTS and active Traders separately from flat CSC imports.
INSERT INTO ModifierArguments
        (   ModifierId,                     Name,               Value   )
VALUES  (   'MOD_CSC_GP_GRANARY',           'BuildingType',     'BUILDING_GRANARY'   ),
        (   'MOD_CSC_GP_GRANARY',           'YieldType',        'YIELD_FOOD'   ),
        (   'MOD_CSC_GP_GRANARY',           'Amount',           1   ),
        (   'MOD_CSC_GP_WATER_MILL',        'BuildingType',     'BUILDING_CSC_BAKERS_WATER_MILL'   ),
        (   'MOD_CSC_GP_WATER_MILL',        'YieldType',        'YIELD_PRODUCTION'   ),
        (   'MOD_CSC_GP_WATER_MILL',        'Amount',           1   ),
        (   'MOD_CSC_GP_WIND_MILL',         'BuildingType',     'BUILDING_CSC_BAKERS_WIND_MILL'   ),
        (   'MOD_CSC_GP_WIND_MILL',         'YieldType',        'YIELD_PRODUCTION'   ),
        (   'MOD_CSC_GP_WIND_MILL',         'Amount',           1   ),
        (   'MOD_CSC_GP_BAILLY_CAPACITY',   'Amount',           1   ),
        (   'MOD_CSC_GP_BAILLY_GUEST',      'YieldType',        'YIELD_FOOD'   ),
        (   'MOD_CSC_GP_BAILLY_GUEST',      'Amount',           1   ),
        (   'MOD_CSC_GP_BAILLY_HOST',       'YieldType',        'YIELD_CULTURE'   ),
        (   'MOD_CSC_GP_BAILLY_HOST',       'Amount',           1   ),
        (   'MOD_CSC_GP_CARAVEL',           'UnitType',         'UNIT_CARAVEL'   ),
        (   'MOD_CSC_GP_CARAVEL',           'Experience',       0   ),
        (   'MOD_CSC_GP_CARAVEL',           'UniqueOverride',   1   ),
        (   'MOD_CSC_GP_NAVAL_MELEE',       'PromotionClass',   'PROMOTION_CLASS_NAVAL_MELEE'   ),
        (   'MOD_CSC_GP_NAVAL_MELEE',       'Amount',           20   ),
        (   'MOD_CSC_GP_MEDIC',             'UnitType',         'UNIT_MEDIC'   ),
        (   'MOD_CSC_GP_MEDIC',             'Amount',           1   ),
        (   'MOD_CSC_GP_LI_EUREKA',         'TechType',         'TECH_CHEMISTRY'   ),
        (   'MOD_CSC_GP_HERBALIST',         'BuildingType',     'BUILDING_CSC_APOTHECARIES_HERBALIST'   ),
        (   'MOD_CSC_GP_HERBALIST',         'YieldType',        'YIELD_SCIENCE'   ),
        (   'MOD_CSC_GP_HERBALIST',         'Amount',           2   );

-- Attach city benefits to the target district. Themistocles' naval effects
-- attach to the Admiral himself so the ship appears on the retirement tile.
INSERT INTO GreatPersonIndividualActionModifiers
        (   GreatPersonIndividualType,                       ModifierId,                     AttachmentTargetType   )
VALUES  (   'GREAT_PERSON_INDIVIDUAL_CSC_WANG_ZHEN',         'MOD_CSC_GP_GRANARY',           'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_DISTRICT_IN_TILE'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_WANG_ZHEN',         'MOD_CSC_GP_WATER_MILL',        'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_DISTRICT_IN_TILE'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_WANG_ZHEN',         'MOD_CSC_GP_WIND_MILL',         'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_DISTRICT_IN_TILE'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_HARRY_BAILLY',      'MOD_CSC_GP_BAILLY_CAPACITY',   'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_DISTRICT_IN_TILE'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_HARRY_BAILLY',      'MOD_CSC_GP_BAILLY_GUEST',      'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_DISTRICT_IN_TILE'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_HARRY_BAILLY',      'MOD_CSC_GP_BAILLY_HOST',       'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_DISTRICT_IN_TILE'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_KILIC_ALI',         'MOD_CSC_GP_CARAVEL',           'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_UNIT_GREATPERSON'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_KILIC_ALI',         'MOD_CSC_GP_NAVAL_MELEE',       'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_UNIT_GREATPERSON'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_CATERINA_SFORZA',   'MOD_CSC_GP_MEDIC',             'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_DISTRICT_IN_TILE'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_LI_SHIZHEN',        'MOD_CSC_GP_LI_EUREKA',         'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_DISTRICT_IN_TILE'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_LI_SHIZHEN',        'MOD_CSC_GP_HERBALIST',         'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_DISTRICT_IN_TILE'   );

-- Standard Portrait slots, theming, trade and output. Showcase textures
-- use the work type without GREATWORK_, independent of the thumbnail atlas.
CREATE TEMP TABLE CSC_Portraits (Work TEXT PRIMARY KEY, Artist TEXT NOT NULL);

INSERT INTO CSC_Portraits
        (   Work,                 Artist   )
VALUES  (   'CSC_ARCIMBOLDO_1',   'GREAT_PERSON_INDIVIDUAL_CSC_ARCIMBOLDO'   ),
        (   'CSC_ARCIMBOLDO_2',   'GREAT_PERSON_INDIVIDUAL_CSC_ARCIMBOLDO'   ),
        (   'CSC_ARCIMBOLDO_3',   'GREAT_PERSON_INDIVIDUAL_CSC_ARCIMBOLDO'   ),
        (   'CSC_SHARAKU_1',      'GREAT_PERSON_INDIVIDUAL_CSC_SHARAKU'   ),
        (   'CSC_SHARAKU_2',      'GREAT_PERSON_INDIVIDUAL_CSC_SHARAKU'   ),
        (   'CSC_SHARAKU_3',      'GREAT_PERSON_INDIVIDUAL_CSC_SHARAKU'   );

INSERT INTO Types
        (   Type,   Kind   )
SELECT 'GREATWORK_' || Work, 'KIND_GREATWORK' FROM CSC_Portraits ORDER BY Work;

INSERT INTO GreatWorks
        (   GreatWorkType,   GreatWorkObjectType,   GreatPersonIndividualType,   Name,   Image,   Tourism   )
SELECT 'GREATWORK_' || Work, 'GREATWORKOBJECT_PORTRAIT', Artist,
       'LOC_GREATWORK_' || Work || '_NAME', 'GREATWORK_IMAGE_' || Work, 2
FROM CSC_Portraits ORDER BY Work;

INSERT INTO GreatWork_YieldChanges
        (   GreatWorkType,   YieldType,   YieldChange   )
SELECT 'GREATWORK_' || Work, 'YIELD_CULTURE', 3 FROM CSC_Portraits ORDER BY Work;

DROP TABLE CSC_Portraits;
