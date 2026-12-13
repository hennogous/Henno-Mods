# Standalone Lite supplier study

13 December 2026. Problems 1.8, 2.2, 3.2, 13 and 14. The controls
use the deployed Apothecaries gameplay package, the policy fix
`946d08d9` and the `exchange19` planner. Small Continents, Online,
five AI players plus the observer, CSC alone, through T250.
Replays use the same opening save within each seed. The two new
seeds were selected before map generation.

## Control games

| Map seed | Service turns | Outside Storekeeper | Quarters | No Base at foundation | Decision losses / starts with Base | Mean seconds | Maximum seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| 121226117 | 1,110 | 131 | 43 | 10 | 8/33 | 6.29 | 18.83 |
| 131226127 | 1,494 | 511 | 50 | 13 | 7/37 | 6.80 | 25.30 |
| 131226137 | 1,730 | 929 | 58 | 21 | 5/37 | 7.49 | 32.16 |
| Pooled | 4,334 | 1,571 | 151 | 44 | 20/107 | 6.86 | 32.16 |

The first control has its T250 autosave and economic census. Its last
complete Service reading is T249. Both other controls cover T2–250.
Time is elapsed seconds over 578 popup-free intervals. Recompute both
metrics over common observations within each pair.

| Service | 121226117 | 131226127 | 131226137 | Total |
|---|---:|---:|---:|---:|
| Storekeeper | 979 | 983 | 801 | 2,763 |
| Innkeeper | 0 | 108 | 391 | 499 |
| Dockmaster | 0 | 0 | 52 | 52 |
| Sacristan | 0 | 57 | 225 | 282 |
| Incense Bearer | 0 | 238 | 131 | 369 |
| Surgeon | 131 | 108 | 130 | 369 |

No Stage 4 link operated. Only 12 foundations started with Specialty.
One subsequently lost its last Specialty to an unidentified resource
change. The three games had 148 AI cities and population 1,712 at
T250, producing 5,613 Production, 2,406 net Gold and 678 Food surplus
per turn in aggregate.

## Which failures matter?

**Weak starts.** Apothecaries began without Base at 21/44 foundations,
Tailors at 10/45 and Bakers at 13/62. Only 12/151 foundations had
multiple Base suppliers. In the first 100 turns after each foundation
with enough follow-up, all seven multiple-Base sites retained Base.
Of 17 sites with a single working Base, two lost it. Of 44 sites
with a single idle Base, ten lost it. Four of seven, nine of 17 and
15 of 44 respectively opened a Service during that window.

**Losing the last deposit.** Count the founding owner and district ID
once per material class. Among 107 initially supplied foundations, 25
lost the last Base. Seven followed harvests, four Wonders, two Dams,
two Aqueducts and one each a Canal, Commercial Hub, Campus, Theater
Square and Spaceport. These 20 recorded decisions are the screening
pool for possible intervention. Inspect alternatives before describing
a specific loss as avoidable. The remaining five were one change of
ownership and four other changes of resource. In the fixed 100-turn
window, 11/68 eligible foundations lost Base to a recorded decision.

