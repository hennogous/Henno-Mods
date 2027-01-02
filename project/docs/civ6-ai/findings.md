# CSC findings and evidence

## AI-C239 — Real Service districts attracted workers at both subsidy rates

2 January 2027, 14.3. In a [fixed-turn comparison](food-subsidies-20270102.md#citizen-assignment)
two AI capitals assigned 0, 5 and 8 Holy Site workers at +0, +1 and +2.
Moving workers reduced combined Food at +1 and Production at both rates.
One city lost population on withdrawal in ordinary turns. The promotion
property was controlled. Governor selection was outside the test.

## AI-C238 — Subsidised host districts attracted specialists

2 January 2027, 14.3. Three AI capitals with simulated Service slots went
from 4 to 22 specialists after one turn with +2 native Food per worker.
One lost population on withdrawal. The [controlled study](food-subsidies-20270102.md)
measured assignment and payout only. See AI-C239 for the implemented rates.

## AI-C237 — Strong customer prices reached their plots more often than their district types were selected

15 December 2026. Problems 2.1 and 14.1. On 131226127 the integrated
standalone policy upgraded 22 customer opportunities with working supply
and an available offer by T220. By T250 the AI founded 12 of these
districts. Eleven used an upgraded plot and ten hosted a Service. Keep
the signed site pricing for the next comparison. Look at competing
district choices and the timing of the missing producer or buyer before
raising the price further. [First integrated game](standalone-lite-investment-matrix.md#map-131226127)

## AI-C236 — Texcoco needed the Hub signal before the district request

15 December 2026. Problems 2.1 and 14.1. In two replays of the same
T75 save, a signed weight-18 offer starting on T90 placed the Commercial
Hub beside Bakers. Starting on T92 left it on a different site. Both
submitted contract 1492 on T91 and founded on T93. The T90 arm delivered
three Innkeeper turns by T101. Keep the queue-head trigger and check
the placement preview before the first matching contract.
[Price, timing and active Service](standalone-lite-customers.md#the-placement-signal-has-to-precede-the-nomination)

## AI-C235 — Earlier Wheat repair restored Storekeeper and Innkeeper

14 December 2026. Problems 3.2 and 13.1. Increasing the civic-gated
Farm adjacency from two to six changed Buhen's T201 reservation from
a Solar Farm to the damaged Wheat Farm. A Builder repaired it on T203.
Both Services ran for 18 turns through T221. The matched control first
reserved the repair on T216 and neither Service resumed by the cutoff.
[Reservation, execution and active links](standalone-lite-supply.md#a-farm-repair-restored-two-services-in-buhen)

## AI-C234 — A potential Shrine changed the district proposed in Sarpsborg

13 December 2026. Problems 2.1 and 14.1. On the same T100 save,
contract 1726 switched from Campus (971) to Holy Site (1,110) when
Sarpsborg received 48 private forecast units on its future Shrine.
The intended Holy Site tied for best ordinary Faith at +3. No foundation
appeared through T112. In the automatic replay Sarpsborg started the
intended site on T116 and completed it T122.
[Site and contract comparison](standalone-lite-customers.md)

## AI-C233 — Two ready theaters brought Opera and Ballet forward

13 December 2026. Problems 6.1, 9.1 and 12.1. Standalone Lite reads
the Service attachments for the exact producer, customer, materials and
research. Two ready Stage Manager links triggered one topic on T166.
Flat 100-unit offers changed the civic score but lost. At 400 per link
Montezuma chose the civic on T182 and both links operated T183–200,
adding 36 link-turns. Keep cost scaling and check the remaining stages
and technology choices in future games.
[Three matched replays](standalone-lite-unlocks.md)

## AI-C232 — Standalone Lite operated more chains with fewer foundations

13 December 2026. Problems 1.8, 2.2, 3.2, 13 and 14. On three paired
Small Continents maps with Apothecaries and the wildcard fix,
`supply1` produced 63 distinct links from 144 foundations versus
50 from 151 for `exchange19`. In the first 100 turns after eligible
supplied starts, recorded decisions cost the last Base at 6/66 versus
11/68. Roxburgh demonstrated a change in the chosen district after a
stronger no-Base penalty. Retain the combined policy. The games gave
no independent activation of the extra sole-job guard and no Stage 4
operation. [Matched outcomes and replay evidence](standalone-lite-supply.md)

## AI-C231 — The calibrated planner produced more supplied pairs in both matched games

25 November 2026, roadmap Problems 1 and 2. Four matched Online Small
Continents games on CSC `2640d4d3` and GameCore `4de40abf…` reached
turn 250. With the layout planner enabled, customer pairs with working
Base rose 15 → 26 standalone and 9 → 18 with City Lights. Pairs also
operating a mapped buyer rose 13 → 18 and 8 → 11. City Lights supplied
Rural pairs rose 4 → 12. Stronger competing districts continued to win
same-site and city-wide native comparisons. The measured guidance
increase averaged under one second per turn in both setups. Total turn
time rose 10% and 18% respectively. The planner ships for the confirmed
single-player publisher. The City Lights exact conversion after a first
foundation fell from 4/40 to 5/61, a priority for further calibration.
[Matched outcomes and saves](../research/mods/city-lights-ai-placement-20261116.md#final-calibrated-turn-250-qualification).

## AI-C230 — A paid customer bid led to a working Bakers layout

25 November 2026, roadmap 1.5, 1.6 and 2.1. On a prepared turn-150 Meroë
save, the rotating planner appraised owned Hub 2810 and purchasable Hub
2660 for the same city and district. The calibrated candidate credited a
quarter of the linked margin after the land charge. Packet 2's +9,826 Q8
reached the first native selection and Hub 2660 won. The AI requested
that site on 150, paid 35 Gold on 151, founded it on 152 and completed
the link to Bakers 2735 on 154. Two mapped Base suppliers stayed working
through 161. The rotation-only copy used owned plot 2810. The city census,
treasury and opening publication matched across copies. This demonstrates
the ordinary customer purchase path on the prepared board with CSC
`2640d4d3`, Dev CE `120fbea9…` and GameCore `4de40abf…`.
[Replay, score accounting and purchase chronology](../research/mods/city-lights-ai-placement-20261116.md#calibrated-paid-credit-led-to-a-supplied-mero%C3%AB-hub).

## AI-C229 — A viable substitute lets a different investment use the original customer tile

24 November 2026, roadmap 1.6 and 2.1. In the matched City Lights
Continents game, the candidate left Oslo's original Hub footprint 1676
without a scarcity charge on turns 66–67 because 1677 could replace it.
Norway built Chichen Itza on 1676 and completed its Bakers–Hub pair on
1602 and 1677. The new Hub had a working Market on turn 173. The control
used the same Bakers tile, with its Hub on 1676 and a Rural Community
on 1677. The short Rustavi replay separately recorded the zero-charge
decision with a comparable substitute. The observed examples use the
24 November pinned CSC packages and GameCore `4de40abf…`.
[Short and full-game evidence](../research/mods/city-lights-ai-placement-20261116.md#oslo-completed-the-layout-on-a-released-hubs-substitute).

## AI-C228 — Both anchored placement orders can price competing use of a footprint

22 November 2026, roadmap 1.2 and 2.1. The optional prototype reuses the
gameplay transaction model and ordinary district score consumers. In the
matched Pangaea replay the engine applied 38 of 60 sampled Quarter-first
deductions. In the Continents capacity fixture an existing Hub anchored
Tailors plot 2581. The engine applied all eight sampled customer-first
deductions. The natural replay pairs ended with equal physical connections.
The prototype stays opt-in while we test changes to a native choice and
measure conversion in ordinary games.
[Implementation, timings and test evidence](../research/mods/csc-ai-stage-investments-20261121.md#anchored-connection-prototype).

## AI-C227 — Inland Tailors have legal customer windows that close without a connection

22 November 2026, roadmap 1.2 and 2.1. In the three guided turn-250 games,
six of the seven Tailors with no Stage 3 customer district had a legal
adjacent option, positive offers and native score observations. Five lost
at least one candidate footprint to another construction. Pangaea Sparda's
linked Holy Site had 716.2 utility after its bid and lost to a nonadjacent
820.8 site, which the city built. Six of seven endpoint Stage 3 links came
from customer-first foundations. The next shared placement question is how
to carry viable links across both district choices and price displacement.
[Exact clocks, sites and evidence](../research/mods/csc-ai-stage-investments-20261121.md#inland-customer-placement-during-the-game).

## AI-C226 — Broadway completed at the credited site and paid both sides

22 November 2026, roadmap 11.2. Both copies of the controlled Hagmatana
replay held Preah Vihear's Mass Media from turns 125–168. The only bid
difference was the intended Broadway tile. The treatment applied 26 exact
writes of 6,144 Q8 and the contract rose from 660 to 684 utility. Both arms
chose it on 150, founded on 1354 on 151 and finished on 168. The Fashion
House received +2 Production and Broadway +2 Culture on twelve consecutive
observations from turn 169 to 180. The earlier unrestricted pairs show the
world race still cancelling the credited investment when a rival finishes.
[Exact plot, queue and transaction evidence](../research/mods/csc-ai-stage-investments-20261121.md#broadway-completion-and-payment-with-the-recurring-rival-held).

## AI-C225 — A bounded Broadway plot credit carries into the Wonder contract

22 November 2026, roadmap 11.2. Matched Pangaea replays supplied the same
legal Broadway, Theater and working Tailors layout. The treatment applied
6,144 Q8 to the exact Broadway plot in 17 native comparisons. Hagmatana's
Wonder contract went from 878 to 902 utility at the same submission clock.
Both chose it on 158 and lost the world race to Preah Vihear on 163. Both
closed at 176 with no Hagmatana payment. The earlier pair had 26 exact
increases and the same +24 contract change. It chose Broadway on 150 and
used the exact plot on 151 before Preah Vihear won on 161. The payment
diagnostic holds that one rival's unlocking civic on both copies.
[Exact plot receipt, contract and competition](../research/mods/csc-ai-stage-investments-20261121.md#matched-turn-142-placement-credit-and-the-wonder-race).

## AI-C224 — A ready Sacristan chain reached the Divine Right comparison and operated

22 November 2026, roadmap 9.1. Two copies of the same Fractal world reached
turn 55 with zero Culture invested in Divine Right. Both received the same
missing buildings. The control withheld only the target Service credit. The
treatment published 15 bids. Native receipts applied three, with Divine
Right recorded as the immediate step at the last comparison. Both copies
completed it on 71 and the exact Tailors–Temple link operated on nine shared
observations from 71 through 81. Native district IDs tied the operating link
to the prepared plots. The earlier turn-70 test began after the choice and
recorded the effect without a native bid comparison.
[Matched research and Service evidence](../research/mods/csc-ai-stage-investments-20261121.md#kishs-sacristan-before-the-civic-choice).

## AI-C223 — Guided chains operated more often across the three matched seeds

22 November 2026. Continents, Fractal and Pangaea reached Online turn 250
with the same verified opening and mod stack within each pair. Guided Pangaea
resumed from its exact turn-200 save after the hidden observer invitation.
Combined guidance took completed Quarters from 76 to 56, working Base links
from six to 55, and active Service links from one to 54 on 598 shared clocks.
The guided games recorded no Dockmaster or Stage 4 Services. Their Tailors
had five Sacristans and four legal work-needed Stage 2 Base cases that missed
the ten-turn deadline. [Detailed benchmark and supplier timing](../research/mods/csc-ai-stage-investments-20261121.md#combined-benchmark-results).

## AI-C222 — Later customer bids can reach construction and pay both sides

22 November 2026. In the ordinary Fractal combined run, CE applied Urumqi's
Market and Qaraqorum's Zoo bids to their exact building decisions. The native
queues finished them on turns 205 and 213. The turn-250 census verified payment
on both sides from the adjacent Bakery and Café, respectively. Several other
customer offers expired while their city selected competing work. The same
run recorded no exact Wonder tile matches, despite repeated site publications.
[Normal-start evidence](../research/mods/csc-ai-stage-investments-20261121.md#fractal-through-turn-250).

## AI-C221 — Reusing exact joint plans cuts guidance processing on Pangaea

18 November 2026. A read-only turn-200 comparison with two original AI
players verifies equal bids, forecasts and outcomes for the joint search.
The fresh turn-250 Pangaea run, with only the model changed in the package,
reduces full-publisher average and peak wall time by 40.3% and 44.3%.
All 250 publications succeed and all 25 original-AI Quarter foundations
match by turn, owner, city, type and plot.
[Optimization and measurements](../research/mods/csc-ai-joint-guidance-performance-20261118.md).

## AI-C220 — Mapped Wonders can receive a bounded positive plot offer

18 November 2026. The Lua adapter derives exact Wonder partners from the
generated sales table and offers 4–8 utility on eligible plots beside
functioning Quarters. CE uses the existing Wonder plot call site, caps the
increase at 1/32 of the positive native value and applies supplier protection
first. REA confirms the installed XP2 call and row store. Lua and native build
checks pass. Live positive receipts and reservation changes remain open.
The follow-up calibration raises the offer bands to 8, 16 and 24 utility, with
a native cap of 1/12 of the positive original score.
The Online Pangaea 250 test then logged 173 nonempty publications and zero
matching or boosted native rows. None of the 15 distinct mapped-Wonder
reservation keys observed for the original AIs bordered an owned Tailors
Quarter at reservation.
[Implementation and static evidence](../research/mods/csc-ai-wonder-placement-20261118.md).

## AI-C219 — Bakers and Tailors forecasts group effects by Service and physical host

18 November 2026. The loaded modifier graph plus the new shared host registry
compiles to 10 standard Service variants and 33 effect bindings. Leugi's
Garden District adds a variant and two bindings. The Wonder READY gates resolve
to completed adjacent Wonders in the forecast, with the producer and civic
gates retained. The Housing proxy pools the city stacks and prices the
resulting growth relief in native Food units. Citizen slots are captured as
capacity. Verified against the loaded graph in SQLite and the production Lua
forecast and gameplay fixtures. Live bid calibration and outcome checks remain
open. [Coverage and tests](../research/mods/csc-ai-bakers-tailors-service-catalogue-20261118.md).

## AI-C218 — Native-priced Services change complete Quarter bids and queue opportunity cost

18 November2026. Main CSC/qualified CE00edf646, unchanged saved-world checks at100
and250. Gameplay attachment discovery supplies27 Service bindings; ordinary
Quarter worlds price growth, GPP, venue Tourism and current-output Faith/naval
benefits. Two Bakers calculated entries gain3018Q8 each. Two Tailors entries
lose687Q8: another Bakers chain's growth/Engineer streams move from relative5
to7. Both Service pricing modes repeat their complete results B/A/A/B; no native
packet or world order is published. Final native sessions close/restore with0
turns advanced and source structure matched.

The ordinary heuristic cap excludes signed Service marginal before capping and
adds it once after. Base/quality/economics/material and CE limits remain. Mean
diagnostic economic player pass rises0.380→0.449s at100 and1.739→2.164s at250;
whole-turn overhead is unmeasured. Housing and Wonder-property coverage, actual
changed native selection/foundation and full-game outcomes remain open14.3.

[Implementation, source identities and results](../research/mods/csc-ai-service-valuation-implementation-20261118.md).

## AI-C217 — Current supplier policy has persistent producer-only Tailors cases

18 November2026. Source audit and three completed treatment250 censuses.
Seven completed, healthy Quarters have an operating Stage2 producer and recorded
Base, but no working Base improvement: five Bakers and two Tailors. Pangaea's
Tailors1753 has a working Workshop and non-working Sheep1680 in every census
from100 through250. The shared policy already supports producer-only work at26
utility, rising to56 with a working Stage2 customer. The next3.1 investigation
follows this exact job through eligibility, publication, assignment/recruitment
and physical work. No policy change or new game was made in this initial audit.

[Cases, source path and bounded next experiment](../research/mods/csc-ai-material-development-audit-20261118.md).

## AI-C216 — Combined customer guidance changes a close Hub choice through foundation

17 November2026,2.1. Current150 save/qualifiedCE/main7ea adapter in both arms.
Disabling Bakers→Hub private rule amount selects unlinked2377=288287Q8 at150;
normal1 selects linked2227=294684Q8. Each selected footprint is physically
founded151. Both close/restore0 and qualify. No forced bid/order/foundation.
The zero row also removes this edge from Lua's positive-rule reverse candidate
graph, so this is combined-edge ablation, not isolated SQL causality. Gameplay
transactions/coefs unchanged; future isolated-channel tests must preserve graph
independently of amplitude. Buffalo separately verifies scheduler delivery,
stronger-site preservation, post-foundation withdrawal and unchanged forecast
budget. The preselected fresh three-map matched campaign is the remaining
outcome gate. [Evidence and campaign](../research/mods/csc-ai-customer-scheduling-20261117.md).

## AI-C215 — Fresh customer residual reaches the comparison; stronger Buffalo site wins

17 November2026,2.1. Matched main-adapter150–160 arms close/restore and qualify.
Buffalo's baseline omits linked Hub2017 at156; pair-first publishes15,978Q8.
CE gen16/v7 early write259564→275542 ordinal862, cache421150 ordinal982,
winner2015=470990 ordinal1007 match independent native call156. Final losing
cell gains exactly15978Q8 vs control405172. Winner still leads194.688utility,
founds158; customer group removed159. The linked farm has substantial native
site opportunity cost. Coverage123/164→164/164 at474 forecasts;100/100 selected
types/sites retained,98/100 scores; average2.579→2.480s/max3.368→3.192s.
No coefficient increase. Next bounded positive switch-through-foundation test
uses current Magdeburg world with only SQL0/1 varying, attributed separately.
[Delivery, construction, timing and gate](../research/mods/csc-ai-customer-scheduling-20261117.md).

## AI-C214 — Pair-first scheduling broadens fresh coverage without disturbing a good Hub

17 November2026,2.1. Matched150–155 control/treatment differ only in main CSC
adapter, with SQL1/CE/economics fixed. Group visits68/92→92/92 at264 total
forecasts/max16 per player; all44 native decisions and selected scores match.
Magdeburg's linked Hub2227 wins150 at294,684Q8, contract2994 begins151 in both.
Full selector matrix retained. Publication151–155 averages2.461→2.455s, maxima
2.641→2.579s; zero faults, closed/restored0. This qualifies broader coverage and
preservation; switching/stronger-site controls and final games remain open.
[Pilot, next window and storage retirement](../research/mods/csc-ai-customer-scheduling-20261117.md).

## AI-C213 — Astra prioritizes fresh customer-comparison coverage under the same budget

17 November2026,2.1. Independent source/evidence review recommends reference+
one challenger per city/type before extra alternatives, singleton skips and fair
plot rotation under the existing16-world limit. Retain/revalidate candidate
identities as scheduling hints, not old signed scores or reservations. Current
work counters visit2,787/3,645 repeated group windows; this is not a decision-miss
rate and packet expiry does not imply native cache erasure. First qualify a
short matched owned/legal case through fresh valuation, native choice/foundation,
better-ordinary-site control and invalidation, retaining SQL+1 and current costs.
Then bridge both foundation orders, audit ordinary calibration where bids lose,
and add customer acquisition if frontier opportunities warrant it. Services stay
deferred. No policy/game/native change; proposed next slice.
[Astra recommendation and gates](../research/mods/csc-ai-customer-coordination-review-20261117.md).

## AI-C212 — Customer connections are modest; capture inflated earlier totals

17 November2026,2.1. Latest Continents250 physical sites:3/16 Hubs adjacent to
mapped Quarters,1/10 Entertainment/Hippodromes,1/7 Holy Sites,2/31 Theaters,
0/10 Water Parks,0/13 Harbors; CL urban sales7/28 and rural goods providers4/37.
All3 Hubs and the Entertainment Complex follow a Quarter; one Theater follows
and one precedes; Holy Site precedes. Full-map denominators include cities
without Quarters. Capture-deduplication corrects42 owner-specific records to35
physical pairs, and24 non-City-Center records to20 (12 Quarter-first/eight
customer-first). Private-yield foundations remain11, prior economic links five,
exact forward/reverse matches two each. Previous reference corrects20→19 pairs.
Analyzer v2 retains player-specific evidence but counts physical sites once.
[Breakdown and correction](../research/mods/csc-ai-customer-placement-breakdown-20261117.md).

## AI-C211 — Perth's delivered Tailors value loses the district comparison

17 November2026, Problems1.4/1.6/2.1. Recorded-only analysis pairs74 native city
selections with CE journal winners.57 have a fresh target-cell write before
the winner in the same generation;20 are positive. All20 exactly equal the
published Quarter bid and all lose to a higher district value.42 receipt writes,
zero Tailors district wins, zero submitted requests and zero foundations.
The site is+1 until Harbor foundation142, then+2; CL Rural Community C foundation
203 raises it to+3 at204. First positive+3 offer214 loses1,574 to Campus3,696.
At150 a+2 offer684 loses to Rural Community2,468. Removing only the quality cap
would not reverse any of those20 numeric comparisons. Four policy withdrawals
are explicit negative-economic decisions, including staffed-footprint costs.
Perth's delivery question is answered; next audit ordinary benefit/cost pricing
against competing investments. No new game/native patch/tuning change.
[Exact comparisons and correction](../research/mods/csc-ai-perth-followthrough-20261117.md).

## AI-C210 — Coastal Tailors opportunities are sparse, with concrete missed layouts

17 November2026, Problems1/2. Shared-controller zero-turn surveys of current
Continents50/250 and earlier Fractal250 close/restore exit0; a previous complete
Continents capture supplies a third map. Coastal material clusters with room
for Quarter/sea Harbor number15→8 on the current world, six on earlier
Continents and five on Fractal. Current50 has no usable owned pair. Fractal250
has two good owned/currently admitted layouts: Opis with a best-equal+3 Harbor,
and Karkar with existing+3 Harbor/Lighthouse and improved Base. Neither has its
Quarter. Current Perth has improved Base and Harbor/Lighthouse beside a+3
Quarter candidate, with42 native score writes but no foundation by250. Dallas's
best-equal+4 Harbor layout is first offered249. Current/earlier Continents'
fully owned/currently admitted pairs instead have weak0-Gold Harbors.
No surveyed world has an actual adjacent Tailors/Harbor pair. Investigate Perth
follow-through before broad bonuses or coastal resource assistance.
[Survey, case plots and provenance](../research/mods/csc-dockmaster-opportunity-survey-20261117.md).

## AI-C209 — Restructured package preserves live guidance and opens Government/Policies

17 November2026, Problems1/2. Same-initial-world Online Continents250 completes
and closes/restores exit0.23 foundations all have Base;21 rate+3+,seven+4+,
three both-material.36/36 native Quarter BEST values exactly match published
bids. Signed customer adjustments record1,204 native writes/zero readback errors.
20 physical non-City-Center Quarter/customer-provider links include12 Quarter-first
and eight customer-first (capture-deduplicated in AI-C212);11 customer foundations expose the native SQL private yield,
five links have prior economic offers, two exact reverse and two logged forward
layout matches. Eight Storekeepers/three Innkeepers operate at250; no Tailors
Harbor link or Dockmaster. Guidance averages1.975s/max3.865s with250-turn coverage.
Actual Government/Policies UI callbacks pass at25 with BRS/EPC and no Lua errors.
The maintained source/action restructure and passive diagnostics are qualified;
durable customer layouts and alternative coverage remain useful follow-ups.
[Results, comparison and diagnostics](../research/mods/csc-ai-restructure-regression-20261117.md).

## AI-C208 — Ordinary-economy guidance completes Continents250 with live delivery and measured cost

17 November2026, Problems1.1–1.8/2.1–2.2. Integrated-only stock-AI Online250
closes/restores exit0.22 foundations all have Base;20 rate+3+,7 rate+4+,5 have
both classes. All82 native Quarter BEST results equal published values. Signed
customer differences yield1,587 sampled combined-entry writes/19 site-win
windows. Eight Storekeepers/two Innkeepers operate at250; native Storekeeper
observation records1,101 chain-turns across9 sources, including5 interrupted
chains that resume. Tailors have4 working Stage2 producers but0 adjacent Harbors;
the Temple-connected Quarter lacks its Stage3 producer.

Full250-turn guidance wall coverage measures2.028s average/4.611s maximum across
five AIs; native managed refresh separately averages12.25ms. Central model has
zero budget failures/unknowns/route overflow; customer admission skips153 options,
with reasons aggregated in its log. Two resource removals are non-last Base;
last owned-class losses follow capture. One30-Gold native Quarter purchase leads
to foundation33/completion35. Same initial world as the historical6-Quarter run;
the complete updated setup produces22. Astra reviews the result. Remaining
Pangaea/Fractal qualification is paused by Henno, not completed.
[Analysis, limits and results](../research/mods/csc-ai-ordinary-economy-continents-20261117.md).


## AI-C207 — Joint route value follows shared readiness and a common amenity baseline

17 November2026, G3. One route pass follows selected shared investments. Actual
native material-count requirements and central improvement ETAs drive source
activation; no worker/input-host gate is borrowed. Amenities pool per owner/city
against acknowledged native counts. Coverage expiry creates no removal or wrap
gain; uncertain route adjustments become neutral beyond coverage. Immediate
district supplier displacement is supported; future-dated destruction is rejected.
64 transaction/113 economy tests and two compact-proof regressions pass. Mature
joint-routes250-02 evaluates22 chains/five players/43 routes in226 bounded trials,
matching10,954 native rows/42,210 property readings; closed/restored0. Native
residual, affected-customer world and complete priced performance remain open.
[Implementation, corrected assumptions and native evidence](../research/mods/csc-joint-route-economy-20261117.md).

## AI-C206 — Shared route facts preserve native payouts and qualify actual windows

17 November2026, G3. Four gameplay-authored channel/binding relationships project
actual native supply gates and80 Gold-on/60 Gold-off payout bits. The scanner,
network receiver, BTS, UnitPanel and SUIA share that read-model. A zero-turn replay
matches67-city legacy packets,43/43 native trader start times and all10,954 native
effect rows; closed/restored0. Foundation import blocking, Bakers/Tailors source
gate differences and modulo32 payouts remain intact. Preview fixes cover Gold
off and missing/pillaged receiving producers. Astra's stale-packet/new-operation
duration defect is guarded and regression covered. AI integration must pool
nonlinear amenity quotes relative to actual currently paid totals.
[Mechanism, scope and remaining work](../research/mods/csc-observed-routes-20261117.md).

Maintained Markdown. Preserve scope, evidence and superseded status when correcting a finding.

Latest follow-through investigation: [AI-C177](#ai-c177); placement outcome: [AI-C176](#ai-c176).

## AI-C001

**The objective is empire benefit**

Status: accepted. Evidence: source.

CSC AI should use worthwhile, durable supply chains to support empire needs, priorities and victory progress. Fewer good chains may beat more weak commitments. Both Basic and RH profiles share this objective; strategic Service selection remains an eventual capability.

**Scope:** Confirmed project direction, 28 October, through the latest closed studies.

**Limits:** District counts, subsidies, Service flags and isolated functioning chains do not establish the full objective. Sustained multi-map Basic/RH competence and net benefit remain unproved.

- [Evidence: csc-ai-objectives.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/integrations/csc-ai-objectives.md)
- [Evidence: csc-ai-progress-and-learnings-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/integrations/csc-ai-progress-and-learnings-20261101.md)

## AI-C002

**The true baseline excludes CSC AI aids**

Status: accepted. Evidence: source.

The agreed baseline retains real CSC gameplay and only the shared resource-generation pass. It excludes private AI cues, Builder tuning, research guidance, paid acquisition and injected foundations. Disabling an external planner alone does not create it. RH-only is a separate underlying-AI reference, not stock AI.

**Scope:** The formal comparison contract accepted 22 October.

**Limits:** Historical tuned controls, saved-world counterfactuals and old resource-pass versions must retain their actual labels. Verify initial maps and loaded actions, not seeds alone.

- [Evidence: csc-ai-benchmark-metrics-20261022.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-benchmark-metrics-20261022.md)
- [Evidence: csc-ai-profiles.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/integrations/csc-ai-profiles.md)

Related: [AI-C001](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c001).

## AI-C003

**Early baselines exposed distinct bottlenecks**

Status: accepted. Evidence: runtime.

Five Standard-speed turn 200 games contained 175 major-city observations and 188 completed Quarters, only five with both owned material classes. Bakers had 130 mills,14 Bakeries and no Cafes; Tailors had four Workshops. The later ten Online 250 games contained 598 major-city observations and 776 Quarters, only six retaining Both. These are different clocks and samples.

**Scope:** Five October 15 Standard games and ten October 16–17 Online vanilla/TAR games.

**Limits:** Descriptive baselines are not causal tests. Owned plot-legal alternatives were scanned up to one turn earlier and did not establish affordability or complete production eligibility. Tailor Both-choice denominators were particularly small.

- [Evidence: csc-ai-baseline-20261015.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-baseline-20261015.md)
- [Evidence: csc-ai-paired-standard-20261016.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-paired-standard-20261016.md)

## AI-C004

**Both potential is not working supply**

Status: accepted. Evidence: source, runtime.

Base can support Stage 2/3 Services; Both is especially valuable for Stage 4 potential. Ownership and adjacency do not prove valid improvements, producers, customers or timely operation. Ordinary sales can operate without material or Service-civic gates, and partial material/producer benefits can precede a full-chain milestone.

**Scope:** Mechanic-specific measurements across historical experiments and November source.

**Limits:** A nonoperating full-supply commitment is not automatically zero return or waste. Structural links and Service properties are not logged monetary payments.

- [Evidence: csc-ai-objectives.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/integrations/csc-ai-objectives.md)
- [Evidence: csc-ai-customer-comparison-20261023.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-customer-comparison-20261023.md)
- [Evidence: csc-future-economy-forecast-20261103.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-future-economy-forecast-20261103.md)

Related: [AI-C001](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c001).

## AI-C005

**Measure conversion, durability and trade-offs**

Status: accepted. Evidence: source.

Use fixed opportunity definitions, absolute operating counts and city/population context. Separate native/assisted origins, site ages, own funds/subsidies, losses, repairs and supply-turns. Compare overall empire development and displaced investment as well as conversion efficiency.

**Scope:** Common evaluation framework, rather than a single profit formula.

**Limits:** Games are independent sampling units; five players from one map are not five worlds. Late investments are censored, zero opportunities are not zero success, and missing telemetry remains unknown.

- [Evidence: csc-ai-benchmark-metrics-20261022.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-benchmark-metrics-20261022.md)
- [Evidence: csc-ai-objectives.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/integrations/csc-ai-objectives.md)

Related: [AI-C002](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c002), [AI-C004](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c004).

## AI-C006

**More resources do not ensure useful city opportunities**

Status: accepted. Evidence: source, runtime.

Fifteen paired native maps showed TAR Abundant mostly redistributing sites, while Truly Abundant increased Both-site counts. Some paired maps lacked Tailor specialty resources entirely. Offline studies and native helper follow-ups developed a resource-generation pass; production scope narrowed to Bakers/Tailors and temporary Tailor density assistance increased opportunities.

**Scope:** Five paired landscapes, historical 80-layout emulator study and separate native helper/density samples.

**Limits:** Geographic counts precede ownership, city reach, visibility, research and complete legality. Fixed-landscape emulation does not reproduce all native RNG/start adjustment. Shared clusters are not independent investments, and map assistance is not AI competence.

- [Evidence: csc-map-material-opportunities-20261016.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-map-material-opportunities-20261016.md)
- [Evidence: csc-offline-abundance-study-20261016.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-offline-abundance-study-20261016.md)
- [Evidence: csc-offline-generation-calibration-20261016.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-offline-generation-calibration-20261016.md)
- [Evidence: csc-implemented-materials-native-20261016.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-implemented-materials-native-20261016.md)
- [Evidence: csc-tailor-density-native-20261017.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-tailor-density-native-20261017.md)

## AI-C007

**Early co-location gains did not solve material choice**

Status: accepted. Evidence: runtime.

Placement v 1 increased Quarter/customer co-location without convincing mapped-material improvement and with more supporting deposits covered later. The subsequent native bonus/river package chose Bakers Base in 24/27 opportunities versus 14/25 baseline and 16/28 v 1 on one seed.

**Scope:** Historical combined treatments, including one completed Online 250 bonus/river game.

**Limits:** One seed and multiple changed inputs cannot isolate each cue or establish general superiority. Better placement still needs retained supply and development.

- [Evidence: csc-ai-tuning-v1-20261017.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-tuning-v1-20261017.md)
- [Evidence: csc-ai-native-bonus-river-20261017.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-native-bonus-river-20261017.md)

Related: [AI-C006](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c006).

## AI-C008

**The broad BONUS cue was effective but poorly targeted**

Status: accepted. Evidence: source, runtime.

The generic bonus-resource proxy changed native values and siting, but rewarded resources unmapped to the relevant Quarter. In density-v 4, nine of eleven Tailors beside bonus resources had only wrong-industry bonus types. Later mechanism contrasts confirmed responsiveness without a demonstrated chain-quality improvement; current source removes BONUS 12.

**Scope:** Historical proxy experiments and current November source.

**Limits:** Removing it is not itself proved to improve the economy. Broader guidance can incidentally help, so removal and exact-material replacement require their own outcome evidence.

- [Evidence: csc-ai-density-v4-20261017-turn 250.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-density-v4-20261017-turn 250.md)
- [Evidence: csc-ai-mechanism-tests-20261025-results.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-mechanism-tests-20261025-results.md)
- [Evidence: csc-future-economy-forecast-20261103.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-future-economy-forecast-20261103.md)

Related: [AI-C007](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c007).

## AI-C009

**Markers and resource-class sets were rejected representations**

Status: accepted. Evidence: runtime.

Synthetic feature markers reached prospective native previews but accumulated clearing, placement and presentation side effects. A separate custom resource-class probe worked, while tested list encodings behaved as single distinct class identifiers. Resource reclassification would change gameplay and cannot cleanly represent overlapping CSC TypeTags.

**Scope:** October 17 marker trial and October 28 native resource-class probes.

**Limits:** Preview recognition does not establish safe metadata or better natural choices. The tested class encodings failed multiple membership; do not infer arbitrary parser capabilities from a TEXT column.

- [Evidence: csc-ai-markers-rejected-20261017.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-markers-rejected-20261017.md)
- [Evidence: native-custom-resourceclass-probe-20261028.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/native-custom-resourceclass-probe-20261028.md)
- [Evidence: native-resourceclass-multivalue-probe-20261028.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/native-resourceclass-multivalue-probe-20261028.md)

## AI-C010

**Spatial amounts and preferences have different units**

Status: accepted. Evidence: runtime, static.

Ordinary native adjacency with dynamic private yields reaches district valuation. Yield bias 25 is a percentage-style contribution; the traced positive Districts preference uses aggregate sign and a 1.5 multiplier. Raw private yield is not that many final score points.

**Scope:** Current-build static consumers and bounded runtime mechanism contrasts.

**Limits:** Costs, time discount, competing land value and caches intervene. The two final observer diagnostics captured no target Quarter decision and closed after excessive callback fan-out; no calibrated placement benefit follows.

- [Evidence: csc-native-quarter-placement-weights-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-native-quarter-placement-weights-20261101.md)
- [Evidence: csc-native-quarter-placement-control-evidence-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-native-quarter-placement-control-evidence-20261101.md)

Related: [AI-C008](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c008).

## AI-C011

**Broad Builder tuning had mixed confounded outcomes**

Status: accepted. Evidence: runtime, static.

The historical 90/900 package reached improvement density 7.76/city versus 5.22 at the common 200 checkpoint, but did not finish 250. A later resource-layout variant with the same settings gave 6.70/city at 200. Training, purchases, unit additions and remaining charges measure different things. Later native tracing established that the Units-list Value adds to request priority rather than acting like a percentage; Basic's Builder 50 is not a promise of 50 workers. Required City=-1 removes one city-ID restriction while retaining ordinary eligibility checks; it does not assign a worker or guarantee recruitment.

**Scope:** One-seed historical Builder/density trials and current-build static Units/request consumer tracing.

**Limits:** Interrupted runs do not enter completed 250 comparisons. Combined settings and changed worlds do not identify a useful individual coefficient or prove sufficient workers for a particular job.

- [Evidence: csc-ai-rh-builders-20261017-turn200.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-rh-builders-20261017-turn200.md)
- [Evidence: csc-ai-rh-builders-20261017.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-rh-builders-20261017.md)
- [Evidence: csc-ai-density-v4-20261017-turn 250.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-density-v4-20261017-turn 250.md)
- [Evidence: csc-ai-native-builder-consumers-20261028.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-native-builder-consumers-20261028.md)
- [Evidence: csc-ai-native-builder-priority-20261028.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-native-builder-priority-20261028.md)

## AI-C012

**Private yields are not human-economically inert**

Status: accepted. Evidence: runtime.

Zero-turn readbacks showed one worker move to Flax with private+40, changing ordinary worked Production/Culture despite unchanged real plot inputs. The later Plantation extension changed allocations/output without additional material development. Empty icons and UI filters do not prevent this.

**Scope:** All-owner raw-resource/improvement mechanism arms.

**Limits:** No direct conversion into money does not imply no economic effect. Older inert-output wording is superseded; all-owner diagnostic packages were not AI-only release candidates.

- [Evidence: csc-ai-private-resource-citizen-effects-20261024.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-private-resource-citizen-effects-20261024.md)
- [Evidence: csc-ai-resource-improvement-forecast75-results-20261024.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-resource-improvement-forecast75-results-20261024.md)

## AI-C013

**Soft care landed without reliable preservation**

Status: accepted. Evidence: runtime.

Material-care v 1 stopped 170; v 2 ended after observer defeat 192 rather than 225. V 2 recorded eleven repair-to-working episodes and thirteen supporting-link losses, including four confirmed native harvests for Farm jobs. A working improvement was sometimes actively removed before harvesting.

**Scope:** Historical 160/80/20 care and urgency experiments.

**Limits:** Occupancy alone is not a confirmed harvest. Repairs do not prove incentive causality, and nodeSUCCESS is not operation/completion. Neither endpoint achieved the declared 225 test.

- [Evidence: csc-ai-material-care-v1-20261023.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-material-care-v1-20261023.md)
- [Evidence: csc-ai-material-care-decision-paths-20261023.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-material-care-decision-paths-20261023.md)
- [Evidence: csc-ai-material-care-v2-terminal192-20261023.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-material-care-v2-terminal192-20261023.md)

## AI-C014

**A harvest ban was an unsuitable preservation control**

Status: accepted. Evidence: runtime.

The no-harvest rule prevented the raw control’s three losses through 75 and yielded six versus five working Base producers. It also removed Quarter options and caused repeated rejected harvest/build routes, some later adapting to Pastures.

**Scope:** Identical source 16→75 counterfactual pair.

**Limits:** One world, shared private signals and subsidies; zero working Both producers. A player-wide legality restriction is not targeted care and was not promoted.

- [Evidence: csc-ai-native-harvest-rule75-20261024.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-native-harvest-rule75-20261024.md)

## AI-C015

**Direct Pasture and conditional Farm routes had positive controls**

Status: accepted. Evidence: runtime.

Cattle 2533 changed from a Farm reservation/harvest in the raw control to a Pasture reservation 20, working 21 and retained 75 under direct Pasture 80. The 150 resource-Farm pilot verified seven isolated resource-Farm positives and 81 terrain-only negatives, with logged job/reservation and physical development evidence.

**Scope:** Separate historical direct and conditional forecasting treatments.

**Limits:** All-owner scope, whole-bundle/timing differences and divergent spending prevent isolated empire-benefit claims. The Farm poweroff left 45 research rows and other interval observations missing; its dense-observation pass stayed false. Preservation and repeated pillage remained problems.

- [Evidence: csc-ai-pasture-forecast75-results-20261024.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-pasture-forecast75-results-20261024.md)
- [Evidence: csc-ai-resource-farm150-test-20261024.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-resource-farm150-test-20261024.md)

Related: [AI-C012](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c012).

## AI-C016

**District-free supply is necessary but insufficient**

Status: accepted. Evidence: source, runtime.

A planner falsely counted Silk retained under a City Center as future Plantation supply. The corrected same-source 75 guard omitted that site: four valid foundations versus five, unchanged seven working Base producers and zero Both producers.

**Scope:** Exact precommit audit and external planner/commit correction.

**Limits:** A globally valid improvement mapping plus owned/revealed/district-free resource does not prove current unlock, terrain legality, reachable Builder or eventual work. Fewer false starts is a quality fix, not a causal whole-mod victory.

- [Evidence: csc-ai-resource-improvement-forecast75-results-20261024.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-resource-improvement-forecast75-results-20261024.md)
- [Evidence: csc-ai-material-viability75-results-20261024.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-material-viability75-results-20261024.md)

Related: [AI-C004](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c004).

## AI-C017

**Recommendations, assignments and getter domains differ**

Status: accepted. Evidence: runtime.

Honey became its city’s highest returned recommendation at 112/113 and stayed unimproved; different Builders received identical city lists. Flax’s absence did not prove illegality or zero hidden value. Separate probes also found existing serialized Farm values and newly assigned Sugar responding differently despite correct loaded definitions.

**Scope:** Bounded follow-through, recommendation/admission and zero-turn delivery studies.

**Limits:** No same-path positive control means a getter’s zero is inconclusive. UI, Gameplay, initialization phase and reload cannot be interchanged; recommendation is not admitted work or allocated capacity.

- [Evidence: csc-ai-material-followthrough-20261031.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-material-followthrough-20261031.md)
- [Evidence: csc-ai-material-recommendations-20261031.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-material-recommendations-20261031.md)
- [Evidence: csc-ai-work-admission-20261031.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-work-admission-20261031.md)
- [Evidence: csc-ai-acquisition-signal-delivery-20261024.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-acquisition-signal-delivery-20261024.md)

Related: [AI-C015](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c015).

## AI-C018

**Following did not establish dynamic civic consumption**

Status: accepted. Evidence: runtime.

Clean sham/stock-Naval/custom-CSC arms had 400 identical civic-history rows each through 150 and 59 natural completion boundaries per arm. Retrospective analysis matched 5002 candidate keys per arm, including 327 Naval keys. No logged target-score or choice response was observed.

**Scope:** One synthetic Medieval-start fixture with five AI players; earlier 180/120 and fixed/extreme controls provide supporting history.

**Limits:** The planned Culture-weight positive sample was unavailable, not a measured zero. These are bounded route nulls without a working positive control, not proof that all civic preferences fail. Failed research-clearing assumptions and residual lists remain documented.

- [Evidence: csc-ai-clean-strategies-20261020.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-clean-strategies-20261020.md)
- [Evidence: csc-real-strategy-research-review-20261020.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-real-strategy-research-review-20261020.md)
- [Evidence: csc-ai-research-priorities-20261019.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-research-priorities-20261019.md)

## AI-C019

**Trait preferences and construction goals worked separately**

Status: accepted. Evidence: runtime.

Trait-owned favoring raised a target civic score about 50% in the tested context. A temporary construction prerequisite delivered PresentValue-sized research boosts: four of five selected and three completed Divine Right versus zero in the disconnected arm.

**Scope:** Disposable matched Medieval mechanism controls, not ordinary CSC Service dependencies.

**Limits:** The typed target came from an artificial prerequisite. Safe material-aware goal ownership, submission and complete withdrawal were not established. Callback tables lacked a player ID in the captured generic Lua-condition calls.

- [Evidence: csc-native-civic-goals-findings-20261020.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-native-civic-goals-findings-20261020.md)
- [Evidence: csc-civic-unlock-experiments-20261020.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-civic-unlock-experiments-20261020.md)

## AI-C020

**Dormant forecasts delivered selective research value**

Status: accepted. Evidence: runtime.

A contradictory economically inactive CivicModifiers benefit plus private Yield strategy produced boosts for material-ready Tailors and zero for no-Quarter/no-Base controls. Exit variants withdrew value, but finite C 11/C 12 probes did not regain the treatment after supply recovery.

**Scope:** Controlled civic-modifier diagnostics; actual Service effects were unchanged.

**Limits:** Diagnostic magnitudes are not recommended weights. UI/human effects, complete lifecycle and natural-game benefit were not release-qualified; repeated arbitrary flag or weight changes were stopped.

- [Evidence: csc-research-influence-findings-20261021.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-research-influence-findings-20261021.md)
- [Evidence: csc-civic-modifier-tests-20261020.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-civic-modifier-tests-20261020.md)

## AI-C021

**Permanent restart failure was an overgeneralization**

Status: accepted. Evidence: runtime.

Later natural guidance showed Germany’s Feudalism/Faires and Greece’s Urbanization re-adopted 20 turns after stopping. This supersedes a blanket irreversible-strategy interpretation while preserving the earlier finite no-restart observations.

**Scope:** Two qualifying Game 1 return episodes; Games 2/3 lacked equivalent recovery opportunities.

**Limits:** Twenty turns is an observed delay, not a universal cooldown or a complete lifecycle fix. Continued callbacks, adoption, preference application and score consumption remain distinct.

- [Evidence: csc-ancient-guidance-three-games-results-20261021.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ancient-guidance-three-games-results-20261021.md)
- [Evidence: csc-research-influence-findings-20261021.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-research-influence-findings-20261021.md)

Related: [AI-C020](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c020).

## AI-C022

**Research adoption did not establish chain improvement**

Status: accepted. Evidence: runtime.

Three Ancient candidates completed 3735 observations; all 15 AI completed five lower Service civics and six completed Opera. Nine Naval completions lacked direct Naval eligibility. Separately, the long paired test ended with 12 Service flags versus 18 OFF.

**Scope:** Three natural candidates and a separate Medieval 250 pair.

**Limits:** Candidate/historical comparisons changed source and resource versions; the long pair’s OFF retained legacy guidance. Research gates often stopped being the endpoint bottleneck because materials, producers and venues did not align.

- [Evidence: csc-ancient-guidance-three-games-results-20261021.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ancient-guidance-three-games-results-20261021.md)
- [Evidence: csc-long-guidance-comparison-20261021.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-long-guidance-comparison-20261021.md)
- [Evidence: csc-ai-fixed-research-20261019-comparison.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-fixed-research-20261019-comparison.md)

Related: [AI-C018](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c018), [AI-C021](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c021).

## AI-C023

**Boolean strategies are not per-plot score callbacks**

Status: accepted. Evidence: source, static.

Call Lua Function can compute a complex accessible-state condition and switch linked player-level preferences. It does not itself transmit a candidate city/plot or continuous numeric desirability. Source registration and Following do not prove consumption by every downstream subsystem.

**Scope:** Shipped API pattern, current CSC strategy use and traced consumer distinctions.

**Limits:** An arbitrary numerical placement formula needs a separately proved consumer. UI previews and plot-property writers alone do not establish native hypothetical evaluation.

- [Evidence: csc-future-economy-forecast-20261103.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-future-economy-forecast-20261103.md)
- [Evidence: csc-ai-profile-source-audit-20261028.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-profile-source-audit-20261028.md)

Related: [AI-N034](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n034), [AI-N036](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n036).

## AI-C024

**Private producer value reached an unbuilt Workshop decision**

Status: accepted. Evidence: runtime, static.

A bounded trace captured a legal unbuilt Textile Workshop’s fresh NetValue and nested private getter 80, later best-building selection and queue entry. This is stronger than a UI preview or loaded row.

**Scope:** Historical Kobdo 110/111 RH package and current-build native consumer investigation.

**Limits:** The OFF arm never ran. Delivery, consumption and one choice do not prove 80 caused that choice, completion or economic benefit. Today’s population/property-consumer source is not the historical package.

- [Evidence: csc-ai-producer-decision-20261030.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-producer-decision-20261030.md)
- [Evidence: csc-ai-producer-live-effect-20261029.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-producer-live-effect-20261029.md)
- [Evidence: csc-future-economy-forecast-20261103.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-future-economy-forecast-20261103.md)

## AI-C025

**Accepted work can wait behind another queue**

Status: accepted. Evidence: runtime, static.

The exact target district request was accepted 103/105 while Builder production continued, selected/Execute at 109 when the queue emptied, and completion-censored at 110. Native construction can use a prepared foundation without an immediate queue replacement.

**Scope:** Single-target existing-city observation and static contract trace.

**Limits:** Priority, PresentValue, retained contract value, best-building fallback and final queue arbitration differ. No general finish-first override was proved.

- [Evidence: csc-ai-foundation-observation-20261029.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-foundation-observation-20261029.md)
- [Evidence: csc-ai-foundation-decision-path-20261029.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-foundation-decision-path-20261029.md)

## AI-C026

**Strategy building inputs loaded without the hoped response**

Status: accepted. Evidence: source, runtime.

Twenty-seven CSC counterparts added to RH strategy Buildings lists had verified definitions/adoption but V 7’s physical state, finance and scoped construction/strategy/tree logs matched V 6 through 150. A conditional Granary strategy later reported true/Following while the observed ordinary building path still received preference 0.

**Scope:** Fixed-A RH package comparison and separate bounded Granary delivery probe.

**Limits:** These are route/context non-responses, not unsupported Buildings everywhere or proof that another Value increase would help. Specialization probes also lacked a responsive positive control.

- [Evidence: csc-ai-rh5-parity-campaign-20261024.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-rh5-parity-campaign-20261024.md)
- [Evidence: csc-ai-granary-priority-20261031.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-granary-priority-20261031.md)
- [Evidence: csc-ai-mechanism-tests-20261025-results.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-mechanism-tests-20261025-results.md)

## AI-C027

**Direct Granary preference worked without controlling the target**

Status: accepted. Evidence: runtime.

Direct trait binding delivered preference 1 in 20/20 captured evaluations and two exact 2× Granary winners. The prescribed city still lacked Granary/Bakery after 21 intervals; Choir elsewhere completed Granary and began Bakery. Its Food 2 versus database base 1 is compatible with an additional CSC effect.

**Scope:** Genghis trait-wide experimental 110→131 control.

**Limits:** Instrumentation/recovery differences prevent isolated causality; Walls and military allocation changed. The wider gain was not free, and Choir lacked a full retained-chain material/effect census.

- [Evidence: csc-ai-granary-direct-priority-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-granary-direct-priority-20261101.md)
- [Evidence: csc-ai-granary-decision-20261031.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-granary-decision-20261031.md)

## AI-C028

**Customer geometry was a concrete repeated failure**

Status: accepted. Evidence: runtime.

All four selective-assisted sites had working Both and upstream producers at 150 but no operating customer path. Three lacked Stage 2 geography; Choir had an adjacent City Center without Granary. All four also lacked registered Stage 3 customer geometry.

**Scope:** Four precisely identified assisted investments in the selective RH screen.

**Limits:** More Both starts alone would not address the diagnosed customer-path gap. Partial extraction/producer benefits do not require the full operating milestone, so these cases are not automatically zero-income.

- [Evidence: csc-ai-paired-selective-chain-screen-results-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-paired-selective-chain-screen-results-20261101.md)
- [Evidence: csc-ai-customer-comparison-20261023.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-customer-comparison-20261023.md)

Related: [AI-C004](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c004).

## AI-C029

**Current future inputs are explicitly authored**

Status: accepted. Evidence: source, static.

An existing Tailors Quarter supplies Workshop private 80 for BASE plus 40 with SPEC. The RH role bridge does not itself check Quarter completion/pillage. An existing functioning Bakers Mill can target Granary private 40 before Granary exists; the real Mill→Granary exchange instead requires actual recipient Granary.

**Scope:** Pinned November 3 source and native analysis.

**Limits:** Fact flags use mapped-resource presence, ownership, reveal and district-free checks, not full improvement buildability or Builder availability. Do not describe historical getter 80 as a run of the whole current source tree or evidence of complete native network simulation.

- [Evidence: csc-future-economy-forecast-20261103.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-future-economy-forecast-20261103.md)

Related: [AI-N031](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n031), [AI-N042](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n042).

## AI-C030

**Current population returns are realized-state calculations**

Status: accepted. Evidence: source, static.

Stage 3 per-population seller/customer consumers attach to City Centers; Lua computes actual functioning same-owner adjacent relationships and writes bits. Stage 4/export consumers can instead adjust named building yields. Legacy producer-owned definitions can remain present but unattached.

**Scope:** November 3 source, after consumer changes.

**Limits:** Native unsupported collections, omitted property gates and missing plot context prevent assuming faithful arbitrary future-chain forecasting. Missing material is not equivalent to no ordinary Stage 3 sales.

- [Evidence: csc-future-economy-forecast-20261103.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-future-economy-forecast-20261103.md)

Related: [AI-N032](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n032).

## AI-C031

**Foundations can be handed to native construction**

Status: accepted. Evidence: runtime.

The initial four-foundation diagnostic observed all four selected and completed without scripted completion or extra production orders. Later aged cohorts also completed most foundations; construction was often stronger than material siting/preservation.

**Scope:** Guarded native/UI-legal incomplete district route.

**Limits:** Foundation insertion consumes land and district capacity and changes the AI’s remaining choices. It proves a construction route in cases, not optimal investment or chain success.

- [Evidence: csc-ai-district-foundations-20261021.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-district-foundations-20261021.md)
- [Evidence: csc-ai-foundation-handholding-breakdown-20261025.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-foundation-handholding-breakdown-20261025.md)

## AI-C032

**Paid acquisition is an assisted backend**

Status: accepted. Evidence: runtime.

A donated Both diagnostic verified 65 Gold in source/Sheep acquisitions, exact gift/debit, same-turn city ownership and a legal 0%Tailors foundation. Later own-first policies donate only the next step’s shortfall with receipts, caps, reserves and cooldowns.

**Scope:** Gameplay WorldBuilder city assignment plus native-quoted treasury debit.

**Limits:** This is not proved native AI PURCHASE behavior. A full-route gift or same-state affordability shadow is a mechanism diagnostic, not an untreated counterfactual or free-chain outcome.

- [Evidence: csc-ai-donated-both-diagnostic-20261023.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-donated-both-diagnostic-20261023.md)
- [Evidence: csc-ai-own-first-fresh-game-20261023.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-own-first-fresh-game-20261023.md)
- [Evidence: csc-ai-profiles.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/integrations/csc-ai-profiles.md)

Related: [AI-C031](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c031).

## AI-C033

**Guaranteed Both placement did not retain most inputs**

Status: accepted. Evidence: runtime.

In the partial 175 cohort all 11 assisted foundations completed, while 64/65 native placements completed. Only two assisted working Base/Both chains remained after nine initial Base losses. Captured sites and paid-land overlaps were tracked separately.

**Scope:** Original-placement cohorts; later uncontrolled 192 excluded.

**Limits:** Unassisted does not mean stock AI. Assistance preempted some Both choices, and cohort ages/opportunities differ; native-versus-assisted fractions are not causal treatment effects.

- [Evidence: csc-ai-foundation-handholding-breakdown-20261025.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-foundation-handholding-breakdown-20261025.md)

Related: [AI-C031](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c031).

## AI-C034

**A partial200 package improved some milestones**

Status: accepted. Evidence: runtime.

All 11 assisted foundations completed with mean observed delay 21/median 20 versus 28.125/27 for eight prior completions. Non-City-Center customer adjacency 31 versus 18 and building links 19 versus 8 rose, while working Base producer sites fell 15 versus 21.

**Scope:** Historical combined foundation/customer treatment; controlled progress ended 175.

**Limits:** The requested 200 endpoint was not completed. Observer defeat, unobserved later finance and changed cohorts prevent a full benchmark or isolated queue-priority efficacy claim.

- [Evidence: csc-ai-foundation-priority200-20261025-results.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-foundation-priority200-20261025-results.md)

## AI-C035

**Spending195 versus795 was not selective-chain success**

Status: accepted. Evidence: runtime.

The selective candidate spent 195 Gold=81 own+114 subsidy versus 795=300+495, but ended with three full-supply contexts versus four. Both had 53 Quarters,19 workingBase and 38 Stage 2 producers; candidate Both was four versus ten and zero assisted sites operated.

**Scope:** One matched 150 RH joint-package screen.

**Limits:** Savings 75.5% is not benefit, parity or proof of lower waste. Full-chain milestone spending is not total return accounting; materials/producers may already help. Construction cost was not monetized.

- [Evidence: csc-ai-paired-selective-chain-screen-results-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-paired-selective-chain-screen-results-20261101.md)

Related: [AI-C028](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c028), [AI-C032](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c032).

## AI-C036

**Customer-aware v2 proved execution, not overall improvement**

Status: accepted. Evidence: source, runtime.

V 2 admits credible Base through Both or trial realProduction+Gold>=4 and requires an exact Stage 2/3 customer path. Its 150 pilot had two full contexts versus three selective,15 Base versus 19, and one assisted chain operating from 119 through later observations. Five foundations were assisted, fifty sites clearly native and one had cross-city acquired-land overlap.

**Scope:** Canonical implementation and same-map RH joint-package pilot.

**Limits:** 200 Gold included 85 on a turn-149 commitment censored at 150. Sixteen errors and missing planner observations 11–14 kept the dense-observation pass false. An individual functioning chain did not establish overall improvement or Basic qualification.

- [Evidence: csc-ai-customer-aware-planner-v2-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-customer-aware-planner-v2-20261101.md)
- [Evidence: csc-ai-customer-aware-planner-v2-native-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-customer-aware-planner-v2-native-20261101.md)

Related: [AI-C035](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c035).

## AI-C037

**Future customer credit needs a named conditional contract**

Status: accepted. Evidence: source, static.

V 2 binds material/customer identities across purchases and protects essential footprints. Working customers, existing districts missing buildings and specific future plots are different confidence tiers. Present real P/G, projected conditional value and private cues stay separate.

**Scope:** Customer-aware planner contract and Lua legality-binding investigation.

**Limits:** CanHaveDistrict does not prove future unlock/capacity legality. Unknown essential facts defer action; unknown secondary costs remain explicit rather than making every useful investment impossible. Future promises are not native site preferences or realized yields.

- [Evidence: csc-ai-customer-aware-planner-v2-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-customer-aware-planner-v2-20261101.md)
- [Evidence: csc-native-future-customer-legality-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-native-future-customer-legality-20261101.md)
- [Evidence: csc-ai-selective-planner-20261031.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-selective-planner-20261031.md)

Related: [AI-C036](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c036).

## AI-C038

**Profile separation is architecture, not qualification**

Status: accepted. Evidence: source.

Off means native CSC without CSC AI interventions, or RH alone when RH is active. On selects Basic or RH-specific support, with a separate subsidy option. Basic owns general Builder/improvement/movement/contract inputs; RH is intended to own its baseline while CSC addresses evidenced supply-chain gaps.

**Scope:** Current objectives/source architecture and dated native pilots.

**Limits:** A historical profile status or manifest is not current installed-state proof. No sustained multi-map Basic/RH competence or parity was established, and old global Builder weights must not be silently shared into RH.

- [Evidence: csc-ai-profiles.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/integrations/csc-ai-profiles.md)
- [Evidence: csc-ai-objectives.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/integrations/csc-ai-objectives.md)
- [Evidence: csc-ai-profile-source-audit-20261028.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-profile-source-audit-20261028.md)

## AI-C039

**RH version changes invalidate copied assumptions**

Status: accepted. Evidence: source.

The old 4.34 reference used improvement 90/globalBuilder 900. Reviewed 5.097 uses improvement 30, no equivalent globalBuilder 900 row, +1 friendly movement and substantial Lua Builder purchasing. Selecting a needy spawn city is not dispatching an existing Builder to an exact resource job.

**Scope:** Read-only, version-pinned RH source review.

**Limits:** Leader overrides, load order and activation gates matter. RH’s separate resource-improvement fallback is a stronger intervention, not proof of a native job dispatcher. Reference source is read-only; source declarations are not performance validation.

- [Evidence: csc-rh-v5097-ai-review-20261018.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-rh-v5097-ai-review-20261018.md)
- [Evidence: csc-ai-acquisition-signal-delivery-20261024.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-acquisition-signal-delivery-20261024.md)

## AI-C040

**AI+ and Real Strategy supplied bounded leads**

Status: accepted. Evidence: source.

AI+ led to RequiredCity=-1 and AddGoalTech civic payload wiring. Real Strategy supplied trait/list and Lua-strategy precedents, while its historical system comments helped distinguish subsystem semantics. Their successful packages do not prove every named preference or current-build consumer works.

**Scope:** Read-only AI+v 13, RealStrategy 2.3.1 and RH dynamic-research reviews.

**Limits:** No arbitrary per-Quarter resource matcher or safe CSC Service-goal adapter emerged. Author-reported behavior remains separate from locally reproduced runtime results; civic preferences and ordinary yield percentages are not interchangeable units.

- [Evidence: csc-aiplus-research-review-20261020.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-aiplus-research-review-20261020.md)
- [Evidence: csc-real-strategy-research-review-20261020.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-real-strategy-research-review-20261020.md)
- [Evidence: csc-rh-dynamic-research-followup-20261019.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-rh-dynamic-research-followup-20261019.md)

## AI-C041

**The RH parity campaign did not qualify a winner**

Status: accepted. Evidence: source, runtime.

V 6 reached 150 with 57 cities,55 completedQuarters,39 producers,21 Base,5 Both,8 customer links and 4 flags, but failed its per-city and customer/Service gates against Basic-A. V 7’s 27 strategy additions matched V 6’s physical signature, scoped logs and finance through 150.

**Scope:** Historical fixed-A RH development series, not three independent parity successes.

**Limits:** Startup retries, same-world reloads and source candidates are not independent worlds. Later closures and the paused broad campaign override diary statements that say ACTIVE. Current source is not automatically the executed candidate.

- [Evidence: csc-ai-rh5-parity-campaign-20261024.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-rh5-parity-campaign-20261024.md)
- [Evidence: csc-ai-progress-and-learnings-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/integrations/csc-ai-progress-and-learnings-20261101.md)

Related: [AI-C038](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c038), [AI-C039](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c039).

## AI-C042

**Controls must share the getter and context**

Status: accepted. Evidence: runtime.

Loaded rows and empty modifier subject lists do not establish delivery. UI/Gameplay getters can disagree, initialization phases differ and saved instances may retain earlier behavior. A responsive same-path positive control must precede interpreting a zero.

**Scope:** Farm, acquisition, producer-property and general mechanism probes.

**Limits:** Failed positive controls make route interpretation inconclusive. They do not prove a mechanism unsupported everywhere or justify arbitrary coefficient increases; isolate application before testing decisions.

- [Evidence: csc-ai-acquisition-signal-delivery-20261024.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-acquisition-signal-delivery-20261024.md)
- [Evidence: csc-ai-mechanism-tests-20261025-results.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-mechanism-tests-20261025-results.md)
- [Evidence: csc-ai-producer-property-calibration-20261029.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-producer-property-calibration-20261029.md)

## AI-C043

**Worlds, clocks and source generations must match**

Status: accepted. Evidence: source, runtime.

Same seeds do not guarantee identical resources/starts across builds. Saved-world arms overlap; Medieval starts 71 and Online/Standard clocks differ. Preserve initial state, actual boundaries, exact executed packages and accepted log generations.

**Scope:** Baseline, research, material, producer and planner comparisons.

**Limits:** Never sum replays as independent outcomes, fill missing telemetry, compare historical pins against promoted source, or describe a post-closure repair as runtime validation. Cached advice, proposals and decisions have separate refresh timing.

- [Evidence: csc-ai-benchmark-metrics-20261022.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-benchmark-metrics-20261022.md)
- [Evidence: csc-ai-resource-farm150-test-20261024.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-resource-farm150-test-20261024.md)
- [Evidence: csc-ai-customer-aware-planner-v2-native-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-customer-aware-planner-v2-native-20261101.md)

## AI-C044

**Stall, save failure, host loss and native crash differ**

Status: accepted. Evidence: runtime.

Disaster/diplomacy playback locks produced verified stalls; shipped UI release sometimes restored progress. Host shutdowns and optional-save failures preserved useful partial data without proving native crashes. One shared finite controller, identity-qualified owners and one-shot financial receipts improved reliability.

**Scope:** Foundation-series recovery, harness and shared-session/exit investigations.

**Limits:** A missing reply or vanished worker is not a cause diagnosis. Acknowledgment is not completed effect; ambiguous economy must not be resent. Repair reporting offline rather than rerunning worlds for missing fields.

- [Evidence: csc-ai-dynamic-foundations-three-games-20261021.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-dynamic-foundations-three-games-20261021.md)
- [Evidence: csc-ai-harness-performance-20261023.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-harness-performance-20261023.md)
- [Evidence: csc-ui-exit-crash-20261031.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ui-exit-crash-20261031.md)
- [Evidence: csc-shared-native-session-20261030.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-shared-native-session-20261030.md)

## AI-C045

**Instrumentation cost can defeat the question**

Status: accepted. Evidence: runtime.

Two placement diagnostics produced 882774 and 294437 callbacks in one AI interval, captured no target Quarter decision and closed normally. Moving hooks did not solve fan-out; no weight treatment followed. Native-side filtering before the JavaScript boundary became the prerequisite for future instrumented captures.

**Scope:** Bounded November 1 observer branch, current Windows build.

**Limits:** This is a measurement-budget failure, not AI blindness, a successful calibration or permission for a third retry. The broad optimisation campaign remains paused.

- [Evidence: csc-native-quarter-placement-control-evidence-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-native-quarter-placement-control-evidence-20261101.md)
- [Evidence: csc-native-quarter-placement-weights-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-native-quarter-placement-weights-20261101.md)

## AI-C046

**Reverse engineering should resolve dependencies**

Status: accepted. Evidence: static, source, inference.

PE checks, reference names, Ghidra and REA clarified consumers, ownership and side effects. Economic goal feasibility stopped at an unestablished arbitrary payload/ownership interface; planner work could continue through supported guidance and guarded acquisition/foundations.

**Scope:** Native tooling and economic-job feasibility work.

**Limits:** Names and historical layouts are leads. A scripted operation setter can mutate AI knowledge before invalid-ID validation, so invalid ID is not a safe no-effect control. No universal executor, complete reconstruction or token-savings gain was established.

- [Evidence: csc-ai-rea-trial-20261030.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-rea-trial-20261030.md)
- [Evidence: csc-ai-gamecore-symbol-resource-20261029.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-gamecore-symbol-resource-20261029.md)
- [Evidence: csc-ai-native-material-job-feasibility-20261030.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-native-material-job-feasibility-20261030.md)
- [Evidence: csc-ai-native-goal-roadmap-review-20261030.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-native-goal-roadmap-review-20261030.md)

Related: [AI-N037](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n037), [AI-N039](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n039).

## AI-C047

**The full objective remains unproved**

Status: accepted. Evidence: source, runtime.

Useful acquisition, fresh value delivery, native selections, repairs, completions and individual functioning chains are demonstrated. Reliable sustained operation, balanced opportunity cost and net benefit across Basic/RH and multiple maps remain open.

**Scope:** Latest audited project checkpoint plus November 3 source/native work.

**Limits:** Old diaries may say ACTIVE or pending. Latest human stops, audit closures and paused campaigns prevail. These pages are knowledge, not active jobs, release qualification or authority to start a game/monitor.

- [Evidence: csc-ai-progress-and-learnings-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/integrations/csc-ai-progress-and-learnings-20261101.md)
- [Evidence: csc-ai-customer-aware-planner-v2-native-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-customer-aware-planner-v2-native-20261101.md)
- [Evidence: csc-native-quarter-placement-control-evidence-20261101.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-native-quarter-placement-control-evidence-20261101.md)

Related: [AI-C001](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c001), [AI-C035](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c035), [AI-C036](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c036), [AI-C041](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c041), [AI-C045](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c045).

## AI-C048

**A fresh offline evaluator exposes conditional Tailors investment rankings**

Status: provisional. Evidence: source, inference.

An independent Tailors review model evaluates 44 copied historical cases: six new-site alternatives and38 existing Quarters. It compares building bundles with retain/defer, separates yield/cost/timing ledgers, preserves material/customer gates and unknowns, and provides27 assumption scenarios plus priced future-customer branches.

**Scope:** First Tailors mechanics profile, current workspace source pins and four closed capture hashes.41 partial numerical reviews; three unfinished Quarters need remaining-production inputs. The six new sites have no owned mapped supply. Kerma's modeled Fashion House investment changes with horizon/cost assumptions. No game, installed content or native score was changed.

**Limits:** Partial review utility is not native Q8, actual profit, a bound on benefit or a deployed policy. Earlier treatments remain part of the captured worlds. Services, trade, specialists, growth, competing uses, queue delays and other effects remain unpriced; unsupported Quarters/integrations and native-overlap conversion need further work. Conditional future paths are not observed completions or permission to act.

- [Evidence: csc-ai-site-evaluator-20261103.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-site-evaluator-20261103.md)

Related: [AI-N065](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n065), [AI-C001](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c001), [AI-C004](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c004), [AI-C016](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c016), [AI-C028](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c028), [AI-C030](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c030).

## AI-C049

**A full-adjacency +4 policy delivers promoted Bakers sites while other sites remain selectable**

Status: provisional. Evidence: source, runtime.

A fresh per-turn Bakers/Tailors policy reuses loaded adjacency rules, includes rivers and the appropriate planned first Bakers Mill, and promotes the highest qualifying Production+Gold >=4 pair per original-AI city. In a recovered Online-speed game ending at100,52 fresh native additions reached9 Best returns covering7 distinct promoted Bakers pairs; all7 later founded and completed. Another23 Quarters founded below4 in their preceding scans.

**Scope:** One CSC-only Ancient/Prince/Small Continents world, original AI1–5. Machine interruption after accepted5; archived autosave6 recovered with original identities/preferences. Accepted scans1–100,95 finalized native windows,0 native errors, normal game/daemon exit0 and installed content/preferences verified. All qualifying pairs were Bakers; Tailors never reached4.

**Limits:** No matched untreated control, caused-choice-change claim, release carrier, first-Mill construction incentive or economic-benefit proof. Other sites are not banned. Prior-scan adjacency is not exact construction-tick value. Conditional Mill bonus is not immediate income or a building grant. Removing a table entry does not roll back caches/requests. Timing is coarse, not a CPU benchmark.

- [Evidence: csc-ai-adjacency-policy-20261103.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-adjacency-policy-20261103.md)

Related: [AI-C048](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c048), [AI-N064](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n064), [AI-N065](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n065), [AI-N006](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n006), [AI-N007](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n007), [AI-N061](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n061).

## AI-C050

**A signed native extension can discourage individual weak Quarter sites**

Status: provisional. Evidence: source, inference, runtime.

The v2 adjacency policy retains the best >=4 pair promotion and supplies graded negative adjustments for every observed sub-4 Bakers/Tailors pair. A recovered Online100 game recorded13881 deductions,75 additions and0 native errors in completed windows;10 promoted and4 below-4 Quarters founded,12 completed. Two weak sites entered native requests before scanner coverage; two remained positive after deduction and won after downstream valuation. This demonstrates a working soft deduction and specific escape paths, not a universal exclusion.

**Scope:** Exact pinned XP2, one CSC-only Ancient/Prince/Small Continents Online world. Controller handoff exception after80; preserved save80 recovered with exact captured scanner facts, installed/dependency/preferences equality. Accepted scans1-100, partial original80-to81 window separate.10 promoted foundations include2 Tailors;9 promoted completed.20 policy/recovery tests,40 real-kernel host checks,9 scanner checks,161 controller checks and35 Lua fixtures after repair. Final native/daemon exit0 and preferences restored.

**Limits:** No matched untreated control or economic-benefit proof;23-to4 weak-foundation comparison is descriptive. Scanner parity is not full-world/RNG/cache/fractional-turn parity. Priority amounts are not calibrated utility. Native zero/invalid values and conservative floor remain protected. Exact early scanner-exclusion cause unrecorded. No request rollback, first-Mill incentive or release integration. No negative Best winner observed in this game, although static signed comparison allows one.

- [Evidence: csc-ai-placement-penalties-20261103.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-placement-penalties-20261103.md)

Related: [AI-C048](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c048), [AI-N009](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n009), [AI-N061](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n061), [AI-C049](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c049), [AI-N006](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n006), [AI-N053](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n053).

## AI-C051

**RH5 uses custom adjacency incentives rather than a visible native score hook**

Status: accepted. Evidence: source, inference.

Installed RH5.097 defines positive and negative district adjacencies using RH_YIELD_LAST_RESORT, including reciprocal Industrial Zone/infrastructure relationships. This implements general placement-score steering through SQL. No direct native district-score hook was found in the reviewed package; CSC's prototype can instead supply independently calculated signed per-pair adjustments.

**Scope:** Read-only4 November 2026 installed Workshop3792072489, manifest5.097, RH_Districts.sql, RH_Improvements.sql, complete file inventory and bounded Lua/SQL searches. No game, attachment or tuning change.

**Limits:** Source establishes technique and intent, not measured runtime efficacy or the author's complete knowledge. Package absence cannot exclude external or unpublished tooling. Custom yield amounts and bias fields are not measured Q8 additions. Older public-source yield identifiers differ.

- [Evidence: csc-rh-native-placement-method-review-20261104.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-rh-native-placement-method-review-20261104.md)

Related: [AI-C039](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c039), [AI-N061](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n061), [AI-C050](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c050).

## AI-C052

**The existing v2 Quarter policy now runs in packaged Lua through CE**

Status: accepted. Evidence: source, runtime.

The Lua port preserves the current best Production+Gold >=4 Bakers/Tailors promotion and graded weak-site deduction, reuses the same river/conditional first-Mill scanner, and excludes original humans and already-founded city/types. Each of two CE-carried Online100 tests has101 matching Lua/Python plans. The earlier test recorded73 additions/14584 deductions and12 AI Quarter foundations,11 complete. The supported develop/MSVC regression separately recorded62 additions/13746 deductions with the reviewed adjacency files.

**Scope:** Unchanged csc-adjacency-policy-v2, CSC-only Ancient/Prince/Small Continents/Online, original AI1–5. Each test has101 comparisons including duplicated saved6,100 publication windows, all four trace kinds/both signs/zero native faults/context/save/load/restoration. Shared controller, no district orders, grants or external policy publication. The develop regression uses a distinct CSC copy with four reviewed adjacency files; it is not a matched comparison with the earlier Core.

**Limits:** Policy/intervention and diagnostic parity, not identical historical timing/outcomes or improved AI quality. Owned legal candidate scope and known native early-admission/retained-request gaps remain. Mill forecast is not a grant or building incentive.12 foundations/11 completions are observations, not caused completions or net benefit. No RH/multiplayer or stock-CE release claim.

- [Evidence: csc-ce-policy-parity-20261104.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ce-policy-parity-20261104.md)
- [Evidence: csc-ce-develop-port-20261105.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ce-develop-port-20261105.md)

Related: [AI-C049](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c049), [AI-C050](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c050), [AI-C048](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c048), [AI-N072](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n072).

## AI-C053

**Generated Mill adjacency bits dominate weak Bakers building forecasts**

Status: accepted. Evidence: static, source, runtime.

In a read-only recalculation of the archived weak-site world through81, Delhi's admitted Wind Mill1356033 plus Bakery1118 exactly added1357151 Q8 to positive Bakers rows; Majapahit Wind1589150 plus Bakery1023 and Cafe1640 added1591813. The Mill forecast reaches all ten generated adjacency magnitudes without their owner property gates; the surviving ten-bit contributions1356544/1589504 dominate the respective sums. These are encoding artifacts, not actual intended1023 Production yields.

**Scope:** Pinned Windows GS/CSC-only original save80 advanced once to81, no CE or score writer.504 complete read-only component pairs, exact district aggregation arithmetic, four entry fingerprints, zero observer faults/budget exhaustion.24 owner district plots had bit512 disabled. Water excluded by lower-index mutual canonicalization; hidden flags MustPurchase-excluded. Normal exit0,152 preference entries and content restored/verified.

**Limits:** Recalculation in a prior treated world, not historical86/89 replay or an untreated/control comparison. Whole modifier totals also contain1536/2048 unattributed Q8; smaller native/amenity/Service effects not fully itemized. No scoring repair, choice improvement, native-generation API, economic benefit or release/general compatibility established. Current district hook precedes this aggregation and an arbitrary counter-penalty can remove real later benefits.

- [Evidence: csc-ai-bakers-forecast-components-20261104.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-forecast-components-20261104.md)
- [Evidence: csc-ai-bakers-native-component-review-20261104.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-native-component-review-20261104.md)
- [Evidence: csc-ai-bakers-gameplay-component-review-20261104.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-gameplay-component-review-20261104.md)

Related: [AI-C050](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c050), [AI-C052](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c052), [AI-N068](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n068), [AI-N030](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n030), [AI-N029](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n029), [AI-N055](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n055).

## AI-C054

**CSC's loaded adjacency rules fit small per-rule encodings**

Status: accepted. Evidence: source, inference.

The current complete46-row bundled-adjacency inventory contains43 Boolean ring-one rules with maximum6 yield, two river-edge rules with maximum3 and one own-hills Wind rule with maximum1. All are positive SelfBonus. MAB's upstream ten-bit1023 architecture is much broader.317 actual shared-Lua count cases retain identical numeric payouts under bounded-binary or unit-step reconstruction; child counts would be460 to134 or265, with Mills20 to3 or4.

**Scope:** Read-only current CSC-only rules DB819d4288, independent CSC shared core813acb3d, MAB clean integration reference d852b84 and upstream base e978e6c. Complete rule bounds and5 used/55 declared source IDs; original MAB141 dispatched source functions. Actual Lua5.1 encoding comparison317 cases,24 focused core/scope checks and existing220-case policy suite.

**Limits:** No smaller production compiler, install, live gameplay or changed AI result. Smaller magnitude does not restore omitted property gates. Bounds are per rule, not combined Quarter returns or population/Service/export systems. Future coefficients, sources, wider rings and optional definitions need reviewed bounds. Existing empire-wide Mill eligibility versus public local design is unresolved; scope/stacking/save migration not silently changed.

- [Evidence: csc-ai-adjacency-simplification-20261104.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-adjacency-simplification-20261104.md)
- [Evidence: csc-ai-adjacency-range-and-provenance-20261104.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-adjacency-range-and-provenance-20261104.md)

Related: [AI-C049](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c049), [AI-N029](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n029), [AI-C055](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c055), [AI-C053](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c053).

## AI-C055

**Both Mills share the forecast leak; timing and canonicalization explain their difference**

Status: accepted. Evidence: static, runtime, inference.

Both Wind and Water consume all ten adjacency bits in the captured building forecasts. Their phantom components1589504/1408256/1356544 Q8 correspond to readiness24/25/26 at horizon50 and discount4.0; a reconstruction of the pinned native helper matches all480 captured effects. Water's lower-index mutually exclusive definitions independently exclude it from the measured district sums; this is not absence of its inflated building forecast.

**Scope:** Reanalysis of the closed archived80-to81 Delhi/Majapahit observation; pinned XP2 SHA324c51e9.480/480 numerical matches,40 unique amount/time cases. Fresh read-only native loader, adjacency, requirement and timing analysis; no game or new attachment. Wind139/Water140/NoRiver138 in the loaded mapping.

**Limits:** No exact attribution of each readiness ETA; no universal claim Water cannot be built. Changing definition order does not repair the encoding leak. Smaller encodings contain magnitude but not condition errors. Native Self is an unconditional addition and AdjacentRiver a Boolean input, so no drop-in proof for own-hill/per-edge/building-gated replacement. Direct district-owned OWNER path zero forecast is scoped static evidence and needs gameplay qualification.

- [Evidence: csc-ai-adjacency-simplification-20261104.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-adjacency-simplification-20261104.md)
- [Evidence: csc-ai-mill-adjacency-native-options-20261104.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-mill-adjacency-native-options-20261104.md)
- [Evidence: csc-ai-bakers-forecast-components-20261104.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-forecast-components-20261104.md)

Related: [AI-C054](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c054), [AI-N030](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n030), [AI-N068](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n068), [AI-C053](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c053), [AI-N055](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n055).

## AI-C056

**Local Mill unit steps replace the active ten-bit building graphs in source**

Status: accepted. Evidence: source.

The two Bakers Mill rules now explicitly use CITY_DISTRICTS and require a functioning local Mill in its own Quarter. Wind has one +1 step and Water three; the old twenty numeric-bit building attachments are removed while their compatibility definitions remain dormant. Actual shared-core writes clear legacy flags and publish the new steps. Generic rules and the v2 placement policy are unchanged.

**Scope:** 4 November 2026 source implementation and executed offline SQL/Lua5.1 fixtures on an in-memory clone of the immutable frozen MAB database. Local, remote, foreign, wrong-location and pillaged states; actual UI/GP adapters; duplicate compilation; dormant legacy references; stale properties; legal ranges; scanner and generic-bit preservation. MAB source review confirms omitted CSC CollectionType inherited its generic player-wide default.

**Limits:** Initial implementation was offline-only with FireTuner kept open. The later focused AI-C058/AI-C059 study verifies20 native payout/locality cases and the smaller forecast graph, with one direct Quarter-repair failure retained. Normal production repair, old-save migration, decision causality and benefit remain unverified. Bounds reduce capacity but do not restore AI condition handling. UI exact location relies on validated OnePerCity/prerequisite semantics when its API lacks GetBuildingLocation.

- [Evidence: csc-ai-local-mill-unit-steps-20261104.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-local-mill-unit-steps-20261104.md)
- [Evidence: csc-ai-mab-building-owner-scope-20261104.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-mab-building-owner-scope-20261104.md)
- [Evidence: csc-ce-develop-port-20261105.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ce-develop-port-20261105.md)

Related: [AI-C055](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c055), [AI-C052](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c052), [AI-C058](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c058), [AI-C059](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c059), [AI-C053](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c053), [AI-C054](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c054).

## AI-C057

**Hidden River Access markers have zero own captured value but indirect planning effects**

Status: accepted. Evidence: source, static, runtime.

Bakers SQL grants complementary River/NoRiver markers. Water requires River and excludes NoRiver/Wind; Wind excludes Water but is not restricted to non-river sites. Both markers have zero own captured forecasts and MustPurchase excludes their direct district contribution. Native prerequisite-depth traversal does not skip free/MustPurchase/present markers, while Water's NoRiver mutual-exclusion edge can exclude its district contribution through lower definition index even when absent.

**Scope:** Unchanged Bakers marker definitions, prior Delhi/Majapahit capture and pinned XP2 static paths; NoRiver138/Wind139 precede Water140. New controlled AI1/2 capture again has raw0 for both flags; mutable RiverAccess receives Water6980/6133Q8 through prerequisite propagation. All12 hidden definitions are MustPurchase and excluded from the direct district sum. Several absent Service definitions separately return unattributed20595Q8 when their prerequisite district exists; they do not feed these CSC producer chains.

**Limits:** Own zero applies to captured River flags, not every hidden building. Structural hidden Service income is not identified or a measured gameplay benefit. Prerequisite propagation is distinct from depth/ETA processing, whose exact effect remains unmeasured. No new native queue/UI legality test. Removing NoRiver alone leaves Wind canonicalization. Wind-anywhere/Water-only-river design and complementary presentation gates remain unchanged.

- [Evidence: csc-ai-river-access-flags-20261104.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-river-access-flags-20261104.md)
- [Evidence: csc-ai-bakers-forecast-components-20261104.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-forecast-components-20261104.md)
- [Evidence: csc-ai-mill-adjacency-native-options-20261104.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-mill-adjacency-native-options-20261104.md)
- [Evidence: csc-ai-mill-building-study-20261105.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-mill-building-study-20261105.md)

Related: [AI-C056](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c056), [AI-N068](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n068), [AI-C053](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c053), [AI-C055](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c055).

## AI-C058

**Local small Mill payouts pass native cases with a direct Quarter-repair failure retained**

Status: accepted. Evidence: source, runtime.

Native fixture deltas confirm Wind0/1 on flat/hills and Water floor(edges/2) for0–6 edges, own-Quarter activation, remote exclusion, removal and building pillage/repair. Twenty cases pass with exact locations, Boolean steps and cleared legacy bits. Direct Quarter repair fails: healthy complete Quarter/healthy Wind/STEP1=1 still yields0 through the next turn and exact reload. A later normal queued BUILD repair completes at4 but also leaves that affected checkpoint at0.

**Scope:** Pinned Windows GS/current four adjacency files, isolated CSC2a09, two controlled human0 cities. Final attempt keeps the same Quarter/Mill across the paired repair. All21 stages are captured but only20 pass; failed repair is explicitly record-only and driver reports mill_contracts_passed=false. Final probe and clean reload close normally with153preferences/autostartfalse and content verified. Follow-up reuses exact source1, grants its missing Craftsmanship civic, re-pillages retained objects, queues one legal stock BUILD repair and advances naturally1–4 without hooks or Production grants; completion and healthy state are observed.

**Limits:** Normal queued repair fails to recover an already affected diagnostic state; this does not prove that ordinary enemy/disaster pillage on a pristine normally constructed Quarter creates it. Direct Debug SetPillaged is not proven equivalent to normal pillage. No gameplay fix is claimed. Same-package reload preserves facts but does not validate old-MAB save migration. Forced inland Water tests effect, not availability. No economic benefit or full native Mill release qualification.

- [Evidence: csc-ai-mill-building-study-20261105.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-mill-building-study-20261105.md)
- [Evidence: csc-ai-local-mill-unit-steps-20261104.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-local-mill-unit-steps-20261104.md)

Related: [AI-C059](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c059), [AI-N074](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n074), [AI-C056](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c056).

## AI-C059

**CSC forecasts preserve amenities but omit and mis-gate other building relationships**

Status: accepted. Evidence: source, static, runtime.

The current one/three Mill roots replace the active ten-bit paths in native forecasts but are still credited without site/property eligibility. In two controlled cities, direct amenities dominate Bakery/Cafe/Tailor/FashionHouse values. Bakery/Cafe credit both mutually exclusive Mill recipient variants; three Wonder-linked Fashion GPP roots each credit768Q8 even with no such Wonders. Material collection, tourism and Service grant paths have missing native consumers here, while CityProperty and Dockmaster roots are accepted with zero results.

**Scope:** Seven ordinary/12 hidden definitions, all88 BM roots in AI1 rich/AI2 bare, controlled population15/unlocks and no Quarters at source. Source coordinates are{-9999,-9999}; readiness13/14 vs15/16,horizon50. Bakers district uplift27087/20346Q8; Tailors27141/23007. Negative raw Workshop-722/-481 becomes mutable26419/22526 through Tailor+Fashion propagation. Exact descriptor IDs, own caller sites, raw/mutable matrices and signed arithmetic reconcile.

**Limits:** No general constant weights or clean rich/bare causal comparison; fixtures bypass normal development. Missing consumer means observed null collection Next or effect Analyze at these inspected paths, not universal absence from every AI subsystem. Zero handled Dockmaster is not proof of unsupported effect. Specialist/cost residual, hidden Service structural income and CityCenter population/export channels remain unresolved. No weights, policy or CE API changed.

- [Evidence: csc-ai-mill-building-study-20261105.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-mill-building-study-20261105.md)
- [Evidence: csc-ai-effect-coverage-map-20261105.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-effect-coverage-map-20261105.md)

Related: [AI-C053](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c053), [AI-C055](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c055), [AI-C057](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c057), [AI-C058](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c058), [AI-C060](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c060), [AI-N074](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n074), [AI-C056](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c056).

## AI-C060

**A measured late correction removes two flat inland Bakers forecast errors**

Status: accepted. Evidence: source, runtime.

A single late write removes inapplicable Wind hill Production and Bakery/Café credit to the unavailable Water Mill. Reapplying Civ's positive-building gate makes the district deduction4398 Q8. In the matched replay the finished Bakers score becomes100223 Q8; Neighborhood remains the winner and Delhi submits the same five requests as the control.

**Scope:** Pinned XP2 SHA324c51e9, isolated CSC Online1–2, Delhi player1 city65536 flat inland Bakers plot1210. Native raw Wind1838/Bakery14269/Café10980, consumed invalid credits2560/1536/1024, revised admitted contributions0/12733/9956. The main CSC Lua library returns -4398 in GameCore_Tuner. A Frida adapter makes one guarded write. The replay's component ledger matches the control, native exit is0 and preferences and package restoration verify.

**Limits:** This flat inland candidate and three admitted native building forecasts. The exact deductions are measured credits, not fixed weights for other cities. The correction does not establish river-Mill choice, external customer valuation, economic benefit, combination with the early adjacency priority, or a recurring CE transport.

- [Evidence: csc-ai-late-placement-20261105.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-late-placement-20261105.md)

Related: [AI-C056](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c056), [AI-N076](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n076), [AI-N074](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n074), [AI-N075](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n075), [AI-C059](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c059).

## AI-C061

**Boston's ordinary Stage 2 exchange operated separately from Storekeeper**

Status: accepted. Evidence: runtime, source.

A functioning Boston Water Mill and adjacent Granary showed ordinary exchange yields before Feudalism. The same building yields persisted when a later Builder job removed the working Cattle Pasture. That supplier loss blocked the retained Service milestone while the ordinary exchange continued.

**Scope:** Isolated CSC Online protected Boston replay, Quarter 721, Granary 795 and Cattle 796. Synchronized UI and gameplay observations at turns 45, 48 and 51 found Granary Food 2 versus loaded base 1, Water Mill Production 1 and Gold 1, and working Base. At turn 54 the yields remained and the Base was gone. Feudalism and Storekeeper were absent in this observed interval.

**Limits:** Whole-building yield receipts on one chain, not an isolated measurement of every modifier, monetary transactions, or an active Storekeeper Service.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C059](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c059), [AI-C062](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c062), [AI-N086](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n086), [AI-N087](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n087).

## AI-C062

**One retained Boston Bakers chain reached native Storekeeper**

Status: accepted. Evidence: runtime, source.

Boston built the selected Quarter, kept and improved its only Base after a district deduction, and retained the working Pasture under the two-path Farm guard. Natural Engineering, Mill and Granary construction and Feudalism produced a working Storekeeper chain at two observed boundaries.

**Scope:** One isolated CSC Online Boston case on patched stock XP2. Bakers plot 721, Cattle Pasture 796 and Granary 795. At turns 63 and 66 the Water Mill was functional, Granary Food was 2 versus base 1, Mill Production and Gold were 1 each, the Storekeeper marker was present and its Growth property was 1. Exact turn-66 save, normal exit and restored preferences and package.

**Limits:** One controlled red-thread milestone. The actual city Growth percentage, a fully calibrated automatic policy, native bid magnitudes for buildings or research, broad material retention and a release carrier remain separate work.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-N085](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n085), [AI-C063](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c063), [AI-N083](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n083), [AI-N086](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n086), [AI-N088](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n088), [AI-C061](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c061).

## AI-C063

**Boston's working Bakers chain survived 141 turns before the Pasture failed**

Status: accepted. Evidence: runtime, source, static, inference.

The exact working Boston checkpoint retained the original Cattle Pasture, Water Mill, Granary and Storekeeper through 141 completed turns. The first failure at turn 207 was consistent with nearby weather damage. By the turn-210 checkpoint the Cattle remained, the Pasture was absent and the Water Mill was pillaged.

**Scope:** One isolated Online Boston continuation on patched stock XP2. Turn 66 exact save, 2,335 player-phase samples, synchronized yield readings at inactive boundaries, one scoped Farm veto and normal closure. Granary 795, Quarter 721 and Cattle 796. An exact turn-186 reload reproduced the first failure at turn 207 and caught the removal callback at turn 209.

**Limits:** A Crippling Blizzard was logged near both plots on turn 207. The initial run did not record the damage source for each plot. This branch stops short of the 150-turn target. AI-C064 covers a separate continuation.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-N088](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n088), [AI-C064](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c064), [AI-C062](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c062).

## AI-C064

**The same Boston Bakers chain operated for 152 consecutive turns in a separate continuation**

Status: accepted. Evidence: runtime, source.

The exact Boston Cattle Pasture, Quarter, Water Mill, Granary and active Storekeeper stayed in operation from the turn-90 checkpoint through the turn-242 checkpoint. Exact chain checks passed at all 2,388 recorded player-turn ends, with 20 independent yield boundaries. The guard made no interventions in this interval.

**Scope:** One isolated CSC Online save continuation on patched stock XP2. Player 3, Boston 131073, Quarter and Water Mill 721, Granary 795, Cattle Pasture 796. Granary Food 2 against database base 1 and Mill Food 1 throughout the sampled yield boundaries. Verified turn-90 and turn-242 save identities and closed controller run.

**Limits:** The earlier Boston blizzard did not recur in this continuation. This demonstrates duration in one established chain. Damage resilience, post-disaster repair, generalized bid calibration and causality of the playback divergence remain open.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C063](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c063), [AI-C062](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c062).

## AI-C065

**The main CSC district policy preserved Boston's only Base deposit in a matched CE replay**

Status: accepted. Evidence: runtime, source.

The control built Campus over Cattle. The main CSC publisher supplied finite district-site deductions to the CE score API, and in that arm Boston built Campus on a different plot and worked the original Cattle Pasture by turn 37.

**Scope:** Same archived turn-31 Boston save and corrected CE DX11 score build in both arms. Control Campus at plot 796. Treatment Campus at 720, working Cattle Pasture at 796, 51 score changes across the recorded policy refreshes and zero native faults. Both arms closed and restored.

**Limits:** The isolated study supplied original seat roles for this old save. The observed score count covers the full publication, and the comparison verifies one physical supplier outcome. The replay does not qualify normal-start role capture, destructive Builder work, general calibration or Workshop delivery.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C062](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c062), [AI-N086](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n086), [AI-N088](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n088), [AI-N090](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n090).

## AI-C066

**The main CSC Builder policy kept Boston's Cattle Pasture through Storekeeper activation**

Status: accepted. Evidence: runtime, source.

Both arms ran the same automatic district policy. Adding the Builder allowance kept the mapped Cattle Pasture while the control removed it and lost the deposit. The treatment then verified actual exchange yields and Storekeeper.

**Scope:** Exact turn-45 Boston save on the patched Steam DX11 CE review build. Farm on plot 796 was priced at the native ineligible value. One published site, 23 score changes, zero Builder faults and operating Service at turns 63 and 66. Both arms closed and restored.

**Limits:** The saved fixture supplied original seat roles. It qualifies a forecast-stage intervention for one supplier. Safe alternative completion, already assigned work, normal starts, direct harvest routes and Workshop delivery remain open.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C065](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c065), [AI-N091](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n091), [AI-N092](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n092).

## AI-C067

**Boston's stock recovery baseline left both damaged Bakers links inactive through turn 234**

Status: accepted. Evidence: runtime, static, source.

Cattle remained available after the Pasture was destroyed, but the stock replay rebuilt no Pasture and left the Water Mill pillaged. A St. Basil's Cathedral tree reserved the Cattle site while Boston was producing a Spaceport.

**Scope:** Exact archived natural turn-210 interruption, stock patched XP2, replay through turn 234 without policy writes or Farm filtering. Cattle at 796, damaged Water Mill at 721, Granary at 795 and no working Storekeeper at sampled boundaries.

**Limits:** The Wonder reservation identifies a competing claim. Its lifetime and causal impact on Builder assignment need a matched test. The occupied queue does not establish that an available Mill repair would lose a fresh production decision. No recovery intervention was tested.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C066](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c066), [AI-N093](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n093), [AI-C063](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c063).

## AI-C068

**CSC redirected the native Wonder reservation away from Boston's Cattle without restoring the chain**

Status: accepted. Evidence: runtime, static, source.

The main publisher protected critical supplier sites from new Wonder placement scores. The control reserved the Cattle tile for St. Basil's Cathedral. The treatment picked Országház and reserved a different tile. Boston still had no working Pasture or Mill at the end.

**Scope:** Same turn-210 damaged Boston save, same patched Steam DX11 CE build, and identical district and Builder policies. Only the treatment staged Wonder protection. Turn-211 reserve success at (56,10) in control and (53,9) in treatment. Cattle plot 796 remained developable in the treatment at turn 222.

**Limits:** Averted a newly selected Wonder claim in one replay. Safe alternative construction, cancellation of an existing claim and independent recovery of the Pasture or Mill remain unproven.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C065](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c065), [AI-C066](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c066), [AI-N094](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n094), [AI-C067](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c067).

## AI-C069

**Boston's eligible Water Mill repair waited behind other contracts and completed**

Status: accepted. Evidence: runtime, static, source.

The late Water Mill repair lost a queue slot to Encampment and executed when the district completed. In a separate Mill-only damage state, stock fallback production repaired the Mill and restored the full Bakers chain with its intact supplier.

**Scope:** Patched stock XP2. Late Boston contract 5997 refreshed to 639408 Q8 and lost to Encampment at 3694136 Q8 on turn 250. It executed on turn 252 and completed on 253, with restored building yields and the Pasture still down. Separate turn-66 Boston setup pillaged only the working Mill. Stock fallback queued it on turn 69 and completed the repair on turn 70. The synchronized turn-72 read had working supply, exchange yields and Storekeeper Growth.

**Limits:** Two states in the same world, one with controlled Mill damage. This does not establish general recovery across seeds, repaired Quarters or customers, nor supplier recovery after destruction.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C068](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c068), [AI-C067](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c067), [AI-N025](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n025), [AI-N094](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n094).

## AI-C070

**An Irrigation boost harvested Boston's Cattle before the missing Pasture could be rebuilt**

Status: accepted. Evidence: runtime, static, source.

Boston retained a positive Pasture forecast while another ordinary improvement tree occupied its slot. When that slot opened, the Irrigation boost claimed the Cattle and the ordinary route proposed a Camp elsewhere. An exact Builder clearance and harvest preceded the disappearance of the deposit.

**Scope:** Controlled removal of the Pasture at turn 66 with Mill and Granary intact, stock patched XP2. Pasture cached 28194 to 38463 Q8 in the first six checks. The boost reserved (56,10) on turn 72, and Builder 2228225 cleared and harvested it on turn 73. The turn-75 census showed no Cattle and no Storekeeper.

**Limits:** One controlled supplier-loss scenario. Protection and a positive recovery preference need separate causal checks. The same fixture does not establish natural recovery or cross-seed reliability.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C066](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c066), [AI-C068](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c068), [AI-N096](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n096), [AI-C069](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c069).

## AI-C071

**Farm score suppression did not prevent the turn-73 Irrigation harvest**

Status: accepted. Evidence: runtime, source.

The main CSC publisher enabled CE Builder protection on the exact missing supplier. CE recorded Farm score writes to the native ineligible floor. Both cold-load arms nevertheless executed the same Irrigation harvest and lost the Cattle.

**Scope:** Patched Windows XP2 and the same CE binary and turn-72 autosave in both arms. Treatment first writes 41309 and 42128 Q8 to minus 2559744 on plot 796. Both arms reserved the plot on turn 72, logged Builder 2228225 harvesting on turn 73, and ended with no deposit at turn 84.

**Limits:** The CE receipts group writes by publication. They do not establish whether the relevant selector read that score before it committed or whether the job reused a prior location. Earlier protection and execution revalidation are separate questions.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C066](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c066), [AI-C070](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c070), [AI-N092](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n092), [AI-N096](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n096).

## AI-C072

**Earlier Builder protection redirected the boost while Camp still beat the missing Pasture**

Status: accepted. Evidence: runtime, source.

With protection live from turn 69, the relevant Farm selector read the ineligible Cattle score and chose a different plot. The Irrigation job reserved elsewhere and the Cattle survived. Boston still admitted ordinary Camp jobs ahead of the eligible Pasture.

**Scope:** Matched patched Windows XP2 and CE replay from the same turn-69 autosave. Boston's Farm score changed from 38655 Q8 to minus 2559744 at the traced selector. Treatment kept the Cattle through 81. At the first two open ordinary slots, treatment Camp scores of 35432 and 39518 exceeded Pasture scores of 29056 and 32096 Q8.

**Limits:** One controlled missing-Pasture fixture. Neither arm restored Storekeeper by 81. The turn-72 failure and this replay leave harvests already committed when protection begins unverified.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C066](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c066), [AI-C070](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c070), [AI-C071](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c071), [AI-N096](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n096).

## AI-C073

**A bounded eligible Pasture bid restored Boston's missing supplier and Storekeeper**

Status: accepted. Evidence: runtime, source.

With Builder protection held constant, a positive Pasture adjustment changed the admitted ordinary job from Camp to Pasture. The AI assigned a Builder, rebuilt the original Pasture and restored the Storekeeper growth property and supplier output.

**Scope:** Same patched XP2, CE and turn-69 checkpoint in both arms. A fixture-only 8192 Q8 addition lifted the eligible Pasture from 29056 to 37248, compared with the control Camp's 35432. The AI reserved the Cattle on 72 and logged Pasture work on 74. The Pasture and operating Storekeeper were verified at 75 and 78. Control was still missing both at 87.

**Limits:** One controlled missing-improvement fixture. The diagnostic adjustment still needs reusable CE and CSC integration. The study does not qualify fresh seeds, general Builder supply, or repair of a pillaged improvement.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C069](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c069), [AI-C071](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c071), [AI-C072](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c072), [AI-N092](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n092), [AI-N096](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n096).

## AI-C074

**A one-shot native Clear Plot failure preserved the Cattle and reopened the supplier site**

Status: accepted. Evidence: runtime, source.

After the Irrigation tree had reserved the Cattle, rejecting the ready clearance stopped its harvest. The AI later reserved and improved the same tile through its ordinary Pasture job and restored Storekeeper.

**Scope:** Matched turn-72 fixture, same CE and score-stage protection in both arms. Treatment alone changed Builder 2228225's ready status from 1 to 3 on plot 796. The control harvested at 73. The treatment logged native Clear Plot failure, an ordinary Pasture reservation at 78, successful work at 79, and operating Storekeeper at 81.

**Limits:** One diagnostic fixture and one known Builder, plot and route. The replay verifies subsequent site access and output. It does not establish general cancellation semantics, cover other destructive operations, or ship a reusable CE execution guard.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C072](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c072), [AI-C073](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c073), [AI-C071](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c071), [AI-N097](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n097).

## AI-C075

**CSC's automatic CE supplier bid restored the exact native Storekeeper effect**

Status: accepted. Evidence: runtime, source.

The main CSC gameplay publisher staged a compatible Pasture preference through CE. The AI chose and completed the Pasture. The native Storekeeper attachment and growth effect became active on the verified Boston City Center recipient.

**Scope:** Patched XP2 and CE candidate 32e6edb. Same turn-69 save, publisher and protection in both arms. Control hid the optional bid API. The native treatment receipt raised the eligible Pasture from 29056 to 37248 Q8. Work succeeded on 74. Modifier 16874 was active on exact City Center object 782 at 75 and 78. Control had no Boston recovery at 81.

**Limits:** One controlled missing-Pasture fixture without Frida. Unique replacement and pillaged supplier branches still need runtime coverage. The samples do not establish cumulative duration or fresh-game reliability.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C069](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c069), [AI-C074](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c074), [AI-C073](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c073), [AI-N092](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n092).

