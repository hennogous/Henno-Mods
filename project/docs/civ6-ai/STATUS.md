# Current CSC AI status

**2 January — [Food Subsidies](food-subsidies-20270102.md).**
AI citizens responded at both implemented rates with real Services. Check
displaced Production and Food reserves. AI promotion choice remains untested.

**2 January — [Regional Markets](../workflows/regional-markets-20270102.md).**
Lite can request Stage 3 producer and customer buildings for an existing
Quarter when Reyna extends the customer's reach. The review checks the
current governor and owned, revealed districts. District siting, Service
forecasts and bid weights stay unchanged. The Lua regression covers requests.
Live tests covered sales and the lens with CE off.

**30 December — Lite startup on save reload.**
Two in-session reloads logged an error in `CSC_AdjacencyUI.IsSinglePlayer`
when Lite called its first review before the UI had `GameConfiguration`.
The turn and load callbacks had already registered. The bridge now returns
false while configuration is absent, leaving saved site restoration pending
for the first confirmed single-player review. The Lua 5.1 regression in
`test_lite_reload.py` reproduced the original error and verified retry,
one-time restoration and multiplayer exclusion. Live reload QA remains open.

**29 December — [Core gameplay and Lite](core-performance-20261229.md#second-pass-on-core-gameplay-and-lite).**
All five matched replays agreed, including 314 Lite Service link-turns.
Observed Lite turns fell from 17.08 to 15.42 seconds. With the observers
off they fell from 16.73 to 15.40. Adjacency, Wonder and art callbacks
account for the saving. Lite's own handler cost rose by 0.16 seconds
per turn on average. Keep native payouts and AI decisions unchanged.

**29 December — [Service notifications](core-performance-20261229.md#notification-refresh).**
One scan per refresh reduced notification processing by 89–92%.
All five gameplay replays, 36 live callbacks and 160 simulated cache
comparisons matched. The improvement showed up at autoplay handoffs.
Clean Lite turns were roughly flat and stock turns were slower.

**29 December — [Customer population returns](core-performance-20261229.md#customer-population-returns).**
Owner-scoped updates cut the handler cost by 84–89% on top of the adjacency
change. Both Lite replays saved about 0.9 seconds per turn. All five runs
matched the recorded outcomes, including 314 Lite Service link-turns, with
zero discrepancies in 1,384,554 payout property checks.

**29 December — [Local adjacency updates](core-performance-20261229.md).**
All five T220–230 replays matched the original gameplay records, including
314 Lite Service link-turns. Adjacency time dropped 77–83%. With observers,
clean turn means fell from 17.48 to 11.66 seconds for stock CSC and
27.30 to 18.13 for Lite. Uninterrupted Lite turns fell 24%.
No AI tuning or gameplay values changed.

**28 December — [Grand Eras, Online speed through T250](grand-eras-online-20261228.md).**
Across two matched CSC pairs, Lite earned 6,285 Service turns versus 108
with guidance off. Turns averaged 13.19 versus 9.01 seconds. Without CSC,
Grand Eras averaged 4.44 seconds versus vanilla's 4.27 on one matched map.
The next performance question is why CSC with guidance off already takes
so much longer. Only six intact Lite Quarters had both classes working.

**28 December — [Three Standard-speed pairs through T500](standard-lite-20261228.md).**
Standalone Lite produced 23,239 Service turns versus 1,253 for stock. Mean
matched turn time rose from 9.61 to 12.90 seconds. Only five intact Lite
Quarters had both material classes working at T500.

**26 December — [Lite-only packaging](full-archive.md).** Full is archived.
The latest four-map endpoint comparison found 52 positive Service source
properties for Lite, 55 for Full and one for stock. Lite averaged 7.35 s
per popup-free turn. Recheck a clean build in game before release.

**22 December — [turn-250 gameplay parity](performance.md#gameplay-parity-through-turn-250).**
The original and revised Lite builds matched all 17,612 logged planner
events, 54 AI Quarter foundations, 1,893 Service turns and ten physical
and economic snapshots on seed 131226137. Mean popup-free turns took
9.95 and 8.79 seconds respectively. Next check a mature cross-version
reload and repeat the expanded load pairs on a clean Workshop stack.

**21 December — [Lite loading](performance.md#matched-load-pairs-on-21-december).**
Shared placement requirements brought the Bakery requirement phase from
487 seconds to 1.3. All 607 distinct recorded clue combinations replayed
correctly offline. The 17 controller launches show roughly 17–20% added
time for CSC alone and 24–32% for larger stacks. Repeat the larger pairs,
check a mature save and measure actual AI outcomes before release.

**17 December — after the links1 pin.** An earlier supplier job
now uses the existing improvement strategy when a buyer is ready
and its producer can be started. [Sarpsborg](standalone-lite-investment-matrix.md#sarpsborg-prepared-the-plantation-while-the-mill-was-pending)
supports testing this across maps. The four pinned links1 games
exclude the change. In [Tenochtitlan](standalone-lite-investment-matrix.md#tenochtitlan-already-preferred-the-intended-hub-site)
the Dam retained its price through six turns waiting for Buttress.
The earlier Market forecast left the decision unchanged.

**17 December — next standalone candidate.** The main code now
includes the [earlier buyer forecast](standalone-lite-investment-matrix.md#madrid-and-the-earlier-shrine)
and the 18-yield layout. In an offline comparison with the tested
lean build, all 12 job mappings, six activation strategies and three
recovery yields matched. All 64 simultaneous demand combinations
selected the same strategy set. The eight-industry SQL fixture
kept 16 job mappings on two prices. The new combination still
needs full games.
Keep the existing terrain price and ordinary Farm weight. In the
[Madrid comparison](standalone-lite-investment-matrix.md#can-one-producer-forecast-replace-the-no-base-penalty)
the Wind Mill preview showed −96 but every captured native price
stayed the same. The Farm ceiling bought no additional Service turns
for the affected player.

**17 December — both lean games complete.** [The two-map comparison](standalone-lite-investment-matrix.md#two-lean-maps-17-december)
returned 3,326 Service turns, 1,712 outside Storekeeper, at 7.75 s
per turn. That saves 0.20 s against the balanced candidate at a cost
of 65 non-Storekeeper turns. The gap over stock is 1.77 s overall
and 1.53 s between controller handoffs. Three critical locations
accounted for 630 turns without Base on previously operating links.
Keep testing the value of the replacement and the available
alternatives before choosing the integrated build.

**17 December — first lean map.** [The T250 comparison](standalone-lite-investment-matrix.md#first-lean-map-17-december)
found 2,108 Service turns, 1,028 outside Storekeeper and 8.47 seconds
per turn. Seven previously operating Quarters lost Base to confirmed
decisions or matching Builder clears in each of the last two builds.
Hold the new recovery grouping for the second map. The original turn
times now have an [autoplay breakdown](standalone-lite-investment-matrix.md#how-much-time-passes-between-autoplay-handoffs).

**17 December — customer investment.** Of eleven [early customer
proposals](standalone-lite-investment-matrix.md#balanced-candidate-first-two-maps)
that never reached construction on the balanced maps, seven had a
confident location by T150. None received a buyer forecast by then.
Test Madrid with the seller eligible to start production, keeping
the earlier offer separate from the two full-game timing tests.

**17 December — protecting shared Farms.** [Earlier intervention](standalone-lite-investment-matrix.md#keeping-a-shared-farm-while-it-still-works)
delayed one harvest by five turns and earned ten extra Service turns.
The other harvest proceeded on schedule. The next comparison tests
this preference and reducing the number of registered yields from
21 to 18 on the same opening as the first balanced game.

**17 December — standalone Lite.** [The two-map test](standalone-lite-investment-matrix.md#balanced-candidate-first-two-maps)
found 3,366 Service turns, 1,777 outside Storekeeper. Compared with
`sea1`, that is +39 total and +144 outside, with 0.12 s saved per turn.
The gap over stock is still 1.98 s. Hub losses declined from four to
one, while harvest losses rose from seven to thirteen. Three Solar
Farm sites interrupted seven active exchanges. Test whether earlier
supplier protection changes the native choice before proceeding with
the other two maps. The additional investment and signal pooling are
still experimental.

**16 December — investment and cost.** [The T250 pricing trial](standalone-lite-investment-matrix.md#strong-price-on-the-full-map)
reduced unsupplied starts from 14 to eight, but lost 114 turns outside
Storekeeper. Retain the original penalty. The integrated
[supplier replay](standalone-lite-investment-matrix.md#a-cheaper-distinction-than-terrain-alone)
protected two of three deposits and added six Storekeeper turns.
Test fewer private yields in the next integrated comparison. The
[visibility shortcut](standalone-lite-investment-matrix.md#can-pure-penalties-use-fewer-permanent-bindings-under-fog)
reproduced 2,152 Service turns with 525 fewer Quarter bindings but saved
only 0.009 seconds per turn. Leave it out pending better timing evidence.

**16 December — customer follow-through.** [Roxburgh](standalone-lite-customers.md#roxburgh-followed-through-with-an-innkeeper)
completed the Hub and Market and gained 22 matched Innkeeper turns when
the planner allowed a small adjacency trade-off for a real sale. That
rule is in standalone Lite for integrated testing. Tripling the Holy Site
incentive in [Tenochtitlan](standalone-lite-customers.md#tenochtitlan-at-three-times-the-price)
left all 20 production rows unchanged. Retain the existing prices.

**16 December — four standalone maps.** Standalone Lite `sea1` earned
7,766 Service turns including 3,556 outside Storekeeper, versus 7,628
and 3,147 on previous Lite. The intended seller served 20/50 early
opportunities for 1,828 turns against 15/48 for 1,392 previously.
The [20 completed games](standalone-lite-investment-matrix.md#four-map-result-16-december)
put Lite and Full at 7.86 seconds per turn versus 5.65 for stock.
Lite lost the last Base at 29/151 supplied starts versus 2/114 on Full. Three
[Holy Sites](standalone-lite-customers.md#edinburgh-and-stirling-waited-over-100-turns-for-their-holy-sites)
placed beside the intended sellers in the last game all arrived too late
for a Service. Compare Edinburgh's district proposal with an earlier
forecast for the first building in the customer district.

**16 December — standalone Lite, coastal district planning.** The stock
AI values a coastal district on a lake at −9,999 before adjacency, even
when the game allows construction. [Edinburgh and Aberdeen](standalone-lite-customers.md#why-two-cities-chased-harbors-on-a-lake)
offered 25 such placements for one Tailors. The four-map candidate is
`sea1`, which retains `pair1` and excludes lakes from plans for new coastal
districts. Existing customers still count.

**16 December — standalone Lite, placement and cost.** Keep the stronger
prices on isolated customer sites. [Both tests of higher prices for longer
patterns](standalone-lite-customers.md#stronger-prices-on-longer-patterns)
left the cities' district choices unchanged. Keep those extra definitions
in the test harness. The [four-ring terrain change](standalone-lite-investment-matrix.md#matched-terrain-result-on-131226127)
saved 0.37 seconds per turn on 131226127 with the same Service output.
In [Sedeinga](standalone-lite-customers.md#two-good-hub-sites-in-sedeinga),
one alternative beside the same seller let the AI found a Hub on the
intended plot and finish on schedule. The integrated `pair1` candidate
combines this local price with early customer terrain
previews and [a smaller terrain list on some coasts](standalone-lite-investment-matrix.md#keeping-the-short-terrain-list-on-a-coast).
Check actual turn times, bindings and placements on all four maps.

**15 December — [standalone customer placement](standalone-lite-customers.md#the-placement-signal-has-to-precede-the-nomination).**
Texcoco used the strong Hub signal on T90, submitted T91, founded beside
Bakers T93 and activated Innkeeper T99. The same signal starting T92
missed that choice. [The five integrated replays](standalone-lite-customers.md#integrated-price1-replays)
produced the intended placements in Texcoco and Sarpsborg, released
Faras for a stronger site and exposed different limits in Barcelona and
Madrid. [First T250 result](standalone-lite-investment-matrix.md#map-131226127)
on 131226127 improved target placement to 12/16. Tailors gained 488 Service
turns over restore5 but the total fell by 93. Mean turns were still 2.87
seconds over stock. [The second map](standalone-lite-investment-matrix.md#map-121226117)
gained 117 Service turns over restore5 but had no Innkeeper. Together
the maps gained 422 turns outside Storekeeper. Compare the lighter
terrain rules and test earlier previews of the customer's own terrain.
[The roadmap](roadmap.md) gives the order and performance budget.

**14 December — [five standalone Lite priorities](roadmap.md#five-priorities-in-order).**
In matched replays Sarpsborg completed the planned Holy Site on T122,
earned 21 Incense Bearer turns by T150 and Montezuma earned 74 Stage
Manager turns by T200. Roxburgh passed
on an unsupplied Apothecaries site. A separate [repair experiment](standalone-lite-supply.md#a-farm-repair-restored-two-services-in-buhen)
restored two Services in Buhen and also raised the value of an empty
Farm in Meroë. Test a temporary incentive. Compare the integrated
candidate with cost-scaled Lite, stock and Full over four maps.

**13 December. [Research for ready Services](standalone-lite-unlocks.md).**
Standalone Lite now reads Stage 2–4 research gates from gameplay.
Montezuma chose Opera and Ballet on T182. Both theaters ran Stage
Manager T183–200. Keep the cost-scaled offer. Verify earlier stages
and technology follow-through as live opportunities arise.

**13 December. [Standalone Lite supplier protection](standalone-lite-supply.md).**
Keep `supply1` for standalone Lite. Across three matched T250 games,
Service turns rose 4,334 → 5,283, including 1,571 → 1,708 outside
Storekeeper. Last-Base losses to recorded decisions fell from 20/107
to 13/105 exposed Quarters. Popup-free turns averaged 6.81 → 6.98 s.
The [roadmap](roadmap.md#completed-comparison--standalone-lite-supplier-retention)
tracks remaining customer and supplier gaps. RHAI5 work is parked.

**12 December. [Two persistent layouts reached operation](architecture.md#two-standalone-plans-survived-both-foundations).**
On 101226097, standalone `exchange15` earned 1,807 Service turns
against 1,542 with `lifecycle1`. Non-Storekeeper rose from 335 to 592.
The same build is queued on 51226097 and 81226097. Check expansion
as well as Service output. The first map ended with 48 versus 53 cities.

**12 December. [First combined Workshop result](architecture.md#kerma-and-heh-completed-the-customer-first-plan).**
On 101226097, the combined candidate scored 953 Service turns against
932 for `closeTrade` over the same observations. Non-Storekeeper fell
from 302 to 250. Kerma and Heh completed a cross-city Sacristan plan
but lost the link when Heh changed hands. Seven of the next 22 Workshop
decisions followed a customer plan with no visible site cue.

`exchange15` includes the saved-plot review, the construction offer and
the repair offer. The frozen tracing build matches [the main mod](https://github.com/hennogous/civsupplychains/commit/2e07d422)
with Lua SHA-256 prefix `62ddfd2955da` and SQL `9133a53c0e68`.
Retain `exchange12` for the individual mechanism tests.

**12 December. [Wind Mill repair](lite-supplier-lifecycle.md#roxburgh-repaired-its-wind-mill).**
Roxburgh chose the repair on T152 and recovered 22 Storekeeper turns.
The shared planner now covers both partners. The live comparison
tested the producer. This change follows the `exchange14` pin.

**12 December. [Production on the completion turn](architecture.md#first-full-workshop-game-with-exchange2).**
Forres selected the Water Mill on T138 ahead of the Factory. The
integrated comparison gained three Storekeeper turns (239 → 242
overall) with both investments complete by T142. The earlier isolated
test gained four. Both used the same T125 Workshop save.

**12 December. [Two foundations on one turn in Madrid](architecture.md#when-two-proposals-consume-the-same-land).**
Withdrawing a conflicting Bakers clue saved the only working Sheep for
Tailors. Bakers took Cattle instead. By T25 Tailors still had a working
Base and Bakers had none. The control lost supply for both.

**12 December. [Cross-city building review](architecture.md#cross-city-building-reviews-need-two-plots).**
Three corrected standalone replays on 101226097 reached T95. Stirling
finished its Hub on T89 beside a neighboring Bakers. Lite proposed the
Market on T91 and Civ submitted it on T92. It awaited selection at T95.
Exclude the original `exchange7` and `exchange8` runs that lost reviews
on T91.

**12 December. [Napata chose the planned Holy Site](architecture.md#napata-chose-the-holy-site-with-ordinary-lite-guidance).**
The native +3 clue reproduced the earlier cooperative scoring result for
this city. Workshop placed the Holy Site on T137 and Civ submitted it
on T139. Napata continued the Hermitage. The T125–145 replays both
earned 247 Service turns.

**12 December. [First work on Workshop foundations](lite-supplier-lifecycle.md#a-direct-signal-got-three-quarters-into-production).**
The future Mill forecast left production unchanged. A direct district
signal produced the first new submission in Napata on T45. Three
Quarters finished by T75 versus zero. The test game also had three
fewer cities. Calibrate below the diagnostic weight before adoption.

**12 December. [Protecting the last Farm](lite-supplier-lifecycle.md#meroë-kept-three-services-when-broadway-lost).**
At Meroë the extra private value lowered Broadway's bid from 773 to
729. Two Storekeepers and an Innkeeper survived a further eight turns
each. The standalone `exchange11` candidate includes this rule.

**12 December. [First standalone game with exchange2](architecture.md#standalone-exchange2-on-the-same-map-seed).**
Standalone rose from 1,542 to 1,591 Service turns on 101226097.
Outside Storekeeper it rose from 335 to 568. Mean matched turns rose
from 6.92 to 7.21 seconds. The Workshop result on the same seed went
the other way. Test whether competing Quarter offers undo a city's
chosen exchange at Meroë. Keep the two profiles separate in comparisons.

**12 December. [Which plans survive the first foundation?](architecture.md#first-full-workshop-game-with-exchange2)**
On 101226097 with RHAI5, `exchange2` earned 697 Service turns against
938. Of 23 attempts that founded the planned Quarter, 12 kept the same
pair, six recorded a matching customer clue and one got both foundations
during that plan. Prioritise shorter matched trials before spending more
complete games on a new version.

**12 December. [Following the investment](architecture.md#can-workshop-score-the-saved-pair-directly).**
On 81226097 the neutral Workshop replay followed two exact customer
sites. A temporary scoring callback increased that to four, including
Napata's Holy Site. Both versions recorded six Innkeeper turns on the
exact planned links. Across the map the callback arm earned 239 Service
turns against 247. The independent Napata replay is recorded above.
The building candidate prepares an earlier prerequisite and keeps its
own pair through district completion.

**12 December. [Lua API audit](lite-lua-audit.md).** Across nine earlier
games, 12 Stage 3 layouts lost the last Base to the paired Hub.
Two more lost it to a Wonder before the Hub arrived.
The native production-progress call also has an argument-order
trap. On the Meroë save a one-index call missed all 23 positive
district and building readings. The two-argument form matched all 28
observations.

**12 December. Standalone placement comparison.** On 101226097
`layoutfit1` finished with 868 Service turns against 1,542 for
`lifecycle1`. It lost the final Base at 22 of 29 initially supplied
Quarters, including two Bakers sharing Wheat under one Wonder.
[Meroë case and full results](lite-supplier-lifecycle.md#what-broke-the-standalone-layouts-on-101226097).
This was the earlier layout experiment, before the saved exchange planner.

**12 December 2026. Testing the [persistent Lite planner](architecture.md#ai-lite--following-a-layout-across-turns).**
The first two pins are `exchange1` and `exchange2`. The latter compares
both district orders before publishing. Measure both placements and
first work. Across the three earlier shared Workshop games, 28 of 53
[renewed foundations](lite-supplier-lifecycle.md#what-follows-renewed-interest-in-a-workshop-foundation)
had no recorded city submission by the end of the first preference window.
Ten received Production within it. Keep the existing preference while
testing the separate building forecast.

**12 December 2026. All six shared Lite games reached T250.** Comparing
the two Workshop builds on each pair's common Service observations,
shared Lite earned 3,084 turns against 3,551 for the earlier paired
treatment. Storekeeper gained 116 turns, Innkeeper lost 441 and
Sacristan lost 142. On the last map, 81226097, Innkeeper first opened
at T114 versus T116, but only five chains opened versus nine. Count
how many cities complete the exchange even where the first player
opens it on time. [Results by Service](lite-supplier-lifecycle.md#third-workshop-development-seed)

**Three standalone development games completed.** The shared Lite build
earned 3,252 Service turns against 2,752 for earlier Lite (+18.2%).
Non-Storekeeper output was 703 versus 649 (+8.3%). Restricting that
comparison to Quarters founded by their operating owners gives 601
versus 649 non-Storekeeper turns. On seed 81226097 the shared build
earned 819 versus 674 but finished with 39 AI cities versus 52.
Supplier losses across all three maps were 41/89 versus 43/95 initially
supplied Quarters. More durable, locally established customer chains
remain the priority. [Three-map results](lite-supplier-lifecycle.md#third-standalone-development-seed)

**Next full-game placement test.** On the two completed shared standalone
maps, none of 32 own-founded, supplied Quarters initially missing its
Stage 3 Service customer went on to deliver Innkeeper or Sacristan.
Five of seven with the customer already present delivered 360 active
producer-turns. With RHAI5 six of 47 initially unpaired Quarters
subsequently delivered the Service. The new shared candidate qualifies
a Quarter site against its customer's legal footprint and withdraws
extra support for a weak second Quarter. The scheduled same-opening
comparison covers both profiles on 51226097.
[Cohort and candidate](lite-supplier-lifecycle.md#getting-a-supplied-quarter-its-first-ordinary-customer)

**Second standalone result, seed 101226097.** Shared Lite established
1,542 Service turns through turn 250 against 1,232 for earlier Lite
from the same opening. Non-Storekeeper output rose from 279 to 335
and operating links at the endpoint from seven to nine. Final Base
losses fell from 16/33 to 9/28 initially supplied foundations. Across
the two completed standalone seeds the totals are 2,433 versus 2,078
and 528 versus 477 beyond Storekeeper. Of these, Quarters founded by
their operating owners earned 2,144 versus 2,025 total and 426 versus
477 beyond Storekeeper, including a recaptured Quarter. Quarters
founded by another player contributed 289 turns to shared Lite on
101226097. Improving home-grown exchanges, especially
Innkeeper and other non-City-Center customers, remains the release test.
The matched RHAI5 game on 101226097 finished at 801 Service turns
against 938 on the previous Workshop treatment. Beyond Storekeeper it
fell from 304 to 39. The shared build founded 79 Quarters; none of its
22 observed Tailors sites delivered Sacristan. Three supplied Tailors
had functioning adjacent Holy Sites and none of those had a working
Tailor in the same census. [Placement and building breakdown](lite-supplier-lifecycle.md#second-workshop-development-seed)

**Shared Lite development comparison.** On 51226097, shared Workshop
finished with 916 Service turns, including 433 beyond Storekeeper. The
previous Workshop treatment had 1,065. The first shared Storekeeper
was 31 turns later and Sacristan 49 turns later. Through the last 50
turns output was 470 versus 466. Standalone Lite
recorded 891 Service turns to Full's 1,092 and lost the final Base at
17 of 31 initially supplied Quarters. Supplier retention and early
customer placement are the priorities. The newer combined candidate
can guide a customer site while an owned supplier waits for an already
legal improvement or repair. A matched Workshop replay and T250 games
on both profiles are queued after the current comparisons. The candidate
changes the spatial cue for those sites and preserves the existing
production demand rules. [Evidence and game plan](lite-supplier-lifecycle.md#which-investments-can-help-several-stages)

**11 December 2026. Customer districts and build order.** On the three
development maps, 351 of 423 observed Sacristan turns from Workshop
Tailors came from Quarters founded beside an existing Holy Site. For
Innkeeper, 984 of 1,000 such turns came from Bakers founded before an
adjacent Commercial Hub was present. A shared candidate now favours a
Stage 3 Service recipient when ranking supplied Quarter sites. The
customer-placement trial tests the other order. The first six shared-build
games use their original frozen version. [Build-order evidence](roadmap.md#immediate-priorities-for-both-ai-lite-profiles--11-december-2026)

**11 December 2026. Finishing exchanges with the Workshop.** Raising
only the last missing trading building increased total Service turns from
2,697 to 3,544 over the three paired games. Innkeeper and Sacristan
together went from 977 to 1,420. Turn times stayed in the earlier range.
The shared ModBuddy candidate uses this rule on both stacks and passed
a Workshop replay with 112 city reviews. Its six full games are the next
comparison. [Per-seed results](rhai5-coexistence.md#numbered-roadmap-for-lite-with-workshop-v5222)

**11 December 2026. Paired building trial.** Two local forecasts and
earlier buyer preparation earned 2,697 Service turns against 432 with the
original Workshop integration and 2,745 standalone on shared observations.
The paired games averaged 9.35 seconds per popup-free turn against 9.16
originally. Two maps still lag standalone, particularly on Granaries.
Production kept pace through 225 and ended 16% lower than the original.
The paired ModBuddy build passed 98 city reviews on a saved game.
[Three-seed comparison](rhai5-coexistence.md#three-seed-paired-result-11-december-2026)

**11 December 2026. Shared Lite release candidate.** Standalone Lite and
the Workshop profile now load the same planner from CSC. A small ModInUse
marker selects the Workshop adjustments. Both carry the paired building
forecasts, cross-city supplier updates and safe Quarter clues. The
Workshop profile can prepare a supplier guard before the next slot opens.
144 offline checks passed. Both Workshop packages passed live delivery.
The shared release still needs matched games on both stacks.
[Mode selection](rhai5-coexistence.md#lite-with-rhai5) and
[supplier policy and bottlenecks](lite-supplier-lifecycle.md).

**11 December 2026. Earlier Quarter construction.** The three completed
Workshop trials earned 1,274 Service turns against 432 with the previous
integration and 2,752 standalone. RHAI5 picked the proposed tile in
145/158 matching Quarter choices. Keep the Workshop foundation and
cost lock. Prioritize first Production, complementary buildings and
early Builder demand in cities with viable supply.
[Placement, completion and working pairs](rhai5-coexistence.md#three-completed-seller48-games-11-december-2026)

**11 December 2026. Stronger local producer forecasts.** The first
[seller48 screen](rhai5-coexistence.md#first-seller-forecast-screen-11-december-2026)
produced 592 Service turns on 81226097, including 150 Innkeeper turns.
That is 88% and 87% of standalone Lite respectively. Thirty-one damaged
Quarters and no active Services remained at 250. Check the other two seeds
before choosing a profile.

**11 December 2026. First revised Workshop game complete.** Seed 81226097
earned 195 Service turns against 267 for the existing integration and
674 for standalone Lite. The revised game got its first Innkeeper at 244.
More cities built Mills, but fewer completed the exchange. Test competing
Bakery and Granary signals and track the Workshop's own Gold purchases.
[Results and test positions](rhai5-coexistence.md#first-combined-game-11-december-2026)

**10 December 2026. Lite + RHAI5 redesign underway.** The three Workshop
v5.222 controls delivered 432 Service turns, all Storekeeper. Of 163
Quarters founded by turn 200, five finished within ten turns. Eleven
supplied Bakers had an operating Market or replacement at a census. Only
two also had a working Mill and none a working Bakery. In a matched
20-turn replay the producer preference raised Storekeeper turns from
10 to 27. A separate replay shifted completion from Napata to Meroë.
[Production and district results](rhai5-coexistence.md#first-building-replay-on-the-subscribed-version)

**Previous comparison.**
Across the 12 configurations on seed 51226097, Full led on total Service
turns (1,080) and Lite on non-Storekeeper turns (196). With RHAI5, Lite
with original placement and +12 producers led on total turns (434, one
seed). Across both seeds the +6 profile more than doubled supplied sites
over +2 but fell from 474 to 118 Service turns. Construction delays and
missing producer buildings remain the main gaps.
[All profiles and follow-through](benchmark-51226097.md#all-completed-profiles-10-december-2026)

**Fresh Lite + RHAI5 comparison, Small Online turn 250.** The selective
+2 profile recorded 324 Service link-turns against 356 for the matched
control. Innkeeper rose from 20 to 211 and four links were operating at
the endpoint. Both arms founded six Quarters without owned Base. Supplied
foundations fell from 58 to 12. On the original seed the +6 replay
founded eight Quarters by turn 75, all beside Base, against five supplied
and one unsupplied foundation under +2. Edinburgh and Tlacopan gained
supplied Bakers, while Madrid kept its strongly favored Holy Site.
Kerma and Napata each kept a Workshop cue active for dozens of turns
without a Workshop submission. [Numbers and next tests](rhai5-coexistence.md#lite-with-rhai5)

**Finishing a well-placed Quarter is a separate RHAI5 bottleneck.**
The first seed's stronger-producer run finished 5 of 77 early foundations
within ten turns. Standalone Lite finished 29 of 36. Heh waited 59 turns
between the Bakers foundation and its first recorded district contract.
The fresh pair and capped placement replay retain their original
policies. The next short diagnostic can use the existing turn-145 save
to test promotion of an already-founded Tailors in Atzcapotzalco.
[Construction records and Service timing](rhai5-coexistence.md#construction-after-an-rhai5-foundation)

**Lite + RHAI5 is calibrating the balance between siting and investment.** On seed `51226097`, the stronger local producer value raised Service turns from 124 to 434 and foundations from 68 to 82. Removing the net placement lift reduced foundations to 16, of which eight reached +3 adjacency, and yielded 150 Service turns, including 49 Innkeeper turns. The combined profile with selective `+2` cues and early supplier guards matched those outcomes and averaged 10.90 seconds per popup-free turn versus 12.03 in the original control. [Results and follow-through](rhai5-coexistence.md#lite-with-rhai5)

**Madrid's last supplier survived the district choice with an early native guard.** Turn-155 growth opened the district slot after Lite's queue check. Both the isolated and reusable guards applied `−1` private adjacency only to the Flax. RHAI5 chose a Theater Square on a resource-free tile. The working Farm survived through turn 165. The Storekeeper lasted three more turns before the Mill was pillaged. [Madrid readback and replay](rhai5-coexistence.md#a-shared-supplier-lost-to-a-commercial-hub)

**Full and RHAI5 can cooperate through native Quarter site cues.** On the exact `51226097` opening, the combined prototype earned 331 Service turns against zero for Full + RHAI5. RHAI5 directly placed all 77 Quarters, 73 beside Base. The candidate averaged 17.97 seconds per matched popup-free turn against 11.35 for the control. Quarter volume, supplier retention and Tailors follow-through remain calibration targets. [Prototype results and reproducible overlay](rhai5-coexistence.md#first-working-combined-candidate)

**RHAI5 directly placed every Quarter in two Full + RHAI5 games.** The combined runs both recorded zero Service turns. In the same-seed comparison on `71226097`, standalone Full earned 2,471 Service turns on the shared window and placed 24/24 Quarters beside Base. The combined run placed 3/14 beside Base. [Repeat results and compatibility work](rhai5-coexistence.md)

**All six runs on 51226097 reached turn 250.** Standalone Lite delivered 198 non-Storekeeper Service turns and Full delivered 167. Total Service turns were 846 and 1,092. Lite used 68% of Full's added turn time over Stock. In the matched RHAI5 opening, Lite recorded 124 Storekeeper turns, while Stock and Full recorded zero Service turns. The Stock + RHAI5 run verified the automatic observer recovery in a live game. [Six-run comparison](benchmark-51226097.md)

**Current priority: turn safe customer placements into operating Services.** Across both matched games, bounded Lite delivered 591 non-Storekeeper turns against 509 for qualified Lite, and averaged 7.01 seconds per popup-free turn against 6.31. Retention in Xochicalco and Stavanger drove the largest gains. The two games showed little change in completed customer placement. Keep qualified Lite while tracing the next placement case. [Two-seed results](ai-lite-80-20.md#matched-bounded-policy-result-across-both-seeds)

**Meroë's two-clue cue reached the native Hub bid.** It replaced a single clue for another footprint, raised the bid from 1,367 to 1,398 and strengthened the owned +3 Gold site next to another city's working Bakers. The AI built on the same plot as in the control. The next comparison needs a naturally missed placement to measure the effect on operating Services. [Replay and timing evidence](ai-lite-80-20.md#matched-bounded-policy-result-across-both-seeds)

**The stronger Stavanger guard kept the last Rice and added 52 Innkeeper turns.** The Campus completed at the same time on another +2 Science site. The Innkeeper lapsed late, recovered after the AI put production into the Bakery, and was active in the verified turn-250 save. In the corrected replay, the reusable rule activated only the eligible Campus member of its district family and isolated the deduction to the Rice. The native AI used the safe site again and the Innkeeper was active at turn 190. [Site, contract and Service evidence](ai-lite-80-20.md#stavanger-is-an-independent-supplier-case)

**The wider Lite placement candidate finished both turn-250 benchmarks.** It produced 403 non-Storekeeper Service turns versus 509 for qualified Lite, and averaged 7.04 seconds per matched turn versus 6.30. At Tenochtitlan it placed the marked Entertainment Complex beside Teotihuacan’s Bakers. An Industrial Zone then took the Bakers’ last Rice. Keep the existing released policy and carry the native cue into narrower tests that follow actual supply and building completion. [Matched results and placement evidence](ai-lite-80-20.md#matched-turn-250-result-across-both-seeds)

**Dumbarton placed the Holy Site beside the Tailors and finished the Temple.** The cue raised contract 1350 from 680 to 699 and moved the foundation from 1509 to 1362. The replay reached turn 255 with zero Sacristan turns. Giving the Workshop +12 while the Temple had four turns left moved the preview two turns earlier. The Cathedral and Kotoku-in still won, and the matched production records were identical through the turn-110 replay. [Replay results and control numbers](ai-lite-80-20.md#customer-placement-and-non-storekeeper-services)

**Two native penalties kept the Industrial Zone off the Rice and Flax.** Teotihuacan selected the same contract and founded its district on the +3 Farm site by turn 74. The working Rice still supplied the Bakers on turn 75. The adjacent Entertainment Complex still needed its buyer. [Paired material guard and live readbacks](ai-lite-80-20.md#paired-material-guard-moves-the-industrial-zone)

**The Scottish survey isolated a missed Holy Site placement.** At turn 82, Dumbarton chose to build a Holy Site and owned a legal site beside its supplied Tailors. It built the Holy Site farther away. [Survey and Astra’s stocktake](ai-lite-80-20.md#scottish-cotton-survey-and-paused-handoff)

**AI Lite kept Xochicalco's Sacristan through turn 250.** A city-local feature threshold steered its Hub to an equally strong site and saved 74 Sacristan turns. Across the map Lite gained 41 Service turns and averaged 0.12 s longer per turn, with more supply losses elsewhere. [Matched native readback and full replay](ai-lite-80-20.md#full-turn-250-result-with-supplier-feature-guards)

**Fresh seed 41226091 finished.** Stock, Lite and Full delivered 17, 1,030 and 2,663 matched Service turns, with mean popup-free times of 4.79, 6.23 and 8.26 s. Lite reached 38.3% of Full’s Service gain for 41.4% of its added turn time. The same Lite policy pooled 53.8% and 37.0% over this seed and 31226089. On the fresh map, 19 Lite Bakers and 22 Full Bakers opened beside both Base and a City Center. At turn 250 only eight Lite Bakers still had working Base and a Stage 2 host, versus 20 for Full. Check native supplier protection at reservation in Xochicalco and Teotihuacan. [Results and next cases](ai-lite-80-20.md#independent-qualification-on-41226091)

**Ready customer building trial gained 459 Service turns.** On Small Online seed 31226089, raising the city-local ready buyer signal from +4 to +12 brought Lite to 1,425 matched Service turns, 75.5% of Full’s gain, for 34.4% of its added turn time. Edinburgh’s Granary and the Granary at El Kurru opened working Storekeepers. Last-Base losses also increased. The combined replay keeps +12 and adds the general customer supplier guard. [Ready buyer benchmark](ai-lite-80-20.md#ready-customer-buildings-that-lose-production)

**Fresh Small Online benchmark complete.** On seed 31226089 through turn 250, stock, cached Lite and Full delivered 0, 966 and 1,888 matched Service turns. They averaged 5.42, 6.48 and 8.80 s per popup-free turn. Lite reached 51.2% of Full’s added Service turns for 31.3% of its added time. The earlier exact-input cache run on 301126083 reached 81.0% and 18.8%. Protecting and completing the supply for Bakers Stage 2 is the largest opportunity in the fresh game. The Chalco and Valladolid replays inspect district competition for suppliers and the gap between Builder recruitment and actual repair. [Fresh benchmark and Stage 2 audit](ai-lite-80-20.md#fresh-small-online-confirmation-through-turn-250)

**AI Lite reached the pooled halfway target.** On three matched Continents games, stock earned 206 Service turns, AI Lite 1,319 and AI Full 2,332. AI Lite used 38.8% of Full’s added turn time. It met the Service target on 037 and 053. Seed 041 reached 357 against a target of 546.5. The one-citizen-early trial delivered native site clues in advance and halved supplied Quarter foundations in its matched turn-100 replay. Keep the broader responsive schedule. [Full benchmark](ai-lite-responsive-benchmark.md)

**AI Lite supplier-protection comparison complete.** Across the three matched Continents seeds, AI Lite reached 1,115 Service turns against 206 for stock and 2,332 for AI Full. It earned 43% of Full's extra benefit at 38% of its extra time. On 037, the native Builder records identify exactly which Farm and Wind Farm jobs removed the last suppliers of three Quarters. On 053, protecting Wheat from a Campus gave a Storekeeper another 16 turns. The next matched test measures whether giving a ready producer a local value brings its construction forward. [Per-seed performance and Builder decisions](ai-lite-roadmap-review.md#results-across-all-three-supplier-protection-games)

**AI Lite investment comparison complete.** Across three turn-200 Continents openings the candidate delivered 1,087 Service turns at 4.78 seconds per turn, against 206 at 4.15 seconds for stock and 2,332 at 5.98 seconds for AI Full. The changes improved two seeds and reduced Storekeeper activity on 037. The corrected supplier-protection candidate uses the same openings. [Per-seed results and the next producer experiment](ai-lite-roadmap-review.md#results-across-all-three-investment-games)

**AI Lite qualification, 29 November.** The last completed three-seed comparison delivered 1,115 Service turns with AI Lite, 206 with stock AI and 2,332 with AI Full. AI Lite earned 42.8% of Full's additional Service turns for 37.8% of its additional turn time. The next candidate adds earlier city reviews, stronger guidance for existing trade partners and city-specific building values. In a matched short test, a city chose the needed Textile Workshop over a Library and began construction. The three turn-200 games measure whether those changes open and sustain more Services. [Current candidate, targets and remaining gaps](ai-lite-roadmap-review.md)

**Three-seed Service benchmark complete.** Across nine turn-200 games, stock AI delivered 206 ordinary active Service turns, dynamic native proxies delivered 770, and full CE delivered 2,332. The proxies beat stock on every seed and placed 71/81 Quarters beside owned Base. They added 0.68 s to the mean popup-free turn, compared with 1.85 s for full CE. Keep full CE as the advanced default. The dynamic candidate merits a direct test against the shipped no-CE fallback. Its next opportunity is protecting the last Base deposit, which 28 of its 71 initially supplied Quarters lost. [Per-seed Services, chain development and performance](lightweight-service-benchmark.md)

**Stock-only city adjacency experiment, 28 November.** On the matched Continents opening, the wider vocabulary placed 15 of 20 Quarters beside owned Base by turn 200. Ordinary lightweight guidance placed 9 of 23. Supplied Tailors rose from one to seven. Of 15 foundations with an active target, 13 used that exact tile. Two Storekeepers contributed 72 active turns. The mean popup-free turn rose from 3.89 to 4.05 seconds. Next, examine why two supplied coastal Tailors foundations yielded zero adjacent Harbors at completed Tailors, and how to protect a supplier while its Quarter is in the queue. The candidate remains experimental pending replication. [Site evidence and timings](lightweight-guidance.md#turn-200-placement-and-timing)

**Three-cue lightweight benchmark completed.** On the matched Continents turn-200 opening the candidate produced 3 supplied Bakers, 3 supplied Tailors and 6 weak foundations. Ordinary lightweight guidance produced 8, 1 and 14. The target for Tailors was met; total supplied foundations fell to 6 against a target of 10. The candidate had zero active Services. Keep the ordinary release default. Offline, coast and mountain counts helped distinguish individual sites, and some good and weak sites had identical terrain counts. [Benchmark and stronger-signal survey](lightweight-guidance.md#how-selectively-can-a-city-reward-one-supplied-site)

**Stock Quarter placement, 28 November.** Three matched Stirling replays raised the private preview on supplied Tailors land from +1 to +4 and +7. The best rival stayed at −4. The city needed population 10 for another specialty district until turn 100. During the following fourteen eligible turns, all three games spent production on the same investments and submitted zero Tailors bids. The next candidate keeps the original single-terrain strength and uses up to three terrain cues to distinguish more supplied sites. On the recorded first 80 turns, this distinguished 13 Quarter/site combinations across six cities. [Coverage, cost and matched production evidence](lightweight-guidance.md#distinguishing-supplied-layouts-with-two-smaller-terrain-cues)

**Ordinary-score fallback on the matched Continents seed, 28 November.** Lifting the blanket penalty when a supplied site lacked a safe terrain cue produced 9 supplied and 11 weak foundations by turn 200. The previous frontier candidate produced 7 and 9, and ordinary lightweight guidance produced 9 and 14. Storekeeper activity was 26 turns with the fallback, 10 with the previous candidate and 60 with ordinary guidance. The fallback is the preferred experimental version. [Three-way comparison](lightweight-guidance.md#lifting-the-penalty-when-a-supplied-site-has-no-safe-cue)

**Frontier-aware lightweight placement, 28 November.** Checking unowned land caught the Tenochtitlan Tundra proxy before it could reward the wrong site. Across the fresh matched turn-200 games, foundations without owned Base fell from 14 to 9, supplied foundations fell from 9 to 7, and Storekeeper activity fell from 60 to 10 turns. Keep the ordinary lightweight default. The next comparison should lift the general penalty when a city has a supplied option but cannot distinguish it with a safe cue. [Replay and fresh-seed results](lightweight-guidance.md#checking-the-terrain-reward-against-the-frontier)

**Weak-site penalty and supplied-site correction, 28 November.** On the same turn-one save, ordinary lightweight guidance founded two Quarters beside owned Base out of five by turn 50. A general private placement penalty produced three out of three. Restoring the value of sites with distinguishable Base layouts produced six out of seven. Nidaros deferred a weak Bakers investment and later built beside Base. Tenochtitlan selected a third Tailors site beside Silk, leaving its Base supplier out of reach. Among fourteen previously weak placements, three could already touch a supplier by acquiring just the adjacent deposit, and four lacked a geographical supplier layout on the opening map. [Matched production decisions and land audit](lightweight-guidance.md#starting-with-a-penalty-and-earning-it-back)

**Two-rule placement trial, 28 November.** City-specific private adjacencies combined cleanly without CE and survived reload. Through turn 200 on one Continents seed the candidate produced 12/31 foundations with usable owned Base and five completed Quarters with a working supplier and customer. Two lightweight controls produced 13/30 and 12/28 such foundations and six and seven supplied pairs. Fourteen of the candidate's 19 weak placements followed a review that found no suitable owned site. Keep the current lightweight default. [Matched games, performance and district-choice evidence](lightweight-guidance.md#live-trial-of-signed-city-specific-terrain-cues)

**Lightweight Quarter placement, 28 November.** A city-specific penalty changed a real Tailors production choice in a same-save replay. Two turn-250 games reduced foundations without adjacent Base from 36/71 to 32/71, while completed Quarters with a working Base and customer fell from nine to six. Keep the existing lightweight default. The next candidate is a small combination of stock adjacency rules that favors the right site inside a city with materials. A separate live Flax test found that an improvement-marker bonus activates only once the improvement is present. [Games, isolated decisions and two-map survey](lightweight-guidance.md#discouraging-quarters-in-cities-without-a-base-opportunity)

**Installed AI modes verified, 28 November.** Ordinary CSC guides siting through stock rules for material classes, improvements and mapped customers. Compatible CE adds the full economic planner in single player when **Advanced CSC AI planning** is on (the default). The regular installation passed fresh turn-50 checks in both modes. Each loaded the 38 qualified private adjacency rows. The no-CE game ran zero advanced planner passes, and the CE game ran 49. [Modes, research and installed-build checks](lightweight-guidance.md)

**Two no-CE seeds completed, 28 November.** The main CSC source includes the tested resource-class cue in its ordinary AI connector SQL. Completed Bakers with a working Base and mapped customer rose from 2/33 to 11/37. Actual Service activity rose from 73 to 498 link-turns. Tailors held at one supplied pair across the two maps. Losses of the last viable deposit increased on both seeds. [Matched results, turn times and remaining gaps](lightweight-guidance.md#shipping-decision-after-the-two-no-ce-games)

**Builder and building alternatives, 28 November.** Adding stock supplier-job preferences and major-leader Granary/Lighthouse preferences reduced supplied Bakers customer pairs from 11 to 6 across the matched maps. Six Tailors had working Base, three on each seed. All six lacked an adjacent completed customer. Keep the basic deposit and partner rules as the lightweight default. [Results and an owned coastal Cotton site for follow-up](lightweight-guidance.md#can-ordinary-builder-and-customer-preferences-complete-more-chains)

**Matched advanced games, 28 November.** Every advanced foundation had an owned Base on both maps (31/31 and 30/30 through their common census windows). Stock, lightweight and advanced guidance produced 2, 8 and 22 supplied customer pairs at turn 250 on the first map. They produced 0, 2 and 27 at turn 225 on the second. The second advanced observer was eliminated on turn 242; its turn-240 map is available in Load Game. The full planner averaged 1.72 and 1.41 seconds of processing per turn. [Three-way comparisons and Service outcomes](lightweight-guidance.md#what-advanced-planning-adds-on-seed-171124601)

**Quarter layouts enabled for the single-player publisher, 25 November.**
All four final games reached turn 250 and left verified Load Game saves.
The calibrated planner raised completed customer pairs from 17 to 32
standalone and from 11 to 18 with City Lights. Pairs with working Base
rose from 15 to 26 and from 9 to 18. Pairs with both working Base and an
operating buyer rose from 13 to 18 and from 8 to 11. Supplied City Lights
provider pairs rose from 4 to 12.

Measured guidance averaged 0.84 seconds more per turn standalone and
0.89 seconds more with City Lights. Total time averaged 13.17 → 14.52
and 14.12 → 16.67 seconds per turn. First-founded exact conversion with
City Lights went from 4/40 to 5/61 and remains worth tracking.
[Final turn-250 comparisons](../research/mods/city-lights-ai-placement-20261116.md#final-calibrated-turn-250-qualification).

**Paid customer sites, Problem 1.5.** In the corrected short replay,
Barcelona's Hub offers reached the native cache while its Theater
Square was in production. In Malinalco, a Hub offer reached a city
comparison that chose Tailors on the same tile. The city requested
the tile for Tailors in both arms. It paid 70 Gold on turn 124 in
the candidate, with construction still pending at the endpoint.
[Paid-site replay](../research/mods/city-lights-ai-placement-20261116.md#barcelonas-paid-customer-site-reached-the-native-cache).

Meroë's matched test released a 35 Gold Hub tile beside two working
Bakers suppliers. The city kept its existing Water Park contract, gained
the tile without a purchase by turn 155, and completed the Hub pair on
168 in both arms. Bogotá's City Lights copy paid 30 Gold for a Rural
Community and completed the provider link in both arms. A live positive
CSC offer came later in the controlled Meroë tests below.
[Matched Meroë and Bogotá evidence](../research/mods/city-lights-ai-placement-20261116.md#mero%C3%AB-completed-its-hub-after-acquiring-the-tile-without-buying-it).

When Meroë started with its chosen Water Park complete, it paid 35 Gold
and completed the exact Hub beside working Bakers suppliers. The native
request had already started one turn before CSC's paid Hub bid.
[Meroë purchase and construction](../research/mods/city-lights-ai-placement-20261116.md#mero%C3%AB-bought-the-exact-hub-footprint-with-the-water-park-already-complete).

The revised rotation and paid credit reached Meroë's first comparison on
150. The linked Hub won, the AI paid 35 Gold on 151, and it completed the
exact pair on 154. Both Base suppliers were working through 161. The
rotation-only copy built its Hub on the owned site. The calibrated build
completed the final matched qualification.
[Native choice, payment and completion](../research/mods/city-lights-ai-placement-20261116.md#calibrated-paid-credit-led-to-a-supplied-mero%C3%AB-hub).

Malinalco's 100 Gold Hub offer reached a live comparison on the exact
plot. The city chose a stronger Entertainment Complex by 147,165 Q8.
Its growth preview also had that plot one turn from annexation. The
Entertainment Complex founded after the land became owned with no
purchase event.
[Native contest and expansion sample](../research/mods/city-lights-ai-placement-20261116.md#malinalcos-paid-hub-bid-lost-to-its-entertainment-complex).

**Hattin provider competition, Problems 1.2 and 2.1.** Hattin's
control repeatedly chose a Rural type that was already built. The
candidate's admission scopes reached the native selection. The
Industrial Zone still beat Rural B on plot 425 and founded there
on turn 220. Both Bakers materials were working at the endpoint.
[Matched provider replay](../research/mods/city-lights-ai-placement-20261116.md#the-stock-tree-considers-a-completed-exact-district-type-fulfilled).

**Skedsmo Quarter-first replay, Problems 1.6 and 2.1.** Both copies
finished the Hub beside the existing Bakers with a working Base supplier.
The candidate completed it on turn 229, one turn earlier. The separate
customer-land report now matches the typed purchase request to the
native score packet and Gold debit. [Replay and purchase evidence](../research/mods/city-lights-ai-placement-20261116.md#skedsmo-completed-the-same-quarter-first-layout-in-both-arms).

**Tenochtitlan customer-first replay, Problems 1.2, 1.6 and 2.1.** Both
standalone arms founded the Commercial Hub on turn 154. The candidate
started adjacent Tailors on 163 and completed it on 164, with a working
Base supplier at turn 168. The control built a Water Park first and
selected the same Tailors site later. Tailors had no foundation there by
the endpoint. [Replay and production contracts](../research/mods/city-lights-ai-placement-20261116.md#tenochtitlan-completed-a-customer-first-tailors-layout).

**Sodo matched replay, Problems 1.5–1.6 and 2.1.** Both arms bought
the Rural plot on turn 102 and completed the same supplied
Bakers–Rural pair. The candidate placed Bakers seven turns earlier,
handed off to the planned Rural site on the next pass, and completed
both districts on turn 137 versus turn 128 in control. The candidate's
first exact pair quote came after the purchase. In the original Bakavu
game a Hub reused a tile bought for a Mbanza. Both replay copies used an
owned Hub site beside Bakers. In the original Atzcapotzalco game, the
native Hub purchase request started six turns before a district slot
opened and paid the following turn. Both matched copies finished Bakers
and selected the same owned Hub site after an Aqueduct. The next
candidate compares paid and owned alternatives before a reliably
forecast slot opening. In the matched Kristiansand replay the provider
tile entered the city's borders by turn 164 in both copies, with no
purchase event for it. The candidate's native plot request had started
on 161 and waited through its timeout after the tile was owned. Both
finished the same supplied pair on 179. In the later Atzcapotzalco
comparison, both versions paid 45 Gold for a Hub tile while the city's
slots were full. The candidate's delayed quote found a better owned
option. Both cities eventually built a Preserve on the paid tile.
[Paid customer cases](../research/mods/city-lights-ai-placement-20261116.md#purchase-requests-in-bakavu-and-atzcapotzalco).
[Sodo replay and exact outcomes](../research/mods/city-lights-ai-placement-20261116.md#sodo-completed-the-same-supplied-provider-pair-in-opposite-orders).

**Standalone turn-250 result, 24 November.** The experimental layout planner
raised completed Bakers–customer pairs from 12 to 18 and Tailors–customer
pairs from five to eight. Pairs with both a working Base and buying building
rose from 13 to 17. Exact completions among surveyed layouts that got
started rose from 4/38 to 12/58. Customer-land purchases driven by the
planner are still open. Mean/max guidance time rose from 1.65/3.55 seconds
to 2.75/7.82.
[Full comparison and timing](../research/mods/city-lights-ai-placement-20261116.md#matched-standalone-result-24-november).

**City Lights matched result, 24 November.** Both saves verified at turn
250. Adjacent customer or sales pairs rose from 17 to 24. Pairs with
a working Base and functioning buyer rose from 10 to 14. Goods-provider
pairs fell from 13 to nine. Guidance rose from 1.97/4.92 seconds
average/max to 3.93/8.96. The candidate's two land bids on plot 973
reached CE scoring. The district was built in both arms and the bid
had no matching purchase. The mature-save performance check is pending.
[Matched City Lights evidence](../research/mods/city-lights-ai-placement-20261116.md#matched-city-lights-result-at-turn-250).

The adjacency screen skipped five mature City Lights forecasts in a
same-save player pass. All four passes generated identical bids and saved
plans. Average pass time fell from 2.58 to 2.51 seconds.
[Guidance processing time](performance.md#quarter-layout-campaign-24-november).

**24 November — Problems 1.2 and 2.1, protect both footprints.**
The latest candidate also compares owned and purchasable customer sites,
remembers a priced layout across saves, and protects its last usable Base
from a rival district. A Stage 4 buyer extends that protection to its last
Specialty. The supplier protection shares the plan's existing deterrent and
keeps its positive district bids intact. A fixture verified that a second
usable Base releases the first tile. The economy suite passes 222 checks.
The matched Continents replay recorded a customer-first handoff. Mbanza
Kongo founded its Commercial Hub on plot 1615 on turn 93. On turn 94 the
candidate repriced the missing Bakers on the original plot 1690 at 73.8
native utility. Delhi founded Tailors on plot 940 on turn 96. Its proposed
Harbor was still locked at turn 100. Both arms built those same first
districts. The control reached 125. Civ reported an in-page exception at
turn 100 in the treatment, so the comparison covers turns 91–100.

The separate turn-100 customer-land control reached 140 with 17 observed
plot purchases. The first treatment protected a supplier at turn 103.
The publisher then failed while collecting readbacks because its receipt
counter had no entry for planned supply. The corrected publisher assigns
four readbacks to each encountered cost type. The repeat completed both
arms through turn 140. The full-game candidate also fixes an accounting
error on purchased customer sites. Part of the site's value can fund the
purchase bid, with the remainder discouraging a competing district. The
old code copied the original amount back into the deterrent after the
split. A regression now exercises both bids together. All 223 economy
checks passed at that revision. The current suite passes 224 economy checks
and eight publisher checks, including network-mode gating and tie resolution
when two Quarters plan the same customer. Live purchase through customer construction and improved
full-game pair conversion remain open.

From turns 103–140 the control founded one Bakers and one Tailors. The
candidate founded two Bakers and four Tailors, all on sites it had priced.
Of 41 distinct proposed layouts, none completed both planned districts or
a named substitute. Addis Ababa founded the intended Tailors and its
planned Hub tile subsequently went to Ruhr Valley. At turn 140 the control
had 15 non-City-Center customer pairs with working Base and the candidate
had 13. The candidate added 0.907 seconds per turn on average across the
five AI players. Its extra Tailors pair was a sales-only Upapitha. Each
arm had one Tailors pair with a working Base and buying building. Bakers
had four such pairs in the control and two in the candidate. [Matched results and timing](../research/mods/city-lights-ai-placement-20261116.md#where-did-the-second-district-go).

A follow-up to the pinned comparison corrects how an empty customer
footprint is released. Previously an alternate with equal map adjacency
could cancel a bid even when its purchase price or its later unlock made
it a poor substitute. The candidate now reuses the partner ranks it already
calculated. An alternative for the same seller stage must reach 90% of the
first site's rank. The higher-ranked substitute takes precedence, with plot
ID breaking ties. All 225 economy checks pass. This change is outside the
v12 replay and v13 full-game pins and needs its own live comparison.

The customer-first handoff also lost an eligible Quarter when that city
still had to buy its plot. The first planner could bid for the unowned
site, then the second planner looked only at the city's owned BUILD
targets once the customer stood. Both now use the same priced frontier
eligibility, including research, an available slot and a confirmed buyer.
A regression follows one plot from customer foundation through purchase
eligibility and owned-site admission. The Quarter bid carries the invoice
once. In-game purchase and construction on this path still need observation.

The revised-cap baseline modeled 20 strong Quarter–customer pairs. One
completed both planned districts. Short replays verified the provisional
cost on both Quito tiles and preserved Panama's higher-scoring Campus.
Quito's matched one-slot replay narrowed the closest Tailors loss from 60
to 50 utility. Neither arm built the pair. The trace exposed an extra
deduction from the prospective footprint cost, now fixed. The matched tests
without City Lights and at earlier Quito preserved 120 and 53 foundations,
respectively. The fresh scout found Delhi's Tailors losing to an Industrial
Zone by 7.18 utility. The matched replay follows that Tailors–Harbor plan
and Mbanza Kongo's customer-first route. The capacity and build-order
forecasts have offline coverage.
[Current placement evidence](../research/mods/city-lights-ai-placement-20261116.md#both-footprints-before-either-foundation).

**22 November — Problems 6–12 qualification complete.**
All three benchmark pairs reached turn 250.
The guided AI operated 54 Services for 3,012 shared observed link-turns,
compared with one Service for 54 link-turns with stock decision-making.
The publisher averaged 1.25 seconds per turn and peaked at 2.89 seconds.
All ten current decisions have representative live evidence. The matched Kish
replay verified Divine Right through Sacristan operation. The controlled
Hagmatana replay verified the Broadway tile bid through construction and
payment. Tailors material timing and Dockmaster remain visible coverage gaps
in the ordinary games. Problems 6.2, 9.2 and 12.2 remain deferred.
[Matched results](../research/mods/csc-ai-stage-investments-20261121.md#combined-benchmark-results).

**21 November — Problem 5 verified.** The data-driven customer bid
reached both native building selectors in ordinary Québec play.
The AI bought the Lighthouse on turn 160 while building a Commercial
Hub. The endpoint verified both sides of the Workshop exchange and
eight working Bakers pairs. Matched Lighthouse and Granary replays
independently verified both paths. Problem 6 remains queued.
[Customer results](topics/csc/producers-and-customers.md#qu%C3%A9bec-bought-its-lighthouse-while-building-a-commercial-hub).

**21 November — Problem 4 verified.** The fresh Continents game ended
with 16 working Mills and four Workshops. Stockholm completed the
Workshop after a native comparison. Opango's Flax job was offered while
the Water Mill was under construction.
[Producer results](topics/csc/producers-and-customers.md#the-integrated-producer-policy-in-a-fresh-continents-game).

**21 November — Problem 3.2 verified for the tested assignment paths.**
The integrated loan restored Axum's Bamboo and both material effects.
In the ordinary matched Continents games, Edinburgh's Pasture was built
38 turns earlier with the loan. A separate integrated replay completed
Mashhad's Pasture with its assigned Builder before the unit moved to
another job. Retain broader finishing measurements in the next ordinary
games. [Matched evidence](../research/mods/csc-ai-axum-builder-availability-20261120.md).

**20 November: Axum lost and then recruited the same Builder.** The replay
showed the charged Builder ending turn 152 unassigned after a failed
protection check. Axum re-reserved Bamboo and recruited it on 153, then
built the Sawmill on 154. The original outage had already spent much longer
waiting for an available Builder. Track recurring delays alongside Problem 4.
[Worker and operation trace](../research/mods/csc-ai-axum-builder-handoff-20261120.md).

**20 November: all three Continents variants reached turn 250 on the
updated dev CE build.** Both tuned variants finished with 27 working
supplier plots and 13 Storekeeper chains. The finishing scheduler
delivered two updates for one Barley Farm, and both tuned runs repaired
it on turn 119. The earlier Kish replay reproduced its repair gain on the
updated build. Sole-supplier repair finishing is now on by default with
a compatible CE build. Pangaea is deferred.
[Port and matched results](../research/mods/csc-ce-steam-26595377-port-20261120.md)

**19 November: opt-in finishing restored Kish's sole Flax supplier.**
Both replay arms opened on 166 with the same on-site Builder and operating
Water Mill. The opt-in arm advanced the existing repair once and the Builder
completed it on 166. The scheduler-off arm stayed pillaged through 170.
The same Builder's new Farm at Olympia moved from 168 to 169.
[Matched finishing-only replay](../research/mods/csc-ai-material-development-matched-20261118.md#finishing-only-replay-from-the-same-kish-assignment).

**19 November: Fractal dispatch logged more work and supplied fewer buyers on time.**
At the common turn-240 boundary, the baseline supplied 18 of 20 eligible
buyers within 15 turns, and the treatment supplied 17 of 20. Treatment
logged 27 new improvements and 10 repairs, up from 25 and 8. The treatment
reached turn 250 and closed cleanly. The baseline had observations through
240 and a verified save at 200.
[Matched snapshot comparison](../research/mods/csc-ai-material-development-matched-20261118.md#fractal-dispatch-comparison-at-verified-snapshots).

**19 November: integrated Builder dispatch restored Kish's Flax.**
Both arms used the same CSC Lua. With the new CE consumer, native AI
recruited Builder 4390912 on 165 and repaired the sole Farm on 166.
The control's Flax was still pillaged at 175. Umma's next two Farm jobs
each finished two turns later in treatment.
[Packaged decision and work evidence](../research/mods/csc-ai-material-development-matched-20261118.md#the-integrated-policy-restored-kishs-flax).

**19 November: Quebec priced Specialty work during Café construction.**
CSC published three offers of 16,796 Q8 for the same Berries Plantation.
Both matched arms reserved the repair on 164, recruited a Builder on 165
and still had pillaged Berries at 166. The Café had opened on 163.
[Matched queue and repair evidence](../research/mods/csc-ai-material-development-matched-20261118.md#quebecs-specialty-bid-before-the-cafe-opened).
An archived Continents game gives a physical construction-period example.
Aachen built its adjacent Honey Camp on 195 and completed the Café on 196.
[Aachen production and work records](../research/mods/csc-ai-material-development-matched-20261118.md#aachen-built-a-specialty-supplier-before-the-cafe-opened).

**19 November: Kish's Builder repaired the last working Flax supplier.**
The matched probe recruited a Builder on 172 and gave the assigned worker
one finishing opportunity on the Farm on 173. The Farm was working at
175 while the passive control's remained pillaged. The Water Mill kept
operating in both. Isin's Ziggurat recruited the same Builder two turns
later than in the passive control. The integrated CE and CSC policy is
the next verification step, alongside the Specialty construction replay.
[Physical repair and trade-off](../research/mods/csc-ai-material-development-matched-20261118.md#kish-completed-the-repair-before-the-next-reassignment).

**19 November: Kish dispatch and Umma recovery tested on matched saves.**
Kish chose the Flax repair twice and made 20 unsuccessful Builder searches
in both arms. The Farm stayed pillaged through turn 175. At Umma, the
new CSC rule offered a Quarter repair while both legal Wheat deposits
were bare. CE considered it and found a duplicate when stock nominated
the repair on 214. Both arms were still down at 215.
[Matched replay evidence](../research/mods/csc-ai-material-development-matched-20261118.md#kish-dispatch-and-umma-recovery-prerequisite).

**19 November: the active-buyer Fractal reached turn 250.** It worked 21
distinct plots versus 17 in the previous candidate and 16 in the tuned
control. It finished with 15 working suppliers, versus 18 in both reference
runs. The game received the earlier Farm score at Kish and completed the
Farm on the same turn as both references. The 19 active-buyer samples cover
eight Base jobs and seven eventually received work. Of 205 Builder offers,
seven reached native initialization. Two were cancelled and five had only
submissions recorded. Two of their plots received work through later jobs.
[Matched results and exact contracts](../research/mods/csc-ai-material-development-matched-20261118.md#candidate-10-active-buyer-test).

**19 November: the fresh Problem 3 candidate closed at Online turn 250.**
It worked 17 distinct plots versus 16 in the matched tuned control. New
improvements rose from 15 to 16. Four repair events were on one plot,
compared with three repairs on three control plots. Both ended with 18
working suppliers, out of 23 and 24 respectively. The candidate repaired
an Aztec Wheat Farm on 209 and restored two Storekeepers on 210. At Kish,
the Textile Workshop finished on 103 and its legal Flax remained bare
at 250. The next code reads the active producer queue so Builder jobs can
prepare Base and Specialty suppliers while their buyers are under construction.
[Matched results and follow-through](../research/mods/csc-ai-material-development-matched-20261118.md#candidate-09-fresh-endpoint).

**18 November: the first Problem 3 matched pair reached Online turn 250.**
Distinct worked material plots fell from 16 to 15, and eligible working
plots fell from 18/24 to 12/20. New improvements fell from 15 to 14, while
repair events rose from 3 to 5 across 2 distinct plots. Average publisher
time was 1.321 s in the control and 1.322 s in the treatment. The treatment
recorded 674 positive improvement-score writes and 133 Builder offers.
The higher ceiling advanced Kish's Tailors reservation by four turns in a
paired replay, with the Farm still bare at the endpoint. The separate
Irrigation offer reached the native comparison. The corrected follow-up
submitted four exact Builder bids and matched the control's 15 worked
plots through verified turn 240. The test stalled at 242 and the verified
turn-200 save continued to 250. The combined treatment worked 15 distinct
plots versus control's 16. It repaired three plots in six repair events
versus control's three plots in three events, with working shares 18/22
and 18/24 respectively. Kish's Flax repair completed at 248 after a
fresh native recruitment. The earlier sponsored offers remained at submission.
[Campaign and native boundaries](../research/mods/csc-ai-material-development-matched-20261118.md).

**19 November: the worker replay identifies Kish's missed handoff.**
Its charged Builder switched from a 210-utility Tailors Farm to Umma's
581-utility Mine at equal native priority. The controller and charge
were observed after the switch. Earlier nearby Builders had already
processed their turns. The next same-start run tests an exact backup
production quote when the native job fails to recruit an available Builder.
[Kish trace and candidate](../research/mods/csc-ai-material-development-matched-20261118.md#kishs-worker-was-reassigned-to-umma).

**19 November: both backup production bids reached the game.**
Candidate 08 recorded four native Builder receipts through turn 160,
including two earlier contingency bids. It had worked 14 distinct plots
versus 13 in the control. Shadow's outage interrupted the run after its
verified turn-185 boundary. The controller matched all 176 retained
rows of the turn-150 save and finished at 250. The recovered game
worked 23 distinct plots versus the control's 16, with 20 versus
15 new improvements and six versus three repair events. The working
supply was 19/27 versus 18/24. The subsequent fresh candidate 09 adds
the value of Services that a single material job can restore.
[Recovery and valuation scope](../research/mods/csc-ai-material-development-matched-20261118.md#value-the-service-that-the-job-would-restore).

**18 November: native follow-through verified for an exact Tailors supplier.**
Main CSC values material jobs from live transactions, and the Fractal candidate
reserves Mycenae's Sheep Pasture two turns earlier. Both arms finish it on 169.
Candidate save readback verifies the working supply at 183. Tenochtitlan's
Farm request rises from 147 to 155 and still waits for an available Builder.
[Material pricing and follow-through](../research/mods/csc-ai-material-job-followthrough-20261118.md).

**18 November: Problem 3.1 replay reproduced the Angkor Thom supplier gap.**
The legal Sheep Pasture received the exact +26 and +64 native score writes.
Both arms opened the same Mine job and reached turn 112 with bare Sheep.
Native recruitment can run across cities, and a charged Builder was observed
one tile away. Trace the next economically competitive job at admission.
[Replay and AI mod comparison](../research/mods/csc-ai-material-development-audit-20261118.md).

**18 November: the joint guidance optimization is verified on Pangaea.**
Exact plans are reused within a forecast. The turn-200 comparison matched
bids and forecasts for both tested players. The fresh 250-turn run lowered
average guidance time from 2.60 to 1.55 seconds and peak time from 6.20 to
3.45 seconds. All 25 original-AI Quarter foundations matched the reference.
[Performance results](../research/mods/csc-ai-joint-guidance-performance-20261118.md).

**18 November: positive Wonder site guidance is implemented.**
Mapped Wonders get a bounded preference beside supplied or supply-ready
Quarters, through CE's existing legal Wonder plot score path. The stronger
calibration offers 8, 16 or 24 utility, capped at 1/12 of the native score.
Pangaea reached turn 250 and published offers in 173 packets, with zero native
matches or boosts. None of the 15 observed distinct original-AI reservation
keys was next to an owned Tailors Quarter. Next qualify a positive receipt
on a map state with a verified eligible site.
[Trace, score limits and verification](../research/mods/csc-ai-wonder-placement-20261118.md).

**18 November: Bakers and Tailors Service catalogue and remaining modifier families implemented.**
The standard pair has 10 Service variants and 33 effect bindings. The
Horticulturist brings the optional Leugi configuration to 11 and 35. Housing
uses a bounded city-growth proxy priced in native Food utility. Tailors Wonder
effects use the exact completed host and the existing producer/supply/civic
forecast. 156 economy and 21 Fashion House gameplay checks pass. Live bid
calibration and full-game timing remain open. Citizen slots are catalogued.
[Coverage and verification](../research/mods/csc-ai-bakers-tailors-service-catalogue-20261118.md).

**18 November:14.3 first Service-valuation slice is implemented and native-checked.**
Gameplay attachments supply the effects/gates; native growth/pseudo-yield quotes
price growth, class-specific GPP and ordinary venue Tourism. Faith/eligible ship
output use bounded current-output estimates and native yield prices. At100,
two Bakers calculated bids gain11.79utility; two Tailors lose2.68 by delaying
another chain two turns. Shared-controller100/250 checks close/restore at0turns;
154 economy and13 timing/controller checks pass for the first slice.
Diagnostic cost adds
0.069s at100 and0.425s in a nine-chain mature player pass; whole-turn cost awaits
the next full run. Requires the new optional CE APIs; older CE keeps ordinary
forecasts. [Implementation/results](../research/mods/csc-ai-service-valuation-implementation-20261118.md).

**18 November: Problem2.1 is complete at the integrated Bakers/Tailors scope.**
All six matched Online250 games qualify/restore. Physical links75→86; customer
after Quarter45→56, with Bakers35→42 and Tailors10→14. Customer-first totals stay30.
Classified connections28/50→39/61. All69 guided Quarter foundations have Base.
Mean guidance2.321→2.451s(+0.130s); maximum7.044→5.882s. Same-state timing and full
source/input/v3 audits pass. Fractal produces an active Dockmaster and Sacristan.
Astra agrees with closure. No additional tuning change or full run is needed.
[Results, map variation and completion audit](../research/mods/csc-ai-customer-scheduling-20261117.md).

The customer-placement goal, including the initial 3.1–3.3 census, is complete.
Seven treatment endpoint Quarters had working Stage 2 producers with no working
Base supplier. Both families offer 26 utility for producer-only supply and 56
with a working customer too.
No fresh full game is scheduled. The qualified
CE fork remains necessary; no upstream PR has been made. Keep the follow-ups on
customer-first efficacy, coastal opportunities and Service pricing on the roadmap.

## Earlier checkpoints (historical)

**New-chat entry point: [handoff](HANDOFF.md).** It distinguishes implemented
work from remaining AI gaps and preserves operating instructions.

**Active customer-placement goal:** first pair-first scheduler is implemented
and131 economy checks pass, including Astra's hint/invalidation corrections.
The matched150–155 arms completed/restored, broadening group visits68/92→92/92
with identical forecasts and all44 choices/scores preserved. The100–130 missed-
opportunity control100–130 completed/restored; its treatment diverges from108
and its recorder hits the32-matrix limit129. The held game is safely closed and
restored, with failed capture retained. Buffalo150–160 both arms qualify: the
fresh+62.414utility residual lands in the exact156 comparison, stronger ordinary
site still wins/founds158, and further Hub offers stop. Coverage123/164→164/164,
same474 forecasts,100/100 types/sites retained, average2.579→2.480s. Magdeburg's
combined-edge0/1 gate changes the chosen Hub from unlinked2377 to linked2227;
each founds151, both close/qualify. Zero also disables the Lua graph edge, so
this is combined-system evidence. Six serial fresh games now compare current
control/candidate on the three preselected maps. First Continents control closes/
qualifies250, preserving all1,844 prior native choices/scores and20 physical
non-City-Center links. New confirmed comparable placements connect8/16; guidance
1.976s average/4.025s max. Candidate restarts freshly after an optional100 save
permission refusal; failed attempt closes/restores0 and is preserved. The
tested observation fix records zero-request ancillary refusals and continues,
keeping endpoint/post-request checks strict. Frozen tuning is unchanged.
Passive legal-set/native
lineage adds no worlds; opportunity/capture and retirement checks pass.

**First matched outcome:** Continents250 completes both arms:20→34 non-City-
Center links; confirmed comparable foundations8/16→17/20; Hubs3→6, Theaters2→4.
All25 candidate Quarter foundations have Base,23 at+3+. Mean/max guidance rises
1.976/4.025s→2.362/5.505s. Pangaea control now completes/qualifies250:24 Base-
adjacent Quarter foundations,23 at+3+,32 non-City-Center links,10/14 comparable
connected foundations; guidance3.028s average/7.044s maximum. Its matched
treatment is running under parent5067. The earlier read-only context-discovery
interruption is preserved; controllerc7bf6b2b handles it within existing bounds
(76 focused tests, one skipped). Exact duplicate closed packages and redundant
failed-attempt checkpoint saves were retired. Keep policy frozen through
the remaining pairs, then profile the same mature state if cost recurs. Astra's
capture-history reporting correction uses complete material totals; it resolves
the lone false missing-Base flag. [Results and review](../research/mods/csc-ai-customer-scheduling-20261117.md).
**Second pair completed:** Pangaea has32→28 links and16→18 Quarter-first links;
Tailors foundations6→3 explain its12→6 links. Comparable connected foundations
10/14→13/24, mean/max guidance3.028/7.044→2.638/5.821s. Both close/qualify250.
Across two maps, links52→62 and mean guidance2.502→2.500s. Four native linked
misses receive their corrections and still lose. Both Base0 flags are inherited
untuned-observer Quarters; the CL+3-versus+6 tradeoff has+23.49utility of ordinary
economic support and the other site is used later. One Hub scheduling window
remains for follow-up if the final outcomes warrant it. Fractal
control now completes250:23 links,16 Base-adjacent/+3+ Quarters,10/20 comparable
connections,1.959s average/4.292s max. Five games qualify; the final Fractal
treatment is running under5067. Policy remains frozen; completion is still open.
Only the main CSC adapter differs, with SQL+1/CE/economic coefficients fixed.
Targeted changed-choice/foundation/stronger-site controls and three fresh matched
Online250 outcomes remain required. [Goal, gates and preselected seeds](customer-placement-goal.md).

**Astra's implemented2.1 slice:** prioritize fresh reference/challenger pairs
across more city/types at the same16-world budget; preserve candidate identities
with fresh validation, SQL+1 and normal competition. Short matched replays should
qualify comparison-time coverage and selected foundations before broader joint
planning/acquisition. Those short gates now pass above; full outcomes are being
measured. Services stay deferred.
[Recommendation](../research/mods/csc-ai-customer-coordination-review-20261117.md).

**Perth trace completed, Problems1.4/1.6/2.1:** all20 matched positive Tailors
comparisons consume the exact published score and lose to a higher district.
No Tailors winner/request exists. The site reaches+2 at143 and+3 only204;
its earlier weak band and ordinary economic estimates explain low bids.
Removing only the quality cap would not reverse those20 numeric comparisons.
Next: audit ordinary Quarter income/cost and staffed-footprint pricing against
the competing investment; prospective Services stay deferred. No reservation
rewrite or blanket bonus is indicated by this case. Recorded-only investigation;
no game was launched. [Perth audit](../research/mods/csc-ai-perth-followthrough-20261117.md).

**Latest continuation completed:** post-restructure Continents250 closes/restores
exit0.23 Base-adjacent foundations,21 at+3+,eight Storekeepers/three Innkeepers,
36/36 exact native Quarter bids and1,204 customer score writes. Government and
Policies pass at25 with BRS/EPC. Guidance averages1.97s/max3.86s over250 turns.
Customer directions meet in20 physical district links (12 Quarter-first/eight
customer-first), after deduplicating capture. Hubs connect3/16, Entertainment/
Hippodromes1/10, Holy Sites1/7, Theaters2/31, Harbors0/13; CL urban sales7/28.
[Per-type counts and correction](../research/mods/csc-ai-customer-placement-breakdown-20261117.md).
[Run, comparison and diagnostics](../research/mods/csc-ai-restructure-regression-20261117.md).

**Dockmaster survey completed:** current50/250 and earlier Fractal250 zero-turn
inspections all close/restore; a previous Continents capture adds a third map.
Fractal has two good owned layouts (Opis/Karkar); current Perth has improved Base
and Harbor/Lighthouse beside an unbuilt+3 Quarter site with42 native score writes.
Current Dallas's promising+4 Harbor layout appears249. No actual Tailors/Harbor
pair developed. The later Perth audit above resolves its main delivery question.
[Survey and cases](../research/mods/csc-dockmaster-opportunity-survey-20261117.md).
Those Dockmaster surveys are closed. The newer authorised customer-placement
goal and active replay are described at the top of this file.

**Continuation audit with Astra:** main Quarter/customer scoring and material
protection have native uptake. The clearest code boundaries are customer land
acquisition, persistent joint layouts and limited alternative-site coverage.
Good-site rejection and split customer skip causes need better observation.
The matched regression above follows that recommendation. [Capability audit and diagnostics](../research/mods/csc-ai-continents-capability-audit-20261117.md).

**17 November — Continents analysis complete; further games paused.**
The integrated model founded **22 Quarters**, all with Base materials;20 rated
+3 or better. All82 native Quarter wins matched the published bid. Eight
Storekeepers and two Innkeepers operate at250, with1,101 verified Storekeeper
chain-turns over the game. Tailors customer coordination remains weak: four
working Workshops, no adjacent Harbor; the Temple-connected Quarter lacks its
Tailor building.

Guidance wall time across five AI players averages **2.03s/turn**, maximum4.61s,
with complete250-turn coverage. Late-game average is2.98s. Native managed
refresh separately averages12.25ms. Repeated repricing deserves further profiling.
[Full analysis and comparison](../research/mods/csc-ai-ordinary-economy-continents-20261117.md)
· [Timing method](performance.md)
· [Gameplay changes and human QA](../research/mods/csc-economic-integration-manual-qa-20261117.md).

Pangaea was stopped at Henno's request after its verified75 boundary; Fractal
has not started. Test processes are stopped, temporary packages archived and
original mod preferences restored. The three-game goal remains paused and
incomplete. This analysis request authorises no new games or tuning changes.

## Earlier checkpoints

**G3,17 November — joint route events and amenity pooling implemented.**
The shared scheduler now feeds one observed-network evaluation. Material
thresholds come from native definitions; future jobs reuse central ETAs. Native
paid counts anchor combined city amenity quotes. Coverage expiry creates no
invented trade loss or modulo32 gain.64 transaction/113 economy tests pass;
mature replay passes22 chains/five players/43 routes with226 bounded evaluations,
original10,954 native rows and42,210 population readings, closed/restored0.
Next: affected-customer closure/adjacency,
native overlap/residual and full performance. No new live customer residual.
[Implementation and assumptions](../research/mods/csc-joint-route-economy-20261117.md).

**G3,17 November — shared observed-route kernel qualified.**
Gameplay scanner and route previews now read actual native payout/gate definitions.
A zero-turn replay matches67-city legacy packets,43 actual route timers and the
original10,954-row native graph; closed/restored exit0. Preview fixes cover Tailor
producer damage and transaction Gold off. Astra caught a stale-packet/new-operation
duration case, now guarded/regression covered. Next: connect route counterfactuals
and combined amenity pricing to the shared ledger, then complete live customer
worlds and native residual delivery. SQL preference1; Services remain deferred.
[Definition authority, native trace and QA](../research/mods/csc-observed-routes-20261117.md).

**G3,16 November — observed ordinary staffing qualified.**
The model now reads native citizen-yield definitions and actual assignments,
excluding Service rates and assumed future workers. Native trace separates
per-worker yields from slot capacity. A zero-turn mature-world pass observes28
workers/30 ordinary streams across22 chains; the10,954-row native graph and
67-city population refresh match, session closed/restored.40 transaction and113
economy tests pass. Next: actual route income/import loss and the complete
candidate-world facts, followed by native residual attribution/delivery.
[Staffing mechanism and evidence](../research/mods/csc-observed-specialists-20261116.md).

**G3,16 November — joint customer ledger foundation implemented.**
One scheduler now shares building investments and city queues across affected
Quarters, and pools population targets before rounding. Astra's review caught
two shared-investment cases, now regression covered: jointly profitable producers
and automatic links to a shared customer. Live world construction, observed
routes/staffing, adjacency changes and native residual are the next dependencies.
[Implementation and coverage](../research/mods/csc-joint-customer-ledger-20261116.md).

**1.4 / 2.2,16 November — directional material model qualified.**
Five relationships/45 Gold+M&C legs now drive native arguments, actual input
hosts and AI income/protection. Gold/M&C graph parity and end-to-end ownership,
worked-plot, replacements and damaged-host tests pass. Thirty native lifecycle
observations qualify damage/repair; cached UI building yields can lag live payout.
The final22-chain current-reader smoke matches all10,954 native rows and67-city
population refresh. SQL preference stays1; Services stay deferred. Next G3:
one joint customer forecast with shared investments/rounding and observed routes
and staffing, then native overlap/residual and mature-empire performance.
[Material implementation and evidence](../research/mods/csc-material-transaction-catalogue-20261116.md).

**1.4 / 2.1,16 November — fixed building exchange migration verified.**
Nine external/local relationships now own their payout legs and native gate
templates in gameplay SQL. The model reads actual amounts and distinguishes the
recipient building from the investment enabling it. Gold on/off, replacement,
alternative-Mill and changed-amount tests pass. Corrected zero-turn250 replay
matches all10,954 CSC native effect rows, including Services/material effects,
and the67-city population refresh. Closed/restored normally. No intended gameplay
payout or gate change. [Goal and remaining scope](ordinary-economy-goal.md).
Directional materials, joint customer valuation, observed routes/staffing and
native residual attribution remain in progress. SQL preference remains1.

**1.4 / 2.1,16 November — population building economy aligned and regression checked.**
Astra's audit exposed independent Stage3/4 partner lists, hardcoded model terms
and customer-host gate differences. Gameplay-owned transaction headers/payout
legs now generate population metadata/native arguments; the AI reads those terms.
288 offline worlds match the QAed source; four selected native graphs match
exactly. A zero-turn250 replay matches42,210 property/bit readings across67 cities,
with active Stage3 and Stage4 exchanges;269 structural rows match, exit0/restored.
[Exact gameplay changes and manual QA](../research/mods/csc-population-transaction-catalogue-20261116.md).
Fixed/local exchanges, materials, observed trade/staffing and joint customer-site
valuation remain open in the [economic contract](../integrations/csc-economic-contract.md).
No new live customer residual adapter is enabled; SQL private adjacency remains1.

**2.1 native Hub replay complete.**20 targeted selector matrices100→125 show
Aberdeen's legal Gold2 alternative loses47.828 utility despite receiving the
SQL bonus; other site costs outweigh intrinsic value. Napata's alternative trails
5.063, but live adjacency isGold1, correcting the older inferredGold2 tie.
Future building value is a city/type subtotal shared across sites. Next: complete
the remaining ordinary-economy contract and measure native CSC overlap before
publishing a joint customer transaction residual. No active game or upstream PR.
[Native evidence](../research/mods/csc-ai-customer-transactions-native-20261116.md).

**2.1 Commercial Hub audit,16 November — recorded data only.**
Of19 Hubs, three already touch Quarters and six have no completed Quarter within
reach at native selection. Two further cities have credible matching-Gold
footprints: Aberdeen788 beside Bakers789 and Napata1751 beside Bakers1826.
Ordinary base Gold reconstructs to2, matching chosen Hubs; native losing scores
and exact counterfactual legality remain unrecorded. No extra Lua Hub offer is
published in either choice window: existing supplier links rely on native SQL.
Aberdeen788 later becomes a good Tailors, an important footprint trade-off.
CL's rural districts impose−1 Gold on Hubs/Harbors and must be included.
Next2.1: price/support customers of built Quarters while preserving adjacency
and future Quarter footprints. User session preserved; no replay or policy change.
[Cases and full19-decision audit](../research/mods/csc-ai-commercial-hub-audit-20261116.md).

**Small Dockmaster siting step implemented,16 November —1.2/1.4/2.1.**
Tailors +1 can bid beside a completed owned Harbor; Base, positive economics,
protection and native eligibility still apply. Initial/full/grace screens share
the exception. Harbor-first Tailors material guidance rises8–16→16–24 utility,
keeping32 aggregate cap and strict best ordinary adjacency (0 versus3 gets0).
95 economy/Lua tests pass; no new game. Full prospective Service valuation is
queued as14.3; the existing narrow Stage2 economic stream estimates are unchanged.
[Parameters and evidence](../research/mods/csc-ai-dockmaster-siting-20261116.md).

**Customer-first Continents250 completed,16 November —1.4/1.6/1.8 and2.1.**
21 AI-founded Quarters (14B/7T), all Base/+3+, eight+4+, six both materials;
88/88 native best comparisons match. Endpoint22 completed includes a captured
Base-less Tailors. Active markers:8 Storekeepers,2 Innkeepers,2 Sacristans;
Dockmaster/all Stage4 zero. Native Storekeeper audit879 chain-turns/nine sources.
All ten censuses pass; game and three zero-turn surveys close/restored exit0.
No active test game or upstream PR.
[Results, coast diagnosis and comparison](../research/mods/csc-ai-customer-first-continents-20261116.md).

**2.1 customer-first guidance lands.**2481 receipt windows contain score writes;
21 customer/provider foundations use previously offered targets,13 with a write
on the recorded native-choice turn. Contributions8–16 per supplier city/type,
cap32; actual maximum26. Existing Quarter links still rely on native SQL.
**Next gap:** joint Quarter/Harbor plans and preserved customer footprints.
Dumbarton's open Tailors/Harbor pair rates+1; its Harbor0 ordinary Gold versus
best3 causes our strict best-adjacency gate to withhold the preference. Selkirk
also rates+1 with unowned water/full present capacity. Pasargadae builds a good
coastal Tailors35, but Fishing Town54 occupies adjacent water and both Harbors
are two tiles away. All seven new Tailors have working Workshop/improved Base;
none has adjacent Harbor. This is spatial coordination before Lighthouse bids.
[Implementation](../research/mods/csc-ai-customer-first-planning-20261116.md).

**2.1 City Lights inspection,16 November:** its loaded SQL adds urban/rural
preferences, AI-only Food/Gold adjacency, rural construction and urban economic
assistance. Generic Borough adjacency reinforces CSC co-location; no loaded rural
adjacency penalty targets CSC Quarters. Keep CL settings fixed in comparisons.
No tuning change or game launch. [Details](../research/mods/city-lights-ai-placement-20261116.md).

**2.1,16 November — data-driven native customer adjacency repaired.**
The last game misses six Stage3 transaction edges and18 City Lights sales-tag
edges. Native rules now derive from existing gameplay registries/tags, with no
AI-maintained partner list; offline and live-loaded coverage are48/48.
Matched150→155 replays show
the default+1 changes the actual Hub selector from a nonadjacent site to an empty
riverside site beside Bakers. +4/+8 choose the same site; retain+1. A separate
final-graph cold-load matches175 structural rows and closes/restores exit0.
Measure ordinary-game follow-through
with the complete graph before extending post-foundation customer adapters.
[Coverage and native values](../research/mods/csc-ai-native-customer-signal-20261116.md).

**16 November,2.1 Innkeeper follow-up:** two Innkeepers share one supplying
Bakery. Ten functioning Bakeries exist, but only one Bakers Quarter has adjacent
Commercial Hubs (two, both with Markets), despite22 Hubs built overall. Extra
customer-layout offers are sourced from prospective Quarter bids and cease for
existing Quarters; SQL adjacency remains active. Extend ongoing customer plans
around existing Quarters, including riverside Hubs as well as Harbors. Innkeeper
Service premiums remain unpriced. No tuning change or game launch.
[Counts and source coverage](../research/mods/csc-ai-calibrated-continents-20261115.md#innkeeper-follow-up-16-november).

**Completed calibrated Continents250,15 November —1.4/1.6/1.8:**23 foundations
(13B/10T), all Base/+3+,10 at+4+, five both materials.63/63 native best bids match;
two Tailors footprints are bought then founded. At250:22 completed,21 working
Base suppliers,19 completed mapped customers,20 working Stage2 producers,
eight Storekeepers and two Sacristans. Native audit records793 Storekeeper
chain-turns through249, four chains over100. No Tailors Harbor/Dockmaster.
Ten supplier pillages and long repair lapses motivate follow-up; both-material
placement remains5/23. All ten censuses verify, exit0/prefs restored. Extra
endpoint diagnostic rejects valid zero Production; corrected/tested offline,
natural250 autosave preserved. No active game or upstream PR.
[Results and next priorities](../research/mods/csc-ai-calibrated-continents-20261115.md).

**1.4/1.6/1.8 native valuation and calibration implemented and qualified.**
Native site costs, actual horizon/discount and stock construction estimates now
feed the shared CSC ledger. Future-income investment weights remain separate
from real yields. Quality/reference bands keep weak+2 bids below medium native
districts and make strong+4 bids competitive; protected suppliers are excluded.
Same-start Online50 builds8 Quarters versus4 previously:6B/2T, all Base,
7 at+3+,3 at+4+,1 both materials.8/8 native wins match published values;
zero recorded resource losses/faults. Both sessions close/restored exit0.
Zero-turn mature200 inspection matches98 structural rows: weak+2 bids1050,
strong+4 bids3020–3264 against late medium native1920–2616.79 Lua economic
checks,38 integration/continuation checks,243 native checks and Runtime checks pass.
No upstream PR. The fresh calibrated Continents Online250 run is now complete; see the
[predeclared run protocol](../research/mods/csc-ai-calibrated-continents-20261115.md).
Next: broader ordinary-game outcome/late-cap calibration,
customer/material follow-through, plus remaining GPP/trade/specialist/later-Service
coverage. [Implementation and evidence](../research/mods/csc-ai-native-valuation-20261115.md).

**1.4/1.6 whole-bid audit completed,15 November.** The three-map controls
confirm ordinary +2 Campus choice medians554/1,054/1,920 across early/mid/late
Online periods, versus published prospective +2 Quarter medians138/247/323.
Native Q8 weighting and Online50turn/4.0 discount match. Correction: bounded
optional-investment selection already exists; preserve it. The forecast omits Service/
specialist/trade value, delays chains at fixed current Production and charges
worked terrain differently. Native aggregation includes positive building
forecasts and a prerequisite-depth heuristic on an early benefit subtotal.
Next: profitable stage options and site-cost alignment, credible Service value,
then whole-bid calibration. Fixed50/4 on other speeds is a separate portability
gap. No policy change or game launch. Reproducer checks1,124 foundations,
7,591 offers, component sums and full native .text parity.
[Audit, numerical comparison and implementation order](../research/mods/csc-ai-district-value-audit-20261115.md).

**Preceding1.4/1.6 result: competitive strength of Quarter bids.** The+2 policy
is active:99 distinct+2 options receive positive bids, but only three+2 native
best comparisons occur, all at full-capacity Niani.918 same-city/round reads
with owned+2 offers and free Quarter slots show higher chosen district values
(medians2539 versus397). Review whole-value calibration as well as admission
and waiting lifetimes. No live score changes or new game. A passive stale+3
qualification label is corrected;24 observer/analysis tests pass.
[Bid funnel and calibration question](../research/mods/csc-ai-quarter-bid-funnel-20261115.md).

**Completed: new-seed Continents250, map20851115/game31051115.** Five Quarters:
three Bakers and two Tailors, all with Base and+3 or better at foundation; one
has both material classes. All five have working Base improvements, producer
buildings and completed mapped customer neighbors at250. Three Storekeepers
produce370 recorded active chain-turns. Meroë has an active Sacristan at250,
absent225. Neither Tailors has adjacent Harbor access; they serve other stages.

All16 native best comparisons match the published score. No active-memory
support withdrawal occurs. Full-capacity nominations and positive waiting
contracts explain several delays. Winnipeg and Iken still lose their15-turn
windows while other production continues; simply raising all bids is unwarranted.
Two pillaged suppliers are restored, with38/23-turn delays; no mapped resource
is destroyed. Quarter purchases are unexercised on this seed.

All ten censuses, the final save, native exit0 and preference restoration pass.
No game, worker or test task remains. Standing instructions require15-minute
monitoring and completed analysis for every test, unless Henno says otherwise.
Next1.4/1.6: complete-bid calibration plus admission/reconsideration. Spec
improvement and faster repair remain downstream development work.
[Completed results and five-site table](../research/mods/csc-ai-new-continents-20261115.md).

**Problems 1.5/1.6: guidance continuity fixed and live-qualified.** Main CSC now
uses one complete valuation path before and after tile acquisition. Bounded,
persistent native-confirmed intent preserves an initially unworked footprint
against temporary citizen assignment. Current economics and material protection
remain active; withdrawals and expiry have explicit reasons.

Two same-seed ordinary Online50 runs finish, save and close/restored exit0. The
first catches a signed native-ID bug; the corrected pass keeps Pella's acquired
Tailors site positive through43. Packet35 reaches its native retained request at
82.73 instead of−1024. The native15-turn wait still expires43 while other items
are built. Both runs have four Bakers/no Tailors; all five native best bids match
exactly.68 economic/lifecycle +18 integration checks pass. Those two short games are closed.

Next1.6 question: production competition and native request lifetime now that
our purchase/construction guidance remains consistent. No bid increase is
justified by this continuity test alone.
[Design, matched results and evidence](../research/mods/csc-ai-coherent-investment-20261115.md).

**Preceding recovered spatial Continents250 (now completed).** The original branch
stops at65 without a known exit. Logs/checkpoint are preserved; menu-only cleanup
restores preferences and exits0. Unchanged50 loads with40/40 structural rows equal;
the detached shared-controller continuation completes250 and closes/restores exit0.

Before interruption:4 Bakers foundations, all Base/+3+,3 at+4+ (previous4/2);
5/5 exact new-Quarter native comparisons. No Tailors foundation yet. One natural
Tailors-target saving→30-Gold payment on27 is traced (AI-C186), without subsidy.
Terrain reads and bounded spatial preferences work. No policy changes on recovery.
[Evidence, recovery and policy](../research/mods/csc-ai-spatial-layout-20261115.md).

**Pella follow-through traced:** construction306 is accepted after payment27,
but our owned-site offer disappears28 and retained value becomes−1024 under
version31. The tree expires43. Great Bath consumes the proposed customer tile;
owned/frontier legacy deductions are asymmetric. This prompted the implemented1.5/1.6 continuity fix above; its fresh live
qualification uses a separate frozen package.

**Completed, 14–15 November: Astra investigations and fresh Online250.**
Seven Quarters versus six on the matched starting world; all have Base/+3 or
better, three have both materials, and all51 native new-site bids match.
Storekeeper activity increases437→582 chain-turns; all four chains exceed100.
The first adjacent CL goods provider appears with its private yield1 recorded.

The +2 pre-screen and same-city capacity preference are fixed. Gameplay SQL at
800010 repairs late R2/CL attachments:25 material hosts and14 provider links load
exactly once. Separate native checks verify Maple→Café Food+1 and Bamboo→Workshop
Culture+1, an unchanged Farm control, rejection of an unmapped material and removal.
Lingapura's retained-plan/production loss is explained; earlier paid acquisition
proof remains qualified by current fixtures and243 CE checks. Astra approves
closure. All test sessions are closed/restored; no test owner remains.

**Next improvements:** Tailors' operational customer links, natural acquisition
opportunities, bounded Production-feedback forecasting and recovery latency.
One late Flax pillage remains unrepaired at250. These are subsequent work;
the investigation goal is complete. [Results and numbered outcomes](../research/mods/csc-ai-astra-gap-results-20261114.md).
Earlier dated status and campaign entries below preserve their original scope.

**15 November follow-up:** all four unbuilt +2 winners are traced: two nominations
in Alexandria Troas lack district capacity; Aachen keeps producing a Builder
before losing city control; Adrianople's request expires behind Artillery/Market.
Main CSC now gives profitable +2 sites **+48 utility**, or **+64 with Base+Spec**.
The 37 economy/SQL tests and six publisher fixtures pass; this new band awaits
live qualification. [Trace and calibration](../research/mods/csc-ai-adjacency-two-followthrough-20261115.md).

**Earlier15 November calibration, superseded by the spatial revision above:** +2 minimum,
+3 preferred, for both Bakers and Tailors. Base supply and positive economic
value remain required. Only materials, local terrain/Mill effects and completed
customers count toward adjacency. +2 receives +48 siting utility (+16 for Spec);
the existing +96/+192/+288/+384 utility bands for +3/+4/+5/+6+ stay unchanged.
The three-map results below used the previous +3 minimum/+4 preference.
The 1.6 follow-through, coverage and 1.5 acquisition priorities are accepted.

**14 November: Problems 1/2 campaign and three no-CSC controls completed.**

**No-CSC controls:** all three reach turn 250 and close with exit 0 and restored
preferences. No game or test worker remains. Same preselected seeds, leaders,
Online speed and CL/R2/Suk stack; CSC absent and native tuning disabled.

| Map | Ordinary slot-consuming districts with CSC / without CSC | Quarters |
|---|---:|---:|
| Continents |158 /156 |6 |
| Pangaea |124 /129 |0 |
| Fractal |159 /180 |2 |
| Total |441 /465 |8 |

The CSC group builds 24 fewer ordinary slot-consuming districts, or 16 fewer
after including its Quarters. Fractal accounts for 21 of that net difference;
it also has one fewer surviving AI and eight fewer cities with CSC. City growth
and survival matter alongside direct slot competition.

All 1,124 control foundations have placement-event adjacency; ordinary native
choice quotes join 586/597 foundations, and pre-placement cached values join
595/597. All 1,058 factory-entry reads succeed. Continents and Pangaea recover
their complete measurements offline after diagnostic endpoint stops. Pangaea's
final save is unavailable; its earlier saves and all ten censuses remain.
Fractal completes normally with all five checkpoints. The runner now records
pending events and unavailable optional saves separately from game failures.

[Complete comparison, adjacency, score tables and recovery](../research/mods/csc-no-csc-district-baseline-results-20261114.md)
· [AI-C184](findings.md#ai-c184)
· [Reusable sampling boundary AI-N130](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n130).
[Fixed no-CSC protocol](../research/mods/csc-no-csc-district-baseline-20261114.md).

All three CSC-enabled Small/Prince/Online250 games close with exit0 and restored
preferences. City Lights, Resourceful2 and Sukritact resources enabled; main CSC
policy only. Pangaea uses a verified200-save continuation after the hidden
observer spy warning blocks205; its native boundary coverage gap remains explicit.

| Map | Bakers / Tailors founded | +3+ / +4+ | Both materials |
|---|---:|---:|---:|
| Continents |5 /1 |6 /3 |2 |
| Pangaea |0 /0 |0 /0 |0 |
| Fractal |2 /0 |2 /0 |0 |

All eight foundations have owned Base and tie their packet's best positive
geometry.51/51 new-site native BEST receipts consume exact bid/write/version/
ordinal. Construction remains uneven; delivery alone does not close1.6.
London's expired+3→+2 offer and later−1024 contract are a justified-withdrawal
candidate, separate from still-credible offers needing follow-through diagnosis.

Thirteen physical neighbour pairs have nine neighbours first and four Quarters
first. No cohort CL-provider adjacency appears despite167 mapped provider
foundations. No last physical Base/Spec is destroyed; six mapped incidents
include five working-supplier disruptions and four observed restorations.
No natural supplier acquisition or Quarter-site purchase is demonstrated, despite
15 unowned offers and275 generic tile payments. Spec/modded-source plumbing is
tested; natural modded-Spec and Stage4-gated job outcomes remain unexercised.

Calibration covers864 native-type footprints, UI adjacency for all864, and
539/557 preceding native choice totals excluding City Centers/Wonder footprints.
All5552 selected native totals read. These are choice-time quotes in the tuned
CSC/CL stack, not fresh foundation-time forecasts or a matched untuned control.
Fractal's player3 is eliminated by175; other original AIs survive.

Shared-controller fix c63be794 safely cancels the specific observer spy warning
once, with strict identity/control/statement guards and no explicit response.
106 offline controller tests pass, including the captured stall trace; a live
spy-cancellation receipt is still absent.53 other policy/diagnostic/analysis
checks pass. After all games close, diagnostic owner reads and unrelated Farm
supplier flags are corrected; raw evidence is preserved. Ghidra pointer scope
is recorded in skill AI-N129. No upstream PR; older automatic goal stays paused.

**Next:**1.6 credible nomination/production follow-through,1.5 a controlled
unowned-target funding case, and correction of the documented CL/R2 incoming
Food/Culture attachment gaps before claiming economic equivalence. No new game
is running from this campaign.

[Consolidated results, problem table and vanilla calibration](../research/mods/csc-ai-planning-campaign-results-20261114.md)
· [Protocol, interruptions, hashes and corrections](../research/mods/csc-ai-planning-campaign-20261114.md).

## Earlier completed work

**Completed 13 November: timing-corrected Online game to turn 250, exit 0 and restored.**
Seven AI-founded Quarters (five Bakers/two Tailors), versus four Bakers in the
blanket-capacity-gate trial. All seven retain Base and have current loaded-rule
adjacency at least +3; three reach +4. Six have a completed mapped customer
adjacent, four have improved Base plus a customer, two have both material classes.
Nine held Quarters include two city-state captures; both weaker holdings are captures.

All 57 recorded new-site native winners consume the exact bid and preceding
write/version/ordinal. Two AI-founded Bakers chains deliver 153 native Storekeeper
chain-turns; one has a 66-turn damage lapse before recovery. Tailors Stage 2 remains
zero; its customers support later stages, with no adjacent Stage 2 Harbor.

**This restores the earlier ungated result, not a new best outcome.** The native
city-build CSV is byte-identical and all ten core censuses match that earlier run
(excluding only the added host diagnostic/footer). Economy also matches. The
correction removes a regression: publication can precede growth later in the same
turn, so current capacity annotates future bids rather than suppressing them.
Native CanZone remains the construction authority. No bid formula/premium changed.

Next under **1.6** is legitimate nomination/admission/queue follow-through.
Material development, producer/customer completion and repair latency remain
separate bottlenecks. Do not increase every bid because some nominations lose.
Matrix median/max is 14.64/21.08 ms; coarse Lua totals 50 s over 250 publications,
without packet omissions, trims or policy/observer faults. This is one seed/two
families, not a full performance or balance study.

[Full results and joint tables](../research/mods/csc-ai-timing-correction-250-20261113.md)
· [Timing mechanism and matched replay](../research/mods/csc-ai-capacity-timing-20261113.md)
· [Historical gated comparison](../research/mods/csc-ai-capacity-placement-20261113.md).
Reusable engine learnings remain in the updated civ6-ai skill (AI-N128 and related
findings); these outcomes are CSC evidence (AI-C180). All five saves and ten
censuses verify. No game remains, no upstream PR; older automatic goal stays paused.

## Earlier implementation and investigations (historical)

**Earlier stop: REA investigation,13 November; superseded by the authorised fix/test above.**
The fresh lifecycle run stopped at160 through the shared controller, exited0
and restored preferences. Turn150 is saved. No further game or tuning change.
REA on the actual updated DLL confirms a native reservation is a threshold,
while our complete-value writer skips every nonempty reservation ID. Sinope's
logs show Farm163 reserving its tile on165, then Quarter1736 winning on166
while our accepted bid was about−60 utility. This is a concrete coverage
mismatch and a strong explanation of that miss; the exact native rejecting
guard was not logged. Owned future candidates also have a separate current-
BUILD-target coverage gap. Fix/verify delivery before calibrating scores.
[Native mechanism, evidence and limits](../research/mods/csc-ai-reservation-write-gap-20261113.md).

**13 November outcome and active investigation, Problems 1.6/1.8:** the new
normal Online250 run completed and restored the session cleanly. It has 26
completed Quarters: 23 with Base materials, but only 8 at +3 or better and 4
at +4 or better at the endpoint. One Bakers chain delivers 112 measured active
Service turns; Tailors has none. All 250 publications succeed without reported
fallback or faults. This does not solve poor placement. Five sampled winning
receipt rows have no write in that same packet window; retained plans and
sampling prevent attributing the cause yet. We are adding read-only foundation,
completion and native winning-operand records. The short turn150–175 replay
records Sinope at +1 at foundation/completion and a native choice444,512 Q8
versus our published−15,437 Q8. Another +3 choice consumes our exact write.
Its global observer completeness fails on stale event identities; that gap is
preserved and the reader fixed. The subsequent fresh250 recorded the same
diagnostics with unchanged policy until Henno stopped it at160.
[Placement-time evidence](../research/mods/csc-ai-placement-time-20261113.md).
No tuning weights changed. [Completed prior result and
limits](../research/mods/csc-ai-economy-250-20261113.md). The old goal stays paused.

**13 November central-model integration:** [architecture and diagram](architecture.md)
map the agreed economy, decision adapters and native systems to all of
Problems **1.1–1.8 and 2.1–2.2**. Main CSC now publishes complete late Quarter
values. Astra reviews the implementation and reproduces 22 economic tests; the
final source passes a fresh native smoke with exact writes/cache reads/eligible
comparisons. A preceding 30-turn window verifies repeated delivery, not improved
placement or Services. [Evidence, revisions and limits](../research/mods/csc-ai-central-economy-20261113.md).
The original 6 November decision is preserved in commit `057d4c55`.

**13 November correction:** canonical design requires Quarters to consume
population-limited district slots. Both active SQL definitions incorrectly used
`RequiresPopulation=0`; source now uses 1, with a passing SQLite regression. Prior
full games used the wrong setting. Fresh loaded-definition reads now verify 1
for both Quarters. Recurring transaction valuation is integrated through the
central model and late adapter above; slot-constrained normal-play quality
remains to measure. [Correction and scope](../research/mods/csc-ai-quarter-adjacency-20261112.md#correction-district-slots-and-the-intended-transaction-forecast).

**12 November follow-up, Problems 1.2/1.4/1.8:** conservative forecasts now
exclude future/foundation customer yield and penalise viable sites below +3.
The fresh same-seed Online-speed turn-200 trial is complete and independently audited:
32 complete Quarters, 13 at +3 or better, 5 at +4 or better; 19 remain below +3.
Bakers has 4 active Stage 2 chains/287 native chain-turns (previous 6/312), Tailors 0.
All 200 publications succeed with no omissions or policy faults. This revision
lands but does not solve weak Quarter proliferation. Both early observation
failures, exact package parity, final cleanup and comparison limits are retained.
Earlier scoped capability closures keep their original meaning. The old goal
remains paused. [Full measurements and completed trial](../research/mods/csc-ai-quarter-adjacency-20261112.md).

Updated 12 November 2026. Goal: Problems **1.1–1.8 and 2.1–2.2**, through
[completion contract](acceptance.md), including Henno's 12 November clarification
for native-system guidance. All ten scoped solutions are integrated; the preceding
trial completed one normal 250-turn game and historical baseline comparison.
Prior controlled evidence and its limits remain recorded below.

**Previous 250-turn result, independently audited by Astra:** all ten paths are harmonised
in main CSC; the full game reaches 250 and closes normally. At the comparable
200 clock, completed Quarters are 30 → 29, those with Base 6 → 24, improved
Base 3 → 16 and Bakers Stage 2 active properties 1 → 6. Confirmed Storekeeper
activity is 39 → 312 chain-turns through 199. Tailors Stage 2 remains zero:
material supply improves, but Harbor/customer access does not form a chain.
Production is down 7.8%, net Gold up 11.9% and Food surplus up 9.3%, with
37 → 35 cities. This is a same-initial-world historical comparison with changed
gameplay/CE content, not a causal tuning-only balance test. At 250, Bakers
reaches eight physical/active-property chains; Tailors remains zero.
[Full results and limits](../research/mods/csc-ai-harmonised-250-20261112.md),
[AI-C169](findings.md#ai-c169).

## Completed representative scopes

- **1.1 Material-aware Quarter choice/request — levels 1–3.** A matched
  ordinary +48 offer on the shared Base+Specialty-qualified source changed
  Government to Bakers, with exact native write, site win, request and
  reservation. No Quarter construction completed. [AI-C151](findings.md#ai-c151).
- **1.2 Future customer access — levels 1–3.** Crediting prospective Commercial
  Hub 869 changes Washington's native choice at 870 from Holy Site to Bakers,
  with a matching construction request. Complete packet comparison isolates
  that host path. The location itself does not change. [AI-C153](findings.md#ai-c153).
- **1.3 Rivers — levels 1–3.** Withholding one prospective river-Mill input
  reranks the main owned-site offer and changes the native Bakers location and
  request 2497→2571. Complete packet audit isolates that path; no realised yield
  or Quarter completion is implied. [AI-C156](findings.md#ai-c156).
- **1.4 Combined adjacency — levels 1–3.** Ordinary main guidance changes the
  native Quarter site/request from viable 3-adjacency site 2571 to strong
  4-adjacency site 2497, with complete packet/cache audit. This does not prove premium
  necessity or construction. [AI-C158](findings.md#ai-c158).
- **1.5 Tile acquisition — levels 1–3.** Paid Quarter-footprint follow-through
  combines with native paid supplier acquisition and actual Farm completion.
  No supplier-bid purchase necessity or Service is implied.
  [AI-C162](findings.md#ai-c162), [AI-C163](findings.md#ai-c163).
- **1.6 Construction follow-through — levels 1–3.** Causal Quarter preference
  and an integrated ownership-prerequisite repair proceed through request,
  production, foundation and physical completion. Fresh and retained-plan
  reload pass; no realised Service is implied. [AI-C162](findings.md#ai-c162).
- **1.7 Defer/reconsider — levels 1–3, composite representative scope.**
  Nicopolis's typed declines causally change Bakers to Hippodrome. Washington's
  genuine no-Base scope withdraws after restored Cattle through ordinary23
  publication; native Bakers870 wins and receives request241. Astra audits
  both legs. Separate cases establish these capabilities; no uninterrupted
  single-city cycle or Quarter construction is claimed.
  [AI-C165](findings.md#ai-c165), [AI-C167](findings.md#ai-c167).
- **1.8 Weak-site suppression — levels 1–3.** Matched main-policy deductions
  changed Nicopolis's native site and request, including dynamic frontier
  coverage. This proves suppression of known weak sites, not that every
  replacement is well supplied or that the purchase succeeds. [AI-C138](findings.md#ai-c138), [AI-C139](findings.md#ai-c139).
- **2.2 Finite material protection — levels 1–3.** The automatic main CSC
  policy changed Boston's Campus from Cattle 796 to 720. The retained Cattle
  Pasture was worked. Absolute exclusions, other destructive consumers and
  broader reliability are separate claims. [AI-C065](findings.md#ai-c065).

Astra independently validated these closure scopes on the resumed goal. Later
qualification does not erase them unless it contradicts the original evidence.

## Integrated placement scope; native 2.1 route accepted

The complete normal run is now recorded in AI-C169; conditional mechanisms
without an opportunity in that world retain their separate earlier evidence.

**Native route accepted under Henno's clarified criterion:** loaded mapped
private-yield adjacency, verified native consumption and dynamic main CSC
integration suffice. An isolated changed-choice result is optional; evaluate
actual placements in the normal game. Preserve standalone valuation and
material protection. The production scanner now leaves existing-Quarter
co-location to native SQL and retains +16 only for credible future footprints.

Current2.1 scope is Tailors→Harbor/replacements: the Stage 2 registry excludes
City Center nominations, so Bakers' zero customer offers are expected. The
old Fractal run has five native customer comparisons and three exact wins,
but no isolated customer-signal ablation yet. Its later200 source has no
current customer offers. The common Hamburg208 checkpoint now qualifies a
completed Tailors, preserved Sheep and two legal adjacent Harbor sites.
Henno requests native private-yield adjacency first: both diagnostic arms
withhold the optional CE customer bonus and vary only the native link.
The loaded gameplay DB confirms the OFF link is absent after loading that
save, with definitions/bias preserved. A fresh game is not required to load
this SQL change. The completed pair proves native consumption: adjacent
Harbors gain11113/11117 Q8, while competing Water Entertainment values on
those plots decrease5568/5569 Q8. The other1364 matrix cells match.
Both arms select/request Theater; no changed-choice win is claimed.
This is not a purely additive Harbor bonus. Astra independently validates
the partial result, package hashes, trace journals and cleanup.
[AI-C168](findings.md#ai-c168).
[Scoping and existing leads](../research/mods/csc-ai-customer-placement-20261112.md).

**Latest completed capability:** 1.7 is complete at the stated composite scope.
Washington22/version1 stages the actual no-Base decline. Exact restoration of
existing Cattle796 leaves that publication intact; ordinary23/version 2
withdraws it. Native Net/cache/Best reads40267+6144=46411, selects Bakers870,
reserves it and submits request241. All644 package hashes, source, diagnostic
staging and cleanup pass independent Astra review.
[Evidence](../research/mods/csc-ai-quarter-reconsideration-washington-20261112.md).

The preserved Nicopolis200→254 continuation proves ordinary-publication withdrawal
after a controlled transfer of existing farmed Base471. It produces fresh
Holy Site, Commercial Hub and Water Entertainment Complex requests, rather
than Bakers. The main Quarter bid improves; native input valuation falls.
All packages and cleanup pass audit. It remains a negative for later Quarter
selection; the composite closure does not turn it into a successful city cycle.
[AI-C166](findings.md#ai-c166), [continuation](../research/mods/csc-ai-quarter-reconsideration-20261112.md).

**1.5 is now closed at levels 1–3, independently approved by Astra.** Its
integrated footprint workflow (AI-C162) reaches paid ownership and completed
construction. The separate supplier route (AI-C163) delivers +6,656 Q8 to the
mapped Farm forecast, pays45 Gold at220, obtains intended-city ownership, and
executes Farm construction at226. Physical Flax plus an unpillaged Farm remain
at227–230. The unowned offer retires after ownership. Exact journals, checkpoint
hashes, every archived package file and normal cleanup pass.

The supplier was already the control's sole resource candidate; no supplier-bid
purchase necessity is claimed. The controlled action effect is established in
the accepted footprint workflow; the written separate supplier gate requires
paid acquisition through improvement, not another BUY-versus-NOT-BUY result.
No Service or overlapping-buyer reliability is claimed.
[Supplier evidence and sealed audit](../research/mods/csc-ai-supplier-acquisition-20261112.md).

**All ten scoped solution paths are integrated.** Native 2.1 qualifies under
the revised criterion; practical outcomes are recorded in the completed full run.
See the [harmonisation review and run protocol](../research/mods/csc-ai-harmonised-250-20261112.md).

## Evidence levels by sub-problem

| Item | 1: Mechanism | 2: Changed decision/action | 3: Integrated reproduction |
| --- | --- | --- | --- |
| 1.1 Materials | Verified | Quarter choice/request changed | **Complete at stated scope** |
| 1.2 Neighbors | Verified | Future-host path changes type/request | **Complete at stated scope** |
| 1.3 Rivers | Verified | Quarter site/request changed | **Complete at stated scope** |
| 1.4 Combined adjacency | Verified | Stronger Quarter site/request wins | **Complete at stated scope** |
| 1.5 Buying | Footprint and supplier delivery verified | Causal footprint follow-through; supplier paid and improved | **Complete at stated scope** |
| 1.6 Follow-through | Verified | Causal preference and acknowledgement lead to physical completion | **Complete at stated scope** |
| 1.7 Defer/reconsider | Typed decline and ordinary withdrawal verified | Causal deferral plus later supported Quarter choice/request | **Complete composite representative scope** |
| 1.8 Poor sites | Verified | Verified, scoped suppression | **Complete at stated scope** |
| 2.1 Customer sites | Native SQL valuation isolated | ON/OFF retains Theater; isolated choice change optional by user clarification | **Integrated; 250-turn outcomes in AI-C169** |
| 2.2 Protect materials | Verified | Verified, supplier retained | **Complete finite-penalty scope** |

## Retained acquisition negatives and limits

The Szeged fixture received eight native writes and eligible cache reads.
Its +24 offer did not beat Neighborhood, and no purchase contract appeared.
[AI-C149](findings.md#ai-c149). Fresh city→tree→purchase-contract→attempt
lineage is verified, but payment and intended-city annexation are not.
[AI-C146](findings.md#ai-c146).

The two-turn Nuremberg/Hamburg comparison qualified complete seven-city quote
sets and ample Treasury. Nuremberg's owned 788 is stronger than frontier 862;
Hamburg's free 1085 matches frontier 1011. Those comparisons establish no
economic reason to buy. The preserved 202 source now supports the explicitly
controlled release fixture above; this does not prove buying was useful in
the original world, where the tile was already owned.

No upstream CE PR is authorized. Stock AI remains the target; RHAI5 and the
older multi-seed Stage 2 milestone are follow-up qualification. Keep engine
facts in the civ6-ai skill and CSC applications/evidence in repo Markdown.
