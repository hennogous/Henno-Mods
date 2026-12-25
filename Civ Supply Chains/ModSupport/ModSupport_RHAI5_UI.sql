-- RHAI5 replaces PlotToolTip after CSC's stock and Simple UI wrappers.
-- Its plot, district Civilopedia and report readers hide yields by the
-- localization key in Yields.Name. Register each private name once after
-- the shared connector and optional Lite catalogue, including with AI Full.
-- The score rows and their values stay available to the native AI.
INSERT OR IGNORE INTO RHAITags
        (   YieldName   )
SELECT DISTINCT Name
FROM Yields
WHERE YieldType GLOB 'YIELD_CSC_AI_*';
