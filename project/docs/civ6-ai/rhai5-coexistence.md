# CSC AI and RHAI5 coexistence

## Lite with RHAI5

The main ModBuddy project includes the paired-building policy in
[shared Lite SQL](../../../Civ%20Supply%20Chains/Data/CSC_Q_ALL_AI_Lite.sql)
and [gameplay Lua](../../../Civ%20Supply%20Chains/Lua_UI/AI/CSC_AI_Lite.lua).
Build CSC normally. The mod needs no replay tools at runtime. RHAI5 still
owns early foundations and its spending decisions. Lite translates CSC's
economic relationships into site clues, player preferences and up to two
city-specific building forecasts. The [paired result](#three-seed-paired-result-11-december-2026)
covers all three known games. Two different Quarter investment paths can
receive +48 each, including an eligible first buyer before Quarter completion.
The shared candidate adds another +96 when that building completes a
supplied exchange. The prerequisite and preparatory choices stay at +48.
The buyer and producer can belong to different cities of the same player.

Lite loads when neither Dev CE ID is present, or when the player opts
out of Full. A separate [ModInUse marker](../../../Civ%20Supply%20Chains/ModSupport/ModSupport_RHAI5_Lite.sql)
loads at 800012 only alongside Workshop v5. Shared SQL runs at 800013.
Without that marker it selects standalone Lite. With the marker it checks
the Workshop planner strategy and enabled setting before adding active
job edges, preferences or listener requests. Lua runs at 999990 and reads
the database's selection. Active cities need a positively identified single-player game
and an original AI seat. Later eras use the configured opening turn.
Unknown seats in old saves retain only database guidance.

**Delivery check on 81226097.** Civ loaded both Native actions with the
Workshop active and CE absent. Gameplay lacked `IsHotseat` at startup,
so the first attempt missed the listener. Using the read-only UI bridge
for single-player confirmation yielded 56 reviews across 39 cities on
turns 100–106. The controller restored the package and settings. This
replay used the staged profile before the source cleanup. The ModBuddy
version removes fixture-only paths, suppresses routine tracing, registers
one forecast rule per building and guards planner-disabled configurations.
An in-memory rebuild from the Workshop gameplay database matched the
reference across 280,735 selected rows. Both produced nine improvement
edges, three first-producer preferences and 42 strategy conditions.
Switching the planner off reduced all three counts to zero. The offline
checks also exercise later-era seats and all 24 combinations of mod IDs
and advanced-planning setting.

The follow-up loaded the cleaned ModBuddy sources on the same turn-100
save via the automatic actions. The Workshop gameplay context recorded
64 reviews across 43 cities from 100 through 107 inclusive. The controller
verified shutdown and restored preferences. This checks delivery of the
single-forecast profile. On 11 December the paired ModBuddy sources loaded
through the same automatic actions on turns 75–90 of 81226097. Civ logged
98 city reviews, two changes to the second forecast and no Lite runtime
faults. The controller closed Civ normally and verified settings restoration.
The three paired games measured the equivalent frozen benchmark build.

For an older pinned build, the [delivery check](../../tools/native_ai/late_placement/rhai5_delivery.py)
can stage these checked-in files without rebuilding the installed game.
Run `python project/tools/native_ai/late_placement/rhai5_delivery.py "<pre-integration CSC manifest>" "<new output directory>"`.
Optional `--verify-reference "<seller48 folder>"` checks the historical
benchmark assembly against its archive. The saved-game replayer's
`--test-delivery` selects the current shared sources, switches on
city receipts and restores all installed files after Civ closes.

### Numbered roadmap for Lite with Workshop v5.222

**A native pairing signal worth testing if ordinary customers keep losing.**
The Workshop planner has an extra look-ahead for ordinary districts,
separate from its unique-district type preference. It sums named standing
adjacencies in each direction and treats a contribution of at least two
per tile as a strong relationship. Its site scorer can then value an open,
owned neighbour where the missing partner district could go. A read of
the loaded database found one unit in each direction for Bakers–Hub and
Tailors–Hub, Holy Site and Harbor. CSC's dynamic clues can influence the
live site score; this particular Workshop lookup reads the static SQL rows.

An offline execution of the subscribed v5.222 profile and cluster functions
isolated the contribution for one ordinary population-consuming partner.
With a legal adjacent footprint it went from zero at +1 to 4.8 Workshop
site points at +2. It stayed zero if the partner already existed in the
city or the neighbouring footprint was illegal. Other score terms still
compete. The potential payoff is an earlier customer district that leaves
room for its future Quarter. The Workshop's footprint check has no CSC
material requirement. A comparison should therefore count supplied pairs
and last-Base losses before adopting any standing increase. See the
[source functions and score units](https://github.com/hennogous/civ6-ai/blob/main/references/engine/modding-controls.md#rhai5-also-reads-private-adjacencies).

**Workshop-only trial, `futurepartner1`.** Ten of the 64 first last-Base
losses across the three earlier closing-building games involved a district
that hosts one of the affected Quarter's Services. Four suppliers were
working, six were undeveloped or inactive, and nine of the ten losses
matched RHAI5's own foundation receipt. Seven were Bakers losing their
last Base to a Commercial Hub. This is a reason to test moving an existing
incentive before adding more standing value to every adjacent footprint.

The [trial SQL](../../tools/native_ai/late_placement/workshop_future_partner.sql)
redistributes each Service pair's existing two private units. The customer's
named adjacency goes from one to two, and the Quarter's reverse adjacency
from one to zero. At ordinary multipliers, a completed neighbour still
contributes 12 points across RHAI5's direct and reverse terms. A prospective
Quarter can now enter its partner lookup. Different district multipliers,
unfinished neighbours and the Workshop's +4 adjacency breakpoint can change
the result. The copied gameplay database changed 14 pairs, including unique
districts. A standalone database check changed zero rows. The shipping rules
continue using one unit each way.

Compare the pinned `earlycustomer1` and `futurepartner1` packages on the
same 81226097 T125 save through T137. The original Cempoala Holy Site on
T131 had one initially clear neighbouring Tailors footprint beside a mapped
Base. Nuri provides a separate case with a Tailors already present. The
passive observer records each watched city's actual Workshop partner list,
type and site scores. Count realized foundations, supply losses and later
Service turns before selecting a default.

The three turn-250 `closeTrade` games used the same placement rules,
two slots and saved opening as their paired Workshop controls. Only
the last building received the additional valuation.

| Map seed | Paired → graded Service turns | Non-Storekeeper | Standalone total / non-Storekeeper | Paired → graded mean seconds |
|---|---:|---:|---:|---:|
| 101226097 | 553 → 938 | 172 → 304 | 1,232 / 279 | 7.89 → 7.81 |
| 51226097 | 556 → 1,058 | 242 → 450 | 839 / 196 | 9.43 → 8.74 |
| 81226097 | 1,588 → 1,548 | 563 → 666 | 674 / 172 | 11.35 → 10.80 |
| **Pooled output** | **2,697 → 3,544** | **977 → 1,420** | **2,745 / 647** | |

These are shared Service observations and matched popup-free intervals.
The graded arms gained Storekeeper, Innkeeper and Sacristan turns on
the first two maps. On the third, a gain of 110 Innkeeper turns partly
offset a loss of 143 Storekeeper and seven Sacristan turns. Turn-250
Production moved from 1,790 to 1,769, from 1,934 to 2,207 and from 1,425
to 1,654 respectively. All three native sessions closed normally with
settings restored. The shared release also passed a 75–90 Workshop replay
with 112 city reviews and six forecast grade changes. It adds shared
supplier protection and is being tested separately on both mod stacks.

This table describes the three-seed `seller48` starting point. The paired
profile adds the second building opportunity and earlier buyer preparation
described above. The [main roadmap](roadmap.md)
also records AI Full capabilities. The table below applies to Lite only.
The Workshop chooses and places foundations. Civ compares production
requests. Both read native signals. One city can renew a 12-turn preference
for the whole player. A private adjacency pattern or building forecast
can focus the incentive on a particular city.

| Problem | Current approach | Main limit or next test |
|---|---|---|
| 1. Quarter | Rank owned Base sites using additional Base, Specialty, working inputs, terrain and partners. Use revealed frontier sites to reject misleading clues. Renew type interest for a supplied unfinished Quarter with an operating early customer district. | Let Workshop acquire land and lock cost. Test the first production decision after placement. |
| 2. Customers and protection | Reciprocal +1 adjacency, up to three local customer clues and selective deductions for covering a last Base or Specialty. Include mapped replacements and nearby cities. | A better rival can still win. Track supply loss across all causes. |
| 3. Materials | Improve the value of compatible jobs. Request a Builder for actionable work without a nearby charged worker once a producer exists or can be built. | Test requesting one from foundation. Ordinary research, assignments and routing remain in play. |
| 4. First producer | Conditional tech or civic and building preferences, a major-leader preference, and a local +48 forecast when an operating buyer can use the result. | The two sides can wait for each other. |
| 5. First buyer | Ask for a legal building from foundation. Add +12 locally for a working supplier and producer. | The paired trial offers +48 earlier. Granaries still lag on two openings. |
| 6. First Service | Let normal research unlock the Service and gameplay activate it. | No chain-specific Feudalism or Naval Tradition preference. |
| 7. Stage 3 producer | Conditional research and construction interest plus the same +48 local forecast for the producer or a needed prerequisite. | No explicit Full-style population thresholds. |
| 8. Stage 3 buyer | Favor a legal adjacent customer building and its host. | A separate +48 Temple offer won earlier in Tenochtitlan. Its Textile Workshop was still missing at 140. |
| 9. Stage 3 Service | Establish physical pairs and rely on normal unlocks. | Innkeeper and Sacristan operated. |
| 10. Stage 4 producer | Request a legal producer when Base and Specialty both work. | No targeted research or stronger local forecast. |
| 11. Stage 4 buyer | Ordinary mapped buyers can receive construction interest with supply and producer readiness. | Wonder sites remain with normal AI. |
| 12. Stage 4 Service | Rely on normal unlocks and gameplay. | None observed. Strategy weighting in 6.2, 9.2 and 12.2 remains deferred. |
| 13. Recovery | Recheck changes and allow demand for repairing a supplier. | Building and district repair, harvest prevention and loss recovery need work. |
| 14. Coordination | Reuse the city's survey, refresh demand and rank one local building forecast. | No comprehensive pricing of future Service effects or empire-wide project sequencing. |
| 15. Trade | Ordinary route selection. | Import opportunity cost and CSC destination guidance are deferred. |

### Retake, 10 December 2026

#### Three-seed paired result, 11 December 2026

The paired trial gives a city two distinct local building forecasts. When
the next exchange needs both buildings, it can prepare a legal buyer for
a supplied Quarter under construction. The Stage 2 buyer receives +48 in
the local forecast. A more advanced, ready exchange keeps priority. Civ
decides what to build or buy. These are native valuation inputs, with no
extra yields paid to the city.

| Small Continents, Online | 51226097 | 81226097 | 101226097 | Combined |
|---|---:|---:|---:|---:|
| Original Lite + RHAI5 | 133 | 267 | 32 | 432 |
| Paired Storekeeper | 314 | 1,025 | 381 | 1,720 |
| Paired Innkeeper | 118 | 484 | 91 | 693 |
| Paired Sacristan | 124 | 79 | 81 | 284 |
| Paired total | 556 | 1,588 | 553 | 2,697 |
| Standalone Lite | 839 | 674 | 1,232 | 2,745 |
| Paired / standalone outside Storekeeper | 242 / 196 | 563 / 172 | 172 / 279 | 977 / 647 |
| Paired / standalone total | 66% | 236% | 45% | 98% |
| Paired / original seconds per turn | 9.41 / 9.45 | 10.88 / 10.29 | 7.88 / 7.83 | 9.35 / 9.16 |

All games reached 250. Use the shared Service observations through 249
on 51226097 after observer elimination, through 250 elsewhere. The time
means use 561 common popup-free turns. The paired trial reached 98.3% of
standalone overall and 151% outside Storekeeper. The 32 Storekeeper, 15
Innkeeper and four Sacristan links count distinct chains ever seen working.
No other Service contributed. Keep paired as the experimental baseline.
The two weaker openings together reached only 53.5% of standalone.

Two Bakeries served two Markets at once. The second customer added 29
Innkeeper turns on 81226097 and 25 on 101226097. Each had its own
active effect. Counting each Quarter and Service once per turn instead
gives 2,643 turns. All 2,697 links were distinct by recipient, type,
owner and turn.

| Three games combined | Original | Paired | Standalone |
|---|---:|---:|---:|
| Foundations with Base / all observed | 161 / 179 | 175 / 200 | 95 / 125 |
| Lost final Base at least once | 50 | 58 | 43 |
| Completed within ten turns / tracked | 5 / 163 | 22 / 184 | 93 / 108 |
| Completed by endpoint / tracked | 122 / 163 | 139 / 184 | 107 / 108 |
| Production at 200 | 6,421 | 6,433 | 3,750 |
| Production at 225 | 5,988 | 6,127 | 4,752 |
| Production at 250 | 6,125 | 5,149 | 5,660 |
| Cities at 250 | 197 | 187 | 147 |
| Damaged Quarters at 250 | 44 | 49 | 4 |
| Mean Production | 3,509 | 3,340 | 2,290 |
| Mean net Gold | 882 | 1,117 | 1,153 |
| Mean food surplus | 604 | 602 | 508 |

The economy means use ten 25-turn snapshots of the combined AI empires.
Production ended lower on all three paired maps. The deficit opened after
225 amid damage and city losses. Compare surviving cities and earlier
output on the next trial. Construction delay uses identifiable foundations
through turn 200, giving each at least 50 turns of follow-up in
[the comparison tool](../../tools/native_ai/late_placement/lightweight_results.py).

Track the same player and city IDs **within** each game from 225 to 250.
An ownership change counts as an exit and an entry. This separates the
change in retained cities from turnover, including conquest or elimination.

| Final 25 turns, three games | Original | Paired | Standalone |
|---|---:|---:|---:|
| Retained player/city IDs | 180 | 174 | 134 |
| Exited / entered | 10 / 17 | 21 / 13 | 1 / 13 |
| Production change in retained cities | +35 | −370 | +779 |
| Production entering minus exiting | +102 | −608 | +129 |

Of the paired decline of 978 Production, 62% came from turnover. The
strongest Service map, 81226097, accounted for 773 of the decline.
On that map ten cities left their original owners' counts, taking 462
Production at their earlier rates. On 51226097, retained cities gained
71 Production. Watch the spread across players and the late losses when
comparing the next candidate. A single endpoint cannot identify the
cost of the building incentives.

Of 58 first losses of the last owned Base, 35 coincided with placement
on the tile, including ten Wonders, seven Neighborhoods, six Commercial
Hubs and five Aerodromes. Sixteen matched direct Workshop placements.
Eight other losses were confirmed harvests, six involved ownership and
nine had a resource change or removal without a confirmed cause. Only six
of the 58 Quarters had already operated a Service, three on the preceding
turn. Protecting only established Services leaves most exposed sites out.

**The best next opportunity is the first customer building.** Through
125 the paired games selected Granary for production nine times against
56 standalone, excluding purchases. At 200, among 32 operating Bakers
beside an operating City Center with working Base, 16 had both buildings,
14 only the Mill, one only the Granary and one neither. Standalone had
both in 17 of 21. The strong seed had both in 9 of 12 paired cases,
compared with 4 of 11 and 3 of 9 on the weaker two. Test earlier buyer
demand there. Trace submissions, purchases and completion separately.

#### Where the early buyer signal stops

Six Bakers on those two maps had a working Mill and Base beside a working
City Center without a Granary at **each** of 150, 175 and 200. Follow
the Quarter plot in the foundation and completion events, then use the
adjacent City Center plot for the first Granary publication in either
local slot. Match the owner and city name to the ordinary building
requests in each session's AI_CityBuild log, clipping at the resume turn.

| Seed and city | Quarter plot | Founded | Finished | Granary cue | First Mill request | Ordinary building requests from cue through 200 |
|---|---:|---:|---:|---:|---:|---:|
| 51226097 Kristiansand | 676 | 75 | 86 | 80 | 89 | 15 |
| 51226097 Texcoco | 1098 | 25 | 52 | 39 | 62 | 3 |
| 51226097 Xochicalco | 1401 | 34 | 63 | 64 | 68 | 12 |
| 101226097 Madurai | 828 | 98 | 109 | 124 | 126 | 6 |
| 101226097 Seville | 2016 | 22 | 93 | 116 | 136 | 3 |
| 101226097 Ayr | 2435 | 94 | 134 | 122 | 140 | 7 |

All six published before their first Mill request. Of the 46 ordinary
building requests after publication, zero named a Granary. In Texcoco,
walls took two of three and the Wind Mill the third. In Madurai, four of
six went to a Market. Other paths also compete. Texcoco logged 28
separate Manage Great Person requests. None of these six cities had a
recorded Granary production selection by 200.

The [buyer-window comparison](../../tools/native_ai/late_placement/rhai5_saved_building_replay.py)
starts from the paired game's own save. It tests an extra 96 private
units on a selected Stage 2 customer, including preparation, with the
ordinary producer amount held fixed. Compare previews on the same legal
turn, then building submissions, paid purchases, queue choices and actual
operation. The independent close-trade replay instead strengthens the
last building only, on either side of a transaction.

The matched 51226097 replay ran through turn 110. Seven city/building
pairs saw the extra buyer amount on 133 common eligible observations.
Granary orders went from one to four. Kristiansand started on 83 instead
of 97, and Ixtapaluca, Madrid and Kawa selected Granaries. Lighthouse
orders went from three to one. Neither arm had an active Service in the
window. This supports an earlier first-buyer signal where that specific
building is missing. Test the trade-completing incentive separately over
the whole game before choosing either policy for normal play.

#### When one building completes a transaction

On 81226097 the same turn-150 save replayed through 180 yielded 179
Service turns with ordinary paired offers and 235 with `closeTrade`.
Storekeeper rose from 123 to 187, while Innkeeper fell from 56 to 48.
The extra 96 units appeared in 65 matched legal previews across nine
city and building combinations. This is a private valuation input.
The city still pays for its selection. Preparing both buildings remains
at the ordinary strength until a working partner exists.

The [Workshop trial assembler](../../tools/native_ai/late_placement/rhai5_workshop_profile.py)
now reproduces this replay policy for a fresh run from each pinned
opening. Test the two weaker maps first. Check losses in later exchanges,
especially where an early investment competes with a Stage 3 producer.
Reloaded buildings can retain the original save's earlier forecast amount.
Use matched changes in the preview to establish which signal reached Civ.

#### Paired results on 51226097 and 101226097

The second game reached 250 after the original observer was eliminated.
Its last Service observation was turn 249. Compare all arms through
249 on that seed. Its separate economic census still covers turn 250.
On 101226097 the observation window includes 250. Both games restored
the original settings. The table above includes the subsequent 81226097 run.

| Through the shared observations | 51226097 | 101226097 | Combined |
|---|---:|---:|---:|
| Original integration | 133 | 32 | 165 |
| Paired Storekeeper | 314 | 381 | 695 |
| Paired Innkeeper | 118 | 91 | 209 |
| Paired Sacristan | 124 | 81 | 205 |
| Paired total | 556 | 553 | 1,109 |
| Standalone total | 839 | 1,232 | 2,071 |
| Paired / standalone outside Storekeeper | 242 / 196 | 172 / 279 | 414 / 475 |
| Paired / original popup-free mean seconds | 9.41 / 9.45 | 7.88 / 7.83 | |

The paired trial reached **53.5% overall and 87.2% outside Storekeeper**.
On 51226097, seven Storekeepers opened on average at turn 188 against
eight at turn 129 standalone. Across both games at 200, 20 Bakers had
a functioning Quarter, working Base and operating City Center next door.
Seven had both buildings, 11 only a Mill, one only a Granary and one
neither. Standalone had both in 13 of 17 cases. Through 125 the paired
AI selected Granary in six city production decisions across both games
versus 36 for standalone. These counts exclude purchases.

| Combined AI economies | Original | Paired | Standalone |
|---|---:|---:|---:|
| Production at 150 | 2,758 | 2,750 | 1,215 |
| Production at 200 | 4,208 | 4,232 | 2,375 |
| Production at 250 | 4,595 | 3,724 | 3,454 |
| Damaged Quarters at 200 | 2 | 8 | 2 |
| Damaged Quarters at 250 | 21 | 35 | 4 |
| Mean Production | 2,345 | 2,234 | 1,426 |
| Mean net Gold | 612 | 662 | 778 |
| Mean food surplus | 399 | 400 | 300 |

Means use the ten 25-turn snapshots. Production was close through 200,
then fell behind as damage spread. Track both per-seed terminal outcomes
and the path through the game before promoting a profile. Keep the
single-forecast ModBuddy version through the follow-up trials.

#### Two local forecasts on 101226097, 11 December 2026

The first full `prepareBoth` game let a city encourage a complementary
building while retaining its preferred producer. The buyer could receive
the stronger forecast during construction. Keep this as a separate trial
while the other openings run. These changes affect Problems 4, 5, 7, 8
and 14. All four games ended at turn 250.

| Measure | Original Lite + Workshop | One forecast | Paired forecasts | Standalone Lite |
|---|---:|---:|---:|---:|
| Storekeeper turns | 32 | 258 | 381 | 953 |
| Innkeeper turns | 0 | 0 | 91 | 139 |
| Sacristan turns | 0 | 32 | 81 | 140 |
| Total | 32 | 290 | 553 | 1,232 |
| Early Quarters finished within ten turns | 3/56 | 3/55 | 6/58 | 34/37 |
| Early Quarters finished by 250 | 36/56 | 48/55 | 41/58 | 37/37 |
| Total AI Production at 250 | 2,178 | 2,343 | 1,790 | 1,608 |

The paired game averaged 7.88 popup-free seconds per turn against 7.83
for the original integration on shared intervals. Production fell 18%
against that control. The paired game also finished seven fewer early
Quarters than the one-forecast game despite earning more Service turns.
Check how often those costs repeat before adopting the profile.

Paired and standalone each opened 11 Storekeeper links. They first
operated on average on turns 156.6 and 130.5 respectively. Later openings
account for 288 of the 572 missing Storekeeper turns. The other 284 came
after opening. For each owner, Service and pair of district IDs, count each
turn from the first active turn through 250 once. Paired lost 657 of
those opportunities and standalone lost 373. That includes permanent
loss and ownership changes. Of those turns, only 121 and 49 respectively
were interruptions followed by the same link resuming.

**Supplier protection replay (2.2, 13.3).** Stirling's Storekeeper operated
on turns 76–90. On turn 90 the Workshop placed a +4 Commercial Hub on
the last Rice Farm at plot 1548. The Service disappeared on turn 91.
Replay turns 75–100 with `--first-building live-supplier-series` to compare
the same paired policy with and without a fallback deduction. When the
usual rules find no safe clue, allow a competing owned site one adjacency
point behind, or two behind if it still earns at least +2. Require an
operating exchange with its sole Base improved. Preserve the strongest
safe alternatives and use the existing private −6 signal. Only the
read-only observer knows the fixture's location. Check the actual Hub
site, supplier and working Service together.

The two saved replays diverged from the uninterrupted game before the
decision of interest. The Rice stayed a Farm through all 25 observations
in each arm. The tile passed the placement check, but Stirling's queue
could not produce the Hub at any observation. Both saw +1 private
adjacency and neither activated the fallback or earned a Service turn.
Leave this extension out and preserve the existing supplier protection.

#### Three completed seller48 games, 11 December 2026

The new producer forecast nearly tripled Workshop output. It reached
**46.3% of standalone Lite in total and 58.9% outside Storekeeper**.
Keep it as an experimental reference. Both ratios still need to reach
90%. All three games used Workshop v5.222 and the same saved opening
as their respective Workshop controls. Standalone uses the same map
seeds and its own openings.

| Through turn 250 | Original Lite + Workshop | seller48 + Workshop | Standalone Lite |
|---|---:|---:|---:|
| 81226097 | 267 | 592 | 674 |
| 51226097 | 133 | 392 | 846 |
| 101226097 | 32 | 290 | 1,232 |
| Total Service turns | 432 | 1,274 | 2,752 |
| Storekeeper | 432 | 892 | 2,103 |
| Innkeeper | 0 | 212 | 417 |
| Sacristan | 0 | 170 | 232 |
| All remaining Services | 0 | 0 | 0 |
| Service turns after 200 | 117 | 365 | 1,146 |
| Links active at 250 | 2 | 2 | 21 |
| Owned Base at foundation | 161/179 | 160/177 | 95/125 |
| Lost last Base at least once | 50/161 | 59/160 | 43/95 |
| Early starts finished in 10 turns | 5/163 | 23/164 | 93/108 |
| Early starts finished in 25 turns | 48/163 | 54/164 | 106/108 |
| Early starts finished by 250 | 122/163 | 135/164 | 107/108 |
| Bakers with friendly City Center and owned Base at start | 72/116 | 73/116 | 45/69 |
| Supplied operating Bakers next to operating City Center | 50 | 49 | 35 |
| Of those, Mill seen working | 12 | 29 | 29 |
| Of those, Granary seen working | 20 | 16 | 31 |
| Both buildings working together | 8 | 14 | 27 |
| AI cities / population at 250 | 197 / 1,722 | 193 / 1,673 | 147 / 1,779 |
| Production / net Gold / food at 250 | 6,125 / 1,561 / 881 | 5,975 / 2,207 / 1,007 | 5,660 / 2,816 / 660 |
| Mean / maximum popup-free seconds | 9.27 / 39.99 | 9.33 / 45.61 | 6.89 / 35.87 |

Early starts run through turn 200. The building counts require simultaneous
supply at a 25-turn census. Economy sums all AI empires at the endpoint.
Pool timings over 563 shared intervals. The fresh seed averaged 7.92
seconds with the trial, 7.84 with the original integration and 6.63 with
standalone. Its median completion delays were 35, 33.5 and five turns.
The trial ended with 70 cities, 611 population and 2,343 Production on
that seed, compared with 69, 644 and 2,178 for the original integration.

**Priority.** The Workshop chose the cued tile 145 times in 158 matching
Quarter decisions. The same three games had 49 supplied, operating Bakers
beside an operating City Center, but only 16 ever had a working Granary at
the same census. Compare time to the first district bid and first completion
alongside buyer orders. Keep the absolute number of completed sites and
Services as the deciding measures. Delaying foundations alone can improve
the ten-turn ratio without completing anything sooner.

#### How long did the links work?

Across the same three games, Storekeeper earned roughly the same share
of its available turns once it opened. The largest opportunity is to
open more chains. For the later Services, retaining the links matters
as well. The five Workshop Innkeepers actually opened earlier on average
than the eight standalone Innkeepers, yet all five had stopped by 250.

| Profile and Service | Distinct links | Mean first turn | Active / available turns | Active at 250 |
|---|---:|---:|---:|---:|
| One forecast · Storekeeper | 15 | 153.6 | 892 / 1,461 (61%) | 2 |
| Standalone · Storekeeper | 31 | 142.1 | 2,103 / 3,377 (62%) | 15 |
| One forecast · Innkeeper | 5 | 168.0 | 212 / 415 (51%) | 0 |
| Standalone · Innkeeper | 8 | 185.6 | 417 / 523 (80%) | 5 |
| One forecast · Sacristan | 3 | 157.7 | 170 / 280 (61%) | 0 |
| Standalone · Sacristan | 3 | 143.0 | 232 / 324 (72%) | 1 |

The parity report's `service_sites.lifetimes` counts each link from
its first active turn through turn 250 inclusive. Of the 267 missing
non-Storekeeper turns, 152 reflect fewer available turns and 115 reflect
more inactive turns after opening. All 313 inactive turns in the two
Workshop Stage 3 rows followed the last observation of their respective
link. Check lost partners, ownership and damage before valuing a repair.

Those eight Stage 3 links used seven Quarter sites. Plot 983 on
81226097 transferred from player 3 to player 2. Its Innkeeper continued
immediately under the new owner. At the first 25-turn census after the
last link on each site, six Quarters were damaged and plot 1323 on
51226097 was absent. Plot 1122 regained its Quarter and Mill by 225,
but its Bakery was still damaged at 250. Raising a building's valuation
can help only after its host is back in operation.

**Last-building test (4, 5, 7, 14).** In the paired run on 101226097,
through turn 175 Civ submitted nine Granary requests in six cities and
selected Granary three times. Standalone submitted 34 in 24 cities and
selected it 27 times. These are city production decisions across all
original AI players. Treasury purchases follow a separate path. The
paired Granary submissions ranged from 661 to 1,450. In Tombos a 795
submission on 175 preceded selection of a Builder on 177. Its original
request carried 1,732.

Use `--first-building close-trade-series` on the 81226097 turn-150
one-forecast save through 180. Both arms run the paired preparation
policy. Increase the local private valuation by 96 only for a legal
Stage 2 or 3 producer with its customer operating, or a Stage 2 buyer
with its producer operating. Require working Base. Keep preparatory
offers and prerequisites at their original values. A previously attached
buyer can retain +12 after reload, so compare the change in live previews
on the same turn. Check new requests, selections, building operation and
realised Service turns before taking this further.

**Could Lite be asking for a rival district?** A customer request can
overlap the preference for an unfinished Quarter. Across the three
one-forecast games there were 39 positive player-turn reads for ordinary
customer district types. Matching the same player and type to submitted
orders within one turn found Stirling's Holy Site at 143 and Dumbarton's
Commercial Hub at 205. Stirling's Quarters had finished by 102 and
Dumbarton's Bakers started at 154. Neither explains a missing request in
the first ten turns. Retain the customer preference.

#### Who gets the first order after completion?

On the three `seller48` openings, the first production selection after
each of 111 matched Quarter completions occurred **on the completion
turn**. The winner already had a request from an earlier turn in 87
cases. Of the 69 with a working Base, 52 selected an earlier request.
Builders won 21 of those 69 selections. Only three were CSC producers.
All five CSC producers selected immediately in the larger group came
through Default Specialization.

All 35 Builder selections in the larger group matched a city contract.
From the submission turn through selection, none overlapped a positive
read of Lite's player-wide Builder strategy. That strategy did activate in
other windows on each seed. Leave its strength alone for this test.

For example, Aberdeen on 51226097 finished Bakers on turn 118. Civ picked
a Cuirassier on 118 and added Production on 119. Lite next reviewed the
city on 125. A new preference at 125 has to wait for another opening.

| Event with working Base | Events | Next review by following turn | Median wait | Wait of 5+ turns |
|---|---:|---:|---:|---:|
| Quarter founded | 77 | 56 | 1 | 4 |
| Quarter completed | 81 | 15 | 5 | 41 |

The [timing audit](../../tools/native_ai/late_placement/rhai5_foundation_delays.py)
matches the gameplay watcher to a later review of that owner and city.
Allow one full 12-turn review interval before the endpoint and exclude
ownership changes before review. For production orders require a matching
Workshop K243 and K215, type, plot, owner and completion turn. In the
same session, read the first item selection after the matching COMPLETED
row in AI_CityBuild.csv. Match submission by city, owner, item and contract.
The review and order samples differ because the Workshop registry resets
on reload and some completions lack a city contract.

**Next comparison.** Replay 51226097 from 100 through 140 with
`--first-building finish-review-series`. Reuse the paired-start control.
At 100% construction mark the Quarter city and adjacent trading partners
due for their next regular pass. This can help with later orders. To reach
the first selection, separately test preparing a forecast during construction
and look for an open competition or an earlier request for a legal buyer.

#### A faster review after Quarter completion

On 51226097, replay turns 100–140 using the paired opening and then add
only a completion notification. The event marks the city due in the
existing review budget. This trial uses the earlier paired policy with
the smaller buyer amount. Both arms completed the same ten tracked
Quarters at the same times with at least 12 turns of observation left.

| Review after completion | Ordinary | With notification |
|---|---:|---:|
| Next review observed | 9 / 10 | 10 / 10 |
| Median wait in turns among observed | 4 | 1 |
| Reviewed by the next turn | 0 / 10 | 8 / 10 |
| Reviewed by next turn with working Base | 0 / 6 | 5 / 6 |
| Innkeeper turns | 8 | 8 |
| Storekeeper turns | 7 | 2 |

The event solves a real timing issue, but the first order can already
be selected on the completion turn. Neither arm recorded a Granary
request for any city with a live Granary forecast. Keep preparing the
buyer while the Quarter is under construction. Leave this additional
notification out of the next buyer comparison.

#### Where the last 50 turns went

Follow the physical Quarter plot and Service type through any owner or
buyer change. `rhai5_parity_results.py` now reports these groups in
`service_sites.cohorts`. All nine runs resolved every turn from 100
through 250. Every recorded seller mapped to one plot.

| Three games, 201–250 | Original Workshop | seller48 Workshop | Standalone Lite |
|---|---:|---:|---:|
| Active at 200 | 6 | 15 | 22 |
| Turns earned by that opening group | 85 | 270 | 946 |
| Turns missed by that group | 215 | 480 | 154 |
| Older Services returning after a lapse at 200 | 0 | 0 | 33 |
| Turns earned by first openings after 200 | 32 | 95 | 167 |
| Active at 250 | 2 | 2 | 21 |

The 781-turn gap in this period has three parts. Seven fewer Services
at 200 account for 350 turns of potential output. The starting group
missed 326 more turns than standalone. New and returning Services
contributed another 105 fewer turns. At the next census after each of
16 late endings, Astra found multiple damaged components in 12 cases,
two last deposits built over, one lost improvement and one missing site
after ownership changed. Those snapshots show the state following
the lapse. They cannot identify the event that caused every loss.

For Problem 13, test whether repairing the host can reopen a producer
request. On 51226097, Stavanger 1122 repaired its Quarter and Water Mill
by 224. Its Bakery remained damaged with the other prerequisites working
at both 225 and 250. Earlier starts also matter. By turn 100, standalone
already had eight active links against two with the Workshop candidate.

#### Why the repair offer stalled in Stavanger

Replay seed 51226097, turns 200–239, with the same surviving observer
and opening. Both arms earned 50 Storekeeper and 22 Sacristan turns.
Stavanger repaired Bakers by 206. Its Water Mill remained damaged at
all 40 observations, including 33 with legal repair. The local +48
repair forecast was active on 26 turns. Civ's recommended Mill score
rose from 4,377 to 11,618 on 216 and from 1,672 to 6,081 on 222.
Both arms had just one Mill submission, on 202 at 3,823 before the
offer. The Bakery stayed unavailable. Edinburgh repaired its Mill in
both arms by turn 208.

From 216 through 234 Stavanger made nine consecutive Builder selections
through Generic Offense. The queue received Builder Production on turns
217–234. Windows XP2 4de40abf calls the last-resort unit selector at
RVA 3e825a after a contract and the ordinary options have failed to
deliver an order. This path can pick a civilian. The recommendation
screen also showed a very large Meenakshi Temple score. The queue
filters its own candidates, so the screen alone cannot identify the
failed choice. Keep normal Builder job demand separate in the analysis.

| Original AI players, turns 201–250 | Original Workshop | seller48 Workshop | Standalone Lite |
|---|---:|---:|---:|
| City production selections | 1,654 | 1,625 | 1,234 |
| Builder selections, all sources | 307 | 304 | 64 |
| Builders from Generic Offense | 194 | 222 | 0 |
| Of those, third or later in a row in that city | 96 | 96 | 0 |

The [comparison tool](../../tools/native_ai/late_placement/rhai5_parity_results.py)
reports these as `production_windows`. Count city orders once, excluding
both Gold and Faith purchases. Restart sequences at each 50-turn boundary.
On turns 151–200 there were just 0, 16 and 0 fallback Builders respectively.
Keep the existing supply-job weights while investigating the late queue.
The local repair increase stays in the replay tools.

#### Which foundations receive a production request?

In the three seller48 runs, **100 of 153 early Quarters had no visible
production request or selection within ten turns**. Of those, 90 saw
their city select another item and 52 saw it submit a different district.
By 25 turns, 55 of the 61 still missing a request or selection had seen
a competing district request. A better bid has two jobs here. First it
must win the city's choice of district to propose. Then that request
must secure time in the production queue.

| Ordinary foundations | Starts | Requested | Selected | Complete |
|---|---:|---:|---:|---:|
| Original Workshop Quarters, +10 | 158 | 31 | 14 | 5 |
| seller48 Quarters, +10 | 153 | 53 | 30 | 21 |
| seller48 other districts, +10 | 424 | 204 | 117 | 49 |
| Original Workshop Quarters, +25 | 147 | 69 | 50 | 45 |
| seller48 Quarters, +25 | 145 | 84 | 63 | 51 |
| seller48 other districts, +25 | 395 | 302 | 241 | 168 |

The [foundation audit](../../tools/native_ai/late_placement/rhai5_foundation_delays.py)
uses ordinary K243 starts by turn 200 with uninterrupted windows. Exclude
Workshop releases during each window. Read the original player's city
and district type from placement through the cutoff, stopping before
the K215 finish to exclude subsequent repairs. A submission here is an
AI_CityBuild contract. The log omits rejected internal candidates.

**District category replay.** The first idle control on 81226097 reached
125 but failed validation. On 101 the Lua callback reported a missing
argument to `tonumber`. Both optional danger and war-tier property reads
now bind to a local first. The replay test exercises a native getter that
returns zero values for an absent key. Exclude the failed attempt.

In v5.222, RH_DistrictPlanner.sql pairs
nine named district preferences with +50 PSEUDOYIELD_DISTRICT. Lite
already requests the Quarter type. The `district-window-series` trial
adds the category preference once for up to six turns when a Workshop
foundation has an operating early customer district, working Base and
no progress. Defer to RH_DPL_NUDGE, all nine RH_DPL_FAV switches,
serious danger and the Workshop war economy. The control reports the
same opportunities with the strategy inactive. Check original-site
progress and all new foundations and orders, since this priority can
benefit unrelated districts in other cities. Test on 81226097, 100–125.

With the missing-property fix, each arm completed six of the same 15
unfinished Quarters. The treatment renewed Quarter type interest 25
times, yet never opened the additional category preference. Both games
logged nine Bakers and four Tailors requests, six Bakers and one Tailors
selection, 62 Storekeeper turns and five Innkeeper turns. Leave the
category rule out. It contributed no extra demand in this window.

#### How much can a signal change an existing foundation bid?

Replay 81226097 from the seller48 turn-100 save through 125. In Valencia,
the Harbor won the first district request on 104 at 15,440 in all arms.
The later Bakers requests changed as follows.

| Signal in Valencia | Bakers on 114 | Bakers on 120 | First Production |
|---|---:|---:|---:|
| Standard seller48 | 14,597 | 15,555 | 124 |
| +6 private adjacency per district | 14,783 | 15,741 | 124 |
| +48 private forecast on future Wind Mill | 14,851 | 15,811 | 124 |

The adjacency preview went from 3 to 15 with two neighbors. Each change
reached the submitted bid. All arms completed six of the same 15 opening
foundations and earned 62 Storekeeper and five Innkeeper turns. The
Harbor and Bakers figures come from different turns.

The follow-up `--first-building priority-series` used the same legal-buyer
rule in each arm and new modifier IDs to avoid saved amounts. Two neighbors
were visible when Valencia published its cue. Their combined amount is
the target. Individual turn previews can change between reviews.

| Target private amount | Bakers on 114 | Next submitted bid | First Production | Finished from the 15 opening sites |
|---|---:|---|---:|---:|
| 6 per adjacent district | 14,783 | 15,741 on 120 | 124 | 6 |
| 96 total | 16,084 | 17,043 on 120 | 124 | 6 |
| 240 total | 18,316 | 19,274 on 121 | 124 | 6 |

Through the common turn 124, the two higher amounts each produced 63
Service turns. The highest amount traded one completion in Salamanca for
one in Texcoco, and Faras finished a turn sooner. Some completions crossed
the whole remaining cost between samples, so count the completed flag on
the original district even if progress never rose in the snapshots.
Keep the stronger adjacency out of the next full-game profile. In Valencia
the larger bid arrived after the Harbor decision and the production date
held through a 24% increase over the six-per-neighbor bid on 114.

#### Starting both buildings in a supplied pair

The Workshop can put a Quarter and a customer district in place before
either building is ready. In the seller48 games, plot 1401 on 51226097
had a working Base and an adjacent City Center at all five observations
from 100 through 200, with neither Mill nor Granary. On 101226097, plot
734 had the same problem from 125 through 200. A different problem
arises when a Granary is missing but a Bakery could already sell to a
Market. One local signal can leave the Bakery waiting.

The `paired-start-series` replay uses the 51226097 turn-100 opening of
`laterIdle` through 140. The new arm reuses the two local building
slots. Give direct trades first choice. When both buildings are missing,
check the actual Stage 2 transaction, working supply and both cities'
legal queues before offering a producer and buyer in the free slots.
Each city writes only its own forecasts. Keep the +48 producer and +12
buyer amounts and all district scores fixed. Compare the live forecasts,
requests, production, purchases, working buildings and active Services.
The corresponding full-game trial is `paired48`.

**Matched result.** On turns 101–139 the original arm earned eight
Innkeeper turns. The paired arm retained those eight and added five
Storekeeper turns in Stirling and two in Aberdeen. Sixteen of the 70
tracked city/building pairs operated at least once, up from 12. The
second slot carried five distinct offers. In Texcoco the Wind Mill went
from no submissions to three and operated for 19 samples. Its Granary
received 39 local forecasts across both slots and no submission.
The two Scottish Services opened elsewhere in the simulation. In the
next three games `prepareBoth` also raises the local buyer amount to 48
and opens that offer during construction when the site is supplied.

#### When a Workshop foundation disappears

In both turn 75–110 Builder replays on 101226097, Lite proposed Bakers
at Tlacopan 2777 and the Workshop placed it on turn 79. It had one idle
Base at 2703 and a projected +3 with the Mill. On 94 the treatment
requested a Builder because the nearest charged Builder was eight tiles
away. Civ read the preference on 94–105. On that same turn 94 the
Workshop removed the zero-progress Quarter in both runs. It then used a
slot for a Harbor on another tile. This case gives no reason to increase
the empire-wide Builder preference. Leave early recruitment out of
`prepareBoth`.

The v5.222 planner's `RH_m028.lua` checks `Started` at 4922 and
`FreeWorth` at 5249. `FreeRecv` at 5299 can remove an old, unstarted
foundation after comparing the value of another district there with
the opportunity cost of moving the current one. It logs K232 after
the footprint is clear. K233 records a rejected change.

| Through 250 across three games | Original Workshop | seller48 Workshop |
|---|---:|---:|
| Workshop Quarter placements (K243) | 181 | 177 |
| Quarter releases matched to the original placement | 17 | 20 |
| Other district releases / placements | 7/874 | 9/850 |
| Median age of released Quarters | 24 | 15 |
| Working Base at original placement among released Quarters | 4 | 10 |
| Base and projected +3 or better at original placement | 6 | 9 |
| Industrial Zone was the next Workshop placement on that tile | 12 | 3 |

Every matched Quarter release named an Industrial Zone as the reason.
Of the other 17 seller48 cases, eight had a different next Workshop
placement and nine had no later one logged on that tile for that city.
The same city can lose several attempts. Count each placement once by
player, city, type, coordinates and turn. The K243 totals cover Workshop
events only and can differ from the full physical census.
`rhai5_parity_results.py` records the details in `workshop_removals`.
Recheck the rate with the new building profile before deciding whether
to retain a cue through the Workshop's reconsideration window.

#### District cost and time to production

RHAI5's Workshop v5.222 places a district with zero progress in
`RH_DPL.Put` (RH_m028.lua 4620–4658). Civ stores the Production price
during creation. The Workshop explicitly rewards a current 40% discount
in `Discounts` and `TileScore` (4538–4577 and 4811–4816). The ordinary
weight is ten placement points, or five for the entertainment pair.
Only the under-average-plus-tech cost model enters that calculation
(704–705). Both CSC Quarters use previous copies. The price lock benefits
them too. I found no explicit calculation comparing today's Production
price with a later one in the placement loop. It also considers waiting,
other district unlocks, tile quality and purchases.

Two examples on 51226097 show earlier, cheaper foundations finishing later.
Each pair is for the same AI player. None of these four placements carried
the Workshop's 40% discount tag.

| City | District | Founded | First Production | Complete | Required Production |
|---|---|---:|---:|---:|---:|
| Teayo | Bakers | 53 | 136 | 139 | 45 |
| Ixtapaluca | Bakers | 61 | 94 | 102 | 50 |
| Cempoala | Industrial Zone | 78 | 151 | 155 | 109 |
| Atzcapotzalco | Industrial Zone | 90 | 109 | 115 | 124 |

Run `rhai5_foundation_delays.py` on the three `lite-seller48-t250` folders.
Use only starts by 200 for which the next 50 turns stay in the same game
session. The Workshop keeps its plan registry in Lua. Exclude windows
crossing the two reloads. Match K243 to K215 by owner, type, plot and
founding turn. A removed or relocated foundation can lose its original
receipt. The ordinary comparison uses the same population-slot selection
loop as Quarters. The wider group also includes other planner passes
such as Aqueducts and Dams.

| District | Starts | Within 10 | Within 25 | Within 50 | Median turns to first Production | Median building span |
|---|---:|---:|---:|---:|---:|---:|
| All Quarters | 131 | 17 | 42 | 82 | 21 | 2 |
| Bakers | 89 | 9 | 25 | 53 | 25 | 2 |
| Tailors | 42 | 8 | 17 | 29 | 14 | 2 |
| Other ordinary choices | 357 | 44 | 150 | 244 | 15 | 6 |
| All other districts | 566 | 77 | 264 | 408 | 15 | 5 |
| Commercial Hub | 53 | 8 | 27 | 49 | 19 | 5 |
| Campus | 55 | 10 | 31 | 44 | 13 | 4 |
| Holy Site | 56 | 1 | 18 | 35 | 13.5 | 8.5 |
| Harbor | 60 | 3 | 18 | 36 | 16.5 | 10 |
| Industrial Zone | 76 | 5 | 26 | 43 | 19 | 6 |
| Aqueduct | 95 | 19 | 66 | 86 | 10 | 5 |

The timing medians use finishes within 50 with an unambiguous city owner
and matching queue completion. That leaves 62 Quarters and 273 other
districts. The building span includes the first and last Production
turn and any intervening pauses. The original Workshop integration
finished 4/145 Quarters and 85/666 other districts within ten turns in
its own uninterrupted windows. Early placement is common throughout the
Workshop AI. Bakers show the largest wait of the two CSC types. Reward
bringing a viable chain into production earlier while preserving cheap
foundations wherever possible.

#### How much of the backlog is extra expansion?

Keep Workshop's early placement and cost lock. Measure Quarter density
and backlog separately. The same three games give the following stock
of Quarters still on the map for the original AI players. Each includes
unfinished districts. Counts of ever-founded sites above include losses.

| Policy and turn | Cities | Quarters | Per city | Incomplete | Incomplete with working Base |
|---|---:|---:|---:|---:|---:|
| Workshop seller48, 100 | 124 | 83 | 0.67 | 49 | 28 |
| Standalone Lite, 100 | 72 | 54 | 0.75 | 4 | 0 |
| Workshop seller48, 150 | 162 | 121 | 0.75 | 29 | 18 |
| Standalone Lite, 150 | 100 | 78 | 0.78 | 3 | 0 |
| Workshop seller48, 250 | 193 | 149 | 0.77 | 11 | 5 |
| Standalone Lite, 250 | 147 | 121 | 0.82 | 2 | 1 |

At 100, the Workshop already has 28 unfinished Quarters with a working
supplier. Another 12 have Base available to improve and nine have no
owned Base recorded. Prioritise the 28 for construction and the 12 for
parallel Builder work. Recheck supply and customer access before asking
the city to invest. Global encouragement could lead to more idle sites.
Use `full-census-{turn}.json` CITY rows and `quarter_rows` with the
original AI seat filter. Each Quarter counts once even with several
working deposits.

#### Production, buyers and Base supply after placement

**The early opportunity is the missing pair.** Among supplied, operating
Bakers beside an operating City Center, 11 of 13 in the Workshop profile
had neither Mill nor Granary operating on turn 100. Standalone also had
13 sites meeting those conditions. Only one lacked both buildings.
On turn 150 the split was 15/27 versus 3/18. By 200, ten of 30 Workshop
sites still lacked both and another ten had just the Mill. Standalone
had one in each category out of 21. These counts come from the physical
Quarter, material, producer and customer rows in each turn's census.

The previous +12 versus +48 buyer test in Faras covered turns 140–150.
Native selections during those eleven turns were Potala Palace, a Trader
and a Neighborhood in both replays. Only the Trader came from ordinary
fallback. In the later Stirling and Dundee preference comparison the
Workshop treasury itself bought the Granaries on turns 138 and 142 in
the local-only arm. Both were working on the following observation.
Separate those purchases from submitted building requests.

The `early-buyer-series` replay on 101226097 reused the turn-75
`prepareBuyer` arm through 110. After the original observer was eliminated
on turn 104, the controller replayed **both** variants with a surviving
return seat. Nine cities had matched legal Granary previews of +12 and
+48 on the same turns. The two cities below added real Production before
their Bakers' Quarters finished.

| Outcome | +12 | +48 |
|---|---:|---:|
| Granary submissions in observed cities, including renewals | 3 | 9 |
| Faras Granary on 79 | 265 | 748 |
| Faras added Production | None | 87 |
| Meroë added Production | None | 83 and 84 |
| Observed Granaries functioning at least once in this group | 0 | 3 |
| Opening Quarters finished by 110 | 6/12 | 4/12 |
| Working Service turns | 0 | 0 |

The Workshop treasury separately bought Córdoba's Granary on 105 for
130 Gold. Meroë completed Bakers on 99 with the larger adjustment.
Faras still had an unfinished Quarter at the endpoint. The choice to
prepare a buyer needs a longer comparison because it competes for the
same production as a Quarter. In the separate +12 comparison, making an
unfinished Quarter eligible when its adjacent buyer was legal left six
of 12 completed. Keep the usual district score.

The `prepareBoth` full-game candidate combines the two city slots with
the early buyer amount. A working Base, legal existing foundation and
healthy adjacent customer district qualify the buyer. Once both buildings
are possible the two forecasts can coexist, with live exchanges taking
priority. The seller and buyer each get 48 private units. The approved
Workshop inputs, opening saves and 250-turn endpoint stay fixed.

**Stage 3 buyer replay.** On 51226097, Tailors at 1323 and 1542 both
had working Cotton and an operating adjacent Holy Site on turn 100.
Neither had a working Temple or Textile Workshop. Both arms of
`later-buyer-series` registered the same Stage 3 buyers and their
immediate prerequisites from adjacent transactions. Only the treatment
could attach a +48 signal in a spare local building slot.

In Tenochtitlan the Temple submission moved from 1,439 on turn 137 to
6,202 on 130. Production on 135 left the Temple working for the last
five samples. The next forecast reached the Textile Workshop in three
positive samples, with no submission by 140. Atzcapotzalco had 21 legal
Shrine samples in each arm and no local Shrine forecast. Stavanger built
the Market on 124–125 in both games. Both earned nine Innkeeper turns
and no other Service turns. The Temple is an example of a successful
building choice with the next production step still open.

**Native cross-check.** On Windows XP2 4de40abf the ordinary nomination
pass at RVA 3e0e40 matches all 817 compared bytes over 228 instructions
in Ghidra reference 324c51e9 at 3e1580, masking direct call and RIP-relative
address operands. The call at 3e0ec5 targets GetBestBuilding at 3e3fd0.
With a free plan slot, the returned building competes with a unit before
the city requests a one-use behavior tree. The tree's name alone can
mislead. In Dundee the turn-146 `Build City Building` order was for a
unit. Check the submitted item and its contract ID.

At turn 150 across all three seeds the Workshop candidate had 61 working
Quarters with working Base, versus 40 for standalone Lite. The next
columns narrow that group to sites with an operating Stage 2 producer
and then an adjacent operating Stage 2 buyer. Reported buildings can
still be waiting on a Service unlock. These are simultaneous snapshots.

| Policy and turn | Complete | Undamaged | With working Base | With Stage 2 producer | With both buildings |
|---|---:|---:|---:|---:|---:|
| Workshop seller48, 100 | 34 | 33 | 22 | 3 | 2 |
| Standalone Lite, 100 | 50 | 50 | 31 | 10 | 7 |
| Workshop seller48, 150 | 92 | 92 | 61 | 20 | 5 |
| Standalone Lite, 150 | 75 | 73 | 40 | 27 | 10 |
| Workshop seller48, 200 | 128 | 111 | 64 | 38 | 9 |
| Standalone Lite, 200 | 100 | 97 | 46 | 37 | 17 |
| Workshop seller48, 250 | 138 | 79 | 29 | 15 | 2 |
| Standalone Lite, 250 | 119 | 115 | 41 | 38 | 15 |

Across the 135 early Workshop foundations that completed, 80 had working
Base on completion. Of the 68 that began with an unimproved or damaged
Base and no working copy, 30 had working supply by completion, 25 still
had idle deposits and 13 had lost all owned Base. Standalone brought
30/107 online with working supply, including 6/62 starting with only
idle deposits. It finished so much sooner that more improvement work
fell after completion. Compare calendar turns and time to working supply
alongside foundation age. Use the exact player, city, plot and district
ID to match the two `CSC_QUARTER_WATCH_SITE` events.

The T125–165 buyer preference test on 81226097 added a major-leader
Buildings preference only where a Stage 2 buyer had no such instruction.
It kept the local +12 forecast. Granary purchase orders increased from
two to three. The same local amount was visible on six shared turns
in Stirling and one in Dundee. Neither city submitted a Granary contract
in either arm. Service turns fell from 287 to 266 (Storekeeper 204 to
193, Innkeeper 83 to 70, Sacristan zero to three). Leave the broad
preference out of the next candidate.

Use the T75 save on 101226097 through 110 for the next two screens.
The first attempt lost its original return seat on the last interval
to 105. The last complete competition sample was 104. Preserve that
attempt separately. Rerun each comparison with `--surviving-observer`,
which selects a living seat for the final handoff. Each arm remains
autonomous up to the handoff. The comparison rejects mixed return
policies.
Faras 2077 has two improved Base deposits and an adjacent City Center
without a Granary. Compare the existing-buyer gate against a legal
missing buyer at the same +6 per adjacent district. Then allow the
buyer's own city to spend a spare +12 forecast on preparing its building.
The independent Builder replay opens the existing Units preference
early for an actionable job with no charged Builder within six hexes.
Watch Oslo 1643 and Sarpsborg 978. Oslo's supplier was already working
when founded, then stopped. Sarpsborg began with idle Rice. Record
damage, compatible improvements, charged workers nearby and actual
orders separately. Neither trial changes Workshop's placement routine.

#### Can Workshop hand a choice to Civ before placing it?

In v5.222, `RH_DPL.City` combines type preference and site value in one
comparison. The local winner can lead to buying or transferring land.
`RH_DPL.Put` calls `CreateIncompleteDistrict` with zero progress. On failure
the planner can try another site. A successful placement updates its
internal maps and takes a population slot. Its normal acquisition and
relocation logic assumes these changes are real. Setting
`RH_DPLAN_ENABLED=0` also skips the planning loop and its related event
handlers. See the [earlier Full isolation](#isolation-and-two-city-cue-replays).

The smallest cooperative interface would surface a winner before any
purchase or transfer. An opt-in deferral could hold one planning slot
and avoid another proposal for that type during the same pass. Resume
normal planning when the cue lapses, conditions change or the time limit
expires. No district should count as placed during the wait.

The handoff trial was cancelled before launch to preserve early placement.
The controller-only `rhai5_handoff_replay.py` uses the unchanged 100–125
replay as its reference. It takes only repeated, on-target winners that
would consume the final slot. The experiment waits up to ten turns in
those cities while the target is still owned, empty, cued and competing
for exactly one free slot. Other Workshop passes continue. The fixture
runs inside the Workshop console for one game. It has no release role.
Check competing orders, location, first progress and calendar turn of
completion, including starts that never happen.

#### From foundation to production, 11 December 2026

On 81226097 and 51226097, the largest remaining Service gap is Storekeeper.
The revised Workshop profile produces more promising openings in total,
even though a smaller fraction of Bakers start beside a friendly City Center.

| Both seeds through 250 | seller48 + Workshop | Standalone Lite |
|---|---:|---:|
| Bakers foundations | 75 | 47 |
| Next to a friendly City Center at foundation | 48 | 38 |
| Also had owned Base at foundation | 41 | 29 |
| Bakers and friendly City Center seen together at a census | 58 | 39 |
| Both districts operating | 43 | 38 |
| Both operating with working Base | 26 | 25 |
| Supplied with working Mill | 14 | 20 |
| Supplied with working Granary | 10 | 21 |
| Supplied with both buildings at once | 8 | 18 |
| Storekeeper turns | 634 | 1,150 |
| All other Service turns | 350 | 370 |
| All Quarter types finished within 10 turns, founded by 200 | 20/109 | 59/71 |
| First loss of last Base among starts with owned Base | 40/102 | 27/62 |
| Of those losses, Service active on the previous turn | 1 | 2 |

The first three rows use each founding turn's six neighbors. Census rows
count each owner, city and Quarter plot once per condition across ten
25-turn observations. They include links formed later. Mill and Granary
are parallel checks. The per-turn Service reader catches short openings
between snapshots. A last-deposit loss matters even before a chain opens.
These counts include changes of ownership and harvests.

Workshop v5.222's `RH_m028.lua` enumerates registered yields at lines
720–723. `RH_DPL.Adj` at 2418–2424 includes the CSC placement yield in
its ordinary adjacency sum. When the direct planner chose a Quarter type
with a positive live proposal, K243 matched the proposed plot for 54/59
Bakers and 36/39 Tailors. These 98 placements exclude times another type
won or no positive proposal was active. Reproduce with
`rhai5_parity_results.py` fields `center_at_foundation`,
`same_type_choices_by_quarter`, `customer_history_by_host` and `base_retention`.

**Next experiment for Problem 1.** In the original 81226097 run,
Valencia had an unfinished Bakers at 2881, working Wheat and a Granary
at 100. Civ submitted Harbor on 104 and selected it on 105. Bakers was
submitted on 114, selected on 115 and finished on 119. Replay 100–125
from the archived pre-recovery save with the same one-slot control.
`--first-building foundation-series` tests a private adjacency cue on
the placed district. `--first-building future-series` instead previews
the future producer in a spare building slot. Check the first district
submission, selected order, production and same-plot completion.
Faras already had a request before the save. Keep it separate from
Valencia's fresh competition.

#### Second seller forecast screen, 51226097

The unchanged `seller48` profile earned 392 Service turns, against 133 with
the existing integration and 846 with standalone Lite. Sacristan operated
on two links. Non-Storekeeper output reached 200 turns versus standalone's
198. The remaining gap on this seed is concentrated in Storekeeper.

| Through 250 | Existing Lite + RHAI5 | seller48 + RHAI5 | Standalone Lite |
|---|---:|---:|---:|
| Storekeeper | 133 | 192 | 648 |
| Innkeeper | 0 | 62 | 106 |
| Sacristan | 0 | 138 | 92 |
| Other Services | 0 | 0 | 0 |
| Active links at 250 | 0 | 0 | 7 |
| Starts beside owned Base / starts | 51/55 | 45/51 | 32/43 |
| Completed within ten turns / starts by 200 | 1/52 | 12/51 | 29/36 |
| Finished by 250 / starts by 200 | 47/52 | 42/51 | 35/36 |
| Median completion delay | 38 | 28.5 | 4 |
| First losses of Base supply | 17 | 20 | 15 |
| Cities / population at 250 | 70 / 602 | 55 / 460 | 50 / 607 |
| Production / net Gold / food at 250 | 2417 / 681 / 208 | 1592 / 803 / 297 | 1846 / 892 / 157 |
| Popup-free seconds, mean / max (191 intervals) | 9.45 / 39.99 | 9.66 / 45.61 | 7.07 / 19.78 |

At 125 the candidate had 48 cities and 940 Production against 51 and
903 for the control. At 175 it had 55 cities and 1,814 Production versus
62 and 2,426. By 250 player 1 had fallen to two cities and five population
in the candidate. Players 1 and 3 together account for 622 of the 825
Production gap at 250. Through 175, city selection logs included 22 CSC
building orders against ten, and 54 Industrial Zone, Workshop, Factory or
Coal Power Plant orders against 70. Track spending outside linked sites
alongside territorial losses in the next comparison.

The six previously productive sites illustrate different failures.

| Quarter plot | Last active | Subsequent evidence |
|---|---:|---|
| 2268 | 159 | Base gone by 200. The change logged at 183 was after the first interruption. |
| 1122 | 197 | Quarter and Mill repaired by 225. Bakery still damaged at 250 despite two working Bases and a Market. |
| 896 | 205 | Tailors and the Holy Site both damaged at 225 and 250. |
| 1098 | 218 | Bakers and City Center damaged at 225. The supplier changed ownership on 239. |
| 1323 | 234 | The Quarter is absent from the final census. |
| 2706 | 244 | A Neighborhood replaced its working Base on 245. Mill and Granary still worked at 250. |

Ten supplied Bakers were adjacent to an operating City Center at a census.
Only four had working Granaries and three had both buildings. Standalone
had 13, nine and seven respectively. Next, replay the saved 81226097
Stirling and Aberdeen opportunities from 125 to 165 with
`--first-building buyer-sign-series`. Keep local buyer amounts at +12.
Test a direct Buildings preference only for Stage 2 customers that lack
an explicit major-leader preference. Check city orders across the empire
for spillover before considering this for the compatibility profile.

#### First seller forecast screen, 11 December 2026

On seed 81226097, raising the private local producer forecast from +12 to
+48 took the revised profile from 195 to **592 Service turns**. The first
Storekeeper arrived on turn 72 and the first Innkeeper on 130. The revised
profile reached 87.8% of standalone total and 87.2% outside Storekeeper.
The [Faras comparison](#a-local-bakery-forecast-led-to-a-purchase) isolated
one purchase. The full games followed different economic and military paths.

| To turn 250 | Existing Lite + RHAI5 | seller48 + RHAI5 | Standalone Lite |
|---|---:|---:|---:|
| Storekeeper turns (distinct chains) | 267 (4) | 442 (6) | 502 (12) |
| Innkeeper turns (distinct chains) | 0 | 150 (4) | 172 (3) |
| Other Services | 0 | 0 | 0 |
| Active chains on turn 250 | 0 | 0 | 7 |
| Starts beside owned Base / starts | 46/57 | 57/65 | 30/40 |
| First losses of that Base supply | 19 | 20 | 12 |
| Starts by turn 200 completed by 250 | 39/55 | 45/58 | 35/35 |
| Completed within 10 turns of starting | 1/55 | 8/58 | 30/35 |
| Median delay among completions | 33 | 29 | 4 |
| Cities / population at 250 | 58 / 476 | 68 / 602 | 52 / 655 |
| Production / net Gold / food at 250, rounded | 1530 / 289 / 316 | 2040 / 774 / 411 | 2206 / 1089 / 363 |
| Popup-free seconds, mean / max | 10.58 / 39.53 | 10.45 / 44.55 | 6.98 / 35.87 |

The candidate ended with four surviving AIs, the other two games with
five. All three resolved their Service readings. The time comparison uses
182 shared intervals. A stalled handoff at 190 required a reload at 185.
Reproduce with `rhai5_parity_results.py`, using `lite-seller48-t250` as the
treatment between the Workshop control and the standalone opening.

**Late damage explains the collapse in active chains.** The candidate had
one damaged Quarter at 175, six at 200, 29 at 225 and 31 at 250. The
Workshop control ended with 23 damaged Quarters and standalone with zero.
The candidate led standalone 504 to 381 through turn 200, then earned
88 to standalone's 293 in the final 50. The existing integration earned
238 and 29 in those windows.

The parity report's `service_sites` joins the owner and district ID of
each observed Service to `CSC_QUARTER_WATCH_SITE`, then checks the plot
in the endpoint census even if it changed hands. Plot 983 hosted an
Innkeeper under player 3 and then player 2. Eight owner/district keys
resolve to seven distinct productive sites. All seven were damaged at
250, compared with zero of thirteen standalone. The endpoint report
keeps missing Quarters and ambiguous identities separate from damage.

At 200 the candidate had four supplied Bakers with working Mill and
Granary and three with Bakery and Market. By 225 both counts were zero.
The last active Service was observed on 220. A priority for missing
buildings alone skips a damaged building that still exists.

#### Three-seed benchmark to beat

Small Continents, Online, Prince, turn 250. Each mod configuration has its
own opening. The original Lite policy bytes match across the six controls.
Count simultaneous active links separately. All six runs resolved the
Service observations. The end column counts active links on turn 250.

| Seed | AI | Storekeeper | Innkeeper | Sacristan | Other | Total | End | Mean / max seconds |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 51226097 | Lite | 648 | 106 | 92 | 0 | 846 | 7 | 7.22 / 19.78 |
| 51226097 | Lite + Workshop | 133 | 0 | 0 | 0 | 133 | 0 | 9.57 / 39.99 |
| 81226097 | Lite | 502 | 172 | 0 | 0 | 674 | 7 | 6.97 / 35.87 |
| 81226097 | Lite + Workshop | 267 | 0 | 0 | 0 | 267 | 0 | 10.57 / 39.53 |
| 101226097 | Lite | 953 | 139 | 140 | 0 | 1,232 | 7 | 6.63 / 17.54 |
| 101226097 | Lite + Workshop | 32 | 0 | 0 | 0 | 32 | 2 | 7.82 / 35.75 |

The paired timings use 196, 183 and 192 common popup-free turns
respectively. Recompute the common window when adding a third arm.
The original Workshop combination achieved 432/2,752 (15.7%) and
0/649 outside Storekeeper. The 90% thresholds are **2,477 total
and 585 outside Storekeeper** at this coverage.

| Across three games | Standalone Lite | Lite + Workshop |
|---|---:|---:|
| Foundations beside owned Base | 95/125 | 161/179 |
| Lost the last Base at least once | 43/95 | 50/161 |
| Finished within ten turns, founded by turn 200 | 93/108 | 5/163 |
| Supplied Bakers with Market and live Bakery together | 8/10 | 0/11 |
| Supplied Tailors with religious buyer and live Tailor together | 3/3 | 0/5 |

The last two denominators require a working buyer at a census. The
next test targets production in cities with that demand.
Standalone Lite reached 34 quick completions from 37 early foundations
on the fresh seed. Its five AI players finished with 45 cities, 517
population, 1,608 Production and 835 net Gold per turn. The Workshop
arm had a substantially larger empire with one fewer surviving AI.

#### Workshop control on 81226097

The first v5.222 game established fewer Services despite placing more
Quarters. Its four Storekeepers first appeared from turn 115 onwards.
Standalone Lite had its first Storekeeper on turn 74. Compare the 249
shared Service observations and the 183 turns free of popups in both
games. The opening saves differ by mod set. Both controls used identical
Lite Lua and SQL.

| Small Continents, Online, through turn 250 | Standalone Lite | Lite + v5.222 |
|---|---:|---:|
| Quarter foundations | 40 | 57 |
| With owned Base at placement | 30 | 46 |
| Subsequently lost their last Base at least once | 12/30 | 19/46 |
| Finished within ten turns, founded by turn 200 | 30/35 | 1/55 |
| Finished by turn 250, same cohort | 35/35 | 39/55 |
| Median turns among those completions | 4 | 33 |
| Storekeeper turns | 502 | 267 |
| Innkeeper turns | 172 | 0 |
| Other Service turns | 0 | 0 |
| Active links at turn 250 | 7 | 0 |
| Mean / maximum seconds per matched turn | 6.97 / 35.87 | 10.57 / 39.53 |

The next bottleneck is production. At turn 200, 13 of 35 operational
Quarters had a working first producer with RHAI5. Standalone Lite had
30 of 32. Late damage then compounded that gap. At turn 250 the Workshop
arm had 23 pillaged Quarters among 38 still present and four unfinished.
It earned 194 Service turns in turns 151–200 and 29 in turns 201–250.

Use the turn-100 checkpoint for the next two tests. It has six supplied
layouts missing both buildings and eight unfinished Quarters with working
Base and an operating customer district. Follow the existing Bakers
foundation at plot 1311 in Meroë. Compare the original policy against
renewed interest in the unfinished district. In separate replays, give
an eligible empty pair an initial producer cue, then add a leader-level
Buildings preference. Check actual production and purchases in each arm.

Reproduce from `csc-lite-workshop-5222/81226097/control-lite-rhai5-t250`
and `csc-lite-rhai5-qualification/standalone-lite/81226097/standalone-lite-t250`
using `benchmark_results`, `customer_history` and `rhai5_replay_positions.py`.
The version check superseded a v5.32 trial interrupted at turn 169.

#### Two completed Workshop controls

On 51226097, v5.222 delivered 133 Storekeeper turns and no other Service.
Standalone delivered 648 Storekeeper, 106 Innkeeper and 92 Sacristan
turns. Both finished on turn 250. The pooled controls therefore stand
at 400/1,520 total Service turns and 0/370 outside Storekeeper.

| 51226097, Small Online | Standalone Lite | Lite + v5.222 |
|---|---:|---:|
| Founded beside owned Base | 32/43 | 51/55 |
| Subsequently lost their last Base | 15/32 | 17/51 |
| Finished within ten turns, founded by turn 200 | 29/36 | 1/52 |
| Finished by turn 250, same cohort | 35/36 | 47/52 |
| Median turns among completions | 4 | 38 |
| Working first producer among operating Quarters at turn 200 | 25/35 | 7/41 |
| AI cities / population at turn 250 | 50 / 607 | 70 / 602 |
| AI Production / net Gold at turn 250 | 1,846 / 892 | 2,417 / 681 |
| Mean / maximum seconds across 196 matched popup-free turns | 7.22 / 19.78 | 9.57 / 39.99 |

The Workshop players collectively had more Production on this map.
Skedsmo illustrates where the chain stopped. At turns 150, 175 and 200
its Tailors at plot 896 had working Cotton, an operating Holy Site buyer
and a Market. The Textile Workshop was still absent. No Textile Workshop
submission appeared in its CityBuild records for turns 75–225.

Across the two games, count original AI players' CityBuild rows from
turns 50 through 200, inclusive. Repeated submissions count separately.
The Workshop runs recorded 2,795 building submissions against 1,850
standalone. Only **36 versus 203** concerned CSC buildings. Selections
of CSC buildings across all order sources fell to **35 versus 113**.
Normal building requests for Granaries fell to 14 from 66.

RHAI5 v5.222 registers Walls, Market and Lighthouse directly in
`MajorFavorBuildings` on `TRAIT_LEADER_MAJOR_CIV` in
`core/Main/RH_LAI_Main4.sql`. The original Lite control registers
conditional Buildings strategies. Test the equivalent direct sign for
CSC's first producers with the Lua policy fixed, checking unmarked
cities as well as marked ones. Then keep the direct list fixed while
adding the empty-pair cue.

#### Where the non-Storekeeper chains stop

Across 51226097 and 81226097, follow each Quarter by player, city and
plot at 25-turn intervals through turn 250. Count it once per host type
if the conditions occurred together in any census. A supplied pair means
both districts operational and at least one working Base. The last two
columns also require the buyer to be operational in that same census.

| Profile and customer | Adjacent | Supplied pair | With buyer | Buyer + first producer | Buyer + matching producer |
|---|---:|---:|---:|---:|---:|
| Workshop Bakers / Commercial Hub | 22 | 9 | 8 | 2 | 0 |
| Standalone Bakers / Commercial Hub | 13 | 6 | 6 | 6 | 5 |
| Workshop Tailors / Holy Site | 8 | 4 | 4 | 1 | 0 |
| Standalone Tailors / Holy Site | 4 | 2 | 1 | 1 | 1 |
| Workshop Tailors / Harbor | 5 | 1 | 1 | 0 | 0 |
| Standalone Tailors / Harbor | 2 | 1 | 0 | 0 | 0 |

The Workshop games already had eight supplied Bakers beside an operating
Market or replacement. Only two also had a working Mill and neither had
a working Bakery alongside the buyer. Similarly, four supplied Tailors
reached a religious buyer, only one with a Textile Workshop and none
with a working Tailor. This makes producer selection the first test
for Innkeeper and Sacristan. Dockmaster also needs its two districts
to finish. Use `rhai5_parity_results.customer_history` to reproduce these
physical states and the separate per-turn Service records for duration.

#### Fresh Workshop control

Seed 101226097 completed turn 250 after the observer was defeated on
turn 113. The controller resumed at turn 110 with the original archived
Lua and SQL, keeping all 109 earlier Service observations. The surviving
seat was designated for the final handoff. The full game has 249 Service
samples, no unresolved samples and 198 popup-free turns averaging 7.88 s
with a maximum of 35.75 s. The table above uses the 192 turns shared
with the standalone control.

* 64 of 67 foundations had owned Base. Fourteen of those 64 lost their
  last Base at least once.
* Of 56 founded by turn 200, three finished within ten turns and 36 by
  turn 250. The median among completed Quarters was 33.5 turns.
* At turn 200, one of 34 operational Quarters had a working first
  producer. At turn 250, six of 34 did. No working Stage 3 producer
  appeared in either census.
* Two Storekeepers produced 32 Service turns, starting on turn 228.
  Both were active at the endpoint. Four surviving original AI players
  held 69 cities and 644 population, with 2,178 Production and 591 net
  Gold per turn between them.

Across the three Workshop controls, 161 of 179 starts had owned Base.
Only five of the 163 founded by turn 200 finished within ten turns.
The full set produced 432 Service turns, all Storekeeper. In the
25-turn censuses, 11 supplied Bakers had a working Market or replacement
and five supplied Tailors had a working Temple or replacement. None of
those pairs also had a working Stage 3 producer in the same census.

#### Workshop identity and controls

**Current target is Workshop item 3840533557, RHAI5 v5.222 Beta.**
Henno subscribed to it during the investigation. The mod ID for
`ModInUse` is `7c2356d0-dec0-476d-9e7b-02d697dde6b2`. Use its own
turn-one saves and rerun the existing Lite policy on this package.
Keep the earlier v5.32 games as background. Of the 310 non-manifest
files in v5.222, 298 match v5.32, including the direct district planner
and its SQL. The changes include the Walls Science penalty, now zero.
The older Seville save below identifies a useful test pattern. Select
an equivalent opportunity from the new controls for the actual replay.

The controller pins all 311 files and selects the exact subscription.
`rhai5_workshop_controls.py` verifies the original Lite Lua and SQL by
hash. It saves a few midgame positions for `rhai5_saved_building_replay.py
--first-building`. Each short arm uses +12 for existing closers. Compare
`control`, `trait` and `both` from the same receipt using `--first-building series`.
The optional `seller` arm tests the city cue alone. The seller
cue needs a working Base, both hosts complete and both missing buildings
legal in their respective cities. Any existing closer takes priority.
The trait experiment favors all first producers and can spill into
unsupplied cities. Record those costs alongside successful exchanges.

#### First-building replay on the subscribed version

Replay the same turn-100 save on 81226097 to turn 120. All three arms
loaded +12 for newly attached producer adjustments. The save carried
some existing +4 adjustments into every arm. Check the five original AI
seats only. The UI also
reports the observer under autoplay. The comparisons cover 26 candidate
city/first-producer combinations and 20 shared Service observations
(turns 101–120).

| First producer outcome | +12 | +12 and leader preference | Also cue empty pairs |
|---|---:|---:|---:|
| Submissions including renewals | 0 | 6 | 10 |
| Selected for production, including default specialization | 3 | 7 | 7 |
| Matched purchase | 0 | 1 | 1 |
| Working in at least one observation | 3 | 8 | 8 |
| Distinct Storekeepers observed | 2 | 5 | 5 |
| Storekeeper turns | 10 | 27 | 27 |
| Other Service turns | 0 | 0 | 0 |

In Faras the direct preference produced a Water Mill submission on turn
109 at 771, selection on 113 and completion on 116. Sedeinga illustrates
the second path. Its Water Mill contract 3035 was submitted on turn 114,
then bought on turn 117. The purchase row replaces the city name with
`PURCHASE`. Join the player, contract ID and item to the submission.
In Edinburgh the empty-pair cue raised the turn-103 Wind Mill submission
from 176 to 357, with the same selection on 106 and completion on 108.

Advance the direct preference to a full-game screen. Leave out the
empty-pair cue for now. Assess spending and weak cities across the full
game since a leader preference also reaches cities without an exchange.
Recompute the short comparison with `rhai5_saved_building_replay.compare`
on `first-building-100-120` to include the original-seat filter and the
purchase join.

#### Resuming the Meroë foundation

Replay the same turn-100 receipt on 81226097 with
`--observe-foundation 1311 --end 120`, then add `--resume-interest`.
The only policy change renews the native Districts preference when an
unfinished Quarter has working Base, an operational mapped Stage 2 or 3
customer host and a legal build. It uses the existing 12-turn request.
The first positive strategy query was on turn 101. Per-city reviews
decide when to signal, and the resulting preference applies to the player.

| Native observation | Original | Renewal |
|---|---:|---:|
| Meroë Bakers contract 2967, turn 112 | 8,349 | 12,517 |
| Napata Bakers contract 3066, turn 115 | 8,022 | 12,033 |
| Qasr Ibrim Tailors contract 2919, turn 111 | 8,491 | 8,491 |
| Meroë Bakers production through turn 120 | 0/30 | Selected 116, completed 117 |
| Napata Bakers selection | 116 | 119 |
| All original AI Quarter foundations / completions in window | 6 / 8 | 6 / 8 |

Meroë took the earlier completion slot that Napata had used in the
control. The renewal changed **which** city finished first. Both cities
had one working Base. Meroë had two eligible Gold adjacency points and
Napata one. Compare total completions and additional foundations over
a full game before deciding whether to retain this player-wide effect.
The `followthrough` trial combines this renewal with the first-producer
preference and +12 producer adjustment on the repaired shared Lite base.

#### Comparing the revised Lite policy

Use `rhai5_workshop_controls.py` without a trial to reproduce the
original control. After that control finishes, pass `--trial shared`
to isolate the [shared Lite repairs](ai-lite-80-20.md) at the original
producer weight. This is the only trial available with `--standalone`.
For Workshop games, `--trial control` adds the +12 producer closer.
`--trial trait`, `--trial seller` and `--trial both` extend that closer
with the same preference and empty-pair switches as the short replays.
The word *control* in the short series refers to that +12 comparison.
Use the unchanged +4 arm for the headline full-game comparison.

The runner checks the complete shared policy against the independently
reconstructed b7524609 inputs before adding a Workshop rule. It then
pins the exact resulting files across seeds and reads the leader list
back from the live database. All variants reuse the opening of their
own mod configuration. Keep the comparison with original standalone Lite
even if the standalone repair trial improves it.

#### Why a saved city needs a live amount check

The 81226097 turn-150 receipt and `--first-building stage3-series --end 165`
exposed an important replay limitation. Faras and Qasr Ibrim had
an active city adjustment for the Bakery and Tailor respectively at
turns 150 and 175. Both submitted Broadcast Centers around 820 on turn
155 and around 3,960 on turn 179. The two turn windows have very
different competition, so restart from the turn-175 receipt for a
second comparison if needed. The SQL loaded +12 and +48 respectively.
The **actual city previews stayed at +4 on all 16 observations in both
arms**. Both city modifiers had already attached before the save.
First-producer replays also showed +4 and +12 within a single game.
Use the live per-city value whenever a save already contains guidance.

Adding a direct Stage 3 preference at the same saved position changed
three actual orders. Valladolid selected a Bakery on turn 152, Madrid
a Tailor on 154 and Sedeinga a Bakery on 155. None of these three had the
targeted local producer cue. All three arms earned 47 Storekeeper turns
and no other Service over the 15 measured turns. Keep the broad Stage 3
preference separate from the first full trial.

The first recorded Bakery and Tailor adjustments at the two target cities
were on turns 145 and 148. For the corrected comparison start at turn 125
with `--first-building fresh-series --end 165`. Only the Stage 3 amount
changes. Stage 2 stays at +4. Use `matched_producer_amounts` to find
same-city, same-turn, legal and still-unbuilt sellers that actually
show +12 and +48. Keep the diagnostic strength out of the default profile.

#### A local Bakery forecast led to a purchase

The corrected turn-125 comparison reached 165 on both arms. After an
interrupted handoff at 145, both replays used one continuous autoplay
window and the same original return seat. Forty common Service turns were
fully observed. First producers stayed at +4 in this diagnostic.

| Outcome | +12 later seller | +48 later seller |
|---|---:|---:|
| Faras Bakery forecast on turns 147–156 | 12 | 48 |
| Bakery request in Faras | None | 2,241 on turn 151 |
| Purchase against contract 4618 | None | Turn 156 |
| Córdoba Bakery selection | Turn 161 | Turn 161 |
| Storekeeper turns | 73 | 72 |
| Innkeeper turns | 0 | 9 |

Faras kept Broadway in production in both arms. Its turn-151 top three
recommendations also matched. The extra Bakery went through a separate
purchase contract. Follow the request ID in `AI_CityBuild.csv` and check
the building and Service receipts, even when the queue looks unchanged.

The next screen, `--trial seller48`, keeps the first full trial's
placement, foundation renewal, major-leader preference and +12 buyer
forecasts. It tests +48 for a legal producer beside working supply and
an existing buyer, including a necessary first producer for a later
exchange. Extending the value to those prerequisites is an experiment.
The comparison above changed only Stage 3. No production or Gold is granted.

#### First combined game, 11 December 2026

On 81226097 the `followthrough` profile earned **195 Service turns**.
Keep this as a diagnostic. The earlier producer gains did not translate
into enough buyer buildings. Focus the next experiment on cities where a
single eligible building completes an exchange.

| Five original AIs to turn 250 | Workshop control | Follow-through | Standalone Lite |
|---|---:|---:|---:|
| Storekeeper | 267 | 188 | 502 |
| Innkeeper | 0 | 7 | 172 |
| All other Services | 0 | 0 | 0 |
| Active links on turn 250 | 0 | 2 | 7 |
| Quarter starts | 57 | 55 | 40 |
| Starts by turn 200 completed by 250 | 39/55 | 38/51 | 35/35 |
| Completed within 10 turns of starting | 1/55 | 5/51 | 30/35 |
| Median delay among completions | 33 | 29.5 | 4 |
| First losses among initially supplied sites | 19/46 | 10/44 | 12/30 |
| Cities / population at 250 | 58 / 476 | 63 / 510 | 52 / 655 |
| Production / net Gold / food at 250, rounded | 1530 / 289 / 316 | 1959 / 612 / 232 | 2206 / 1089 / 363 |
| Popup-free seconds, mean / max | 10.53 / 39.53 | 9.85 / 33.83 | 6.95 / 35.87 |

The first Innkeeper operated from turn 244 through 250. Across the ten
censuses the treatment had five supplied Bakers with operating Markets.
Four also had a working Mill and one had a Bakery. Standalone had all
three buildings in each of its three equivalent layouts. The treatment
also had one supplied Tailors beside a functioning Holy Site, with no
operating Temple. A Tailor selling to a Market cannot activate Sacristan.

Reproduce with `rhai5_parity_results.py --seed-arms` and the three folders
`control-lite-rhai5-t250`, `lite-followthrough-t250` and `standalone-lite-t250`.
The first two share an opening. Standalone uses its own same-seed opening.
The treatment resumed from turn 195 to bypass a repeated diplomacy block
at the turn-200 observer handoff. The merged record has all ten censuses,
zero unresolved Service readings and 181 common clean turn intervals.
The economic and timing figures describe this game with different empires.

#### Following the missing customer building

The first combined trial on 81226097 reached turn 200 before a diplomacy
interruption. These figures compare the original uninterrupted segments
through that turn, with the same five AI seats and opening.

| Outcome | Existing Lite + Workshop | Revised first producers and foundations |
|---|---:|---:|
| Intact Quarters at turn 200 | 35 | 35 |
| Working first producer | 13 | 23 |
| Working Base and first producer | 6 | 12 |
| Working Stage 3 producer | 1 | 4 |
| Granaries bought through RHAI5's treasury | 23 | 11 |
| Storekeeper turns through turn 200 | 238 | 122 |
| Other Service turns | 0 | 0 |

The treasury figures include cities without a Quarter. They help explain
why a higher producer count can coincide with fewer complete chains.
The Workshop has its own housing purchase decision in `RH_m023.lua`.
`K192` reserves funds, `K193` reports a purchase, `K195` releases the
reservation and `K196` reports a failed placement. `workshop_building_orders`
counts these separately in the merged Lua log. Use the native contract,
direct selection, treasury and ownership records together.

Five cities had an active +12 Granary forecast at turn 150. None submitted
an ordinary Granary contract between turns 125 and 200. Edinburgh selected
one via Default Specialization on turn 158 at 523.7 and the Workshop spent
130 Gold in Dundee on turn 165. Both had working Granaries by turn 175.
Stirling's turn-156 reservation yielded to a fleet investment a turn later.

Napata and Faras had working Mills, Base supply and adjacent Markets at
turns 150, 175 and 200. A ready Granary ranks 8 in Lite's local selector
and an immediately useful Bakery ranks 7. The city has one forecast slot.
Compare one and two slots from the turn-125 receipt through 175. The
turn-150 reload twice stalled at a visible disaster presentation. Core
reported 150 with 25 turns left, while the UI was still at 149. The
five-turn popup guard skipped it. The controller now accepts this specific
observer state during a bounded continuous replay. The regression checks
exercise the guard offline.

The turn-125 follow-through receipt with `--first-building buyer-series
--end 150` gave Faras 11 legal Granary readings that differed between
+12 and +48 in `matched_buyer_amounts`. Both arms recorded zero Granary
requests or orders there and earned 41 Storekeeper turns overall. Keep the
buyer amount at +12 for the next full test. These are different saved games
from the earlier Faras Bakery experiment.

**Two offers exposed another viable exchange.** The turn-125 to 175 replay
compared 49 shared Service readings (126–174). Both arms held the private
amount at +12. In Faras the single slot stayed on the Granary. A second
slot exposed the Bakery for 27 turns, with a positive preview on 26. The
AI submitted it at 1,185 on turn 160 and selected it on 164. Innkeeper ran
166–168. Both arms earned 89 Storekeeper turns. Valencia also received a
second Bakery forecast but never submitted it. The two slots reuse the
city's eligibility checks and do not allocate an additional queue.

The `dual48` screen combines the second slot with `seller48`'s unchanged
SQL. Keep its results separate. The short replay demonstrated a useful
second signal at +12, while the three-seed seller comparison uses one slot.

For district follow-through, run `rhai5_replay_positions.py ARM` to
choose a position from physical census data before inspecting its later
choices. On the two historical v5.32 controls, 14/109 and 11/70 unfinished
Quarter observations with adjacent Base had a positive strategy query
for that district type in the four turns ending at the census. This
counts repeated observations at 25-turn intervals. A query can come from
interest elsewhere in the empire. With working Base and a completed
Stage 2 or 3 customer host the two controls had 32 and 27 unfinished
observations respectively. For a position from the new Workshop run,
compare `--observe-foundation PLOT` with the same command plus
`--resume-interest`. The latter renews the ordinary 12-turn preference
when construction is legal. Track other cities' starts as a side effect.

### Where the Workshop planner already reads CSC

The v5.222 manifest loads both the district planner SQL and its script
under `RH_MPCOMPAT_MUTATORS_OK`. Check the `RH_MICRO_DPLAN_NUDGE`
strategy as well as the enabled parameter and confirm the script in
the game log. The `RHFlavors` schema lacks ordinary building and district
categories. The automatic building purchase file `RH_m024.lua` is listed
as content only. The active `RH_m023.lua` has its own candidates, including
Granary. It also checks improvement coverage when deciding whether to
buy Builders. That check can count a pillaged improvement as present.

In `RH_m028.lua`, the ordinary site multiplier is six. GetAdjacencyYield
includes CSC's private yields at that weight. The planner also uses
District_Adjacencies to value benefits given to existing neighbors and
Improvement_Adjacencies to forecast improvement opportunities. At default
weights the reciprocal Quarter and customer +1 rules can contribute six
points each to a single placement. A +1 Builder job edge can also add
three for an existing improvement or 1.5 for a possible one, even on
a Farm that has no mapped material. Those are RHAI5 placement points.
The ordinary Civ production comparison uses its own scale.

The first question is whether a **finished, supplied Quarter** can get its
first building into the queue. The local producer cue looks for an operating
customer. The reverse cue looks for an operating producer. With both absent,
the city gets neither local signal. Other player-wide preferences still apply.
The turn-150 Seville save on 81226097 has this layout. Compare the same
position with a legal first step, then follow the cue through recommendation,
queue or purchase, and handoff to the other building. Separately test whether
a direct Buildings preference for the first producers reaches more choices.

For unfinished districts trace the lifetime of each request. Ixtapaluca's
Holy Site request 5264 was accepted for 14,002 on turn 161, then reported
no contract on 162. The city selected Walls on 164 despite the Holy Site
leading its recommendations on 162–163. This Aztec example warrants a
second check in a city without the Builder option.

Use Small Continents, Online, through turn 250. Match openings within
each mod set on 51226097 and 81226097. Reserve **101226097** as the
fresh seed before seeing its map. Compare against standalone Lite and
the original Lite + RHAI5 on all three. Divide pooled candidate link-turns
by pooled standalone link-turns, separately for all Services and for those
other than Storekeeper. Target 90% for each. Also review individual seeds,
completion times, material losses, economy and popup-free turn times.

### Completed building replays

The [two-seed comparison](benchmark-51226097.md#second-seed-and-the-latest-candidate)
found a gap between founding Quarters and building their producers.
Three saved-game checks show where extra guidance reached a city.

- **Atzcapotzalco, turns 145–165.** The future Textile Workshop preview
  rose from zero to +12 on turns 146–165. The unfinished Tailors first
  occupied the queue on turn 164 in both replays. Both reached 28/35
  Production on turn 165. The extra forecast gained zero turns here.
- **One versus two building cues.** At Heh the Tailor had a positive
  preview on four of 21 readings with one slot and all 21 with two.
  Neither replay recorded a Tailor submission there. Both recorded the
  Bakery at 1,447 on turn 158 and earned 92 Service turns across all
  players in the replay. The second seed (175–195) produced zero
  secondary offers and 60 Service turns in each arm. Kerma's Textile
  Workshop had a positive preview on all 21 readings and no submission.
- **Ixtapaluca, turns 150–166.** The placed Holy Site on plot 752 was
  legal to resume on every reading. It stayed at 0/119 Production.
  The current item was the Aqueduct on 11 readings, a Settler on four
  and Walls on two. This replay documents queue competition after a
  foundation. The original game's later Machu Picchu choice belongs to
  its own history.

The Heh pair used the same turn-145 fixture, SHA-256 prefix `48898456371a`.
The Ixtapaluca and second pair openings were `418d56542441` and
`ccefd2d6187e` respectively. The last pair ran in five-turn intervals
after the continuous observer stalled. The controller verified the
endpoint saves and restored settings. Local records are in
`csc-lite-rhai5-unfinished-tailors`, `building-slots-145-165` in the
original +12 archive, and `foundation-752-150-166` and
`building-slots-175-195` in the fresh +2 archive. These short replays
are excluded from the full-game Service counts.

### Standalone Lite comparison on both seeds

The fresh standalone game reached turn 250 and restored settings. Each
row uses the Service observations common to all three profiles for its seed.
The RHAI5 profiles shared an opening save. Standalone Lite used the same
nominal seed, settings and leaders, with map generation from its own mod stack.

| Small Online seed | Standalone Lite total / non-Storekeeper | Lite + RHAI5 control | Selective +2 Lite + RHAI5 |
|---|---:|---:|---:|
| 51226097, 248 sampled turns | 839 / 196 | 124 / 0 | 150 / 49 |
| 81226097, 249 sampled turns | 674 / 172 | 356 / 20 | 324 / 211 |
| Pooled | 1,513 / 368 | 480 / 20 | 474 / 260 |

The +2 profile achieved 31% of standalone's total and 71% of its
non-Storekeeper turns. Storekeeper accounted for 931 of the 1,039 missing
link-turns. Mean / maximum popup-free seconds for standalone, control and
+2 were 7.20 / 19.78, 11.99 / 47.99 and 10.85 / 30.76 on the original
seed (189 common intervals). On the fresh seed they were 6.61 / 23.53,
13.94 / 70.28 and 12.09 / 41.30 (178 common intervals).

**Where Bakers lost time.** Of all Quarters founded by turn 200, 59 of
71 finished within ten turns in standalone Lite across the two seeds.
Only 5 of 33 did so with +2 and RHAI5. The 25-turn physical censuses
also locate a gap after completion. The table counts a city's Bakers
once per sample when the Quarter, adjacent Base supplier and adjacent
City Center were functioning. It records operating buildings on that same
date. A long wait can contribute several samples.

| Building state in this supplied layout | Standalone Lite | RHAI5 control | RHAI5 +2 |
|---|---:|---:|---:|
| Neither Mill nor Granary operating | 7 | 49 | 21 |
| Only Mill | 7 | 16 | 7 |
| Only Granary | 21 | 18 | 7 |
| Both | 52 | 18 | 9 |

Lite's player-level building preferences can encourage construction
before the exchange operates. The stronger city-local cue for a Mill
requires an operating buyer, and the equivalent Granary cue requires an
operating seller. When both are missing, neither building gets that
local advantage from this pair. Seville on the fresh +2 opening had a
completed adjacent Bakers with improved Wheat and neither building at
turns 75, 100, 125 and 150. It submitted a Wind Mill at turn 162 and had
it by turn 175. The +6 games also found 31 such observations with both
buildings missing. A local opening bid for the first legal building of a
viable pair remains untested. The existing T150 save precedes several
Seville queue choices and preserves its untouched control policy.

**Earlier v5.32 identity.** Workshop item 3792072489 uses mod ID
`2501be3e-9780-4e9f-9506-4ff71cf076cb` in `RHAI_V5_Beta.modinfo`.
Older releases share it. For the current profile use the v5.222 ID
above and check the final gameplay database for `RH_VERSION_MAJOR = 5` and
`RH_DPLAN_ENABLED = 1` before enabling planner-specific guidance.
The isolated benchmark copy uses `abd06f8d-4c8c-421d-ba5f-616f19817d2a`
to keep saved games separate. All non-manifest files matched the subscribed
v5.32 Beta by hash on 10 December. Keep the alias in the test harness.
RHAI5 sets it to 1 in `RH_Weights_and_Setup.sql` and reads it in
`RH_m028.lua` when it starts its district planner. A player can therefore
load RHAI5 and still have its foundation planner switched off.

The replay harness inserts the Lite callbacks into
`CSC_AI_BakersGameplay.lua` **before** its advanced-planning option and CE
capability checks. The Firaxis-only games exercise that arrangement.
For release, choose Lite or Full before registering callbacks, then choose
the compatibility policy within Lite. Apply the same selection to standing
SQL weights that take effect independently of Lua. Verify the selected
weights and a single active publisher on fresh load and reload with
standalone Lite, Lite with RHAI5's planner on and off, and Full.

On the fresh Small Online opening `81226097`, the existing Lite + RHAI5
control reached turn 250 with **356 Service turns**. Storekeepers supplied
336 and Innkeepers 20. Popup-free turns averaged 14.29 seconds and peaked
at 70.28 seconds on turn 209. All ten physical censuses and the turn-250
clock survived a host interruption after the endpoint save. Use the
common resolved turns and popup-free intervals for the treatment comparison.

The matched +2 treatment on this opening reached turn 250 and restored
the game settings. Both arms covered 249 common Service turns and 184
common popup-free turn intervals.

| Small Online, seed 81226097 | Lite + RHAI5 control | Selective +2, stronger producer, early supplier protection |
|---|---:|---:|
| Storekeeper link-turns | 336 | 113 |
| Innkeeper link-turns | 20 | 211 |
| Tailors Service link-turns | 0 | 0 |
| Total Service link-turns | 356 | 324 |
| Active links at turn 250 | 0 | 4 |
| Bakers / Tailors foundations | 36 / 28 | 13 / 5 |
| Foundations beside owned Base / without Base | 58 / 6 | 12 / 6 |
| Foundations at +3 adjacency or higher | 12 | 6 |
| Initially supplied Quarters that lost their last Base | 29 of 58 | 3 of 12 |
| Mean / longest popup-free turn, seconds | 14.18 / 70.28 | 12.30 / 41.30 |

All four treatment links ran continuously from their individual activation
through turn 250. RHAI5 placed zero Quarters on a currently positive +2
target. An Aqueduct and an Aerodrome each consumed one such target.
The selective profile removed 46 supplied foundations while the number
without Base stayed at six. Use the capped +6 trial to restore worthwhile
foundations. Preserve the local building guidance while testing placement:
Innkeeper production and continuity improved in the combined treatment.

**Kerma and Napata were missing the Textile Workshop for an ordinary exchange.**
At turn 250 both cities had functioning Tailors, working Base and an
operating Commercial Hub buyer. The local Workshop cue lasted from turn
127 in Kerma and turn 182 in Napata through the endpoint. Kerma made 43
city production selections and Napata made 23 during those windows.
Among 126 and 115 submitted contracts respectively, neither city submitted
the Workshop. Kerma repeatedly chose Industrial Zone projects. Napata
built military units, a Spaceport and the Terrestrial Laser project.
The preserved turn-150 position in Kerma can isolate what determines
entry into the building comparison with the cue already active.

The Market buys from a Tailor. The Sacristan needs a Temple in an
adjacent Holy Site, and the Dockmaster needs a Lighthouse in an adjacent
Harbor. This changes which intervention can deliver a Service on this
seed. Across ten 25-turn censuses the +2 run had two working Tailors
with working Base and an operating Market. It had **zero** with working
Base and a functioning Holy Site or Harbor. In the control, five distinct
Tailors touched a Holy Site and one touched a Harbor. Only Bilbao had a
functioning Quarter, working Base and a Temple together, observed at
every census from turn 100 through 225. The original seed's control had
three such Temple opportunities and one Lighthouse opportunity.

Ixtapaluca shows where a promising pair stalled. In the fresh +2 game
its Tailors went down on turn 118 beside Cotton. RHAI5 founded a Holy
Site beside it on turn 134. Cotton was working by turn 175, the Quarter
finished on turn 204, and the Textile Workshop was operating by turn 250.
The Holy Site was still unfinished. Civ submitted a Holy Site construction
contract worth 8,040 on turn 161. From turns 134–249 the city's production
queue recorded zero turns on the Holy Site, 17 on Machu Picchu and 25 on
Cristo Redentor. For this layout the useful next decision is finishing a
customer district the city already owns. The Kerma Workshop replay tests
producer selection independently. The [comparison tool](../../tools/native_ai/late_placement/rhai5_parity_results.py)
now follows each mapped host type separately across common census dates.

Ixtapaluca's original Holy Site request (`5252`) arrived while Walls
occupied the queue. The next selection, on turn 164, was Machu Picchu.
Its request had entered on turn 162 at 458. The two submission values
come from different turns. The retained T150 save precedes the queue
opening and has the unfinished Holy Site on plot 752. After the placement
benchmarks, a passive replay through turn 166 will follow that footprint
and whatever request ID the replay assigns. It reads resume eligibility,
actual production progress and the native shortlist, alongside the district
request tree and city contracts. Use the first free queue to decide whether
a stronger local forecast could affect this choice. Run with
`rhai5_saved_building_replay.py SOURCE RECEIPT MANIFEST --end 166 --observe-foundation 752`.

The ordinary **Build City Building** tree submitted two building contracts
in Kerma during its cue window (Amphitheater and Walls), and four in Napata
(all Stock Exchange). The 66 production choices also include queue fallback
and other contract types. On turns 137–143 Kerma's fallback picked Industrial
Zone projects valued around 2,430–2,480. Its player returned a positive
Workshop Buildings-strategy condition on every turn from 127 through 157.
The Workshop's local yield and player preference therefore overlapped
several decisions.

The saved-position replay records the production panel's native top three
items and their scores for every city it follows, including cities with
only a primary cue. It also keeps the building request tree's decoded
item and request outcome, submitted contracts, selected orders and
physical production. If the Workshop enters the shortlist, compare its
score and rank with the chosen item on that turn. If it stays outside,
the score of the third item gives a comparison point for the competition;
the Workshop's own number remains unknown. The turn-175 save covers both
Kerma's active cue and Napata's first Workshop cue on turn 182.

### Capped material-cluster replay, seed 51226097

Through turn 75 the selective +2 profile founded six Quarters, five
beside Base. With the same opening, the capped +6 cluster profile founded
eight, **all beside Base**. Four had at least +3 current adjacency, up from
two. Popup-free turns averaged 4.24 seconds for +6, compared with 4.19 for
the neutral-site profile on the common four-arm timing window.

The +6 cue reached 25 city reviews covering nine distinct city/Quarter
sites. Every one showed positive native private adjacency. RHAI5 founded
four Bakers at promoted sites. Meroë and Tepexpan also chose those plots
under +2. **Edinburgh and Tlacopan were additional foundations** on
supplied sites that were still without Bakers at turn 75 under +2.
Edinburgh founded Bakers on turn 36 (RHAI5 score 43.5). In the +2 game
it used its second slot on a Commercial Hub on turn 37 (41.1). Madrid's
Holy Site retained its target against a promoted Tailors in both runs
(75.5 for the Holy Site). Both runs placed one Tailors, in Tenochtitlan.
Madrid had a second +6 Tailors offer. On turn 38 its private adjacency
preview was +7 on plot 623 and the city had one free district slot.
RHAI5 earmarked that slot for an Entertainment Complex on turn 38,
founded it on plot 694 on turn 42 with score 32, and kept an adjacent
Colosseum footprint free. In v5.32's ordinary district selection loop
(`RH_m028.lua`, lines 8681–8691), a candidate with a retained slot and
the minimum score takes priority over an ordinary candidate. Increasing
the Tailors score during that reservation would leave the priority intact.
The replay comparison now records the reservation turn alongside the
winning district when the RHAI5 log identifies it.

Through turn 75, four ordinary districts went down while a +6 Quarter
offer was active in that city. Two used explicitly retained slots:
Madrid's Entertainment Complex and Tlacopan's Theater Square (held since
turn 29, built on turn 32). Tlacopan subsequently founded its promoted
Bakers. In the two full control games the corresponding counts were 4 of
60 and 2 of 31 distinct ordinary placements. These counts include choices
on other tiles; a retained slot can delay a Quarter while its proposed
footprint stays available.
The existing-customer variant tested a single Base with a mapped
non-City-Center host, a layout that the two-deposit rule misses.
Both rules can publish +6. The replay now marks a selected plot when the
existing customer alone admitted it and matches that review to the native
preview for the same city, Quarter and tile. The turn-125 replay produced
98 positive readings under that condition, qualifying this variant for
the [two full games](benchmark-51226097.md#second-seed-and-the-latest-candidate).

### Base within reach at foundation

On seed `81226097`, **one Bakers in Meroë earned 313 of the +2
treatment's 324 Service turns**. At foundation on turn 11, its neighboring
Flax on plot 1238 was unowned. The turn-25 census found a working supplier,
and the turn-37 Quarter completion recorded Nubia's Farm on the Flax.
The City Center later received 113 Storekeeper turns. Two Commercial Hubs
each received 100 Innkeeper turns. Tenochtitlan supplied the remaining 11
Innkeeper turns.

The matched control makes Meroë a useful check on the placement metric.
RHAI5 founded Bakers on **the same plot, 1311**, three turns later. Its Flax
was already owned and farmed on turn 14. The same layout consequently
counted as supplied in the control and unsupplied in the treatment.
Both times Lite had suggested plot 1236. RHAI5 chose 1311 itself, so the
313 turns measure the economy that followed its choice.

The foundation observer recorded six Quarters without owned Base in each
arm. Their prospects differed when we joined the actual neighboring plots
at foundation to the gameplay material tags.

| Adjacent Base at foundation | Control foundations | Control Service turns | +2 foundations | +2 Service turns |
|---|---:|---:|---:|---:|
| Owned Base | 58 | 264 | 12 | 11 |
| Unowned Base on an open plot | 2 | 92 | 3 | 313 |
| No mapped Base in the six adjacent tiles | 4 | 0 | 3 | 0 |

Keep the owned-Base count for comparison with prior runs. Show these
three groups alongside it when evaluating weak placement. If the +6
candidate still misses valuable sites, examine near-term access to a
specific unowned supplier beside an existing customer. Meroë shows
the payoff when this works. Only one of the three such foundations in
the treatment went on to deliver a Service.

The matched +2 treatment exposed two timing cases by turn 125. Of its
14 foundations, five lacked owned adjacent Base. RHAI5's direct planner
logged all five. At Kawa it founded the city on turn 42 and placed Bakers
in the same player activation, before Lite's first city review. At Córdoba
it bought the Bakers plot and placed the Quarter on turn 67, also before
the first logged review for that Quarter. A stronger city cue alone cannot
reach either decision at that timing.

The other three cities already had a cue. At Meroë, Lite's target had a
private adjacency preview of 4 against 2 on the plot RHAI5 chose. At
Tenochtitlan the target trailed the chosen plot 0 to 1. At Madrid the
observed rival differed from the plot RHAI5 ultimately chose. These are
native private-yield previews from `CSC_VOCAB_NATIVE`. RHAI5's final
scores for its selected sites (`K243`) also include its other siting
preferences. Meroë is a useful replay for testing bid strength, while
Kawa isolates whether a new city can receive guidance in time.

The completed controls put that timing issue in perspective. Across
132 foundations, four appeared before any recorded city/Quarter review.
Two of those four had adjacent Base. RHAI5's settlement module handles
`GameEvents.CityBuilt` and logged Kawa's founding before its district
module placed Bakers. That event is a candidate for an earlier local
review if this loss recurs. Most weak placements in the controls
(10 of 12) already had a preceding review.

### When both Quarters want the same tile

The two completed Lite + RHAI5 controls show that CSC sometimes promotes
**both Bakers and Tailors on the same tile**. These counts join positive
city cues to RHAI5's successful placements in the same city. A placement
elsewhere can use a slot while leaving the target tile available.

| While a positive Quarter cue was active | 51226097 | 81226097 |
|---|---:|---:|
| RHAI5 placed that Quarter on its target | 58 | 51 |
| RHAI5 placed that Quarter elsewhere | 8 | 8 |
| Another district took the target | 18 | 8 |
| Of those, Bakers took a Tailors target | 8 | 6 |

In all 14 Bakers–Tailors conflicts, Bakers also targeted that exact
plot and had its own adjacent Base. Nine of those cities later founded
Tailors elsewhere. Across both controls only one of the 14 winning Bakers
produced a recorded Service: Seville contributed 91 active link-turns.
When evaluating the capped cue, check how often the two offers still
collide and whether either industry has an established customer and a
comparable alternative footprint. Seville gives a reason to consider the
value of both layouts before preferring Tailors in a tie.

On the original seed the producer-only treatment still had 12 such shared
targets. The selective +2 profile had zero, and RHAI5 never put a Quarter
on a positively promoted target in that run. For that profile the first
priority remains getting viable sites into the comparison. Revisit
cross-Quarter competition if the +6 replay shows that it recurs.

The control founded 36 Bakers and 28 Tailors. Most started beside owned
Base (34 Bakers and 24 Tailors). Among the 63 Quarters founded by turn
200, nine finished construction within ten turns and 43 within fifty.
The median wait among the 50 that finished by turn 250 was 24.5 turns.

The two industries then ran into different constraints. On turn 125,
12 functioning Bakers had both a working Base and an adjacent functioning
City Center. Five had only the producer, one had only the customer
building, and six still needed both. By turn 150 five had both buildings.
Across the game, six Storekeeper links and one Innkeeper link operated.
The last active sample was turn 236. For Tailors, every 25-turn census
showed zero functioning Quarters with both a Base and a functioning
Stage 2 customer district. Seven Tailors had started with owned Base and
an empty coastal neighbor. A coastal opening alone gave a poor estimate
of how many Harbors the AI would actually build there.

Of the 58 originally supplied foundations, 29 lost their last Base.
Districts covered the supplier in 18 cases. In 12 of those, RHAI5's
successful direct-placement receipt identifies the same player, tile and
district one turn before the supplier observer recorded the loss. Those
12 affected Quarters shared ten supplier tiles. Five losses involved a
Commercial Hub, three a Spaceport, three an Aerodrome and one an
Industrial Zone. Two Spaceports removed the last working Base of a chain
which had been active the preceding turn. One of the two, at Edinburgh,
has the matching direct-placement receipt.

For the matched treatment, compare **last-Base losses by district type**
as well as Service turns. The verified early terrain guard gets its
threshold rules from the mapped customer districts. RHAI5 v5.32 also
uses a separate infrastructure placement loop for Spaceports
(`RH_m028.lua`, lines 7791–7878). It chooses among legal owned plots
using factors including tile value, city-center distance and neighboring
defensive districts. Its formula has no direct term for the Spaceport's
own adjacency. Raising the customer guard alone would leave this
particular loss mechanism in place.

The benchmark GameCore leaves a route for a future Workshop's value to
feed back into district scoring after RHAI5 places an unfinished Tailors.
The city checks for a **completed** prerequisite district, including its
replacements. The unfinished foundation alone still passes the missing-
district test. A positive building forecast can therefore reach this
stage. The [Atzcapotzalco replay](#completed-building-replays) found
the same first turn in production with and without the extra preview.

Binary evidence for this check: in the benchmark XP2 DLL (SHA-256
`4de40abf7c739f53c1f3f825863ace84dc220e5a42d87620e56fceaf3fbd4dc8`),
the forecast routine starts at RVA `0x3df7f0`. At `0x3df9d1` it sets
both district-count flags and calls `0x11ec40`. That getter checks the
district completion byte at `+0x3f8` before counting it. The equivalent
forecast routine in the older Ghidra reference starts at `0x3dfee0`.

On `51226097`, Lite + RHAI5 earned 124 Storekeeper turns across two
links. It placed 68 Quarters, of which 62 had owned Base, 30 already
had working Base, and 16 reached +3 adjacency at foundation.
RHAI5's direct placement records matched 67 foundations. The volume
of Quarters exceeded the number of usable supply chains.

Eighteen of the 62 supplied foundations lost their last Base during
the run. Seven losses were confirmed harvests, five were district or
Wonder footprints, and three were ownership changes. At turn 250,
16 of 31 intact Quarters had at least one working Base. Six of those
Bakers had an adjacent functioning Stage 2 host, and four Tailors had
a working Stage 3 customer building. None of those ten had both
buildings functioning. All four Tailors lacked their producer.

Calcutta is a production case. Lite requested the Textile Workshop
repeatedly and published its city-local adjustment on turn 220. The
recorded orders from then through turn 249 included Modern Armor,
aircraft, a Campus and a Giant Death Robot. The Workshop never entered
production. In Bergen, a supplied Tailors with a working Stave Church
was still waiting for its Workshop while the city chose Send Aid and
other orders. The loaded gameplay definitions already connect Stage 3
buyers to their producers and include building replacements.

### A stronger local producer value helped

The matched replay raised the city-local ready producer adjustment
from four to twelve private yield units at stages 2 and 3. The game
loaded the same Lua and opening save. The only SQL difference was the
amount on the local producer modifiers. District cues, Builder values
and ordinary production competition stayed in place. The controller
recovered from observer defeat using a verified turn-145 checkpoint.

| Metric on seed 51226097 | Lite + RHAI5 | Ready producer +12 |
|---|---:|---:|
| Storekeeper turns | 124 | 355 |
| Innkeeper turns | 0 | 40 |
| Dockmaster turns | 0 | 30 |
| Sacristan turns | 0 | 9 |
| **Total Service turns, turns 2–249** | **124** | **434** |
| Distinct operating links | 2 | 11 |
| Quarter foundations beside owned Base | 62/68 | 75/82 |
| Foundations at +3 adjacency or higher | 16 | 16 |
| First loss of last Base in retention cohort | 18/62 | 24/72 |
| Mean elapsed turn on 194 common popup-free intervals | 12.01 s | 12.05 s |
| Maximum elapsed turn on those intervals | 47.99 s | 33.58 s |

At Heh, both games founded the Bakers on plot 1648 on turn 23,
finished it on turn 87 and offered the Wind Mill on turn 89. Both
still picked a Builder on turn 95. On turn 96 the control picked a
Settler and the treatment began the Wind Mill. It completed on turn
98 and the Storekeeper operated on turn 99. Later, Madrid finished its
Tailor on turn 180 and the Sacristan operated on turn 181. Atzcapotzalco
put the Textile Workshop into production on turn 216 and its Dockmaster
operated on turn 220. The treatment had four active links on turn 250.

The production logs from before and after each observer restart cover
turns 2–250. They recorded Textile Workshop production in six named
cities with `+12`, up from one in the control. Three cities put production
into a Tailor, versus zero in the control. Wind Mill rose from four to
six. Water Mill and Bakery held at nine and seven respectively. These
are city names with production recorded, and include projects that
could later have stalled or been lost. The Heh replay shows how a better
timed Mill can start a Service even when similar numbers of cities build
the other Bakers producers.

### Separating location from demand for a Quarter

In the original Lite + RHAI5 run, 58 foundations matched Lite's latest
target in that city and Quarter type. All 58 had owned Base. The
underlying cues grant their matched target a net `+6`, `+12` or `+18`
private adjacency. RHAI5 uses that in both its site and district-type
comparison. This explains why a successful site cue can also encourage
more Quarter foundations. The next short replay keeps the strongest
expressible footprint at its ordinary value and penalises its weaker
rivals. It left the original producer value in place to isolate the
placement change.

| Through turn 75, same opening | Original cues | No net positive cue |
|---|---:|---:|
| Quarter foundations | 22 | 6 |
| Foundations beside owned Base | 20 | 5 |
| Foundations at +3 adjacency or higher | 6 | 2 |
| Foundations on Lite's latest target | 19 | 3 |
| Mean elapsed turn on 57 common popup-free intervals | 4.52 s | 4.31 s |

All 230 published target cues in the changed run had zero net lift.
The three exact matches were Meroë, Stirling and Heh. Each selected the
same supplied Bakers footprint as the control on the same turn.

The turn-250 replay combined neutral Quarter placement with the `+12`
producer value on the same opening. It earned 150 Service turns across
two chains. Quarter foundations dropped from 68 to 16, including drops
from 62 to 13 with owned Base and from 16 to eight with +3 adjacency or
better. Half of the new foundations met the +3 threshold, up from
24%. Three foundations lacked Base, down from six.

| Metric on the same opening | Original Lite | Producer +12 | Neutral placement and producer +12 |
|---|---:|---:|---:|
| Bakers / Tailors foundations | 42 / 26 | 47 / 35 | 10 / 6 |
| Storekeeper turns | 124 | 355 | 101 |
| Innkeeper turns | 0 | 40 | 49 |
| Dockmaster turns | 0 | 30 | 0 |
| Sacristan turns | 0 | 9 | 0 |
| **Total Service turns, turns 2–249** | **124** | **434** | **150** |
| First loss of last Base in retention cohort | 18/62 | 24/72 | 3/13 |
| Mean elapsed turn on 190 common popup-free intervals | 12.03 s | 12.01 s | 10.96 s |
| Maximum elapsed turn on those intervals | 47.99 s | 33.58 s | 30.52 s |

The neutral policy reduced both weak placements and the pool of supplied
Quarters available to convert. The next calibration adds a small isolated
positive cue for a Quarter with Base and an operating mapped buyer. The
neutral run's turn-250 autosave is archived with SHA-256 prefix
`416a73ed0709`. The last shared Service sample on turn 249 recorded one
operating Innkeeper.

The isolated `+2` buyer-ready cue produced seven offers across three
distinct city/site pairs by turn 150. It first fired on turn 126, in
Nidaros. The native site preview rose from 3 to 5 and the rival stayed
at −6. RHAI5 had just founded an Industrial Zone in Nidaros's fifth
slot on turn 125. Through turn 150 the bounded replay founded nine
Quarters, eight with Base, and earned nine Service turns. Neutral
placement and the same producer value founded 11 Quarters, nine with
Base, and earned 14 Service turns in that window. Both founded four
Quarters with at least +3 adjacency. A working Base and an existing
mapped customer footprint are the next eligibility test, so the cue
can arrive while the buyer building is pending.

The turn-250 candidate combined that earlier `+2` cue with the reusable
supplier guard, neutral Quarter placement and `+12` local producers.
It matched neutral placement's 16 foundations, three without Base,
three last-Base losses and 150 Service turns, including 49 Innkeeper
turns. On 190 common popup-free intervals it averaged 10.90 seconds
with a 30.76-second maximum. Neutral placement averaged 10.96 seconds
and the original Lite control averaged 12.03. At Tenayuca, the earlier
cue reached the intended site on turn 71. RHAI5 chose a Harbor for
the available district slot and placed an Aqueduct on the site.
The guarded profile proceeded to the preselected fresh seed `81226097`
on the strength of the separate Madrid replay and comparable gameplay
results and timings on the original seed. Its turn-250 save SHA-256
starts with `bede7035865d`.

In that guarded replay, Nidaros published its +2 Bakers cue for plot
1269 on turn 142. The site preview read 5 and the city had filled all
five slots. On turn 145 RHAI5 used its sixth slot for an Industrial
Zone on that exact plot, scoring 57.7. This identifies a case in which
the cue arrived before the slot opened and an ordinary district still
took the site. Its final RHAI5 score and the Bakers' private-yield
preview use different units. The offline placement report
(`vocabulary_outcomes.py --details`) records other RHAI5 placements and their
scores while a positive cue was active in the same city.

Standalone Lite is the release benchmark. On the first nominal seed it
earned 846 Service turns, 198 beyond Storekeeper. The matched RHAI5
control and guarded profile earned 124 and 150. The standalone opening
had different starting positions and resources, so keep the same-save
RHAI5 comparisons for causal attribution and use the cross-stack runs
to assess the player-facing gap across seeds.

Restrict all three arms to their shared Service samples (turns 2–249)
for the parity calculation. Standalone then has 839 turns, including
196 beyond Storekeeper. The producer-only treatment reached 52% of
standalone total output and 40% of its non-Storekeeper output. The
guarded +2 profile reached 18% and 25% respectively. Both standalone
and producer-only established **11 distinct links**. They averaged 76
and 39 active turns per link. The first Storekeeper started on turns
67 and 99 respectively.

Summing the turns from each link's first operation through turn 249
gives 1,225 available link-turns for standalone and 824 for producer-only.
After first operation they missed 386 and 390 turns respectively. Of
the 405-turn output gap, 401 therefore came from the later starts of the
links that actually formed. For non-Storekeeper Services, each arm
formed three links. Later starts accounted for 72 of their 117-turn
gap, and extra inactive time accounted for the other 45. This makes
earlier Quarter, customer and producer completion the first lever to
test on this seed. Repairs also matter for the non-Storekeeper target.

Two losses show why protecting the layout is only part of keeping
Services running. Heh's Storekeeper and Innkeeper last operated on
turn 200. Its last working Banana Plantation was pillaged on turn 201.
The Plantation was working again at the turn-225 census, but the
Quarter, its producers and both customers were damaged at turns 225
and 250. Madrid's Sacristan last operated on turn 189. The Cotton
Plantation was recorded pillaged on turn 191. The build queue recorded
the Tailors Quarter on turn 237, then the Shrine and Temple on turns
238–239. By turn 250 the Quarter, Cotton and customers were functional,
but the Textile Workshop and Tailor still needed repair. The current
ready-producer cue tests for an absent building. Madrid provides a
specific existing-building repair case to replay after placement
calibration if the durability gap persists.

### Construction after an RHAI5 foundation

RHAI5 v5.32's `RH_DPL.Put` calls `CreateIncompleteDistrict` with zero
progress and records the plot. A separate city production choice finishes
the district. Lite's `reviewCity` withdraws its site clues once
`HasDistrict` is true. Its `advanceChain` asks for the Quarter type
while there is no district. Neither is a completion offer for the
already placed Quarter.

RHAI5's `MarkProgress` reads the item already in production and marks
the district when its type matches. `Started` uses that mark, the current
item and actual district production progress. `Fix` and `Rejoin` use
this information to decide whether to move an unfinished district.
These routines preserve an investment that has started. The native
construction contract remains the event to trace for an idle foundation.

| Quarters founded by turn 200, seed 51226097 | Founded | Completed within 10 turns | Within 50 turns | Median wait among those completed by 250 |
|---|---:|---:|---:|---:|
| Standalone Lite | 36 | 29 | 35 | 4 turns |
| Lite + RHAI5 control | 63 | 4 | 32 | 34 turns |
| Lite + RHAI5, producer +12 | 77 | 5 | 34 | 34 turns |
| Lite + RHAI5, guarded +2 and producer +12 | 15 | 3 | 8 | 27 turns |

Foundation and completion records were joined by owner, Quarter type,
district ID and plot. The turn-200 cutoff gives every foundation at
least 50 turns of follow-up. In the producer-only replay, all three
Quarters that subsequently supported a non-Storekeeper Service had
direct RHAI5 placement receipts:

| City and Quarter | Foundation | First recorded district production contract | Completed | First non-Storekeeper |
|---|---:|---:|---:|---:|
| Heh Bakers | 23 | 82 | 87 | 161, Innkeeper |
| Atzcapotzalco Tailors | 59 | 108 | 163 | 220, Dockmaster |
| Madrid Tailors | 119 | 136 | 142 | 181, Sacristan |

At Heh, the queue spent 19 intervening turns on Builders and 11 on
Settlers. Atzcapotzalco already had a working Flax supplier in each
census from turn 75 through 150. The archived turn-145 save gives a
short diagnostic window before the next Tailors contract on turn 152.
The short replay opens the existing +12 private yield for its prospective
Textile Workshop, reads the potential yield from the city, and follows
the Tailors contracts and physical production queue through turn 165.
It withdraws the fixture when the Quarter finishes or the supplier
stops working. The control installs the same observers. Both runs
retain ordinary construction competition and the same foundation
planner. The mechanism still needs an in-game result.

### Two exchanges competing for the city's building cue

Bilbao on `81226097` shows how a good customer-first layout can stall.
RHAI5 placed its Holy Site on turn 23. Lite repeatedly pointed to plot
2505 for Tailors from turn 31. The city founded the Quarter there on
turn 54 and finished it on turn 91. Spain had Guilds by turn 90.
From the turn-100 census through turn 225, Bilbao had working Cotton
and a functioning Holy Site buyer next door.

Lite promoted the Textile Workshop on turn 96. A Workshop contract
appeared on turn 154. At the turn-175, 200 and 225 censuses the
Workshop was functioning and the Stage 3 Tailor was missing. The native
yield previews in those windows showed the city's +12 on the Granary.
Bilbao also had a Bakers. The published building cue had switched to
the Granary on turn 155 and stayed there until turn 250. No Tailor
contract appeared in the city's recorded production log.

In the existing selector a directly useful Stage 3 producer has merit 7
and a ready Stage 2 customer building has merit 8. The latter keeps the
single local adjustment each time both qualify. The archived control
records the winning cue; a new replay is needed to read the second
building's eligibility and its native forecast in the same city.

Heh on `51226097` also had two producers competing for the cue. In the
+12 producer run its Bakers **and** Tailors had a working Base, the
first producer building and an operating Stage 3 customer at turns 125
and 150. The Bakery held the city's cue from turn 103 through 161.
Tailor received it on turn 162 and the city selected Tailor on turn 165.
The saved turn-145 position puts both Quarters in reach of one short
matched test.

The optional `--second-building` replay lets two different Quarters'
direct producers, or a direct producer and a customer building, receive
their own existing city-local adjustment. Both
must pass the normal building, supplier, partner and production checks.
The primary tie-break stays intact, and the extra cue closes when its
exchange loses a requirement. The replay logs both the extra offer and
its native potential yield. Compare against the same placement profile
without this switch, then check contracts, construction and Service turns.
The Lua 5.1 regression covers both directions of transfer between slots,
withdrawal, reuse of a city's saved modifier binding, and stable priority
when the two Quarters are reviewed in reverse order.

The [saved building replay](../../tools/native_ai/late_placement/rhai5_saved_building_replay.py)
reads a midgame autosave receipt from the original +12 arm. Run it with
the source arm, receipt, qualification manifest and `--end` turn. Both
arms play the same position for up to 25 turns. The second arm adds the
extra building selector to the archived Lua. Both keep the same SQL.
For each secondary building actually offered, `comparison.json` reports
the native legal and positive-preview turns, production contracts, the
city's competing production and turns the finished building worked.

Neutral placement removed 49 supplied foundations along with three
unsupplied ones on the first opening. Closing the gap needs more
supplied Quarters to enter production. Keep the local producer and
supplier protection changes. Test a moderate, capped cue for sites
with multiple materials and an existing mapped customer or a legal
adjacent footprint for one. Native comparisons should still pick
stronger ordinary districts. Use total and non-Storekeeper Service turns
alongside Quarter quality and turn time to decide whether to promote it.

The prepared cluster trial caps the native lift at `+6`, the lowest
band from the original vocabulary. A legal owned Quarter footprint
needs Base among at least two distinct material tiles and a mapped
customer or a resource-free legal site for one. The existing signed
clues keep the lift off sites that lack this layout and off the
frontier. The trial keeps the producer value and the early supplier
guard. The first test uses the archived turn-one save through turn 75
to check placement and competition around the earliest bids.

The founding records also show why a single Base deserves a route to
placement. On the original RHAI5 opening with the stronger producer
cue, **all 79 non-Storekeeper Service turns** in the shared turns 2–249
came from Quarters founded beside one owned Base and zero owned Spec.
Joining the active link's player and producer district ID to the
foundation and its six neighbors gives three examples:

| Producer plot | Founded | Owned Base working then | Adjacent districts at foundation | Later Service turns |
|---|---:|---|---|---:|
| Heh Bakers, 1648 | 23 | No | City Center | 40 Innkeeper |
| Atzcapotzalco Tailors, 1328 | 59 | Yes | City Center, Theater Square | 30 Dockmaster |
| Madrid Tailors, 769 | 119 | No | Holy Site, Government Plaza, Commercial Hub | 9 Sacristan |

Standalone Lite shows the same pattern on its own opening. Of its
198 non-Storekeeper turns through turn 250, 110 came from single-Base
foundations. A Tailors placed beside an existing Holy Site supplied 92
Sacristan turns. Both that foundation and Madrid's had an unimproved
Base when selected. Keep the two-material trial isolated. If it misses
productive layouts, compare a second path that credits one usable Base
and an existing mapped customer before the Base improvement is built.
Track sites with a future customer separately. The Harbor at plot 1328's
Dockmaster appeared after its Quarter.

The optional `--rhai5-established-customer` replay implements that
second path with the same +6 cap. It reads the customer buildings'
host districts from the gameplay-derived investment table and supports
unique district replacements. An existing Holy Site beside Tailors
can qualify with one Base. A City Center alone receives the ordinary
cluster treatment. Both replay variants passed the Lua fixtures and
compiled with the archived gameplay script. The queued turn-75 replay
uses the original cluster condition so we can measure it separately.

An offline regression exposed a search-order issue before the first
cluster replay. A single-Base site with a higher local rank could yield
a neutral cue and stop the search before it reached a material cluster
where a safe +6 was possible. For example, Tailors' local ranking
credits access to an empty coastal tile. The replay now checks qualified
sites for an expressible +6 in economic rank order, then considers a
neutral cue on any supplied site. It uses the same rival plots throughout.
In the regression, adding a weak frontier plot with the cluster's clue
switches the result back to the higher-ranked neutral site.

The replay tools under `project/tools/native_ai/late_placement` use the
archived control folder as their starting point. `rhai5_layout_replay.py`
accepts that folder, the control's Lite reference protocol and the pinned
CSC package manifest. Use `--verify-only` to check the opening and derive
the candidate hashes offline. A qualified site review records how many
layouts passed the survey and whether the signed clues could give one
a positive bid. `vocabulary_outcomes.py --details` joins those reviews
to native previews and placements. For the release comparison, pass
`--seed-arms CONTROL TREATMENT STANDALONE` once per seed to
`rhai5_parity_results.py`. It pools realised turns, validates the paired
RHAI5 openings and compares all three arms on their common resolved
Service samples and common popup-free turn intervals.

### A shared supplier lost to a Commercial Hub

In the `+12` producer replay, RHAI5 committed Madrid's Commercial Hub
on plot 620 on turn 155. Its placement receipt recorded a score of
68.2, including deductions of 11 for the Farm and 15 for the Flax.
The next material census recorded the loss of the last Base for two
Bakers (619 and 621) and a Tailors (693) when the Hub occupied that
footprint. The Bakers on 619 had an active Service before the removal.
RHAI5 accounted for the tile's improvement and resource. The three
Quarters' dependence on that shared input is the missing cost to
test. The archived turn-145 save precedes the choice and retains the
same producer policy.

A read-only replay from that save reproduced the same Hub, tile and
score. Madrid's queue reported `CanProduceItem` false for the Hub on
turns 152–155. The turn-155 survey saw population 12. Later that turn
RHAI5 recorded population 13 and placed the Hub in the fifth slot.
No CSC Hub guard had been active before the growth. The Flax site had +3 Gold
and +3 private adjacency. Plot 548 was an owned, resource-free +3
Gold alternative. Four neighboring Tundra Hills singled out the Flax
among Madrid's 16 legal Hub footprints for a native terrain deduction.
The original Storekeeper link disappeared from the turn-156 census.

A matched replay activated the existing `−1` Tundra Hills rule only on
the threatened footprint. Native readback fell from +3 to +2 private
adjacency on the Flax and the alternative kept its score. On turn 155,
RHAI5 chose a Theater Square on the resource-free plot 548. The Flax
survived the placement, and its Bakers' Storekeeper remained active on
turns 156–158. That Service was absent from the sample on turn 159.
The recorded replay shows that the guard can change the district choice
and protect the working supplier at the decision.

The reusable guard reproduced the outcome on the same save. It
selected the four-Tundra-Hills rule on turn 145 while the queue was
closed. The native readback on turn 155 was +2 private adjacency on
the Flax, down from +3 in the control. RHAI5 chose the Theater Square
on plot 548. The Flax and working Farm survived through turn 165.
The Mill and Granary both worked through turn 158, and the next
sample showed the Wind Mill pillaged while the Granary and supplier
still worked. The archived endpoint SHA-256 starts with `ee346cf2f682`.

## First working combined candidate

On the original `51226097` opening, leaving RHAI5's planner enabled and
adding Lite's native Quarter site cues to Full produced **331 Service
turns across eight links**. The control and candidate both loaded the
exact same turn-one save and ran through turn 250. The table counts
Services on turns 2–249 and elapsed time on the same 191 popup-free
intervals. Both arms recovered from observer defeat using a verified
autosave and a surviving spectator seat. The candidate resumed at 195.

| Metric | Full + RHAI5 | With Quarter cues |
|---|---:|---:|
| Storekeeper turns | 0 | 212 |
| Innkeeper turns | 0 | 119 |
| Operating links on turn 249 | 0 | 5 |
| Bakers / Tailors founded | 10 / 2 | 48 / 29 |
| Foundations beside owned Base | 4/12 | 73/77 |
| Founded beside already-improved Base | 2 | 37 |
| Foundations at +3 adjacency or higher | 1 | 14 |
| First loss of last Base in the retention cohort | 1/4 | 21/72 |
| Mean elapsed turn | 11.35 s | 17.97 s |
| Maximum elapsed turn | 33.65 s | 62.18 s |

RHAI5 placed all 77 foundations through its direct planner. The extra
cue therefore reaches the planner responsible for placement. Full's
existing CE supply and production guidance stayed enabled. The overlay
does not add Lite's building, Builder or customer guidance modules. On
this same RHAI5 opening the separate Lite arm earned 124 Service turns.

This candidate prioritises supplied sites much more often and produces
working chains. The number of Quarters and the 58% increase in mean
turn time make it a calibration build. At turn 250, three Tailors had
working Base and a Stage 3 host. Two were missing their producer and
one had neither building. No Tailors Service operated.

The [overlay exporter](../../tools/native_ai/late_placement/build_rhai5_full_cues.py)
recreates the tested Lua and SQL byte for byte. The benchmark staged
the SQL at load order `800012`, after CSC's AI connector, and the Lua
gameplay script at `999992`, after Full. The controller restored the
benchmark alias and player settings at closure. The archive is
`csc-rhai5-district-planner-isolation/51226097/dplan-hybrid-quarter-cues-t250`
on Shadow. Its turn-250 save SHA-256 prefix is `d2646d217abf`.

## Repeat benchmark on seed 71226097

Both games completed Small Continents at Online speed through turn 250
with the same six leaders, CSC build and CE binary. The RHAI5 arm used
v5.32. The comparison counts Services on the shared turns 2–249. The
combined game took a verified turn-250 autosave and physical census,
with its last readable Service observation on turn 249.

| Metric | Full | Full + RHAI5 |
|---|---:|---:|
| Storekeeper turns | 2,116 | 0 |
| Innkeeper turns | 293 | 0 |
| Stage Manager turns | 62 | 0 |
| **Total Service turns** | **2,471** | **0** |
| Distinct operating links | 25 | 0 |
| Bakers / Tailors foundations | 20 / 4 | 10 / 4 |
| Foundations beside owned Base | 24/24 | 3/14 |
| Foundations at +3 adjacency or higher | 15 | 2 |
| Foundations on previously backed Full sites | 24 | 1 |
| Foundations attributed to RHAI5's direct planner | — | 14/14 |
| Cities held by the original AI at turn 250 | 46 | 66 |
| Mean elapsed turn on 191 common popup-free intervals | 7.17 s | 14.16 s |
| Maximum on those intervals | 20.68 s | 63.67 s |

Standalone Full had 23 operating links at turn 250, bringing its full
count to 2,494 Service turns. The combined game had one intact Bakers
with a working Base improvement and an adjacent Stage 2 host at turn
250. It had a Mill and still needed the customer building. No intact
Tailors in that game's final census had adjacent Base. All five
original AI players survived in both games.

The two openings shared terrain, features and rivers. The RHAI5
opening had different resources on 23 plots and different starts for
all six leaders. The repeated Service gap describes the two whole
game configurations. The individual placement receipts independently
show which planner selected the Quarter footprints.

Shadow archives are `csc-full-standalone-online-71226097` and
`csc-full-rhai5-repeat-online`. The turn-250 save SHA-256 prefixes are
`4ad1b9caf0a8` and `95539fa31b54`, respectively.

## The placement collision

On Small Continents seed `51226097`, RHAI5 v5.32's Lua district planner
directly placed all 12 CSC Quarter foundations in the combined game.
Only four had owned Base materials. On turn 14 it placed an unsupplied
Bakers at Nidaros on plot 1193 while Full offered plot 1342 at +3. It
also placed an unsupplied Bakers at Tenochtitlan on plot 1324 while Full
offered plots 1397 and 1472 at +3. A native production contract can
still finish a district on a footprint RHAI5 already selected. See the
[foundation and chain audit](benchmark-51226097.md#why-full--rhai5-recorded-zero-service-turns).

RHAI5 registers ordinary population-limited districts in its initial
candidate list and calls `CreateIncompleteDistrict` after its own
comparison. It can also move an unstarted native foundation through a
separate pass. CSC Full updates the native district valuation and relies
on the engine to select the footprint. The direct Lua call avoids the
native comparison that consumes the CSC site value and material penalty.

## Isolation and two-city cue replays

The turn-30 isolation replay used the original turn-one save on seed
`51226097` in both arms. With RHAI5's direct district planner enabled, AI
players placed six Quarter foundations, two beside owned Base. The
replay reproduced the original four turn-14 placements. With the
planner disabled, RHAI5's other data still loaded, and CSC recorded
native score writes. The AI placed zero Quarters by turn 30. Meroë,
Nidaros and Tenochtitlan continued to select units and buildings in this
window. The full planner-disabled replay used the same opening through
turn 250 and recovered from the observer's defeat with a turn-170 save.
It founded one Quarter, a Bakers on turn 197 beside both Base and
Specialty materials. It recorded zero Service turns. The original
planner-enabled run had 12 Quarter foundations and also recorded zero
Service turns. Turning off RHAI5's direct district planner removed the
placement collision but did little to deliver competitive Quarter
investments on this opening.

The first cue replay kept RHAI5's direct planner enabled. It gave
Nidaros and Tenochtitlan a city-specific +3 private river adjacency
for Bakers through turn 20. The native preview rose by three on the
intended river alternatives and the cue cleared on turn 21. RHAI5
changed its preferred purchase to a river plot with nearby Bakers
materials in both cities. Neither bought the plot in that window. Both
placed the same unsupplied foundation as the control on turn 21,
seven turns later. This shows a native preference can change RHAI5's
site comparison and that ownership and cue lifetime affect follow-through.

A second replay held the same cue through turn 50. Nidaros directly
placed its Bakers on the owned, supplied plot 1342 on turn 47, the
same plot Full had backed. Tenochtitlan's preferred unowned plot was
still unpurchased, and it placed the original plot 1324 on turn 24
while the cue was active. A signal can improve a real RHAI placement,
and the better supplied site still has to get through RHAI's land and
wait limits. The next full-game candidate reuses Lite's bounded
Quarter placement cues with AI Full and RHAI5 present, leaving the
other Lite interventions out of this comparison.

1. **Isolate the direct planner.** On the same archived opening and
   with all other RHAI5 and CSC rules held fixed, set the existing
   `RH_DPLAN_ENABLED` parameter to `0` before gameplay initializes.
   Compare the early Nidaros and Tenochtitlan choices. Record candidate
   sites, the native choice or reason it was skipped, foundations and
   which district took the slot. The flag also stops RHAI5 district
   relocation and its district planner's related routines. Use this
   comparison to identify the effect of the component as a whole.
2. **Test a shared site preference.** RHAI5's `RH_DPL.Adj` reads
   `GetAdjacencyYield` for every registered yield. Test a bounded CSC
   private adjacency signal on one legal supported Quarter footprint
   and one mapped customer placement. Compare the exact site ranking,
   actual foundation and any later relocation. Keep the existing
   district's intrinsic adjacency in the comparison. Verify that a
   prospective customer cannot take a last working supplier and that
   the extra signal does not count twice in Full's native path.
3. **Verify follow-through.** If the combined planner can secure the
   sites, trace an eligible Mill or Workshop and its customer building
   through production. Test a separate bounded queue offer only where
   the producer is the remaining link. Count realised Service turns
   and intact supply, with ordinary construction and turn time as
   regression checks.

A cooperative RHAI5 integration could read CSC's site preference and
supplier protection before committing a footprint. The same contract
would have to cover relocation, and its protection must be checked
before removing the original foundation. Excluding CSC types from
RHAI5's initial list alone leaves its relocation pass and the risk that
it fills the last district slot with another project.
