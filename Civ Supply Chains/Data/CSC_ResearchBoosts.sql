-- Standard tree only. Match the shipped objectives before handing them to
-- CSC_ResearchBoosts.lua. Preserve BoostID and Boost so the engine still owns
-- percentages, one-time awards, other boost sources and notifications.
UPDATE Boosts
SET BoostClass = 'BOOST_TRIGGER_NONE_LATE_GAME_CRITICAL_TECH',
    TriggerDescription = 'LOC_CSC_' || SUBSTR(CivicType, 7) || '_TRIGGER',
    TriggerLongDescription = 'LOC_CSC_' || SUBSTR(CivicType, 7) || '_STORY',
    Unit1Type = NULL,
    BuildingType = NULL,
    ImprovementType = NULL,
    NumItems = 1
WHERE TriggerDescription = 'LOC_BOOST_TRIGGER_' || SUBSTR(CivicType, 7)
    AND RequirementSetId IS NULL
    AND (
        (CivicType = 'CIVIC_FEUDALISM' AND BoostClass = 'BOOST_TRIGGER_HAVE_X_IMPROVEMENTS'
            AND ImprovementType = 'IMPROVEMENT_FARM' AND NumItems = 6)
        OR (CivicType = 'CIVIC_NAVAL_TRADITION' AND BoostClass = 'BOOST_TRIGGER_KILL_WITH'
            AND Unit1Type = 'UNIT_QUADRIREME')
        OR (CivicType = 'CIVIC_GUILDS' AND BoostClass = 'BOOST_TRIGGER_HAVE_X_BUILDINGS'
            AND BuildingType = 'BUILDING_MARKET' AND NumItems = 2)
        OR (CivicType = 'CIVIC_OPERA_BALLET' AND BoostClass = 'BOOST_TRIGGER_HAVE_X_BUILDINGS'
            AND BuildingType = 'BUILDING_MUSEUM_ART' AND NumItems = 1)
    );

UPDATE Boosts
SET BoostClass = 'BOOST_TRIGGER_NONE_LATE_GAME_CRITICAL_TECH',
    TriggerDescription = 'LOC_CSC_CHEMISTRY_TRIGGER',
    TriggerLongDescription = 'LOC_CSC_CHEMISTRY_STORY',
    NumItems = 1
WHERE TechnologyType = 'TECH_CHEMISTRY' AND BoostClass = 'BOOST_TRIGGER_HAVE_ALLIANCE_LEVEL_X'
    AND TriggerDescription = 'LOC_BOOST_TRIGGER_CHEMISTRY' AND NumItems = 2 AND RequirementSetId IS NULL;

-- Each property belongs to the producer's city. Test the same supply and
-- customer requirements as its Service, before the research gate. For Opera
-- only the Amphitheater counts, even if a later Wonder is already present.
INSERT INTO Requirements
        (   RequirementId,                      RequirementType   )
VALUES  (   'REQ_CSC_BOOST_ADJ_AMPHITHEATER',   'REQUIREMENT_COLLECTION_COUNT_ATLEAST'   );

INSERT INTO RequirementArguments
        (   RequirementId,                      Name,                 Value   )
VALUES  (   'REQ_CSC_BOOST_ADJ_AMPHITHEATER',   'CollectionType',     'COLLECTION_PLAYER_DISTRICTS'   ),
        (   'REQ_CSC_BOOST_ADJ_AMPHITHEATER',   'Count',              1   ),
        (   'REQ_CSC_BOOST_ADJ_AMPHITHEATER',   'RequirementSetId',   'REQSET_CSC_TAILORS_ADJ_THEATER_AMPHITHEATER'   );

-- Guilds counts trades across the empire without requiring customers. Either
-- Mill can supply the milling flag. The other four flags each describe one
-- complete relationship, so different cities cannot pool partial conditions.
CREATE TEMP TABLE CSC_ResearchProducers (Objective TEXT, Producer TEXT);

INSERT INTO CSC_ResearchProducers
        (   Objective,               Producer   )
