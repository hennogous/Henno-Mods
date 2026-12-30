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
        (   'SHARAKU',           'ARTIST',      'INDUSTRIAL',    'M',      NULL   ),
        (   'FRANCESCO_DATINI',  'MERCHANT',    'MEDIEVAL',      'M',      'DISTRICT_CSC_TAILORS_QUARTER'   ),
        (   'YAEZAKIYA_GENROKU', 'MERCHANT',    'RENAISSANCE',   'M',      'DISTRICT_CSC_APOTHECARIES_QUARTER'   ),
        (   'OLIVER_EVANS',      'ENGINEER',    'INDUSTRIAL',    'M',      'DISTRICT_CSC_BAKERS_QUARTER'   );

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
        ActionRequiresOwnedTile,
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
        CASE WHEN District GLOB 'DISTRICT_CSC_*' THEN 1 ELSE 0 END,
        District,
        CASE WHEN Class IN ('GENERAL', 'ADMIRAL') THEN 'LOC_GREATPERSON_ACTION_NAME_RETIRE'
             WHEN District GLOB 'DISTRICT_CSC_*' THEN 'LOC_CSC_GP_' || Person || '_ACTION' END,
        CASE WHEN District IS NOT NULL THEN 'LOC_CSC_GP_' || Person || '_ACTIVE' END,
        CASE WHEN Class IN ('GENERAL', 'ADMIRAL') THEN 2 END,
        CASE WHEN Class = 'ADMIRAL' THEN 1 ELSE 0 END
FROM CSC_People ORDER BY Person;

DROP TABLE CSC_People;

-- A missing-building requirement blocks the native Retire command before
-- spending the Admiral. The gameplay script mirrors nearby ships into this
-- internal City Center flag. Neither reward needs a separate condition.
INSERT INTO Types
        (   Type,                                   Kind   )
VALUES  (   'BUILDING_CSC_KILIC_ALI_NAVAL_PRESENCE',  'KIND_BUILDING'   );

INSERT INTO Buildings
        (   BuildingType,                             Name,                                            PrereqDistrict,          Cost,   InternalOnly   )
VALUES  (   'BUILDING_CSC_KILIC_ALI_NAVAL_PRESENCE',  'LOC_BUILDING_CSC_KILIC_ALI_NAVAL_PRESENCE_NAME',  'DISTRICT_CITY_CENTER',  0,      1   );

INSERT INTO Buildings_XP2
        (   BuildingType,                             Pillage   )
VALUES  (   'BUILDING_CSC_KILIC_ALI_NAVAL_PRESENCE',  0   );

INSERT INTO CivilopediaPageExcludes
        (   SectionId,    PageId   )
VALUES  (   'BUILDINGS',  'BUILDING_CSC_KILIC_ALI_NAVAL_PRESENCE'   );

UPDATE GreatPersonIndividuals
SET ActionRequiresMissingBuildingType = 'BUILDING_CSC_KILIC_ALI_NAVAL_PRESENCE'
WHERE GreatPersonIndividualType = 'GREAT_PERSON_INDIVIDUAL_CSC_KILIC_ALI';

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

-- The Caravel uses the Admiral's retirement tile. Attach ongoing naval
-- production to the player so the modifier survives removal of the Admiral.
INSERT INTO GreatPersonIndividualActionModifiers
        (   GreatPersonIndividualType,                       ModifierId,                     AttachmentTargetType   )
