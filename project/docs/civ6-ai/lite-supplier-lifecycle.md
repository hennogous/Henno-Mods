# Keeping a Quarter supplied in AI Lite

## A shared Farm stayed down for 88 turns

13 December 2026. On the fixed three-Quarter control for 131226127,
the Flax Farm at 1172 served Bakers 1171 and 1099 plus Tailors 1098.
The Pasture at 1100 gave Bakers 1099 a second input. Both improvements
were pillaged on T163. Two Storekeepers went offline together and
neither resumed by T250. Kawa reserved the Cattle for the Terracotta
Army on T163, began it on T167 and cancelled it on T171. St Basil's
Cathedral used the same plot on T179. The Farm became the only way
to restore all three suppliers with one job.

| Meroë Farm reservation | Job value | Next recorded step |
|---|---:|---|
| T168 | 317 | Builder request accepted after failed worker search |
| T178 | 317 | Same |
| T206 | 219 | Found a Builder, movement running |
| T226 | 322 | Found a Builder, movement running |
| T228 | 321 | Found a Builder, movement running |
| T240 | 567 | Builder request accepted after failed worker search |

Use the compressed Builder competition log alongside the reservations.
The T168 request became contract 3720. Meroë chose military units in
the following turns. The native strategy queried Lite's positive Builder
preference every turn from T160 through T200. From T190 the player also
made Builder purchases. The Farm still read inactive at every census
from T175 through T250.

The [worker replay](../../tools/native_ai/late_placement/lite_job_edges.py)
starts on T175, after pillage and before the second failed search. It
changes the Units weight from 10 to 60 while the same demand condition
holds. This diagnostic tests recruitment separately from the value
of a Farm job. Check worker positions, occupancy, charges, actual
repair and Service recovery before adopting a higher preference.

**Matched outcome.** Both arms queried the active preference on all
19 turns from T175 through T193. Both selected a Farm job at 317 on
T178. Two charged Builders were in the empire then. Neither became
available to this job. On T179 the Commercial Hub tree reserved the
same tile and on T181 a Wonder tree also reserved it. Both replays
showed zero charged Builders at the T180–189 boundaries. Heh selected
a Builder on T181 and the player issued two Builder purchases on T189
in both games. Neither arm restored the Flax Farm by T194. Both
recorded 145 Service turns. Keep the ordinary Builder weight at 10.
When diagnosing a repair, follow competing reservations on the same
plot and which job the next Builder actually receives.

## When a Builder and a district claim the same input

The Workshop `closeTrade` controls contain four deposits where a Builder
harvest and a district placement happened on the same turn. Together
they cost eight Quarters their last Base. None was operating a Service
on the preceding turn. The two actions need separate treatment.

| Seed | City and supplier | Builder job | District event | Quarters affected |
|---|---|---|---|---:|
| 51226097 | Madrid 620 | Monastery | Theater Square founded T159 | 3 |
| 81226097 | Kerma 648 | Solar Farm | Hub moved T176 | 1 |
| 81226097 | Valencia 2808 | Mission | Hub moved T143 | 3 |
| 81226097 | Forres 3012 | Solar Farm | Hub founded T194 | 1 |

Valencia first founded its Hub at 2954 on T125. The Farm on 2808
disappeared by T142. On T143 the Builder tree recorded a Mission worth
3,356, reserved (70,37) and cleared with unit 11206661. The harvest
event identifies that unit and plot. Workshop also logged a successful
`Rejoin` move on T143, scoring the existing Hub at 29.2 and the
destination at 63.0. On T144 the supplier census showed the Hub where
Flax had fed Bakers 2734 and Tailors 2735 and 2883. Protecting only
the initial placement would miss both later decisions.

The [loss reader](../../tools/native_ai/late_placement/service_proxy_results.py)
keeps the previous first-loss categories and adds two fields.
`rhai5_relocation` matches successful K230, K238, K246 or K247 moves by
destination, type, player and turn. `harvests_at_district_losses` joins
the separate operation to the Builder job and counts each physical
clearance once. Keep the two measures separate from K243 foundations
and harvests on plots left without a district.

## Can native valuation protect suppliers with Workshop enabled?

**12 December 2026. Problems 2.2, 3.2 and 13.3.** Workshop does not
place every Spaceport itself. On 101226097 with `exchange2`, Napata,
Iken and Skedsmo had native Spaceport contracts selected on T214, T220
and T223. The district observer recorded the corresponding foundations
on 1857, 2672 and 1053. Each replaced the final working Base for a
Quarter. Skedsmo had an operating Service the previous turn. No matching
Workshop placement was logged for the three. On 81226097 in the earlier
`closeTrade` build, the T157 Spaceport on 1309 did have a direct
Workshop record. Its separate NoSlot calculation uses the value of the
tile and reserved sites, without the ordinary district adjacency sum.

### Stirling kept the Wheat because Edinburgh won Big Ben

The [Workshop supplier experiment](../../tools/native_ai/late_placement/lite_workshop_retention.py)
replayed T125–145 on 81226097 with `exchange12` and `input6`. The latter
switched the private yield on mapped Base improvement rules from native
weight one to six. Both loaded databases showed the same improvement
families, district edges, raw amounts and tiles required. This leaves
Workshop's raw adjacency input intact.

The first four differences among 361 matched city production submissions
through T128 were all increases for Tailors. Hyderabad went from 6,600 to
6,709 and Roxburgh from 11,766 to 11,892 on T125. Faras went from 16,850
to 17,415 and Bilbao from 21,019 to 21,182 on T126. The first queue
differences came on T129. A higher weight on improvements also changes
the native incentive to build the adjacent Quarter.

On T142 Stirling had two legal sites in both games, its last Wheat Farm
at 2713 and a resource-free alternative at 2861. Both showed zero private
yield in the Wonder preview. In the control Edinburgh and Stirling
finished Banks on T142 and submitted Big Ben at 108,838 and 110,319.
Stirling selected it on T143 and covered the Wheat by T144. With
`input6`, Edinburgh finished its Bank on T140, selected Big Ben on T141
and completed it on T143. Stirling never submitted the Wonder.

| T126–144, 19 common samples | Storekeeper | Innkeeper | Sacristan | Total |
|---|---:|---:|---:|---:|
| exchange12 | 141 | 75 | 8 | 224 |
| input6 | 135 | 78 | 10 | 223 |

Keep the broader weight change experimental. It moved the Wonder to
another city and left total Service output effectively unchanged. A
local protection test needs Stirling to select Big Ben in both games.

## What broke the standalone layouts on 101226097?

**12 December 2026. Problems 2.2, 3.1 and 13.3.** `layoutfit1` finished
only 2 links active versus 9 for `lifecycle1`. Its biggest shortfall was
keeping Storekeepers active. Keep `lifecycle1` as the standalone benchmark.
These are three versions of Lite on the same saved opening, through T250
with 249 common Service readings and 189 common popup-free turn intervals.

| Metric | Earlier Lite | lifecycle1 | layoutfit1 |
|---|---:|---:|---:|
| Storekeeper | 953 | 1,207 | 613 |
| Innkeeper | 139 | 24 | 48 |
| Sacristan | 140 | 291 | 207 |
| Stage Manager | 0 | 20 | 0 |
| Total / beyond Storekeeper | 1,232 / 279 | 1,542 / 335 | 868 / 255 |
| Quarters founded | 42 | 36 | 42 |
| Completed by T250 among foundations through T200 | 37/37 | 30/30 | 30/31 |
| First loss of final Base among initially supplied | 16/33 | 9/28 | 22/29 |
| Storekeeper links active at T250 | 5 | 7 | 1 |
| T250 AI cities / population | 45 / 517 | 53 / 581 | 52 / 635 |
| T250 Production / net Gold per turn | 1,608 / 835 | 1,719 / 219 | 1,975 / 1,215 |
| Mean / max seconds | 6.55 / 17.54 | 6.94 / 21.68 | 7.41 / 25.00 |

Five Storekeepers running the turn before their last Base disappeared
stayed down through T250. An Aqueduct took plot 2524 on T121. A Wonder
covered Wheat 2675 on T159, breaking both 2674 and 2676. A Theater took
2409 on T171 and an Entertainment Complex took 679 on T233. The T159
loss also coincided with a third link ending. Those six inactive spans
total 504 link-turns. Additional interruptions could have followed even
if the Farms survived. The economy grew and 30 of 31 earlier foundations
finished, so raising general construction interest misses this failure.

### Meroë kept three Services when Broadway lost

On 12 December the [matched replay](../../tools/native_ai/late_placement/lite_supplier_retention.py)
started both arms at T150 on save `870e70eae8`. Broadway had one observed
legal site, Wheat Farm 2675. Two Bakers shared that last working Base.
The [trial](../../tools/native_ai/late_placement/lite_supplier_retention.sql)
added two private points per matching adjacent Quarter after its Stage 2
Service civic. The plot's private yield read zero at T150 in both runs.
The native contract showed the difference.

| Meroë | layoutfit1 | retention2 |
| --- | ---: | ---: |
| Broadway contract 3588 on T153 | 773 | 729 |
| T158 selection | Broadway | Field Cannon |
| Farm on T159 | Replaced, 33.6 Production into Broadway | Intact |
| T151–166 Storekeeper turns across the map | 89 | 105 |
| Innkeeper | 8 | 16 |
| Sacristan | 32 | 32 |
| Total | 129 | 153 |

With the rule, the city chose a Commercial Hub on T162 and the Farm
lasted through T166. Each of the 24 additional turns came from a link
using that plot. Bakers 2674 kept the Innkeeper at 2673 and Storekeeper
at 2747. Bakers 2676 kept the Storekeeper at 2602.