**Losing working supply.** Of 45 interruptions across both material
classes, 21 recovered by T250. Twenty recovered on the original plot.
The [shared Flax case](lite-supplier-lifecycle.md#a-shared-farm-stayed-down-for-88-turns)
shows why a reservation alone is a poor measure of success.

## Short replays

**Roxburgh, Problem 1.8.** Both arms used the
[original T50 save](apothecaries-lite-121226117.md) with the policy
fix and registered the same extra terrain rules. Only the treatment
used them. The T51 review found no supplied Apothecaries site.
By T53 the city owned plot 901. The private site preview there moved
from −4 to −10. In the control, T53 contract 681 chose Apothecaries
at 574, founded it on 901 on T54 and completed it on T57. With the
stronger penalty, the same contract selected a Theater Square at 532
and founded it on 901 on T54. A local valuation can change which
district wins even when the preferred tile stays the same.

**Edinburgh, frontier exception.** Across the controls only one of 44
Quarters founded without owned Base later ran a Service for the founding
player. Bakers 614 gained Flax 540, improved it by T148 and delivered 88
Storekeeper turns. A T125 replay checked whether the stronger penalty
would cost the city that opportunity. Edinburgh settled T127. Neither
arm applied the strong penalty there. Both submitted contract 2450 at
346 on T128 and founded Bakers 614 beside unclaimed Flax and Cattle on
T129. By completion on T135 the city owned one input. These readings
cover the common interior of the two T125–138 replays.

**Builder replacements, Problems 2.2 and 3.2.** See the
[Farm and Mine comparisons](apothecaries-lite-121226117.md#t150-replay-of-competing-improvement-jobs).
Keep existing Farm and Mine signals as the starting point. The
additional tests checked both the resource-bound improvement and
the competing job.

On the T150 opening, one more private point for the Bakers Plantation
raised its T156 reservation on Bananas 1770 from 206 to 231. Once the
Plantation was in place, the competing T163 Farm fell from 210 to 185.
One more point for the Tailors Pasture raised its T154 reservation on
Sheep 2437 from 265 to 290. The Farm on Sheep 2067 fell from 187 to
162 at T154. Both variants still harvested the two Sheep and delivered
the same 254 Service turns as the control through T172. Keep the
ordinary weights.

Withdrawing just the extra Tailors Farm edge brought the Pasture on
Sheep 2437 back on T164. The Sacristan resumed, but the same run
harvested Bananas 1770 on T169 and still harvested Sheep 2067.
Sacristan gained nine turns and Storekeeper lost nine. Total Service
turns stayed at 254. Leave this out of the full-game candidate too.

**Late replacements.** The T225 save of the fixed 121226117 control
reproduced all four recorded harvests. The trial deducted six private
points from Golf Course, Solar Farm and Wind Farm jobs beside each
Quarter. The game database showed nine new improvement adjacencies.

| Supplier | Turn | Control order and value | With deduction |
|---|---:|---|---|
| Maize 757 | 225 | Golf Course 830 | Golf Course 679 |
| Cattle 1719 | 228 | Solar Farm 1,259 | Solar Farm 1,109 |
| Sheep 2067 | 231 | Wind Farm 544 | Wind Farm 417 |
| Sheep 692 | 233 | Wind Farm 270 | Farm 218 |

All four resources still disappeared. Both arms delivered 102 Service
turns through T238. On plot 1719, the treatment reserved a Farm again
after building a Solar Farm. On T232 the Solar Farm was back, then gone
again on T233. The deduction follows the nearby Quarter even after the
input disappears. Exclude this rule from the full-game candidate.

**Stirling, Dam on Flax 678.** All three T50 replays with the fixed
gameplay package found one legal footprint. The Water Mill finished
on T53. The regular timing test waited on the city's production check,
which still read false on T54 when native contract 664 appeared. In
the early variant, the supplier deduction activated on T50 while the
player lacked Buttress. Private adjacency at the Dam site fell from
zero to −6 by T51 and stayed there through T55. All three games
submitted the Dam at 1,060 on T54, started work on T55 and completed
it on T59. Leave the only-site exception out of the release. A changed
preview alone provides no basis for tuning this contract.

**Meroë, repair at Flax 1172.** Raising the temporary Builder preference
from 10 to 60 yielded [the same purchases and repair gap](lite-supplier-lifecycle.md#a-shared-farm-stayed-down-for-88-turns)
on the second seed. All 19 readings in each arm totaled 145 Service
turns. Neither restored the two Storekeepers. Keep the existing weight.

## Where a Service was lost or restored

**Sarpsborg on 131226127.** This city accounts for 143 of the 238
Incense Bearer turns lost in the first candidate. Both games founded
Apothecaries on plot 1425 on T57. Tobacco 1424 worked from T64 in
`supply1`. Both versions promoted Holy Site 1499 from T71. The control
submitted a Holy Site at 1,246 on T91, founded it T96 and started work
on the Stave Church on T108. The candidate selected Chichen Itza on
T88, completed it on T116 and took up a Tailors plan. Lite continued
to suggest Holy Site 1499 until T129. No Holy Site contract appeared
for this city. On T135 the Commercial Hub took 1499. A stronger clue
choosing between Holy Site plots addresses a different decision.

**Flax 1172 on 131226127.** In the full candidate game, the two
dependent Quarters lost working supply on T169. Both regained it on
T185. The Storekeeper linking producer 131073 to customer 65536 stopped
on T169 and resumed on T185. Only count the original Service and
recipient when measuring recovery. A shared repair can supply multiple
Quarters while restoring just one Service.

**Skien on 121226117.** Storekeeper at Bakers 2006 ran through T234.
On T235 Wheat 2007 still existed but the Farm had gone. Solar Farm
reservations on that plot appear on T240 and T241. The Builder harvested
the Wheat on T243. The harvest removed the option to restore supply
eight turns after the interruption began. The first removal is unresolved.

## Reproduction

Run [lite_supply_comparison.py](../../tools/native_ai/late_placement/lite_supply_comparison.py)
with the pinned study root and the profile names. It verifies opening
and release identities, the CSC-only stack, session closure and
restoration. It joins the [passive supply history](../../tools/native_ai/late_placement/lite_supply_history.py)
to the existing Service, timing and economy readers. The Shadow study
directory is `Desktop/Codex/csc-lite-supply-20261213`. Earlier T50,
T150 and T200 fixtures remain with the original Apothecaries game.
