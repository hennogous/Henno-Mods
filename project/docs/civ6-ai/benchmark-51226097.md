# CSC AI benchmark on seed 51226097

All six games reached turn 250 on Small Continents at Online speed, on
Prince with Gathering Storm. Each opening was tested with CSC gameplay
and three guidance modes. Stock disables CSC guidance, Lite uses the
three-clue native policy, and Full uses the CE planner. The second opening
adds RHAI5 v5.32 beta to each mode. The same six leaders played in both
openings. Each set of three shared its terrain, resources and starting
plots. RHAI5 moved all six starts and changed 34 resource tiles between
the two openings, with the terrain, features and rivers held by the seed.
The guidance comparisons below use each opening's own Stock control.

## Results

- **CSC alone.** Lite delivered 198 non-Storekeeper Service turns and Full
  delivered 167. Full finished with 1,092 total Service turns and 12 active
  links, against Lite's 846 and seven. Lite delivered 119% of Full's
  non-Storekeeper gain and 77% of its total gain for 68% of its added
  turn time over Stock. The 30% timing target was 6.57 seconds, and Lite
  averaged 7.17 seconds.
- **CSC with RHAI5.** Lite delivered 124 Storekeeper turns across two
  links. Stock and Full delivered zero Service turns. All three recorded
  zero non-Storekeeper turns. Lite added 2.20 seconds per turn over Stock,
  and Full added 1.58 seconds, so Lite used 140% of Full's added time.
  Full's zero Service gain leaves the gain ratio undefined.
- **Where conversion broke down.** Standalone Lite found more supplied
  sites and customer pairs than Stock, then lost the last Base deposit at
  15 of its 32 Base-supplied foundations. Full lost it at two of 24. With
  RHAI5, Lite founded 62 Quarters beside Base, yet at turn 250 none of its
  supplied Quarter–customer combinations had both working buildings at
  the same stage. Full had three intact Bakers and zero working producer
  buildings at the endpoint. Its CE planner continued to publish.

## Services

A Service turn is one operating producer–customer link for one sampled
turn. Each column counts the same turns as the other two in its opening.
The standalone comparison covers turns 2–250. The RHAI5 comparison covers
turns 2–249 because Lite's final UI Service sample is turn 249. All six
have a verified physical census and save at turn 250.

| Metric | Stock | Lite | Full | Stock + RHAI5 | Lite + RHAI5 | Full + RHAI5 |
|---|---:|---:|---:|---:|---:|---:|
| Storekeeper turns | 0 | 648 | 925 | 0 | 124 | 0 |
| Innkeeper turns | 0 | 106 | 148 | 0 | 0 | 0 |
| Sacristan turns | 0 | 92 | 0 | 0 | 0 | 0 |
| Dockmaster turns | 0 | 0 | 0 | 0 | 0 | 0 |
| Groundskeeper turns | 0 | 0 | 19 | 0 | 0 | 0 |
| **Non-Storekeeper turns** | **0** | **198** | **167** | **0** | **0** | **0** |
| **Total Service turns** | **0** | **846** | **1,092** | **0** | **124** | **0** |
| Total through turn 200 | 0 | 507 | 637 | 0 | 107 | 0 |
| Distinct links that operated | 0 | 11 | 12 | 0 | 2 | 0 |
| Active links at last live reading | 0 | 7 | 12 | 0 | 0 at T249 | 0 |
| Observed interruptions / resumptions | 0 / 0 | 7 / 3 | 1 / 1 | 0 / 0 | 2 / 0 | 0 / 0 |

Standalone Lite's eleven distinct links were eight Storekeepers, two
Innkeepers and one Sacristan. Full's twelve were seven Storekeepers, four
Innkeepers and one Groundskeeper. Full's Storekeepers accumulated 277
more turns than Lite's despite having one fewer distinct link. Both of
Lite's Storekeepers with RHAI5 had stopped by the turn-249 reading.

## Placement, customers and supplier retention

Foundation counts come from placement events by the original AI players.
The endpoint census reflects current ownership. Conquest, pillaging and
unfinished districts can change the relationship between those counts.
The +3 threshold uses recorded Production plus Gold adjacency at
foundation. The customer pair counts cover distinct observed
Quarter–customer combinations across all physical censuses, independent
of whether their buildings or suppliers were working. City Centers are
excluded from the placement-order rows.