## AI-C076

**A naturally damaged Boston chain remained down despite keeping its Cattle**

Status: accepted. Evidence: runtime, source.

The Wonder-protected continuation retained a viable Cattle deposit. Boston did not submit the Water Mill repair or rebuild the Pasture. The existing supplier preference required the Mill, so simultaneous loss still needs coordination.

**Scope:** Closed continuation from the previously verified turn-222 protected Boston checkpoint with CE 32e6edb and the main CSC policy. Fourteen samples through 264 retained Cattle and the functioning Granary, with no working Mill, Pasture or Storekeeper.

**Limits:** Single natural trajectory. The logs do not establish the Mill's value at each decision, or whether investment would have been preferable to late science and military commitments.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-N094](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n094), [AI-C068](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c068), [AI-C069](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c069), [AI-C075](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c075).

## AI-C077

**The reusable CSC and CE harvest guard preserved a committed supplier and restored Storekeeper**

Status: accepted. Evidence: runtime, source.

CSC published its protected supplier sites to the CE Clear Plot gate. After the native job selected its worker, CE returned failure for the bound harvest. Boston later reused the site and restored the exact active Storekeeper effect.

**Scope:** Same turn-72 fixture and CE 4f6f235 in both arms without Frida. Treatment logged a single native rejection for player 3, plot 796, Builder 2228225, followed by Pasture work at 79 and native Storekeeper on the exact City Center at 81 and 84. Control harvested at 73 and remained down at 84.

