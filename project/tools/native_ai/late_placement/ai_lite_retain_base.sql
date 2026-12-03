-- Trial inspired by RHAI5's private resource yield. Stock considers a
-- deposit's retained yield separately from its one-time harvest payout.
-- Give harvestable Base materials a small private value. Derive Base from
-- the loaded CSC material transactions, including optional resource mods.
-- Resource definitions apply empire-wide. Check unrelated Builder and city
-- outcomes as well as supplier survival before considering this for Lite.
INSERT OR IGNORE INTO Resource_YieldChanges (ResourceType, YieldType, YieldChange)
SELECT DISTINCT harvest.ResourceType, 'YIELD_CSC_AI_PLACEMENT', 1
FROM Resource_Harvests harvest
JOIN TypeTags tag ON tag.Type = harvest.ResourceType
JOIN CSC_MaterialTransactions material ON material.MaterialClass = tag.Tag
WHERE material.MaterialClass = 'CLASS_CSC_' || material.QuarterKey || '_BASE';
