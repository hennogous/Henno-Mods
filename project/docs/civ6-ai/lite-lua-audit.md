# What Lua can do for AI Lite

12 December 2026 · Problems 1–15 · Windows Gathering Storm · Workshop 3840533557

**Use Lua to see what the city actually started, then keep the forecast
on the most valuable legal next step.** The most promising additional
inputs are progress on paused orders, the exact tile a customer would
consume, and the difference between a damaged supply chain and one the
city still needs to build. Existing private yields and native strategy
preferences give Lite ways to act on those observations.

## What changed the priority

I grouped the completed three-seed games by player, Quarter plot and
adjacent Stage 3 Service customer plot. The census runs every 25 turns
from T75 to T250. This counts distinct layouts seen at least once.
It includes ownership changes as separate player histories. A Market
next to Tailors is a trade, while Sacristan needs a Temple.

| Best state observed together | Standalone lifecycle1 | RHAI5 closeTrade | RHAI5 lifecycle1 |
| --- | ---: | ---: | ---: |
| Working districts, Base and both buildings | 10 | 21 | 15 |
| Working districts and Base, missing a building | 4 | 10 | 12 |
| Working districts, Base present but never working together | 1 | 4 | 0 |
| Working districts, no owned Base when both worked | 10 | 17 | 18 |
| Never saw both districts working together | 6 | 18 | 15 |
| **All observed pairs** | **31** | **70** | **60** |

Across the three columns, **34 of the 45** pairs in the no-Base row
had a recorded last-deposit loss. In **12** cases a Commercial Hub
occupied the deposit at the loss (3 standalone, 4 earlier Workshop,
5 shared Workshop). In two more, a Wonder took the supplier tile and a
Hub later occupied it. Joining on the final footprint alone would have
blamed those two on the customer. That makes a safe alternate site a
higher priority than increasing every building forecast. A complete
physical pair still needs its Service unlock. Turn-by-turn Service
readings remain the output measure.

## When the Hub consumes its own supplier

Eight of the twelve losses have a direct RHAI5 site-selection record
(`RH_m028`, K243). Seven received six extra score points for reaching
at least four adjacency. Five sat exactly at four and covered a working
Farm. Those five observations comprise Hamar, Stirling on 101226097,
Kerma and Toledo in two versions of the same game. Reducing the private
adjacency by one could also take away that six-point award.

The `exchange5` candidate tests that idea in both Lite profiles. When a
normal guard fails, look for an owned, resource-free alternative beside
the same Quarter. Allow a loss of at most one ordinary adjacency point
across the six yields to save the last Base deposit. Only apply the
existing private −1 terrain rule if it leaves that alternative untouched.
Any other affected sites must be strictly worse than both choices. Skip
the fallback when the customer already has an active placement clue.
This changes the AI forecast only.

### Scone exposed the limit of one terrain clue

The original standalone 51226097 game lost the last Flax beside Bakers
to a Commercial Hub. On the T125 save (`6b10a108e28d`), `exchange4` and
`exchange5` both built toward a Diplomatic Quarter instead and kept the
Flax through T140. Both logged 105 Service turns. Neither submitted the
Hub in this window. Elsewhere, the new rule activated for a Theater
Square in Kristiansand on T127 with an alternative costing one point.

The Scone Hub previews show why the existing safeguard skipped the site.
After Bakers completed, plot 3017 had +3 Gold and one private adjacency.
The best owned alternative still adjacent to Bakers had +1 Gold. Two
other river sites had +2 Gold but were farther away. All three river
sites had five Tundra neighbors. A simple Tundra deduction also weakens
both safe choices.

On the same T125 save with identical SQL, `guardExact` delivered −1
in the separate customer-site yield on 3017 at T128–129. Every other
site stayed at zero. The native weight is six. `guardOff` left all
17 sites at zero. On T130 the solver tried to promote Hub 3016, missed,
and withdrew the deduction. When Civ submitted the Hub at 563 on T135,
Flax had +3 Gold, the standing +1 and no deduction. Neither arm founded
the Hub by T140. Both retained the deposit and earned 105 Service turns.

`exchange18` rechecks a previous signed bundle after a failed positive
search on that same district. Its rules must still give exactly −1 on
the eligible last supplier and zero elsewhere. A second combinatorial
search is unnecessary. The five original terms passed the new Lua check
offline on all 16 recorded sets of 17 plots, including T135. Compare
the native T135 previews and Hub submission against `exchange17` on
the same save. A new customer cue, changed eligibility or another
affected site retires the deduction.

## A production check that can read the wrong item