**Limits:** One observed Clear Plot harvest route. Feature removal, direct harvest and non-harvest improvement replacement still need separate coverage. No cumulative or fresh-game qualification.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C075](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c075), [AI-C076](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c076), [AI-C074](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c074), [AI-N097](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n097).

## AI-C078

**Boston's eligible Mill repair lost building selection to Military Academy**

Status: accepted. Evidence: runtime, static, source.

On the protected natural-damage branch, Boston's Mill passed six native building requirement checks. Military Academy won each building comparison. The queue later used generic offense to train Modern Armor.

**Scope:** Read-only CE-compatible trace from the verified turn-258 Boston checkpoint through 264. Academy contract 6344 linked index 27 to the native building log. In the final fallback comparison the Mill cache was 685413 Q8, and the Academy's winning building value and refreshed contract were 746032 Q8.

**Limits:** The Mill cache and the Academy's effective value are different stages. The trace did not measure the Mill's effective operand or the subsequent unit and project comparison, so it does not calibrate a repair bid or explain the fallback in full.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C069](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c069), [AI-C076](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c076), [AI-N094](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n094).

## AI-C079

**A rejected project intercepted Boston's building fallback**

Status: accepted. Evidence: runtime, static, source.

In Boston's turn-261 replay the Mill lost the effective building comparison to Military Academy. The city ranked a project above the Academy, failed to start it, and queued Modern Armor through generic offense without retrying the building.