VALUES  (   'FEUDALISM',             'BAKERS_WATER_MILL'   ),
        (   'FEUDALISM',             'BAKERS_WIND_MILL'   ),
        (   'NAVAL_TRADITION',       'TAILORS_TEXTILE_WORKSHOP'   ),
        (   'OPERA_BALLET',          'TAILORS_FASHION_HOUSE'   ),
        (   'CHEMISTRY',             'APOTHECARIES_ALCHEMIST'   ),
        (   'GUILDS_BAKERS',         'BAKERS_WATER_MILL'   ),
        (   'GUILDS_BAKERS',         'BAKERS_WIND_MILL'   ),
        (   'GUILDS_TAILORS',        'TAILORS_TEXTILE_WORKSHOP'   ),
        (   'GUILDS_APOTHECARIES',   'APOTHECARIES_HERBALIST'   );

INSERT INTO RequirementSets
        (   RequirementSetId,   RequirementSetType   )
SELECT DISTINCT 'REQSET_CSC_BOOST_' || Objective, 'REQUIREMENTSET_TEST_ALL'
FROM CSC_ResearchProducers;

INSERT INTO RequirementSetRequirements
        (   RequirementSetId,                         RequirementId   )
VALUES  (   'REQSET_CSC_BOOST_FEUDALISM',             'REQ_CSC_BAKERS_ADJ_PLOT_HAS_IMPROVED_BASE'   ),
        (   'REQSET_CSC_BOOST_FEUDALISM',             'REQ_CSC_BAKERS_HAS_ADJ_STAGE_2_SERVICE_CUSTOMER'   ),
        (   'REQSET_CSC_BOOST_NAVAL_TRADITION',       'REQ_CSC_TAILORS_ADJ_PLOT_HAS_IMPROVED_BASE'   ),
        (   'REQSET_CSC_BOOST_NAVAL_TRADITION',       'REQ_CSC_TAILORS_HAS_ADJ_STAGE_2_SERVICE_CUSTOMER'   ),
        (   'REQSET_CSC_BOOST_OPERA_BALLET',          'REQ_CSC_TAILORS_STAGE_4_SUPPLY_PREREQ'   ),
        (   'REQSET_CSC_BOOST_OPERA_BALLET',          'REQ_CSC_BOOST_ADJ_AMPHITHEATER'   ),
        (   'REQSET_CSC_BOOST_CHEMISTRY',             'REQ_CSC_APOTHECARIES_STAGE_4_SUPPLY_PREREQ'   ),
        (   'REQSET_CSC_BOOST_CHEMISTRY',             'REQ_CSC_APOTHECARIES_HAS_ADJ_STAGE_4_SERVICE_CUSTOMER'   ),
        (   'REQSET_CSC_BOOST_GUILDS_BAKERS',         'REQ_CSC_BAKERS_ADJ_PLOT_HAS_IMPROVED_BASE'   ),
        (   'REQSET_CSC_BOOST_GUILDS_TAILORS',        'REQ_CSC_TAILORS_ADJ_PLOT_HAS_IMPROVED_BASE'   ),
        (   'REQSET_CSC_BOOST_GUILDS_APOTHECARIES',   'REQ_CSC_APOTHECARIES_ADJ_PLOT_HAS_IMPROVED_BASE'   );

INSERT INTO Modifiers
        (   ModifierId,   ModifierType,   OwnerRequirementSetId   )
SELECT DISTINCT 'MOD_CSC_BOOST_' || Objective, 'MODIFIER_SINGLE_CITY_ADJUST_PROPERTY', 'REQSET_CSC_BOOST_' || Objective
FROM CSC_ResearchProducers;

INSERT INTO ModifierArguments
        (   ModifierId,   Name,   Value   )
SELECT DISTINCT 'MOD_CSC_BOOST_' || Objective, 'Key', 'CSC_BOOST_' || Objective FROM CSC_ResearchProducers
UNION ALL
SELECT DISTINCT 'MOD_CSC_BOOST_' || Objective, 'Amount', 1 FROM CSC_ResearchProducers;

INSERT INTO BuildingModifiers
        (   BuildingType,   ModifierId   )
SELECT 'BUILDING_CSC_' || Producer, 'MOD_CSC_BOOST_' || Objective FROM CSC_ResearchProducers;

DROP TABLE CSC_ResearchProducers;
