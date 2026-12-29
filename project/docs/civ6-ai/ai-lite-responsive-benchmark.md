# AI Lite responsive candidate on Continents

Three matched Online games, through turn 200. Stock played CSC with guidance disabled. AI Lite used stock city events, site clues, supplier protection and city building values. AI Full used the CE-assisted planner. The pre-growth trial runs separately.

## Service turns and cost

| Seed | Stock | AI Lite | AI Full | Halfway target | Extra Service turns earned | Extra turn time used | Halfway time target |
|---|---:|---:|---:|---:|---:|---:|---:|
| 037 | 0 | 271 | 196 | 98.0 | 138.3% | 25.7% | 4.44 s |
| 041 | 24 | 357 | 1,069 | 546.5 | 31.9% | 42.6% | 5.32 s |
| 053 | 182 | 691 | 1,067 | 624.5 | 57.5% | 39.9% | 5.59 s |
| Pooled | 206 | 1,319 | 2,332 | 1,269.0 | 52.4% | 38.8% | 5.12 s |

The percentage columns use the difference between AI Full and stock on the same seed. Pooled Service turns sum over the three games. Pooled turn time gives each matched interval equal weight.

The pooled candidate earned **52.4% of Full’s incremental Service turns for 38.8% of its added time**. The 80:20 stretch would require 1,906.8 Service turns at 4.57 seconds per turn. Its 1,302 turns excluding Dockmaster and Wonder hosts also cleared the 1,269 halfway target.

Compared with the preceding supplier-protection build, 037 gained 204 turns, 041 lost 66 and 053 gained 66. On 041 the four Storekeeper chains earned 17 more turns. Its previous 42 Innkeeper turns disappeared, and Dockmaster fell from 56 to 15 when an Aqueduct covered its Sheep. At turn 200 on that seed, 12 operating Bakers still had Base, seven also had an adjacent Stage 2 customer district, six had working Base and two had both buildings. The clearest remaining opportunities are retaining the last input and finishing the second building beside an existing partner.

