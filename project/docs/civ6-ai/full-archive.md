# AI Full archive and the Lite shipping decision

26 December 2026. **AI Lite is the only CSC planner in the shipping project.**
The same Lite package runs with or without Community Extension. RHAI5
still selects its own profile through ModInUse and its planner setting.
The single-player checks and the prices used by Lite are unchanged.

## What earned the decision

Four Small Continents openings at Online speed, five original AI players
each, through turn 250. Stock means CSC gameplay with guidance off.
Lite shared stock's opening save. Full used separate CE saves with
matching geography, seats and starts. All three profiles ran without RHAI5.

The **last complete four-map Service comparison** used Lite `sea1`.
The [16 December report](standalone-lite-investment-matrix.md#four-map-result-16-december)
includes the per-seed changes and the intermediate candidates.

| Across four games | Stock | Lite sea1 | Full |
|---|---:|---:|---:|
| Active Service turns | 132 | 7,766 | 6,492 |
| Outside Storekeeper | 2 | 3,556 | 716 |
| Bakers and Tailors only | 132 | 6,523 | 6,492 |
| Active Services at T250 | 1 | 63 | 55 |
| Founded with viable owned Base | 21/168 | 151/199 | 114/182 |
| Last Base lost to a later decision | 8 | 29 | 2 |
| Mean popup-free seconds, 743 common intervals | 5.65 | 7.86 | 7.86 |

Full managed Bakers and Tailors explicitly. Apothecaries contributed
1,243 turns to Lite and zero to Full. On the shared industries the gap
was just 31 turns. The [later two-map lean1 comparison](standalone-lite-investment-matrix.md#two-lean-maps-17-december)
recorded 109 / 3,326 / 2,982 Service turns at 5.98 / 7.75 / 7.98 seconds.

### Latest four-map timing and endpoint check

The `links1` build (`fe7d229e`) finished on 18 December. On 26 December
we checked opening hashes, original player seats, protocol, Lite package
hashes, active mod IDs, shutdown and settings receipts from the placement
matrix. For each seed intersect the three clean turn lists in
`measured.json`, then pool intervals, giving each equal weight. Late
means starting after T200. Interior excludes intervals ending at a
five-turn controller stop. The full-game clocks include the cost of the
different empires the AI developed.

| Four games | Stock | Lite links1 | Full |
|---|---:|---:|---:|
| Mean popup-free seconds, 759 intervals | 5.71 | 7.35 | 7.98 |
| Interior mean seconds, 573 intervals | 4.88 | 6.34 | 7.03 |
| Late mean seconds, 151 intervals | 10.20 | 14.00 | 14.12 |
| Maximum seconds | 22.80 | 28.03 | 26.89 |
| Operational Quarters at T250 | 156 | 201 | 168 |
| Positive Service source properties at T250 | 1 | 52 | 55 |
| Outside Storekeeper | 0 | 29 | 10 |
| Cities / population | 189 / 2,015 | 206 / 2,353 | 193 / 2,216 |
| Production per turn | 6,093 | 7,637 | 7,275 |

Count one positive stage property per completed, intact Quarter for
the original AI players in each `full-census-250.json`. These endpoint
counts describe the producers. The earlier raw per-turn Lua logs were
cleared during disk cleanup, so the duration and individual recipients
of these links cannot be reconstructed from them.

| Seed | Stock | Lite links1 | Full |
|---|---:|---:|---:|
| 121226117 | 0 | 9 | 14 |
| 131226127 | 0 | 12 | 18 |
| 131226137 | 1 | 19 | 11 |
| 141226147 | 0 | 12 | 12 |

The [22 December load optimization](performance.md#gameplay-parity-through-turn-250)
matched all 1,893 Service turns in a separate one-map Lite replay.
Future tests should retain a compact per-turn Service export alongside
the endpoint and clocks before purging raw logs.

## What to carry forward

* **Protect the last supplier.** Full's most useful advantage was preserving
  the last Base. Track earlier losses to harvesting, Wonders, replacement
  improvements and districts separately. Count interruptions of operating
  links and their recovery time. Prefer alternate sites and redundant supply.
* **Measure both halves of a chain.** Use the actual gameplay definitions
  for partner eligibility, buyer effects and unlocks. Most promising gains
  come from converting an existing stocked layout into a working exchange.
  Keep the original customer and seller identities across turns.
* **Keep native decisions visible.** A hint, foundation, completed district,
  equipped pair and observed Service are different milestones. Full's
  [decision model](architecture.md#ai-full--how-customer-sql-and-lua-combine)
  and the civ6-ai skill remain useful for diagnosing where Lite loses a bid.
* **Keep a cost budget.** Lite used about 72% of Full's added mean turn
  time in links1. Late turns were very close. Compare fresh loads, reloads,
  popup-free turns and actual outcomes against guidance off on every release.

## Source and replay boundary

The eight historical Lua modules are archived in place under
[`Lua_UI/AI`](../../../Civ%20Supply%20Chains/Lua_UI/AI/). They are
excluded from project Content, imports and gameplay actions. Historical
test fixtures resolve those paths directly. The controller reads the
adjacency scanner and Quarter placement helpers only for diagnostics.
Only `CSC_AI_Lite.lua` ships from that directory. Its local Service
catalogue is the maintained reader. The archived economy code is frozen.

Use the original pinned build and matching CE version for historical
Full replays. A former Full save can have a different database of yields
and strategies. Keep its original environment for comparison until a
cross-version load has been tested. Full's settings, delivery notes and
old benchmark overlays describe that environment. Keep them out of new
release builds. The [RHAI5 study](rhai5-coexistence.md) and
[native findings](findings.md) remain available for future research.
