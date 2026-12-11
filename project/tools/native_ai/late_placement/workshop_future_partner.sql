-- Matched Workshop experiment. RHAI5 v5.222 adds an absent district to its
-- future-partner list when a named giver contributes two units per tile.
-- Give the customer that signal for its Quarter. Move one existing private
-- unit from the reverse edge so an adjacent completed pair still contributes
-- two combined units to ordinary direct and reverse scoring at unit weights.
-- District-specific multipliers, breakpoints and future-room terms can still
-- change the winner. Compare lost suppliers as well as successful pairs.
--
-- The test runner appends this SQL to a frozen AI Lite catalogue. Discover
-- recipients from the gameplay Service gates, including unique districts.
-- Leave trade-only customers, Wonders and the City Center on their old bids.
CREATE TEMP TABLE CSC_TrialFuturePartners AS
WITH RECURSIVE ServiceGates(QuarterKey, RequirementSetId) AS (
    SELECT a.NotificationQuarter, m.SubjectRequirementSetId
    FROM CSC_AbilityAttachModifiers a JOIN Modifiers m USING (ModifierId)
    WHERE a.AbilityIconTarget GLOB 'BUILDING_CSC_*_STAGE_?_SERVICE*'
      AND m.SubjectRequirementSetId IS NOT NULL
      AND EXISTS (SELECT 1 FROM CSC_AI_LiteProfile WHERE Workshop = 1)
    UNION
    SELECT g.QuarterKey, arg.Value
    FROM ServiceGates g JOIN RequirementSetRequirements r USING (RequirementSetId)
    JOIN RequirementArguments arg USING (RequirementId)
    WHERE arg.Name = 'RequirementSetId'
), Hosts(Quarter, Customer) AS (
    SELECT DISTINCT 'DISTRICT_CSC_' || g.QuarterKey || '_QUARTER', b.PrereqDistrict
    FROM ServiceGates g JOIN RequirementSetRequirements r USING (RequirementSetId)
    JOIN RequirementArguments arg USING (RequirementId)
    JOIN Buildings b ON b.BuildingType = arg.Value
    WHERE arg.Name = 'BuildingType' AND b.IsWonder = 0
      AND b.PrereqDistrict NOT IN ('DISTRICT_CITY_CENTER', 'DISTRICT_WONDER')
), Families(Quarter, Customer) AS (
    SELECT * FROM Hosts
    UNION
    SELECT h.Quarter, r.CivUniqueDistrictType
    FROM Hosts h JOIN DistrictReplaces r ON r.ReplacesDistrictType = h.Customer
)
    SELECT c.YieldChangeId AS CustomerRule, q.YieldChangeId AS QuarterRule
    FROM Families f JOIN District_Adjacencies c ON c.DistrictType = f.Customer
      AND c.YieldChangeId = 'CSC_AI_CUSTOMER_' || f.Customer || '__' || f.Quarter
    JOIN District_Adjacencies q ON q.DistrictType = f.Quarter
      AND q.YieldChangeId = 'CSC_AI_QUARTER_' || f.Quarter || '__' || f.Customer
    JOIN Adjacency_YieldChanges ca ON ca.ID = c.YieldChangeId
    JOIN Adjacency_YieldChanges qa ON qa.ID = q.YieldChangeId
    WHERE ca.YieldType = 'YIELD_CSC_AI_PLACEMENT' AND qa.YieldType = ca.YieldType
      AND ca.TilesRequired = 1 AND qa.TilesRequired = 1
      AND ca.YieldChange = 1 AND qa.YieldChange = 1;

-- Snapshot both original directions before updating either one. A modded
-- edge with a different value keeps both of its existing contributions.
WITH Changes(ID, Amount) AS (
    SELECT CustomerRule, 2 FROM CSC_TrialFuturePartners
    UNION ALL SELECT QuarterRule, 0 FROM CSC_TrialFuturePartners
)
UPDATE Adjacency_YieldChanges
SET YieldChange = (SELECT Amount FROM Changes WHERE Changes.ID = Adjacency_YieldChanges.ID)
WHERE YieldType = 'YIELD_CSC_AI_PLACEMENT' AND YieldChange = 1 AND TilesRequired = 1
  AND ID IN (SELECT ID FROM Changes);
DROP TABLE CSC_TrialFuturePartners;
