-- Matched replay only. Workshop v5.222's RH_DistrictPlanner.sql pairs
-- each favorite district with +50 to the whole district category. Test
-- the same native scale for a short opening on an existing Quarter.
-- One strategy per player, regardless of the number of competing cities.
INSERT INTO Types (Type, Kind)
VALUES ('CSC_AI_RH_START', 'KIND_VICTORY_STRATEGY');
INSERT INTO Strategies (StrategyType, NumConditionsNeeded)
VALUES ('CSC_AI_RH_START', 1);
INSERT INTO StrategyConditions (StrategyType, ConditionFunction, StringValue)
VALUES ('CSC_AI_RH_START', 'Call Lua Function', 'CSC_AI_RH_START');
INSERT INTO StrategyConditions (StrategyType, ConditionFunction, StringValue, Forbidden, Exclusive)
VALUES ('CSC_AI_RH_START', 'Call Lua Function', 'CSC_AI_RH_STOP', 1, 1);
INSERT INTO AiListTypes (ListType) VALUES ('CSC_AI_RH_START');
INSERT INTO AiLists (ListType, System) VALUES ('CSC_AI_RH_START', 'PseudoYields');
INSERT INTO Strategy_Priorities (StrategyType, ListType)
VALUES ('CSC_AI_RH_START', 'CSC_AI_RH_START');
INSERT INTO AiFavoredItems (ListType, Item, Favored, Value)
VALUES ('CSC_AI_RH_START', 'PSEUDOYIELD_DISTRICT', 1, 50);