| Metric | Stock | Lite | Full | Stock + RHAI5 | Lite + RHAI5 | Full + RHAI5 |
|---|---:|---:|---:|---:|---:|---:|
| Bakers / Tailors founded | 17 / 18 | 23 / 20 | 20 / 4 | 3 / 1 | 42 / 26 | 10 / 2 |
| Founded beside owned Base | 11/35 | 32/43 | 24/24 | 3/4 | 62/68 | 4/12 |
| Founded beside already-improved Base | 4 | 7 | 6 | 2 | 30 | 2 |
| Founded beside Base and Specialty | 2 | 2 | 5 | 2 | 4 | 0 |
| Founded at +3 adjacency or higher | 2 | 8 | 9 | 2 | 16 | 1 |
| First loss of last Base, per supplied foundation | 1/11 | 15/32 | 2/24 | 2/3 | 18/62 | 1/4 |
| Intact Bakers / Tailors at turn 250 | 15 / 17 | 22 / 19 | 17 / 4 | 3 / 3 | 22 / 9 | 3 / 0 |
| Commercial Hub pairs | 3 | 11 | 8 | 0 | 12 | 6 |
| Holy Site pairs | 0 | 3 | 0 | 0 | 3 | 0 |
| Harbor pairs | 2 | 1 | 0 | 0 | 1 | 0 |
| All other non-City Center pairs | 3 | 8 | 4 | 1 | 3 | 0 |
| Quarter first / customer first / unresolved | 6 / 1 / 1 | 18 / 5 / 0 | 9 / 3 / 0 | 0 / 0 / 1 | 8 / 9 / 2 | 6 / 0 / 0 |

Standalone Lite lost the last Base deposit at 47% of its supplied
foundations. District or Wonder placement covered the deposit in
13 of those first losses, including four Commercial Hubs. Full lost the
last Base at 8% of its supplied foundations. The sample includes one
first loss by harvest under standalone Lite. With RHAI5, seven of Lite's
18 first losses were confirmed harvests and five were district or
Wonder placement.

At turn 250, standalone Full had 12 Bakers with working Base adjacent
to a Stage 2 host, seven with both buildings working. Lite had six
and five, respectively. Standalone Lite also had three Tailors with
working Base and a Stage 3 host, two with both buildings working.
With RHAI5, Lite had six equivalent Bakers Stage 2 opportunities with
working Base and a host. Three had neither working building, two had
only the customer and one had only the producer. Four Tailors with
working Base and a Stage 3 host all had the customer building and
still needed their producer.

Standalone Lite published 22 signed customer patterns for ten distinct
city, district and plot combinations. The AI built the signaled
Commercial Hub at Córdoba and its Innkeeper operated at the endpoint.
It also built the signaled Peairt Harbor. The Lighthouse and Textile
Workshop were completed, and a Neighborhood covered the sole Sheep on
turn 202. The game recorded zero Dockmaster turns. Lite + RHAI5
published one signed pattern, for a Commercial Hub. The strategies and
resulting games differ across arms. These trace observations show
where cues were published and followed by construction. Isolating
their effect on a winning footprint needs a matched replay of the
same Lite policy with that cue switched off.

## Why Full + RHAI5 recorded zero Service turns

The passive observer reported zero operating links and zero unreadable
effects on every turn from 2 through 250, including the turn-100 reload
boundary. All five original AI players unlocked Feudalism by turn 87.

**RHAI5 placed all 12 Quarter foundations directly.** The RHAI5 v5.32
district planner (`RH_m028.lua`) calls `CreateIncompleteDistrict` after
its own site comparison. Its `K243` placement records match all 12
foundations by turn, player, district type and plot coordinate. At
Meroë it placed both a Bakers and a Tailors on turn 14. The Tailors
had no Base. Civ's production system could still pick up the district
later, with its footprint already set by RHAI5.

Full logged a positive bid for 237 distinct player, city, Quarter and
plot combinations, compared with 165 in standalone Full. Four of the
12 RHAI5 placements coincided with a previously backed site. Those
were the only four with owned Base, and their last positive bid was
four to seven turns before foundation. All 24 standalone Full
foundations matched a positive bid on the same turn or the turn
before. Native receipts recorded score writes in both runs. The
RHAI5 placement records explain the gap between those writes and the
actual foundations in the combined game. The same record matched 67
of 68 Quarter foundations in Lite + RHAI5, including 61 beside Base.
The next compatibility test can use RHAI5's existing adjacency reader
to check whether a CSC site cue reaches its own comparison directly.

**The best Bakers chains stalled on opposite buildings.** At turn 175,
four intact Bakers had working Base and an adjacent operating City
Center. Three had the Granary and still needed the Mill. El Kurru had
bought its Wind Mill on turn 160 and still needed the Granary. Full's
Granary offer there reached the native city queue. The census shows
El Kurru still lacked its Granary at turn 225, by which point the
Quarter and Mill were damaged. A Water Mill was also bought in Calcutta
on turn 128, where the censuses found no adjacent Base. No census
found a supplied Bakers Quarter with both buildings operating.

The Stage 2 producer offers in this benchmark wrote to the standard
building nomination score. The CSC producer adapter leaves the separate
direct queue bid unset, which matches the Mill receipts. The Granary
adapter can use that queue bid and did so in this run. For both Mill
and Granary, the receipts measure a change to the native valuation.
They can be joined to the order log to track the eventual investment.

