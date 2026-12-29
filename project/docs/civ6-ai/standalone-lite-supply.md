# Standalone Lite supplier study

13 December 2026. Problems 1.8, 2.2, 3.2, 13 and 14. The controls
use the deployed Apothecaries gameplay package, the policy fix
`946d08d9` and the `exchange19` planner. Small Continents, Online,
five AI players plus the observer, CSC alone, through T250.
Replays use the same opening save within each seed. The two new
seeds were selected before map generation.

## Decision

Keep standalone Lite [`supply1`](https://github.com/hennogous/civsupplychains/commit/7d11e01e).
All three matched games delivered more Service turns. Across the maps,
**52 Quarters operated a Service, up from 44**, even though the AI founded
seven fewer Quarters. Service turns rose 22% and output outside Storekeeper
rose 9%. The main setback was losing three Incense Bearer chains
[on the second map](#where-a-service-was-lost-or-restored).

The candidate applies a stronger penalty when a complete survey finds
no supplied site on owned land or the visible frontier. It ranks a usable
backup Base higher and protects the only available supplier job when
another deposit is locked. The latter condition added no unique guard
in these games. Keep the profile's existing improvement and Builder
preferences. Full and RHAI5 have separate policies.

## Matched outcomes

Each cell gives `exchange19 → supply1`. Both sides used the same opening
save on each map and the same three-Quarter gameplay package. The package
matched Apothecaries `9cceb0b1` on 154 SQL, Lua and XML files after line
ending normalization. The other three matched the wildcard policy fix
`946d08d9`. The game ran on Windows XP2 `4de40abf`.

| Map seed | Service turns | Outside Storekeeper | Distinct links | Starts with Base / all | Last Base lost to decisions | Seconds per turn |
|---|---:|---:|---:|---:|---:|---:|
| 121226117 | 1,110 → 1,342 | 131 → 292 | 12 → 19 | 33/43 → 41/51 | 8 → 8 | 6.21 → 6.66 |
| 131226127 | 1,494 → 1,650 | 511 → 282 | 19 → 17 | 37/50 → 31/40 | 7 → 3 | 6.79 → 6.64 |
| 131226137 | 1,730 → 2,291 | 929 → 1,134 | 19 → 27 | 37/58 → 33/53 | 5 → 2 | 7.43 → 7.65 |
| Pooled | **4,334 → 5,283** | **1,571 → 1,708** | **50 → 63** | **107/151 → 105/144** | **20 → 13** | **6.81 → 6.98** |

| Service | Distinct links | Active turns | Change |
|---|---:|---:|---:|
| Storekeeper | 31 → 36 | 2,763 → 3,575 | +812 |
| Innkeeper | 7 → 8 | 499 → 444 | −55 |
| Dockmaster | 2 → 3 | 52 → 137 | +85 |
| Sacristan | 3 → 6 | 282 → 448 | +166 |
| Incense Bearer | 4 → 3 | 369 → 231 | −138 |
| Surgeon | 3 → 7 | 369 → 448 | +79 |

One link is one player's producer, Service and recipient. Each active
turn counts once for each working link. The last common readings
showed 31 → 53 operating links across the three maps. The pairs shared
248, 249 and 249 Service readings. For elapsed turn time they shared
188, 194 and 187 popup-free intervals. The maximum went from 32.16 to
30.75 seconds. The extra 0.17 seconds on average includes the cost of
playing out the different empires.

### Keeping supply

The screen counts the first loss of a founding owner's final Base
deposit to harvest, district or Wonder placement. **20/107 → 13/105**
is a 33.8% relative drop. Physical decisions and affected Quarters
were equal here. The fixed first 100 turns after each eligible
foundation gave **11/68 → 6/66**, down 44%. In that same window
28 → 39 of those Quarters operated a Service. Two candidate Quarters
changed hands before a full-game loss was observed.

* Seven → six harvests, four → zero Wonders and four → two ordinary
  districts account for the difference. Dams, Aqueducts and Canals
  took five deposits on each side. Their footprints can be forced by
  geography. Excluding all three water districts gives 15/107 → 8/105.
  The replays below test specific alternatives. The six games measure
  the combined policy, including differences in what else the AI built.
* Previously operating Quarters suffered five → three decision losses.
  Including all causes, 25 → 16 Quarters lost the last Base. Weak starts
  fell from 44 to 39. Only one of the 83 starts without **viable owned** Base
  later ran a Service for the founding owner. The count includes sites
  with accessible materials outside the borders at foundation.
* Multiple-Base starts rose from 12 to 16. Eight → twelve operated a
  Service. All seven control and nine candidate multi-Base starts with
  100 turns of follow-up escaped a last-Base decision loss in that window.
  The candidate's 16 were 14 Bakers and two Apothecaries. Tailors had
  no redundant starts on either side.
* Ten candidate and twelve control foundations started with Specialty.
  No decision took the last Specialty and no Stage 4 Service ran.
  Use the Base results for Stages 2 and 3. Stage 4 needs separate evidence.

**Ownership correction, 15 December.** In the 121226117 control, player 5
founded Bakers 2031645 on plot 614 on T129 beside unclaimed Cattle 615
and Flax 540. The player owned the Cattle by completion on T135. The
supplier observer recorded working Flax on T148. Storekeeper then served
1966108 for all 88 readings T162–249. The gameplay requirement for an
improved Base held. For prospective layouts record unclaimed neighbors
separately and check when the owner actually acquires and improves them.

The [retrospective audit](../../tools/native_ai/late_placement/lite_investment_results.py)
matched the six games' founding rings to the three-Quarter gameplay tags.
Of those 83 starts, 78 had no free adjacent Base deposit, three had unclaimed
Base, one had only another player's Base and one had owned Wheat that the
supplier reader did not count (plot 2550 on 131226137). That reader also
checks visibility and improvement viability. The only Service came from the
unclaimed group. None of the 78 barren starts operated.

### Service recovery

The passive observer recorded 45 → 35 outages of a final working
supplier. Pillage accounted for 27 → 22, missing improvements for
12 → 11 and district coverage for 6 → 2. Supply returned after
21 → 26 outages, with median delays of 11 → 9.5 turns among returns.

When a Service stopped on the same turn as a required input,
**5 of 20 → 9 of 13** interrupted links resumed with the original
customer. Median time to observed resumption fell from 11 to five
turns among those recoveries. A simultaneous Base and Specialty loss
counts once for a Stage 4 link. Across all causes, including
interruptions without a supplier event, 8/27 → 15/25 links resumed.

### Economic context at T250

| Across 15 AI player seats | Control | Candidate |
|---|---:|---:|
| Cities | 148 | 158 |
| Population | 1,712 | 1,793 |
| Production per turn | 5,613 | 5,756 |
| Net Gold per turn | 2,406 | 2,801 |
| Food surplus per turn | 678 | 891 |

Map 131226137 drove the largest Service increase and finished with
five fewer cities and 200 less Production per turn. The first two maps
offset that decline. Keep expansion in the next comparison.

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

### Price of keeping the deposit

The same T225 save (`f334457b5572`) tested a different decision input.
An isolated SQL change added one private yield to each harvestable
resource in `CSC_AI_LightSupply`. The database contained eight matching
resource types, including Copper for Specialty. On all four observed
tiles the private plot yield rose from zero to one.

| Builder reservation at harvest | Control | With private resource yield |
|---|---:|---:|
| T225 Golf Course on Maize 757 | 830 | 814 |
| T228 Solar Farm on Cattle 1719 | 1,259 | 1,239 |
| T231 Wind Farm on Sheep 2067 | 544 | 535 |
| T233 Wind Farm on Sheep 692 | 270 | 250 |

The Builder harvested the same four inputs on the same turns. Both
arms recorded 102 Service turns over T226–238. The effect reached
replacement job values, including the Golf Course proposal on a tile
that had already lost its Farm. The price follows each resource
worldwide and can affect [citizen assignment](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n035).
Keep it out of the release.

### Water infrastructure

**Kerma on 131226127.** Bakers 1093 depended on Wheat 1018. Flax 1017
was two hexes from the Quarter. In the full game, Dam contract 941
appeared T67 and occupied 1017 on T78. The Aqueduct contract followed
on T113 and occupied Wheat 1018 on T126. The next reading showed the
loss of the city's sole Base after 58 Storekeeper turns.

In the T50 survey replay (`ba2611a1bdf9`), at T67 Civ allowed a Dam on
1016, 1017, 1018 or 1019 and an Aqueduct only on 1017 or 1018. Both 1016
and 1019 were resource-free Farms. The city had 10 population, 17
housing and fresh water. This replay pursued Kilwa Kisiwani and did
not repeat the T67 Dam contract. Use the site sets to investigate
whether the AI could preserve **one future water connection** by
placing the Dam elsewhere. By the time the Aqueduct is up for
consideration, the last alternative may already be gone.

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

### Builder recruitment

**Meroë, repair at Flax 1172.** Raising the temporary Builder preference
from 10 to 60 yielded [the same purchases and repair gap](lite-supplier-lifecycle.md#a-shared-farm-stayed-down-for-88-turns)
on the second seed. All 19 readings in each arm totaled 145 Service
turns. Neither restored the two Storekeepers. Keep the existing weight.

### What a spare district site would cost

Two surveys on the `supply1` game on 121226117 repeated the final
choice of tile. They used the same pin for the saves and the surveys.
The competing locations explain where a future guard could help.

| City and decision | Site that took Base | Best clear owned alternative |
|---|---|---|
| Toledo, Campus submitted T137 and founded T141 | 1511, Bananas, +1 Science | 1435 or 1509, +0 |
| Heh, Theater Square submitted T191 and founded T197 | 1469, Flax, +3 Culture | 1470, +2 Culture |

Toledo was founded on T129, four turns after the checkpoint. The first
attempt stopped at load. The corrected observer followed the proposed
city center at 1510 until settlement. It then read Campus and Entertainment
Complex alternatives. The Campus contract arrived while the T137 city
production check still returned false. The plot check already allowed
three owned options. The loss of Bakers 1584's only Base registered T142.

Heh's Theater Square received the ordinary +3 and one private adjacency
point on Flax. Flax was raw at the T191 submission and started supplying
Tailors 1543 on T192. The replay lost its last working supplier on T198,
whereas the original full game lost a raw deposit. These paths agree
on the occupied footprint and differ on supplier development.

Both footprints were uniquely identifiable among the surveyed alternatives
by their count of neighboring districts, two in Toledo and three in Heh.
The current single-match guard rejects repeated matches and uses count
thresholds only for terrain. A future short replay could test a district
count threshold just before the contract, with a one-point ceiling on the
ordinary adjacency sacrificed. Keep that experiment outside `supply1`.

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

```powershell
python -B project/tools/native_ai/late_placement/lite_supply_comparison.py "$HOME/Desktop/Codex/csc-lite-supply-20261213" control supply1
```

## A Farm repair restored two Services in Buhen

14 December 2026 · Problems 3.2 and 13.1 · AI-C235

On 131226127, replay the T200 checkpoint of `supply1` through T221.
Player 1's Bakers 1544 had a pillaged Farm on its sole adjacent Wheat
1543. Its Storekeeper and Innkeeper shared the same input. The prior
full run recovered on T218. We used two new replays from the same
checkpoint (`5b8edbb2f90b`), each with cost-scaled research.

| Buhen | Current Lite | Farm trial |
|---|---|---|
| Extra private adjacency after Feudalism | 2 | 6 |
| First reservation T201 | Solar Farm 1470, value 261 | Farm 1543, value 267 |
| First Wheat reservation | T216, value 166 | T201, value 267 |
| Builder found on reservation turn | No | Yes |
| Repair action | Pending at T221 | T203 |
| Active turns through T221 | 0 | 18 Storekeeper + 18 Innkeeper |

Only the amount on `CSC_AI_RETAIN_BAKERS__IMPROVEMENT_FARM` changed.
The native job was labeled Improve at reservation. Its execution record
explicitly says Repairing Improvement. The T204 plot reading confirmed a
functioning Farm. Both original links from district 2424866 to 2293793
and 3670063 worked every turn from T204 through T221. The trial still
built the Solar Farm at 1470 on T207. Other ordinary Farms went up at
1691 and 1765, outside the tested Bakers' ring.

On T201 the same player's other cities revealed the scope of the
incentive. Meroë reserved a resource-free pillaged Farm on 1246 beside
Bakers 1171 in both runs. Its value rose from 197 to 298. Kawa's Farm
reservation on 1027 held at 725. This is a reason to keep the permanent
increase experimental and try a temporary strategy while a working
exchange is interrupted. Even a player-wide strategy can affect Meroë
during Buhen's outage.

The [replay controller](../../tools/native_ai/late_placement/lite_service_unlock_replay.py)
accepts `--start 200 --end 221 --player 1 --supplier 1543`. Compare
`buhen-current` and `buhen-farm6` in the customer study. Use
`supplier-reservations.csv`, `builder-competition.csv.gz` and
`CSC_TEST_INPUT_STATE` alongside `CSC_MILESTONE_SERVICE_LINK`.

### Temporary recovery and a second disruption

The [diagnostic pair](../../tools/native_ai/late_placement/lite_repair_trial.py)
gave both arms the same private yields and the same callback. Only
`pulse-on` returned a positive preference while an eligible Farm was
pillaged. T200–212 results on the same saved position:

| Result | Off | On |
|---|---:|---:|
| All Service turns | 131 | 141 |
| Storekeeper and Innkeeper turns in Buhen | 0 | 10 |
| Resource-free Farm 1246 reservation value T201 | 197 | 298 |
| Other Farm 1027 reservation value T201 | 725 | 725 |

The native strategy started T200, the Farm won at 267 on T201, the
Builder repaired T203 and the strategy stopped T204. Both links ran
T204–208. On T209 the Farm disappeared but the Wheat remained. This
motivated including a legal rebuild in the integrated candidate.

The integrated `buhen-restore5` replay through T221 recognized the first
repair and earned six Service turns from T204 through T206. This time
the Farm was pillaged again, still present, on T207. Lua renewed demand
on T207–220. The game did not resume the strategy. The T216 reservation
was worth 165 and found no available Builder. The first strategy stop
on T204 put the next ordinary adoption outside this replay window.
The [strategy timing note](topics/csc/research-and-strategies.md) explains
the 20-turn gate. Rebuilding after outright removal still needs a live
example.

## Roxburgh passed on an unsupplied Quarter

14 December 2026 · Problems 1.8 and 2.2

On seed 121226117 we ran two T100–114 replays of checkpoint
`3555b8a04b38`. Both had the same SQL rules and an empty Base survey
for Apothecaries in Roxburgh. A prior test edited the amount on a
modifier already present in the save. Both runs still submitted
Apothecaries at 815. In the repeated test a fresh modifier ID made the
changed price visible in the native site preview.

| Same city and plot 1047 | `b2fresh` | `b4fresh` |
|---|---:|---:|
| Private points per neighboring terrain | −2 | −4 |
| Placement preview T100–112 | −11 | −23 |
| T104 contract 1723 | Apothecaries 815 | Entertainment Complex 733 |
| T112 foundation | Apothecaries | Entertainment Complex |

The standalone candidate uses the stronger price only with complete
information and no supplied option, including the frontier. The old
identifier remains in the catalogue to clear saved flags. The stronger
price does not stack with the positive layout clues. The city still
invested in the same tile. Test the wider shift in Quarter numbers,
supplier access and competing districts in the full games.