**Scope:** Exact turn-261 autosave through 264 with read-only observation on patched XP2 DX11. Effective Mill 685413 Q8, Academy 746032, ordinary unit 77654 and project 1428800. Project start returned false before the generic choice. The city log confirms Modern Armor on turn 262.

**Limits:** One comparison on one branch. The failed project's score does not calibrate repair benefit, and its rejection gate was not isolated.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C078](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c078), [AI-N098](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n098).

## AI-C080

**A Mill preference won the default building ranking without reaching repair**

Status: accepted. Evidence: runtime, static, source.

A +98304 Q8 diagnostic preference made the Water Mill the building winner. The project still won the category comparison and failed CanAdvance. The default queue still selected the generic offense unit.

**Scope:** Matched turn-261 Boston save, patched XP2, identical CSC and CE protection in both arms. The default building changed from Academy at 746032 Q8 to Mill at 783717 Q8. The project retained 1428800 Q8. The other observed building call was threat review. Both arms lacked Storekeeper at turn 267.

**Limits:** No Mill request or successful repair in this pass. The preference was a diagnostic register adjustment, not a calibrated CSC release policy. Filtering an unavailable project may admit an earlier contract before default building choice.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C079](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c079), [AI-N098](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n098).

## AI-C081

**An integrated Bakers site bid raised the native proposal on the matched start**

Status: accepted. Evidence: runtime, source.

The corrected normal-start CSC publisher delivered positive owned-site bids to CE. In the matched pair Ancyra proposed the same Bakers site with value 349 under tuning and 325 untuned, then queued the same contract.

**Scope:** Stock-AI Continents development seed on Small map size through turn 45 with identical starting census and packages. Only the publisher action was absent in control. The tuned arm recorded 99 native changes from positive-only publications. Ancyra reserved (24,19), submitted contract 422 at 39 and entered production at 44 in both arms.

**Limits:** One start and short window. The bid reached a proposal, but no major-AI Bakers choice divergence, completion or active Storekeeper was observed by 45. No tile purchase was involved.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C061](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c061), [AI-N099](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n099).

## AI-C082

**Screening project eligibility exposed a valid Terrestrial Laser**

Status: accepted. Evidence: runtime, static, source.

Checking native CanAdvance before a project could take the lead let Boston choose a valid Terrestrial Laser. Without the screen the unavailable winner failed and Boston trained Modern Armor through generic offense.

**Scope:** Matched turn-261 Boston save through 264, with no Mill score change. Project 25 failed CanAdvance in control. Project 26 survived the screen at the same 1428800 Q8 score and passed operation validation. Boston's build log names Terrestrial Laser on turn 262.

**Limits:** Scoped diagnostic on one save. Both arms lacked a working Mill, Pasture and Storekeeper. This did not calibrate or ship a repair policy.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C080](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c080), [AI-C079](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c079).

## AI-C083

**Stock AI restored Storekeeper after deferring a Mill-only repair**

Status: accepted. Evidence: runtime, source.

Boston executed an existing Theater Square contract, then repaired its Water Mill after the district finished. Its exchange and Storekeeper resumed with the original Pasture.

**Scope:** Turn-114 healthy stock checkpoint with only the Mill pillaged by the setup. Theater Square entered production at 118. Mill contract 2028 was offered at 119 and executed at 124 at 544874 Q8. The turn-126 endpoint showed working exchange, Storekeeper and building yields.

**Limits:** One controlled loss with intact supply, customer and Feudalism. No calibrated repair bid, joint-damage result or duration after recovery was measured.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C080](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c080), [AI-C082](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c082).

## AI-C084

**The Alexandria Troas Pasture bid reached native scoring without a working Pasture**

Status: accepted. Evidence: runtime, source.

At the turn-100 normal-start endpoint, Alexandria Troas had its Quarter, Water Mill, Granary and Feudalism. The sole Cattle deposit remained unimproved despite repeated exact native Pasture adjustments.

**Scope:** One Small Continents development run with five original stock AI majors, integrated CSC and local CE. Four Quarters complete and two unfinished at 100. None of the 98 interior samples recorded an active Storekeeper. Alexandria Troas received +8192 Q8 on plot 2312 while the ordinary tree repeatedly reserved forest (20,30).

**Limits:** No matched untuned arm to 100. The Builder logs establish competing work and scoring but not why the Pasture failed admission or whether a reachable Builder could execute it. No qualification claim.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C073](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c073), [AI-C081](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c081).

## AI-C085

**Another Pasture outranked Alexandria Troas's Bakers supplier after the job slot opened**

Status: accepted. Evidence: runtime, source.

The native ordinary improvement selector chose another Pasture in all three open comparisons. The Bakers Cattle was owned and selectable, with no reservation and an existing positive policy bid.

**Scope:** Read-only continuation from the exact turn-100 normal-start endpoint through 112. Nine of twelve proposal checks had an occupied improvement tree. In the three open checks the selected Pasture at (18,29) led the Bakers Cattle at (18,31) by 5888 Q8 after its +8192 Q8 policy adjustment. The city found a Builder for the competing work.

**Limits:** One save and bounded trace. No stronger bid or Builder assignment to the Bakers supplier was tested. Its Pasture and Storekeeper remained absent at the endpoint.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C073](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c073), [AI-C084](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c084).

## AI-C086

**A matched Pasture adjustment changed Alexandria's reservation and reached Builder assignment**

Status: accepted. Evidence: runtime, source.

An extra 6144 Q8 made the Bakers supplier win all three open Pasture comparisons. Alexandria reserved it, found a Builder and reached the movement step, with no working Pasture by turn 112.

**Scope:** Same normal-start turn-100 save and packages as AI-C085, replayed through turn 112. The adjusted location was (18,31). Native behavior logged assignment on turns 105, 107 and 110, and no active original-major Storekeeper was sampled. In the turn-112 continuation without the extra bid, the AI chose the competing site again and completed its Pasture.

**Limits:** A scoped diagnostic amount on one save. It establishes a choice and assignment effect, with movement, execution, payout and reusable calibration still open.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C085](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c085).

## AI-C087

**Keeping the Alexandria Pasture bid through reassignment delivered Storekeeper**

Status: accepted. Evidence: runtime, source.

On the same turn-112 save, the retained extra Pasture bid redirected the new ordinary job to the Bakers supplier. A Builder completed it and the exact City Center received native Storekeeper Growth.

**Scope:** Matched continuations through turn 122 with the same local CSC and CE packages. Both selected a Pasture job at 113 and completed it at 118. Control built at (18,29), while the treatment added 6144 Q8 to the integrated 8192 and built at (18,31). Storekeeper operated on turns 119–121 in treatment and was absent in control.

**Limits:** Scoped diagnostic amount, one normal-start-derived chain, and a short Service window. This does not establish integrated use of the wider amount or qualify general play.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C086](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c086).

## AI-C088

**The integrated calibrated supplier policy reproduced the Alexandria Storekeeper**

Status: accepted. Evidence: runtime, source.

The main CSC publisher and widened CE cap delivered a 14336 Q8 Pasture bid without an external score writer. Native work improved the Bakers supplier and the exact Storekeeper Growth effect activated.

**Scope:** Exact turn-112 treatment checkpoint through 122, same physical source as AI-C087. Package difference was restricted to the CE DLL and three committed CSC AI Lua files. CE first reported 20480 to 34816 Q8 for the exact Pasture. Construction occurred at 118, with Growth active on 119–121.

**Limits:** The save already carries the earlier diagnostic history. The wider cap and 56-unit ready-chain preference remain development calibration and need fresh-game, multi-chain and duration validation.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C087](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c087).

## AI-C089

**A fresh calibrated game produced Alexandria's first active Storekeeper**

Status: accepted. Evidence: runtime, source.

In a normal-start game the integrated supplier preference reached native scoring, the AI built the Bakers Pasture, and six active Storekeeper turns were measured.

**Scope:** Same Small Continents setup as AI-C084, extended to 125 with the calibrated packages. Alexandria improved Cattle 2312 on 118 and operated Storekeeper on 119–124. The census had nine completed and two unfinished Bakers Quarters across five original major AIs.

**Limits:** One seed, one working chain and six active turns. No lower-cap or untuned arm to 125. It does not qualify duration, multi-chain performance or other maps.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C084](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c084), [AI-C088](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c088).

## AI-C090

**Melbourne's available Wind Mill lost ordinary building nomination to Amphitheater**

Status: accepted. Evidence: runtime, static, source.

The Wind Mill passed native requirements and scored 93359 Q8 in the ordinary 0/0 comparison. Amphitheater won at 205591 Q8. Other queue passes accepted existing Star Fort and Commercial Hub contracts.

**Scope:** Read-only continuation of the fresh calibrated turn-125 save through 134. UI queue confirmed Wind Mill available at 125. Ten native building checks passed the Mill's requirements, including the ordinary proposal caller at 3e160a. Amphitheater contract 2391 was logged at 132.

**Limits:** No score change. The two observed queue passes used existing offers, so these traces do not establish a Mill-versus-contract comparison. Melbourne did not construct the Mill by 134.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C078](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c078), [AI-N025](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n025), [AI-C089](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c089).

## AI-C091

**Melbourne's Wind Mill nomination bid changed the offered building but not the offer's pricing**

Status: accepted. Evidence: runtime, static, source.

A matched diagnostic made the eligible Wind Mill win the building nomination at 208047 Q8. The city submitted a native Wind Mill offer at 93184 Q8, based on its ordinary cache instead of the nomination result.

**Scope:** Same turn-125 save and packages as AI-C090 through 134. One +114688 Q8 adjustment at the ordinary 0/0 comparison. The native behavior and city log linked the valid Wind Mill to contract 2391 on turn 132. Earlier Star Fort and Commercial Hub production remained the same.

**Limits:** No observed Wind Mill production or Melbourne Service by 134. The interval ended while the Commercial Hub was in production, before the Wind Mill offer could compete at the next opening.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-N023](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n023), [AI-N025](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n025), [AI-C090](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c090).

## AI-C092

**Melbourne executed the Wind Mill offer at its native refreshed value**

Status: accepted. Evidence: runtime.

The nominated Mill offer refreshed from 93184 to 141617 Q8 and the native queue accepted it without another score adjustment. Melbourne completed the Mill and recorded six active Storekeeper turns.

**Scope:** Matched read-only continuations of the two turn-134 saves from AI-C090 and AI-C091 through 144. Treatment contract 2391 entered production on 135, completed on 137, and the Service operated on 138–143. The control executed Amphitheater under the same contract ID and had no Mill or Service in Melbourne by 144.

**Limits:** One city and one pair of continuations. Exact unit and project gate operands were captured only in the control. The earlier nomination used a diagnostic adjustment whose amount has not been generalised.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-N025](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n025), [AI-C091](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c091).

## AI-C093

**Integrated CSC and CE reproduced the Melbourne Wind Mill nomination and Service**

Status: accepted. Evidence: runtime, source.

CSC published a bounded preference for the ready chain. CE increased the ordinary Wind Mill nomination from 93359 to 208047 Q8 once, and the native offer, construction and active Storekeeper followed without an external score writer.

**Scope:** Exact turn-125 Melbourne checkpoint through 139 on the pinned Steam XP2 and CE review build. Native contract 2391 carried the Mill on 132, started on 135, completed on 137, and Storekeeper operated on the measured turn 138. The matched no-bid replay with the same reviewed DLL carried Amphitheater.

**Limits:** One saved city and a one-turn integrated payout window. The bounded 448-unit preference is an initial fixture calibration. Water Mill behavior, wider balance, mature-game overhead and fresh-start repeatability remain open.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-N020](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n020), [AI-N025](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n025), [AI-C092](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c092).

## AI-C094

**Ancyra's Granary lost ordinary nomination and its open production slot went to Cuirassier**

Status: accepted. Evidence: runtime.

Ancyra could build the Granary but it lost two ordinary comparisons to Castle. An already offered Cuirassier won the observed production opening. No Granary offer reached that queue gate.

**Scope:** Read-only turn-139 to turn-150 continuation of AI-C093. Ancyra had an adjacent working Rice Farm and Feudalism but neither Granary nor Mill. The two Castle margins were 148034 and 120844 Q8.

**Limits:** One city and a short interval. The measured margins do not value the two-building investment or prove how a Granary offer would compete at another opening.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-N020](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n020), [AI-N025](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n025), [AI-N102](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n102), [AI-C093](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c093).

## AI-C095

**Trebizond's Granary lost ordinary nomination to Library with a working Water Mill present**

Status: accepted. Evidence: runtime.

The legal Granary reached the ordinary nomination at 46458 Q8. Library won at 119277 Q8 and became offer 3238. Earlier production openings accepted Star Fort and Theater Square contracts.

**Scope:** Read-only turn-150 to turn-164 continuation of AI-C094. Trebizond had the working Water Mill and adjacent City Center with Granary available. Its Wheat remained unimproved at the start.

**Limits:** One city and one ordinary comparison. The margin measures competition with Library here. It does not price the whole exchange or establish that a Granary offer would win production.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-N020](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n020), [AI-N025](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n025), [AI-C094](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c094).

## AI-C096

**A matched Trebizond nomination produced a valid Granary offer at its native cache value**

Status: accepted. Evidence: runtime.

A one-shot preference increased the ordinary Granary comparison from 46458 to 120186 Q8. Granary replaced Library in offer 3238, which validated at 46336 Q8.

**Scope:** Same turn-150 source and endpoint as AI-C095. A 73728 Q8 diagnostic applied after native eligibility. Star Fort and Theater Square took the same earlier production slots.

**Limits:** The Theater Square was still in progress at 164. No Granary completion, exchange or Service observed. The diagnostic crosses a measured gap and does not estimate a general preference.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C091](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c091), [AI-N025](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n025), [AI-C095](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c095).

## AI-C097

**Trebizond's nominated Granary was purchased through the admitted contract**

Status: accepted. Evidence: runtime, static.

Trebizond purchased Granary contract 3238 on turn 164 without a further score adjustment. Its two observed production openings went to Library and Encampment.

**Scope:** Read-only continuation from AI-C096 to 178. Granary was working at plot 988 on the endpoint, but the adjacent Water Mill was pillaged and the Granary showed base Food.

**Limits:** One post-nomination case. The late endpoint cannot establish pre-damage exchange. The exact Gold cost and threshold operands were not captured.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-N103](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n103), [AI-C096](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c096).

## AI-C098

**Charleston's Maize Farm completed the third active Bakers chain in the development game**

Status: accepted. Evidence: runtime.

CE logged the ready-chain Farm bid on Maize 2100, raising it from 58005 to 72341 Q8. The endpoint had a working Maize Farm and Charleston operated Storekeeper on both measured turns 176 and 177.

**Scope:** Same turn-164 to turn-178 development continuation as AI-C097. Charleston already had the working Water Mill, Granary and Feudalism. Alexandria and Melbourne operated for all 13 measured interior turns.

**Limits:** Development continuation, two measured turns in the new chain and no matched no-bid arm for Charleston. The observations do not establish the bid's causal margin or long-run qualification.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C088](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c088), [AI-C089](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c089).

## AI-C099

**The purchased Trebizond Granary paid the ordinary exchange with its working Water Mill**

Status: accepted. Evidence: runtime.

After the native purchase, the Granary produced two Food against base one and the Water Mill produced one Production and one Gold against source zero.

**Scope:** Read-only repeat of the turn-164 source from AI-C097 to the turn-167 exchange snapshot, before the later Mill damage.

**Limits:** One working ordinary exchange snapshot. It does not establish Trebizond Storekeeper or a reusable bid amount.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C097](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c097).

## AI-C100

**Trebizond's native Granary forecast returned zero for the exchange roots and priced one Food near 18–19 units**

Status: accepted. Evidence: runtime, static, source.

Four read-only BuildingValue calls admitted all four Granary-owned Mill yield roots and returned zero for each. The intrinsic Food normalization and native income stream imply about 18–19 utility units for one additional Food in that case.

**Scope:** Trebizond turn-150 checkpoint to 154, with a working Water Mill and a legal unbuilt Granary. Native Food normalization was 383–395 Q8 and the observed income stream spanned 12–50 turns.

**Limits:** One city's stream and an approximate marginal Food value. Production, Gold, future Storekeeper, other cities and a live unique replacement remain unpriced.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-N026](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n026), [AI-N076](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n076), [AI-C099](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c099).

## AI-C101

**The calibrated Granary Food bid reached the native nomination while Library still won**

Status: accepted. Evidence: runtime, source.

The clean CE replay logged the exact 4608 Q8 addition to Trebizond's Granary, from 46458 to 51066 Q8. The city submitted the same Library offer as in the control.

**Scope:** Exact turn-150 replay through 164 with the pinned reviewed CE, integrated CSC policy, bounded packet logging and no external attachment.

**Limits:** One native comparison in one saved city. The policy delivered its Food term and preserved the competing choice. It has not yet changed an ordinary-start Granary selection or verified a live unique replacement.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C095](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c095), [AI-C100](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c100).

## AI-C102

**Native Production and Gold weights support a 52-point initial bid for the ordinary Granary exchange**

Status: accepted. Evidence: runtime, static, source.

Same-player intrinsic yield references put one Production and one Gold at about 17.5 points each in the observed Granary income window. Together with the Food term, the initial rounded CSC bid is 52 points.

**Scope:** Read-only repeat of AI-C100 from turn 150 to 154. Sixteen positive inputs of each yield used the same player valuation object. The Granary's own income timing supplies the common 12.06 factor.

**Limits:** One player's strategic weights and one income window. The calibrated bid is a coarse preference for an existing working Mill, with no deferred benefit or live unique-replacement claim.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C099](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c099), [AI-C100](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c100).

## AI-C103

**The complete 52-point exchange preference reached native Granary nomination**

Status: accepted. Evidence: runtime.

The packaged CSC policy and reviewed CE changed Trebizond's Granary from 46458 to 59770 Q8. Library kept the same native offer. Passive dependency snapshots completed at turns 153 and 160.

**Scope:** Exact turn-150 Trebizond checkpoint to 164 with the 52-point CSC policy and no external attachment. CE recorded the exact city and building key.

**Limits:** One saved city. This verifies delivery and the preserved choice at that opening. Native selection and resulting exchanges across ordinary starts still need evidence.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C101](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c101), [AI-C102](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c102).

## AI-C104

**Melbourne bought its nominated Wind Mill and activated Storekeeper from a normal start**

Status: accepted. Evidence: runtime.

Integrated CE applied the 448-point Wind Mill nomination preference in Melbourne. Native production chose a Knight and then an Industrial Zone during earlier offers. The AI bought Wind Mill offer 1907 on turn 113, and the native Storekeeper attachment and Growth recipient were active from turn 114.

**Scope:** One ordinary Small Continents development seed with frozen CSC and CE packages, stock AI, no external score writer and strict native effect samples through turn 154.

**Limits:** No same-package no-bid arm for this run. The evidence establishes delivery, a purchase and realised Service, with no causal estimate or general calibration of 448 points.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C093](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c093), [AI-N103](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n103).

## AI-C105

**Launceston received the full Granary exchange bid, bought the Granary and activated Storekeeper**

Status: accepted. Evidence: runtime.

In an ordinary-start development game, Launceston bought a Water Mill on 181. The full 13312 Q8 exchange bid changed its Granary candidate from 78805 to 92117 Q8 in the next nomination interval. It bought the resulting offer on 188 and first operated Storekeeper on 189.

**Scope:** One ordinary Small Continents development seed with integrated CSC and CE, exact nomination and city contract receipts, and native attachment and Growth recipient samples.

**Limits:** One city and no matched no-bid arm. The sequence proves live delivery and follow-through. It cannot establish that the bid changed the winner. Activation was too late for 100 active turns by the endpoint.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C103](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c103), [AI-N103](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n103).

## AI-C106

**Heidelberg repaired its Maize Farm and regained Storekeeper in an ordinary game**

Status: accepted. Evidence: runtime.

Heidelberg first operated Storekeeper on 178. It was inactive on 184–186. The native improvement tree moved a Builder to its Maize tile and reported a successful Farm repair on 185. Native Storekeeper resumed on 187 for the same Quarter and City Center.

**Scope:** One ordinary Small Continents development seed. The exact plot reservation, native repair and realised Growth effect are recorded by independent logs.

**Limits:** The damage source was not identified. This is a supplier repair through the ordinary AI and does not isolate a treatment effect or cover Mill or Granary damage.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C087](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c087), [AI-C088](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c088).

## AI-C107

**Heidelberg's Dam removed its only Maize supplier despite the district-score deduction**

Status: accepted. Evidence: runtime.

The native district policy deducted 24576 Q8 from Heidelberg's Dam on its only adjacent Maize tile, including a change from 482672 to 458096 Q8. The city queued the Dam at that location on 206. Storekeeper stopped on 207 and the endpoint census confirmed the Dam and absence of Maize.

**Scope:** One ordinary Small Continents development game with a working Heidelberg chain before Dam contract 4536. Exact CE pair, native contract and plot logs, physical censuses and continuous Service samples identify the loss.

**Limits:** No matched control or counterfactual ranking of other Dam sites. The finite deduction demonstrably allowed this loss. The evidence does not establish the next best site or the correct replacement policy.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C106](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c106).

## AI-C108

**Melbourne rebuilt its missing Rice Farm and resumed Storekeeper**

Status: accepted. Evidence: runtime.

The integrated Builder preference raised Melbourne's exact Rice Farm candidate from 18012 to 32348 Q8. The ordinary improvement tree reserved the tile on 239 and built a Farm on 241. The native Storekeeper effect resumed on 242 after three inactive turns.

**Scope:** One ordinary Small Continents development game. Turn-240 physical census, CE score receipt, exact improvement tree and restored native Service agree for player 4, city 131073 and supplier plot 1498.

**Limits:** No matched no-bid arm. The logs verify delivery, legal rebuild and restored Service. They do not identify the source of the loss or establish that the preference changed the job choice.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C104](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c104), [AI-C106](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c106).

## AI-C109

**CSC publishes one calibrated Granary bid for a customer shared by two Mills**

Status: accepted. Evidence: source.

A Lua regression fixture reproduced two identical 13312 Q8 nomination entries for a legal Granary replacement adjacent to two working Bakers Mills. CSC now emits one entry. The reviewed CE already deduplicates identical keys before scoring, so the change removes redundant work and packet entries.

**Scope:** Actual CSC publisher, policy and bridge executed under Lua 5.1 with two Quarters and a shared customer. Static cross-check of finish_nominations in reviewed CE commit abf5d58.

**Limits:** Offline packet evidence. Live shared-customer choice and the separate marginal value of a second Mill remain unmeasured.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C102](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c102).

## AI-C110

**The same ordinary development setup delivered the Pasture in a divergent branch**

Status: accepted. Evidence: runtime.

With the same seed and integrated 14336 Q8 supplier preference, the player 2 Quarter at 2311 received its Pasture on 118 and operated Storekeeper on 119–153 in a second start. The original turn-249 run never improved that Cattle.

**Scope:** Two ordinary Small Continents starts with identical staged packages, map fingerprint, leaders and starting units. The exact plot and city identifiers agree. Native production histories diverged and the corresponding city names were Aigai and Alexandria Troas.

**Limits:** Same setup is not a matched intervention. The successful branch proves repeat live follow-through, not that the preference changed native ranking. The turn-154 scope guard skipped the native observer because the supplier already worked.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C088](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c088).

## AI-C111

**The Pasture won three open admissions before a Builder completed it**

Status: accepted. Evidence: runtime.

Eleven of 15 ordinary proposal checks in Alexandria Troas found an existing tree. The first three open checks selected the exact Pasture. Recruitment failed on turn 109 while two Macedonian Builders had charges. Builder 2359298 later reached and improved the tile, and Storekeeper operated on 119.

**Scope:** Fresh normal Small Continents development start, verified turn-105 boundary through 120, integrated 14336 Q8 preference and a read-only native observer.

