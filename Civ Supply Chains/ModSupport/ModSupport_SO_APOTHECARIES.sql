-- Oceans defines Kelp as a feature. Allow it in the same material gate as
-- tagged resources so supply, inputs and returns all use the same test.
-- Run after transaction compilation and before the adjacency and host readers.
INSERT INTO CSC_AdjacencyRules
        (   ID, DistrictType, AdjacencyType, CustomAdjacentObject, MustOwn, DistrictModifiers   )
SELECT  'CSC_APOTHECARIES_PRODUCTION_FROM_KELP', 'DISTRICT_CSC_APOTHECARIES_QUARTER',
        'FROM_RINGS_CAO_FEATURE', FeatureType, 1, 1
FROM Features
WHERE FeatureType = 'FEATURE_SUK_KELP';

INSERT INTO RequirementSets
        (   RequirementSetId, RequirementSetType   )
SELECT  'REQSET_CSC_APOTHECARIES_BASE_OR_KELP', 'REQUIREMENTSET_TEST_ANY'
FROM Features
WHERE FeatureType = 'FEATURE_SUK_KELP';

INSERT INTO Requirements
        (   RequirementId, RequirementType   )
SELECT  'REQ_CSC_APOTHECARIES_BASE_RESOURCE', 'REQUIREMENT_PLOT_RESOURCE_TAG_MATCHES'
FROM Features WHERE FeatureType = 'FEATURE_SUK_KELP'
UNION ALL
SELECT  'REQ_CSC_APOTHECARIES_KELP', 'REQUIREMENT_PLOT_FEATURE_TYPE_MATCHES'
FROM Features WHERE FeatureType = 'FEATURE_SUK_KELP';

INSERT INTO RequirementArguments
        (   RequirementId, Name, Value   )
SELECT  'REQ_CSC_APOTHECARIES_BASE_RESOURCE', 'Tag', 'CLASS_CSC_APOTHECARIES_BASE'
FROM Features WHERE FeatureType = 'FEATURE_SUK_KELP'
UNION ALL
SELECT  'REQ_CSC_APOTHECARIES_KELP', 'FeatureType', FeatureType
FROM Features WHERE FeatureType = 'FEATURE_SUK_KELP';

INSERT INTO RequirementSetRequirements
        (   RequirementSetId, RequirementId   )
SELECT  'REQSET_CSC_APOTHECARIES_BASE_OR_KELP', RequirementId
FROM Requirements
WHERE RequirementId IN ('REQ_CSC_APOTHECARIES_KELP', 'REQ_CSC_APOTHECARIES_BASE_RESOURCE');

UPDATE Requirements
SET RequirementType = 'REQUIREMENT_REQUIREMENTSET_IS_MET'
WHERE RequirementId = 'REQ_CSC_APOTHECARIES_PLOT_HAS_MATERIAL_BASE'
AND EXISTS (SELECT 1 FROM Features WHERE FeatureType = 'FEATURE_SUK_KELP');

UPDATE RequirementArguments
SET Name = 'RequirementSetId', Value = 'REQSET_CSC_APOTHECARIES_BASE_OR_KELP'
WHERE RequirementId = 'REQ_CSC_APOTHECARIES_PLOT_HAS_MATERIAL_BASE' AND Name = 'Tag'
AND EXISTS (SELECT 1 FROM Features WHERE FeatureType = 'FEATURE_SUK_KELP');

-- Include boats on Fish or Crabs growing in Kelp and any valid feature hosts.
-- Never grant a new improvement permission or duplicate a material transaction.
INSERT OR IGNORE INTO ImprovementModifiers
        (   ImprovementType, ModifierId   )
SELECT DISTINCT hosts.ImprovementType, b.RootModifierId
FROM (
    SELECT ImprovementType FROM Improvement_ValidFeatures WHERE FeatureType = 'FEATURE_SUK_KELP'
    UNION
    SELECT i.ImprovementType FROM Improvement_ValidResources i
    JOIN Resource_ValidFeatures r ON r.ResourceType = i.ResourceType
    WHERE r.FeatureType = 'FEATURE_SUK_KELP'
) hosts
JOIN CSC_MaterialTransactionBindings b ON b.TransactionId = 'CSC_APOTHECARIES_HERBALIST_BASE'
    AND b.LegKey = 'INPUT_ORDINARY'
WHERE hosts.ImprovementType NOT IN ('IMPROVEMENT_INDUSTRY', 'IMPROVEMENT_CORPORATION');
