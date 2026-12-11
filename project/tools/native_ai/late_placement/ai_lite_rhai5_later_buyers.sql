-- Workshop-only experiment. When a supplied Quarter and a working
-- customer district meet, forecast the next legal customer investment.
-- Resolve the exchange first. District adjacency on its own is insufficient.
-- Keep unique buyers and one prerequisite step in the same host family.
CREATE TABLE CSC_AI_RH_CustomerSteps AS
WITH Buyers AS (
    SELECT DISTINCT i.QuarterKey, i.DistrictType, i.BuildingType AS Buyer,
           t.SourceBuildingType AS Seller
    FROM CSC_AI_LightInvestments i
    LEFT JOIN BuildingReplaces r ON r.CivUniqueBuildingType = i.BuildingType
    JOIN CSC_BuildingTransactions t ON t.QuarterKey = i.QuarterKey
        AND t.PartnerBuildingType IN (i.BuildingType, r.ReplacesBuildingType)
        AND t.SpatialRule = 'ADJACENT_OWNED'
    JOIN CSC_AI_LightInvestments p ON p.QuarterKey = i.QuarterKey
        AND p.BuildingType = t.SourceBuildingType AND p.Role = 'producer' AND p.Stage = 3
    WHERE i.Role = 'customer' AND i.Stage = 3
), Steps AS (
    SELECT b.*, b.Buyer AS Step, 0 AS Depth FROM Buyers b
    UNION
    SELECT b.*, p.PrereqBuilding, 1 FROM Buyers b JOIN BuildingPrereqs p ON p.Building = b.Buyer
    UNION
    SELECT b.*, r.CivUniqueBuildingType, 1
    FROM Buyers b JOIN BuildingPrereqs p ON p.Building = b.Buyer
    JOIN BuildingReplaces r ON r.ReplacesBuildingType = p.PrereqBuilding
)
SELECT s.* FROM Steps s JOIN Buildings b ON b.BuildingType = s.Step
LEFT JOIN DistrictReplaces d ON d.CivUniqueDistrictType = s.DistrictType
LEFT JOIN DistrictReplaces h ON h.CivUniqueDistrictType = b.PrereqDistrict
WHERE COALESCE(h.ReplacesDistrictType, b.PrereqDistrict) = COALESCE(d.ReplacesDistrictType, s.DistrictType)
  AND b.IsWonder = 0 AND b.MustPurchase = 0;

-- Reuse the city writer, its human exclusion and its missing-building
-- requirement. One Market can serve multiple industries. Define its
-- modifier once and leave any earlier-stage valuation intact.
CREATE TEMP TABLE CSC_AI_RH_BuyerRules AS
SELECT DISTINCT Step, 'CSC_AI_READY_' || Step AS Rule
FROM CSC_AI_RH_CustomerSteps
WHERE NOT EXISTS (SELECT 1 FROM Modifiers WHERE ModifierId = 'CSC_AI_READY_' || Step);

INSERT INTO Requirements(RequirementId, RequirementType, Inverse)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES', 0 FROM CSC_AI_RH_BuyerRules UNION ALL
SELECT Rule || '_MISSING', 'REQUIREMENT_CITY_HAS_BUILDING', 1 FROM CSC_AI_RH_BuyerRules;
INSERT INTO RequirementArguments(RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_AI_RH_BuyerRules UNION ALL
SELECT Rule, 'PropertyMinimum', '1' FROM CSC_AI_RH_BuyerRules UNION ALL
SELECT Rule || '_MISSING', 'BuildingType', Step FROM CSC_AI_RH_BuyerRules;
INSERT INTO RequirementSets(RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_AI_RH_BuyerRules;
INSERT INTO RequirementSetRequirements(RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_AI_RH_BuyerRules UNION ALL
SELECT Rule, Rule || '_MISSING' FROM CSC_AI_RH_BuyerRules UNION ALL
SELECT Rule, 'CSC_AI_READY_COMPUTER' FROM CSC_AI_RH_BuyerRules;
INSERT INTO Modifiers(ModifierId, ModifierType, OwnerRequirementSetId)
SELECT Rule, 'MODIFIER_BUILDING_YIELD_CHANGE', Rule FROM CSC_AI_RH_BuyerRules;
INSERT INTO ModifierArguments(ModifierId, Name, Value)
SELECT Rule, 'BuildingType', Step FROM CSC_AI_RH_BuyerRules UNION ALL
SELECT Rule, 'YieldType', 'YIELD_CSC_AI_PLACEMENT' FROM CSC_AI_RH_BuyerRules UNION ALL
SELECT Rule, 'Amount', '48' FROM CSC_AI_RH_BuyerRules;
DROP TABLE CSC_AI_RH_BuyerRules;
