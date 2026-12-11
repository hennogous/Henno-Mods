-- Matched Workshop replay. Both arms use the same private building rules.
-- A damaged producer still exists. Let the inverted requirement fail as
-- soon as it functions again, even between two city reviews. Only the
-- treatment asks the existing city writer to open this gate for repairs.
INSERT INTO RequirementArguments(RequirementId, Name, Value)
SELECT DISTINCT r.RequirementId, 'MustBeFunctioning', '1'
FROM CSC_AI_LightInvestments i
JOIN Requirements r ON r.RequirementId = 'CSC_AI_READY_' || i.BuildingType || '_MISSING'
WHERE i.Role = 'producer' AND i.Stage IN (2, 3)
  AND r.RequirementType = 'REQUIREMENT_CITY_HAS_BUILDING' AND r.Inverse = 1;