`exchange11` adopts the tested rule for standalone Lite. Measure full-game
costs because Civ matches improvement types and can also protect a Farm
that supplies nothing. The Workshop planner reads positive improvement
edges even before civic eligibility, so it gets no additional rule.
See [AI-N184](https://github.com/hennogous/civ6-ai/blob/2bb7134/references/engine/findings.md#ai-n184).

## What follows renewed interest in a Workshop foundation?

**12 December 2026. Problems 1.6 and 14.** Across the three completed
Workshop development maps, Civ queried the requested district preference
for every player and Quarter type in the cohort below. The largest loss
occurred before a fresh city submission. Seven of the ten early starts
under `lifecycle1` already had a recorded submission before renewal.

| Version | First renewals | No submission by T+11 | First production by T+11 | By T+24 | Completed by T+34 |
|---|---:|---:|---:|---:|---:|
| lifecycle1, 51226097 | 19 | 10 | 3 | 7 | 8 |
| lifecycle1, 81226097 | 12 | 4 | 4 | 8 | 8 |
| lifecycle1, 101226097 | 22 | 14 | 3 | 10 | 11 |
| lifecycle1 pooled | 53 | 28 | 10 | 25 | 27 |
| closeTrade pooled | 47 | 27 | 10 | 20 | 24 |

Among the 43 shared-build foundations that waited beyond the first
12-turn preference window or disappeared, 39 cities put Production
elsewhere on at least ten distinct turns. Seventeen spent some Production
on Builders and eight on Settlers. Five windows ended early through
release or loss. Keep these in the denominator because preserving the
original foundation is part of the task.

The [installed evaluator](https://github.com/hennogous/civ6-ai/blob/f040f1f/references/engine/findings.md#ai-n009)
allows an unfinished district to benefit from the positive preference
at its own plot. The multiplier is 1.5 on the site component. Increasing
the numeric value of an already positive Districts entry cannot raise
that multiplier. Test the separate [future producer forecast](#what-actually-won-the-next-slot)
on zero-progress investments. Keep an eye on deferred expansion and
Builders as well as district starts.

Run `lite_resume_results.py` with the three arm directories. It joins
physical Workshop foundations by T200 and their first recorded renewal
by T215 before first Production and completion. It excludes ambiguous
city names, clips at replacement, transfer or K232 release, and counts
positive Production from the native queue across save segments. T is
the first renewal. A type query is player-wide. The table follows the
original city and plot through subsequent choices.

## Stage 3 building comparison on Workshop 101226097

On the same Small Continents Online opening through T250, adding the two
Stage 3 forecasts to `layoutfit1` improved Innkeeper by 56 turns. It also
lost 30 Dockmaster and seven Storekeeper turns. The net gain of 19 left
397 turns to recover against the earlier paired treatment. Check how
many supplied sites actually acquire an adjacent customer before raising
the building preference again.

| Version | Storekeeper | Innkeeper | Sacristan | Dockmaster | Total | Mean popup-free seconds |
|---|---:|---:|---:|---:|---:|---:|
| closeTrade | 634 | 208 | 96 | 0 | 938 | 7.87 |
| lifecycle1 | 762 | 39 | 0 | 0 | 801 | 8.50 |
| layoutfit1 | 402 | 90 | 0 | 30 | 522 | 7.52 |
| layouttrade1 | 395 | 146 | 0 | 0 | 541 | 7.23 |

Source is the controller's `101226097/stage3-building-comparison.json`
with 249 common Service samples and 193 common popup-free turns. The
timings include the empires that developed under each policy.

## Where the chain breaks

The shared standalone build on 51226097 lost the final Base at 17/31
supplied foundations. Thirteen losses followed district or Wonder
placement. In Tlacopan the stock planner submitted an Industrial Zone
on turn 132 and selected it on 133. It covered working Flax on plot
1499 and interrupted the neighboring Tailors' active Service. Two other
ordinary district placements removed four Quarters' last inputs between
them, because each deposit supplied two Quarters.

Redundant supply can help where the map offers it. Of the 17 lost
foundations, three had two mapped Base deposits around their footprint
on the opening map. Five others had an empty passable alternative
beside the same eventual lost supplier and a second Base. This is
geographic potential before ownership, earlier construction and the
value of adjacent customers. Protection at the later district decision
can also help single-deposit sites without an alternative layout.

Across three last-building Workshop games, 8 of 13 Quarters founded
with multiple Base deposits opened a Service in their first 100 turns,
compared with 25 of 122 founded with one. Two of 13 lost their last
Base in that window, compared with 43 of 122. Earlier standalone saw
3 of 9 and 20 of 61 open a Service, with supplier losses in 1 of 9 and
26 of 61. Each Quarter here had a full 100 turns of follow-up. Redundancy
is worth favouring when the map offers it. Single-Base sites still
accounted for most Service openings in both profiles.

The next standalone replay covers turns 125–135 at Tlacopan. Both arms
prepare customer investment. The treatment also lets an ordinary
district's one-point supplier deduction cover inferior alternatives if
an owned, resource-free, equally good or better site stays clear in all
six ordinary yields. Each native preview is read at most once per site
and district during this fallback. Standalone can prepare it just before
a population slot opens. The [matched replay](../../tools/native_ai/late_placement/lite_supplier_choice.py)
records legal alternatives, ordinary and private adjacency, the actual
foundation, supplier state and Service turns. The change to play remains
an open experiment.

### What happened after an operating link broke

Follow the same original AI owner, producer, customer and Service on
successive turns. An unreadable or missing observation ends follow-up.
The ten-turn denominator includes breaks observed through day ten and
those that returned sooner. The first-Base-loss column matches the
producer's recorded loss of its last Base within one turn of the break.

| Completed games | Breaks | Same link resumed | Resumed within ten turns | Breaks coinciding with last Base loss | Inactive link-turns following those Base losses / all observed inactive link-turns |
|---|---:|---:|---:|---:|---:|
| Shared standalone, 51226097 | 11 | 2 | 1/11 | 6 | 445/575 |
| Earlier standalone, three seeds | 27 | 6 | 3/21 | 7 | 613/1,472 |
| Workshop with stronger final-building incentive, three seeds | 54 | 6 | 4/46 | 11 | 754/2,329 |
| Full, 51226097 | 1 | 1 | 1/1 | 0 | 0/6 |

None of the matched last-Base losses had a subsequent observed return
of that same link. The missing turns give the scale of the opportunity.
The rest of the chain can suffer new damage later.

The first scheduled physical census during each outage narrows the next
repair experiment. In shared standalone, ten breaks lasted to a census:
seven had no Base left, two had Base but no working supplier and one
had a damaged producer. In the Workshop trial, 50 breaks lasted to a
census. Thirteen had no Base left. Twenty-one showed both the Quarter
and producer damaged, across 15 distinct Quarters; fourteen of those
also lacked a working Base improvement. Returning a Mill or Tailor to
the production queue can help only after its host permits repair.
For Workshop, measure the earliest legal **district repair** and whether
the city spends Production on it, alongside Builder work on surviving
deposits. For standalone, protecting suppliers before placement remains
the larger immediate prize on the shared build's first map.

### Which interruptions can Lite address?

**12 December 2026, Problems 2.2, 3.2 and 13.** Prioritise keeping
the last material, then getting its improvement working again. Of the
21 interruptions in the standalone reference games where the Quarter
was still healthy at the next census, 20 lacked working Base. The same
was true for 18 of 24 in the Workshop reference games.

| Three T250 controls per profile | Standalone `lifecycle1` | Workshop `closeTrade` |
|---|---:|---:|
| Interruptions of an operating link | 26 | 54 |
| Healthy Quarter, no Base left | 13 | 13 |
| Healthy Quarter, Base present but inactive | 7 | 5 |
| Healthy Quarter, Base working | 1 | 6 |
| Pillaged Quarter | 0 | 21 |
| Quarter missing under its earlier owner | 4 | 5 |
| No scheduled census during interruption | 1 | 4 |
| Same links observed operating again | 2 | 6 |

Late wars explain why district repairs deserve their own measurement.
Of the 21 interruptions with a pillaged Quarter in the Workshop games,
**17** coincided with another player's recorded nuclear target covering
that Quarter. The first overlap was T198. One further overlapping link
was missing under its original owner. None of the 18 resumed by T250.
Together those outages covered 593 of 2,329 observed inactive link-turns.
Keep the full Service results in comparisons. A city losing several
districts and population together has a different recovery problem
from Roxburgh's isolated Wind Mill.

Run [the recovery audit](../../tools/native_ai/late_placement/lite_recovery_audit.py)
on the closed folders for 51226097, 81226097 and 101226097. It joins
the original producer ID and player to the first 25-turn census inside
each outage. A Quarter can support more than one interrupted link.
Workshop 5.222's `RH_m042.lua` logs a changed target. Only messages
with explicit map coverage on the first inactive turn or the preceding
turn count as overlaps. A target record alone cannot confirm damage.
The physical census supplies the pillage state independently.

The Workshop queue gives two concrete comparisons. In five damaged
cities on 81226097 and 51226097, Builders received 37 city-turns of
Production in the next ten turns per city. All eight recorded Builder
selections in those windows came from Generic Offense. On 81226097,
Roxburgh presents the isolated building case: at turns 150, 175 and
200 the Bakers, Granary and improved Flax worked and the Wind Mill was
pillaged. In the ten turns following its first damaged census the city
spent nine turns on an Industrial Zone project and one on an AT Crew.
Use Roxburgh for the Mill's queue admission and the multi-damage cities
for the Quarter's repair admission. A blanket Builder incentive would
also reach cities that are already producing them.

Roxburgh submitted five Wind Mill repairs, worth 822–1,457 in the
CityBuild log, on turns 141, 148, 174, 181 and 188. On turn 188 the
Industrial Zone project won at 3,828.8. This differs from Stavanger,
where a raised repair preview mostly missed the submission window. The
turn-150 Roxburgh save retains the damaged Mill, healthy host, Granary
and working Flax. Replay through 180 on the original two-slot Workshop
build. Both arms permit a local forecast on a pillaged producer. Only
the treatment asks for it, using the existing final-building grade.
Track the submitted amount, queue, functioning Mill and returned
Storekeeper before promoting a repair change to the shared mod.

In the three paired-building Workshop games, 58 of 175 distinct
player / Quarter-plot histories with Base supply lost their last Base at
least once. The corresponding counts were 50/161 for the older Workshop
control and 43/95 for standalone. Count the first loss per history here.
The [foundation table](rhai5-coexistence.md#three-seed-paired-result-11-december-2026)
counts individual placements, which can include the same plot again.

Of the 58, 35 losses involved placement, including ten Wonders, seven
Neighborhoods, six Commercial Hubs and five Aerodromes. Six of the 58
had already operated a Service. Waiting for a completed exchange leaves
most of these sites exposed. Keep the denominator of exposed sites
alongside raw counts. Check what happens to **working** inputs separately
when a second, undeveloped deposit survives.

## Which decision reads the signal?

### Can Workshop price the loss of a material directly?

On the three shared standalone maps, 29 of 41 first last-Base losses
coincided with district or Wonder placement and eight were confirmed
harvests. On the first two shared Workshop maps (51226097 and 101226097),
27 of 44 were placements and eight confirmed harvests. Commercial Hubs
accounted for ten affected Workshop Quarters. RHAI5's own foundation
receipt identifies all ten: six physical placements, several covering a
deposit shared by multiple Quarters.

The subscribed v5.222 ordinary planner already charges for covering resources
and their improvements. Its `KeyNames` and `OverCost` functions add **15
Workshop points** to the removal cost of a resource explicitly named by a
civilization trait or belief. Across 744 direct placements on these two
maps, 21 named a CSC material in the removal cost; none paid that extra
15. Nine of the 21 had a recorded friendly Quarter next door. The six
destructive Hubs are included in those nine. This gives an empire-wide
intervention a measurable cost as well as an opportunity.

The SQL-only `materialkeys1` experiment exposes the seven harvestable
inputs in the loaded gameplay mapping through a hidden major-civilization
trait. It names resources individually, so an unrelated resource using the
same improvement keeps its ordinary valuation. The Firaxis modifier has an
always-false owner condition and a zero property amount. Workshop reads
its requirement names directly. On a copy of the gameplay database all 50
full civilizations received the marker. Executing the subscribed scoring
functions for Nubia raised the cost of raw Bananas from 18 to 33 and of an
improved Maize plot from 24.5 to 39.5. Stone remained 24.5, an empty Farm
6.5, and an already recognised resource 33. The standalone profile gave
the original values in all five cases.

The matched replay uses Napata's turn-75 save through turn 89. On the
original game its turn-87 Hub covered Bananas on plot 1389. Record the
cost for that plot even if it loses, the competing sites and the actual
placement. If the marker reaches the live comparison, compare the two
turn-250 Workshop builds on 101226097 for retained supply, off-chain
material displacement, Service output, economy and popup-free timings.
[Trial SQL](../../tools/native_ai/late_placement/workshop_material_value.sql)

The shared Lua also keeps checking for a partner-preserving alternative
when the normal queue begins accepting a district. Previously the raw
supplier fallback ended on that transition. Its isolated or single-count
clue carries a six-unit private deduction, confirmed in the gameplay
database for river, Forest and Plains. Counted-terrain guards use one unit
at the threshold. In either case the fallback requires an unaffected
owned alternative at least as good in each ordinary adjacency yield.

| Decision | Usable information | Design consequence |
|---|---|---|
| Stock Builder job | Real improvement adjacency to a completed, functioning Quarter | A job preference can also make a finished supplier more valuable to keep. |
| Stock district or Wonder | Value of the intact improvement displaced by the selected site, plus a separate resource calculation | The improvement deduction disappears on raw or pillaged land. Wonders use building-site valuation. |
| RHAI5 ordinary district | Current adjacency across registered yields, improvement benefits and some estimated future improvements | A private adjacency can change the choice. Keep an eye on double counting, including Farms that do not supply the industry. |
| RHAI5 special placements | Separate Aerodrome and no-slot site comparisons | A deduction for the proposed district's own adjacency can miss these paths. Check the actual planner log. |

For Windows XP2 `4de40abf`, the direct calls and yield normalization
are recorded in [AI-N184](https://github.com/hennogous/civ6-ai/blob/c9c5259/references/engine/findings.md#ai-n184).
This is why doubling every job incentive would change more than Builder
selection.

### Workshop v5.222

In subscription 3840533557, inspect `core/Strategies/m01/m03/m13/RH_m028.lua`.
The planner reads all yield indices at line 720. Its adjacency sum at
2418 treats only `RH_YIELD_LAST_RESORT` separately. The improvement
catalogue at 747 gathers positive named district edges. The ordinary
site calculation at 3663–3687 combines the existing improvement's
benefit with prospective alternatives on empty neighbors. With default
multipliers, one point given to an improvement contributes three score
points if present and 1.5 if feasible later. It chooses the best combined
improvement per empty neighbor. These are Workshop planner points.

The cost of losing plot yields follows another list. At lines 949–951
and 2461–2472 the planner counts the six ordinary yields for its
valuable-tile check. A private yield on a resource does not enter that
sum. Airfields at 7675 and NoSlot at 7787 have separate scoring paths.
For example, Neighborhoods value appeal and site reservations. Consult
the Workshop's actual foundation decision before changing the strength
of the ordinary district cue.

Real Strategy's leader lists and AI+'s difficulty and era lists show
how to increase general improvement interest. City Lights also uses
named improvement-to-district edges. Those mechanisms reach a wider
set of jobs than one particular chain. Keep the current job weights
while testing changes to protection and production timing.

## What the next comparison changes

* One visible-resource check for both empty land and customer sites.
  A hidden deposit should become relevant only when revealed.
* Mark the last raw copy or the last working copy of an input before
  choosing the next Quarter. Keep threatened tiles in the set of rivals
  so that an apparently unique positive clue cannot spill onto them.
* Give the Quarter planner sole ownership of Quarter placement clues.
  Two signed effects with the same native key could otherwise cancel
  each other on removal, as observed [at Stirling](ai-lite-roadmap-review.md).
* A new Quarter or a changed supplier schedules the affected owner,
  neighboring buyers and cities controlling the remaining deposits.
  The event checks one ring. The existing bounded turn pass still
  performs the full survey and replaces obsolete guidance.
* In Workshop games a one-point timing adjustment can already be active
  when a population slot opens. Require an unlocked district appropriate
  to the civilization, a unique terrain signature on the threatened
  working supplier and a legal, uncontested alternative at least as
  good on all six ordinary adjacency yields. The earlier Madrid replay
  in the [coexistence report](rhai5-coexistence.md) demonstrated this
  opportunity. Recheck it against the current subscription.

Compare the native placement or order, resulting material state, actual
exchange and working Service turns. Preserve visibility checks, stable
tie breaks and normal city competition in both profiles.

## What distinguishes the next production tests

The [census comparison](../../tools/native_ai/late_placement/lite_chain_funnel.py)
counts each Quarter once per stage at turns 150, 175, 200, 225 and 250
on the three known maps. A city appears again if the condition persists.
The best eligible mapped host counts, even when another customer lacks a
building. A physical exchange here requires an operational Quarter,
improved Base (and Specialty at Stage 4), an operational host and both
working buildings. Use the actual Service log for civic unlocks and output.

| Five census dates pooled | Paired Workshop | Standalone Lite |
|---|---:|---:|
| Bakers Stage 2 physical exchanges | 60 | 72 |
| Bakers Stage 2 missing only the buyer | 56 | 7 |
| Bakers Stage 2 missing only the producer | 8 | 11 |
| Bakers Stage 3 missing only the producer | 21 | 11 |
| Tailors Stage 3 missing only the producer | 18 | 5 |
| Tailors Stage 2 mapped host present / all Tailors observations | 5 / 246 | 9 / 218 |
| Bakers Stage 4 working Base and Specialty / all Bakers observations | 15 / 486 | 9 / 292 |
| Tailors Stage 4 working Base and Specialty / all Tailors observations | 5 / 246 | 5 / 218 |

This identifies three different levers. A first-buyer production change
can close many Bakers exchanges with the Workshop. At Stage 3, nearly
complete exchanges more often await the producer. Dockmaster's Harbor
and Stage 4's working Specialty are usually missing earlier in the chain.
Simply raising the last building's forecast cannot provide either input.

### After the last-building trial

The same five census dates on seeds 51226097, 81226097 and 101226097
show where the remaining investment would pay off. For Stage 3, count an
operating Quarter with working Base and its actual Service customer
building functioning next door. Bakers needs a Market and Tailors needs a
Temple. A Market can buy from Tailors too, but Sacristan needs the Temple.

| Workshop last-building trial | Observations | Stage 3 producer present | Stage 2 producer present, Stage 3 missing | Both producers missing |
|---|---:|---:|---:|---:|
| Bakers with Market | 46 | 36 | 10 | 0 |
| Tailors with Temple | 15 | 15 | 0 | 0 |
| Tailors with Market only | 20 | 8 | 5 | 7 |

The ten Bakers observations came from eight distinct Quarters. In this
trial, giving a Stage 2 prerequisite another building offer would reach
none of the observed Innkeeper or Sacristan gaps. Production follow-up
should start with the eight Bakers sites and their Bakery eligibility,
queue choices and timing. The seven Market-only observations represent
two Tailors sites where preparation could improve a trade. Four of the
eight Bakers sites went on to complete their Bakery. Three had one by the
next census. Plot 1100 on seed 51226097 still lacked it at turns 150,
175 and 200, then had it at 225. In all four other cases the player
already owned a Bakery elsewhere at the observation date.

For Stage 4, count all operating Quarters and check their actual adjacent
materials before looking at buildings. In the trial, only 20 of 345
Bakers observations and 3 of 178 Tailors observations had both Base and
Specialty present. Both inputs were already improved in 15 of those 20
Bakers observations and all three Tailors observations. Earlier paired
Workshop games had 21 of 534 operating observations with both inputs,
and standalone had 19 of 479. The first Stage 4 investigation belongs
in placement and retention. The foundation records narrow that further.
In the last-building trial **0 of 68 Tailors** and **9 of 127 Bakers**
started with both materials. Standalone recorded **0 of 56 Tailors** and
**7 of 69 Bakers**. The earlier paired Workshop treatment had **4 of 71
Tailors** and **7 of 129 Bakers**. Count each recorded foundation on its
placement turn. Check the city's legal alternatives at that turn to
distinguish scarce geography from a missed opportunity.

The [opening-map comparison](../../tools/native_ai/late_placement/vocabulary_outcomes.py)
finds empty passable land beside two distinct deposits, one mapped to each
class. Ten of the 68 Workshop Tailors foundations were within two hexes
of such a footprint on their own opening map, including three placed on
it. Standalone had 11 of 56 within two. Ownership and city boundaries
are determined later. Among the Workshop foundations, 64 of 68 matched
the latest positive Tailors site clue. The three exact opening sites
show what happened to the material pair:

| Seed, plot | At foundation | Later observation |
|---|---|---|
| 51226097, 601 | Turn 120, owned Cotton and neutral Silk | Both improved and Quarter operational by turn 150. The earlier paired treatment chose the same plot on turn 122, already owning the Silk. |
| 81226097, 618 | Turn 53, owned Cotton and neutral Dyes | Both improved by turn 75, while the Quarter was unfinished. |
| 81226097, 2947 | Turn 161, owned Silver. The Flax recorded beside it at turns 139, 145 and 152 was gone. | By turn 175 the Quarter was operational with the Silver Mine and no Base. The removal cause is unresolved. |

For these cases, improving the score on an already preferred footprint
would do little. Look for an owned Base with visible neutral Specialty
that a city can realistically acquire, and recheck a planned Quarter
when its named Base disappears before foundation. Track acquired and
working materials after placement as well as the turn of founding.

Across all three last-building Workshop games, 146 exact-target foundations
had a single named Base at the most recent review. Six had zero Base by
foundation. Standalone recorded zero such losses out of 76. The helper
now retains the named deposit and review turn with the foundation. This
keeps that loss measurable during the broader customer investment trial.

### Matched placement replay on 101226097

The completed Workshop trial resumed from turn 115. The retained save
has SHA-256 prefix `654399be66e7`. The
[game controller replay](../../tools/native_ai/late_placement/rhai5_saved_building_replay.py)
accepts the completed arm, its `resume-closeTrade-trial.json` receipt,
the original `qualification-package.json`, and `--layouts --end 130`.
The original window has nine Quarter foundations, including Tailors on
plots 2933, 1528 and 1452. Collect every foundation in the window so
an unexpected choice or timing change stays visible in the comparison.

For each original city the replay records the land the city could see,
the purchase city of each candidate footprint, its legal placement check,
and the city's projected next cultural expansion. At an actual Lite
review the trace records scores and checks whether the existing vocabulary
could express an owned mixed-material alternative. That check uses a
scratch copy; the normal planner still publishes its original choice.
The output `layout-comparison.json` joins the original and replay
foundations to the last strictly earlier survey and site review. Same-turn
rows remain in the full log for inspecting callback order.

### Which investments can help several stages?

On seed 51226097, shared standalone Lite and Full each founded five
Bakers sites with both material classes owned. Four Lite sites lost their
last Base to a Theater Square, a harvest, a Neighborhood and a Wonder.
The Wonder case eventually had the adjacent Entertainment Complex, but
the lost Base never returned in the remaining censuses. Four Full sites
had both classes working at a later census. Keeping those suppliers has
value for every Service stage.

The three completed last-building Workshop games had 165 distinct
operating Quarters across the ten censuses from turn 25 to 250. Nine had
both material classes owned at least once. Seven had both working. None
of those seven simultaneously had a mapped Stage 4 customer district.
Earlier standalone recorded 123, eight, four and zero respectively. Full
on 51226097 recorded 24, five, four and two, with one operating producer
and buyer pair. Run the chain funnel with `--stage-four-sites` and all ten
census turns to reproduce these counts. Buying the final building has
little opportunity until supply and customer placement improve.

RHAI5's next ordinary district choice is an earlier opportunity to
connect the chain. For each Quarter without a previously recorded
same-city Stage 3 customer, take the next strictly later ordinary
foundation in that city. There were 103 such decisions for Bakers and
34 for Tailors. Eighteen chose the Hub family and one chose the Holy
Site family. For 50 Bakers and nine Tailors, the record explicitly
shows the Quarter completing *after* that next choice. Of the 46 cases
with a material observation in the preceding five turns, 22 already
had a working Base and 13 had an owned, unimproved or damaged Base.
Check whether the existing early customer cue reaches those choices
before extending eligibility to deposits with a legal improvement job.
Keep the distinction between an attractive site and a reason to start
another district.

The three completed paired-building RHAI5 games also show what happened
when the customer arrived first. Use the actual Workshop foundation
coordinates and the opening material map. Exclude previously recorded
district footprints from available land and material tiles.

| Customer and supplier | Customer foundations | Earlier adjacent Quarter recorded | Customer-first with a possible Base layout | Later Quarter on that layout |
|---|---:|---:|---:|---:|
| Commercial Hub family and Bakers | 86 | 42 | 20 of 44 | 5 |
| Holy Site family and Tailors | 82 | 5 | 31 of 77 | 9 |
| Harbor family and Tailors | 116 | 6 | 24 of 110 | 1 |

Harbors were common. Among the 110 Harbor-first choices, 24 had an
adjacent land footprint clear of previously recorded district foundations
beside a Tailors Base on the opening map. Only one subsequently got a
same-player Tailors on one of those footprints. Ownership, harvests and
actual site legality can narrow that group further. For each family run
`vocabulary_outcomes.py` with its Service and repeat `--host` for the
unique replacements. Track customer-first conversion alongside the
early customer cue, which primarily serves the Quarter-first order.

The `earlycustomer1` candidate extends the shared site cue to a founded
Quarter whose owner can already build or repair the mapped supplier
improvement. Stage 4 requires a working supplier or a legal job for
each material class. A working chain gets first choice, and an existing
customer clue keeps its turn. The city still runs at most one pattern
search. A cue backed by a supplier job changes only the local site
preference. The additional district demand from this pass still requires
working supply and a type the city can currently produce. The
`CSC_LITE_CUSTOMER_INVESTMENT` log distinguishes the two.

The archived turn-125 save on seed 81226097 offers one live comparison.
Nuri had a completed Tailors at 1610, owned Cotton at 1684 without a
working supplier, and a Commercial Hub at 1537. RHAI5's next ordinary
foundation was an Industrial Zone at 1535 on turn 127. The source city
reviewed 13 mapped district types on turn 126 and found zero admitted.
The Workshop reported 4/4 slots at the next placement. Compare the
earlier release and candidate to see whether a legal customer footprint
received a cue and what RHAI5 selected. The full-game measure is how many
additional adjacent customers go on to operate Services.

Use the game controller's `rhai5_saved_building_replay.py` on
`81226097/lite-closeTrade-t250` with its `building-replay-saves/receipt-125.json`
and the qualification manifest. Run `--test-delivery --end 137` with
`--release-label servicehost1` and then `--release-label earlycustomer1`.
The original save hash starts with `8c3953f4dd99a559`. Both packages use
the same SQL, ModInUse selector and manifest. Before counting a change in
choice, check which host and footprint received the cue, the Workshop
placement record, and that both runs restored settings.

### When a second Quarter takes the next population slot

Follow a Bakers foundation in a city with no earlier recorded Hub or
Suguba. Read RHAI5's next ordinary district choice on a later turn.
In three completed last-building games, 23 of 103 choices were Tailors.
On the shared build's first seed, 10 of 29 were Tailors. The second
Quarter's founding ring and actual Service record distinguish two cases.

| Tailors' founding ring | Earlier Workshop games, sites / Service turns | Shared Workshop 51226097, sites / Service turns |
|---|---:|---:|
| An owned Holy Site, Harbor or Commercial Hub family district already adjacent | 6 / 219 | 2 / 51 |
| None of those districts adjacent | 17 / 0 | 8 / 0 |

All 25 sites in the second row had one owned Base and zero owned Specialty.
CSC had a positive Quarter cue on the exact chosen plot in 24 cases.
At the last strictly earlier city review, none of the 25 showed an admitted
customer type or a newly published Hub cue. The city recorded mapped
opportunities in 24. Of the 19 cases with a physical census of the
original Bakers between foundations, 16 still had Base at the latest
such census. All 25 second Quarters used the last available population
slot in RHAI5's placement record. In 15 cases the same player had
already founded a Hub or Suguba in its empire, including 14 with an
exact positive Tailors cue. These are decision opportunities. Assess the Hub's legal
land and ordinary value before deferring a second Quarter.

**Decision for the combined candidate.** First measure how often the early
customer cue reaches this group. If a credible customer cue and a marginal
second Quarter compete at the same time, test withdrawing the latter's
extra incentive for that city review. Continue supporting a second
Quarter with a real customer, redundant Base or both material classes.
The benchmark reader exports `next_slot_choices`, including prior city
districts, founding-ring districts, both material counts, the active cue
and realised Service turns. The observer reconciles native order CSVs
across reloads as well as the merged gameplay log.

**What happened after those 25 foundations?** The 25-turn physical
censuses subsequently saw 23 of the original owner's Tailors. They saw
21 completed, 10 with a Holy Site, Harbor or Commercial Hub family
district adjacent, and six with such a district, a functioning Quarter
and improved Base simultaneously. Two even had working producer and
customer buildings of the same stage. Seventeen were still in the
original empire at turn 250. These counts span three seeds, including
two treatments of seed 51226097.

A Coruña illustrates the economic reason to keep both placement orders.
Its Bakers was founded at (56,33) on turn 96, Tailors at (56,32) on
118, and a +4 Commercial Hub beside both at (57,32) on 131. The
turn-175 census records working Flax, a Tailor and a working Stage 3
customer building in the Hub. This Tailors earned zero Service turns.
A Quarter can support an ordinary exchange even when it earns no Service.

The separate replay candidate `slotchoice1` uses that distinction. On
the last population slot, or while preparing the next one, it withdraws
the extra Quarter site incentive only when the city has actually
published a competitive customer cue beside its own supplied Quarter.
It preserves a second Quarter's incentive if any positively affected
site offers redundant supply, Specialty, valuable terrain, a mapped
neighbour, or a connection to that same prospective customer. The replay
uses the `earlycustomer1` control and the same turn-100 A Coruña save.
Compare proposed and published cues, the actual district and tile,
and which ordinary exchanges the resulting layout supports. Full-game
selection still rests on operating Services, supplier retention and
empire outcomes in both Lite profiles.

In the Nuri replay the controller also records RHAI5's type and site
scores for the watched city. Its Science strategy starts an Industrial
Zone at 18 type points and a Holy Site at 2 before local adjustments.
The earlier Nuri winner had 18 type points and 43.9 final points.
RHAI5's own paired-district type bonus of 15 applies when the city has a
unique replacement district with a recognised strong giver. An ordinary
CSC Quarter does not enter that path just because its partner has a
named adjacency. A sister-city tile ordinarily needs a nine-point edge
over an available local winner. The replay captures the actual scores
so the next change can address type choice, siting or land competition.

### Second standalone development seed

On 101226097 the shared build and earlier standalone Lite played the
same Small Continents, Online opening through turn 250. All 249 common
Service readings resolved. Timing uses 191 common popup-free intervals.

| Outcome | Earlier standalone Lite | Shared standalone Lite |
|---|---:|---:|
| Total Service turns | 1,232 | 1,542 |
| Storekeeper | 953 | 1,207 |
| Innkeeper | 139 | 24 |
| Sacristan | 140 | 291 |
| Stage Manager | 0 | 20 |
| Operating links on turn 250 | 7 | 9 |
| Quarters founded | 42 | 36 |
| Last Base lost / initially supplied | 16 / 33 | 9 / 28 |
| Mean / maximum seconds | 6.55 / 17.54 | 6.96 / 21.68 |
| Cities / population at turn 250 | 45 / 517 | 53 / 581 |
| Production / net Gold per turn at turn 250 | 1,608 / 835 | 1,719 / 219 |

The Stage Manager was operating at the endpoint. Tailors on plot 2375
had improved Flax and Dyes, a working Fashion House and the working
Stage 4 customer building in the adjacent Theater Square on 2300.
Fewer foundations supported more Service turns on this seed. The two
completed standalone games together gained 355 Service turns, including
51 beyond Storekeeper. The RHAI5 counterpart and third standalone seed
remain necessary to judge repeatability.

**Who founded the operating Quarter?** All the Service turns above
count toward actual gameplay. For judging the placement policy, join
each resolved active link to the foundation or ownership-change receipt
for its producer district under its current owner. On 101226097, the
shared build earned 1,200 turns under a founding tenure and 342 after
a change of ownership. Of those 342, the original owner regained its
own plot 1858 and earned 53 turns (29 Storekeeper, 24 Innkeeper).
The other 289 came from Quarters founded by another player (187
Storekeeper, 102 Sacristan). Earlier Lite earned all 1,232 from its owners' own
foundations. On 51226097 the corresponding home-grown counts were
891 shared and 793 earlier, with 53 earlier turns from acquired Quarters.
Across the two seeds, output from Quarters originally founded by the
operating player rose by 119 (+5.9%), while its non-Storekeeper
component fell from 477 to 426. On the second shared seed a locally
founded Tailors earned 20 Stage Manager turns. All 24 Innkeeper turns
came after the founding owner regained its Bakers.

**Which supplier losses coincided with existing Services going down?**
Across these two shared standalone games, ordinary districts accounted
for five breaks and 350 subsequent inactive link-turns; Wonders accounted
for two breaks and 148. Across the three earlier last-building Workshop
games, ordinary districts accounted for 479, Wonders 108, confirmed
harvests 60 and other resource changes 107 inactive link-turns. These
are observed outages coinciding with the first loss of a site's last
Base, including gaps in which additional problems could arise. They
prioritise keeping working supply through future construction. Count
home-grown and acquired output separately in the next comparisons.

### Second Workshop development seed

The shared Workshop game on 101226097 reached T250 and restored settings.
Its earlier Workshop treatment used the same saved opening. Standalone
uses the corresponding CSC-only opening for this nominal seed. All
three share 249 resolved Service readings and 195 popup-free intervals.

| Metric | Earlier Lite + RHAI5 | Shared Lite + RHAI5 | Shared standalone |
|---|---:|---:|---:|
| Storekeeper | 634 | 762 | 1,207 |
| Innkeeper | 208 | 39 | 24 |
| Sacristan | 96 | 0 | 291 |
| Stage Manager | 0 | 0 | 20 |
| Total / beyond Storekeeper | 938 / 304 | 801 / 39 | 1,542 / 335 |
| Active links at T150 / T250 | 5 / 6 | 8 / 7 | 11 / 9 |
| Quarters founded | 67 | 79 | 36 |
| Last Base lost / initially supplied | 20 / 60 | 20 / 71 | 9 / 28 |
| Mean / max seconds | 7.82 / 48.10 | 8.43 / 34.44 | 6.98 / 21.68 |
| Cities / population at T250 | 66 / 574 | 66 / 648 | 53 / 581 |
| Production / net Gold per turn at T250 | 1,769 / 671 | 2,060 / 1,138 | 1,719 / 219 |

Two steps cost the shared Workshop game ordinary-customer Services.
Across the T75–250 censuses, of its 22 distinct Tailors plots, six
had an adjacent Holy Site and four had both districts operating. Three
of those had working Base, two also had a Temple, and none had the
Stage 3 Tailor while the districts and supply were working. Earlier Workshop
achieved this in one location. Standalone achieved it in three. For
Bakers, the shared Workshop game saw five supplied pairs with operating
Hubs. Four had a working buyer at a census, three had a Mill, and two
had both Stage 3 buildings; earlier Workshop had four complete pairs.

Across the first two shared Workshop seeds the total is **1,717** versus
**2,003** earlier, with **472** versus **757** non-Storekeeper turns.
The same shared standalone seeds earned 2,433 and 528 respectively.
Test the stronger customer-site and supplier coordination against this
baseline. Check delivery of the prerequisite and Stage 3 producer in
already-supplied pairs alongside newly connected districts. On this seed
the early group earned 314 late turns versus 172 earlier; the later
group fell from 606 to 337. More early Storekeepers and stronger
aggregate economic output left considerable room for new exchanges.

**Stage 3 investment candidate (7, 8, 14).** Previously Lite's two local
building forecasts could start both sides of a Stage 2 trade. At Stage 3
an operating buyer could already attract its seller. There was no matching
city-local forecast for a missing Stage 3 buyer. The shared candidate
`pairtrade1` extends the two-slot treatment to ordinary Stage 3 trades
from the authored building transactions. When both districts are complete,
the Quarter has working Base and the buyer is legal, the producer city
can prepare the seller or its next legal Quarter prerequisite while the
customer city prepares the buyer. An operating seller gives the missing
legal buyer the existing final-building grade. Preparations use 48 private
yield units, closing a trade uses 144, and neither city can spend more
than its two existing slots. Stage 2 buyers retain their early foundation
preparation. Wonders and purchase-only buildings are outside this rule.

The T125 Workshop save on 81226097 had one supplied Bakers–Hub and one
supplied Tailors–Holy Site missing both Stage 3 buildings, plus other
already-operating and one-sided trades in the same game. Compare the
frozen placement candidate with the same candidate plus these building
rules through T145. Read native building orders, completions, Service
turns and lost supply together. On the newly completed 101226097 map,
Kerma lost its working supplier to a Hub on T177–178, while Aberdeen's
Textile Workshop and supplier were still damaged on T250. Building
preferences and material protection need to be evaluated together.

The matched replay uses `--watch-trades` on both deliveries. It reads
the native potential yield, legality, three city recommendations and
working building state for ordinary Stage 2/3 items even when the
control has no local modifier for that buyer. A neighboring city that
owns the mapped customer district is followed alongside the producer
city. Compare the same city's observations with its native build and
production-queue records. The additional reader runs only in the short
replay, outside the elapsed-time benchmark.

### Getting a supplied Quarter its first ordinary customer

The order in which the map develops matters. Follow each original AI
founder's Quarter from the first 25-turn census when it was operational
with a working Base. Admit sites by T175, giving them at least 75 more
game turns to reach the T250 endpoint, and stop attribution on conquest.
For Bakers use the Commercial Hub family and Innkeeper. For Tailors use
the Holy Site family and Sacristan. The table counts distinct Quarters
and uses the per-turn Service observer for activations. A site with two
buyers on one turn contributes one active producer-turn here.

| Profile and seeds | Customer at first supplied census | Quarters | Ever had functioning customer | Ever had functioning customer and supply together | Ever ran the Service | Active producer-turns from admission |
|---|---|---:|---:|---:|---:|---:|
| Shared standalone, 51226097 + 101226097 | Yes | 7 | 7 | 7 | 5 | 360 |
| Shared standalone, same seeds | No | 32 | 4 | 2 | 0 | 0 |
| Shared RHAI5, same seeds | Yes | 5 | 5 | 5 | 3 | 171 |
| Shared RHAI5, same seeds | No | 47 | 11 | 8 | 6 | 301 |
| Full, 51226097 | No | 15 | 5 | 5 | 3 | 139 |

All 15 eligible Full sites on this seed lacked an operating customer at
admission. Full later established three Services from those sites.
Standalone Lite especially needs to secure the customer footprint early.
RHAI5 already converted six initially unpaired Quarters. Its direct
placement log further splits the 47 into 24 whose city had no recorded
foundation for that customer type, six whose city founded it before the
Quarter and 17 whose city founded it at or after the Quarter. Placement
and choosing which district gets the next slot both warrant attention.
Reproduce the cohort with `vocabulary_outcomes.py --service ... --host ...`
for each named Service and its host variants.

Of the 24 unpaired Workshop sites whose city never recorded that customer
type, 21 saw their city choose another ordinary district after founding
the Quarter. In 16 cases the city still had such a decision
at or after the first supplied census. These correspond to 15 distinct
decisions because Texcoco had two supplied industries at the same time.
Five of the 16 cases went to another Quarter. Eleven went to other
districts, including Industrial Zones, Harbors and Commercial Hubs.
Only one of the 16 receipts explicitly reported that the winner had been
held for that slot. In 13 cases the same player had already founded the
desired customer type elsewhere.

In all 16 cases CSC had reviewed the city before this choice. Fourteen
reviews explicitly showed zero mapped districts admitted into city
production, one showed three, and one omitted an admission count.
None recorded publishing a site cue for the desired customer on that
review. Earlier positive standing SQL edges still applied. This gives
the early placement candidate a specific test: can it put a qualified
customer site in front of RHAI5 during the interval when the stock
production queue is still closed, and does a supplied exchange follow?
Use the `next_slot_*` fields from the same cohort on both builds.

For comparing treatments, also count the opportunities *before knowing
the winner*. Take a supplied, unpaired Quarter whose city had yet to
record that host, then follow its first ordinary Workshop district
choice from that census. This includes cities that successfully build
the host. The `open_choice_*` fields give the following comparison.

| First district choice across 51226097 and 101226097 | Earlier Workshop | Shared Workshop |
|---|---:|---:|
| Quarter opportunities with a later decision | 26 | 26 |
| Chose the desired customer district | 4 | 8 |
| Placed that customer adjacent to the Quarter | 4 | 8 |
| Linked Quarter subsequently delivered its Stage 3 Service | 1 | 3 |
| Preceding city survey published a matching dynamic customer cue | 0 | 0 |

This is the distinction between **where** and **what** to build. The
customer went on a linked site in all eight shared-build cases where
its type won. In the other 18, a different district type won first.
The early-cue test should raise the number of desired types chosen while
retaining this siting quality. The paired-building test should raise the
share of linked Quarters that deliver the Service. The standing private
SQL adjacency and ordinary native site preferences both applied throughout.

Of the five linked placements that failed to produce the Service, three
lost their last working Base to a Commercial Hub. Two Bakers buyers took
their own seller's only working deposit: Maize on plot 679 on seed
51226097 (Hub T142, loss recorded T143) and Flax on 2448 on seed
101226097 (Hub T135, loss T136). A Tailors got the Holy Site first on
T148, then a different Hub covered its Flax on T177–178. The remaining
two retained supply: one Hub founded on T243 was still unfinished on
T250, and one Bakers had a working Market by T250 but lacked its Stage 3
seller. Safe customer placement and keeping that supplier operational
have a larger immediate payoff in these cases than building scores alone.

RHAI5 also forecasts benefits to nearby improvements. Its ordinary
district scorer reads the positive named improvement adjacency that CSC
uses to encourage supplier jobs. It credits an existing eligible
improvement and can credit a future Farm on ordinary empty land. On the
two shared Workshop maps an improvement component appeared in 134/134
matched Quarter foundation receipts with owned Base and 8/9 without.
Its median reported contribution was nine Workshop score points in each
group, including improvement effects from any source. A blanket removal
would affect most productive sites as well. Keep the Builder treatment
while testing the more selective layout change.

An isolated run of v5.222's own `Extra`, `GetsFor` and `CouldBuild`
functions confirmed the size. With one private improvement adjacency
point, default weights and no other bonuses, an existing Farm on plain
Grassland adds 3 Workshop site points. One empty owned or unowned
Grassland where a Farm could go adds 1.5. Six such plots add 9. An
empty foreign plot or a resource incompatible with the Farm adds zero.
An ordinary winner's `improvements` receipt combines all eligible
improvement terms. Use the actual runner-up to establish a winning margin.

**Placement candidate.** Before boosting a supplied Quarter site, Lite now
checks for an existing trading partner or a viable owned footprint for an
ordinary Stage 2/3 Service customer. It tests the player's actual district
variant, the purchase city's district inventory and the plot's native
placement rules. Another city of the same player can host the customer.
A feasible footprint adds 16 local rank points, equal to the first
additional Base deposit. A working supplier is worth 24. Existing partners
also retain their previous rank. A city with an existing Quarter gets no
extra site cue for a second single-Base Quarter without a partner, feasible
footprint or Specialty material. Those plots remain in the clue comparison.
The first Quarter can still receive a material-only cue. The survey spends
no gold and caches footprint checks until the review ends.

Compare frozen `layoutfit1` with `pairfirst1` on 51226097 in both profiles.
Only the shared placement Lua differs within that pair. The Stage 3 building
experiment has its own comparison. Judge placement by absolute supplied
pairs, new operating Services, total and non-Storekeeper output, supplier
retention, economy and popup-free elapsed times.

Across the two completed standalone shared-build games, 132 of 173 observations
of an operating Quarter with working Base lacked a functioning adjacent
Stage 3 customer district. Three had the district and producer in place and
still needed the customer building. These are six 25-turn censuses per game
from T125 to T250, counting each Quarter once per census. Stage 3 here covers
ordinary trading partners as well as Service recipients. Named Wonders count
only when the census identifies the mapped building. This puts customer
placement ahead of a general increase in Stage 3 building preferences.

**All three standalone development games.** Among own-founded Quarters first
observed operating with working Base by turn 175, the Stage 3 recipient
already present predicted very different outcomes. Count each Quarter once
and follow the founding owner's tenure through turn 250.

| Industry | Recipient absent at first supplied census | Later had supplied recipient | Later ran Service | Recipient present at first supplied census | Later ran Service |
|---|---:|---:|---:|---:|---:|
| Bakers (Commercial Hub family) | 26 | 3 | 1 | 3 | 1 |
| Tailors (Holy Site family) | 20 | 0 | 0 | 5 | 5 |

Those five Tailors supplied 423 Sacristan producer-turns from their first
qualifying census. On 51226097 Full converted three of thirteen initially
unpaired Bakers to Innkeeper, earning 139 producer-turns. These comparisons
support both building orders: place Tailors beside functioning religious
districts where possible and help a supplied Bakers obtain its first Hub.

**Next-slot district interest (`nextslot1`).** Stock Civ checks an expiring
player-wide preferred district type separately from a city's site adjacency.
The signed customer cue previously waited for current queue admission to
request the type. The standalone experiment requests it when the site is
published and the Quarter already has working supply, one citizen before
the next ordinary slot and within 12 turns of expected growth. It uses the
existing review and expiry. Workshop v5.222's `RH_DPL.TypeScore` reads its
own lane and local pair inputs, so its early foundation policy stays on the
measured placement build. Compare against frozen `layoutfit1` on the first
of 51226097 and 101226097 that actually prepares a working customer site.
The benchmark reader counts matching native strategy queries and district
selections inside and outside requesting cities on the subsequent 11 turns.
Compare actual linked districts, operating Services, economy and elapsed time.

On seed 101226097, the costlier fallback search for a native customer-site
cue ran 99 times across 12 city/district combinations. Ten combinations
recurred. On 51226097 it ran twice in standalone and zero times with
RHAI5 on the shared build. The old search receipt recorded the host and
candidate clue counts but omitted the target plot. A source review found
that the first competitive site consumed the single search even if both
solvers failed. With stable city geography, later surveys could repeatedly
pass over another eligible district or plot.

The shared candidate `customerretry1` advances to another mapped district
after a failed search, and to the next eligible plot when it revisits the
same district. The cursor is saved for that owner and city. A successful
search leaves the ordering in place. The city still gets one search, with
the same ordinary adjacency, resource protection and supply gates. A new
failure receipt identifies the target plot and number of possible targets.
The Lua fixture covers two customers, repeat success, a change of owner and
withdrawal of a site. The replay comparison is against `earlycustomer1`,
whose only package difference is the shared Lua file. Use the existing
101226097 standalone T75 save, follow Ayr's Hub and its suppliers through
T95, and compare actual district foundations as well as published cues.
Full-game Service improvement from this change remains open.

### Where Stage 4 runs out of sites

The same six censuses distinguish how often a mature city has both material
classes from how often a Builder improves them. Each entry counts distinct
AI-owned, complete and unpillaged Quarters in cities of at least ten population
at a census from T125 through T250. The last column requires simultaneous
working supply and a functioning mapped Stage 4 host. A host can still lack
its customer building.

| Seed and guidance | Mature Quarters | Owned both materials | Both improved | Stage 4 host | Both improved and host |
|---|---:|---:|---:|---:|---:|
| 51226097 Full | 19 | 4 | 4 | 3 | 2 |
| 51226097 shared Lite | 33 | 1 | 1 | 13 | 0 |
| 51226097 shared Lite + RHAI5 | 42 | 3 | 3 | 0 | 0 |
| 101226097 shared Lite | 30 | 2 | 2 | 7 | 1 |
| 101226097 shared Lite + RHAI5 | 49 | 5 | 5 | 1 | 0 |
| 81226097 shared Lite | 35 | 2 | 1 | 5 | 0 |
| Three-seed shared Lite total | 98 | 5 | 4 | 25 | 1 |

On 51226097 standalone Lite produced more mature Quarters next to Stage 4
hosts than Full, but none brought working Base and Specialty to the same
host. Builders eventually developed both materials at every site that
held both at these censuses on 51226097. Across three standalone seeds,
the earlier Lite profile also had five mature Quarters with both classes
and four that improved both. The bottleneck persists across builds.
On the two shared Workshop maps, all eight mature Quarters that held both
classes improved them, and none had the Stage 4 host at the same time.
The Workshop faces
an additional placement gap on this seed: none of its 42 mature Quarters
had a functioning Stage 4 host at a census. On 101226097, the one shared
Lite site that aligned all three elements delivered Stage Manager.
Use simultaneous supply and customer placement as the first Stage 4
comparison when the other Full controls finish. The offline comparison
records it under `mature_stage4_sites`.

### Early exchanges and late survival

The full games point to different priorities for each profile. The table
counts active producer–customer Service links on each turn and cumulative
active link-turns up to that turn. Each comparison uses common readings
from the matched opening for its mod stack.

| Seed and profile | Links T150 → T250 | Service turns through T150 → T250 | Non-Storekeeper turns through T150 → T250 |
|---|---:|---:|---:|
| 51226097 Full | 5 → 12 | 285 → 1,092 | 12 → 167 |
| 51226097 shared standalone Lite | 6 → 3 | 379 → 891 | 79 → 193 |
| 51226097 earlier Lite + RHAI5 (last-building treatment) | 6 → 7 | 162 → 1,065 | 64 → 453 |
| 51226097 shared Lite + RHAI5 | 3 → 8 | 47 → 916 | 14 → 433 |
| 101226097 earlier standalone Lite | 7 → 7 | 329 → 1,232 | 32 → 279 |
| 101226097 shared standalone Lite | 11 → 9 | 545 → 1,542 | 76 → 335 |

On 51226097, Full earned 807 Service turns after T150 and standalone
Lite earned 512. Lite's early lead makes supplier retention and keeping
the next productive exchange growing especially important. With RHAI5,
the shared treatment's slow start cost 115 Service turns by T150. It
finished with eight active links, one more than its earlier treatment.

Tracing each producer–customer link splits that late output into two
parts. A restored exchange keeps its original identity.

| 51226097 profile | T151–250 Service turns from exchanges first operating by T150 | T151–250 Service turns from later exchanges | New exchanges after T150 |
|---|---:|---:|---:|
| Full | 500 | 307 | 7 |
| Shared standalone Lite | 361 | 151 | 4 |
| Earlier Lite + RHAI5 | 540 | 363 | 9 |
| Shared Lite + RHAI5 | 268 | 601 | 11 |

Full's five early exchanges each worked all 100 remaining turns.
Of its 295-turn late advantage over standalone Lite, 139 came from
earlier exchanges and 156 from opening and running later exchanges.
That makes continued expansion as important as keeping earlier sites
working on this map. The shared Workshop profile already earned 238
more late turns from new exchanges than the earlier Workshop policy.
Its deficit was concentrated in exchanges established by T150.

**Would earlier research unlock many more of these exchanges (6.1 and
9.1)?** On the three earlier last-building Workshop games, the shared
51226097 Workshop game and the two completed shared standalone games,
compare the first recorded civic ownership with physical readiness at
25-turn censuses from T50 to T250. Count each operating Quarter once
per Service per census when it has working Base, the stage producer and
the working buyer in the mapped adjacent district (including district
replacements).

| Service | Physically ready observations | Civic already owned |
|---|---:|---:|
| Storekeeper · Feudalism | 194 | 193 |
| Innkeeper · Medieval Faires | 53 | 53 |
| Sacristan · Divine Right | 42 | 42 |
| Dockmaster · Naval Tradition | 5 | 0 recorded |

Feudalism arrived eight turns after the one observed ready Storekeeper
that lacked it. Dockmaster's five readings all belonged to one Tailors
on 81226097. Its owner recorded Divine Right on T96; no Naval Tradition
acquisition appeared through T250. Keep the existing sail-era limit when
assessing that opportunity. For the other three Services, ordinary
research was already sufficient at 288 of 289 physically ready readings.
Keep the next substantial investment on pairing districts, retaining
supply and finishing buildings. A census every 25 turns can miss shorter
waits between observations.

**Combined candidate.** The next two seed-51226097 turn-250 games use
the same frozen Lite Lua (`pairfirst1`) with each stack's normal opening.
This keeps the earlier customer-site survey, rotation after an unsuccessful
site search, and the paired-building investment. It also lets Lite prepare
a district-specific clue before the next slot opens when a mapped customer
would destroy its Quarter's last raw material. To qualify, an owned,
resource-free alternative must still touch that same Quarter and match or
exceed the threatened plot on every ordinary district yield. Standalone
checks the imminent slot; RHAI5 can prepare when the district is unlocked.
The existing deduction and single-search budget are unchanged.

The trigger comes from three earlier Workshop games. Ten of 64 first
losses of a Quarter's last Base involved a mapped Service customer on that
deposit; six deposits were raw or inactive. Nine placements appear in
RHAI5's foundation log; eight placing cities had a preceding review with
zero mapped districts admitted to the production queue. Both losses to
mapped customers in the first shared Workshop game had that pattern too.
The Lua fixture covers both profiles, ordinary yield parity, legal
availability, same-Quarter adjacency and withdrawal. The full games
measure suppliers retained, adjacent customers, operational links at
T150/T250, Service turns, economy and elapsed time.

### Third standalone development seed

The shared standalone build (`lifecycle1`) completed seed 81226097 on
the earlier standalone Lite opening. The T250 save and restoration
receipts verified; 249 Service readings and 189 popup-free intervals
were common. The new placement qualification runs in a later comparison.

| Seed 81226097 through T250 | Earlier Lite | Shared Lite |
|---|---:|---:|
| Storekeeper / Innkeeper / Sacristan turns | 502 / 172 / 0 | 644 / 82 / 93 |
| Total / non-Storekeeper | 674 / 172 | 819 / 175 |
| Operating links at T250 | 7 | 7 |
| Lost last Base / initially supplied foundations | 12 / 30 | 15 / 30 |
| AI cities / population at T250 | 52 / 655 | 39 / 469 |
| Production / net Gold per turn at T250 | 2,206 / 1,089 | 1,351 / 317 |
| Mean / maximum popup-free seconds | 7.03 / 35.87 | 5.87 / 19.74 |

Both sides had five surviving AI players. By T150, the shared build
had 28 cities versus 34. By T200 the gap was 36 versus 46. The timing
includes the different empire sizes. Of the 145 additional Service
turns, 82 came from acquired Bakers and 63 from own-founded Quarters.
All 175 shared non-Storekeeper turns on this seed came from own-founded
sites. Sacristan replaced much of the earlier Innkeeper output.

| Pooled through T250 across all three standalone seeds | Earlier Lite | Shared Lite |
|---|---:|---:|
| Service turns | 2,752 | 3,252 |
| Non-Storekeeper | 649 | 703 |
| Service turns from Quarters founded by their operating owner, including recaptures | 2,699 | 2,881 |
| Non-Storekeeper turns from those Quarters | 649 | 601 |
| Quarter foundations | 125 | 113 |
| Lost last Base / initially supplied foundations | 43 / 95 | 41 / 89 |

The shared build founded fewer Quarters and produced more Service turns
on each map. The original owners' non-Storekeeper output fell overall,
and the share losing their last Base stayed near 46%. The next placement
comparison must show more newly connected, supplied customers. Economy
varies by seed: shared Lite finished ahead in Production on 51226097
(2,183 vs 1,846) and 101226097 (1,719 vs 1,608), and behind on 81226097.

## Third Workshop development seed

On 81226097, both Workshop versions used the same saved opening and
finished T250. Over 249 shared readings, the first Innkeeper opened two
turns earlier under shared Lite. Five Innkeeper chains operated over
the game compared with nine under the previous treatment. This cut
potential time from first activation to the endpoint from 950 to 528
chain-turns. Actual active time fell from 594 to 258. At T250 neither
game had a working Innkeeper. Shared Lite still had two supplied Bakers
with a functioning Hub and customer building but no working producer.

| Service turns | Earlier Workshop | Shared Workshop | Change |
|---|---:|---:|---:|
| 81226097 Storekeeper | 882 | 999 | +117 |
| 81226097 Innkeeper | 594 | 258 | −336 |
| 81226097 Sacristan | 72 | 110 | +38 |
| 81226097 total | 1,548 | 1,367 | −181 |
| All three seeds, Storekeeper | 2,128 | 2,244 | +116 |
| All three seeds, Innkeeper | 1,000 | 559 | −441 |
| All three seeds, Sacristan | 423 | 281 | −142 |
| All three seeds, total | 3,551 | 3,084 | −467 |

These are pairwise common readings from `benchmark_results` on
`lite-closeTrade-t250` and `lite-workshop-lifecycle1-t250` within each
seed. Other comparisons can drop additional turns when matching more
arms. On 81226097 the shared build averaged 10.55 seconds against 11.41
on 192 matched popup-free intervals. Its AI players ended with 1,905
Production versus 1,654 and 394 net Gold versus 804. Final Base losses
rose from 24/55 to 26/53 supplied foundations. Eight losses followed
an active Service versus four previously.

For the next matched comparison, measure the number of supplied pairs
that complete the buildings and start trading, plus the number still
operating at T250. The first opening can look healthy while most other
cities fail to follow through.

## What the six shared games say about customers

Small Continents, Online, T250. Each profile has its own opening for
each seed. Each cell gives total Service turns / turns outside Storekeeper.

| Seed | Standalone Lite | Lite + Workshop v5.222 |
|---|---:|---:|
| 51226097 | 891 / 193 | 916 / 433 |
| 81226097 | 819 / 175 | 1,367 / 368 |
| 101226097 | 1,542 / 335 | 801 / 39 |
| Pooled | 3,252 / 703 | 3,084 / 840 |

Across each game's available popup-free intervals, standalone averaged
6.87 seconds (587 intervals) and Workshop averaged 9.85 (589). At T250
the three maps had 19 and 20 active chains respectively. Workshop's pooled
result hides a large loss on 101226097 and the regression relative to
its own previous build described above.

**Problems 1, 2.1, 7–9 and 14.** For Innkeeper and Sacristan, follow
each founder's first working Base and finished Quarter census by T175.
Across the six games 12 of 17 Quarters with a working adjacent customer
district at that census subsequently operated the Service, compared with
10 of 118 without one. Stop at ownership change. The groups also differ
in city development, so use this contrast to prioritise links to test.

* **Quarter first.** For Workshop cities without an earlier order for
  the required customer, 43 Quarter cases had a subsequent ordinary
  district choice. Eleven chose the customer type, ten placed it adjacent
  and four went on to run the Service. A city with both Quarters can
  contribute two cases. The last earlier review showed no matching
  dynamic customer cue in any of the 43.
* **Customer first.** Among 44 Hubs and 77 Holy Sites founded without
  an adjacent matching Quarter, 18 and 28 respectively had plausible
  space next to a Base on the opening map. Only three and thirteen
  received a fresh positive Quarter cue on such a site. Two Bakers and
  nine Tailors placements followed on those targets. Earlier Workshop
  had 23 such cues across 51 opportunities, with 13 subsequent matches.
  The map screen omits ownership, harvests and live district legality.
  A later match can occur after a cue expires.

Reproduce with `vocabulary_outcomes.read`, setting `service` to each
Stage 3 Service and `hosts` to Commercial Hub/Suguba or Holy Site/Lavra.
Use `supplied_customer_followthrough` and `customer_first_opportunities`.
The latter counts customers once and requires a review strictly between
the customer order and first recorded occupation of the proposed tile.
The short paired-building replay now records competing site scores for
all Workshop cities. Check legal alternatives and the winning order
before increasing the weight of an already well-placed customer.

### Which side of the exchange should go first?

The split by industry changes the priority. For the three original seeds
in each profile, start at the first census through T175 with a completed
operating Quarter and a working Base. Check whether the Stage 3 host
district also works on that date. Count original producers that run
the Service at least once from that date through T250 or ownership change.

| Three-seed profile | Sacristan with Holy Site | Sacristan without | Innkeeper with Hub | Innkeeper without |
| --- | ---: | ---: | ---: | ---: |
| Standalone lifecycle1 | 5 / 5 | 0 / 20 | 1 / 3 | 1 / 26 |
| Workshop closeTrade | 4 / 6 | 1 / 23 | 8 / 9 | 7 / 48 |
| Workshop lifecycle1 | 4 / 5 | 0 / 26 | 2 / 4 | 9 / 46 |

Across these nine games only five of the 69 initially unpaired Tailors
ever had the Holy Site working at a later census. Just one established
Sacristan. The corresponding counts for Bakers were 31 of 120 gaining a
working Hub and 17 running Innkeeper. Compare each arm on its own seed,
since the versions share opening geography.

The earlier placement records tell the same story. With standalone
`lifecycle1`, four of 48 Tailors foundations had an adjacent Holy Site
or Lavra footprint at placement. Those four contributed 306 of the 424
Sacristan turns attributed to founding owners. The corresponding
Workshop figures were 13 of 68 for 351 of 423 turns on `closeTrade`
and 12 of 73 for all 281 turns on `lifecycle1`. Here a foundation
counts even if the Holy Site still needs construction. Reproduce this
second split with `service_by_starting_host` from the same reader.

For Tailors, look first at opportunities to build beside a Holy Site
already on the map. For Bakers, check that a later Hub can join a
working Quarter without consuming the last supplier. Retain the
reverse orders in the planner and compare actual Stage 3 output.

### Sharing a clue across tied customer sites

The `sharedhosts1` experiment changes only the Lua in `layouttrade1`.
When several clear, legal, owned tiles next to a founded Quarter have
working supply for the mapped Service and identical ordinary adjacency
in all six yields, the same signed pattern may give peers one private
point each. Account for the standing SQL bonus first. Keep the primary
site's scoring band, one search per review and three-clue limit. Sites
with only a future Builder job, visible deposits, reserved Quarter sites
and frontier plots remain ineligible to share the reward.

The shared Lua fixture exercises a previously unsolvable tie and checks
eleven reasons for withholding that cue. In a controller build,
`CSC_LITE_SHARED_CUSTOMER_SITES` identifies the target and additional
beneficiaries when the pattern is active. Match those records to the
next physical customer order and supplier outcome. Give this candidate
live priority if the controls show repeated multi-site search failures.
An earlier Workshop game rarely reached this search while its production
queue was closed, which the separate early-preparation test addresses.

## What the Builders cleared

The six shared games used Firaxis XP2 `4de40abf`. Follow the first loss
of each founded Quarter's last Base under the original AI. Several can
lose the same deposit to one operation.

| Three maps each | Initially supplied | Lost final Base | District or Wonder | Confirmed harvest | Distinct harvests | Identified Builder orders |
|---|---:|---:|---:|---:|---:|---:|
| Standalone Lite | 89 | 40 | 29 | 7 | 7 | 7 |
| Lite + Workshop | 188 | 70 | 42 | 15 | 12 | 6 |

**12 December correction.** Count by founding player, plot and district ID.
The Workshop refounded six supplied sites previously folded together by
plot. The standalone Golf Course harvest on T204 affected a recaptured
Quarter on 1858 with a different district ID. That operation belongs to
the new occupant, outside the original foundation cohort.

Twelve of the 13 identified orders came from ordinary city improvement
jobs. Six were Solar Farms (three per profile), two Farms, one Wind Farm,
one Beach Resort, one Mission and one Mine. The other
Mine came from an Apprenticeship boost. On 81226097 in the Workshop game,
that boost reserved Spain's Sheep on (66,35), plot 2656, and Builder
1376256 harvested it on T45. The Tailors at 2657 lost supply at T46.
On the same map the city of Toshka reserved (56,8) for a Solar Farm.
Builder 18939970 harvested that tile on T190.

`base_loss_cohort` now returns `harvest_jobs`. It matches the actual
harvest operation to the Builder in Clear Plot, the reserved coordinates
and the improvement from Decode Trigger, all on the same player's turn.
The Workshop 51226097 tree archive contains only its header after a
reload, leaving six orders unknown. A replacement order identifies the reason for
clearing even if the Builder never finishes the improvement.

For Problems 2.2, 3.1 and 13, keep district placement first (71 of
110 losses). For the Builder path, compare the value of retaining an
improvement to a competing job on that same plot. A research-only change
would miss almost every identified order. The earlier global yield trial
[reduced harvests but lost Service output](ai-lite-80-20.md#native-valuation-of-retained-resources).

### Where paired districts wait

Use `lite_stage3_audit.py --snapshots ARM...` to count the first missing
component for each adjacent Stage 2 or 3 Service pair in the original AI
seats at T25, 50, …, 250. Long waits appear in multiple readings. An
unfinished district takes precedence over a missing supplier. An equipped
pair still needs its Service unlock. The separate turn-by-turn Service
log measures actual output.

| First gap | Workshop ×6 | Standalone ×3 | Workshop exchange2 | Standalone exchange2 |
|---|---:|---:|---:|---:|
| **Hub, Holy Site or Harbor family** | **601** | **141** | **69** | **51** |
| Quarter unfinished / both / only customer unfinished | 55 / 30 / 75 | 4 / 0 / 10 | 13 / 4 / 6 | 1 / 0 / 5 |
| District damage | 79 | 4 | 8 | 1 |
| Base absent / present but inactive | 159 / 23 | 67 / 9 | 16 / 2 | 11 / 2 |
| Need both buildings / seller only / buyer only | 36 / 35 / 0 | 9 / 6 / 2 | 7 / 4 / 0 | 1 / 2 / 2 |
| Building damage | 8 | 0 | 3 | 1 |
| Equipped | 101 | 30 | 6 | 25 |
| **City Center** | **1,013** | **321** | **147** | **98** |
| Quarter unfinished / district damage | 281 / 108 | 17 / 8 | 47 / 22 | 7 / 3 |
| Base absent / present but inactive | 225 / 74 | 123 / 34 | 20 / 12 | 29 / 7 |
| Need both buildings / seller only / buyer only | 63 / 19 / 35 | 6 / 7 / 3 | 16 / 3 / 3 | 1 / 4 / 0 |
| Building damage | 21 | 12 | 4 | 2 |
| Equipped | 187 | 111 | 20 | 45 |

The first two columns use closeTrade plus lifecycle1 on Workshop and
lifecycle1 on standalone. The last two use seed 101226097. Prioritise
foundation work and retaining the last deposit in both placement orders.
When both hosts and supply work in Workshop, the main one-sided Stage 3
gap is on the producer side. Granaries still matter for Stage 2.

Cross-city customers accounted for 189 of 353 standalone exchange2
Sacristan turns. The Holy Site on 2564 preceded Tailors on 2490 (148
turns). In the other order, Tailors on 2805 served a neighboring Holy
Site on 2880 for 41 turns in addition to its local Temple. Keep both
orders and compare actual district locations even when two cities have
their own customer of the same type.

### Roxburgh repaired its Wind Mill

The [repair trial](../../tools/native_ai/late_placement/lite_repair_forecast.py)
reloaded Workshop 81226097 from the same `closeTrade` T150 save
through T175. Both corrected pins used the same cross-city lookup
and inverse building requirement with `MustBeFunctioning=1`. Both
could legally repair the Wind Mill beside the functioning Granary.
Only `restorePairplot` offered the ordinary closing grade for the repair.

| What the city did | restoreOffplot | restorePairplot |
|---|---|---|
| T152 selection | Industrial Zone project | Wind Mill repair, contract 4702 |
| T153 Wind Mill | Still damaged | +144 private preview and work in the queue |
| T154–175 Storekeeper on this pair | 0 turns | 22 turns |
| All cities, Storekeeper | 146 | 174 |
| All cities, Innkeeper / Sacristan | 172 / 25 | 172 / 25 |
| All Service turns | 343 | 371 |

Contract 4702 has a cancellation row on T153. The separate production
queue shows the Mill on T153, the building was functioning on T154
and the original link (851979 to 786442) operated every remaining turn.
The extra six Storekeeper turns came from Forres, where the control lost
its Water Mill on T170. Credit the repair at Roxburgh with 22.

The shared planner now offers this grade on either side of an actual
Stage 2 or 3 Service trade. Both districts must be complete and healthy,
with working Base supply and the undamaged building operating on its
mapped tile. Only the local queue can receive the offer. SQL closes
both private forecasts as soon as the repaired building works. The
customer-side and simultaneous-damage cases have offline coverage.
Follow customer-side restoration in a live game separately.

### Can an earlier improvement protect the only Base?

Compare foundations with 100 observed turns available on Online speed
(placed by T151, inclusive). Use the current plot occupant to attribute
each supplier loss in `base_loss_cohort`. Count each
producer district ID once per turn with any operating Service, including
its first turn. Group by Base count and the recorded `baseWorking` value
at placement. A nonworking deposit can include pillaged improvements.

| Three matched seeds through T250 | Initial Base | Foundations | Lost last Base in 100 turns | Of those, harvest | Opened a Service | Turns operating |
|---|---|---:|---:|---:|---:|---:|
| Workshop, closeTrade and lifecycle1 pooled | One nonworking | 138 | 58 | 15 | 25 | 601 |
| Workshop | One working | 107 | 23 | 2 | 24 | 775 |
| Workshop | Multiple | 26 | 3 | 0 | 13 | 567 |
| Standalone lifecycle1 | One nonworking | 42 | 18 | 2 | 9 | 308 |
| Standalone | One working | 23 | 5 | 0 | 11 | 742 |
| Standalone | Multiple | 6 | 1 | 1 | 3 | 181 |

Both stacks lost the last deposit about twice as often when a single
Base was still idle. Multiple-Base sites were especially productive in
the Workshop sample. Location, industry and founding turn also vary.
Give redundancy weight when choosing among real alternatives, and
intervene early where only one deposit exists.

### When does supply translate into a Service?

The same 100-turn windows in `first_100_turns_by_readiness` show how
often a foundation operated any Service at least once. Several active
customers on one turn still count as one operating producer-turn.

| Industry | Profile | One nonworking | One working | Multiple |
|---|---|---:|---:|---:|
| Bakers | Workshop | 24/101 | 18/51 | 12/25 |
| Bakers | Standalone | 8/23 | 7/11 | 3/5 |
| Tailors | Workshop | 1/37 | 6/56 | 1/1 |
| Tailors | Standalone | 1/19 | 4/12 | 0/1 |

For Bakers, look for working or backup supply. For Tailors, look for
the actual customer first. Across the six Workshop games, 8/25 Tailors
founded next to a Holy Site or Lavra ran Sacristan by T250 (632 Service
turns), compared with 1/116 elsewhere (72). Standalone recorded 3/4
(306) and 2/44 (118). This second comparison uses the full game and
the `service_by_starting_host` report in `vocabulary_outcomes.py`.
The single multi-Base Tailors in each profile gives little guidance on
the value of redundancy for that industry.

**Meroë, Workshop 101226097.** Both arms had a Holy Site on 2301
and founded Bakers on 2447. In closeTrade the Oracle contract was
cancelled on T36. Tailors followed on 2375 at T78. In exchange2 the
planner backed Tailors on 2375 through T27. The city started the Oracle
on T32, the plan ended on T33 and the Oracle finished on T41. The
Forbidden City entered production on T81 and the T82 supplier watch
found a Wonder over Flax 2448. In lifecycle1 a Hub took that same Flax
on T135, cutting supply to both Quarters. Check footprint survival and
shared inputs together when comparing new plans.

**Kawa, 101226097, Problems 2.2 and 3.2.** In [the exchange2 game](architecture.md#first-full-workshop-game-with-exchange2)
the only Rice at 2436 was harvested within seven turns of foundation.
The Workshop later reported a Golf Course on that tile when placing
the Aerodrome. To identify the original Builder order, replay the
verified pre-recovery T100 archive through T115 with
`lite_supplier_job.py STUDY --run`. Compare the first decision,
reservation, harvest or improvement, and competing jobs across player 5.

Both controller pins register the same Improvements strategies from
`CSC_AI_LightSupply`. Only the treatment answers yes during an
eight-turn window for the selected layout's sole legal supplier job,
while the tile stays bare and owned. The diagnostic uses 90, the Farm
preference in the subscribed `RH_Trait_Leader.sql` list
`RHGrowthImprovements`. Kawa alone triggers the test. The resulting
preference applies to that improvement type across the player. Keep
the experiment outside the shipped policy until the effect is known.

## Does a prepared cue reach the Workshop choice?

On 101226097, `layoutfit1` and `lifecycle1` used the same Workshop opening.
Both finished T250 with 249 common Service readings and 194 comparable
popup-free intervals. The layout game resumed from its T150 save.

| Measure | Shared Lite | Earlier customer planning and layout ranking |
|---|---:|---:|
| Storekeeper turns | 762 | 402 |
| Innkeeper turns | 39 | 90 |
| Dockmaster turns | 0 | 30 |
| Total | 801 | 522 |
| First Storekeeper | T76 | T137 |
| Lost the last Base / initially supplied | 20/71 | 16/64 |
| Average seconds | 8.51 | 7.51 |

The layout game recorded 131 signed site recommendations before ordinary
production admission. Collapse renewals to the first preparation of each
customer type in each city, then read the last completed review in Lua
log order before that city's next ordinary K243 placement. Of 31 city/type
combinations, 25 had a later decision, covering 23 distinct placements.

| Last review before placement | Cases | Chose that type | Chose exact signed target |
|---|---:|---:|---:|
| Signed cue still present | 13 | 5 | 4 |
| Replaced by a single clue for the same type | 1 | 0 | 0 |
| Replaced by another customer type | 3 | 0 | 0 |
| Search failed for the same type | 2 | 0 | 0 |
| No customer cue recorded | 6 | 1 | 0 |

This covers all prepared customers, including supplier jobs and adjacent
Quarters belonging to another city. The earlier cohort follows only early
working suppliers for Innkeeper and Sacristan. Use
`vocabulary_outcomes.read(...)["workshop_customer_choices"]` for the
broader comparison. Publication alone cannot identify the winning margin.

**Open-slot experiment.** In Workshop v5.222, RH_m028.City at 8540 tests
free population slots and its own eligible types. At 8655 it tests
CanHaveDistrict on the tile. A stock CanProduce answer is absent from
that comparison. Lite allowed advance preparation while the city was full
but withdrew that permission as a slot opened. The Workshop-only change
from `sharedhosts1` to `openslot1` allows a fresh legal and competitive
site review in that gap. The trace marker `CSC_LITE_OPEN_SLOT_SITE`
identifies that specific situation. A replay must establish its frequency.
Standalone keeps the original queue and imminent growth checks.

**A second delay occurs after placement.** The first seven Bakers
foundations used the same tiles by T29. At T125, 11/16 Bakers next to an
owned Base and City Center were operational districts in the shared game
versus 3/13 in the layout game. Nine versus three also had working supply.
Stirling's Bakers on (69,20) started receiving Production at T42 under
shared Lite. In the layout game its Campus contract was cancelled at T39
and completed at T44. The Workshop released the original Bakers at T71.
The T102 Bakers production belonged to a replacement on (67,22). The
city's first signed customer cue came at T52. The earlier divergence
rules out attributing the initial Campus delay to that local clue.

## What actually won the next slot?

The order below follows Workshop item 3840533557 v5.222, file
`core/Strategies/m01/m03/m13/RH_m028.lua` (SHA-256 starts `5dd285f5b676`).
Recheck those functions when the Workshop package changes.

1. Lite publishes on OnGameTurnStarted. Growth can mark a city due for
   review. RHAI5's OnPlayerTurn runs once per player on PlayerTurnActivated
   (9409, 9822). Check the order in Lua.log on that turn. A clue can remain
   useful for many turns if the map still matches it.
2. Player surveys cities and resolves eligible types through Catalogue
   (3831). Rejoin, ReGive, WonderFix and FreeRecv can change the layout
   before City runs (9252–9271). City checks available population slots,
   Wonder holds, imminent unlocks and reservations before scoring sites
   (8540–8643). A qualifying kept candidate beats an unkept one first
   (8681–8690). This includes the designated Government Plaza city. Some
   inland Harbors get similar precedence.
3. Ordinary placements compare TypeScore plus TileScore in a single pass.
   The former includes strategic direction, Gold pressure, coastal access,
   beliefs and other city and empire priorities (3738). Adj sums registered
   yields and separates RH_YIELD_LAST_RESORT (720–723, 2418). Each point
   of CSC adjacency returned by the plot therefore normally contributes
   6 points, or 7.2 for a Harbor or Commercial Hub before other multipliers
   (511, 4831). Reaching +4 adds 6 more for a Commercial Hub or Holy Site
   (461, 4807). Land costs, clusters, saved sites and competing uses matter.
   The built-in +15 pair preference is for a missing giver beside an
   existing unique receiver (1556, 3791, 8588).
4. Some customers are filtered before that calculation. Ordinary Water
   Parks wait for the player's Renaissance. Earlier ordinary Entertainment
   Complexes require the chosen city, no existing complex in the empire
   and a Colosseum site (4062, 8945, 8651–8660). A larger placement cue
   cannot change an eligibility check.
5. After placement Civ decides what enters production. RH's Started
   (4922) checks the current item, its progress marker or existing work.
   FreeRecv (5299) can release an older unstarted foundation when another
   use qualifies. The separate RH_DistrictPlanner.sql production strategies
   favour specific vanilla types. The nine named lists omit CSC Quarters.

**Workshop 101226097, layoutfit1.** The 13 cases above with a surviving
signed cue produced four exact placements and one more matching type in
another spot. The other eight went to two Industrial Zones, two Quarters,
a Government Plaza, a Campus, a Holy Site and a Commercial Hub. The last
two displaced cues for *other* mapped customers. The comparison reader
records the winning type weight, final score, priority and last review.
K243 has no losing scores.

| City | Last clue | Next ordinary decision |
|---|---|---|
| Stirling | T52 Commercial Hub | T52 Government Plaza, explicit priority, 32.3 |
| Texcoco | T102 Commercial Hub | T103 Hub at a different site, 41.0 |
| Napata | T113 Commercial Hub | T124 exact Hub, 46.0 |
| Forres | T195 Commercial Hub | T203 Tailors, 80.3 including 12 summed adjacency and zero type weight |

Use the next comparable slot to recheck a reserved city's opportunity.
Where a Quarter wins instead, compare the return from a second foundation
against completing an existing pair before raising customer weights.

## Can an early Mill forecast get an existing Quarter started?

**12 December 2026, Problem 1.6.** On Workshop 101226097, the
[first-work experiment](../../tools/native_ai/late_placement/lite_foundation_forecast.py)
increased the private forecast for one future producer by 960. Through
T75 both runs had identical city decisions (3,798 rows) and Production
records (1,603 rows). The five eligible foundations received no work.
Leave the increase out of Lite.

Both runs began on opening save `5e55e82d5221`. All 13 ordinary Quarter
foundations matched by player, city, district type, plot and start turn.
A working Base, intact customer district and working or buildable Stage 2
buyer qualified a site. Across seven offers the seller tech was locked
six times at publication. The UI read +960 twice in Stirling and once
each in Meroë, Kerma and Roxburgh. All five readings showed zero realised
yield. The [offer reader](../../tools/native_ai/late_placement/lite_first_work_windows.py)
found no prior queue spending on the eligible foundations, so the older
progress check did not misclassify a known start here.

| City and original site | Offer start and withdrawal | Other district submissions strictly inside the window |
|---|---|---|
| Stirling 1549 | T24–61 | Campus three times, Holy Site three times |
| Meroë 2447 | T23–24 and T74 through endpoint | None |
| Napata 1932 | T44–47 and T59–60 | None |
| Kerma 2077 | T63 through endpoint | Holy Site |
| Roxburgh 959 | T63 through endpoint | Aqueduct at 23,602, 21,732 and 23,142 |

Submissions on the opening or withdrawal turn are ambiguous. Napata's
T59 Government Plaza and Campus, and Stirling's T61 Government Plaza,
fall on those boundaries. Stirling first submitted Bakers for 13,817
on T70 and released the original foundation on T71.

## A direct signal got three Quarters into production

**12 December, Problem 1.6.** [The controller trial](../../tools/native_ai/late_placement/lite_first_work_direct.py)
reused opening `5e55e82d5221` on Workshop 101226097. Both arms used
the corrected progress check and loaded a separate private adjacency
yield at weight 1,024. Only `worksite1024` switched the rule on. One raw
point limits what the Workshop placement script sees. Civ applies its
own weight when comparing district value. The high weight tests whether
the district decision responds at all. It stays outside the mod.

**Napata is the clean comparison.** The T29 Bakers foundation on 1932
had the same ID 393221 in both games. Lite offered it on T44 with
working supply, a buildable customer building and the Wind Mill still
locked. The next reading showed one private point against zero in the
control. The first difference in the city decision logs was a Bakers
submission at **15,850 on T45**. Napata continued the Shrine. Its later
district requests reached 24,204 on T62 and 32,667 on T67 before it
selected Bakers on T71.

| Five AI majors through T75 | worksite0 | worksite1024 |
|---|---:|---:|
| Ordinary Workshop Quarter foundations | 13 | 13 |
| Quarter submissions including renewals | 1 | 9 |
| Selected and completed Quarters | 0 | 3 |
| Completed Stage 2 producers | 0 | 1 |
| Settler orders reaching their Production cost | 11 | 11 |
| Cities / population | 27 / 116 | 24 / 110 |
| Production per turn at T75 | 282 | 266 |

Eleven foundations matched by player, city, type, plot and start.
The three finishes all belonged to this set. Stirling first spent on
1549 on T60 and completed that turn. Roxburgh spent on 959 on T58,
finished on T60 and funded its Water Mill on T66–68. Napata spent
on T72 and finished on T73. By T75 Napata and Roxburgh had working Base.
Stirling had lost its working supplier.

The private preview was positive in Napata and Meroë. Stirling read
zero throughout. Roxburgh's brief offer also read zero before the
write and at the next check. Its first offer moved from T63 to T56
and its district ID differed across runs. Treat those two finishes as
later game outcomes. For calibration, first test the T45 submission at
lower weights. Check the counted contacts against Civ's actual preview
before extending the rule. Keep expansion and ordinary district work
in the comparison because the larger signal changed other choices too.
Source files are `101226097/worksite-comparison.json`, the native logs
and both T75 censuses.

The [calibration replay](../../tools/native_ai/late_placement/lite_worksite_calibration.py)
limits the experiment to the original Napata district. Run
`lite_worksite_calibration.py STUDY --weight 256 --run`. Both sides
use SQL `7beb05d05bdf`. The control and treatment differ only by a Lua
switch. Check `napata256-outcome.json` for the first differing decision,
the independent preview, first Production and the original completion.
Try 512 if the lower weight reaches the preview without advancing work.
The city and district filters belong exclusively to this test.