**Limits:** One successful branch. The trace does not isolate why the charged Builders were unavailable on 109, or explain the divergent original branch. It does not isolate the preference from the stock ranking.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C088](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c088), [AI-C110](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c110), [AI-N104](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n104).

## AI-C112

**Melbourne's unbuilt Wind Mill already received the working Granary's Production and Gold**

Status: accepted. Evidence: static, runtime.

Seven opening forecasts credited +1 Production and +1 Gold to the legal unbuilt Wind Mill through current city yield changes. The hypothetical Food-to-Granary root returned zero. The same-player Food weight and Mill income window put the omitted Food near 18 points, below the observed Castle margin.

**Scope:** Verified Melbourne turn-105 diagnostic through 112, with a working Granary, a completed Quarter and a bare Rice deposit after controlled removal of the Farm. No diagnostic score write.

**Limits:** One city's forecast. The estimate is approximate and no Food-only bid was applied. Supplier readiness, later Service and other cities' weights were not priced.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C099](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c099), [AI-C102](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c102), [AI-N026](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n026).

## AI-C113

**Melbourne reserved a Farm before it could recruit a Builder**

Status: accepted. Evidence: runtime.

The ordinary improvement tree selected a Farm on Melbourne's bare Rice, reserved its exact tile, and failed to recruit a Builder at each check from 106 through 111. One Builder contract was submitted to six cities. Melbourne passed receive validation at 76800 Q8 and kept producing Kōtoku-in without a queue comparison. The Rice was still bare on 112.

**Scope:** Melbourne opening diagnostics -02 and -03, prepared turn-105 saves with a removed Rice Farm, working Granary and unbuilt Wind Mill. No diagnostic score writes or CSC ready-chain preference for Melbourne.

**Limits:** Short window with native offer tracing scoped to Melbourne. It does not isolate the failed recruitment or show whether other cities revalidated and ranked the accepted offer when their queues reopened.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C111](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c111), [AI-C112](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c112), [AI-N104](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n104).

## AI-C114

**Melbourne's measured chain benefits left Castle ahead in the missing-Farm replay**

Status: accepted. Evidence: source, static, runtime.

Using the city's observed Food surplus, same-player Engineer weights and Mill income window, Storekeeper's Growth and Engineer point add about 21 utility points. The full set of missing CSC effects is about 85 points under immediate Farm and Service readiness, below the observed Castle margin of 121–281 points.

**Scope:** Read-only Melbourne turn-105 opening diagnostic -03 through 112. Uses loaded CSC effect amounts, city Food surplus 9, same-player Engineer normalization of 230 Q8 per point, and the observed 12-to-50-turn Mill window.

**Limits:** Sensitivity calculation for this fixture with no delays or costs, the Farm worked, and the observed pre-Farm surplus. The inactive Storekeeper roots did not return a native score. The result does not set a universal Mill preference or price a different city.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C112](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c112), [AI-C113](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c113), [AI-N105](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n105).

## AI-C115

**Melbourne's Rice Builder offer lost nine valid queue comparisons**

Status: accepted. Evidence: runtime.

All six Australian cities accepted the Rice Farm's Builder offer at 76800 Q8. It stayed at that value after nine successful revalidations and refreshes. Each city executed a higher offer. Adelaide chose a different Builder contract at 94976 Q8, the closest margin.

**Scope:** Exact Melbourne opening fixture replayed from 105 through 116 under the shared controller. Read-only native queue observer scoped to the six Australian cities.

**Limits:** One diagnostic with the Rice Farm removed. The competing Builder was queued for Sydney's Farm but had not completed by the endpoint. The reason the nearby Builder was unavailable remains unresolved.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C113](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c113), [AI-C114](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c114), [AI-N004](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n004), [AI-N104](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n104).

## AI-C116

**Sydney and Canberra used the Builder before Melbourne could recruit it**

Status: accepted. Evidence: runtime, static.

Builder 2752514 repaired Sydney's Farm, then Canberra reassigned it and built an Outback Station. It was already processed at each Rice check from 106 through 114 and marked for removal on 115. No Builder entered Melbourne's candidate pool on those ten calls.

**Scope:** Melbourne read-only diagnostic -02 from 105 to 116. Exact Rice target at 18,20, joined controller changes to Sydney Farm at 19,22 and Canberra Outback Station at 12,13. Opening census found one Builder with one charge.

**Limits:** One shared-worker conflict. Establishes availability and execution in this fixture. It does not show how to reorder work across cities or establish the marginal value of another Builder.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C113](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c113), [AI-C115](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c115), [AI-N104](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n104).

## AI-C117

**The ordinary development repeat reached four chains and exposed producer damage**

Status: accepted. Evidence: runtime.

The closed turn-200 run recorded 69 active Storekeeper turns in Alexandria Troas, 50 in Melbourne, 38 in Charleston and 19 in Townsville. Alexandria stopped after 187. Its Quarter and Water Mill were pillaged at 200, with its Pasture and Granary intact.

**Scope:** Normal Small Continents stock-AI development start using the staged integrated CSC and CE packages. All turns 2–199 sampled and six milestone censuses complete. Exact turn-200 save archived.

**Limits:** Development repeat of the same seeds with divergent later decisions. Qualification still requires three chains each reaching 100 active turns. This run did not show Alexandria's repair or reproduce Heidelberg's Dam conflict.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C107](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c107), [AI-C110](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c110), [AI-C116](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c116).

## AI-C118

**Alexandria's Water Mill scored well but failed the repair requirements**

Status: accepted. Evidence: runtime.

All ten observed building comparisons failed the Water Mill's requirements. Two advisory comparisons still ranked it first at 263688 Q8, but no repair offer reached city validation or production. The Quarter and Mill remained pillaged at 214 with the Pasture and Granary working.

**Scope:** Read-only turn-200 to 214 replay of the naturally damaged Alexandria Troas chain, with stock AI and the same integrated CSC and CE packages.

**Limits:** Shows the building requirement failure and absence of an observed Mill offer. Does not establish whether the Quarter can legally repair or whether stock AI values its repair against other districts.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C117](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c117), [AI-N107](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n107), [AI-C069](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c069).

## AI-C119

**Alexandria could legally repair its Quarter, while Aerodrome won both open district checks**

Status: accepted. Evidence: runtime.

The existing Quarter passed the native build-operation check at turn 200. Twelve of 14 planning checks had an active tree. At the two open checks, the owned eligible Quarter row scored 1445266 and 1528530 Q8. The winning Aerodrome scored 1847362 and 2830878 Q8. The turn-201 repeat confirmed the Quarter used the default threshold despite cached reservation 6881299. At 214 the legal repair had eight Production remaining. The same tree occupied all 15 subsequent checks, and both repairs remained outstanding at 229.

**Scope:** Exact turn-200 to 214 Alexandria Troas read-only district-selector replay with a working Pasture and Granary, a continuation from 214 to 229, and an exact threshold diagnostic through 203.

**Limits:** The effective turn-209 threshold remains unobserved. The repair score was below both winners independently of that threshold. Eventual stock recovery and the amount of any missing CSC benefit remain open.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C118](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c118), [AI-N107](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n107), [AI-N011](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n011).

## AI-C120

**A separate Quarter repair request coexisted with the stock Aerodrome request**

Status: accepted. Evidence: runtime.

On turn 201 a separate native district tree decoded the pillaged Quarter, reserved its plot and submitted request 4421. Alexandria also submitted its original Aerodrome request 4422. The Quarter request was inflated at 2420525 whole value units versus the 5645 whole units from its selector score.

**Scope:** Pinned Alexandria turn-200 treatment, with the stock Aerodrome selection, threshold and cached Quarter score reproduced before one extra tree was created.

**Limits:** The request value invalidates an ordinary-price comparison. The shared controller lost its tuner context on turn 202. Queue execution, native expiry and Service recovery were not established.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C119](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c119).

## AI-C121

**An extra Alexandria repair offer entered at the ordinary plot value**

Status: accepted. Evidence: runtime.

The native plot getter returned 1445266 Q8. Zero trigger base and bonus left the decoder at 1445120 Q8, equivalent to 5645 whole units. The city received Quarter repair request 4421 at that value and retained its ordinary Aerodrome request at 7216 whole units. The native queue accepted the refreshed repair on 209. The controller released the repair tree on 210, and the turn-214 census confirmed the Quarter was restored while the Mill remained pillaged.

**Scope:** Exact turn-200 Alexandria replay, with a separate one-use tree for the existing pillaged Quarter at turn 201 and the ordinary plan intact.

**Limits:** One matched diagnostic. The Quarter repair succeeded while the Water Mill remained pillaged. This does not establish reusable admission, Mill repair or active Storekeeper.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C120](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c120), [AI-C119](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c119).

## AI-C122

**The stock AI repaired Alexandria's Mill after the Quarter and restored Storekeeper**

Status: accepted. Evidence: runtime.

After the Quarter repair, the pillaged Water Mill passed the production and ordinary building requirements. Stock request 4993 was submitted on 217 and accepted at 566288 Q8 on 219. The Mill repair completed on 220. The active Water attachment and growth effect identified Alexandria's original Quarter and customer on all eight sampled turns from 221 through 228.

**Scope:** Read-only turn-214 continuation of the matched Alexandria Quarter repair treatment with the original working Pasture and Granary. No additional Mill preference was applied.

**Limits:** One naturally damaged chain and a scoped Quarter admission diagnostic. Reusable CE delivery, restart-safe deduplication and ordinary-start qualification remain open.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C121](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c121), [AI-N107](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n107).

## AI-C123

**Packaged CE and CSC reproduced the ordinary-value Quarter repair**

Status: accepted. Evidence: runtime.

The integrated CSC publisher sent one repair identity. The separate CE dependency admitted the Quarter at native plot value 1445266 Q8. GameCore submitted request 4421 at 5645 whole units alongside its Aerodrome. Repeated publication reported one duplicate and no second admission. The Quarter was restored on turn 210 and CSC withdrew the candidate. With the same packages, stock AI repaired the Mill and Storekeeper operated on 221–228. The control with repair nominations disabled still needed both repairs at 214.

**Scope:** Exact inactive Alexandria turn-200 save through 214 and a same-package continuation to 229, with the independently staged CE DLL and main CSC Lua and no external policy. The matched turn-214 control changed only the CSC repair nomination switch and used the same CE DLL.

**Limits:** Verifies one packaged development replay and duplicate handling within a single context. AI-C124 covers an active-repair reload. Ordinary-start qualification remains open.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C124](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c124), [AI-C121](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c121), [AI-C122](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c122).

## AI-C124

**The original Quarter repair request survived a packaged save and reload**

Status: accepted. Evidence: runtime.

GameCore submitted Alexandria's Quarter repair as request 4421 on 201 and retained it across a save and reload at turn 206. The reloaded game used request 4421 for repair on 209. CE detected one duplicate and made no new admission. The endpoint census confirmed the Quarter was healthy, with the Water Mill still pillaged and the original supplier and customer working.

**Scope:** Packaged CE and CSC on the same Alexandria turn-200 source, stopped inactive at 206 and reloaded through 214 using the shared controller, without an external observer or policy.

**Limits:** One outstanding native repair carried through a clean reload. Does not establish ordinary-start recovery rates, the eventual Mill repair in this arm or mature-empire overhead.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C123](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c123).

## AI-C125

**Ancyra's early Mill and Granary both lost ordinary comparisons to Walls**

Status: accepted. Evidence: runtime.

The Wind Mill and Granary were legal in separate exact-source observations. Walls led the Mill by 107675 and 236742 Q8 and the Granary by 139132 and 298150 Q8. The two replays had identical Ancyra build and queue logs, including Walls and Line Infantry after Art Museum. Both Bakers buildings were absent at 135 and the original Rice Farm still worked.

**Scope:** Paired read-only turn-120 to turn-135 Ancyra continuations with the same source save and original packages, a completed inland Quarter, Feudalism, a working supplier and both producer and customer buildings missing.

**Limits:** One city and window. The margins measure specific native competitors. A useful chain valuation still needs the timing and benefits of each candidate and its complement.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C094](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c094).

## AI-C126

**The integrated repair build repeated the four ordinary development chains**

Status: accepted. Evidence: runtime.

All 247 interior turns were observed. Melbourne reached 132 active Storekeeper turns, Launceston 60, Magdeburg 35 and Heidelberg 26, with the exact ranges from the previous normal-start development run. Heidelberg lost its only Maize to the same Dam after recovering from an earlier Farm interruption. Alexandria still needed a Pasture and Mill repair, so the working-supplier repair gate produced no candidate.

**Scope:** Normal Small Continents development repeat through 249 with the integrated CSC publisher and the separate CE repair package, stock AI and eight complete censuses.

**Limits:** One recurring development setup. Only one chain reached 100 active turns. The repeat observed supplier recovery and permanent loss, and did not exercise the new Quarter admission in ordinary play.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C106](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c106), [AI-C107](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c107), [AI-C123](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c123).

## AI-C127

**Heidelberg chose the Maize site despite a legal Dam alternative on the same river**

Status: accepted. Evidence: runtime.

Native UI checks admitted plots 1169 and 1317, with equal flood coverage. Plot 1169 was a Farm with no resource. In the open turn-202 comparison the Maize plot 1317 won at 461089 Q8, against an alternative cached score of 418427 Q8. Dam request 4536 entered production on 206 and the original Storekeeper ceased on 207.

**Scope:** Read-only exact-source Heidelberg turn-200 to turn-208 replay, after a fresh development repeat verified the pre-Dam chain. The native site survey and selector used the integrated CSC and CE repair packages.

**Limits:** One city, with equal flood prevention at completion and distinct underlying land values. AI-C128 records the alternative's threshold and the matched exclusion.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C107](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c107), [AI-C126](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c126), [AI-C128](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c128), [AI-N110](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n110).

## AI-C128

**Excluding Heidelberg's Maize plot let the AI choose Harbor and retain Storekeeper**

Status: accepted. Evidence: runtime.

A one-comparison diagnostic made the sole Maize plot ineligible without writing its scores or reservation. Harbor at 457534 Q8 beat the other admitted pairs, including the same-river Dam at 418427 Q8. Harbor request 4536 entered production on 206. The original Maize Farm remained at 208 and Storekeeper operated on all seven measured turns.

**Scope:** Exact paired Heidelberg turn-200 to turn-208 development replay. The treatment replaced only the Maize row's effective reservation threshold in one stock GetBestDistrict invocation.

**Limits:** One controlled comparison and short Service window. Harbor completion, later decisions, all other district consumers and reusable CE delivery remain separate checks.

- [Evidence: csc-ai-bakers-natural-research-20261106.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)

Related: [AI-C127](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c127), [AI-N110](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n110).

## AI-C129

**In-mod tuning produced Bakers Services on three maps while Tailors rarely had working Base supply**

Status: accepted. Evidence: runtime.

The three turn-200 games had 6, 3 and 4 Bakers chains with at least one confirmed active Storekeeper turn. The total was 546 chain-turns. Tailors had 47 completed Quarters and six with working Base supply at the endpoint. No Tailors Stage 2 Service property was observed.

**Scope:** Small Ancient Prince Online games on Continents, Pangaea and Fractal with stock AI, the integrated CSC publisher and the local CE supplier exclusion package. The shared controller collected 198 interior Storekeeper samples per game without enabling test policy.

**Limits:** Only one Bakers chain reached 100 cumulative active turns. AI-C130 adds the later matched baseline. Tailors Service properties and Bakers native effects are separate measures. The CE branch and any other placement paths require separate qualification.

- [Evidence: csc-ai-integrated-stage-two-20261108.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-integrated-stage-two-20261108.md)

Related: [AI-C126](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c126), [AI-C128](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c128), [AI-C130](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c130).

## AI-C130

**Matched v2 games formed more working Bakers chains while stock AI had higher aggregate endpoint income**

Status: accepted. Evidence: runtime.

Three normal-start pairs yielded 2 Bakers chains and 94 confirmed chain-turns without tuning versus 13 and 546 in v2. The endpoint census found 56 versus 55 finished Bakers Quarters, 9 versus 17 with developed Base, and 2 versus 12 active source Service properties. Tailors recorded no active Stage 2 property in either arm. The baseline had greater aggregate Production, net Gold income, population and Food surplus at turn 200, and lower Gold reserves.

**Scope:** Continents, Pangaea and Fractal with paired seeds, identical frozen CSC gameplay and CE, and matching starting map signatures, leader rosters, plots and units. The baseline removed the CSC publisher and connector actions. Native Storekeeper audit on turns 2–199 and read-only exact-turn-200 save census for 15 original AI majors per arm.

**Limits:** Three paired starts measure the combined tuning package. The comparison cannot assign an effect to an individual connector or explain the economic differences. Economy values are endpoint rates and stocks. Later-stage Services and Tailors lack an independent per-turn payout audit.

- [Evidence: csc-ai-integrated-stage-two-20261108.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-integrated-stage-two-20261108.md)

Related: [AI-C129](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c129), [AI-C131](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c131).

## AI-C131

**One third of completed v2 Bakers sites have a sampled positive placement edit**

Status: accepted. Evidence: runtime.

20 of 55 completed Bakers and one of 47 completed Tailors matched a positive CE score edit by player, city, district type and exact tile. All 20 matched Bakers had an owned Base deposit and Stage 2 host at turn 200, and nine had an active Storekeeper property. Of the 35 completed Bakers without a matching positive edit, eight had Base and three had an active Storekeeper property.

**Scope:** Join of the three matched v2 games' CE district-score samples with their surviving completed Quarters at turn 200.

**Limits:** Score samples cap at 64 edits per publication window. An observed edit does not prove a changed winner, and the lack of a sample does not establish an untouched choice. Endpoint materials may differ from those at placement.

- [Evidence: csc-ai-integrated-stage-two-20261108.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-integrated-stage-two-20261108.md)

Related: [AI-C130](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c130).

## AI-C132

**Shared Stage 2 guidance improved Storekeeper activity with fewer Quarters on Fractal**

Status: accepted. Evidence: runtime.

Relative to v2, the shared policy completed 13 versus 20 Bakers Quarters, with five working Base suppliers in both arms. Confirmed Storekeeper chain-turns increased from 132 to 201 across four chains. Tailors completed 15 versus 19 Quarters, with three working Base suppliers and no active Dockmaster source property in either run.

**Scope:** One matched normal-start Small Fractal on Online speed through turn 200, with stock AI, the main CSC publisher and the existing CE review binary. The map, roster, starts, units and logged map assistance matched v2.

**Limits:** The treatment changed weak-site scoring, customer placement bids and shared Stage 2 planning together. A published Harbor offer does not prove native selection or construction. Only Bakers had an independent per-turn Service effect audit.

- [Evidence: csc-ai-shared-stage-two-fractal-20261108.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-shared-stage-two-fractal-20261108.md)

Related: [AI-C130](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c130), [AI-C131](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c131).

## AI-C133

**Exact native receipts distinguish Harbor score writes from Lighthouse forecasts**

Status: accepted. Evidence: runtime, source.

The matched Fractal replay observed native score writes for all 28 exact Harbor offers and three stock selector wins across two distinct offered plots. All four auditable Lighthouse offers reached native forecasting, and none reached the ordinary building comparison. The CE selector now also accepts supplier exclusions in cities without published score edits.

**Scope:** Normal-start matched v2.1 Fractal through turn 200 with the receipt CE review build and CSC publisher. The exclusion-only wiring fix was verified with a focused native synthetic fixture.

**Limits:** A selector return does not prove construction or causation. No native repair offer or harvest rejection occurred in the replay. The Lighthouse result is specific to four windows, and it does not identify why the comparison did not run.

- [Evidence: csc-ai-shared-stage-two-fractal-20261108.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-shared-stage-two-fractal-20261108.md)

Related: [AI-C132](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c132).

## AI-C134

**The existing Lighthouse refresh reaches the ordinary native comparison**

Status: accepted. Evidence: runtime.

Continuing Kőszeg from the archived turn-200 receipt save with the same packages and CE receipts alone showed +13312 Q8 Lighthouse writes in ordinary comparisons on turns 200, 207 and 214. CSC's existing once-per-turn refresh covered all three comparisons.

**Scope:** One city in the matched v2.1 Fractal replay, stock AI and the original CSC and CE receipt packages. Lighthouse building index 8 in player 2 city 524295, Harbor plot 1437. The clean run used no additional selector instrumentation.

**Limits:** This shows delivery at an observed comparison and does not isolate a causal effect on the eventual city purchase. The original four windows had forecast exposure and zero ordinary writes. The separate Frida arm established call timing but interfered with the CE caller check.

- [Evidence: csc-ai-shared-stage-two-fractal-20261108.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-shared-stage-two-fractal-20261108.md)

Related: [AI-C133](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c133), [AI-N111](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n111).

## AI-C135

**A long-term Tailors offer can be published with supplier and Harbor both pending**

Status: accepted. Evidence: runtime, source.

In a normal-start Fractal test of the revised CSC placement planner, a Tailors city with exactly one viable owned site published an offer even though the supplier improvement was locked and its Harbor was still pending. The revised planner published no Tailors offers in its +4 projected adjacency band. Both arms completed the same 13 Bakers and 15 Tailors on the same plots, with identical production queue and Storekeeper activity.

**Scope:** CSC bc878976 against the archived shared Stage 2 policy with matching Fractal seeds and CE DLL, stock AI on Online speed through turn 200.

**Limits:** The pending example establishes Lua publication. The bounded native samples do not identify a write or a winning placement for that exact offer. One seed did not exercise a strong Tailors offer and cannot qualify the placement policy.

- [Evidence: csc-ai-shared-stage-two-fractal-20261108.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-shared-stage-two-fractal-20261108.md)

Related: [AI-C132](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c132), [AI-C133](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c133).

## AI-C136

**All-stage adjacency changes which saved-world Quarter sites receive strong offers**

Status: accepted. Evidence: runtime, source.

On the same 839 owned legal pairs from three turn-200 positions, the expanded customer and goods-provider forecast increased strong Bakers offers from 11 to 21 and strong Tailors offers from zero to two. Aachen Tailors plot 1094 moved from a missing-host deduction to a +4 forecast and +12288 Q8 offer.

**Scope:** Read-only zero-turn shared-controller surveys on Continents, Pangaea and Fractal. The packages differ only in the pinned scanner Lua file. The expansion reads enabled sales and goods-provider tags and projects one feasible future neighbor.

**Limits:** The evidence establishes planner output on the loaded states. No game decision or placement was observed in either survey. The single future neighbor follows the heuristic's readiness and traversal ordering and need not maximize possible adjacency.

- [Evidence: csc-ai-shared-stage-two-fractal-20261108.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-shared-stage-two-fractal-20261108.md)

Related: [AI-C135](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c135).

## AI-C137

**The wider neighbor forecast raised Aachen's finished Tailors score**

Status: accepted. Evidence: runtime, source.

Matched Aachen replays found that Tailors plot 1094 was 45056 Q8 higher at the ordinary joint selector on all four observed comparisons. This equals the change from a 32768 Q8 deduction to a 12288 Q8 boost. Both arms returned Encampment in all four comparisons.

**Scope:** One matched turn-200 Continents save replayed through 208. Aachen player 3, city 65536, Tailors district 37. Same CE DLL and read-only observer, with only the CSC scanner changed.

**Limits:** The effective reservation threshold was not resolved, the Encampment led by at least 803821 Q8, and no Tailors construction contract was observed in either arm. This demonstrates score delivery in this case, without a changed native choice or placement.

- [Evidence: csc-ai-shared-stage-two-fractal-20261108.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-shared-stage-two-fractal-20261108.md)

Related: [AI-C136](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c136), [AI-N110](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n110).

## AI-C138

**One weak-site deduction changed Nicopolis's Quarter choice and request**

Status: accepted. Evidence: runtime, source.

Removing only the Bakers deduction on owned plot 472 raised its finished score by 65536 Q8 and changed the turn-203 native winner from frontier plot 398 to plot 472. The district tree switched from a plot purchase request to an accepted Bakers construction request.

**Scope:** Player 1, Nicopolis city 524295, Bakers district 36, matched Continents turn-200 checkpoint through 208. The archived packages differ in one scanner condition, retaining all positive offers and other deductions.

**Limits:** Neither plot contained a district at the ablation endpoint. Neither had viable owned Base supply there. The original frontier winner was outside the owned-site scanner. The evidence proves an individual site and request effect, without establishing better placement quality, Gold spending or reliable weak-site avoidance.

- [Evidence: csc-ai-shared-stage-two-fractal-20261108.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-shared-stage-two-fractal-20261108.md)

Related: [AI-C137](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c137), [AI-N069](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n069), [AI-N110](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n110).

## AI-C139

**The existing CE hook accepts Quarter score entries for unowned frontier plots**

Status: accepted. Evidence: runtime, source.

A scoped entry lowered Nicopolis frontier plot 398 by 65536 Q8 before acquisition. The integrated CSC frontier scan reproduced that score and the native switch to plot 401 with an accepted purchase request, using the same CE DLL.

**Scope:** Matched turn-200 Continents replays through 208. Player 1 city 524295, Bakers district 36. The integrated arm changed only the production scanner and publisher and contained no fixed-plot injection.

**Limits:** Frontier enumeration is a conservative map candidate set that CE filters. Plot 401's full chain quality and eventual foundation were not established. The frontier policy leaves uncertain supply neutral and does not yet price missing customer footprints. The owned-site scan has separate purchase and visibility gaps.

- [Evidence: csc-ai-shared-stage-two-fractal-20261108.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-shared-stage-two-fractal-20261108.md)

Related: [AI-C138](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c138), [AI-N069](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n069), [AI-N110](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n110).

## AI-C140

**Nicopolis retained a frontier purchase request without acquiring its Quarter site**

Status: accepted. Evidence: runtime, source.

The integrated replay retained accepted plot-401 purchase request 4333 on turns 203–213. At turn 216 that site remained unowned and empty; the turn-215 joint selector had chosen Harbor elsewhere. The scoped paid-purchase observer recorded no events or fault.

**Scope:** Same turn-200 Continents checkpoint and CE DLL as AI-C139, integrated production scanner, through turn 216. Player 1, Nicopolis city 524295. Source and endpoint neighbor readbacks distinguish visible Base absence from unrevealed land.

**Limits:** No positive purchase event validated the four command callbacks in this interval. This command-only observer did not identify an upstream gate; AI-C141 subsequently diagnoses the captured earmarked-funds obstacle. Plot 398's acquisition mechanism remains unresolved. Plot 401 has no known Base but still has unrevealed neighboring land; it is not a demonstrated good chain site. No Quarter foundation or Service benefit was established.

- [Evidence: csc-ai-shared-stage-two-fractal-20261108.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-shared-stage-two-fractal-20261108.md)

Related: [AI-C139](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c139), [AI-N069](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n069).

## AI-C141

**Nicopolis's frontier purchase attempts reached an insufficient plot savings fund**

Status: accepted. Evidence: runtime, static.

Eleven targeted Economic attempts on turns 204–214 obtained a positive Nicopolis quote for plot 401 and reached the savings gate. In every captured check the earmarked plot fund was below one quarter of the current quote. Funds accumulated naturally, but the quote changed and the site remained unowned at 216.

**Scope:** Same turn-200 Continents checkpoint, CE DLL and integrated CSC policy as AI-C140. Native quote return RVA 459169 and selected-city savings point 45918f. The 121 purchase receipts and two selector receipts exactly match their streamed journals. Selector and behavior-tree outputs are byte-identical to AI-C140's replay.

**Limits:** Combined funds were also insufficient in the captured inputs, but that second native comparison follows the first failing gate. Actual treasury and income were not captured. No paid-command positive control, acquisition, Quarter foundation or improved chain was established. Economic's turn-214 attempt prevents treating that turn's Not Buying anything tree text as cancellation evidence.

