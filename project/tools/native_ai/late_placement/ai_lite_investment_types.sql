-- AI Lite uses the stock strategy system to register interest in a district
-- or its producer's unlock. Gameplay Lua opens a player's list only when
-- a particular city identifies a supplied layout. The city placement cue
-- still identifies the site; strategies are evaluated for the whole player.
CREATE TABLE CSC_AI_LiteInvestmentTypes (
    Item TEXT PRIMARY KEY, System TEXT NOT NULL
);
INSERT INTO CSC_AI_LiteInvestmentTypes (Item, System)
SELECT DistrictType, 'Districts' FROM CSC_AI_LightInvestments
WHERE DistrictType NOT IN ('DISTRICT_CITY_CENTER', 'DISTRICT_WONDER')
UNION
-- Placement tests the actual host's legality. A unique district can
-- inherit the buyer unchanged, so BuildingReplaces alone misses its name.
-- Register that name for the same player strategy and let Lua request it
-- only after a city has found a legal site for this specific district.
SELECT r.CivUniqueDistrictType, 'Districts'
FROM DistrictReplaces r
JOIN CSC_AI_LightInvestments i ON i.DistrictType = r.ReplacesDistrictType
WHERE i.Role = 'customer' AND i.DistrictType NOT IN ('DISTRICT_CITY_CENTER', 'DISTRICT_WONDER')
UNION
SELECT b.PrereqTech, 'Technologies' FROM CSC_AI_LightInvestments i
JOIN Buildings b USING (BuildingType) WHERE i.Role = 'producer' AND b.PrereqTech IS NOT NULL
UNION
SELECT b.PrereqCivic, 'Civics' FROM CSC_AI_LightInvestments i
JOIN Buildings b USING (BuildingType) WHERE i.Role = 'producer' AND b.PrereqCivic IS NOT NULL;

INSERT INTO Types (Type, Kind)
SELECT 'CSC_AI_WANT_' || Item, 'KIND_VICTORY_STRATEGY' FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO Strategies (StrategyType, NumConditionsNeeded)
SELECT 'CSC_AI_WANT_' || Item, 1 FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO StrategyConditions (StrategyType, ConditionFunction, StringValue)
SELECT 'CSC_AI_WANT_' || Item, 'Call Lua Function', 'CSC_AI_WANT_' || Item FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO AiListTypes (ListType)
SELECT 'CSC_AI_WANT_' || Item FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO AiLists (ListType, System)
SELECT 'CSC_AI_WANT_' || Item, System FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO Strategy_Priorities (StrategyType, ListType)
SELECT 'CSC_AI_WANT_' || Item, 'CSC_AI_WANT_' || Item FROM CSC_AI_LiteInvestmentTypes;
INSERT INTO AiFavoredItems (ListType, Item, Favored, Value)
SELECT 'CSC_AI_WANT_' || Item, Item, 1, 0 FROM CSC_AI_LiteInvestmentTypes;
