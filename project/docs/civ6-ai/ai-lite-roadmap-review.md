# AI Lite opportunities by roadmap problem

**AI Lite** uses Civ's stock scoring, district adjacency and strategy preferences. **AI Full** adds the CE decision adapters. The reference for this review is the [nine-game benchmark](lightweight-service-benchmark.md). The same three Online openings remain the comparison set. The objective is more turns of operating Services within the elapsed turn-time allowance.

| Continents seed | AI Lite Service turns so far | Halfway target | AI Lite mean turn so far | Halfway time ceiling |
|---|---:|---:|---:|---:|
| 281126037 | 186 | 98 | 4.19 s | 4.46 s |
| 281126041 | 182 | 546.5 | 5.40 s | 5.35 s |
| 281126053 | 439 | 624.5 | 5.02 s | 5.53 s |
| Pooled | 807 | 1,269 | 4.87 s | 5.12 s |

### Where chains spent their time

Across the three AI Lite games, the eight 25-turn censuses per seed recorded 193 observations of completed, operational Bakers. For Stage 2, 57 lacked owned Base, 26 had Base but no completed customer district, and 22 more had both footprints but no working Base. Of the other 88, **only 34 had both operating buildings**. Seventeen lacked only the Mill, 19 only the customer building, and 18 both. This makes starting the two buildings independently a promising early change. The same snapshots contained 139 completed Tailors observations. For Stage 2, 57 lacked Base and a further 78 lacked a Harbor. For Stage 3, 68 of the supplied observations lacked the mapped district, five needed their input improved, six needed producer or customer construction, and three had the physical pair. These are repeated observations of cities, each representing a progress check at a particular date.

Matching those physical snapshots to the per-turn Service records found **40 ready Stage 2 or 3 Quarter/stage observations, and all 40 already had an active Service from that producer**. That includes 34 Storekeeper, two Innkeeper, one Dockmaster and three Sacristan observations. Short waits between census dates remain possible. For this benchmark the first investment is earlier physical completion and supply retention.

The timing of those investments matters. Across the three benchmark seeds at turn 100, AI Lite already had **11 Bakers beside both a working Base and an operational City Center**. Only two of those had a functioning Mill and Granary. AI Full had 13 such layouts and eight building pairs at the same date. By turn 200 the counts were 16 layouts and ten pairs for AI Lite, against 44 layouts and 31 pairs for AI Full. The early gap is mostly what gets built on viable layouts. The late gap also reflects how few additional viable layouts AI Lite establishes and keeps. The comparison tool now reports these same gates at turns 50, 100, 150 and 200 for each Quarter, stage and original AI roster.

Only five of the 28 Quarters losing their final Base had already operated a Service. Two lost the deposit to Aqueducts, one to a Wonder, and two through other removal. None of the five operated again. Keeping one link running at each from its loss through turn 200 would add at most 199 chain-turns. The pooled gap to halfway is 462. Protecting already-working chains needs to be combined with opening more chains or starting them sooner.

### New investment preferences on seed 281126041

The turn-200 candidate delivered 325 Storekeeper, 42 Innkeeper and 56 Dockmaster turns, **423 total**. Stock delivered 24, the earlier AI Lite delivered 182 and AI Full delivered 1,069. The candidate earned 38% of AI Full's extra Service turns and used 44% of the extra time (5.19 seconds per turn, stock 4.13 and AI Full 6.55, 150 matched popup-free intervals). By turn 100, five Bakers had working Base beside an operational City Center and two had both buildings. By turn 200 those counts were six and two. Thirteen of the 30 originally supplied Quarters lost their last Base. Eight of those losses came from ordinary districts, one from a Wonder and four from confirmed harvests.

The archived arm label `lite-investment-guard-t200` describes what was requested. Checking its archived gameplay script revealed that only the investment changes ran. Its protection SQL loaded but a misplaced checkpoint condition skipped the gameplay module at startup. Treat this arm as the investment comparison. The corrected protection trial verifies both the actual gameplay source and the stock game's startup receipt against its SQL catalogue before advancing the first turn.

Two Aqueducts ended working chains on this seed. One covered the Sheep beside Tailors plot 2453 on turn 139, directly after 56 Dockmaster turns. The other covered Rice beside Bakers plot 1230 on turn 184 after 85 turns with an active Service there. These are separate from losses through pillage, harvest and Wonder construction. In the three earlier AI Lite games, the damage to working Base inputs where a raw Base remained came from pillage or removal of the improvement. An ordinary district covering one of multiple Base deposits was not the recurring pattern.

