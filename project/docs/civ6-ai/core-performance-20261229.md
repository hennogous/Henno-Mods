# CSC performance and autoplay handoffs, 29 December 2026

The [Grand Eras benchmark](grand-eras-online-20261228.md) measures two different kinds of turns. When Civ returns control to the human seat, a CSC turn can take nearly twice as long as neighbouring turns. The published means include those returns. Excluding them reduces the stock mean by 1.58 seconds and Lite by 2.00 seconds. The extra wait associated with Lite falls from 4.18 to 3.75 seconds.

This distinction matters to players. Returning control can trigger ordinary CSC interface work that a human encounters during play. Calling the entire difference benchmark overhead would hide a possible player-facing cost. The uninterrupted intervals still include the passive observers and game controller.

## What changed in the measurement

The controller records the time from the start of T until the start of T+1. It already drops T divisible by five because that interval includes controller polling and resumption. The preceding interval, for example T224 to T225, ends as the game returns control. The new comparison keeps the existing popup exclusions and separates these intervals without modifying historical data.

| Online seconds | Published | Uninterrupted | Into a return | Uninterrupted T201–249 |
|---|---:|---:|---:|---:|
| Vanilla | 4.27 | 4.20 | 4.48 | 6.77 |
| Grand Eras | 4.44 | 4.38 | 4.65 | 7.59 |
| CSC + Grand Eras, stock | 9.01 | 7.43 | 13.81 | 14.09 |
| CSC + Grand Eras, Lite | 13.19 | 11.19 | 19.29 | 22.04 |

The two CSC maps contribute 289 uninterrupted and 95 return intervals per profile. Vanilla and Grand Eras share 147 uninterrupted and 48 return intervals on the second map. Matching all four configurations on the same 143 uninterrupted turn indices of seed 261226163 gives **4.16, 4.32, 7.92 and 11.30 seconds** respectively. The two CSC openings differ from the two no-CSC openings in map contents and starting positions.

The controller also captures a large census every 25 turns. Removing those returns leaves 71 returns with clean neighbours on both sides per CSC profile. Each of the 142 intervals was slower than the average of its two nearest uninterrupted neighbours. The average excess was 5.63 seconds for stock and 7.08 for Lite. The matching test on the no-CSC pair gave 0.41 seconds for vanilla and 0.39 for Grand Eras. The 25-turn census alone cannot explain this pattern.

## Earlier replay with and without repeated handoffs

The [Standard series](standard-lite-20261228.md) supplies a useful cross-check. On 261226179 the original Lite attempt reached T388. Its replacement used the saved T375 checkpoint, then ran continuously from T376. Both attempts retained the Service recorder. The 311 individual link records on T377–387 match exactly, including producer and recipient.

| Overlapping intervals | Original, 5-turn blocks | Continuous replay |
|---|---:|---:|
| T379 and T384, into the original returns | 38.79 s | 19.01 s |
| Seven surrounding intervals excluding controller stops | 19.00 s | 16.20 s |

The earlier stretch T251–374 had 20 of 20 non-census returns slower than their neighbours, with a median excess of 14.00 seconds. In continuous autoplay T377–499 the same positions on the clock were slower in 9 of 20 cases and the median difference was −0.29 seconds. The stock game kept its five-turn blocks and recorded 20 of 20 with a median excess of 15.64 seconds in that late stretch. The reload and change of return seat limit exact attribution, but the spike follows the real handoff schedule.

## Where to measure first

1. **Local notifications.** The shipped [notification refresh](../../../Civ%20Supply%20Chains/Lua_UI/Notifications_Suk_MCUIS/CSC_UI_Notifications.lua) runs on local turn begin and local infrastructure changes. It asks for every live modifier and its definition separately for each local city. The [Service presentation reader](../../../Civ%20Supply%20Chains/Lua_UI/Notifications_Suk_MCUIS/CSC_ServicePresentation.lua) already groups subjects by owner, city and effect in one pass. In an offline 10-city fixture with 10,000 synthetic modifier IDs the existing handler read 100,000 definitions. A diagnostic copy using that reader read 10,000 and passed the saved-cache and two Wonder notification tests. Check elapsed time during actual returns before shipping. Keep the index local to one refresh so pillage, removal and capture stay current.
2. **Customer returns.** [The population handler](../../../Civ%20Supply%20Chains/Lua_UI/CustomerPopulationReturns/CSC_CustomerPopulationReturns.lua) rebuilds the entire world on a city event and at each player start, plus the game turn start. With the local gameplay catalogue and 80 synthetic cities, one unchanged city refresh made 3,360 property reads, 1,131 building checks, 824 district checks and 264 sorts with zero property writes. This is a work count from a separate fixture. Cache the ordered catalogue keys and sort the city list once per pass first. Both ordinary exchange stages require a common owner, so a later owner-level refresh is worth testing with cross-city, capture and removal cases.
3. **District adjacency.** [The gameplay listener](../../../Civ%20Supply%20Chains/Lua_UI/Adjacencies/CSC_AdjacencyGameplay.lua) revisits all major players' districts on local changes and each player turn. The Grand Eras logs show 72 initialized rules. Each applicable rule can reconstruct the same adjacent plot list and reread the same property keys. Measure refreshes by event, then test reuse within one pass. Keep reconciliation for stale properties and effects across borders.
4. **Other callbacks.** Wonder reconciliation visits every city and venue. Art callbacks refresh a player's cities on unit operations and production events. Trade snapshots also depend on local player availability. Time these together with the other handlers before choosing which to change.

## How to isolate the remaining observer cost

The Service observer walks the global modifier list once each turn. The Quarter watcher scans districts and adjacent suppliers. The full census runs every 25 turns. [Older diagnostic replays](standalone-lite-investment-matrix.md) measured the Service observer alone at 0.125–0.134 seconds per turn on a different build and map. The December 28 runs had no per-observer timer. Their aggregate logs cannot isolate these callbacks.

Replay the same archived T220–230 window on seed 261226163 for stock and Lite. Pair the original observers with a clock-only run per profile. Both sides retain identical popup clocks and callback timers. Compare the same clean intervals, the return intervals, the T225 census and endpoint city facts. Include a separate stock run with the single-pass notification reader. The matched difference estimates the added recorders' cost. It excludes shared measurement work such as controller polling and clock logging. Treat inclusive callback times as timings of code paths that can overlap.

## Reproduction

Use [handoff_timing.py](../../tools/native_ai/late_placement/handoff_timing.py) with the two session directories for each pair. The script reads only the original `measured.json` files. Supply `--first 201` for late Online turns, or `--last 499` for Standard. The local roots are `Desktop/Codex/csc-ge-online-20261228` and `Desktop/Codex/csc-standalone-standard-20261226`. The latter retains both segments under `261226179/lite` and `261226179/lite-resumed`. Use raw clocks for the overlapping T377–387 comparison.

The diagnostic packages under `Desktop/Codex/csc-core-performance-20261229` are separate from the installed build, shipping content and original benchmark pins. Their Lua parsed offline. No change to CSC gameplay or AI guidance was needed for this analysis.
