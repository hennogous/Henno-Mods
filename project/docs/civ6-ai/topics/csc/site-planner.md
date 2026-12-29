# Explainable Quarter site planning

**16 November Dockmaster adjustment:** Tailors +1 may bid beside a completed
owned Harbor. The shared facts carry the Harbor plot to initial/final/grace
admission; real income stays unchanged and the minimum preference/weak cap apply.
Harbor-first material preference becomes16–24 per supplier city/type, total32,
while the best ordinary-adjacency gate stays strict. Broader prospective Service
value is roadmap14.3.95 economy/Lua tests pass; no new live run.
[Details](../../../research/mods/csc-ai-dockmaster-siting-20261116.md).

**16 November customer-first addition:** reverse loaded native partner edges to
Quarter Base/Spec tags, retain concrete adjacent Quarter space (triangles count),
and preserve the customer's best ordinary adjacency. Contributions8–16 per
supplier city/Quarter type combine up to32 utility; shared materials can support
several types. This replaces Quarter-bid-dependent customer offers. Implemented
and offline-tested; native delivery/outcomes await the next ordinary run.
[Policy and verification](../../../research/mods/csc-ai-customer-first-planning-20261116.md).

**Current15 November spatial revision:** +2 minimum/+3 preferred remains;
preferences now48/144/288/432/576 at+2/+3/+4/+5/+6+, Base+Spec64 and bounded
extra-material bonuses. Concrete compatible customer footprints earn0–96
planning utility from native terrain adjacency, discounted for better city
alternatives and Quarter-footprint opportunity cost. They earn no current
adjacency or transaction income. Current legal/capacity checks govern actual
customer proposals; settlements remain unchanged.48 economy/spatial and18
integration checks pass; a fresh matched Continents250 is next.
[Implementation and protocol](../../../research/mods/csc-ai-spatial-layout-20261115.md).

**Earlier15 November policy update, superseded above:** Henno sets +2 as the minimum and +3 as preferred
for Bakers and Tailors. Base and profitable economics remain required; current
materials, completed customers and one applicable local Mill determine the
score. Future customer space contributes no adjacency. The complete-value
adapter gives profitable +2 sites +48 utility (+64 with Base+Spec), keeping
the existing +96/+192/+288/+384 scale at +3/+4/+5/+6+. Fractional +2→+3
interpolates +48→+96. Legacy owned/frontier fallback bands use +24 utility at
viable +2 and +48 at preferred +3 or better; the complete-value adapter replaces
those positive adjustments. The new band passes offline checks; the completed
250 used zero premium at +2. [Trace and calibration](../../../research/mods/csc-ai-adjacency-two-followthrough-20261115.md).
Dated observations below retain their old scope.

**Current implementation:** the central Quarter economy and late complete-value
adapter are live in main CSC, with current-capacity diagnostics. A short paired
replay corrects the earlier blanket gate because growth happens after publication
within the same turn: [timing evidence](../../../research/mods/csc-ai-capacity-timing-20261113.md).
The latest normal250 comparison constructs seven Quarters (five Bakers/two
Tailors), all Base/+3+, versus six previously. Three have both material classes;
all51 new-site winners consume exact bids. Storekeeper operation rises437→582
chain-turns. Capacity-aware same-city preparation and CL provider signals are
live; the first provider co-location is recorded. Actual incoming material
payouts pass a separate native test. Use [latest results](../../../research/mods/csc-ai-astra-gap-results-20261114.md),
[current architecture](../../architecture.md) and [status](../../STATUS.md).
The dated sections below preserve earlier implementation/evidence, not current
claims that late writes are diagnostic-only.

