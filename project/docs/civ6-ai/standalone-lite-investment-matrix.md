# Standalone Lite investment benchmarks

14 December 2026. Small Continents, Online, five AI seats and one observer,
through T250. Windows Steam XP2 `4de40abf`. All games use the three-Quarter
gameplay package and policy performance fix. RHAI5 is parked.

**Study in progress.** The four registered seeds in play order are
131226127, 121226117, 131226137 and 141226147. The last is new.
Use all four maps before choosing a default.

| Profile | Treatment |
|---|---|
| Stock | CSC gameplay with no CSC guidance |
| Previous Lite | [Cost-scaled Service research](https://github.com/hennogous/Henno-Mods/commit/c8da4da6) and earlier supplier protection |
| Candidate | [restore5](https://github.com/hennogous/Henno-Mods/commit/8a5438b8), including the early buyer, Stage 4 pairs, Specialty ranking, no-Base penalty and conditional recovery |
| Full | Pinned Dev CE and the independent Full planner. Its managed bids cover Bakers and Tailors. The generic connectors also recognize Apothecaries. |

Stock and Lite use the same T1 save per seed. Full requires a separate
CE opening. The [game driver](../../tools/native_ai/late_placement/lite_investment_benchmark.py)
checks the map signature, roster, starts, active mods, profile hashes and
restoration. The [report](../../tools/native_ai/late_placement/lite_investment_results.py)
uses only turns measured across all four games for that seed. Run with
the study root `Desktop/Codex/csc-lite-investment-matrix-20261213` and
`--arms stock current restore5 full`. Use `--seeds` to select completed maps.

## 131226127

249 shared Service readings and 195 shared popup-free turn times. Each
Service turn is one active physical link on one turn. Placement counts
use owned deposits at foundation, including unimproved ones.

| Measure | Stock | Previous Lite | Candidate | Full |
|---|---:|---:|---:|---:|
| Total Service turns | 23 | 2,508 | 2,516 | 1,854 |
| Outside Storekeeper | 0 | 1,210 | 995 | 287 |
| Bakers and Tailors only | 23 | 1,962 | 2,017 | 1,854 |
| Apothecaries | 0 | 546 | 499 | 0 |
| Distinct links ever active | 1 | 32 | 28 | 19 |
| Active at T250 | 0 | 23 | 22 | 18 |
| Founded with Base / starts | 5/42 | 42/56 | 40/46 | 27/41 |
| Both material classes | 2 | 3 | 5 | 2 |
| Supply interruptions restored | 0/1 | 4/13 | 7/11 | 5/6 |
| Cities at T250 | 49 | 54 | 49 | 43 |
| Combined Production at T250 | 1,570 | 2,136 | 2,008 | 1,781 |
| Mean seconds | 5.43 | 8.13 | 8.85 | 7.71 |
| Maximum seconds | 19.38 | 26.21 | 28.70 | 23.11 |

**The customer link remains the main weakness.** By T100 the candidate
had ten completed Bakers with working Base and no completed neighboring
Hub. Previous Lite had seven with working Base, two with Hubs. The first
Innkeeper slipped from T85 to T126. The candidate lost 218 Innkeeper
turns, almost the entire 215-turn drop outside Storekeeper. It established
six Innkeeper chains compared with eight previously.

For repeated working-supply suggestions the candidate got 16/21 customer
districts completed, including five exact placements, versus 11/23 and
four exact previously. Twelve candidate opportunities received a future
buyer and nine of those had a matching district submission from the offer
turn onwards. See [the customer study](standalone-lite-customers.md) for
the opportunity definition and the separate decisions.

**Timing.** The candidate achieved 136% of Full's added Service turns
and took 150% of Full's added wall time over stock. The different cities,
population and production all contribute to wall time. During the previous
Lite run the observer switched at T235. The comparison uses the restored
prefix and tail. A local binary analysis also overlapped part of that run.
Full published on all 249 monitored turns without failure.