A separate, opt-in placement experiment ranks a supplied Quarter footprint slightly higher when its adjacent mapped district already contains a functioning Stage 2 or 3 buyer. This applies to the real neighboring city and actual building location, including unique replacements. It changes the order in which AI Lite tries to describe sites. The native bid strength stays the same. This follows Astra's review of the early gap between good footprints and completed exchanges. It awaits a matched game.

**Customer-site strength (2.1).** Keep the current qualification build pinned. For the next strength test, select a saved comparison where Civ is actually considering the customer district and has both a credible chain site and a competitive alternative. For one adjacent mapped Quarter, the current control is +1 standing and up to +1 dynamic. First keep standing +1 and allow up to +3 dynamic for a site that keeps a working Base and connects the customer to an operating or queued mapped producer. Compare an alternate +2 standing / +2 dynamic if the first change helps or if ordinary partner sites consistently lose close comparisons. Record the actual private preview on every affected site, native placement, real adjacency given up, and resulting Service turns. Count overlapping standing edges explicitly. A target of +4 total from this policy needs headroom for all edges already paying on the tile. The earlier riverside Commercial Hub already switched at +1 and stayed there at +4 and +8. The earlier proxy games also saw 39 of 47 recommendations with no subsequent matching city submission. Count type investment separately from site choice.

Test both ways a stronger customer site can pay off. In a city already building the district, measure where it goes. In a city with a competitive, legal chain site that previously passed on the district, hold the district-type preference constant and measure whether stronger adjacency brings forward its first submission, construction and Service. A better best site can lift the native district's investment value before any submission appears in the log. The 39 suggestions without a subsequent submission are a pool to screen for that second test.

On the new seed 041 investment run, three founded-Quarter site suggestions were current when the city submitted a Commercial Hub. **Two of the three obtained an adjacent Market on a different footprint.** Edinburgh suggested plot 1761 on turn 143, submitted the Hub on 145 and had a functioning Market on 1837 beside Bakers 1762 by the turn-175 census. Madrid suggested 643 and submitted on 175; its Market was on 715 beside Bakers 716 at turn 200. Both Bakers still lacked a Stage 3 producer at the endpoint. Edinburgh also lost its last Cattle. Montrose suggested 1608 on turn 144 and submitted the Hub on 146 and 148. Its Tailors on 1534 had a Textile Workshop by turn 150; the Sheep was unimproved and later harvested. These are useful controls for stronger incentives: count any footprint that delivers the intended exchange, and reserve the strongest incentive for a chain with a credible input.

### Investment result on seed 281126053

AI Lite delivered **622 Service turns** (527 Storekeeper, 10 Innkeeper and 85 Sacristan). The old AI Lite scored 439, stock 182 and AI Full 1,067. The new candidate earned 49.7% of the incremental benefit. At 4.93 seconds per turn, against 4.33 for stock and 6.50 for AI Full over 152 common popup-free turns, it used 27.5% of the extra time. The first two seeds together delivered 1,045 Service turns. The original three-seed stretch comparison of 80% benefit and 20% cost would require 1,907 Service turns and about 4.56 seconds per turn.

The opt-in customer strength trial now reads the exact producer–buyer pair from `CSC_BuildingTransactions`. The extra grade requires a working Base, a functioning adjacent Quarter, and either the relevant producer at that plot or the producer currently in the owning city's build queue. Stage 4 also requires a working Specialty input. If several sites share a clue, the weakest justified grade applies to all of them. The first comparison holds standing adjacency at +1. On seed 053, plot 2202 was suggested for a Hub on turn 163 beside a Bakers with an observed functioning Bakery and working Base. That makes it a prospective investment test. Established Markets beside Bakers in Edinburgh and Madrid on seed 041 provide complementary cases where a different footprint already connected the same customer.

### Placement, land and materials

**Cost of describing a site.** On 300 reproducible synthetic city surveys, skipping clues that cannot change the winner reduced the selector's CPU time from 1.375 to 1.000 seconds in total. All 300 chose the same target, rival and ordered clues. During a city survey AI Lite also reuses the results of tile legality and production checks. Each new survey reads the game state afresh. The matched games measure how much these changes save across a whole turn.