- [Evidence: csc-ai-shared-stage-two-fractal-20261108.md](https://github.com/hennogous/civsupplychains/blob/main/project/docs/research/mods/csc-ai-shared-stage-two-fractal-20261108.md)

Related: [AI-C140](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c140), [AI-N069](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n069), [AI-N113](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n113).

## AI-C142

**Three saved-world surveys found frontier leads with known supply and positive quotes**

Status: accepted. Evidence: runtime, source.

A zero-turn shared-controller survey found 34 city/profile/plot pairs with known
viable owned Base supply and positive UI quotes across the existing Continents,
Pangaea and Fractal turn-200 worlds. Two pairs had a working Base, 26 had future
customer geometry, and none had an existing mapped owned host. No supplier-only
purchase lead met the separate revealed/unowned/adjacent-Base enumeration.

**Scope:** Exact archived saves, same verified CE carrier and current integrated
scanner/publisher. Per-world city/name/owned-plot checks, independent Gameplay
and UI readbacks, and verified normal restoration. Counts include multiple city
or profile offers on the same physical plot.

**Limits:** Discovery is not native choice, acquisition, capacity, reservation,
construction or benefit evidence. Future footprints are alternatives. Gameplay
quotes were unavailable to the diagnostic; UI provided the prices. All strict
UI queries returned false at the inactive observer boundary, with the effect
of caller/turn/overload semantics unresolved. That does not establish the native
Economic consumer's eligibility. Producer unlocks do not establish local build
requirements. Szeged plot 1365 remains a lead, not a qualified +4 site.

- [Evidence and artifact hashes](../research/mods/csc-ai-frontier-purchase-discovery-20261111.md)
- Related: [AI-C141](#ai-c141), [native purchase gates](https://github.com/hennogous/civ6-ai/blob/main/references/engine/district-choice.md).

## AI-C143

**Future-host geometry needs actor eligibility; two purchase leads remain below +4**

Status: accepted. Evidence: runtime, source, offline tests.

The shared production adjacency model gave Szeged Tailors plot 1365 a maximum
of +3 and Takamatsu Bakers plot 756 +2, each with at most one future neighbor.
Raw CanHaveDistrict geometry accepted foreign unique districts. A matched
zero-turn filter inspection removed 86 alternatives across Fractal and Pangaea;
valid alternatives remained for all 25 pairs that previously had futures and
none of the 30 frontier pairs' maximum scores changed.

**Scope:** Same archived turn-200 source saves and verified CE/CSC carrier as
AI-C142, with exact staged scanner identities in the report. Civilizational
traits, unique replacements and city presence constrain prospective geometry
separately from research and growth. Current native targets still control
immediate customer offers. UI capacity and production were captured separately.

**Limits:** The live result uses the preliminary filter version; Astra's later
ordering, direct-family and missing-metadata refinements have focused offline
coverage, not a final-source runtime claim. Neither diagnostic submitted a new
purchase treatment or established a changed native choice. Problem 1.2 and
1.5 remain open. AI-C142's original future geometry counts must not be read as
verified actor eligibility or assured adjacency.

- [Evidence, corrections and hashes](../research/mods/csc-ai-frontier-purchase-discovery-20261111.md#exact-model-inspection-and-future-type-correction)
- Related: [AI-C142](#ai-c142), [native savings](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n114).

## AI-C144

**Two matched Nicopolis purchase attempts lacked actual Treasury as well as plot funds**

Status: accepted. Evidence: runtime, static, diagnostic tests.

The exact-source 200–206 replay captured actual and accounted bank balances
of 60.00390625 Gold on turn 204 and 44.28515625 on 205 against the unchanged
145-Gold plot quote. Plot/slush funds were zero; the remaining savings were
in the Great People account. Live weights were 3/4/1/1. At both checks the
bank itself was insufficient, so earmarking was not the only purchase gate.

**Scope:** Same save and CE carrier as AI-C141, current main CSC source,
read-only callback at the audited targeted savings boundary. All 22 purchase
and one selector receipts equal their streams and match the earlier replay
over the common interval when the added accounting fields are removed.
Normal controller cleanup and zero native faults were verified.

**Limits:** No paid purchase or Quarter construction. Zero unaccounted balance
at the attempt is not zero income or a measured allocation history. A positive
Great People account is not proof that buying a Great Person was eligible.
The native account cap remains static evidence. This does not close 1.5 or
justify general subsidies or higher Quarter bids.

- [Evidence, schema and hashes](../research/mods/civ6-economic-plot-savings-20261111.md#runtime-attempt-balances-the-same-nicopolis-start-through-206)
- Related: [AI-C141](#ai-c141), [AI-C143](#ai-c143), [AI-N114](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n114).

## AI-C145

**Szeged's frontier fixture has tied buyers and is not yet a purchase-to-foundation test**

Status: accepted. Evidence: runtime preflight, static.

The exact turn-200 Fractal preflight returned 85-Gold quotes for plot 1365
from both Debrecen and Szeged; the other four Hungarian cities returned -1.
The fixture stopped before autoplay. Static inspection shows why buyer
identity matters: the purchase node accepts same-player ownership, but the
next reservation checks the original city's purchase-city ownership.

**Scope:** Same source save as AI-C143, staged main CSC AI/quote bridge and
verified CE carrier. Six UI reads, archived failure/journal, zero advancement
and verified shared-controller closure. Native purchase and reserve functions
were checked on reference 324c51e9 with byte-matched hotfix text.

**Limits:** No native quote tie was resolved, no tile was bought, and no live
wrong-city reservation failed. UI iteration order does not prove native
iteration order. The current quote guard screens ambiguous buyers but cannot
bind a retained contract's later execution. Overlapping-city acquisition and
durable buyer binding remain open 1.5 dependencies.

- [Evidence and native ownership checks](../research/mods/csc-ai-frontier-purchase-discovery-20261111.md#szeged-preflight-stopped-on-tied-city-quotes)
- Related: [AI-C143](#ai-c143), [AI-C144](#ai-c144).

## AI-C146

**Fresh purchase-contract lineage identifies Nicopolis at the later savings attempts**

Status: accepted. Evidence: runtime, static, diagnostic tests.

The 200–206 replay linked Nicopolis city 524295 to tree 60686355 and control
60817429, then initialized purchase contract 4333 targeting plot 401. The
behavior log separately recorded acceptance. Both later savings attempts
matched the exact observed target pointer and revalidated the contract with
origin city 524295. All 24 purchase receipts equal the streamed journal.

**Scope:** Source-identified Continents checkpoint and same CE binary as
AI-C144, current main CSC scanner/publisher/quote bridge. Read-only native
boundaries at 3e10fd, 55dc9f and existing 45918f. Normal cleanup, no native
faults; the older purchase/selector observations matched over the interval.

**Limits:** Fresh creation only. Known contract identity does not necessarily
prove originCity for an unobserved tree. No buyer override, payment or foundation
at target 401, reload binding or Workshop delivery was demonstrated. Plot 401
remained unowned; nearby 398 became Nicopolis-owned by an unresolved route.

- [Evidence and hashes](../research/mods/csc-ai-frontier-purchase-discovery-20261111.md#verified-fresh-contract-lineage)
- Related: [AI-C144](#ai-c144), [AI-C145](#ai-c145).

## AI-C147

**The main-mod positive frontier offers reached native score writes and cache reads**

Status: accepted. Evidence: runtime receipts, source.

Nine per-publication CE receipts across three player-3 pairs reported staging;
eight recorded a score attempt/write and eligible cache read. The summed
citySelections counter was two, with no site win; this need not mean two
distinct selector invocations. One receipt read an ineligible cached pair
without attempting a score write. No frontier readback omissions or placement
exceptions were logged.

**Scope:** The same six-turn current-source replay as AI-C146. Exact pairs
were city 393221 Bakers plot 1011, and city 458758 Bakers/Tailors plot 862.
The new offers used the existing +24 utility band and positive city quotes
qualified by the current competing-buyer screen.

**Limits:** Counters describe packet windows, not distinct acquired sites.
No completed positive-offer ablation, changed winner, acquisition, construction,
retained ownership guarantee or realised chain benefit was established.

- [Native receipt evidence](../research/mods/csc-ai-frontier-purchase-discovery-20261111.md#positive-frontier-offers-reached-native-consumers)
- Related: [AI-C145](#ai-c145), [AI-C146](#ai-c146).

## AI-C148

**Szeged's two selector listeners agree, but the replay did not establish active CSC policy**

Status: accepted. Evidence: runtime journals, archived setup, source review.

The 200–208 observer replay captured the same turn-205 Neighborhood selection
from both listeners at the shared native return point: district 10, plot 1360,
followed by tree 50135054. Both streams exactly match their final records,
both traces are fault-free, and shared-controller cleanup verified.

**Scope:** The exact Fractal checkpoint from AI-C145, staged current scanner,
publisher and diagnostic quote bypass; observe mode made no native buyer writes.
The target Tailors pair at 1365 had 173,875 Q8 against the winning 277,389 Q8.
No target purchase contract was observed; the site remained unowned and empty.

**Limits:** No successful publisher logs or initialized Cotton Base tag were
recorded. This cannot be counted as a delivered frontier offer losing. The
untuned source's turn-1 identity check required absent original-seat properties;
the production policy intentionally refuses to infer those identities at a
late load. Direct gate qualification precedes further buyer tests. No native
buyer restriction or worthwhile acquisition has been demonstrated.

- [Evidence and next qualification](../research/mods/csc-ai-frontier-purchase-discovery-20261111.md#szeged-observer-coexistence-passed-active-treatment-was-not-established)
- Related: [AI-C145](#ai-c145), [AI-C147](#ai-c147).

## AI-C149

**Szeged's active frontier preference reached eight native writes without winning**

Status: accepted. Evidence: runtime receipts, exact journals, source preflight.

The provenance-migrated Fractal replay confirmed enabled policy and target
staging before play. Eight completed packet windows each recorded a write and
eligible cache read for Tailors 1365. On 205 its cache held 180,019 Q8, exactly
6,144 above the inactive run, matching the +24 utility offer. Neighborhood
still won at 277,389 Q8. The target remained unowned and empty through 208.

**Scope:** Explicit diagnostic seeding of missing seat metadata from pinned
turn-1 records and a staged tied-quote bypass. Production safety unchanged;
native buyer observer read-only. Two purchase and ten selector receipts exactly
match their streams, no faults, normal cleanup. Astra independently verified.

**Limits:** Delivery and comparison only. No target purchase contract, required
buyer execution, payment or foundation. Seeding activated other policy too,
so the inactive/active comparison is not an isolated offer ablation. The final
208 offer has no completed subsequent receipt window. This does not close 1.5.

- [Active offer evidence and hashes](../research/mods/csc-ai-frontier-purchase-discovery-20261111.md#active-szeged-offer-verified-without-forcing-a-purchase)
- Related: [AI-C147](#ai-c147), [AI-C148](#ai-c148).

## AI-C150

**Boston's ordinary material-aware offer reached native comparison without changing the choice**

Status: accepted negative result. Evidence: matched one-pair ablation, native
score/receipt, city-choice logs and physical snapshots; independently audited by Astra.

The main CSC policy supplied +6,144 Q8 to Bakers 721 in Boston on turn 22,
raising its native score from 28,795 to 34,939. One completed packet window
recorded a write, eligible cache read and city selection, with zero site wins.
Both arms selected Campus 944 and accepted purchase request 225. All 13
physical/queue snapshots through 33 matched. Both sessions closed normally.

**Scope:** Same checkpoint and frozen gameplay carrier; current four main AI
modules and quote bridge; missing saved player-3 role migrated from pinned
original-AI provenance. Control removes only the retained target entry after
capacity trimming; all other initial entries and policy-array counts match.
No external native score writer. Current site has viable Cattle Base, no
Specialty and projected adjacency 3, justifying the ordinary +24 band.

**Limits:** Verifies integrated delivery, not a changed native choice, construction
or Problem 1.1 closure. Later retained Campus planning is not evidence of a fresh
Quarter comparison each turn. Adding Sugar to the sole projected customer
footprint 720 would trade a customer point for a material point, not establish +4.

- [Matched evidence and next controlled case](../research/mods/csc-ai-boston-material-preference-20261111.md)

## AI-C151

**An ordinary main-policy material-aware preference changed Government to Bakers**

Status: accepted; Astra validated **Problem 1.1 levels 1–3** at the owned,
Base+Specialty-qualified Quarter choice/request scope.

Both matched arms reopen one verified, explicitly prepared turn-22 derivative
(SHA-256 `bdcd0d5e9f77e494ef2e7467fa8ad3c29c0167260561bfca07401ebd241aedd1`).
The unchanged main model reports adjacency 4, viable Cattle Base and Sugar
Specialty, an existing City Center and retained future-customer footprint.
Only the target's ordinary +12,288 Q8 entry differs in the initial packet.

Native scoring changed 19,623→31,911. The first completed target receipt
recorded one write, eligible read, city selection and site win. Control chose
Government on Cattle 796; treatment chose Bakers 721, submitted contract 225
and reserved that site. Both completed 22→33 with verified normal cleanup.

**Limits:** No Quarter foundation/completion by 33; the retained Bakers plan
was replaced by Preserve on 29. No acquisition claim: ownership and Sugar
were explicit common fixture edits. This proves joint type/site choice, not
relocation among Bakers sites or necessity of the +48 rather than +24 band.
Arithmetic suggests +24 may already suffice, but that ablation has not been
run; 1.4 remains open. Dynamic shipping policy contains no test-city coordinates.

- [Source, matched result and limits](../research/mods/csc-ai-boston-material-preference-20261111.md#strong-material-pair-changed-native-choice-no-construction-yet)
- Related: accepted negative [AI-C150](#ai-c150).

## AI-C152

**Current customer-aware offers reached native scoring, but Makwa lost its positive eligibility before selection**

Status: accepted observation, not a causal choice comparison.

A bounded main-policy Fractal replay through inactive 207 captured 281 unique
scoped native NetValue/cache/winner records from seven publication prefixes.
Makwa 2678 initially qualified working Base/Specialty and specific later-stage
customer footprints. Bakers/Tailors received +12,288/+6,144 for two publications,
then −65,536 from publication 3. At the fresh 206 comparison Neighborhood won
at 228,579 Q8; preceding caches for the two Quarter rows were 111,521/111,094.

**Scope:** Same pinned Fractal-200 source, current four main AI modules and UI
bridge, explicit original-seat migration from pinned provenance; existing CE
read-only trace API, no Frida hook or diagnostic score writer. Seven turns and
normal cleanup verified. Initial NetValue and downstream cache totals are
distinguished; no effective reservation threshold was captured.

**Limits:** No changed native choice or 1.2 closure. The source Flax coordinate
matches a retained neighboring Encampment plan entering construction, but no
endpoint physical supplier snapshot proves the exact eligibility-loss cause.
Other positively offered compared candidates were far behind their winners.
Do not treat a source-qualified future chain as still viable at a later choice.

- [Acceptance, source facts and native measurements](../research/mods/csc-ai-customer-access-choice-20261111.md#scout-result-current-delivery-verified-no-discriminating-choice)

## AI-C153

**Crediting a specific future customer changes Holy Site to Bakers at the same tile**

Status: accepted; Astra validated **Problem 1.2 levels 1–3** at the prospective
Commercial Hub eligibility/projection → Quarter type-choice/request scope.

Two matched turn-22→24 replays use the same original source, all-five-AI role
migration, current four main AI modules and UI bridge. The sole staged policy
difference makes player 3's Bakers model ignore future-host footprint 869 before
its potential-cache lookup. The ordinary model remains free to find alternatives.

All 145 first-window district entries and native cache values match. Of 152
second-window entries, only Washington Bakers 870 changes: **−32,768 Q8** without
the host path versus **+6,144** with it. Every native input baseline matches;
the target is 40,267 in both arms. Other policy arrays are explicitly logged as
identical zeros. There are no capacity omissions or native failures.

With the prospective Commercial Hub at 869, the model reports adjacency 3 versus
2 without that future district. Native Bakers 870 becomes **46,411 Q8** and wins.
Without that path it becomes **7,499**, and **Holy Site 870 wins at 42,385**.
Both submit their corresponding construction request 241 and reserve (56,11).
Both sessions complete with verified normal cleanup.

**Limits:** The district **type** changes at the **same plot**, not a relocation.
The causal contribution includes removal of the no-host deduction and enabling
the ordinary positive offer; it does not isolate a marginal Gold point. This is
a later-stage customer path, not proof of a Granary, customer construction,
Quarter completion or realised Service. The full dynamic main policy contains
no test-city coordinates; the scoped exclusion exists only in the diagnostic
control. Broader customer configurations remain qualification.

- [Matched packet audit, source and scope](../research/mods/csc-ai-customer-access-choice-20261111.md#matched-result-problem-12-closed-at-levels-13)

## AI-C154

**London's projected river-Mill offer lost to Dockyard; Liverpool's river point is band-redundant**

Status: accepted observation; independently verified by Astra. No 1.3 closure.

An unchanged main-policy replay through 26 captures London's fresh 24 choice:
Dockyard 2566 at 53,439 Q8 versus Bakers 2495 at 25,329. The loaded river rule
counts three edges for one projected Water Mill point, explicitly inactive now
and included in plan. It supports adjacency 4 and the ordinary +48 offer.
The later 41,021 cache occurs under retained Dockyard planning, not a fresh loss.

New Liverpool chooses Bakers 2497 on 25 at 37,520 Q8. Its adjacency 6 falls only
to 5 without its river point, so that ablation would keep the same +48 band.
The run completes four turns with verified normal cleanup, six matching prefix
pairs and 1,251 unique native records.

**Limits:** Delivery and candidate qualification only, not a changed river-driven
choice. A controlled one-Base Liverpool case is proposed, but its Base rule count
3 versus two viable suppliers must first be reconciled. Preserved autosave 25
has verified origin/bytes, not yet a reload-verified clock or predecision state.

- [Measurements and bounded next case](../research/mods/csc-ai-river-choice-20261111.md#observation-result-and-next-representative-case)

## AI-C155

**Liverpool's third Base contribution is a resource beneath its City Center**

Status: accepted read-only source observation; independently audited by Astra.
No 1.3 decision-effect or completion claim.

The verified paused turn 25 source reproduces Base count 3: Flax2572 under City
Center, Wheat 2498 and Maize 2496. Only Wheat and Maize are viable suppliers. The
loaded resource adjacency handler permits the occupied Flax plot, whereas the
supplier reader excludes districts and checks improvement viability. The two
counts answer different questions; no duplicate-count bug is established.

Two real river edges yield one prospective Water Mill Production point,
explicitly inactive now. Specific future host 2571 is empty, owned, revealed,
actor-permitted and geometrically feasible. Source save, inactive human0 phase
and normal cleanup are verified. The raw rotating autosave failed clock/role
qualification before inspection and is not an interchangeable input.

**Limits:** Frozen-carrier rule behavior and source facts only. A shared one-Base
derivative and isolated river comparison remain necessary to close 1.3.

- [Source, plot-level reconciliation and controlled comparison](../research/mods/csc-ai-river-choice-20261111.md#verified-paused-source-and-reconciled-materials)

## AI-C156

**Prospective river-Mill valuation changes the native Quarter location**

Status: accepted; Astra validated **Problem 1.3 levels 1–3** on 12 November 2026.

Matched25→27 runs load the same verified one-Base Liverpool derivative. The
only control change withholds2497's prospective Water Mill river rule in CSC's
model. Its direct forecast falls 4→3, and the main planner reranks its owned
offer: +12,288 Q8 at 2497 with the rule, versus +12,288 at 2571 without it.
The native Bakers winner and request 263 move **2497/32,096→2571/35,395**.

Each complete first packet has 175 eligible net/cache records. All 174 shared
pairs have identical raw input, result, eligibility and cache. Those two offer
identities are the only union differences; other policy arrays are empty.
Both winners match observed net/cache/request-value records. Both sessions close
normally. Reusable shipping model and publisher supply the effect dynamically;
test coordinates exist only in the diagnostic counterfactual and map setup.

**Limits:** Site reranking, not a fixed-site +48→+24 realised bid or marginal-yield
calibration. CE does not record the unbid counterpart's raw/cache score; absence
means zero CSC adjustment, not a measured zero/equal native baseline. Both
selected sites rate 4 in their respective models. Both later produce Stonehenge.
No 1.4 strong-over-weak or 1.6 construction completion claim follows.

- [Matched evidence and independent acceptance](../research/mods/csc-ai-river-choice-20261111.md#matched-result-13-closed-at-levels-13)

## AI-C157

**Removing all local Bakers promotions produced a Holy Site, not the weaker Quarter comparison**

Status: accepted negative qualification; independently verified by Astra.
No 1.4 closure.

On the shared flattened Liverpool source, site 2497 projects 4 and site 2571
projects 3. Removing only that city's positive Bakers owned/frontier offers
after capacity trim withholds exactly two entries per publication. The fresh
native winner is Holy Site 2721 at 23,425 Q8. The bounded 25→27 run closes normally.
The intended weaker-Quarter baseline was absent, so no full counterpart was
run for this hypothesis.

**Limits:** A local promotion ablation, not an entirely untuned game. This does
not show that viable-site guidance fails; it was withheld along with strong
guidance. The same saved derivative can test a strong-only promotion ablation
that preserves ordinary viable fallbacks. Native terrain/yield effects of the
common flattening must not be inferred from earlier unflattened values.

- [Negative result and revised controlled question](../research/mods/csc-ai-combined-adjacency-choice-20261112.md#initial-local-promotion-ablation-wrong-comparison-preserved-negative)

## AI-C158

**Ordinary strong-site guidance changes a weaker Bakers choice to a stronger site**

Status: accepted; Astra validated **Problem 1.4 levels 1–3** on 12 November 2026.

Matched 25→27 runs share the verified flattened Liverpool world. Main CSC
selects the strong 4-adjacency site 2497 with +12,288 Q8. A diagnostic local
strong-promotion ablation leaves ordinary viable guidance intact and selects
the weaker 3-adjacency site 2571 with +6,144. Native winners are respectively
**2497/32,096** and **2571/29,251**, with matching request 263 and reservation.

Complete first packets contain 175 versus 174 eligible net/cache pairs. All
173 common records match exactly. Only three positive offers differ: strong
owned 2497 and frontier 2423 versus viable owned 2571. Other policy arrays are
empty. Actual physical inspections match; only the scoped scanner control
differs. Both sessions close normally, and Astra independently verifies the
sources, records, request/reservation and audit hashes.

**Limits:** This establishes combined strong-site guidance versus ordinary
viable-site guidance, not necessity of the +48/+24 premium or comparator alone.
Unbid native/cache counterparts are unobserved. Both later produce Stonehenge;
no 1.6 construction claim. The full native plan is preserved at inactive turn 27 for
later follow-through. No-promotion Holy Site result AI-C157 remains negative.

- [Matched evidence and independent acceptance](../research/mods/csc-ai-combined-adjacency-choice-20261112.md#matched-result-14-closed-at-levels-13)

## AI-C159

**Main CSC guidance reaches a paid footprint acquisition, but its purchase node times out**

Status: accepted partial observation; independently verified by Astra.
No 1.5 closure or acquisition-causality claim.

The qualified inactive Nuremberg source explicitly releases empty 788 once as
common diagnostic preparation. Ordinary integrated guidance then selects Bakers
there at 286,075 Q8 and creates purchase contract 4316. The expansion handler
measures a 40-Gold debit at 203: Treasury 196,668→186,428 Q8, with exact paired
thread/stack/city/target/receiver and matching signed delta. Physical snapshots
show player 3 / intended city 458758 ownership from 204 through 216.

The purchase node nevertheless waits through 10/10 and fails at 213. Campus is
selected at 214; the Quarter has no foundation through 216. Both terminal native
traces exactly match their streams (36 purchase / 18 selector), with no faults
or unresolved callbacks. Normal exit/restoration and the inactive endpoint save
are verified. Base-only callbacks had missed payment because XP1's distinct
purchase implementation ran; see reusable engine finding AI-N117.

The later closed read-only 202–205 probe confirms runtime vtable 9fa930 and
status 3 after payment. At 204, Economic eligibility returns false with status
still 3; the construction decorator subsequently reads the same retained
contract in state 3. Its purchase child does not reach the owner check while
the decorator waits. These are observed eligibility/decorator boundaries,
not proof of completed vector compaction or a universal purchase defect.

**Limits:** A controlled footprint-release fixture, not evidence that buying
was necessary in the original owned world. The matched positive-offer ablation
must still establish acquisition causality. Foundation and the separate supplier
acquisition/improvement route remain required. No subsidy, forced purchase or
direct ownership write occurs in the observed full arm.

- [Paid acquisition, failed foundation and sealed native evidence](../research/mods/csc-ai-nuremberg-acquisition-20261112.md#measured-full-arm-paid-acquisition-failed-foundation)
- [Native lifecycle state and dispatch](../research/mods/csc-ai-nuremberg-acquisition-20261112.md#lifecycle-result-paid-ineligible-still-waiting)

## AI-C160

**Withholding both Quarter promotions changes the winning type but not the paid land acquisition**

Status: accepted controlled negative; independently validated by Astra.
No acquisition-causality or 1.5 closure claim.

The same inactive Nuremberg source and exact predeclared Bakers+Tailors
footprint-candidate exclusion change the native winner from Bakers 788 /
286,075 Q8 to Tailors 788 / 277,289 Q8. Both arms pay 40 Gold at 203 and have
correct-city ownership at 204. The complete local Bakers matrix differs only
at 788, where the control loses 12,288 Q8; 35 other rows match exactly.
The manifests differ only in the declared staged scanner transformation.
Both sessions close normally and their native traces match the streams.

**Limits:** A Quarter identity effect, not demonstrated necessity for buying
the tile. Other players' complete packet entries were not all traced; packet
counts alone do not establish equality. The full arm lacks foundation through
216; the control ends at 204. Do not enlarge this ablation retrospectively to
force a buying difference. Supplier acquisition remains separate.

- [Matched negative and sealed comparison](../research/mods/csc-ai-nuremberg-acquisition-20261112.md#matched-result-quarter-identity-changes-acquisition-does-not)

## AI-C161

**A tracked acknowledgement releases a paid Quarter plan into native construction**

Status: accepted diagnostic effect; independently audited by Astra. Main-CSC/
CE integration and the separate supplier route remain open; no 1.5 closure.

On identical source, CE binary and every staged package, the first native
Bakers selection is unchanged. One measured 40-Gold debit for contract 4316
is followed by a guarded native tracked state assignment 3→7, after current
intended-city ownership and executing-tree identity are verified. The normal
decorator progresses: request 4349 submitted at 203, production selected at
208, physical Bakers 788 first observed at 209, native COMPLETED row at 212.
Without acknowledgement, the same paid plan times out and has no foundation
through 216. No reservation, production value or build command is forced.

All 41 purchase / 17 selector records match their journals, with no faults or
pending pairs. Exactly one linked payment, tuple, intent and acknowledgement
are observed. Both sessions close normally. The paused 216 checkpoint is
verified. Astra validates diagnostic causality and the limits below.

**Limits:** An external native experiment, not reusable main-mod integration.
The physical IsComplete flag was not separately read; retain that limit for
1.6. Promotion necessity for buying remains negative in AI-C160. As clarified
against the agreed acceptance contract, an integrated causal repair of this
paid footprint workflow can satisfy that part of 1.5; an additional changed
Economic purchase command is not mandatory. Supplier acquisition still needs
its own outcome evidence.

- [Acknowledgement comparison and acceptance clarification](../research/mods/csc-ai-nuremberg-acquisition-20261112.md#acknowledgement-result-native-request-foundation-and-completed-contract)

## AI-C162

**Generic CE ownership acknowledgement and dynamic main CSC complete the paid Quarter plan, including reload**

Status: accepted integrated effect; independently audited by Astra. Closes
representative 1.6 levels 1–3 and the Quarter-footprint portion of 1.5.

The fresh 202–216 replay uses the same released source and identical first
native selection matrix as the unchanged paid-but-stuck baseline. Only the CE
DLL and two main CSC modules differ. One measured 40-Gold payment at 203 acquires
788 for player 3/city 458758. Main's live player/city/Quarter scopes authorize
native acknowledgement 4316, state 3→7. Ordinary request and production produce
foundation at 209 and physical IsComplete=true from 213. No external writer,
funding, reservation or build command supplies the effect.

Reloading the verified inactive paid-but-waiting turn-205 plan, using the same
packages, acknowledges retained 4316 without a fresh creation-registry entry
or new target payment. Ordinary request 4408 reaches the same physical timeline.
Fresh 38/17 purchase/selector records and reload 13/12 exactly match their
journals; faults/pending pairs are zero and both sessions close normally.
Together with causal Quarter preference AI-C160 and isolated acknowledgement
AI-C161, this establishes integrated follow-through through completion.

**Limits:** Supplier acquisition/improvement remains open under 1.5. No Service,
promotion-caused buying or overlapping-city buyer reliability is established.
The common ownership-release fixture is explicit, not itself a native purchase.
Broader seeds/configurations are separate qualification.

- [Implementation, binary identity, tests and sealed fresh/reload evidence](../research/mods/csc-ce-ownership-completion-20261112.md)

## AI-C163

**Main CSC's existing improvement hook reaches native supplier buying and actual Farm completion**

Status: accepted integrated qualification; independently audited by Astra.
With AI-C162, closes representative 1.5 levels1–3.

Dynamic main code derives an adjacent unowned Base offer from a healthy
completed Quarter with no viable owned Base. Its capped26-unit offer reaches
the actual Farm forecast: native42,255→48,911 Q8, exactly+6,656, with every other
first-window improvement score unchanged. The control preserves identical
allowances/protection but omits only that positive bid. Both cache861 as their
sole resource-frontier candidate; no supplier-bid purchase necessity is claimed.

The unchanged main arm pays45 Gold through the native XP1 purchase handler at220,
measured108,531→97,011 Q8, and obtains861 for the intended city. The unowned
offer retires221. Ordinary improvement planning reserves(47,11), finds a Builder
and travels; native Farm construction succeeds226, with retained Flax and an
unpillaged Farm physically present227–230. The continuation loads the verified
paid224 save and uses identical packages, without further map edits or commands.

Control6purchase/3selector, full22/8 and follow0/7 records exactly match journals,
with no faults/pending pairs and verified normal cleanup. Astra independently
hashes all642 archived package files per arm, verifies intermediate/terminal
save hashes and recomputes the sealed audit. The footprint's controlled action
effect remains established in AI-C162; the written separate supplier requirement
is paid acquisition through actual improvement, not another changed-buying test.

**Limits:** Common diagnostic ownership release creates the acquisition need;
it is not itself an AI purchase. No Service, general buying reliability,
exhaustive supplier alternatives or supplier-bid purchase necessity is proved.

- [Policy, native path, observed failures and sealed audit](../research/mods/csc-ai-supplier-acquisition-20261112.md)

## AI-C164

**Known no-Base Bakers sites can still win after every finite penalty lands**

Status: verified representative negative; no1.7 closure.

In the explicit Nicopolis knowledge fixture, all11 eligible owned/frontier
Bakers rows have revealed surroundings, all mapped Base types visible, no
adjacent owned/unowned Base potential and exactly consumed weak deductions.
At turn203/version4, site472 reads413,460→347,924 Q8 at Net and347,924 at cache,
actual selection and present value. Bakers still wins. The best unreserved
other-district cache is306,049, district31 at472; it is not an observed
counterfactual choice. A406,590 cache at324 is neither owned nor frontier.

The shared controller completes200→204 and closes normally. Every main policy
module matches current source, apart from declared diagnostic publisher
metadata and balanced radius4 knowledge revelation. No resource, ownership,
funds, score band or native action is forced. The current finite guidance is
acknowledged and effective at changing values, but insufficient for deferral
in this case. Astra recommends a separately typed, transient per-district-site
selector decline for proven absence of Base potential; it is not implemented
or validated as a solution yet. Unknown/potential supply must remain eligible.

- [Investigation, limits and proposed next implementation](../research/mods/csc-ai-quarter-deferral-20261112.md)
- [Sealed native/facts/source audit](../research/mods/csc-ai-quarter-deferral-20261112-audit.json)

## AI-C165

**Typed main-CSC declines causally defer a known-no-Base Bakers investment**

Status: accepted deferral leg; independently audited by Astra. Together with
AI-C167 it closes1.7 at levels1–3 at a composite representative scope.

The matched current-main policy changes native203 selection/request from
Bakers472347,924 Q8 to Hippodrome472306,049. Both requests have contract4333;
submitted priorities are1359 and1195 respectively. The source, corrected CE
binary, numeric offers and entire36x38 restored matrix—including native flags
and reservation IDs—are exactly equal. Only the publisher's diagnostic removal
of P1/Nicopolis/Bakers decline scopes differs. Full has11 target masks, control
none. Every applicable pair has known absence of owned/unowned adjacent Base,
with hidden/uncertain sources excluded from that conclusion.

Main CSC computes this per site/profile/player from live facts and publishes
an optional versioned admission scope. CE masks only the specific district
column during ordinary selection and restores exact bytes. It leaves other
districts, retained plans and production competition intact. Missing optional
CE support retains finite guidance. Both Quarter profiles use the same model.

Astra independently rehashes all642 package files per arm, reproduces the scoped
ablation, journal/matrix equality, exact masks and changed actual requests.
Normal closure and no faults are verified. A prototype's earlier conversational
alternative name Preserve was wrong; runtime definitions confirm Hippodrome.

Limits: controlled knowledge fixture; no construction or Service claim.
Opportunity-driven withdrawal and a fresh Quarter choice/request were then
missing; AI-C167 now establishes that leg in
the separately qualified Washington window. No uninterrupted city cycle is claimed.

- [Implementation, native correction, tests and limits](../research/mods/csc-ai-quarter-decline-20261112.md)
- [Sealed matched audit](../research/mods/csc-ai-quarter-decline-20261112-audit.json)

## AI-C166

**A new working Base automatically retires declines; later native comparisons still prefer other districts**

Status: independently audited by Astra; accepted automatic-withdrawal evidence
and representative negative for the then-missing1.7 Quarter request. AI-C167
later closes that leg separately; this continuous episode remains negative.

The same200 source reproduces the full203 Hippodrome choice, then a declared
204 transfer of existing farmed Flax471 creates working Nicopolis Base supply
for397/472. Only owner and purchasing city change. Resource, Farm, terrain,
queue, population and funds remain unchanged; CE status/version remains
unchanged during the edit. Main CSC withdraws both declines at the ordinary
205/version6 publication, confirmed by exact receipts at206.

Fresh220/235/252 comparisons choose Holy Site, Commercial Hub and Water
Entertainment Complex. Bakers472's own bid improves from-65,536 to+6,144 Q8.
Its203→220 final change decomposes exactly into-203,143 native input,
+71,680 changed CSC bid and+323 downstream. The initial failed reconsideration
does not come from stale declines or a downstream valuation cliff. Neutral397
has selector matrix scores but no matched CE Net/cache component split.

The controller completes54 turns through254 and closes normally. Astra
independently verifies642 package hashes,62 selector receipts against their
stream,56 matching prefix boundaries, zero diagnostic/native faults, actual
requests and absence of a Bakers request. The working Farm persists at254;
both supported footprints remain legal. No further automatic continuation
or policy-band increase is justified by this episode.

Limits: controlled territorial opportunity, not native buying; no Quarter
request, construction, Service or complete1.7 claim. A competitive early
Washington23 choice is an existing lead, not new withdrawal evidence yet.

- [Continuation, exact score ledger and next step](../research/mods/csc-ai-quarter-reconsideration-20261112.md)
- [Sealed terminal audit](../research/mods/csc-ai-quarter-reconsideration-20261112-audit.json)

## AI-C167

**Ordinary main withdrawal after restored Base leads to a native Bakers choice and request**

Status: accepted; independently audited by Astra. With AI-C165's causal
deferral, **Problem1.7 closes at levels1–3 at a composite representative scope**.

The exact original22 source temporarily lacks existing Cattle796 during initial
main publication. All mapped Base types and six site870 neighbors are visible;
no other credible adjacent Base remains. Main22/version1 genuinely stages the
870 no-Base scope. At paused22 a single acknowledged command restores the exact
source Cattle/count1, preserving ownership, improvement, terrain, funds, queue,
population and publication version. No forced refresh or native action occurs.

Ordinary23/version2 recognizes ready, unimproved Cattle796 and withdraws the
scope. Exact previous-version readback at24 records staged0. Actual native
Net/cache/Best/present-value reads40267+6144=46411 Q8, selects Bakers870,
reserves56,11 and submits contract241 at value181. Main's uncertainty guard,
ordinary bands and generic replacement lifecycle supply the intervention;
fixed city/plot coordinates occur only in the diagnostic fixture.

Astra independently verifies source,644 package hashes, reconstructed main
staging, four complete trace prefixes, actual request/reservation/acceptance,
normal exit0, owner absence and preference/package restoration. The related
fixture/driver suite passes27 checks.

Limits: separate cases establish causal deferral and opportunity-driven
reconsideration. Washington's earlier Campus plan is not policy-caused
deferral; no uninterrupted single-city cycle, Quarter construction, native
acquisition, working Pasture, Service or broad qualification is claimed.
AI-C166's continuous negative remains preserved. Active goal item:2.1.

- [Source, protocol, result and limits](../research/mods/csc-ai-quarter-reconsideration-washington-20261112.md)
- [Sealed remaining-leg audit](../research/mods/csc-ai-quarter-reconsideration-washington-20261112-audit.json)

## AI-C168

**Native private-yield customer adjacency changes final valuations after reload, while Theater still wins**

Status: accepted native mechanism evidence, independently audited by Astra.
Henno's subsequent12 November clarification accepts native inputs/consumption
and integration without requiring an isolated changed-choice result. This
native2.1 route qualifies under that rule; the actual Theater result stays
unchanged. Normal-game outcomes are the next assessment.

The same qualified Hamburg208 source contains completed Tailors1083 and
preserved Sheep1084. Both diagnostic arms remove only the optional intact
CE +10240 Harbor customer offers. Their sole package difference is SQL:
OFF deletes the Harbor–Tailors private-yield link. Rule/Yield identities,
DefaultValue1, bias25 and replacement-district links remain. The actual
loaded gameplay DB and GameInfo both confirm the arm after saved-world load.

At the native208 selector, ON minus OFF is Harbor1156 +11113 Q8 and
Harbor1082 +11117; Water Entertainment values on the same plots change−5568
and−5569. Other1364 of1368 cells and all row eligibility/ownership/frontier/
reservation fields match. This is consumed native valuation, not a purely
additive Harbor bonus. The exact competing-value branch is not traced here.

Both select Theater1231 at558486 Q8 and submit request4489 at2181.0.
Native private adjacency therefore works in this loaded world but does not
change the choice. This case does not require a fresh start; do not generalize
that to arbitrary SQL changes or serialized modifier attachments.

Astra rehashes every archived package file, matches both four-record traces
to their streams and compares the complete36×38 matrices. Both208→210 runs
close normally with exit0, owners absent and preferences/packages restored.
The285-record filtered native prefix multisets match; callback order differs.
This is filtered coverage, not a logged complete-world packet comparison.
No shipping policy band changes, construction or broader qualification follows.

- [Common fixture, direct DB check, exact scores and limits](../research/mods/csc-ai-customer-placement-20261112.md#completed-native-onoff-comparison)

## AI-C169

**A harmonised normal game reaches 250 with substantially better material placement and Bakers operation; Tailors customers remain weak**

Status: accepted single-game outcome evidence, independently audited by Astra.
All ten scoped implementation paths were reviewed in main CSC. Existing
Quarter co-location now uses native SQL; the overlapping +40 CE bid is removed,
while future-footprint +16 and other guidance/protection remain. Henno's revised
native-system criterion accepts consumption/integration without an isolated
changed-choice gate. This does not establish universal placement reliability.

Normal Small Ancient Prince Continents/Online, seeds18461107/29461107, exactly
matches the historical baseline's initial map, leaders, starts, units and AI
roster. Different whole gameplay/CE packages make this a descriptive comparison,
not an AI-only causal test. At200, completed Quarters30→29, adjacent owned
Base6→24 and improved Base3→16. Bakers physical Stage2/active property1→6;
Tailors remains0. Production946.75→873.23, net Gold310.09→346.83 and Food
surplus226→247; cities37→35, population372→383.

At250 there are36 completed Quarters,30 with Base and24 with improved Base.
Bakers physical Stage2/active property reaches8; Tailors remains0. Its sole
adjacent Harbor/Lighthouse serves an unsupplied Quarter without a producer.
All observed Stage3/4 Service properties remain0. Native Storekeeper effect
history independently confirms39→312 active chain-turns over matching2–199;
the new2–249 window has nine chains/685 active chain-turns, complete248-clock
coverage and no ambiguous attribution. Two chains resume after lapses; causes
are not isolated. Endpoint properties and the effect-history cutoff differ.

All634 CSC +6 CE package hashes, ten25-turn censuses, module pins, all totals
and normal cleanup pass independent audit. There are250 publications, max632
district entries, no district/decline/exclusion omissions and no reported policy
or observation faults. Eight ownership acknowledgements occur; payments are
not independently measured. No supplier-acquisition offers or future-footprint
customer receipts occur. Readiness does not prove every conditional capability
was exercised. Verified250 save SHA256:
5b4a41cc16b33a010b87896b3f4accc9084c25ef58da41b6a745b01b8d38bf36.

- [Integration review, full protocol, comparison tables and artifact identities](../research/mods/csc-ai-harmonised-250-20261112.md)


<a id="ai-c170"></a>
## AI-C170 — Full Quarter adjacency census and conservative forecast revision

Exact turn-250 package, two zero-turn shared-controller reads, all 165 stored
rule encodings agree. Only 2/16 complete Bakers and 1/20 Tailors have +4;
25/36 are below +3. Material adjacency improvements do not imply high total
adjacency. Henno's revised main policy excludes future/foundation customer
credit, retains prospective local Mill effects, removes positive bids below +3
and adds finite deductions. The completed same-seed turn-200 trial has 32 complete Quarters, 13 at +3 or better
and 5 at +4 or better:19 remain below +3. All 200 packets and 81 native capability
readbacks pass, with bounded evidence of−64 native utility writes. Four Bakers
chains deliver 287 actual chain-turns, versus previous 6/312; Tailors remains0.
Native delivery works, but broad weak-placement suppression remains unsolved.
Two early observation failures and their clock-deferral correction are retained.
Endpoint state is not placement-time causal attribution. [Full tables, policy and limits](../research/mods/csc-ai-quarter-adjacency-20261112.md).


<a id="ai-c171"></a>
## AI-C171 — Central economy drives complete late Quarter bids

Main CSC's shared facts/model/adapters cover the ownership of Problems1.1–1.8
and2.1–2.2. Native recurring/fixed/amenity quotes qualify on the exact supported
XP2 image. Initial3-turn smoke is a preserved negative: native prices work but
readiness facts are unavailable and established guidance remains active.
Corrected30-turn main-mod-only window publishes4,628 complete entries across
refreshes, no unknown quotes/omissions/faults, and448 bounded receipts including
413 with writes. All448 show cache reads;49 show eligible city comparisons.
There are no site wins in that bounded receipt sample. Final review revision
repeats16 exact native writes/cache reads/comparisons in a fresh3-turn window;
all eight AI/UI files match source pins, native facts/prices and restoration pass.
Astra reviews all ten paths and independently reproduces22 economic tests.
No improved placement, paid purchase or Service outcome is claimed for this
valuation. Existing representative closures keep their version/scope.

[Architecture and diagram](architecture.md),
[implementation, exact revisions, audit and limitations](../research/mods/csc-ai-central-economy-20261113.md).

<a id="ai-c172"></a>
## AI-C172 — Complete economic bids survive a normal250 game; placement quality remains weak

The qualified central model runs through250 normal Online turns, all639 CSC
and6 CE files rehash exactly, and normal save/exit/preference restoration pass.
There are250 publications/1,250 player plans,82,391 complete entries across
refreshes, no reported unknown quotes, capacity fallback, omissions or faults.
Among3,968 bounded exact receipts,1,536 show writes and394 eligible comparisons.
All five sampled site-win rows show zero same-window writes. This is a timing/
coverage question, not proof of a bypass: prior writes and retained plans are
not resolved by those counters. Exact native winning operands need observation.

The endpoint has26 completed Quarters,23 adjacent to Base,5 to both materials,
18 to working Base and2 to both working materials. Only8 currently reach+3 and
4 reach+4;18 remain below+3. These are endpoint states, not construction-time
quality. One Bakers chain delivers112 measured native Storekeeper turns138–249;
Tailors has no active Stage2 chain. Major-built origin attribution leaves15/21
traced holdings currently below+3; city-state captures do not explain the result.
City-states and autoplay p0 are outside Lua/CE scoring, but global SQL settings
still affect them. Changed content, CE and the corrected district-slot flag
limit historical comparisons; do not attribute fewer Quarters or economic
differences solely to this valuation. This does not close broad1.8 or Services.

[Full result, exact package identities, comparison tables and diagnostic gap](../research/mods/csc-ai-economy-250-20261113.md).

<a id="ai-c173"></a>
## AI-C173 — A weak Quarter is weak at foundation and its native choice differs from the published complete bid

Read-only turn150–175 replay of the exact central-economy CSC/CE snapshot records
Sinope Tailors (player1/c327684/plot1062) at+1 when founded169 and completed172.
In packet17 the native Best journal records444,512 Q8, versus accepted
−15,437 Q8 for that identity. No preceding complete write is observed since
load. Player2/c458757 Tailors2021 similarly reads471,871 versus20,909 Q8 and
is+2 at foundation158. A separate+3 Bakers choice1012/player3/c524295 reads
17,765 Q8, exactly its preceding packet22 complete write. This establishes
initial weak geometry and inconsistent replacement at the native reader,
not the cause of the mismatch or absence of any pre150 write.

**Limits:** Two stale event-ID callbacks at163 fail global observational
completeness. Individual emitted records remain available in an explicitly
partial result; this is not an exhaustive placement census. Replay request/
completion timing differs from the original game. Later foundation bids are
not substituted for earlier selection bids. The next fresh250 preserves the
policy and corrects only observation handling, recording deferred identities
and separating loaded/captured/rebuilt Quarters from new foundations.

[Protocol, partial records, observer checks and subsequent full-run scope](../research/mods/csc-ai-placement-time-20261113.md).

<a id="ai-c174"></a>
## AI-C174 — Complete-value reservation guards exclude cells that native selection still admits

REA/Ghidra on the actual patched XP2 SHA092abfbb confirms GetBestDistrict3e4a50
compares live reservations by priority and ignores a stale claim whose controller
no longer resolves. TryReservePlot3ea040 permits takeover of a live different
controller only above its stored priority plus20 utility (5,120 Q8), read from
b65580. Release3e97e0 clears only the matching controller's claim. These are
distinct native comparisons; a nonempty ID is not a blanket ban.

Our qualified complete-value writer's resolve_late_cell rejects every nonempty
reservation ID before recording a final attempt. This is a source-level
coverage defect relative to the native opportunity set, not a calibration
result. In the archived replay, Sinope's Farm163 successfully reserves26,14
on165; on166 the native Quarter cell is444,512 Q8 and its trigger/acceptance
is1736, while CSC has published−15,437 Q8. The Quarter reserves that same tile,
is founded169 and completed172 at+1. A preceding improvement claim strongly
supports the guard explanation. The exact ID/rejecting guard at the166 write
was not captured; pointer/validity/matrix/caller alternatives remain unclosed.

Separately, the adapter quotes owned sites from current BUILD targets, while
native analysis can price future unlocks. This explains a possible class of
missing offers, not Sinope's explicit-but-unwritten bid. No change to policy,
native code or tuning bands is made. Henno stopped the fresh run at160;
nativeexit0/preferences restored/save150 preserved. It remains an incomplete
observation and no further outcome game was started.

[Exact code paths, native/CSC comparison, evidence bundle and correction plan](../research/mods/csc-ai-reservation-write-gap-20261113.md).


<a id="ai-c175"></a>
## AI-C175 - Managed delivery reaches reserved cells and reduces a retained Quarter request

**Scope:** 13 November candidate on CE branch `codex/quarter-value-delivery`
code a95e697, Steam XP2 SHA092abfbb; main CSC economic policy only in a pinned
carrier. Static investigation confirms separate aggregation, selection, location,
present-value and retained-max request boundaries. Sparse managed Quarter offers
and negative defaults cover new investments; existing footprints remain native.

In the corrected turn150 replay, a journal drained at153 records player1,
city65536, Bakers36, plot987, packet3/generation8: retained request value410368
Q8 is reduced through the native tracked setter to the published deferred
-262144 Q8. This is an actual native request-value write, not just accepted
Lua staging. Native receipts also show writes to nonempty reservation cells;
nonempty ID alone does not prove the controller is still live. **Correction from the completed replay:** the Tailors2321 row marked
existingDistrict=1 was actually an improved empty tile, later founded159.
Row+50 was misidentified: it means HasImprovement. This is a real bypass,
not evidence that an existing-foundation exemption works. The corrected
candidate uses the actual city district collection; neither row+50 nor the
completed/unpillaged-only row+51 establishes physical foundation/repair state. The corrected package restores the required economic UI readers;
qualifying positive bids and finite readiness are observed again.

**Limits:** the journal drain clock is not asserted to be the precise native
write turn. This establishes consumer/request delivery in a scoped replay,
not calibrated placement quality, new Quarter completion or sustained Services.
The first corrected-package replay completes175 cleanly but fails quality
qualification on that improved-tile bypass. Native footprint correction and a
new replay precede the fresh250 outcome. Replay04 subsequently passes delivery
qualification: four positive comparisons (+5/+4/+3/+4) exactly consume their
published values, but no original-AI new foundation occurs by175. The fresh
Online250 outcome is now pending. Earlier packaging
failures are preserved; they must not be counted as successful qualification.
235 native/25 economy checks and two Astra reviews precede the live window.

[Code, native semantics, failed packages, input hashes and qualification](../research/mods/csc-ai-managed-placement-20261113.md).


<a id="ai-c176"></a>
## AI-C176 - Exact Quarter delivery improves normal-game placement selectivity

Same normal Small Continents/Online/Prince initial world as the preceding
assisted 250-turn run: map/game seeds 18461107 / 29461107, matching original AI/map/starts/units.
Only the CE DLL and five main CSC AI modules differ; gameplay SQL/UI/art match.
The corrected actual-district guard and managed valuation are main-mod policy,
with no external policy or world edits. Native exit 0, restoration and all ten
censuses/five checkpoint hashes are verified.

All 57 new-site Best results (36 Bakers / 21 Tailors) exactly match their positive
published bids and prior writes. Seven AI foundations (5B/2T) all have Base and
forecast +3 or better, allowing one local Mill. Three initially rely on that Mill;
all seven have actual +3 or better by turn 250 and retain Base. Two dual-material sites
retain both throughout censuses 100–250, but one lacks a working Base improvement.
Held Quarters fall 26 to 9; current +3 holdings fall 8 to 7. Both weak new holdings are a
city-state pair captured at turn 148, not policy-founded sites. Stronger proportions do
not establish more strong sites or a general economic benefit.

Native Storekeeper effects total 153 chain-turns versus 112, across two
AI-founded chains. One lapses on turns 165–230 with Mill/Quarter damage before recovery.
Tailors Stage 2 stays zero; each family has a Stage 3 active property. Eight of 15
nominated city/type pairs remain unfounded. No broad follow-through/Builder/
Service or multi-seed closure is claimed. Matrix cost maximum 29.357 ms per round
excludes other work; coarse Lua 46 s versus 69 s supports bounded measured overhead.

Astra independently reproduces inputs, delivery, provenance, materials, Services,
timing and mixed economic results. [Outcome tables, exact artifacts and limits](../research/mods/csc-ai-quality-placement-250-20261113.md).


<a id="ai-c177"></a>
## AI-C177 — Good-site nominations can fail native city admission on district capacity

The eight unbuilt city/Quarter nominations in AI-C176 are not eight verified
immediately constructible investments. For the six without accepted city CSV
requests, REA/current SHA092abfbb identifies a request-admission boundary before
production competition and before SUBMITTED logging. Three short archived-policy
replays capture full-capacity rejection for Hobart, Antioch and Canberra Bakers
at original footprints, and Charleston Bakers at another replay footprint.
Required city matches, invalid-site is 0, population-block payload is nonzero,
used slots equal allowed, and CanZone/Validate/Receive return false. One earlier
Charleston attempt rejects before CanZone with its reason unobserved.

The late Canberra Tailors/Sydney nominations do not repeat; the replay selects
other districts and later has occupied district trees. Original 175 population
and completed-district counts support historical capacity blocking. A no-turn
inspection of the original 200 save confirms Canberra still needs population
13, but Sydney has a free slot and passes the native type production query.
Sydney's original-site bid is explicitly withdrawn after packet 176. Its exact
original rejection and withdrawal cause remain unobserved. Do not generalise
four scoped native captures into an exact trace of every original attempt.

Original later plans also use some former candidate coordinates for Theater,
Dam, IZ or Encampment, with selected/completed contract evidence; all-district
foundation events were not captured. Other Quarter bids remain positive through
249. Thus the diagnosis includes capacity, later site reuse and withdrawal,
not a blanket inference that production bidders always beat the Quarter.

All three replay sessions and the zero-turn inspection close/restored with
exit 0, bounded fault-free paired observations and unchanged archived policy/CE.
The initial all-six capture assertion fails and is preserved as a correction.
No new tuning, DLL or upstream PR. Reusable native mechanism: AI-N127.
[Detailed evidence, diagram, per-case confidence and next scope](../research/mods/csc-ai-quarter-request-admission-20261113.md).

<a id="ai-c178"></a>
## AI-C178 — Capacity gating delivers actionable bids but does not broadly improve follow-through

**Policy correction:** AI-C179 supersedes the blanket full/unknown publication
gate after reproducing growth later in the same round. The frozen-run results
below remain historical evidence, not the current gate's behaviour.

Main CSC reads stock UI used/allowed population-district counters once per city
per publication, cross-checks population/live claims, and defers new positive
Quarter offers in full or unknown scopes. New snapshots reconsider; existing
foundations/repairs bypass the new-slot branch. Extra-allowance freshness is not
independently proven. The short 50–64 qualification verifies the bridge and
deferral, without a new major-AI Quarter winner.

The normal same-seed Online-speed 250-turn comparison completes and restores
with the same CE/content and four Lua changes. Eight new-site native Bakers
winner records match exact positive bids and prior writes, all with available
capacity at publication. Positive Tailors writes/cache reads occur but no new
Tailors winner. Four guided foundations versus seven previously; six held
Quarters include two city-state captures. Three of four AI-founded Quarters
have Base plus a completed mapped customer, two improved Base plus a customer,
and one an operating Stage 2 chain at 250. No broad outcome improvement is claimed.

Storekeeper 155 chain-turns include 97 from a captured Quarter and 58 AI-founded;
the latter lapses for 26 turns and resumes. Builder preferences, material
protection and building comparisons have positive native receipts. Harvest and
district repair interventions are unexercised here. Capacity opens after a
publication could miss a same-round opportunity; that is a hypothesis, not
the established cause of fewer foundations. Trace timing before increasing bids.

A separate diagnostic-only source fix after this frozen run counts complete
finalQ8 offers whose delta is zero and restores their frontier receipt tracking.
The old zero legacy counter did not establish inert policy. All 30 central
tests pass after the fix. Astra independently reviews code and audits delivery,
joint counts, capture provenance, inputs and endpoint save. No DLL change,
upstream PR or further game. [Full results and limitations](../research/mods/csc-ai-capacity-placement-20261113.md).

<a id="ai-c179"></a>
## AI-C179 — Growth after publication leaves Quarter bids stale for a real decision window

An unchanged-policy50–70 replay records Hobart58 and Canberra67 publishing full
population3/used1/allowed1, then growing to4/1/2 in the same round while the same
packet still has no positive Quarter offer. The first positive publication is
59/68. Native city logs accept competing Theater/Campus requests in58/67, before
later physical queue/foundation. A free-slot snapshot next round therefore does
not rule out an already chosen plan. This is not proof of native admission while
actually full; the earlier stronger wording is corrected. Reusable phase finding:
AI-N128, with exact binary scope and limits in the civ6-ai skill.

Main CSC now retains the original worthwhile future bids and annotates capacity,
leaving native CanZone to decide construction legality. The matched candidate
has Hobart84,211-Q8 positive before growth and the same exact native write, versus
control−262,144. Two new-site Quarter nominees consume exact bid/prior write/
version and preceding ordinal, versus zero in control. No new guided-major Quarter
foundation occurs in either arm; Theater/Campus still proceed. Candidate Canberra
population diverges after64, so Hobart58 is the clean paired growth witness.

No premium/formula increase, growth estimator, per-population model refresh,
new DLL or forced production. Tests30 central,10 placement and3 phase pass.
Both sessions complete/restored exit0; source/binary/save proofs and Astra audit
verify. Short-window forecast cost increases; no full-game benefit claim follows.
Skill3b529a8 and scoped CSC changes are pushed; no PR or active game remains.
[Timing proof, correction, matched results and limits](../research/mods/csc-ai-capacity-timing-20261113.md).

<a id="ai-c180"></a>
## AI-C180 — The timing-corrected full game reproduces the earlier ungated trajectory

Main CSC5005dd01 completes an ordinary Online250 on the comparison seed, with
unchanged gameplay/CE and only the three qualified Lua overlays. Initial map,
leaders, starts and units match; all ten censuses and five native/archive save
hash pairs verify. Exit0 and restoration/owners-absent checks pass. No game remains.

Seven guided foundations (five Bakers/two Tailors), versus four Bakers in the
gated trial. All seven retain Base and have current loaded-rule totals>=3;
three reach>=4. Six have Base plus a completed mapped customer, four improved
Base plus a customer, two both material classes plus a customer. Nine held
Quarters include two weak city-state captures. Two guided Bakers Stage2 chains
deliver153 native chain-turns; one has a66-turn damage lapse and resumes231.
Tailors Stage2 remains0, without adjacent Stage2 Harbors. Later-stage customer
coverage is not Dockmaster operation.

All57 recorded new-site native winner operands match exact bid/prior write/
version and preceding ordinal (36B/21T). Their publication readiness is10ready,
46full,1stale; this is planning metadata, not actual admission legality. All250
publications succeed without omissions/trims/faults. Repair admission is exercised
once; harvest intervention is unexercised. Receipt sampling caps are not packet loss.

**Restoration rather than a new best:** AI_CityBuild.csv is byte-identical to the
earlier ungated quality trial. All ten core censuses match after excluding only
the added CUSTOMER_HOST observation and its footer count; Service ranges and
economy match. This is bounded one-seed reproduction, not full-world/save identity
or an improved balance result beyond that earlier trial. The gated run's155 total
chain-turns included97 captured and58 guided, unlike the current153 all-guided.

Matrix median/max14.639/21.078 ms and coarse Lua50 s across250 refreshes measure
restored forecast work, not a whole-engine or eight-family benchmark. Native
CanZone remains authoritative; no larger premium, forced winner or new DLL.
Broader admission/queue, Builder, customer completion and repair latency remain
separate gaps. Reusable timing stays AI-N128 in the skill; these are CSC outcomes.
[Full protocol, joint tables, receipts, comparisons and evidence](../research/mods/csc-ai-timing-correction-250-20261113.md).

<a id="ai-c181"></a>
## AI-C181 — First completed planning-campaign arm separates placement quality from acquisition and customer follow-through

Status: scoped accepted outcomes; three-arm campaign still running,14 November.
Main policy410e888f, passive toolsda7dae5d, CE400e6755/native092abfbb, frozen
accepted CSC content plus CL/R2/Suk. Normal Small/Prince/Online Continents250
completes exit0/restored with ten censuses and five archived saves.

Original AI1–5 found five Bakers/one Tailors. All six have owned Base and
loaded-rule adjacency>=3 at foundation; three>=4, two both material classes.
Each ties its city/type packet's best positive offered geometry at foundation.
Forty new-site native comparisons read exact bid/write/version/ordinal. This
does not make40 constructions or establish causal selection from a late packet.

Ten distinct mapped physical neighbour pairs are seven neighbour-first and
three Quarter-first (two sales hosts/Broadway). Forty-five CL rural providers
produce no cohort provider adjacency; a player0 relationship verifies the
observer outside treatment. Forty-two reconsiderations across21 scopes yield
one later Quarter construction. Native managed masks43,533 across226 turns
are repeated operations, not distinct city deferrals.

No last physical Base/Spec is destroyed. Six mapped material incidents include
one nonlast Wheat/Wonder overwrite and five working-supplier losses; four
restorations are observed, not all attributed to guidance. An unrelated Potato
Farm loss is excluded by previous-resource class membership. All six retain
owned Base at250; one Base improvement remains pillaged.

Seven distinct frontier offers produce no unowned Quarter selection. There
are no supplier acquisition offers, dedicated Quarter payments or payments
for materials adjacent to an existing Quarter.115 generic payments spend11,189
Gold and all have matching actual debits/strictly later ownership.276 failed
affordability checks have sufficient Treasury but insufficient category funds;
34 ordinary waiting targets later pay. This proves generic funding behaviour,
not savings intent for our targets or natural1.5 exercise.

All1619 native choice totals read;201/206 ordinary native-type foundations
excluding City Centers/Wonders match earlier quotes (ages1–19 turns). UI
adjacency covers308 native-type foundations across22 types. Overall381
cohort footprints also include CSC/CL types. No RHAI5 or external probe policy.
No matched untuned arm with this changed mod stack; do not claim causal
improvement over earlier stock-content baselines.

Ignore experimental SetOwner receiver+0x1c owner fields; Ghidra and runtime
contradict that interpretation. Skill AI-N129 preserves the corrected pointer
scope. Debits and strictly later game-API owners remain independent evidence.
[Full protocol, corrections, independent audits and pending arms](../research/mods/csc-ai-planning-campaign-20261114.md).

<a id="ai-c182"></a>
## AI-C182 — Loaded material eligibility does not ensure every incoming exchange is attached

The frozen/current CSC SQL and loaded Continents database map R2/CL resource
improvements generically, while incoming supplier→producer Food/Culture uses
literal ImprovementModifiers lists. Missing ordinary attachments include R2
Sawmill Bamboo/Maple; CL Trading Post Base→Mills/Workshop and Spec→Fashion House;
CL Craftsmen Spec→Café/Fashion House; Pasture Cashmere→Fashion House. Trading
Post→Bakers Café exists. Reverse producer→plot Production/Gold and Service
supply gates use generic collections/class tests and are not shown absent.

Evidence: read-only loaded DB617d48af… matching the pinned first arm; unchanged
hash through query; complete root/child/argument/requirement snapshot retained.
This is loaded attachment and model-coverage evidence, not an isolated realised
payout measurement. The ledger can assume incoming benefits missing for those
improvement combinations. Resource adjacency and generic AI eligibility are
separate and must not be described as complete economic parity. Preserve
Industry/Corporation special roots in any duplicate-safe generated fix.
[Exact missing directions, snapshot and scope](../research/mods/csc-ai-planning-campaign-20261114.md#early-audit-resource-mapping-is-not-complete-transaction-registration).

<a id="ai-c183"></a>
## AI-C183 — Three-map campaign demonstrates qualified placement but uneven construction and no natural Quarter acquisition

Completed14 November2026, Small/Prince/Online250, preselected Continents/Pangaea/
Fractal seeds, CSC policy410e888f with CE400e6755/native092abfbb and CL/R2/Suk.
All three outcomes close exit0/restored. Pangaea resumes its exact200 save with
44/44 structural rows matching after the original205 observer-warning stall.
Its normalized evidence labels segment-local identities and excludes native
pre-save-turn200 data whose save-relative ordering is unknown.

Original AI1–5 found6/0/2 Quarters, seven Bakers/one Tailors overall. All eight
have owned Base/+3+ at foundation; three+4, two Spec/both. Each ties its current
packet's best positive geometry.51/51 new-site BEST comparisons consume exact
published bid/write/version/preceding ordinal. A London offer falls+3→+2 on8,
then its old contract is submitted16 at104 and accepted25 at−1024, with no
foundation. This is consistent with withdrawing an expired site, not proof
that every unbuilt nomination needs a larger bid. Other follow-through remains
unresolved. Alternatives across time/cities are not expected construction counts.

Thirteen physical neighbour pairs are nine neighbour-first/four Quarter-first;
no cohort provider adjacency appears despite167 mapped CL-provider foundations.
No last physical deposit is destroyed. Six mapped incidents, all on Continents,
include five working-supplier disruptions and four restorations; this is not
universal or causally attributed repair evidence. Modded-Spec adjacency,
Stage4-gated Spec job execution and supplier acquisition remain unexercised.
Loaded-source parity and actual transaction attachments are separate (AI-C182).

Fifteen unowned Quarter offers produce no frontier Quarter selection/payment.
275 generic payments spend25,596 Gold; every actual debit matches.272 have the
buyer owning the tile at the first strictly later snapshot; three Fractal plots
have free-city62 ownership by that snapshot, without invalidating their recorded
debits.787 targeted checks fail category funds despite sufficient Treasury.
No dedicated savings intent for CSC targets is established.108 reconsiderations
across57 scopes and151,892 mask operations are diagnostics, not successful builds.

Native-type calibration covers864 foundations with all864 UI adjacency joins
and539/557 prior choice totals excluding City Centers/Wonder footprints.
All5552 selected native totals read. These are cached choice-time utility in
the tuned stack; no matched untuned comparison. Fractal AI3 is eliminated by175.
After all games close, invalid wrapper-owner reads are removed and unrelated
improvements are excluded from supplier flags; raw campaign data remains intact.
106 controller plus53 policy/observer/recovery/analysis fixtures pass. No live
spy-cancellation receipt occurs, despite guarded controller fix c63be794.
[Consolidated results, limits and per-type calibration](../research/mods/csc-ai-planning-campaign-results-20261114.md).

<a id="ai-c184"></a>
## AI-C184 — Three no-CSC controls provide ordinary district calibration

Completed 14 November 2026: preselected Continents/Pangaea/Fractal, Small/Prince/
Online250, same original leaders and CL/R2/Suk versions as AI-C183, CSC absent
and native tuning disabled. All games reach 250 and close with exit 0/restoration.

Ordinary slot-consuming foundations are 156/129/180 without CSC versus
158/124/159 with CSC: totals 465 versus 441, plus eight Quarters with CSC.
Fractal accounts for 21 of the net 24 fewer ordinary districts and has one fewer
surviving AI with CSC. Terminal city totals are 158 without /138 with CSC;
population 1,714 /1,597. Treat expansion, survival and growth as part of the
comparison. Removing CSC changes its world/economic effects as well as slots.

All 1,124 control foundations have UI adjacency records. Ordinary native-type
foundations excluding City Centers/Wonders have 586/597 preceding choice quotes
and 595/597 pre-placement cached quotes; all 1,058 entry reads succeed. Per-type
tables separate real yield adjacency from Q8/256 native utility. Campus/Theater
mean adjacency is similar; Industrial Zone production is higher with CSC, while
Harbor Gold and Holy Site Faith adjacency are lower in this sample.

Completed observations are recovered offline after Continents' endpoint pending
assertion and Pangaea's unavailable final save. Raw failures stay archived.
Pangaea retains its50/100/150/200 saves and all ten censuses. Fractal completes
normally with all five checkpoints. Its four queued events refer to pre-existing
districts removed just after capture events. All 14 additional matching UI
additions across controls are City Center ownership changes, excluded from new
construction. No policy changes or extra diagnostic game replay were needed.

[Full comparison, calibration tables, coverage and recovery](../research/mods/csc-no-csc-district-baseline-results-20261114.md).

<a id="ai-c185"></a>
## AI-C185 — Integrated coverage fixes improve chain operation on a matched world

Accepted scoped result,14–15 November2026, reviewed independently by Astra.
Main CSC on the selected Continents/Small/Prince/Online250 starting world builds
seven Quarters versus six: five Bakers/two Tailors, all with owned Base/+3+
foundation quality; three have both classes. All seven tie the best geometry
in their positive-offer packet and51/51 new-site native winners match the bid.
The initial map signature, starts and units match the preceding CSC run.

The package fixes the stale +3 pre-screen beneath minimum2, same-city customer
preparation capacity, ordinary material-root hosts and CL provider reverse
adjacency. Actual loader audit catches the mistaken479 ordering before autoplay:
R2 Sawmill definitions799990/800000 and CL links9999 arrive later. Correct800010
reconciliation loads all25 expected hosts; all14 provider links load exactly once.
Player2's existing Bakers1049 gains Rural Community1048 at107/complete108, with
private yield1 recorded at its foundation.

After the ordinary game closes, a separate exact-save diagnostic verifies
Maple/Sawmill→Café Food+1, Bamboo/Sawmill→Workshop Culture+1 and the unchanged
Farm→Wind Food+1. Unmapped Stone and final removal return to baseline. It advances
zero AI turns and preserves the source save; fixture grants are excluded from
the ordinary game. Both sessions close with exit0 and exact restoration.

Raw Storekeeper sampling increases437→582 active chain-turns across four chains;
all four current chains exceed100. No last physical material is destroyed by
placement. Honey/Camp access is lost through ownership change; late Flax pillage
at243 remains unrepaired at250. The integrated result retains these interruptions.

Lingapura's150–200 replay explains its accepted112.62 request losing to a120
Builder, fixed-site refresh, waiting expiry and subsequent alternatives. A new
owned Base neighbor raises its other site3→4; both footprints are unworked.
Keep normal competition and the economic formula. Reusable cadence is AI-N131.
Prior AI-C162/163 paid acquisition outcomes retain representative closure after
current supplier/publisher and243 native checks; no natural frontier Quarter
winner/payment occurs in this run. Tailors' operational customers, natural
acquisition coverage, own-Production feedback and recovery latency are next work.

[Results, scope and artifacts](../research/mods/csc-ai-astra-gap-results-20261114.md),
[compact evidence](../research/mods/csc-ai-astra-gap-results-20261114.json),
[native investigation and corrections](../research/mods/csc-ai-astra-gap-investigation-20261114.md).


## AI-C186 — Native funds accumulate before a real Quarter-target purchase

Observed15 November2026, XP2 SHA092abfbb, CE400e6755, main CSC frozen02/a7183c57,
ordinary Continents/Online source. Alexander's Tailors request24 at1123 retains
contract259.30-Gold checks fail25/26 despite enough Treasury, with plot funds
4.83/6.71 below7.50 and combined plot/slush funds below30. On27 funds8.59+26.74
pass; native request/command, matching30-Gold debit and annex return occur under
that target's lineage. No subsidy or savings-weight adjustment. No Tailors
foundation through the interrupted65 branch. This qualifies one natural
wait→payment route; shared category funds are not per-tile earmarking.
[Exact trace, account values and interruption scope](../research/mods/csc-ai-spatial-layout-20261115.md#native-saving-and-payment-for-a-quarter-footprint).

**Follow-through correction:** purchase259 succeeds27 and construction306 is
accepted at105. After acquisition, adjacency stays2 but the positive site offer
disappears28. Version31 reprices the retained request to managed−1024; the15-turn
wait expires43. Great Bath also consumes its proposed customer footprint1124
on24. An owned-only legacy no-host deduction is a source asymmetry; the exact
omitted economic ledger is not retained, so staffing displacement versus that
deduction remains unattributed. Native purchase capability is working; consistent
pre/post-acquisition valuation and withdrawal diagnostics remain open under1.5/1.6.
[Timeline and evidence](../research/mods/csc-ai-spatial-layout-20261115.md#why-pella-bought-the-tailors-site-but-did-not-build).


## AI-C187 — Purchased-site guidance now survives ownership and temporary staffing

Observed15 November2026, XP2 SHA092abfbb, CE400e6755, main CSC9f450233,
ordinary Continents/Small/Prince/Online50 with CL/R2/Suk, same18461107/29461107
seeds as the Pella case. Complete valuation ignores the legacy owned-only128
heuristic and admits named supply protection. Native-confirmed persistent intent
keeps a bounded selected-unworked footprint baseline; proposals alone do not.

First live candidate39bee15e keeps positive offers28–31, then withdraws32. New
component diagnostics expose worked-tile displacement; native -1 absence IDs
were incorrectly rejected by a nonnegative identity reader. Corrected9f450233
keeps valid signed IDs and maintains positive offers28–43 despite staffing.
Packet35 is consumed by the retained native request as21178Q8 (82.73), replacing
the first candidate's managed−262144Q8 (−1024). Both pay30 Gold27.

The native waiting decorator still reaches14/15 on41 and15/15 on42, with explicit
82.7 acceptance, then fails43. CSC memory expires44. Four Bakers/no Tailors in
each50; all five native best bids match, zero Lua/native faults, both sessions
closed/restoredexit0. This closes the demonstrated valuation discontinuity;
request lifetime and production choices remain a separate1.6 follow-through task.
68 economic/lifecycle +18 integration checks pass. No new native API/DLL or PR.
[Design, exact contrast and artifacts](../research/mods/csc-ai-coherent-investment-20261115.md),
[compact evidence](../research/mods/csc-ai-coherent-investment-20261115.json).


## AI-C188 — Coherent planner builds five useful Quarters on new Continents geography

Observed15 November2026, XP2 SHA092abfbb, CE400e6755, main CSC9f450233,
ordinary Small/Prince/Online250, map20851115/game31051115, CL/R2/Suk. Original
AI seats1–5 only; unchanged qualified policy. Three Bakers and two Tailors are
founded, all Base/+3+; one has both classes and another reaches+4. All five retain
working Base improvements, producers and completed mapped customers at250.
Three Storekeepers record142/171/57 active turns,370 total; Meroë's Sacristan
is active250 and absent225. Neither Tailors has adjacent Harbor access.

All16 new-Quarter native best receipts match exact scores/versions/writes.
Ten confirmed-best memory episodes yield five foundation releases and five
policy expiries, with one physical-change reprice and no active-memory support
withdrawal.63 owned baseline quotes have no newly worked footprint; there is
no Quarter-site purchase. The earlier Pella transition remains its direct case.
Winnipeg184 and Iken4693 retain positive accepted construction values through
15-turn waits before expiry; other scopes return No contract at full capacity.
Niani's same Tailors site later builds with a free slot; the neighboring Bakers
footprint later builds from Nioro.

Two Base suppliers are pillaged and restored: Maize132→170, Flax138→161.
No mapped material resource is physically destroyed. Four distinct CL provider
relationships touch three Quarters. All114 tile-payment debits match with later
ownership confirmation. All ten censuses, save, exit0 and restoration pass;
zero Lua/native faults and no remaining owner/task. Stock AI only, no external
policy or manual chain fixture.
[Full result and interpretation](../research/mods/csc-ai-new-continents-20261115.md),
[compact evidence and native excerpts](../research/mods/csc-ai-new-continents-20261115.json).


## AI-C189 — The+2 floor admits offers, but most remain below competing district values

Analysis15 November2026 of AI-C188's closed ordinary250, unchanged CSC9f450233,
XP2092abfbb/CE400e6755. Recompute bands from raw numeric geometry.99 distinct
city/type/plot identities receive positive+2 bids across4410 published observations;
52 receive+3+ bids across3181.33 identities occur in both bands over time.
The+2 median total bid is253.4; the siting preference alone is48 and applies only
after a positive economic value with Base supply. Native new-site comparisons
include three+2 wins, all Niani Bakers1130 with full4/4 slots; it later builds
from Nioro at+3. Thirteen+3+ native comparisons accompany five foundations.

Join same Core turn/player/city native district selections with published owned
+2 offers and ready/exempt Quarter slots, excluding completed footprints,
Quarters, City Centers, Wonders and invalid/unread native totals. All918 selected
other-district values exceed the best matching+2 quote; medians2539.1/396.7.
This compares prices in the same round, not replayed admission of every offer.
It motivates complete-bid calibration; it does not establish a correct multiplier.
Only three outgoing observations reach the4096 ceiling across both bands.

The observer's legacy `qualified>=3` label is a diagnostic error, not a live+3
gate. Current policy2 and outgoing bids are correct; raw logs remain unchanged.
Observer now reads the live minimum, records it and retains3 for old adapters.
24 observer/analysis checks pass; no main-CSC tuning value changes or game launch.
[Analysis and method](../research/mods/csc-ai-quarter-bid-funnel-20261115.md),
[compact counts and examples](../research/mods/csc-ai-quarter-bid-funnel-20261115.json).

## AI-C190 — Correct native yield units coexist with a conservative whole-Quarter bid

Offline audit15 November2026, unchanged CSC9f450233 and current XP2092abfbb.
The three no-CSC Online250 controls contain1,124 foundations. Exact actual+2
Campus sites have native choice medians554/1,054/1,920 across turns1–75/76–150/
151–250. Latest CSC prospective+2 offers have medians138/247/323. Native built
samples and repeated published offers are different cohorts; AI-C189 supplies
the complementary same-city/round comparison.

Native normalization/Q8 and Online50turn horizon/4.0 discount match our CE
pricing. Full reference/current .text and inspected discount constants match.
Correction on implementation review15 November: the model already selects
bounded optional stage/customer plans; the initial audit overstated mandatory
optional-building losses. Remaining asymmetries: Services/specialists/trade are omitted, constant
current Production serialises later-chain readiness, and worked terrain income
is debited where native DistrictNetValue has an intact-improvement branch with
no worker gate. Native aggregation adds qualifying positive building values;
BuildingValue also applies1+2d to an early subtotal at prerequisite depth d.
Our replacement does not copy that heuristic. These establish the need for
component/assumption corrections before a blanket bid multiplier.

Historical Lingapura2992 economic quotes rise16.6→51.8→89.8→399.4 at turns155/
160/180/200 as readiness and other live conditions change. The first Mill ETA60
misses the50turn window. All component sums reconcile exactly. Foundation
measurements distinguish actual adjacency from prospective Mill rating:
Sheffield's current2 forecasts3; the other four original-AI foundations have
equal current/prospective totals. Fixed50/4 beyond Online is a separate delivery
gap. No tuning value change, live test or new native hook.

[Audit and prioritised implementation](../research/mods/csc-ai-district-value-audit-20261115.md),
[reproducible strata, component ledgers and hashes](../research/mods/csc-ai-district-value-audit-20261115.json).

## AI-C191 — Native site accounting and calibrated quality bands deliver competitive Quarter bids

Implemented15 November2026 in main CSC, CE feature branch
`codex/native-quarter-valuation`, supported XP2092abfbb/CE1be0545b. The economic
ledger retains actual quantities, costs and optional plans. Generic native quotes
supply actual horizon/discount and NetValue-minus-intrinsic-Value site costs;
the stock item-specific turns-left method supplies construction estimates.
Future producer income receives separate native-style investment weighting.
Quality/reference bands, readiness scaling and caps distinguish strong and weak
placements; shared protected material plots are excluded before valuation.
Stage2 growth/observed eligible naval-production proxies are gated by the chain.

Fresh Online25 qualifies native context50/1024Q8, six detailed real-map ledgers,
cost/component reconciliation and nil-on-invalid-input. Calibrated Online50
shares map/roster/units/starts with the prior coherent-policy50: eight foundations
versus four,6B/2T, all Base,7 at+3+,3 at+4+,1 both materials. All8 new-Quarter
native wins exactly match bid/version/write; no recorded material-resource loss
or planning/native fault. The added+2 Tailors1123 builds at94.7utility, below
medium-district benchmarks. Both sessions close/restored exit0.

The existing new-seed200 save loads with98 structural rows equal and advances
zero turns. Positive later-building stream weights contribute217–321utility
in the captured examples. Weak+2 Bakers sites retain raw economic values2391/
2541 but bid1050; strong+4 scopes bid3020–3264, versus late ordinary+2 control
medians1920–2616. One+5 reaches4096. Quote samples are read-only map potential;
normal admission, protection and exclusive-buyer gates still govern live offers.
Mature native selection is not replayed. Diagnostics take1.06/1.11/1.56seconds
at25/50/200 including transport.79 Lua economy checks,38 observer/integration/continuation
checks,243 native checks and Runtime failure/restoration checks pass.

Corrections: bounded optional investments existed before AI-C190; the audit's
mandatory-investment claim is corrected. The unsupported3turn full-observer
setup and first mature census-input failure both close/restored exit0; neither
is a native crash. The new runner rejects unsupported endpoints before launch.
No upstream PR. GPP, trade, future specialists, later Services and broader natural
late-game outcome calibration remain explicit work.
[Implementation, architecture and results](../research/mods/csc-ai-native-valuation-20261115.md),
[compact comparison and native excerpts](../research/mods/csc-ai-native-valuation-20261115.json).

## AI-C192 — Calibrated bids produce23 good foundations and purchased-site follow-through in fresh Online250

15 November2026, mainCSC de174092/CE2d200ef, XP2092abfbb. SmallContinents,
map21951115/game32151115, stockAI with CL/R2/Suk. All23 foundations (13B/10T)
have Base and a prospective local-Mill rating of+3+, ten+4+, five both classes.
63/63 native Quarter comparisons match published values/version/write, and all
23 foundations have recorded native choices. Native purchases at25/28 are
followed by Tailors foundations at37/67, exercising1.5/1.6 beyond nomination.

At250:22 completed Quarters,21 working Base suppliers,19 completed mapped
customers,20 working Stage2 producers, eight Storekeeper properties and two
Sacristans. Native attachment/growth audit2–249 confirms793 chain-turns across
seven sources; four exceed100 turns, and several resume after lapses. No Tailors
has an adjacent Harbor, leaving Dockmaster/customer layout open. Twelve material
loss events are ten pillages, one ownership loss and one removed Cattle with
another Base remaining. No loss row reports a district replacing the material.

Ten milestone censuses verify, native exit0/preferences restore pass, and the
passive hooks finish with zero faults/buffered records. The extra endpoint fact
diagnostic rejects a legitimate zero-output city, preventing the final wrapper
and explicit save. Raw outcome data and natural250 autosave are preserved; the
diagnostic guard is fixed offline with13 preflight/observation checks passing.
The initial different seed ends first on a missing100 checkpoint, then after
reload on observer elimination108; both partial sessions close/restore and stay
separate. No new game is needed to recover the completed result.

[Outcome, comparison and next priorities](../research/mods/csc-ai-calibrated-continents-20261115.md),
[compact measurements and identities](../research/mods/csc-ai-calibrated-continents-20261115.json).

## AI-C193 — Innkeeper scarcity exposes post-foundation customer-layout coverage

16 November2026, existing records of map21951115/game32151115 and frozen CSC
de174092. There are two unpillaged Innkeeper buildings at250, supplied by one
Bakery at1970 through Markets on Hubs2044/1895. Ten Bakeries function, but only
one of13 Bakers has adjacent Commercial Hubs, while22 Hubs are founded overall.
Adjacent Markets already exist, so co-location is the immediate observed gate.

Frozen `QuarterBids` excludes `quarter_exists` scopes; `CustomerOffers` draws
additional16–48utility layout offers from prospective Quarter entries. Existing
Quarters therefore lose that extra customer adapter. **Correction later16 November:**
all-stage SQL edges were intended, but the loaded database omits the separate
Stage3 registry and six resulting edges. Native SQL coverage/strength is now the
first investigation, before another adapter. Targeted building
guidance selects Stage2, while the central ledger models later transactions and
explicitly omits Stage3/4 Service premiums. Next2.1 is persistent customer planning
around existing Quarters with native terrain, capacity and material protection.
No live experiment or tuning change.
[Endpoint identities, counts and coverage](../research/mods/csc-ai-calibrated-continents-20261115.md#innkeeper-follow-up-16-november).


## AI-C194 — Gameplay-derived customer adjacency restores a native site preference

16 November2026, **2.1**, XP2 SHA092abfbb with identical .text to324c51e9 reference,
CE1be0545b. Frozen ordinary Continents150 has24 native partner edges. The ordinary
and population-scaled Stage3 registries require30; gameplay sales/provider tags
expand the complete graph to48. Six Stage3/replacement edges and18 City Lights
urban links were missing. The repaired SQL consumes existing definitions, dedupes
stages/directions, expands uniques and contains no authored AI customer map.

Four cold-loaded150→155 arms differ only in one Hub/Bakers rule's0/1/4/8 amount,
using the30-edge transaction repair. Each matches175 structure rows, records18
native37×54 matrices, closes/restores exit0 and has zero faults. At native150,
+1 raises adjacent riverside1379 from2818.348 to2864.047 while away1601 remains
2838.164. Native154 picks1601 with0 and1379 with1/4/8. The preferred footprint is
selected, not yet founded by155. Keep+1 pending normal-game outcomes; stronger
values add no choice benefit here. Separate final48-edge integration qualification
is recorded in the report. CC settlement/exact Wonder buyers remain explicit
separate consumers. This corrects AI-C193's initial all-stage SQL inference.

[Coverage, exact values, scopes and corrections](../research/mods/csc-ai-native-customer-signal-20261116.md).


## AI-C195 — City Lights supplies loaded SQL AI preferences and economic assistance

16 November2026, **2.1**, installed Workshop2190389813, AI SQL SHA7260b4fe.
City Lights' Singleplayer configuration action loads27 AI modifiers plus urban/
rural/hybrid district and Science/Gold/Culture building preference lists. Our
last closed replay DB contains these rows and attachments. Urban-trait AI gets
Food adjacency1/2/3 (despite Production-like names); rural/hybrid AI gets Gold
adjacency from mapped improvements; rural AI gets+40% town construction. Base
Borough Gold10/15/20 offsets maintenance, their amenity penalties become human-
only, and civic gates grant AI tier2 urban buildings after matching tier1 exists.

Ordinary Borough+1 Production per adjacent district complements our private
partner signal. City Lights'32 negative rural-adjacency links target11 vanilla/
unique districts, with none targeting CSC Quarters. Installed package has no
Lua/DLL planner. These are source/loaded-definition findings; actual comparative
score contributions are unmeasured here. Hold City Lights' mod settings fixed
when comparing CSC tuning and empire output. No game or tuning change.

[Mechanisms, source locations, queries and CSC implications](../research/mods/city-lights-ai-placement-20261116.md).


## AI-C196 — Customer-first planning reverses gameplay edges to material-backed layouts

16 November2026, **2.1**, implemented/offline-qualified in main CSC. Reverse the
SQL-generated native partner graph to generic Quarter Base/Spec classes. A
customer's current legal footprint needs a distinct feasible adjacent Quarter
site and that Quarter's actual adjacent suppliers; straight and triangular
layouts qualify. Quarter research/population may arrive later. No current winning
Quarter bid is required. The improvement catalogue now covers all loaded resource
mappings, with actual supply filtered by the caller's material classes.

Each supplier city/Quarter type contributes8–16 utility once, with32 total cap
agreed by Henno. Shared materials can support several groups; an exact at-most64-
state matching requires distinct Quarter footprints. Keep the best measured
ordinary customer adjacency; omit private yield and unknown alternatives.
Existing native SQL handles built supplier city/type links. This replaces the
old16–48 Quarter-bid-derived customer offers, without adding forecast income.

Actual-module tests cover generic/modded definitions, geometry, suppliers,
eligibility, cache freshness and conflicts;40 small matching cases agree with
exhaustive enumeration. Reverse index reproduces48 loaded links and16 after
synthetic CL-definition removal. No new live run or native acceptance is claimed.
Proposal/component/work logs join the existing CE customer receipt path; that
and subsequent foundations/chains are the next measurement.

[Implementation, diagnostics and limits](../research/mods/csc-ai-customer-first-planning-20261116.md).


## AI-C197 — Customer guidance lands; coastal Tailors expose a joint-footprint gap

16 November2026, **1.4/1.6/1.8,2.1**, stock AI, Small Continents Online250,
CL/R2/Suk, seeds22051116/32251116. Main policy19e29a42; CE2d200ef binary
SHA1be0545b; XP2 SHA092abfbb (full identities in report).21 foundations14B/7T
all have Base/+3+; six have both classes;88/88 native Quarter-best observations
match published bids.22 completed held at250 includes a captured Base-less
Tailors. Native Storekeeper audit records879 chain-turns/nine sources; census
active-property markers8 Storekeepers/2 Innkeepers/2 Sacristans, no Dockmaster
or Stage4. Hidden buildings persist through lapses and must not substitute for
active counts.

AI-C196's route has2481 receipt windows with writes,108 with site wins.21
customer/provider foundations use previously offered targets;13 have a positive
receipt write at their recorded native-choice turn. Windows repeat candidates;
these numbers describe different steps, not thousands of constructed districts.
A fresh seed is not a matched estimate of the new adapter's causal effect.

Read-only endpoint reloads (269 structural rows/zero elapsed turns) find11 of21
Tailors Base deposits near sea via a land Quarter footprint, nine owned by AI.
Owned open coast candidates at Dumbarton434 and Selkirk271 rate+1, below minimum2.
Dumbarton's actual Harbor433 option recognizes Tailors434/Base1 but receives0
preference: ordinary Gold0 loses to best3. Selkirk has unowned water/full current
capacity. Shaat513 is a lake, correcting the initial broad coastal update.

Only one of the seven AI-founded Tailors is coastal: Pasargadae2244 on35.
It has improved Flax/working Workshop; Ray Harbor2319 (48) and own Harbor2171
(67) are both two tiles away. Fishing Town2245 (54) occupies adjacent water;
other adjacent water2318 belongs to Ray. Thus absent Dockmaster is a spatial
customer connection problem even with working producer/materials. Existing SQL
private adjacency is loaded; it does not reserve a specific Harbor footprint.
The full historical losing Harbor matrix is absent, so no unique numerical
cause is assigned to those Harbor selections. Next2.1 is coherent joint plans
around existing Quarters, with Harbor-specific access and measured opportunity
cost. Do not fix this case by merely increasing Lighthouse bids.

All ten censuses verify; full game and three surveys close/restored exit0.
No gameplay changes during analysis. [Results, compact data and provenance](../research/mods/csc-ai-customer-first-continents-20261116.md).


## AI-C198 — Narrow Harbor/Tailors siting policy retains economic and adjacency guards

16 November2026, **1.2/1.4/2.1**, implemented/offline-qualified in main CSC.
Tailors +1 is admitted only beside a completed owned Harbor, including loaded
unique replacements. Both initial geometry and final economic screens, plus
continuity grace, consume the same physical fact. Base supply, positive net
economics and material protection remain mandatory. A +1 admitted site uses the
minimum siting band and ordinary weak-site cap, keeping actual adjacency/income.

Harbor-first guidance for a concrete Tailors/material arrangement gains8 utility,
raising one supplier city/type contribution8–16→16–24 while retaining32 total cap.
The ordinary-adjacency gate still rejects0 versus3 (also2 versus3); other customer
links are unchanged. Gameplay-derived mappings/tags and loaded replacement rows
supply the facts, without another authored interaction list. No new Service income
is added; broader prospective Service valuation is queued as roadmap14.3.

95 economy/Lua51 tests pass, including real reverse facts/unique Harbor,
initial→final publication, caps, missing customers/Base and protection. No new
live game, native qualification or gameplay/DLL/SQL change. The completed250
result in AI-C197 predates this policy. [Mechanism and checks](../research/mods/csc-ai-dockmaster-siting-20261116.md).


## AI-C199 — Built-Quarter Hub opportunities lack the extra future-layout preference

**16 November follow-up:** AI-C201 records the losing cells and live adjacency.
Aberdeen is a legal Gold2 tie; Napata's alternative is Gold1 in the replay,
correcting the retrospective Gold2 reconstruction below.

16 November2026, **2.1**, original customer-first Continents250 stock AI1–5,
CL/R2/Suk, policy19e29a42, CE2d200ef/XP2 SHA092abfbb. Recorded data only; Henno
keeps Civ/FireTuner open. No connection to that session, replay or policy change.

19 Hub foundations include three touching completed Quarters, six without any
completed owned Quarter within possible city radius, and ten nonadjacent despite
one in reach. The audit joins raw all-player district history to native-choice
turns, same-turn Quarter ownership/protection records and the endpoint map.
Two cities have plausible additional matching-Gold footprints: Aberdeen788 beside
Bakers789 (complete109, Hub choice110); Napata1751 beside Bakers1826 (complete45,
Hub choice122). Both are recorded owned/unprotected at the relevant publication.
Their ordinary base Gold reconstructs to2, matching the selected Hubs' foundation
Gold2, after including native minor/river rules and CL rural penalties.

No additional Lua Hub offer occurs in109–111 or121–123. Generated native SQL
contains its +1 private-yield edge; customer-first Lua excludes an already-built
supplier city/type and offers speculative empty Quarter footprints instead.
Thus built-supplier co-location has no additional Lua preference. Winning native
utilities1607.188/1817.723 are recorded; losing cells/cost components are absent.
Counterfactual native eligibility and full adjacency modifiers need a later replay,
so these are credible geometric/ordinary-yield opportunities, not measured wins.
Aberdeen788 becomes Tailors187/188; consuming that footprint has a real trade-off.

CL `COREX_Core.sql` attaches−1 Gold per adjacent rural type to Commercial Hub
and Harbor, while Boroughs add positive Gold. Its SHA13b976b1 matches the run's
pinned source. AI-C195's absence of rural penalties on CSC Quarters remains true;
these customer districts are affected.52 archived native neighbor paths validate
the offline geometry. Next2.1 is existing-Quarter customer support and footprint
coordination, with local native-cell comparison before another premium.
[Cases, reconstruction scope and data](../research/mods/csc-ai-commercial-hub-audit-20261116.md).

## AI-C200 — Population building transactions share a gameplay-owned catalogue

16 November2026, roadmap1.4/2.1. Headers/legs for Bakery–Market, Tailor–Market/
Temple and Café/Fashion House population venues (including LGD and three Wonders)
now generate compatibility metadata and native payout arguments. The generic
Stage4 scanner and central AI population ledger read those definitions. Existing
source/customer gates, property/modifier IDs, Q8 aggregate rounding and per-venue
Stage4 floors are preserved against the captured QAed source, which already had
the earlier0.101/Q8 precision change.

288 offline worlds and four selected graph comparisons match. A zero-turn native
250 replay matches42,210 city/center property/bit values across67 cities, including
active Stage3/4 transactions;269 structural rows match, exit0/restored. Astra
independently reproduces the four SQLite graph hashes/counts and reviews the
slice. Missing/mismatched native bindings and unsupported shapes are rejected.
The AI fixes Stage3/Wonder venue omissions and reads actual population legs/gates;
Quarter/other-district placement economics exclude prospective Services.

Scope: authoritative population transactions, not the complete ordinary economy.
Fixed/local exchanges, material attachments, observed trade/staffing, joint
multi-Quarter customer valuation and native overlap remain open. No new live
customer residual or SQL strength increase. [Change list, evidence and manual
QA](../research/mods/csc-population-transaction-catalogue-20261116.md).

## AI-C201 — Native customer SQL lands, while site costs and shared building totals still matter

16 November2026, roadmap2.1, original stock-AI/CL/R2/Suk Continents checkpoint100,
unchanged policy19e29a42 and CE2d200ef/XP2 SHA092abfbb. Passive100→125 replay captures
20 targeted matrices. Aberdeen110 Hub936 wins1607.188 utility versus1559.359 at788;
both sites are owned/legal/Gold2, with private adjacency1 at788. Its intrinsic
advantage is outweighed by native site costs. Napata122 Hub2121 beats1751 by5.063
utility; live1751 adjacency isGold1, correcting AI-C199's inferredGold2 tie.

Native CalculateDistrictValues3dfee0 reinspection and first-row Market/Bank/
Stock cache captures confirm a shared city/district building subtotal, rather
than an independent supply-chain forecast per site. Generic native building
valuation has dynamic-yield and compiled-modifier channels; CSC overlap still
requires component attribution before publishing a residual. The partial
customer-building model is diagnostic only. Replay closes/restores exit0;
failed helper-compatibility attempts stop before advancing100 and also restore.
[Scores, native scope and artifacts](../research/mods/csc-ai-customer-transactions-native-20261116.md).

## AI-C202 — Fixed building transactions own their native and model terms

16 November2026, roadmap1.4/2.1. Nine external/local relationships generate the
existing native payouts and finite gates. Gold companions append legs; shared
native identities require consistent terms. The model reads actual amounts and
separates payout recipient from enabling investment. Native correctedfixed250-02
matches all10,954 CSC effect rows and137 fixed rows, with67-city population
refresh parity. No intended gameplay changes. Initial shared-parent REPLACE
cascade was fixed with stable writes and enforced-FK regressions.
[Migration, checks and QA cases](../research/mods/csc-fixed-transaction-catalogue-20261116.md).

## AI-C203 — Directional material terms and damage/recovery are qualified

16 November2026, roadmap1.4/2.2. Five gameplay-owned relationships/45 Gold+M&C legs
generate native arguments and actual input-host metadata. Inputs use registered
hosts; plot returns use their separate native selector. M&C inputs2/3 and return
increments1/2 remain distinct. Working-city identity and an observed worker gate
modelled plot income. Native material250-01 matches all10,954 effect rows and
processes22 real chains in isolated current Facts/Model. Offline tests cover late
CL/R2 hosts, unregistered return-only hosts, Gold off and Industry.

The first lifecycle fixtures reveal an initialization defect in our diagnostic
ownership grant. WorldBuilder does not create the normal native PlotYields
recipient, so a correct parent attachment can have a child with no payout target.
The corrected fixture uses already-owned city land. Thirty observations qualify
supplier/producer/district damage and recovery against native subjects and live
city yield. A cached UI building yield can lag both removal and restoration;
the input root itself responds correctly. Intact building-owned plot returns can
survive district-only damage. Protection now consumes these actual suppliers.
Final material250-02 verifies the current reader on22 chains/32 suppliers with
27 input and52 worked-return streams; the full native graph remains unchanged.
[Evidence and correction](../research/mods/csc-material-transaction-catalogue-20261116.md).

## AI-C204 — Joint customer value shares physical investments and payout rounding

16 November2026, G3/roadmap1.4/2.1/2.2. The pure evaluator uses one owner/city
queue and building identity across all supplied chains. Global customer choices
preserve automatic links; pooled population targets round once. Minimal and
all-enabled seeds admit jointly profitable investments. Eleven focused cases
cover the shared-cost and deleted-edge defects found by Astra, owner collisions,
contradictory facts and budget behavior. Live candidate-world/route construction
and native residual remain open.
[Evaluator and remaining integration](../research/mods/csc-joint-customer-ledger-20261116.md).

## AI-C205 — Ordinary specialist value uses observed workers and native rates

16 November2026, G3. Facts selects ordinary Stage2/3/4 citizen-yield rows and
observed workers/receiving city. Slots create no workers, Service rows stay
excluded, and intrinsic Tailor Gold survives transaction Gold off. Native code
sums physical building citizen rates separately from unpillaged slot capacity;
present/pillaged rows must not be added again as future repair income. Five
actual-SQL regressions and mature staffing250-01 pass:28 workers/30 ordinary
streams, original10,954 native graph rows and67-city population refresh unchanged,
session closed/restored. G3 route/world integration remains open.
[Native path and checks](../research/mods/csc-observed-specialists-20261116.md).

## AI-C206 — Early supplier scoring can win the next improvement slot

21 November 2026, roadmap 3.1. In the first ordinary Fractal pair, both
arms initially assigned a Builder to Knossos's supplier Farm on turn 55.
The task reopened on 57. The control picked a Mine at 81 utility, and the
early-preparation treatment picked the Farm at 93. The fallback Builder
contract carried those values. The mapped Farm completed four turns sooner
under treatment. The competing Mine completed on 64 in control and had no
completion in treatment through 250. In the completed pair, treatment
supplied 8/11 Base deadline cases and one eligible Specialty case. Control
supplied 5/11 Base cases and had no unsupplied eligible Specialty case.
[Native choice, work and competing job](../research/mods/csc-ai-supplier-preparation-20261121.md#first-ordinary-fractal-treatment-earliest-changed-decision).

## AI-C207 — First-supplier guidance can swap Base and Specialty job order

21 November 2026, roadmap 3.1. In the second ordinary Fractal pair,
Chalkidiki's first differing improvement reservation came on turn 79.
The control picked and finished a Tomato Plantation at 113 utility.
The treatment picked and finished a Cattle Pasture at 121 after CSC
published a 2,452 Q8 preparation offer on that exact plot. Both plots
serve the same Bakers Quarter. The control finished the Pasture on 87
after a failed attempt and another Builder request. The Plantation was
still missing at the treatment's turn-250 census. The second pair ended
with 5/8 Base deadline successes in control and 4/9 in treatment.
Control had one Specialty buyer that needed work and met its deadline.
The treatment had zero such Specialty cases. This case identifies the
trade-off between the two jobs and the timing of actual completion.
[Native reservation and material trace](../research/mods/csc-ai-supplier-preparation-20261121.md#second-fractal-treatment-first-changed-improvement-reservation).

## AI-C208 — A later producer bid moved Angkor Wat's Café ahead of a district project

21 November 2026, roadmap 10.2. Both arms reloaded the same Fractal turn-150
save under Steam GameCore 26595377. Native production compared the offered
Café and applied 16,384 Q8 to its 98,551 Q8 score in one comparison.
Angkor Wat finished the same Trader in both arms. The treatment then put
production into the Café on turn 158 and the Theater Square project on turn
162. The control put production into the project first and reached the Café
four turns later. The Café was complete only in treatment at the turn-165
census, with working Flax and Berries adjacent to the Bakers Quarter.
[Matched logs and supplier state](../research/mods/csc-ai-stage-investments-20261121.md#fractal-checkpoint-from-turn-150-to-165).
