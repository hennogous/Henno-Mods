# Storekeeper Food retention feasibility, 2 January 2027

Henno chose Wholesale Trade for Magnus and +1 Food on the Granary per
Base Materials improvement supplying the Mill for the Storekeeper.
Keep CSC independent of CE. Retain the adjacent supplier requirement for activation, then
count all Mill suppliers including distance two up to +3 Food. See the
[implementation and results](../project/docs/workflows/wholesale-trade-20270102.md).
The earlier feasibility run below still had flour exports via Storekeeper.

DX11 Gathering Storm, 18 usual mods, Dev CE disabled. Disposable
FireTuner run in Desktop/Codex/CSC-Governor-Replacements/foodStandard01.
Capital 65536 at 1157, Wind Mill 1218, Wheat Farm 1217, Granary,
CSC_BAKERS_STAGE_2_EFFECT_GROWTH = 1. Second city 131073 at 915.

* Requests 01–05. GameCore_Tuner exposes GetFoodSurplus and
  GetTurnsUntilGrowth. PlotInfo also exposes GetFood and GetGrowthThreshold.
  Neither city's growth interface exposes a stored Food setter or AddGrowth.
  Player GrantYield with 4 Food, then 3 Food with an extra city ID, left
  both stocks at zero. The Gold control went from 9010 to 9014. Turn two
  stocks matched ordinary growth at 5 and 1.5.
* Requests 06–08. The capital grew from 1 to 2 on turn four. Food went
  from 10/15 before processing to 1.5859375/26 after normal overflow.
  A 15% refund of the old cost would add 2.25. ChangePopulation(1)
  left stored Food unchanged. Both increases emitted OnCityPopulationChanged
  with delta 1 and CityPopulationChanged with new size, no cause argument.
  Second city Housing multiplier 0.5 reduced 3 surplus to 1.5 per turn.
  A temporary Food yield would be subject to growth modifiers.

No reliable stock SQL or Lua implementation found for an immediate refund.
Do not use UI callbacks to drive gameplay. The previous native +10% Growth
drift is documented in project/docs/workflows/gameplay-qa-20261231.md.
