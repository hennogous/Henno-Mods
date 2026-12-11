-- Diagnostic only. A private production signal for a particular Quarter
-- after placement. Leave every original placement modifier and amount
-- alone. Separate IDs ensure a saved +6 attachment cannot mask a change
-- of strength on reload. No spendable yield or district cost changes.
--
-- Valencia's +12 adjacency added 186 points to a 14,597-point contract.
-- At that local rate, 96 and 240 units would be about 10% and 25%.
-- These are calibration probes. Other cities may value them differently.
-- Divide by neighboring districts so crowded locations do not receive
-- six times the intended offer. The control keeps six per neighbor.
CREATE TEMP TABLE CSC_FoundationSignals AS
WITH Contacts(N) AS (VALUES (1),(2),(3),(4),(5),(6)),
     Quarters(DistrictType) AS (
         SELECT DISTINCT DistrictType FROM CSC_AI_LightInvestments
         WHERE Role = 'producer' AND Stage = 2
     )
SELECT 'CSC_AI_VOC_' || DistrictType || '__R' || N || '_ANY_DISTRICT' AS Rule,
       DistrictType, COALESCE(__TOTAL__ / N, 6) AS Amount
FROM Quarters CROSS JOIN Contacts;

INSERT INTO Requirements(RequirementId, RequirementType)
SELECT Rule, 'REQUIREMENT_PLOT_PROPERTY_MATCHES' FROM CSC_FoundationSignals;
INSERT INTO RequirementArguments(RequirementId, Name, Value)
SELECT Rule, 'PropertyName', Rule FROM CSC_FoundationSignals UNION ALL
SELECT Rule, 'PropertyMinimum', 1 FROM CSC_FoundationSignals;
INSERT INTO RequirementSets(RequirementSetId, RequirementSetType)
SELECT Rule, 'REQUIREMENTSET_TEST_ALL' FROM CSC_FoundationSignals;
INSERT INTO RequirementSetRequirements(RequirementSetId, RequirementId)
SELECT Rule, Rule FROM CSC_FoundationSignals;
INSERT INTO Modifiers(ModifierId, ModifierType, SubjectRequirementSetId)
SELECT Rule, 'MODIFIER_CSC_VOC_DISTRICT', Rule FROM CSC_FoundationSignals;
INSERT INTO ModifierArguments(ModifierId, Name, Value)
SELECT Rule, 'DistrictType', DistrictType FROM CSC_FoundationSignals UNION ALL
SELECT Rule, 'YieldType', 'YIELD_CSC_AI_PLACEMENT' FROM CSC_FoundationSignals UNION ALL
SELECT Rule, 'Description', 'LOC_CSC_AI_PLACEMENT_NAME' FROM CSC_FoundationSignals UNION ALL
SELECT Rule, 'Amount', Amount FROM CSC_FoundationSignals;
DROP TABLE CSC_FoundationSignals;
