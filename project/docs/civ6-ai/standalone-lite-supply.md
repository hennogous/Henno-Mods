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

**Builder replacements, Problems 2.2 and 3.2.** See the
[Farm and Mine comparisons](apothecaries-lite-121226117.md#t150-replay-of-competing-improvement-jobs).
Keep existing Farm and Mine signals as the starting point. The
additional tests check whether the resource-bound improvement or a
competing job is the better place to intervene.

## Reproduction

Run [lite_supply_comparison.py](../../tools/native_ai/late_placement/lite_supply_comparison.py)
with the pinned study root and the profile names. It verifies opening
and release identities, the CSC-only stack, session closure and
restoration. It joins the [passive supply history](../../tools/native_ai/late_placement/lite_supply_history.py)
to the existing Service, timing and economy readers. The Shadow study
directory is `Desktop/Codex/csc-lite-supply-20261213`. Earlier T50,
T150 and T200 fixtures remain with the original Apothecaries game.