The Workshop's RH_m028.lua checks current production and its own
progress marker first. Lines 4922–4933 then use a one-index fallback
for districts and Wonders. RH_DPL.Call passes that argument unchanged.
On the installed XP2 DLL the two progress methods read the second
explicit argument. The one-index form looks up index zero. This can
matter for paused construction that escaped the earlier checks.
The same call appears in two CSC diagnostic experiments. Keep the old
benchmark pins identifiable. Regular Lite uses a different eligibility
path. No subscribed files need changing to measure this.

The [native binding notes](https://github.com/hennogous/civ6-ai/blob/39f6f3a/references/engine/modding-controls.md#production-queue-lua-bindings-on-windows-xp2)
give the addresses and argument order. The
[replay reader](../../tools/native_ai/late_placement/observe_lite_queue.lua)
compares both call forms against UI progress on the same paused save.
On the T150 [Meroë save](lite-supplier-lifecycle.md#meroë-kept-three-services-when-broadway-lost)
the single-index call missed **11 of 11** districts and **12 of 12**
buildings with work. Passing `0, row.Index` agreed with UI progress for
all 23 and the five empty buildings. District index 23 in player 2's
city 262147 had 46 Production. The two forms returned false and true.
Both replay arms read the same initial state, counted once. The Scone
T125 survey added ten invested districts and one untouched district.
The two-argument call agreed on all eleven. The single-index call missed
all ten investments. The same comparison agreed on nine buildings with
two arguments and missed four with one. One building had incomplete
observations and is excluded. The effect on RHAI5 depends on whether
its earlier tests have already recognized the investment.

The [Stage 3 census reader](../../tools/native_ai/late_placement/lite_stage3_audit.py)
reconstructs the table and links losses to the district present when
the deposit disappeared. The three seeds are 51226097, 81226097
and 101226097. Treat games from different versions as separate observations.

## When to prepare the next building

The [production-order reader](../../tools/native_ai/late_placement/rhai5_foundation_delays.py)
matched the first selection after Quarter completion in six Workshop
games on the three seeds above. For each profile, keep the matches
with a working Base at completion. Read the selected item's own contract
in the same city and session. The [timing audit](rhai5-coexistence.md#a-faster-review-after-quarter-completion)
describes the observation window and the earlier notification test.

| First selection | closeTrade | lifecycle1 |
| --- | ---: | ---: |
| Matched completions with working Base | 75 | 77 |
| Selected on the completion turn | 75 | 77 |
| Winning contract submitted before completion | 56 | 55 |
| Median lead among those earlier contracts | 2 turns | 2 turns |
| Contract already submitted by the last Quarter selection | 39 | 29 |
| Finished within two turns of that selection | 58 | 52 |
| Lite reviewed the city during that final production stint | 25 | 26 |
| Lite reviewed during that stint by the earlier submission turn | 11 | 8 |
| Selected through Default Specialization | 19 | 20 |
| Selected a Mill or Textile Workshop | 7 | 3 |
| That producer belonged to the newly completed Quarter | 6 | 3 |

All ten immediate producer selections came through Default Specialization.
Bilbao selected a Wind Mill after finishing Tailors on T136. The other
nine matched the industry that just opened.
For the earlier contracts, 74 of 111 arrived one or two turns before
completion. Even perfect coverage starting on the turn after selection
would miss 68 contracts already submitted by then. Prepare legal
customers at foundation time. Test forecasts for a future seller during
construction primarily against the 39 direct comparisons.

Run `rhai5_foundation_delays.py` with the three folders for each profile
and read `next_order.working_base`. Use the last city selection before
completion, matching the district in the same session. Count reviews
after the selection turn and before the completion callback. A review
on the submission turn is an opportunity since the CSV and Lua logs
do not establish the order of those two events. Confirm the producer's
industry from the selected item and the completed district.

### Testing the first order

El-Kurru on 81226097 had 23 of 40 Production in Bakers at the start
of T139. On `exchange1` Civ chose a University contract submitted on
T138 for 975. On `exchange2` it selected a Water Mill through Default
Specialization at 2,433.1. Measure the Water Mill against its own
control, since those two scores come from different decisions.

The [controller trial](../../tools/native_ai/late_placement/lite_construction_forecast.py)
pins `during0` and `during48` from the exact `exchange2` delivery.
Use `--pin` with the Workshop benchmark root. Replay both releases
through `rhai5_saved_building_replay.py` with `--test-delivery --watch-trades`
from the T125 `closeTrade` receipt through T145. Run the trial reader
again without `--pin` for the results.

At turn start both arms look at the current queue. Only a Quarter
under construction triggers the local check for a working Base,
an adjacent operating buyer and an unlocked Stage 2 seller. The active
arm applies the existing +48 private rule through the completion-turn
decision. Its next turn pass withdraws the forecast if the order ended
or the plan broke, leaving a regular forecast in place if Lite took over.
The earlier `firstwork960` experiment covers a different interval,
from idle foundation to first Production.

Check the exposed yield, the winner's direct score or earlier contract,
actual building operation and Service turns. The trial is outside the
shipped mod. A win would warrant testing a bounded production-start
notification before adopting a recurring queue check in Lite.

## Decision map

| Problem | Useful observations | How Lite can act |
| --- | --- | --- |
| 1 Quarter | Plot eligibility, ordinary adjacency, capacity, growth, plot purchase cost, current and banked Production | Recheck a selected footprint through growth. Rank a funded investment ahead of an empty foundation. Use quotes to assess feasibility. No public Lua savings-bid setter surfaced. |
| 2 Customer | Purchase city, visible resource, mapped improvements, replacement district, rival adjacency previews | Jointly price the customer and surviving supplier. Prefer an equivalent safe footprint. Withhold an unsafe bonus and retest after ownership changes. |
| 3 Materials | ImprovementBuilder.CanHaveImprovement, charges, pillage state, tech ownership, UI Builder recommendations | Prepare existing native Builder and improvement interests in time. Compare recommendations with actual work. Firaxis passes a unit component ID to the recommendation reader. |
| 4 Producer | District completion, active order, eligible Mill, prior work | Reward the first legal prerequisite in a spare city slot. Give the closer grade only with an operating buyer. |
| 5 Buyer | Building location, eligible replacements, operating producer in either city | Request the missing local buyer and keep the forecast on its owning city. |
| 6 First Service | Tech and civic progress, ready pairs, active effects | Use ordinary player strategies for a useful unlock. Expire demand after completion or loss. |
| 7 Stage 3 producer | Real prerequisites, work already done, supply, population | Carry an established plan through the prerequisite while a legal closer keeps priority. |
| 8 Stage 3 buyer | Actual mapped buyer, Shrine or other required parent, eligibility | Distinguish prerequisites from buildings that can trade now. Check the first missing legal step. |
| 9 Stage 3 Service | Current research, remaining turns, actual working pair | Renew an unlock preference for ready exchanges and measure first operation. |
| 10 Stage 4 producer | Both working material classes, population, queue and building damage | Preserve scarce dual-supply layouts before escalating the seller. |
| 11 Stage 4 buyer | Wonder legality, specific plot and placement progress, ordinary customer hosts | Check the exact Wonder footprint and the material it would consume. Keep Wonder trials separate from district clues. |
| 12 Stage 4 Service | Authored effect, unlock, Specialty, customer and producer state | Derive the missing step from the Service definition. Use recommendations as a diagnostic of competing priorities. |
| 13 Recovery | BuildingPillageStateChanged, district and improvement changes, removal and ownership events | Wake both owners of an exchange for a bounded review. Re-read state to separate repair, replacement and permanent loss. |
| 14 Coordination | Current order string, both progress checks, growth, cost and turns remaining | Keep limited building slots on an established exchange through interruptions. Compare against new sites at the next review. |
| 15 Trade | Existing incoming and outgoing routes, CanStartRoute, origin and destination potential yields | Start with actual imports at risk. Preview only shortlisted links. Test whether projections include CSC transfers before assigning local opportunity cost. |

## Audit scope and limits

The local companion tables contain 3,200 distinct object call paths.
926 are marked for both contexts, 487 for gameplay only, 1,754 for UI
only and 33 for neither. I grouped calls by object and inspected AI,
production, placement, Builder, research, strategy and trade candidates,
plus relevant events and setters. A scan of 80 Workshop Lua files and
362 Firaxis UI files provided examples to compare against the tables.
In the installed core, 1,683 matched named closure registrations exposed
1,233 different names. The only name absent from the object path
components was UnitsAux. The scan recognizes one registration pattern
and cannot enumerate arbitrary extensions or every script-defined event.

Firaxis ProductionPanel.lua reads build recommendations. WorldViewIconsManager.lua
reads Builder advice. TradeSupport.lua queries potential route yields.
These are useful inspection points. The audited recommendation APIs
expose no corresponding writer for individual bids. RHAI5's RH_m054.lua
does use SetFavoredYield for Production. Changing citizen allocation can
affect growth and displace the Workshop's own focus, so keep that out of
the shared planner. Queue creation, resource grants, research setters and
operation requests would take decisions away from the AI.

Keep UI queries synchronous and bounded within the existing single-player
bridge. Cache only within one review. Events should mark cities due,
with actual eligibility, ownership and supply checked again on review.
The audit identifies opportunities. The [roadmap](roadmap.md) tracks
implementation and the matched tests that qualify them.
