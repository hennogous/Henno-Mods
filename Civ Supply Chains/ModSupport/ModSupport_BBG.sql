-- BBG 7.5.1 attaches these after Bakers removes the City Center Water Mill.
-- Leave both Quarter Mills on CSC's adjacency economy. Babylon's Palgum
-- shares the Farm modifier, so remove only the two obsolete attachments.
DELETE FROM BuildingModifiers
WHERE BuildingType = 'BUILDING_WATER_MILL'
    AND ModifierId IN ('BBG_WATERMILL_PRODUCTION_FARM', 'BBG_WATERMILL_PRODUCTION_TERRACE_FARM')
    AND NOT EXISTS (SELECT 1 FROM Buildings WHERE BuildingType = 'BUILDING_WATER_MILL');
