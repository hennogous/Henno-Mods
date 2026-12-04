-- Diagnostic-only probe for the recorded Dumbarton Holy Site choice. The six
-- stock descriptors give one private yield on plot 1362 and zero on each
-- surveyed rival. Weight that yield after native per-record rounding so the
-- stronger probe retains the checked geometry. No ordinary yield changes.
INSERT INTO Types (Type, Kind)
VALUES ('YIELD_CSC_AI_CUSTOMER_DOSE', 'KIND_YIELD');

INSERT INTO Yields (YieldType, Name, IconString, OccupiedCityChange, DefaultValue)
SELECT 'YIELD_CSC_AI_CUSTOMER_DOSE', Name, IconString, OccupiedCityChange, 6
FROM Yields WHERE YieldType = 'YIELD_CSC_AI_PLACEMENT';

INSERT INTO AiFavoredItems (ListType, Item, Favored, Value)
SELECT ListType, 'YIELD_CSC_AI_CUSTOMER_DOSE', Favored, Value
FROM AiFavoredItems WHERE ListType = 'DefaultYieldBias' AND Item = 'YIELD_CSC_AI_PLACEMENT';

CREATE TEMP TABLE CSC_AI_DumbartonDose AS
WITH Terms (Clue, Amount, TilesRequired) AS (VALUES
    ('FEATURE_FLOODPLAINS_PLAINS',  1, 2),
    ('FEATURE_FOREST',            -1, 1),
    ('TERRAIN_DESERT',             1, 1),
    ('TERRAIN_DESERT_HILLS',      -1, 1),
    ('TERRAIN_PLAINS',            -1, 4),
    ('TERRAIN_PLAINS',             1, 3))
SELECT m.ModifierId AS Source,
       'CSC_AI_SERVICE_SITE_DOSE_' || Clue || '_' || TilesRequired AS Rule,
       m.ModifierType AS ModifierType,
       Amount,
       TilesRequired
FROM Terms JOIN Modifiers m ON m.ModifierId = 'CSC_AI_CUSTOMER_HINT_DISTRICT_HOLY_SITE__' || Clue;

INSERT INTO Requirements (RequirementId, RequirementType)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_AI_DumbartonDose;
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_AI_DumbartonDose
UNION ALL SELECT Rule, 'PropertyMinimum', 1 FROM CSC_AI_DumbartonDose;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_DumbartonDose;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_AI_DumbartonDose;
INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT Rule, ModifierType, Rule FROM CSC_AI_DumbartonDose;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT s.Rule, a.Name, CASE a.Name
    WHEN 'Amount' THEN s.Amount
    WHEN 'YieldType' THEN 'YIELD_CSC_AI_CUSTOMER_DOSE'
    ELSE a.Value END
FROM CSC_AI_DumbartonDose s JOIN ModifierArguments a ON a.ModifierId = s.Source
UNION ALL SELECT Rule, 'TilesRequired', TilesRequired FROM CSC_AI_DumbartonDose WHERE TilesRequired > 1;

DROP TABLE CSC_AI_DumbartonDose;
