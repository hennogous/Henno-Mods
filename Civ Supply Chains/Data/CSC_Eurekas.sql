-- CSC removes the Water Mill and its dependent Construction boost. Grand Eras
-- moves the vanilla boosts itself, so this action only runs without that mod.
INSERT INTO Boosts
        (   TechnologyType,   Boost,   BoostClass,   BuildingType,   TriggerDescription,   TriggerLongDescription   )
SELECT
        'TECH_CONSTRUCTION',
        40,
        'BOOST_TRIGGER_CONSTRUCT_BUILDING',
        'BUILDING_WALLS',
        'LOC_CSC_CONSTRUCTION_TRIGGER',
        'LOC_CSC_CONSTRUCTION_STORY'
WHERE NOT EXISTS (SELECT 1 FROM Boosts WHERE TechnologyType = 'TECH_CONSTRUCTION');

-- The native district trigger accepts just one DistrictType. Keep Engineering's
-- boost value and let CSC_EngineeringEureka.lua check the combined total.
UPDATE Boosts
SET BoostClass = 'BOOST_TRIGGER_NONE_LATE_GAME_CRITICAL_TECH',
    BuildingType = NULL,
    NumItems = 2,
    TriggerDescription = 'LOC_CSC_ENGINEERING_TRIGGER',
    TriggerLongDescription = 'LOC_CSC_ENGINEERING_STORY'
WHERE TechnologyType = 'TECH_ENGINEERING'
    AND BoostClass = 'BOOST_TRIGGER_CONSTRUCT_BUILDING'
    AND BuildingType = 'BUILDING_WALLS';
