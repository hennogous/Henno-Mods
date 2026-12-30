-- These two objectives belong only to the standard tree. Grand Eras
-- keeps its naval challenge and moves the alliance objective to Physics.
UPDATE Boosts
SET BoostClass = 'BOOST_TRIGGER_NONE_LATE_GAME_CRITICAL_TECH',
    TriggerDescription = 'LOC_CSC_NAVAL_TRADITION_TRIGGER',
    TriggerLongDescription = 'LOC_CSC_NAVAL_TRADITION_STORY',
    Unit1Type = NULL,
    NumItems = 1
WHERE CivicType = 'CIVIC_NAVAL_TRADITION' AND BoostClass = 'BOOST_TRIGGER_KILL_WITH'
    AND TriggerDescription = 'LOC_BOOST_TRIGGER_NAVAL_TRADITION' AND Unit1Type = 'UNIT_QUADRIREME'
    AND RequirementSetId IS NULL;

UPDATE Boosts
SET BoostClass = 'BOOST_TRIGGER_NONE_LATE_GAME_CRITICAL_TECH',
    TriggerDescription = 'LOC_CSC_CHEMISTRY_TRIGGER',
    TriggerLongDescription = 'LOC_CSC_CHEMISTRY_STORY',
    NumItems = 1
WHERE TechnologyType = 'TECH_CHEMISTRY' AND BoostClass = 'BOOST_TRIGGER_HAVE_ALLIANCE_LEVEL_X'
    AND TriggerDescription = 'LOC_BOOST_TRIGGER_CHEMISTRY' AND NumItems = 2 AND RequirementSetId IS NULL;
