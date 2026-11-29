-- AI Lite Builder trial. Stock considers the improvement before the Builder
-- reserves the plot. Give the existing resource-bound supplier families six
-- private adjacency units instead of two per adjacent matching Quarter.
-- Six is a test weight. A Farm on bare land keeps its single unit, including
-- when Civ proposes harvesting Cattle in order to build that Farm.
-- The shared supplier generator already classified the families using the
-- loaded gameplay mappings. No resource or improvement names are duplicated.
UPDATE Adjacency_YieldChanges
SET YieldChange = 6
WHERE YieldType = 'YIELD_CSC_AI_PLACEMENT' AND YieldChange = 2
  AND ID GLOB 'CSC_AI_SUPPLY_JOB_*'
  AND EXISTS (
      SELECT 1 FROM Improvement_Adjacencies job
      WHERE job.YieldChangeId = Adjacency_YieldChanges.ID
  );
