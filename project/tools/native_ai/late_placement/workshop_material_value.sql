-- Experimental AI Lite + RHAI5 v5.222 profile, appended to the frozen Lite SQL.
-- RH_DPL.KeyNames reads literal resource names from the requirements of
-- civilization trait modifiers. RH_DPL.OverCost then charges its own +15
-- removal cost for that resource (whether improved or raw). The Workshop
-- applies the cost empire-wide. Only list harvestable, mapped inputs, and
-- compare displacement outside Quarter cities in the matched game.
CREATE TEMP TABLE CSC_TrialMaterialInterest AS
SELECT DISTINCT s.ResourceType
FROM CSC_AI_LightSupply s
JOIN Resource_Harvests h ON h.ResourceType = s.ResourceType
WHERE EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 1);

-- Use one hidden marker on major civilizations. RH_DPL.Traits reads their
-- explicit rows and does not walk the base leader's inherited traits.
INSERT INTO Types (Type, Kind)
SELECT 'TRAIT_CSC_AI_MATERIAL_INTEREST', 'KIND_TRAIT'
WHERE EXISTS (SELECT 1 FROM CSC_TrialMaterialInterest);
INSERT INTO Traits (TraitType, InternalOnly)
SELECT Type, 1 FROM Types WHERE Type = 'TRAIT_CSC_AI_MATERIAL_INTEREST';
INSERT INTO CivilizationTraits (CivilizationType, TraitType)
SELECT c.CivilizationType, t.TraitType
FROM Civilizations c CROSS JOIN Traits t
WHERE c.StartingCivilizationLevelType = 'CIVILIZATION_LEVEL_FULL_CIV'
AND t.TraitType = 'TRAIT_CSC_AI_MATERIAL_INTEREST';

-- The Workshop reads both requirement sets from the database irrespective
-- of their result. Firaxis evaluates the inverted always-met owner gate,
-- so the property never activates. The owner collection has one subject.
INSERT INTO Requirements (RequirementId, RequirementType, Inverse)
SELECT 'CSC_AI_MATERIAL_MARKER_DISABLED', 'REQUIREMENT_ALWAYS_MET', 1
FROM Traits WHERE TraitType = 'TRAIT_CSC_AI_MATERIAL_INTEREST'
UNION ALL SELECT 'CSC_AI_MATERIAL_KEY_' || ResourceType, 'REQUIREMENT_PLAYER_HAS_RESOURCE_VISIBILITY', 0
FROM CSC_TrialMaterialInterest;
INSERT INTO RequirementArguments (RequirementId, Name, Value)
SELECT 'CSC_AI_MATERIAL_KEY_' || ResourceType, 'ResourceType', ResourceType
FROM CSC_TrialMaterialInterest;
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT 'CSC_AI_MATERIAL_NEVER_ACTIVE', 'REQUIREMENTSET_TEST_ALL'
FROM Traits WHERE TraitType = 'TRAIT_CSC_AI_MATERIAL_INTEREST'
UNION ALL SELECT 'CSC_AI_MATERIAL_KEYS', 'REQUIREMENTSET_TEST_ANY'
FROM Traits WHERE TraitType = 'TRAIT_CSC_AI_MATERIAL_INTEREST';
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT 'CSC_AI_MATERIAL_NEVER_ACTIVE', 'CSC_AI_MATERIAL_MARKER_DISABLED'
FROM Traits WHERE TraitType = 'TRAIT_CSC_AI_MATERIAL_INTEREST'
UNION ALL SELECT 'CSC_AI_MATERIAL_KEYS', 'CSC_AI_MATERIAL_KEY_' || ResourceType
FROM CSC_TrialMaterialInterest;
INSERT INTO Modifiers (ModifierId, ModifierType, OwnerRequirementSetId, SubjectRequirementSetId)
SELECT 'MOD_CSC_AI_MATERIAL_INTEREST', 'MODIFIER_PLAYER_ADJUST_PROPERTY',
       'CSC_AI_MATERIAL_NEVER_ACTIVE', 'CSC_AI_MATERIAL_KEYS'
FROM Traits WHERE TraitType = 'TRAIT_CSC_AI_MATERIAL_INTEREST';
INSERT INTO ModifierArguments (ModifierId, Name, Value)
SELECT 'MOD_CSC_AI_MATERIAL_INTEREST', 'Key', 'CSC_AI_MATERIAL_MARKER'
FROM Traits WHERE TraitType = 'TRAIT_CSC_AI_MATERIAL_INTEREST'
UNION ALL SELECT 'MOD_CSC_AI_MATERIAL_INTEREST', 'Amount', 0
FROM Traits WHERE TraitType = 'TRAIT_CSC_AI_MATERIAL_INTEREST';
INSERT INTO TraitModifiers (TraitType, ModifierId)
SELECT TraitType, 'MOD_CSC_AI_MATERIAL_INTEREST'
FROM Traits WHERE TraitType = 'TRAIT_CSC_AI_MATERIAL_INTEREST';

DROP TABLE CSC_TrialMaterialInterest;
