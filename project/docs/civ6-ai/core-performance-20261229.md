# CSC performance and autoplay handoffs, 29 December 2026

**The four passes brought the observed Lite run from 27.30 to 15.42
seconds per clean turn.** Uninterrupted turns fell from 23.41 to 15.15
seconds. Adjacency and population changes account for most of those
savings. The notification change mainly helps when control returns to a
local player.

## Second pass on core gameplay and Lite

**All five runs reproduced their previous results.** Relative to the
notification build, clean turns improved 8–10% for Lite and 12–15% with
guidance off. The gains came from gameplay callbacks. The biggest remaining
cost inside Lite is publishing the selected plan to Civ.

Seconds before → after on the same T220 checkpoints. Each row has eight
matched clean turns, six uninterrupted and two returning to the controller.
Load times measure opening an existing save. Some loads improved, but the
Lite observer run took ten seconds longer to load. Treat the difference
between mean loads of 148.89 and 142.71 seconds as indicative.

| Replay | Mean clean | Slowest clean | Uninterrupted | Load |
|---|---:|---:|---:|---:|
| Stock, observers | 11.74 → 9.99 | 13.04 → 10.70 | 11.56 → 9.80 | 153.52 → 142.56 |
| Stock, clock | 11.79 → 10.36 | 13.13 → 12.20 | 11.48 → 10.28 | 132.53 → 121.95 |
| Stock, alternate notification reader | 10.95 → 9.55 | 12.56 → 10.52 | 10.75 → 9.32 | 130.99 → 122.20 |
| Lite, clock | 16.73 → 15.40 | 20.52 → 19.17 | 16.52 → 15.15 | 163.70 → 152.92 |
| Lite, observers | 17.08 → 15.42 | 21.50 → 19.12 | 16.87 → 15.15 | 163.72 → 173.92 |

Mean inclusive handler seconds per simulated turn across the five replays.
Lite uses just the two runs with guidance enabled.

| Handler | Before | After | Change |
|---|---:|---:|---:|
| District adjacency | 2.496 | 0.993 | −60% |
| Wonder Services | 0.133 | 0.037 | −72% |
| Building art | 0.120 | 0.039 | −67% |
| AI Lite | 0.912 | 1.068 | +17% |

In observed Lite, the adjacency work on player starts fell from 0.572 to
0.038 s per turn, production completion from 0.703 to 0.189, tile changes
from 0.374 to 0.097, research from 0.320 to 0.181 and policy changes from
0.324 to 0.149. Construction stayed at about 0.32 s. Lite's own increase
concentrated in its ten game-turn callbacks, 8.12 → 10.04 seconds total
with observers and 8.51 → 9.67 without. We kept the redundant-write
guards for their simpler mutation trace. The combined comparison cannot
isolate their effect on elapsed time. The saved position, game activity
and machine load all matter when interpreting native property timings.