**Tailors never established a supplied customer pair.** Neither of
the two foundations had owned Base, and no Harbor or Holy Site pair
appeared in the physical censuses. Together these outcomes locate the
failure at footprint selection and building follow-through. RHAI5 changed
the opening map and starts, so the Service gap between the full games
combines geography and AI behaviour. The direct placement conflict
is identified independently through the matched foundation records.

## Turn time

These are elapsed game-turn intervals, including the game workload
caused by the resulting empires. The comparison intersects turns
across the three arms in each opening and excludes recorded popup
delays, controller handoffs and save reloads. Full's internal publisher
clock is measured separately. The three-clue Lite benchmark did not
isolate Lite's processing within each interval.

| Turn window | Stock | Lite | Full | Stock + RHAI5 | Lite + RHAI5 | Full + RHAI5 |
|---|---:|---:|---:|---:|---:|---:|
| 1–50 mean | 2.16 s | 2.21 s | 2.42 s | 2.74 s | 3.52 s | 3.53 s |
| 51–100 mean | 3.74 s | 4.23 s | 5.06 s | 5.68 s | 8.32 s | 7.28 s |
| 101–150 mean | 6.19 s | 6.72 s | 7.71 s | 10.30 s | 14.39 s | 11.22 s |
| 151–200 mean | 8.31 s | 10.71 s | 10.04 s | 16.39 s | 18.30 s | 17.36 s |
| 201–250 mean | 10.24 s | 12.19 s | 13.31 s | 13.80 s | 15.43 s | 17.34 s |
| **Overall mean** | **6.10 s** | **7.17 s** | **7.67 s** | **9.71 s** | **11.92 s** | **11.29 s** |
| Maximum | 16.07 s | 18.54 s | 19.78 s | 60.80 s | 47.99 s | 33.65 s |
| Clean intervals | 193 | 193 | 193 | 189 | 189 | 189 |

Full's publisher clock averaged 1.40 seconds per observed turn
standalone and 1.30 seconds with RHAI5, with maxima of 3.01 and 3.66
seconds. Each had 249 publisher observations. With RHAI5, the slower
overall Lite mean came from turns 51–200. In the last 50 turns Lite
averaged 1.91 seconds less than Full.

## Economy at turn 250

Totals cover surviving original AI players. Production, Food and Gold
are per-turn values. Treasury is the reserve at the snapshot.

| Metric | Stock | Lite | Full | Stock + RHAI5 | Lite + RHAI5 | Full + RHAI5 |
|---|---:|---:|---:|---:|---:|---:|
| Surviving AI players / cities | 5 / 53 | 5 / 50 | 4 / 44 | 5 / 66 | 5 / 56 | 5 / 58 |
| Population | 556 | 607 | 491 | 552 | 470 | 444 |
| Production | 1,759 | 1,846 | 1,730 | 1,421 | 1,780 | 1,485 |
| Food surplus | 209 | 157 | 135 | 248 | 220 | 139 |
| Gross Gold | 1,737 | 2,428 | 1,742 | 1,349 | 1,136 | 1,392 |
| Maintenance | 1,287 | 1,536 | 1,519 | 1,103 | 964 | 1,029 |
| Net Gold | 450 | 892 | 223 | 246 | 172 | 363 |
| Treasury | 4,699 | 3,071 | 5,215 | 382 | 349 | 1,087 |

The economic ranking changed during play. At turn 200, Full + RHAI5
had 2,276 Production and Lite + RHAI5 had 2,181. By turn 250, they
had 1,485 and 1,780. City counts fell from 61 to 58 and from 65 to
56, respectively. Treat those totals as outcomes of each whole game.

## Evidence and recovery

- The Lite arms share identical gameplay and connector hashes. Stock
  and Lite used Firaxis GameCore in both openings. Only Full loaded CE.
  The RHAI5 arms verified the same v5.32 beta database tags and isolated
  that build with a local copy whose manifest ID was the only change.
- All three RHAI5 games lost the original observer. Lite, Full and Stock
  resumed from turns 160, 100 and 190 respectively. All original AI
  seats kept playing autonomously through the final handoff.
  Stock used the automatic recovery and reached turn 250.
- The turn-250 saves and their Load Game copies were checked against
  their receipts. The controller verified settings restoration for all
  six. Lite + RHAI5 needed separate reconciliation after Civ hung
  while exiting. The other five sessions have normal close receipts.

| Run | Turn-250 save SHA-256 prefix |
|---|---|
| Stock | `5575b80978a6` |
| Lite | `bc004eae83d9` |
| Full | `e49930dcbaad` |
| Stock + RHAI5 | `d36e36b971a6` |
| Lite + RHAI5 | `1d2b2a6b4cc2` |
| Full + RHAI5 | `5f2e20500ca2` |

The local campaign is archived under `csc-small-online-51226097` on
Shadow. Use `comparison.json` there and in its `rhai5-v532` subfolder
for the two matched summaries, beside the individual run logs, censuses
and endpoint receipts. The trial is a single seed with three arms per
opening. For prior seeds, policy details and the controller recovery
history, see [the AI Lite research log](ai-lite-80-20.md).