VALUES  (   'GREAT_PERSON_INDIVIDUAL_CSC_WANG_ZHEN',         'MOD_CSC_GP_GRANARY',           'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_DISTRICT_IN_TILE'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_WANG_ZHEN',         'MOD_CSC_GP_WATER_MILL',        'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_DISTRICT_IN_TILE'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_WANG_ZHEN',         'MOD_CSC_GP_WIND_MILL',         'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_DISTRICT_IN_TILE'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_HARRY_BAILLY',      'MOD_CSC_GP_BAILLY_CAPACITY',   'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_DISTRICT_IN_TILE'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_HARRY_BAILLY',      'MOD_CSC_GP_BAILLY_GUEST',      'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_DISTRICT_IN_TILE'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_HARRY_BAILLY',      'MOD_CSC_GP_BAILLY_HOST',       'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_DISTRICT_IN_TILE'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_KILIC_ALI',         'MOD_CSC_GP_CARAVEL',           'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_UNIT_GREATPERSON'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_KILIC_ALI',         'MOD_CSC_GP_NAVAL_MELEE',       'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_PLAYER'   ),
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

-- Supply Chain Pioneers. The native action checks ownership and completion
-- before spending the charge. Permanent city subjects keep evaluating later
-- construction and repairs. Each downstream building rewards only its local
-- Mill, never the Café's regional catchment.
INSERT INTO Requirements
        (   RequirementId,                  RequirementType   )
VALUES  (   'REQ_CSC_GP_EVANS_BAKERY',      'REQUIREMENT_CITY_HAS_BUILDING'   ),
        (   'REQ_CSC_GP_EVANS_CAFE',        'REQUIREMENT_CITY_HAS_BUILDING'   );

INSERT INTO RequirementArguments
        (   RequirementId,                  Name,                   Value   )
VALUES  (   'REQ_CSC_GP_EVANS_BAKERY',      'BuildingType',         'BUILDING_CSC_BAKERS_BAKERY'   ),
        (   'REQ_CSC_GP_EVANS_BAKERY',      'MustBeFunctioning',    1   ),
        (   'REQ_CSC_GP_EVANS_CAFE',        'BuildingType',         'BUILDING_CSC_BAKERS_CAFE'   ),
        (   'REQ_CSC_GP_EVANS_CAFE',        'MustBeFunctioning',    1   );

INSERT INTO RequirementSets
        (   RequirementSetId,               RequirementSetType   )
VALUES  (   'REQSET_CSC_GP_EVANS_BAKERY',   'REQUIREMENTSET_TEST_ALL'   ),
        (   'REQSET_CSC_GP_EVANS_CAFE',     'REQUIREMENTSET_TEST_ALL'   );

INSERT INTO RequirementSetRequirements
        (   RequirementSetId,               RequirementId   )
VALUES  (   'REQSET_CSC_GP_EVANS_BAKERY',   'REQ_CSC_GP_EVANS_BAKERY'   ),
        (   'REQSET_CSC_GP_EVANS_CAFE',     'REQ_CSC_GP_EVANS_CAFE'   );

INSERT INTO Modifiers
        (   ModifierId,                        ModifierType,                                                         RunOnce,   Permanent,   SubjectRequirementSetId   )
VALUES  (   'MOD_CSC_GP_EVANS_WATER_BAKERY',   'MODIFIER_PLAYER_CITIES_ADJUST_BUILDING_YIELD_CHANGE',               0,         1,           'REQSET_CSC_GP_EVANS_BAKERY'   ),
        (   'MOD_CSC_GP_EVANS_WIND_BAKERY',    'MODIFIER_PLAYER_CITIES_ADJUST_BUILDING_YIELD_CHANGE',               0,         1,           'REQSET_CSC_GP_EVANS_BAKERY'   ),
        (   'MOD_CSC_GP_EVANS_WATER_CAFE',     'MODIFIER_PLAYER_CITIES_ADJUST_BUILDING_YIELD_CHANGE',               0,         1,           'REQSET_CSC_GP_EVANS_CAFE'   ),
        (   'MOD_CSC_GP_EVANS_WIND_CAFE',      'MODIFIER_PLAYER_CITIES_ADJUST_BUILDING_YIELD_CHANGE',               0,         1,           'REQSET_CSC_GP_EVANS_CAFE'   ),
        (   'MOD_CSC_GP_EVANS_STEAM',          'MODIFIER_PLAYER_GRANT_SPECIFIC_TECH_BOOST',                         1,         1,           NULL   ),
        (   'MOD_CSC_GP_DATINI_PRODUCTION',    'MODIFIER_SINGLE_CITY_ADJUST_TRADE_ROUTE_YIELD_FOR_INTERNATIONAL',   1,         1,           NULL   ),
        (   'MOD_CSC_GP_GENROKU_ACTIVE',       'MODIFIER_PLAYER_ADJUST_PROPERTY',                                  0,         1,           NULL   );

INSERT INTO ModifierArguments
        (   ModifierId,                        Name,             Value   )
VALUES  (   'MOD_CSC_GP_EVANS_WATER_BAKERY',   'BuildingType',   'BUILDING_CSC_BAKERS_WATER_MILL'   ),
        (   'MOD_CSC_GP_EVANS_WATER_BAKERY',   'YieldType',      'YIELD_PRODUCTION'   ),
        (   'MOD_CSC_GP_EVANS_WATER_BAKERY',   'Amount',         1   ),
        (   'MOD_CSC_GP_EVANS_WIND_BAKERY',    'BuildingType',   'BUILDING_CSC_BAKERS_WIND_MILL'   ),
        (   'MOD_CSC_GP_EVANS_WIND_BAKERY',    'YieldType',      'YIELD_PRODUCTION'   ),
        (   'MOD_CSC_GP_EVANS_WIND_BAKERY',    'Amount',         1   ),
        (   'MOD_CSC_GP_EVANS_WATER_CAFE',     'BuildingType',   'BUILDING_CSC_BAKERS_WATER_MILL'   ),
        (   'MOD_CSC_GP_EVANS_WATER_CAFE',     'YieldType',      'YIELD_PRODUCTION'   ),
        (   'MOD_CSC_GP_EVANS_WATER_CAFE',     'Amount',         1   ),
        (   'MOD_CSC_GP_EVANS_WIND_CAFE',      'BuildingType',   'BUILDING_CSC_BAKERS_WIND_MILL'   ),
        (   'MOD_CSC_GP_EVANS_WIND_CAFE',      'YieldType',      'YIELD_PRODUCTION'   ),
        (   'MOD_CSC_GP_EVANS_WIND_CAFE',      'Amount',         1   ),
        (   'MOD_CSC_GP_EVANS_STEAM',          'TechType',       'TECH_STEAM_POWER'   ),
        (   'MOD_CSC_GP_DATINI_PRODUCTION',    'YieldType',      'YIELD_PRODUCTION'   ),
        (   'MOD_CSC_GP_DATINI_PRODUCTION',    'Amount',         1   ),
        (   'MOD_CSC_GP_GENROKU_ACTIVE',       'Key',            'CSC_GP_GENROKU_ACTIVE'   ),
        (   'MOD_CSC_GP_GENROKU_ACTIVE',       'Amount',         1   );

-- The completed Quarter gates activation. Bind empire benefits directly to
-- the activating player so a later city transfer cannot move the network.
-- Reuse Marco Polo's capacity and Fugger's speed-scaled purse. The
-- international Production goes through the native Sukiennice yield path.
INSERT INTO GreatPersonIndividualActionModifiers
        (   GreatPersonIndividualType,                         ModifierId,                                  AttachmentTargetType   )
VALUES  (   'GREAT_PERSON_INDIVIDUAL_CSC_FRANCESCO_DATINI',     'GREATPERSON_EXTRA_TRADE_ROUTE_CAPACITY',     'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_PLAYER'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_FRANCESCO_DATINI',     'MOD_CSC_GP_DATINI_PRODUCTION',               'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_CITY'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_YAEZAKIYA_GENROKU',    'GREATPERSON_GOLD_SMALL',                     'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_PLAYER'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_YAEZAKIYA_GENROKU',    'MOD_CSC_GP_GENROKU_ACTIVE',                  'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_PLAYER'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_OLIVER_EVANS',         'MOD_CSC_GP_EVANS_STEAM',                     'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_PLAYER'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_OLIVER_EVANS',         'MOD_CSC_GP_EVANS_WATER_BAKERY',              'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_PLAYER'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_OLIVER_EVANS',         'MOD_CSC_GP_EVANS_WIND_BAKERY',               'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_PLAYER'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_OLIVER_EVANS',         'MOD_CSC_GP_EVANS_WATER_CAFE',                'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_PLAYER'   ),
        (   'GREAT_PERSON_INDIVIDUAL_CSC_OLIVER_EVANS',         'MOD_CSC_GP_EVANS_WIND_CAFE',                 'GREAT_PERSON_ACTION_ATTACHMENT_TARGET_PLAYER'   );

-- Use the very same Stage 3 producer and supply gate as ordinary medicine.
-- Genroku adds a player condition and a domestic-only count, not a second
-- Apothecary or Alchemist sale. His payment remains independent of optional
-- ordinary Quarter Gold. The late route reader validates both endpoints.
INSERT INTO CSC_TradeRouteChannels
    (
        ChannelId, QuarterKey, ProducerBuildingType, SupplyModifierId, RequireProducerBuilding,
        ImportField, ExportField, ImportProperty, ExportProperty, DomesticPlayerProperty, MaxBit
    )
SELECT  'GP_GENROKU', QuarterKey, ProducerBuildingType, SupplyModifierId, RequireProducerBuilding,
        'ImportGenrokuRoute', 'ExportGenrokuRoute', 'CSC_GP_GENROKU_IMPORT', 'CSC_GP_GENROKU_EXPORT',
        'CSC_GP_GENROKU_ACTIVE', 4096
FROM CSC_TradeRouteChannels WHERE ChannelId = 'APOTHECARIES_APOTHECARY';

INSERT INTO CSC_TradeRoutePayoutBindings
        (   ChannelId,      LegKey,            Recipient,       ModifierId   )
VALUES  (   'GP_GENROKU',   'IMPORT_YIELD',    'ORIGIN',        'MOD_CSC_GP_GENROKU_SCIENCE'   ),
        (   'GP_GENROKU',   'EXPORT_GOLD',     'DESTINATION',   'MOD_CSC_GP_GENROKU_GOLD'   );

-- City Center plot flags use the synchronized route receiver. A large hub
-- can serve over 31 domestic routes. Include bit 4096 for the scanner's
-- maximum snapshot, even when every route feeds the same city.
CREATE TEMP TABLE CSC_GenrokuBits AS
SELECT B.Recipient, X.Bit,
       B.ModifierId || CASE WHEN X.Bit = 1 THEN '' ELSE '_BIT_' || X.Bit END AS ModifierId,
       CASE WHEN B.Recipient = 'ORIGIN' THEN C.ImportProperty ELSE C.ExportProperty END || '_BIT_' || X.Bit AS Flag
FROM CSC_TradeRoutePayoutBindings B JOIN CSC_TradeRouteChannels C USING (ChannelId)
JOIN CSC_TradeRouteCounterBits X ON X.Bit <= C.MaxBit
WHERE B.ChannelId = 'GP_GENROKU';

INSERT INTO Requirements (RequirementId, RequirementType)
SELECT 'REQ_' || Flag, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_GenrokuBits ORDER BY Flag;

INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT 'REQ_' || Flag, 'PropertyName', Flag FROM CSC_GenrokuBits
UNION ALL
SELECT 'REQ_' || Flag, 'PropertyMinimum', 1 FROM CSC_GenrokuBits;

INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT 'REQSET_' || Flag, 'REQUIREMENTSET_TEST_ALL' FROM CSC_GenrokuBits ORDER BY Flag;

INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT 'REQSET_' || Flag, 'REQ_' || Flag FROM CSC_GenrokuBits ORDER BY Flag;

INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT ModifierId, CASE WHEN Recipient = 'ORIGIN' THEN 'MODIFIER_SINGLE_CITY_ADJUST_YIELD_CHANGE'
                        ELSE 'MODIFIER_BUILDING_YIELD_CHANGE' END, 'REQSET_' || Flag
FROM CSC_GenrokuBits ORDER BY ModifierId;

INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT ModifierId, 'Amount', Bit FROM CSC_GenrokuBits
UNION ALL
SELECT ModifierId, 'YieldType', CASE WHEN Recipient = 'ORIGIN' THEN 'YIELD_SCIENCE' ELSE 'YIELD_GOLD' END
FROM CSC_GenrokuBits
UNION ALL
SELECT ModifierId, 'BuildingType', 'BUILDING_CSC_APOTHECARIES_APOTHECARY'
FROM CSC_GenrokuBits WHERE Recipient = 'DESTINATION';

INSERT INTO DistrictModifiers (DistrictType, ModifierId)
SELECT 'DISTRICT_CITY_CENTER', ModifierId FROM CSC_GenrokuBits ORDER BY ModifierId;

DROP TABLE CSC_GenrokuBits;