| Problem | What AI Lite does and what the games show | Candidate native control and priority |
|---|---|---|
| 1.1 Material sites | Uses revealed, owned Base and Spec to select sites. 71/81 foundations had Base, but 28 lost their last deposit. | **Test now.** Increase the local rank of already improved Base and multiple independent suppliers. |
| 1.2 Customers and providers | Favors Stage 2 hosts, including actual customers and potential coast. A Tailors–Holy Site with Cotton delivered 62 Sacristan turns. | **Test now.** Rank existing Stage 3 customers ahead of speculative coast. Keep provider tags in the shared customer mapping. |
| 1.3 Rivers and Mills | Prices real geography and can use river as a city clue. A separate blanket reward previously attracted an unsupplied Tailors. | Retain the river clue. Use the actual Mill's building prerequisites when suggesting research. |
| 1.4 Economic adjacency | Signed native clues led to 64 exact sites and six supplied alternatives in 71 targeted foundations. | Retain the cue strength range. Change the selected layout's economic rank first. |
| 1.5 Tile purchases | Revealed frontier affects cue safety. Stock chooses acquisitions. The earlier Tenochtitlan case shows acquired land can change the winning tile. | Later, test tile-culture or native purchase preferences against competing acquisitions. Avoid increasing real land or treasury benefits. |
| 1.6 Construction | Civ decides capacity and investment. A legal plot alone failed to induce a submission in Stirling. | **Test now.** Temporarily favor the Quarter district type when a supplied layout beside an existing customer is actually available to build. |
| 1.7 Deferral | Complete negative surveys can discourage construction; ambiguous supplied sites revert to ordinary scoring. All 2,517 previous surveys completed the frontier pass. | Keep the incomplete-survey withdrawal and review as cities expand. |
| 1.8 Weak sites | Weak foundations fell from 52 to 10. | Monitor unsupplied foundations under the new type preference, which can apply across an empire. |
| 2.1 Customer sites | Private SQL plus one local spatial cue. Seven saved cues reached exactly seven targets, but only three of 47 site suggestions coincided with a matching district submission. | **Test now.** Add temporary district-type interest for a credible site beside a founded, supplied Quarter. Monitor displacement of better native sites. |
| 2.2 District covers | Stock charges intact improvement loss. Of the 17 covered last Base tiles, ten became ordinary districts and seven became Wonders. | **Investigate now.** Use finite private deductions where an ordinary district has a safe alternative. Treat Wonder-site consumption separately. |
| 3.1 Exact jobs | Private improvement adjacency values compatible jobs around Quarters. At the endpoint 34 completed Quarters had working Base, against eight in stock. | Retain the job incentive. Check working supply when the buyer is built and repair after pillage. |
| 3.2 Builder recruitment | Conditional stock unit preference activates when a buyer can benefit and no local charged Builder exists. AI Lite cities completed 243 Builders, AI Full 198. | Keep existing recruitment initially. Prioritize work on the right input and reduce losses before increasing Builder numbers. |
| 3.3 Improvement unlocks | Leaves supplier technology to stock. Full has a verified research path, but delayed improvement technology has been a lower priority. | Keep deferred. Inspect any persistent missing job with a blocked technology. |

### Production and Service unlocks

