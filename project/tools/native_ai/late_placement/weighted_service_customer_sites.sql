-- Stock terrain and feature descriptors for the bounded exact site search.
-- Their unit amounts keep native count rounding intact. A separate yield
-- prices the signed result at the weight that moved Dumbarton's Holy Site.
INSERT INTO Types (Type, Kind)
VALUES ('YIELD_CSC_AI_CUSTOMER_SITE', 'KIND_YIELD');

INSERT INTO Yields (YieldType, Name, IconString, OccupiedCityChange, DefaultValue)
SELECT 'YIELD_CSC_AI_CUSTOMER_SITE', Name, IconString, OccupiedCityChange, 6
FROM Yields WHERE YieldType = 'YIELD_CSC_AI_PLACEMENT';

INSERT INTO AiFavoredItems (ListType, Item, Favored, Value)
SELECT ListType, 'YIELD_CSC_AI_CUSTOMER_SITE', Favored, Value
FROM AiFavoredItems WHERE ListType = 'DefaultYieldBias' AND Item = 'YIELD_CSC_AI_PLACEMENT';

CREATE TEMP TABLE CSC_AI_WeightedServiceSiteRules AS
-- Discover ordinary hosts from the same Service anchors as the Lua
-- catalogue. This avoids creating descriptors for trade-only customers.
WITH RECURSIVE ServiceGates (RequirementSetId) AS (
    SELECT m.SubjectRequirementSetId
    FROM CSC_AbilityAttachModifiers a JOIN Modifiers m USING (ModifierId)
    WHERE a.AbilityIconTarget GLOB 'BUILDING_CSC_*_STAGE_?_SERVICE*' AND m.SubjectRequirementSetId IS NOT NULL
    UNION
    SELECT a.Value
    FROM ServiceGates g JOIN RequirementSetRequirements r USING (RequirementSetId)
    JOIN RequirementArguments a USING (RequirementId)
    WHERE a.Name = 'RequirementSetId'),
     ServiceHosts (DistrictType) AS (
    SELECT DISTINCT b.PrereqDistrict
    FROM ServiceGates g JOIN RequirementSetRequirements r USING (RequirementSetId)
    JOIN RequirementArguments a USING (RequirementId) JOIN Buildings b ON b.BuildingType = a.Value
    WHERE a.Name = 'BuildingType' AND b.PrereqDistrict <> 'DISTRICT_CITY_CENTER'),
     HostTypes (DistrictType) AS (
    SELECT DistrictType FROM ServiceHosts
    UNION SELECT CivUniqueDistrictType FROM DistrictReplaces WHERE ReplacesDistrictType IN ServiceHosts),
     Signs (Prefix, Amount) AS (VALUES ('P_', 1), ('N_', -1)),
     Thresholds (TilesRequired) AS (VALUES (1), (2), (3), (4))
SELECT m.ModifierId AS Source,
       'CSC_AI_SERVICE_SITE_WEIGHTED_' || SUBSTR(m.ModifierId, 22, INSTR(SUBSTR(m.ModifierId, 22), '__') + 1)
           || Signs.Prefix || SUBSTR(m.ModifierId, 23 + INSTR(SUBSTR(m.ModifierId, 22), '__'))
           || '_AT_' || Thresholds.TilesRequired AS Rule,
       m.ModifierType AS ModifierType,
       Signs.Amount AS Amount,
       Thresholds.TilesRequired AS TilesRequired
FROM Modifiers m CROSS JOIN Signs CROSS JOIN Thresholds
WHERE m.ModifierId GLOB 'CSC_AI_CUSTOMER_HINT_*' AND m.ModifierId NOT GLOB '*_PLUS_[23]'
    AND m.ModifierType IN ('MODIFIER_CSC_VOC_TERRAIN', 'MODIFIER_CSC_VOC_FEATURE')
    AND SUBSTR(m.ModifierId, 22, INSTR(SUBSTR(m.ModifierId, 22), '__') - 1) IN HostTypes;

INSERT INTO Requirements (RequirementId, RequirementType)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_AI_WeightedServiceSiteRules;
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_AI_WeightedServiceSiteRules
UNION ALL SELECT Rule, 'PropertyMinimum', 1 FROM CSC_AI_WeightedServiceSiteRules;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_WeightedServiceSiteRules;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_AI_WeightedServiceSiteRules;
INSERT INTO Modifiers (ModifierId, ModifierType, SubjectRequirementSetId)
SELECT Rule, ModifierType, Rule FROM CSC_AI_WeightedServiceSiteRules;
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT s.Rule, a.Name, CASE a.Name
    WHEN 'Amount' THEN s.Amount
    WHEN 'YieldType' THEN 'YIELD_CSC_AI_CUSTOMER_SITE'
    ELSE a.Value END
FROM CSC_AI_WeightedServiceSiteRules s JOIN ModifierArguments a ON a.ModifierId = s.Source
UNION ALL SELECT Rule, 'TilesRequired', TilesRequired
FROM CSC_AI_WeightedServiceSiteRules WHERE TilesRequired > 1;

DROP TABLE CSC_AI_WeightedServiceSiteRules;