Across the three games, 84 of 98 founded Quarters had an owned Base at foundation. Thirty of those 84 lost their final deposit under the founding owner, including seven that had already operated a Service. At the endpoint 28 completed Quarters had both a working Base and a mapped customer. [Examples and protection work](ai-lite-roadmap-review.md#where-chains-spent-their-time)

**Default recommendation.** Use the measured responsive candidate as the reference for AI Lite. It keeps the ordinary periodic city review, allows one additional city review per player after a relevant local change, and gives a city-local building preference when the producer or buyer can complete a real exchange. Keep the ordinary customer adjacency at +1 with stronger local clues for identifiable sites. The matched Nidaros replay showed that the +4 private building signal could change the building bid and production choice. The three full games measure these features together. [Building comparison and control](ai-lite-roadmap-review.md)

The gain over the preceding build came entirely from 037 in the aggregate. Across 041 and 053 together, both builds scored 1,048 turns, or 43.6% of Full’s gain on those two maps. This makes 041 the map to revisit for reliability.

## One citizen before the next slot

On the same 037 opening through turn 100, the experimental scheduler requested 19 early reviews when a full city was one citizen from its next ordinary slot. It also received 44 requests on a slot opening and one on a changed forecast. The responsive control recorded 215 population requests while a slot was open. The experimental treatment changed both the review schedule and when a prospective customer could receive a site clue.

| Through turn 100 | Responsive control | One citizen early |
|---|---:|---:|
| Full city reviews | 373 | 258 |
| Quarters founded | 15 | 8 |
| Founded beside owned Base | 14 | 7 |
| Storekeeper turns | 11 | 5 |
| All other Service turns | 0 | 0 |
| Mean seconds, 77 common popup-free turns | 2.50 | 2.56 |

Civ reflected the early signals. Across 42 full-city reviews one citizen before growth, 34 found a potential customer layout and 26 had a prospective district of the right type. Four reviews produced a safe customer clue, all for the same Madrid Commercial Hub. On turn 93 at population 9, plot 2785 rose from 0 to +1 private adjacency and comparison plot 2639 stayed at zero. Madrid submitted no Hub through turn 100. All 21 Quarter readbacks across eight distinct layouts placed the target ahead of its recorded rival. Eighteen already had that ordering and the same target value before the update. Stirling’s Bakers target moved from −4 to +8 on turn 54, twelve private units, while its rival rose from −4 to +2. Stirling submitted no Bakers during the measured window.

Location plans could change before investment. Tenochtitlan preferred Bakers plot 1608 on turn 12, switched to 1607 on 14, submitted the district on 24 and founded it on a different supplied site, 1681, on 25. Keep the broader responsive schedule as the default. The experiment ran 31% fewer city reviews and yielded fewer supplied foundations. Its before-and-after native readbacks add diagnostic work, so this short timing comparison cannot isolate scheduler cost. The three-seed benchmark above used the broader schedule throughout.

## Services by type

Each cell lists Stock / AI Lite / AI Full. A turn counts once per operating producer–customer pair.

| Service | 037 | 041 | 053 | Pooled |
|---|---:|---:|---:|---:|
| Storekeeper | 0 / 263 / 196 | 24 / 342 / 939 | 182 / 630 / 841 | 206 / 1235 / 1976 |
| Innkeeper | 0 / 6 / 0 | 0 / 0 / 91 | 0 / 38 / 226 | 0 / 44 / 317 |
| Groundskeeper | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Ride Technician | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Dockmaster | 0 / 2 / 0 | 0 / 15 / 0 | 0 / 0 / 0 | 0 / 17 / 0 |
| Sacristan | 0 / 0 / 0 | 0 / 0 / 39 | 0 / 23 / 0 | 0 / 23 / 39 |
| Stage Manager | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Ballet Dancer | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Musical Actor | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Opera Singer | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Excluding Dockmaster and Wonder-hosted Services | 0 / 269 / 196 | 24 / 342 / 1069 | 182 / 691 / 1067 | 206 / 1302 / 2332 |

## Popup-free turn times

Seconds per turn over the intervals available in all three variants on each seed. Late-game mean covers turns 151–200.

| Seed | Mode | Turns | Mean | Median | p95 | Max | Late-game mean |
|---|---|---:|---:|---:|---:|---:|---:|
| 037 | Stock | 148 | 4.00 | 3.60 | 8.70 | 13.10 | 6.44 |
| 037 | AI Lite | 148 | 4.23 | 3.63 | 9.23 | 11.65 | 7.26 |
| 037 | AI Full | 148 | 4.89 | 4.34 | 10.09 | 14.12 | 8.15 |
| 041 | Stock | 151 | 4.13 | 3.67 | 9.31 | 20.72 | 6.87 |
| 041 | AI Lite | 151 | 5.15 | 4.33 | 13.62 | 18.51 | 9.60 |
| 041 | AI Full | 151 | 6.51 | 5.90 | 14.75 | 19.38 | 11.18 |
| 053 | Stock | 152 | 4.46 | 3.68 | 10.49 | 26.81 | 8.18 |
| 053 | AI Lite | 152 | 5.36 | 4.69 | 12.59 | 24.30 | 9.61 |
| 053 | AI Full | 152 | 6.71 | 5.89 | 15.76 | 28.09 | 12.65 |
| Pooled | Stock | 451 | 4.20 | 3.67 | 9.31 | 26.81 | 7.19 |
| Pooled | AI Lite | 451 | 4.92 | 4.16 | 11.43 | 24.30 | 8.87 |
| Pooled | AI Full | 451 | 6.05 | 5.35 | 14.41 | 28.09 | 10.75 |

## Reproducing the comparison

The [qualified AI Lite source](https://github.com/hennogous/civsupplychains/tree/codex/ai-lite-qualified) carries the measured Lua and SQL in the existing CSC ModBuddy actions. This is the reference configuration for new single-player CSC games using Firaxis’s core. The game reads the rules and attaches the city clues itself. The controller observed the games and measured outcomes. The broader CSC release still needs a mode selector so the two planners can ship together, plus a way to establish the original human seat when adding AI Lite to an older save.

The study is `csc-service-proxies-20261128`, with the candidate labelled `lite-responsive-trade-repeat-t200`. Stock and AI Lite loaded the same turn-one save on each seed. AI Full used its CE-enabled turn-one save with the same recorded map signature, leaders, starting plots and original AI seats. All nine turn-200 saves were verified against their recorded hashes. Each run has a settings restoration receipt.

| Seed | Inspectable AI Lite save | SHA-256 prefix |
|---|---|---|
| 281126037 | CSC_LIGHT_281126037_NATIVE_T200_1a99ec4da6ef | `630c3b669da9b035` |
| 281126041 | CSC_LIGHT_281126041_NATIVE_T200_bf765a851557 | `f4978db0d04bbb5c` |
| 281126053 | CSC_LIGHT_281126053_NATIVE_T200_f7e09f7b5062 | `ca751bf6c50c301f` |
