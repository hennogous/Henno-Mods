-- Extended Eras (999) and Grand Eras (14000) set existing boosts to 25%.
-- CSC can restore the missing Spinning Wheel Eureka later (16000). Only
-- adjust the default amount on CSC's objective, preserving other overrides.
UPDATE Boosts
SET Boost = 25
WHERE TechnologyType = 'TECH_6T_SPINNING_WHEEL'
    AND TriggerDescription = 'LOC_CSC_6T_SPINNING_WHEEL_TRIGGER'
    AND BuildingType = 'BUILDING_CSC_TAILORS_TEXTILE_WORKSHOP'
    AND NumItems = 2
    AND Boost = 40;