The three benchmark readers averaged 0.158 seconds per simulated stock
turn and 0.168 for Lite. T230 clock to next controller request ranged
from 4.49 to 5.08 seconds. See [timer scope](#what-the-replay-timers-include)
for the difference between callback, handoff and wall time.

### Validation

The controller reused the archived Grand Eras v31 seed 261226163 saves
and the notification-optimised pin based on `8a806744`. All 883 other
files matched in each 887-file test build. The four replacement scripts
match `abefc395` and `4b07106f` before instrumentation. The pin isolates
these changes from subsequent content edits on main.

- Five identical T230 censuses, both T225 observer censuses and every
  Quarter and Service observation matched their corresponding previous
  runs. The observed Lite game retained all 314 Service link-turns.
- Zero differences across 91,176 checkpoint adjacency property reads,
  the recorded yield totals and 1,384,554 customer payment property reads.
  All 36 live notification refreshes and 160 simulated cache cases agreed.
- Offline checks passed for 345 tests plus 383 policy gameplay/UI cases.
  These include ownership, visibility, stale cleanup, damage, repair,
  iteration order, cue recovery and read-only startup. Live coverage was
  single-player. Two-client synchronization remains a separate test.
- Each game exited normally. The controller restored the 907-file user
  installation and original preferences after each run. Retained logs,
  original saves, manifests and scripts allow another comparison.
  Disposable package trees were removed after verification.

Run [notification_replay_audit.py](../../tools/native_ai/late_placement/notification_replay_audit.py)
with the `Desktop/Codex` directories `csc-notifications-performance-20261229`
and `csc-core-second-pass-20261229`, in that order. Use
[core_replay_results.py](../../tools/native_ai/late_placement/core_replay_results.py)
on each root for all handler timings. The additional validation replay
is under `csc-core-second-pass-20261229-events/liteClock`.

### Where to refresh

The [district writer](../../../Civ%20Supply%20Chains/Lua_UI/Adjacencies/CSC_AdjacencyGameplay.lua)
revisits an empire on that player's turn start, production completion,
research, civics and policy changes. A tile transfer revisits both sides
of the border. Check the last full inventory first. It contains numeric
owners, city IDs, district counts and plot-to-rule mappings. No live city
handle or visibility result survives a callback. The first synchronized
update after loading still runs worldwide. The game-turn refresh, structural
events and unfamiliar rule types retain the full path.

Two failed T224 experiments determined the boundary.

- Limiting `BuildingConstructed` by owner left a Commercial Hub return
  stale at plot 2330 during four callbacks. Keep the world pass here even
  though ordinary `CityProductionCompleted` can use its owner.
- Checking only the acquiring city and neighbouring plots missed 52 initial
  zero values on plot 4024. A distant Apothecaries' Quarter already existed
  before its district event. Comparing city membership and district counts
  across owners catches this transition before the local pass.

In a separate Lite replay, the [per-event comparison](../../tools/native_ai/late_placement/adjacency_event_audit.py)
ran a full evaluation after every narrowed callback. It intercepted proposed
writes, then restored the inventory. All **742 events and 7,503,633 reads**
agreed. Coverage comprised 235 production completions, 190 player starts,
132 tile changes, 93 policy changes, 60 research completions, 25 civics and
seven government changes. The extra scan excludes that run from timings.

Wonder Services now revisit one owner's cities together for ordinary
construction, improvements, civics and player starts. Global sweeps still
handle changes of ownership, removals, first use and game turns. An absent
foreign owner during a scoped visit cannot clear another city's marker.
Building art resolves fixed delivery building indices once. In an exploratory
Lite trace, 7,433 unit operation callbacks produced zero art changes. All nine
changes came through other paths. Keep damage, improvement, production and
turn notifications, including the fallback for delayed SQL effects. The
art trace came from the exploratory build with a separate adjacency audit
error. The final test suite covers supplier and damage changes independently.

### Lite and the native property cost

Lite now avoids redundant writes of unchanged hints, slot hashes, owner
IDs and active flags. It retains the existing review cadence, native
clues, thresholds, tie breaks, save keys and withdrawal order. A diagnostic
instrumented 125 city reviews. Of 1,910 measured city and center writes,
1,907 changed a value. The 666 shared-gate writes took 3.13 seconds
over ten turns. The 305 vocabulary writes took 1.85 seconds. In the
same run 271 Quarter selections took about 0.05 seconds. These nested
timers describe where to look next. That diagnostic used the experimental
bindings below and the earlier border check.

After the final T230 census, the controller wrote a disposable property
12 times with changing values, then 12 times with an identical value,
then cleared it. The game exited without saving. Mean milliseconds per
call on the first city of each of eight majors were as follows.

| Clock run | Center plot, changed | Center plot, repeated | City, changed | City, repeated |
|---|---:|---:|---:|---:|
| Stock | 6.81 | 4.99 | 1.43 | 1.23 |
| Lite | 5.65 | 5.35 | 2.61 | 2.50 |

These figures include the native work triggered by the call. City and
plot properties have different readers. Moving state would require a
migration and capture checks. Saving the codes used to
withdraw obsolete clues cost about 0.049 seconds per simulated turn. Even eliminating that entire component would save little.

### Native modifier capacity

Two disposable SQL builds withheld 237 higher-range bindings from new
City Centers. Existing instances survived reload. At T219 the stock
checkpoint still attached 555 CSC modifiers per center across 88 cities
(48,840 total). Four newly attached centers received 318 each (1,272).
The stock diagnostic averaged 12.16 seconds versus 11.79 and took 142.89
seconds to load versus 132.53. The original population of modifiers was
still present. On the same six new Lite cities, changing a center property
averaged 6.42 ms with fewer bindings versus 6.21 ms with all bindings.
This sample gives no compelling reason to change payouts.

At the current mix of 165 Bakers, 220 Tailors, 160 Apothecaries and
ten shared attachments, eight comparable Quarters would average about
1,463 attachments per City Center, or about 129,000 across 88 centers.
This is a count projection. Runtime depends on which properties and
subjects change. A future design could attach payouts on demand, but must
preserve high-value stacks, cross-city payments and old saves. An old
center retaining an original binding could receive a second payout from
a new writer. Keep the existing SQL until those constraints are addressed.

## Notification refresh

The [notification reader](../../../Civ%20Supply%20Chains/Lua_UI/Notifications_Suk_MCUIS/CSC_UI_Notifications.lua)
in `49b08bd3` performs one live modifier scan per refresh with cities.
Previously each city repeated that scan. The shared Service presentation
reader counts every applicable subject, including multiple sellers with
the same district. Notifications still use the local owner's current
cities and the same saved stack counts. Only resolved display effects
qualify. The index expires at the end of the callback so a repair in the
same turn is visible. No event registration, payout or AI policy changed.

The five T220–230 comparisons use the [population build](#customer-population-returns)
as baseline. Each stock and Lite package changed only the notification
script, including its diagnostic wrapper. The earlier experimental
single-pass control was byte-identical across all 887 files. Seconds
before → after. Handler cost is spread over ten simulated turns, while
the clean mean covers eight matched clock intervals.

| Replay | Handler per turn | Slowest refresh | Mean clean turn | Uninterrupted | T230 clock to next request |
|---|---:|---:|---:|---:|---:|
| Stock, observers | 0.891 → 0.093 | 1.55 → 0.17 | 10.88 → 11.74 | 10.56 → 11.56 | 16.98 → 4.72 |
| Stock, clock | 0.848 → 0.087 | 1.50 → 0.20 | 10.74 → 11.79 | 10.32 → 11.48 | 15.08 → 5.09 |
| Stock, unchanged control | 0.087 → 0.084 | 0.17 → 0.17 | 10.60 → 10.95 | 10.40 → 10.75 | 5.43 → 4.56 |
| Lite, clock | 0.542 → 0.046 | 1.94 → 0.16 | 16.67 → 16.73 | 16.46 → 16.52 | 17.97 → 5.19 |
| Lite, observers | 0.594 → 0.067 | 2.09 → 0.35 | 17.22 → 17.08 | 17.08 → 16.87 | 15.40 → 4.90 |

Notification time fell 89–92% at identical call counts (seven stock,
six Lite). In Lite the three timed refreshes with a local player occurred
after the T225 and T230 clock markers. The other three had no local
player. At T225 the delay to the controller's profile request fell from
14.21–14.37 to 4.41–4.66 seconds in Lite. Both handoff measurements
include polling, native work and other UI activity. They do not measure
how soon a human could click. Ordinary Lite turns were essentially flat.
The stock runs took 0.86–1.05 seconds longer per clean turn, including
16–18% more time in unchanged adjacency code. The control also slowed
by 0.35 seconds. These runs establish a faster refresh but leave the
overall stock slowdown unexplained.

### Notification and gameplay checks

- The [replay audit](../../tools/native_ai/late_placement/notification_replay_audit.py)
  compared all 36 live callbacks, including load, in the four updated
  runs. The reference queried subjects again for the active attachments
  after each timed call. It had no access to the real sender or writer.
  Stack maps, payloads and cache writes agreed. No local stack changed,
  so there were no natural messages or writes. The Lite local player
  retained two stacks through both handoffs.
- After each T230 census the audit independently enumerated registered
  modifiers. It exercised five prior-cache states for each of eight
  players, with zero differences in 160 comparisons. Each Lite replay
  produced 31 first appearances, zero repeats on hashed reload, 31 gains,
  31 decreases and 83 simulated removals. A gain from zero counts as a
  first appearance. Stock had no active effects and tested 79 removals
  per replay. These are dry runs using actual cities and localized text.
  Only the ordinary live path can display alerts. Visual rendering was
  outside this check.
- Offline tests checked signed amounts, plural counts, coordinates, all
  four message types, owner collisions, multiple sellers, capture and a
  single traversal of 10,000 definitions. The ownership validator now
  checks the subscription to the full adjacency refresh across event
  groups. It previously inspected only the first group.
- All five endpoint censuses, both observed T225 censuses and the recorded
  Service histories matched, including 314 Lite Service link-turns.
  Adjacency checks matched and 1,384,554 payout checks found no stale
  properties. All five sessions restored the same 899-file user package
  and preferences. The first run's console could not print a reply
  terminator after the final audit. Its saved clocks and verified exit
  receipts were intact and were processed offline.

Run `notification_replay_audit.py` with the local
`Desktop/Codex/csc-returns-performance-20261229` and
`Desktop/Codex/csc-notifications-performance-20261229` directories, in that
order. The temporary profiling and comparison code stays out of the mod.

## Customer population returns

The [new listener](../../../Civ%20Supply%20Chains/Lua_UI/CustomerPopulationReturns/CSC_CustomerPopulationReturns.lua)
in `f9da2592` was the only file changed in each of the three 887-file
diagnostic packages. The baseline already included the adjacency update.
All five replays used the same T220 saves, Grand Eras v31, seed 261226163,
timers, observer settings and run order. Each comparison uses eight clean
intervals including six uninterrupted intervals. Seconds before → after.

| Replay | Population returns per turn | Mean clean turn | Uninterrupted | T220 load |
|---|---:|---:|---:|---:|
| Stock, observers | 0.859 → 0.097 | 11.66 → 10.88 | 11.32 → 10.56 | 142 → 133 |
| Stock, clock | 0.835 → 0.093 | 11.21 → 10.74 | 10.92 → 10.32 | 133 → 131 |
| Stock, single-pass notifications | 0.853 → 0.097 | 11.25 → 10.60 | 11.08 → 10.40 | 122 → 131 |
| Lite, clock | 1.116 → 0.167 | 17.64 → 16.67 | 17.35 → 16.46 | 163 → 166 |
| Lite, observers | 1.159 → 0.185 | 18.13 → 17.22 | 17.88 → 17.08 | 184 → 174 |

The average across all 40 matched intervals fell from 13.97 to 13.22
seconds. Reload times moved in both directions. The evidence supports a
turn-time improvement on this late-game map. Fresh game loads and live
two-client sessions were outside the replay.

### Why the change works

Stage 3 and Stage 4 both require a common owner. A new customer building
can affect sellers in several neighbouring cities. Ordinary player, city,
building and district events now recompute the affected owner's cities.
The first synchronized refresh, game turn starts, city lifecycle events,
building and district removals and ambiguous owners still reconcile all
living players. Every city in scope publishes zeroes for lost exchanges.
Transactions without a working seller skip the customer lookup. The
listener sorts the fixed property names once and city keys once per pass.
No live city or payout state is cached between calls.

Neon recommended owner scoping, indexing active transactions and sampling
mid-turn. We kept full reconciliation for transfers and removals to cover
both owners even if an event omits an identity. We retained the original
event subscriptions and avoided object-type filtering. Callback counts
matched exactly for every event type, totalling 1,115 per stock replay
and 1,220 per Lite replay. Rounding, bit encoding and SQL are unchanged.

### Payout and gameplay checks

- The [read-only reference](../../tools/transactions/population_replay_audit.py)
  uses the pinned original full-world calculation. It substitutes comparisons
  for writes, checking both city and centre plot, including every bit even
  when the raw amount matches. Across 20 samples there were **zero mismatches
  in 1,384,554 property reads**. Each run checked a building change and a
  population change at T220 and T225, plus paused snapshots at T225 and
  T230. The T225 event check can occur before the UI turn clock and add work
  to the incoming handoff. The reference checks run outside the timed handler.
- The Lite T230 checks covered 94 cities, 43 nonzero Stage 3 rate entries
  and 11 nonzero Stage 4 stack entries. Stock covered 91 cities, eight rates
  and six stacks. These are output properties, not counts of Services.
- Every T230 census, both recorded T225 censuses, adjacency audits including
  native yield totals, Quarter observations and all 314 Lite Service link-turns
  matched. The comparison covers the original observed fields and the sampled
  payouts. The normal gameplay listener does not contain the reference checks.
- 63 offline tests passed across the registered transactions, Stage 3 and 4
  contracts, Fashion House, multiplayer hardening and four new
  [event tests](../../tools/transactions/test_population_events.py).
  They include sparse owners, unique replacements, ownership transfers,
  damage, repair and clearing the last seller.

Run [compare_population_replays.py](../../tools/native_ai/late_placement/compare_population_replays.py)
with `csc-adjacency-performance-20261229` and `csc-returns-performance-20261229`
under `Desktop/Codex`. Each session restored the original 899-file installation
and preferences. The new listener is in source for the next normal build.

## After the adjacency optimisation

The [implementation](../../../Civ%20Supply%20Chains/Lua_UI/Adjacencies/CSC_AdjacencyGameplay.lua)
in `3f712604` was the only file changed across the 887 files of each
diagnostic package. The controller also ran a read-only audit outside the
timed turns. Same T220 saves, seed, binary, Grand Eras v31, roster,
observer settings and run order as below. Each pair matched all eight
clean intervals. Times are seconds, original → local update.

| Replay | Adjacency per turn | Mean clean turn | Uninterrupted | T220 load |
|---|---:|---:|---:|---:|
| Stock, observers | 9.41 → 1.89 | 17.48 → 11.66 | 13.77 → 11.32 | 174 → 142 |
| Stock, clock | 9.42 → 1.87 | 17.24 → 11.21 | 13.47 → 10.92 | 176 → 133 |
| Stock, single-pass notifications | 11.38 → 1.94 | 20.31 → 11.25 | 16.57 → 11.08 | 164 → 122 |
| Lite, clock | 14.57 → 2.88 | 31.39 → 17.64 | 27.61 → 17.35 | 269 → 163 |
| Lite, observers | 13.31 → 3.05 | 27.30 → 18.13 | 23.41 → 17.88 | 260 → 184 |

With observers enabled the mean turn ending in a handoff fell from 28.62
to 12.66 seconds for stock and 38.99 to 18.87 for Lite. Resource callbacks
fell from 4.028 to 0.008 seconds per simulated turn in stock and from
5.240 to 0.010 in Lite. The Lite readers themselves took 0.162 seconds.
Uninterrupted intervals are a better guide to normal turn speed. Reload
times also varied with content configuration and host load, including the
art deployment in the original Lite clock run. These are short late-game
replays on one seed. They do not measure fresh starts or a two-client game.

### Gameplay checks

- The complete T230 census matched the original in every pair, including
  city population, production, food surplus, treasury, Quarters, materials
  and buildings. Both observed runs matched their T225 census as well.
  Their Quarter watcher records, including supplier losses, were identical.
- All 314 recorded Lite Service link-turns matched by turn, owner, stage,
  producer and recipient. Bakers contributed 194, Tailors 50 and
  Apothecaries 70. Both stock observation windows had zero.
- The [read-only audit](../../tools/adjacencies/replay_audit.lua) visited
  every major district with a rule at T225 and T230. It recomputed the
  values with the unchanged full evaluator and intercepted would-be writes
  on a proxy. **Zero corrections** across 3,149 district visits, 9,040
  rule evaluations and 91,176 property reads. Native yield sums for the
  six standard yields also agreed across optimised repeats of each save
  (stock 518 then 542, Lite 740 then 763). The original runs lacked this
  last measurement. The independent before/after evidence comes from
  census and observer records.
- Five new offline tests check local vs full resolution, wrap, shared
  deposits, minor civilisations, missing coordinates, completion, capture,
  pillage, removal, guard recovery and broader rules. The policy suite
  passed 383 gameplay/UI cases, plus 10 local Mill, 12 multiplayer
  hardening and one policy cache test. Actual Lua 5.1 policy fixtures
  now import large modifier tables directly to avoid compiler limits.

### Scope and remaining work

Neon recommended classifying source dependencies, narrowing tile updates
and retaining global reconciliation. We kept progress checks even for
incomplete foundations because neighbouring districts can already see
them. Lifecycle and ownership changes retain a full sweep. Wider or
unrecognised rule sets use the original full scans. No persistent geometry
cache or notification change was needed. Production completion and
player-turn reconciliation still cost time and guard against missed changes.
The [integration notes](../integrations/csc-adjacencies.md) describe the
fallbacks. Further work should measure these boundaries separately.

Run [compare_adjacency_replays.py](../../tools/native_ai/late_placement/compare_adjacency_replays.py)
with the original and optimised roots under `Desktop/Codex`, respectively
`csc-core-performance-20261229` and `csc-adjacency-performance-20261229`.
It checks the five protocols, common intervals, audits and per-run outcomes.
Every session restored the same original 899-file user installation and
mod preferences. The new listener is in source for the next normal build.

## Original five replays of T220–230

Times are seconds. Each row has eight clean intervals, six uninterrupted
and two returning to the human seat. Load measures reloading the T220 save.

| Replay in run order | Load | Clean mean | Uninterrupted | Into a return | Worst |
|---|---:|---:|---:|---:|---:|
| Stock, observers | 173.8 | 17.48 | 13.77 | 28.62 | 31.93 |
| Stock, clock only | 175.9 | 17.24 | 13.47 | 28.55 | 31.79 |
| Stock, clock and single-pass notifications | 163.9 | 20.31 | 16.57 | 31.54 | 33.66 |
| Lite, clock only, concurrent art deployment | 268.6 | 31.39 | 27.61 | 42.73 | 52.26 |
| Lite, observers | 259.5 | 27.30 | 23.41 | 38.99 | 47.00 |

At T230 all 317 shared stock records matched across three runs and all
604 shared Lite records matched across two. The seven AI seats had 68
cities and 54 placed Quarters in stock, 72 cities and 69 placed Quarters
in Lite. Each profile was replayed from its own developed world.

### Direct time inside handlers per simulated turn

| Handler | Stock, observers | Stock, clock | Stock, one pass | Lite, clock | Lite, observers |
|---|---:|---:|---:|---:|---:|
| Adjacency, all events | 9.412 | 9.423 | 11.378 | 14.569 | 13.305 |
| Of which resource events | 4.028 | 4.112 | 4.889 | 5.734 | 5.240 |
| Customer population returns | 0.870 | 0.858 | 1.050 | 1.278 | 1.202 |
| Local notification refresh | 0.898 | 0.851 | 0.105 | 0.522 | 0.499 |
| Named Lite handlers | — | — | — | 1.449 | 1.060 |
| Extra benchmark readers | 0.135 | — | — | — | 0.197 |

**Instrumentation.** The ten Service scans took 1.275 seconds in stock
and 1.835 in Lite. The Quarter watcher and T225 census together took
another 0.075 and 0.139 seconds over the whole window. The stock replay
with observers averaged 0.24 seconds longer. The Lite replay with
observers ran 4.09 seconds faster, including faster execution of identical
gameplay handlers. For estimating recorder overhead, the direct timings
are more useful than subtracting two noisy runs. The recurring handoff
spike persists with the readers removed.

**Notifications.** In seven calls the single-pass reader reduced time
from 8.507 to 1.054 seconds (88%). The slowest call fell from 1.529 to
0.231 seconds. Total turn time rose by 3.07 seconds. Unchanged adjacency
and customer returns also took 21–22% longer despite identical callback
counts. The [follow-up](#notification-refresh) separates notification
cost from the post-clock handoff and checks message content.

**Lite.** The regular turn-start review used 0.978–1.361 seconds per
turn. This is most of the measured Lite Lua time. Further investigation
of native modifier evaluation and empire size would be needed to allocate
the rest of the difference between the two developed games.

**Adjacency.** Over ten turns the stock and Lite replays received 2,066
and 2,032 resource events respectively. Both five-turn blocks showed
the burst in stock (1,039 and 1,027). Across the two observer runs,
feature changes alone cost 0.98 and 1.40 seconds per turn, district
progress 1.14 and 1.32, and building events 0.96 and 1.51. By contrast
the existing unit filter handled over 4,600 callbacks in each replay
in roughly 0.015 seconds per turn. The five-turn aggregates cannot
locate individual resource events within a handoff.

## Full-game context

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

## Why a resource event costs so much

[CSC_AdjacencyGameplay.lua](../../../Civ%20Supply%20Chains/Lua_UI/Adjacencies/CSC_AdjacencyGameplay.lua)
registers the same refresh function for resource changes, feature changes,
district progress, building changes and many other events. It discards the
event's coordinates. Each refresh walks every major player's cities, finds
and sorts qualifying districts, evaluates their rules, then checks the
previous list for stale properties. The recursion guard prevents nested
refreshes. Consecutive events still pay for separate passes.

The loaded `CSC_AdjacencyRules` table was identical in the two profiles.
Of 72 rules, 62 read adjacent districts, six read adjacent resources, three
read river crossings and one reads the terrain of the district tile.
All six resource rules serve the three Quarters. No rule explicitly reads
a feature, improvement or route. An event count describes what Civ sent
to Lua. It does not count actual deposits destroyed or real losses to
the economy.

**Original optimisation proposal, tested above.** Check the loaded rule dependencies before
dispatching an event. For a resource change with valid coordinates, update
the affected neighbouring Quarters' resource rules. Preserve visibility,
ownership and cross-city checks. Skip unrelated feature, improvement and
route events only after checking coincident changes to other inputs.
Keep a deterministic full reconciliation for ambiguous events, ownership
changes, stale properties and rules with wider scope. Test a resource
reveal, harvest, district replacement, capture and reload against the
original property values and yields. A local visibility event must never
be the authority for a multiplayer gameplay write.

## Original candidates and offline evidence

1. **Local notifications.** The shipped [notification refresh](../../../Civ%20Supply%20Chains/Lua_UI/Notifications_Suk_MCUIS/CSC_UI_Notifications.lua) runs on local turn begin and local infrastructure changes. It asks for every live modifier and its definition separately for each local city. The [Service presentation reader](../../../Civ%20Supply%20Chains/Lua_UI/Notifications_Suk_MCUIS/CSC_ServicePresentation.lua) already groups subjects by owner, city and effect in one pass. In an offline 10-city fixture with 10,000 synthetic modifier IDs the existing handler read 100,000 definitions. A diagnostic copy using that reader read 10,000 and passed the saved-cache and two Wonder notification tests. Keep the index local to one refresh so pillage, removal and capture stay current.
2. **Customer returns.** [The population handler](../../../Civ%20Supply%20Chains/Lua_UI/CustomerPopulationReturns/CSC_CustomerPopulationReturns.lua) rebuilds the entire world on a city event and at each player start, plus the game turn start. With the local gameplay catalogue and 80 synthetic cities, one unchanged city refresh made 3,360 property reads, 1,131 building checks, 824 district checks and 264 sorts with zero property writes. This is a work count from a separate fixture. Cache the ordered catalogue keys and sort the city list once per pass first. Both ordinary exchange stages require a common owner, so a later owner-level refresh is worth testing with cross-city, capture and removal cases.
3. **Other callbacks.** Wonder reconciliation visits every city and venue. Art callbacks refresh a player's cities on unit operations and production events. Trade snapshots also depend on local player availability.

## What Civ attached during loading

The T220 loads show 88 City Centers including minor civilisations. Each
had 555 CSC modifier instances. Of those, 165 encode Stage 3 rates,
260 encode Stage 4 stacks, 120 support trade and ten support adjacency.
That is 48,840 attachments, including 37,400 for those two transaction
families alone. The stock load had 62,804 distinct modifier IDs and both
Lite loads had 68,184, including 3,787 with the `CSC_AI_` prefix.

These are distinct IDs on `Attaching Modifier` lines through T219 in
`GameEffects.log`, joined to `DistrictModifiers` and
`CSC_BuildingTransactionBindings` in the loaded gameplay database.
They include inactive instances. They explain why repeated UI scans
are expensive. Their share of native processing time remains unknown.

## What the replay timers include

The Service observer walks the global modifier list once each turn. The Quarter watcher scans districts and adjacent suppliers. The full census runs every 25 turns. [Older diagnostic replays](standalone-lite-investment-matrix.md) measured the Service observer alone at 0.125–0.134 seconds per turn on a different build and map. The December 28 runs had no per-observer timer. Their aggregate logs cannot isolate these callbacks.

Each profile used its own archived T220 checkpoint of seed 261226163
on CSC `8a806744` with Grand Eras v31, Standard Continents, eight seats,
Online speed. Stock means CSC with guidance disabled. Stock ran with
the observers first, then without. Lite ran in the opposite order.
The extra stock run changed just the notification reader in a diagnostic
copy with observers disabled. Every run used the game controller, popup
clock, two five-turn blocks, the same handler timers and a final census
after reaching T230. The source save hashes start with `13a88140321a`
for stock and `c2dddd7c3436` for Lite.

Wall times use matching clean T to T+1 intervals. Handler timings use
the full ten simulated turns, including transitions into and out of
autoplay. The diagnostic wrappers measure elapsed time inside named
handlers using `Automation.GetTime` and dump totals at T225 and T230.
These inclusive measurements can overlap. They exclude the time spent
appending samples and omit anonymous listeners and subsequent native AI
work. The reader totals cover the Service scan, Quarter watcher and
periodic T225 census. Shared clock, logging and controller overhead
remain in both runs. Dividing a callback mean by a clean turn mean
would mix different sets of turns.

The fourth run received six updated lantern art packages while loading.
The guard caught this on exit. All Lua, SQL and other files matched
the pin. The original build and the six new art files were preserved
and verified against the separate art deployment manifest. The final
run used the clean pinned packages again. Treat the Lite wall-time
comparison as indicative, especially the load times.

## Reproduction

Use [handoff_timing.py](../../tools/native_ai/late_placement/handoff_timing.py) with the two session directories for each pair. The script reads only the original `measured.json` files. Supply `--first 201` for late Online turns, or `--last 499` for Standard. The local roots are `Desktop/Codex/csc-ge-online-20261228` and `Desktop/Codex/csc-standalone-standard-20261226`. The latter retains both segments under `261226179/lite` and `261226179/lite-resumed`. Use raw clocks for the overlapping T377–387 comparison.

Run [core_replay_results.py](../../tools/native_ai/late_placement/core_replay_results.py)
with the local `Desktop/Codex/csc-core-performance-20261229` directory as
its argument. It checks save identity, game and restoration receipts,
timing coverage and endpoint row counts. The optional Quarter watcher
adds one calculated ADJACENCY row per Quarter. The script retains the
full hashes and compares every shared field separately. The diagnostic
packages and the single-pass experiment are separate from shipping CSC.