| Problem | What AI Lite does and what the games show | Candidate native control and priority |
|---|---|---|
| 4.1 Stage 2 producer research | Previously waited for the producer to be legal. Seventeen otherwise-ready Bakers observations lacked only the Mill. | **Test now.** Conditional Technologies/Civics lists for a viable producer unlock when working input and a customer exist. |
| 4.2 Stage 2 producer construction | Existing preference waited for an improved input. A working or actionable deposit can mature during construction. | **Test now.** Request a legal producer in a supplied, mapped chain while input improvement proceeds. |
| 5.1 Stage 2 customer construction | Previously required working supply and a legal or present producer before requesting the Granary or Lighthouse. | **Test now.** Let the neighboring city pursue its legal building as soon as a supplied Quarter is founded. Respect replacements and ordinary competition. |
| 6.1 Stage 2 Service unlock | Stock research opened Storekeepers and two Dockmasters. AI Lite had 683 Storekeeper turns, AI Full 1,976. | Inspect already-operating physical pairs waiting for the specific Service civic. Try a conditional civic preference only if wait time matters. |
| 6.2 Stage 2 strategy | No victory-specific utility. | Deferred. |
| 7.1 Stage 3 producer research | Leaves Guilds and the corresponding Tailors research to stock. Six supplied Tailors/Holy Site observations needed construction. | Test reachability of a research preference when a matching Stage 3 customer exists. |
| 7.2 Stage 3 producer construction | Stock Buildings lists currently activate on working input. | Test earlier requests for the Bakery or Tailor with an actual adjacent buyer. Compare foregone alternatives. |
| 8.1 Stage 3 customers | Can request a Market or Temple, conditional on producer readiness. AI Lite had six working Stage 3 building pairs at turn 200 across the maps. | Test independent buyer requests once a suitable Quarter exists. |
| 9.1 Stage 3 Service unlock | Achieved 25 Innkeeper and 62 Sacristan turns under stock research. | Diagnose the time between physical exchange and unlock. Reuse the Stage 2 civic mechanism where it can open a real chain. |
| 9.2 Stage 3 strategy | No victory-specific utility. | Deferred. |
| 10.1 Stage 4 producer research | Leaves research to stock. Only 21 of 193 Bakers and two of 139 Tailors observations had both required material classes. | Later. Require both materials and a credible buyer before applying a research preference. |
| 10.2 Stage 4 producers | Requests available producers when both classes work. No Stage 4 Service operated. | Keep the existing gate. Inspect population and supply before strengthening construction demand. |
| 11.1 Stage 4 customer buildings | Mapped ordinary hosts can request their buildings. Five operating producer/customer building pairs existed at the endpoints. | Track losses of Base or Spec and missing unlocks in these pairs. |
| 11.2 Wonder hosts | Stock decides Wonder construction and footprint. No Wonder-hosted Service operated. | Situational. Check the Wonder's own site reader before investing in a private siting signal. |
| 12.1 Stage 4 Service unlock | No direct research signal. No Stage 4 Service reached operation. | Later. Apply a preference only for a genuinely complete chain held up by its unlock. |
| 12.2 Stage 4 strategy | No victory-specific utility. | Deferred. |

### Recovery, coordination and trade

| Problem | What AI Lite does and what the games show | Candidate native control and priority |
|---|---|---|
| 13.1 Repair | Native Builder and building decisions restored three interrupted links. AI Full restored five. | Trace the first broken component of established Services; favor the repair or its required workforce while it can restore operation. |
| 13.2 Replan | Reviews refresh city clues and building demand after changes. Permanent loss can strand a finished Quarter. | Reassess surviving or newly acquired deposits before renewing investment demand. Prevention has first priority. |
| 13.3 Harvest and replacement | Improvement value provides an indirect deterrent. Four of the 28 first final-Base losses matched harvest orders. Stock on seed 053 harvested the Wheat behind a 108-turn Storekeeper. | Investigate stock harvest valuation separately from district protection. Avoid changing the player's real harvest payout. |
| 14.1 Sequence spending | The existing producer-first readiness check held back otherwise-ready customers. | **Test now.** Let improvements, producer and customer preparation proceed concurrently where the layout already exists. |
| 14.2 Shared/conflicting plans | A city shares its terrain snapshot; repeated requests for an item renew the same player preference. A Hub can cover the supplier it intends to serve. | Preserve the supplier in both siting directions. Track district investment in other cities while a player preference is active. |
| 14.3 Prospective Service benefits | Uses spatial eligibility and observed exchange opportunities. No standalone stock estimate for every Service effect. | Test a practical distinction first: existing earlier customers, existing later customers and speculative footprints. |
| 15.1 Local production versus imports | Stock chooses trade routes. No explicit import-opportunity price in AI Lite. | Deferred. Keep the weak-site floor to avoid unnecessary same-family Quarters. |
| 15.2 Trade destinations | No direct route preference for working Quarter destinations. | Deferred. Revisit the stock trade-route scorer when trade benefits become the objective. |

### First matched replay

On seed 281126041, from the identical opening through the common Service window of turns 2–99, the first chain-investment trial delivered 33 Storekeeper and 17 Dockmaster turns. The previous AI Lite delivered 13 Dockmaster turns in that window. The new game founded 15 supplied Bakers, three supplied Tailors and one unsupplied Tailors by its turn-100 snapshot. The stock strategy system reported positive queries on 78 player-turns for Machinery, 173 for Bakers and 38 for the Commercial Hub. The controller retained the turn-100 autosave and restored the settings. The combined candidate adds a selective district-site deduction to this investment trial and is measured against the original full-game controls.