**12 November follow-up, Problems 1.2/1.4/1.8:** conservative forecasts now
exclude future/foundation customer yield and penalise viable sites below +3.
The fresh same-seed Online-speed turn-200 trial is complete and independently audited:
32 complete Quarters, 13 at +3 or better, 5 at +4 or better; 19 remain below +3.
Bakers has 4 active Stage 2 chains/287 native chain-turns (previous 6/312), Tailors 0.
All 200 publications succeed with no omissions or policy faults. This revision
lands but does not solve weak Quarter proliferation. Both early observation
failures, exact package parity, final cleanup and comparison limits are retained.
Earlier scoped capability closures keep their original meaning. The old goal
remains paused. [Full measurements and completed trial](../../../research/mods/csc-ai-quarter-adjacency-20261112.md).

**Earlier 13 November diagnostic focus, superseded by the integration above:** poor-site demand was not yet fully attributed.
Native future-building value can flatten site differences, but a recent traced
case had a large positive input and zero later uplift. At that stage main CSC published
early adjustments and the exact late building correction was diagnostic-only.
Trace the early component ledger and any later additions before increasing bids.
[Evidence and next scope](../../../research/mods/csc-ai-quarter-adjacency-20261112.md#13-november-what-currently-explains-weak-quarter-demand).


## In-mod Stage 2 integration trial

CSC now builds a turn-local view of the loaded Bakers and Tailors
Quarter sites and their working suppliers. The model takes producer
and customer types from the Stage 2 gameplay registry, expands
building and district replacements, and keeps the two Service
unlock and property rules explicit. The publication starts once per
turn for original AI majors in single-player. It refreshes live
facts and caches the static relationships. The existing Bakers
calibrations remain scoped to Bakers. Tailors use smaller initial
nomination bands while their own calibration is pending.

The CE adapters publish the selected legal owned Quarter sites,
supplier deductions and work, building preferences and supported
repair requests. A modest missing-supplier bid can also compete
while a pillaged Bakers Mill awaits native repair. A separate CE
capability temporarily hides a protected owned plot during the
ordinary joint district selector. The original selector runs once.
The hook restores the original row eligibility before the native
winner goes into preparation. It leaves district scores, stored
reservations and later queue arbitration to the game. Alternate
placement consumers and requests already under preparation still
require their own protection checks. This capability is a local
CE build under review.

With the corresponding CE package present, CSC also loads one
private adjacency step from a mapped Quarter to a Stage 2 customer
district. It includes Harbor replacements and leaves City Centers
to settlement. No private yield is added to material plots. The
archived cross-city Builder request is restored with a 10-point
Builder preference where another mod has supplied none. These are
native database inputs, with no movement or gameplay yield bonus.
Private customer adjacency still needs separate human allocation
qualification.

### Three normal-start games through turn 200

Three Small, Ancient-era, Prince games ran on Online speed with
stock AI, main CSC tuning and the local CE review package. The shared
controller started and advanced each game, gathered evidence, verified its
turn-200 save and restored the original mod preferences. No Frida,
external policy, RHAI5 or AI test action was active during play.

| Map | Map / game seeds | Bakers chains ever active | Active on turn 199 | Confirmed Bakers chain-turns | First active turn | Bakers completed / with working Base at 200 | Tailors completed / with working Base at 200 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Continents | 18461107 / 29461107 | 6 | 6 | 255 | 103 | 18 / 8 | 13 / 2 |
| Pangaea | 18461108 / 29461108 | 3 | 2 | 159 | 81 | 17 / 4 | 15 / 1 |
| Fractal | 18461109 / 29461109 | 4 | 3 | 132 | 143 | 20 / 5 | 19 / 3 |

A confirmed chain-turn requires the native Storekeeper effect audit to identify
an operating Quarter and customer on that turn. Each game has all 198
interior samples from turns 2 through 199. The turn-200 Quarter census
separately reports model state. In Pangaea it reported three active Bakers
chains at the endpoint, after the final native audit sample had confirmed two.
No Tailors Service property was active in the three games. Tailors had no
independent effect audit equivalent to the Bakers measurement.

Only one chain reached 100 cumulative active turns, with 119 on Pangaea.
An operating Bakers chain resumed after a two-turn lapse on Continents
and another after a 21-turn lapse on Fractal. These observations establish
resumption in ordinary play. The audit by itself does not identify the cause
of either interruption or which tuning input contributed to the resumption.
The earlier Continents development run on the same seed had three chains
and 116 chain-turns through turn 199. Several tuning inputs changed together
in that earlier run. A later matched baseline kept this v2 build's gameplay
and CE package and disabled its CSC tuning actions. It produced two Bakers
chains and 94 confirmed chain-turns across the three maps, compared with
13 chains and 546 chain-turns in v2.

The shared publisher completed 200 passes in each game with no reported
publication faults. CE reported 241, 165 and 206 protected selector rows
respectively, with no omissions. A row can appear repeatedly. The count
measures selector exposure and does not establish how often a placement was
prevented. Tailors' six working Base suppliers across 47 finished Quarters
make the missing supplier step a concrete follow-up. The counts alone leave
open whether the main losses are site access, development, or subsequent
loss of suppliers.

[Frozen setup, per-chain windows and evidence locations](../../../research/mods/csc-ai-integrated-stage-two-20261108.md).
[Matched baseline and v2 comparison](../../../research/mods/csc-ai-integrated-stage-two-20261108.md#matched-baseline-with-csc-tuning-disabled).
[Which completed sites received a recorded boost](../../../research/mods/csc-ai-integrated-stage-two-20261108.md#placement-boosts-and-surviving-site-quality).

## Shared Stage 2 policy on Fractal

Bakers and Tailors now use the same placement quality checks, producer and
customer rules, supplier job selection, and protection and Quarter repair
adapters. Their Stage 2 data supplies the host types, buildings and Service
unlock. Weak Quarter sites receive finite native score deductions. A legal
Harbor footprint can also receive a site bid to complete an existing Tailors
chain. Bakers still relies on existing City Centers as customer hosts.

One matched Fractal run finished with 13 Bakers Quarters versus 20 in v2.
Both ended with five working Base suppliers. Confirmed Storekeeper
operation increased from 132 to 201 chain-turns. Tailors finished 15 Quarters
versus 19 in v2, with three working Base suppliers in both runs and no
observed Dockmaster source property. Shared mechanics are in place and the
Tailors outcome still needs follow-through evidence.
[Policy, setup and Fractal results](../../../research/mods/csc-ai-shared-stage-two-fractal-20261108.md).
[Exact Harbor, building and protection receipts](../../../research/mods/csc-ai-shared-stage-two-fractal-20261108.md#exact-receipts-in-the-matched-follow-up).

In the Kőszeg follow-through, CSC's existing once-per-turn Lighthouse
offer was available when the ordinary building comparison ran. CE
applied the offer at that comparison. A city may keep forecasting the
building for several turns between ordinary comparisons. The replay
supports keeping the existing refresh cadence. [AI-C134](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c134)
[Lighthouse follow-through](../../../research/mods/csc-ai-shared-stage-two-fractal-20261108.md#lighthouse-follow-through).

The Dockmaster premium on a ready Textile Workshop bid now requires
Naval Tradition, an AI player in the Renaissance or earlier, and a
working Lighthouse on an adjacent Harbor whose city can train a
qualifying Ancient–Renaissance ship. The ship check uses the stock city queue
eligibility query. The smaller bid for the Workshop–Lighthouse
exchange still applies when the naval premium is unavailable. These
gates have offline coverage and await live validation.

## Quarter placement capability

The current increment ranks owned sites by long-term projected adjacency.
A mapped deposit with a feasible improvement qualifies even while the
improvement is locked. The projection counts Production plus Gold per turn
under the loaded rules. For example, two mapped deposits, a City Center and
one Water Mill step from two river edges give a Bakers site +4 after that
Mill is built. A Tailors site can get +4 from Sheep, Silk, two river edges
and an existing or feasible Harbor.

Siting considers sales districts from all stages and enabled City Lights
goods providers. Placed neighbors contribute through the loaded rules.
The forecast can also count one specific feasible empty footprint, even
if its district still needs research or population. The model credits one
future neighbor to avoid assuming every eligible tile will be developed.
Stage 2 Service still requires its own customer and building.

Empty future footprints now also pass actor/type rules: civilization and
inherited leader traits, direct unique replacements, exclusions, existing
district families and mutual exclusion. Missing metadata stays neutral.
Raw `CanHaveDistrict` geometry alone admitted foreign unique districts in the
saved-world survey. The preliminary filter removed invalid alternatives but
changed none of those frontier pairs' maximum forecasts; native-choice proof
and final-source live qualification remain separate. [AI-C143](../../findings.md#ai-c143)

A Quarter can receive the 48-point offer at projected adjacency of +4 or
more with both links pending. Viable sites below +4 can earn 24 points.
Readiness breaks ties. Existing finite weak-site deductions remain in use.
The separate Stage 2 customer offer requires a current native build
target. A ready existing chain can bid 40 utility points. A selected +4
Quarter plan with a ready Base can tentatively bid 16 on its projected
Stage 2 host. These prospective bids require live comparison evidence.

The frontier extension can deduct 256 utility points for covering a known
mapped material or for a known absence of Base in the adjacent own and
unowned tiles. It uses revealed radius-three candidates beside the player's
land. Fog, hidden Base types and possible supplier acquisitions keep the
absence deduction neutral. The cache stores geometry only. CE validates
the proposing city's native row before consuming each offer.
These safeguards apply to frontier sites. Owned-site treatment of supply
that could be purchased remains part of 1.5.
`CSC_AI_QUARTER_PLAN` counts sites with both links pending separately from
cities where the policy found no viable offer. The native comparison and
actual commitment need separate evidence.

The first candidate ranked readiness first, required current population
capacity for future Harbor geometry and held the bonus with both links
pending. That candidate was withdrawn during its Fractal run at the user's
request. In the matched restart, the revised policy offered a boost to a
Tailors site with both links pending. No Tailors offer reached the +4 band
in that game. The control and restart completed the same 13 Bakers and 15
Tailors on the same plots. Confirmed Storekeeper activity also matched.
This narrows the next test to a city where a viable long-term offer can
actually compete with a weaker site. [AI-C135](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c135)

The all-stage revision increased strong Bakers offers from 11 to 21 and
strong Tailors offers from zero to two across the same three saved positions.
Those surveys held the game state and legal pairs fixed. They measured CSC
offers before any native comparison. [AI-C136](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c136)

In matched Aachen replays, the wider neighbor forecast raised the
finished score of Tailors plot 1094 by 45,056 Q8 at four native comparisons.
An Encampment won each time. This shows the adjustment survived aggregation
in this case. A changed winner and placement still need a closer comparison
with a known reservation threshold. [AI-C137](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c137)

In Nicopolis, omitting only the weak-site deduction on Bakers plot 472
changed the native winner and reservation to that tile. With the deduction,
Civ chose unowned plot 398 and requested its purchase. The latter tile was
outside the owned-site scanner, so the test also exposed a coverage gap.
The penalty has a demonstrated effect on the individual choice. Reliable
avoidance of poor Quarter placements still needs frontier coverage and
foundation evidence. [AI-C138](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c138)

The existing CE interface also accepted a score deduction before Nicopolis
owned the site. The integrated frontier scan reproduced that deduction and
changed the winner to plot 401, where Civ requested a purchase. The new
site's supply, customer path and completed foundation remain to be verified.
[AI-C139](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c139)

The longer continuation retained the accepted request through turn 213.
Plot 401 was still unowned and empty on 216, with no known Base and
one remaining unrevealed neighbor. The city chose Harbor on 215.
The scoped purchase observer recorded no events; it does not explain
which upstream gate blocked acquisition. The next step traces quotes
and savings rather than increasing the Quarter's site bid. [AI-C140](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c140)

That trace found eleven positive Nicopolis quotes but insufficient
earmarked plot funds. The funds accumulated naturally, coming close
on turn 213, before the quote increased again. Actual treasury was
not captured. This diagnoses the native savings gate; the next buying
fixture needs known chain potential and actual paid acquisition. [AI-C141](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c141)

| Problem | Coverage and next proof |
| --- | --- |
| 1.1 Materials | Owned, revealed deposits and the status of their mapped improvements. Qualify working, repairable, unlocked and locked suppliers in live choices. Unowned supply needs 1.5. |
| 1.2 Neighbors | Existing mapped customers across stages and enabled goods providers, plus one feasible future footprint. Qualify the actual site choice separately from the Stage 2 customer and Service gates. |
| 1.3 Rivers and 1.4 adjacency | Loaded Production and Gold adjacency, including the projected local Mill branch. The current bands still use projected yield. Compare pre-Mill and eventual site value in live cases before pricing the delay. |
| 1.5 Buying | Bounded positive frontier offers now reach native writes/cache reads; owned supply and an unambiguous current buyer quote are required. Nicopolis's actual bank also failed affordability. Szeged exposed tied buyers and a city-ownership reservation dependency. Fresh city→contract→attempt lineage is verified; execution-time buyer binding, payment/foundation and the separate supplier route remain open. |
| 1.6 Follow-through | Native UI build targets supply immediate legality. Track fresh comparisons, retained requests, reservation, foundation and completion independently. |
| 1.7 Defer | Track whether the city leaves the Quarter uncommitted when every site is weak, then reconsider after a specific new opportunity. Withholding a positive bid alone cannot demonstrate deferral. |
| 1.8 Discourage poor sites | Nicopolis's scoped deduction changed the native site and request. A subsequent one-tile frontier deduction reached CE, but Civ found another frontier site. The new map scan covers known material losses across frontier candidates. Qualify its native choices and resulting foundations. |

### Placement and purchase tests

1. **Owned-site match.** Replay the previous and new policies on a shared
   save with a viable site and a weaker alternative. Include a city with
   only weak or pending sites and a Tailors city with a future Harbor.
   Track legal sites at commitment, the chosen site or deferral, and eventual
   foundation and completion. Repeat on a matched normal start once the
   small cases are clear. Report strong opportunities taken and weak
   commitments separately.
2. **Quarter footprint purchase.** Start with a revealed, otherwise legal
   unowned footprint and a credible chain. Follow its district request
   through the exact purchase contract, city quotes, savings, native debit,
   ownership, reservation and placement. The cheapest eligible buying city
   may differ from the proposing city. Verify the Quarter remains legal after
   acquisition. Use Aachen's recorded request as a lead and already-owned
   and foreign-owned sites as controls.
3. **Supplier purchase.** Hold the Quarter footprint owned and put its only
   usable Base just outside the border. Follow the deposit through the city's
   frontier-resource ranking, cached target, quote, spending and eventual
   improvement. Include a competing resource and a case where the cached
   candidate fails the quote or savings check. The inspected native pass
   considers one cached resource candidate per city.
4. **Treasury and subsidy.** Separate target selection, earmarked plot
   savings, slush funds and actual treasury Gold. Observe an affordable
   purchase and a case blocked at each funds check, then see whether the AI
   saves enough under normal play. Establish an own-funds route first.
   If a worthy plan is repeatedly blocked by an actual Gold shortfall,
   compare a capped, player-facing shortfall subsidy against that route.
   Keep native legality and debit, and record own Gold, subsidy, ownership
   and placement separately. High adjacency is a screening signal alongside
   the credible supply/customer path and the quoted cost.

[Native purchase routes and savings checks](https://github.com/hennogous/civ6-ai/blob/main/references/engine/district-choice.md#buying-a-future-site).

## Earlier offline placement model

The fresh planner starts with an offline investment review. Its first Tailors
profile evaluates **44 copied historical cases**, with separate yield, cost,
timing, supply and customer explanations. It imports no retired tuning policy
and sends no native incentive. [AI-C048](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c048)

Read the [first review and actual case tables](../../../research/mods/csc-ai-site-evaluator-20261103.md).
Use the [interactive comparison](https://hennogous.github.io/civsupplychains/ai/static/site-planner-review.html)
to change horizon, yield emphasis and reference construction costs on desktop or phone.
The [roadmap](../../roadmap.md) remains the current development plan; the
[objectives](../../../integrations/csc-ai-objectives.md) govern what counts as success.

## Stage 2 decision replay

The first Stage 2 replay reads the active material, producer and customer
registries from a copied gameplay database. The Bakers sequence covers site
preference, the eligible Mill, an adjacent Granary, exact Base improvement or
repair work, and the Feudalism goal when the remaining Storekeeper gates are
ready. The output distinguishes the last viable deposit from the last working
supplier and flags distinct jobs with known unmet Builder capacity. It includes
Specialty deposits in the protection ledger.

Synthetic state transitions exercise the sequence. The local gameplay database
verifies both Bakers and Tailors definitions, including Lighthouse and Naval
Tradition. Replaying the copied Kerma Tailors observation identifies its last
Flax and Silk suppliers and keeps its Amphitheater outside the Stage 2 customer
set. Proposal bands and protection flags are diagnostic outputs. A native
adapter still needs live facts, scale calibration and proof of the resulting
choice, assignment and completion. [Replay input and test commands](../../../../tools/ai_site_planner/README.md#stage-2-decision-replay).

## What can be reviewed now

| Comparison | Current treatment |
|---|---|
| Build at a captured new site | Compare valid producer bundles with defer |
| Develop an existing Quarter | Subtract retaining present benefits and sunk construction |
| Working versus unimproved material | Separate district adjacency from actual producer supply |
| Working versus unworked material tile | Supply can work; tile income needs citizen-working evidence |
| Existing customer versus missing building | Separate flat adjacency and building transactions |
| Future customer | A specific captured footprint with priced, timed conditional development |
| Future material improvement | An owned mapped footprint with explicit work cost, timing and conflict assessment |
| Repair or unfinished construction | Require repair/remaining-work inputs; do not make them free |

The model enumerates Workshop, Tailor and Fashion House bundles. Fashion House
requires Workshop, so Workshop+Fashion does not automatically pay for Tailor.
Ordinary sales remain distinct from Service supply gates.

## A concrete sensitivity result

The copied Kerma Quarter has functioning Base and Specialty supply, Workshop
and Tailor, and an adjacent Amphitheater. In the default reference-cost scenario,
Fashion House is ready after six turns. Over the remaining 74 of an 80-turn
horizon, its modeled incremental ledger is:

| Component | Modeled total |
|---|---:|
| Production |+148|
| Gold after additional maintenance |−74|
| Culture |+222|
| New construction |250 Production|

With review weights P1/G0.5/C1 this yields 83 assumed utility. At 40 turns the
model prefers retain; at 80 it favours reviewing Fashion House; at 1.5× unquoted
construction costs it returns to retain. This is a forecast under assumptions,
not an observed AI decision or measured profit.

The six captured new sites are tied on quantified present CSC relationships.
Three are near Dyes belonging to somebody else; no site has owned mapped supply.
One river edge does not meet Tailors' two-edge Production step. Future customer
spaces differ, but potential is not completed customers or immediate permission.

## What the first score does not establish

The score is **partial review utility**, never native Q8. Service values,
specialists, exports, growth/amenities, actual queue delays, alternative land
uses and empire priorities still need fuller valuation. Missing positive and
negative terms prevent treating the score as a bound on economic benefit.

Current and conditional effects remain labelled. The Base-supply planning
ambition is reported independently: positive conditional cashflow does not
qualify a new site without a credible Base path. Every output remains
non-deployable. Ordinary adjacency and costs already overlap native valuation;
feeding the whole review score into the extension would double-count them.

The copied worlds include earlier treatments. Comparisons stay within their
world/player/city identities. The Sydney native bridge result is not turned
into a site-quality case by joining another world's material catalogue.

## Simple full-adjacency policy

Henno separately requested a simpler first native policy: promote Bakers/Tailors
sites with at least +4 combined Production/Gold adjacency. Include every designed
adjacency source, including rivers and the appropriate first Bakers Mill before
it exists. This is a priority rule, not the offline investment utility above.
The [policy implementation and Online100 test](../../../research/mods/csc-ai-adjacency-policy-20261103.md)
record its mechanics, native bridge, interruption/recovery and observed results.
The Online100 game recorded52 native adjustments with no errors. All7 promoted
Bakers sites founded and completed;23 other Quarters founded below4 in their
preceding scans. No Tailors site qualified in this world. The machine interruption
and recovery are retained in the evidence, not treated as uninterrupted parity.
This is placement follow-through, not causal or economic-benefit proof. [AI-C049](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c049)
The richer investment evaluator remains available for later refinement.

The scanner now lives in the main CSC `Lua_UI/AI` folder with the late
correction library. It reads current material deposits and customer districts,
Tailors river-edge bonuses, and the prospective Water or Wind Mill for Bakers.
The experimental CE package can still copy this scanner for historical CSC
builds. The scanner measures adjacency for eligible owned plots. The +4 rule
turns that measure into an experimental priority.

## Customer geography and readiness

For effects that require adjacency, first establish that the customer's
district occupies a neighboring tile or has a specific legal neighboring
site. Then value the relationship according to its actual state.

| Customer state | Forecast treatment |
| --- | --- |
| Functioning building in an adjacent qualifying district | Use the actual recipient and population. The stream starts when both sides can operate. |
| Adjacent qualifying district with a missing, unfinished or pillaged building | Treat the benefit as conditional on the building's unlock, remaining cost and delay. |
| Specific legal neighboring site for a future customer district | Price the district and then its building. Compare competing uses of the footprint and avoid counting several alternatives on the same tile. |
| No qualifying adjacent district or credible legal site | Adjacency-dependent customer value is zero for that branch. |

The offline Tailors planner has conditional branches for captured future
customer footprints. The live adjacency scanner uses current districts. The
first late correction concerns internal Bakers Mill eligibility and local
building returns. Future customer additions need their own native calibration.
[Late placement and calibration](../../../research/mods/csc-ai-late-placement-20261105.md)

Keep an effect ledger across both stages. The early +4 experiment already uses
the prospective Bakers Mill to decide which site to promote. Its priority does
not give us the Mill's separate Q8 price. A calibrated policy needs to account
for that overlap before combining site guidance with a late adjustment.

## Discouraging weak sites

The [soft-penalty extension](../../../research/mods/csc-ai-placement-penalties-20261103.md)
keeps that good-site promotion and subtracts a graded priority from every observed
sub-4 Bakers/Tailors pair:65,536 Q8 per missing point, capped262,144. Multiple
district/tile entries can now share a city. These are experimental priorities,
not calibrated yield prices. Native negative scores can still win, and crossing
zero also removes the later future-building uplift. No unconditional poor-site
ban is added. The recovered Online100 game founded ten promoted Quarters and
four below-4 Quarters (12 total completions), with13,881 deductions,75 additions
and zero native errors in completed windows. The positive-only pilot had23
below-4 foundations; this is descriptive, not a matched causal comparison. [AI-C050](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c050)

The exceptions identify two different gaps. The Hague and Pokrovka entered native
requests before their sites first appeared in the scanner; later negative values
did not retract the retained requests. Delhi and Majapahit remained positive
after deduction and won with much larger final cached values after downstream
native valuation. The next placement refinement should cover candidates before
request admission and use a [native-versus-CSC component ledger](https://github.com/hennogous/civ6-ai/blob/main/references/engine/district-score-anatomy.md)
before deciding on final-aggregate changes. Simply raising a late subtraction
would not solve both problems. The report preserves
the controller interruption, exact scanner-fact recovery comparison and all four
case traces. No empire-benefit or release-readiness claim follows from this test.

## Next decision

**Bakers component result:** a scoped read-only archived80→81 observation now
attributes the dominant weak-site uplift to generated Mill adjacency encoding
bits. The Wind Mill contributes over99.8% of each admitted building sum; the
native interpreter credits all ten magnitudes without their gameplay owner
property gates. The remaining building benefits are much smaller and are not
all individually attributed. [AI-C053](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c053) See the
[component report](../../../research/mods/csc-ai-bakers-forecast-components-20261104.md).
The immediate model task is a targeted forecast correction, not a stronger
blanket site penalty. No correction or new policy was installed by that study.

The [range/simplification follow-up](../../../research/mods/csc-ai-adjacency-simplification-20261104.md)
initially recommended a small Mill-specific source representation: one
Wind +1 switch and three Water unit steps.317 actual shared-Lua count cases
preserve current numerical payouts; no replacement was installed at that stage. Smaller bounds
contain phantom magnitude but do not restore omitted gates. Both Mills share
the leak; forecast readiness and native mutual canonicalization explain their
different reported values and admission. [AI-C054](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c054) [AI-C055](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c055)

**Later4 November implementation:** the recommended one/three unit steps are
now in source, with explicit CITY scope and functioning local-Mill eligibility.
The old player-wide behavior came from CSC omitting MAB's scope override. The
focused actual SQL/Lua checks cover the new graph and scanner; generic rules and
the v2 policy weights are unchanged. At that stage no installation or native game
check was performed, per Henno's offline-only choice. The earlier317-case study remains
historical proposal evidence. [Implementation](../../../research/mods/csc-ai-local-mill-unit-steps-20261104.md). [AI-C056](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c056)

**4 November carrier checkpoint:** The
[CE fork parity port](../../../research/mods/csc-ce-policy-parity-20261104.md)
completed Online100 with the same v2 policy and full native diagnostics.
CSC Lua/SQL now has a qualified development path through a CE dependency;
stock CE still lacks the API and upstream release remains separate. [AI-C052](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c052)
This clears the development-carrier prerequisite for later model work; it does
not establish the economic quality of the current rule or authorize another game.

**5 November supported-build checkpoint:** the API-only develop port passes
MSVC Release/x64 and a separate Online100/context/save/reload regression, with
101 matching plans, both adjustment signs and all four diagnostic families.
The isolated CSC copy includes the reviewed local-Mill unit steps. That is
carrier qualification, not an isolated native Mill yield/forecast comparison or
evidence of better economic outcomes. All preferences and earlier development
packages were restored; human CSC/stock CE remained unchanged.
[Qualification](../../../research/mods/csc-ce-develop-port-20261105.md). [AI-C052](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c052) [AI-C056](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c056)

**5 November isolated Mill/building checkpoint:**20 native payout/locality cases
pass, while direct Quarter repair retains a failed native Production assertion
through another turn and exact reload. The smaller roots execute without the
retired weighted roots, but candidate geometry is still absent from the building
forecast. The complete19-building ledger identifies amenities, double-counted
alternative Mill recipients, absent-Wonder GPP and missing material/Service/tourism
channels. Raw district sums and propagated construction vectors reconcile
separately. No policy weights or CE API changed. Normal queued repair later
fails to recover the affected checkpoint at turn4; this is not yet a pristine
ordinary-pillage reproduction. Activation/invalidation and one measured forecast
correction remain separate questions.
[Combined results](../../../research/mods/csc-ai-mill-building-study-20261105.md).
[AI-C058](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c058) [AI-C059](https://github.com/hennogous/civsupplychains/blob/main/project/docs/civ6-ai/findings.md#ai-c059) [AI-N074](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n074)

Review the assumptions and case explanations. Extend profiles to Bakers and
later Quarters, and gather only missing facts that could change a choice:
unlocks/costs, worked tiles, future customer permission, Services and competing
opportunities. Then derive the **additional** CSC value the native scorer does
not already represent, and test a genuine site choice through the existing
bridge and shared controller.
