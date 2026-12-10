# AI Lite benchmarks for the 80:20 target

AI Lite earned 52.4% of AI Full’s additional Service turns at 38.8% of its added turn time across three Small Continents openings on Online speed. The Service target is 80%. A 30% share of added turn time is a strong practical result, with 20% as the stretch target. Prioritise placements and investments that establish and sustain Services. [Earlier nine-game results](ai-lite-responsive-benchmark.md)

## Shared Lite audit, 10 December 2026

The standalone and Workshop controls on 81226097 have identical Lite
Lua and SQL. Keep those inputs pinned while testing the following fixes.

| Decision | What failed | Check for the next candidate |
|---|---|---|
| 1.1–1.2 Quarter siting | A rival with one Forest and an adjacent district appeared to score zero. On unowned land Civ counted the +6 Forest reward and skipped the district deduction. | Test positive and negative clues before and after ownership changes, including cached reviews. |
| 2.1 Customer investment | The placement list included unique districts. The strategy list inherited only unique buildings. | Add the unique district names to the ordinary Districts strategy. A copy of the loaded database expanded from eight district items to 16. Check the actual callback for a replacement with an unchanged building. |
| 3–5 Supplier and building changes | A buyer event woke a neighboring Quarter city. Producer and supplier changes could leave the buyer city waiting for a normal review. | Wake only a mapped, same-player buyer city on the six neighboring tiles. Check construction, pillage, repair and repeated notifications. |
| 14.1 Review timing | A 12-turn request can expire while other cities are ahead in line. | Keep the oldest regular review and urgent event priority. When the second slot is free, revisit a due city that requested an investment at its last review. Let the city renew it only if it still qualifies. |

The eight missing district items were Acropolis, Cothon, Hippodrome,
Lavra, Royal Navy Dockyard, Street Carnival, Suguba and Water Street
Carnival. The Stage 3 transactions for the Bakery and Tailor were
present in the gameplay table. The local buyer cue covers Stage 2.
Later-stage buyer guidance uses the player strategy.

Count gaps between successive `CSC_LOCAL_CUE_REVIEW` events for each
player and city. On 51226097 standalone Lite had 59 gaps above 12 turns
out of 1,554. On 81226097, standalone had 60 of 1,562 with a maximum of
19 turns. The v5.222 control had 231 of 1,244 with a maximum of 23 turns.
For 195 of those 231 intervals at least one turn from the due date to
the next visit had only one city review for that player. This measures
available review capacity. Most cities do not need every item renewed.

## Matched games

| Map seed | Game seed | Continents setup | Original AI seats | Endpoint |
|---|---|---|---:|---:|
| 291126073 | 291126074 | Large, Standard speed | 9 | 500 |
| 301126083 | 301126084 | Small, Online speed | 5 | 250 |
| 31226089 | 31226090 | Small, Online speed | 5 | 250 |

The Small seed and roster were recorded before map generation. Each trio runs stock AI, qualified responsive AI Lite, then AI Full. All three play CSC on Prince. Stock and Lite share the same opening save. Full loads CE and must reproduce the opening map signature, leaders and starting plots. The game controller verifies the loaded guidance in each game. The benchmark uses standalone CSC with its ordinary gameplay rules.

Count each active producer–customer Service link once per observed turn. Compare elapsed seconds on turns with a usable clock in every arm, excluding popups, controller handoffs and the interval across any reload. For each metric calculate Lite’s incremental share as `(Lite − stock) / (Full − stock)`. Use the matched Online games to assess 80:20. Report absolute differences when the denominator is small or negative. Keep the Large Standard results as a separate comparison.

## Large Standard through turn 500

All three games reached turn 500. On the common Service window (turns 2–499), Lite delivered **80.4% of Full’s gain** over stock. Lite was 0.01 s faster per matched turn than stock, and Full added 8.00 s per turn. Both endpoint saves and the settings restoration receipts were verified for the assisted games, along with the stock save and receipt.

| Large Standard metric | Stock | AI Lite | AI Full |
|---|---:|---:|---:|
| Active Service turns | 121 | 4,279 | 5,292 |
| Bakers Storekeeper turns / distinct links | 109 / 2 | 3,193 / 18 | 4,058 / 24 |
| Bakers Innkeeper turns / distinct links | 12 / 1 | 864 / 6 | 1,084 / 9 |
| Tailors Sacristan turns / distinct links | 0 / 0 | 222 / 1 | 150 / 1 |
| Links operating in final UI reading | 1 at T500 | 19 at T499 | 23 at T500 |
| Mean seconds, 391 common popup-free intervals | 14.26 | 14.25 | 22.25 |
| Maximum seconds | 68.00 | 64.40 | 83.88 |
| Mean seconds, turns 351–400 | 27.75 | 23.83 | 37.15 |
| Mean seconds, turns 401–450 | 23.99 | 21.17 | 39.66 |
| Mean seconds, final 50 turns, 36 common intervals | 24.67 | 21.81 | 42.86 |
| Turn-500 surviving original AIs | 9 | 9 | 8 |
| Turn-500 AI cities / population | 103 / 1,225 | 107 / 1,326 | 113 / 1,361 |
| Production per turn | 4,537.7 | 4,982.6 | 4,542.3 |
| Gross Gold / net Gold per turn | 5,807.1 / 2,429.1 | 7,587.0 / 3,554.0 | 5,548.8 / 1,506.8 |
| Food surplus per turn | 356.8 | 634.3 | 659.3 |

Stock finished with one Innkeeper. Lite’s turn-499 reading contained 14 Storekeepers, four Innkeepers and one Sacristan. Full finished with 16 Storekeepers and seven Innkeepers. Reloading Lite’s terminal save produced Core turn 500 with the UI still at 499. The Core census describes the turn-500 economy. The live Service count for Lite remains at turn 499.

Lite founded 86 Quarters, including 64 with usable owned Base. Twenty-seven of those supplied foundations later lost their last Base. Full founded 47 Quarters, all with Base, and one later lost its last deposit. At turn 500 Lite had 53 functioning Bakers, with Base at 20, adjacent Stage 2 customers at 16 of those, and working Base at all 16. Fourteen had both working buildings. Full had 45 functioning Bakers, with Base at 40, a customer at 38 of those, and working Base at 32. Sixteen had both buildings and 13 had only the producer. This run gives a reason to check both supplier survival and customer-building completion in the Online trio.

Lite resumed at turn 175 after its original host command session exited. The original spectator then lost its civilization on turn 407, which a replay from turn 405 reproduced. For the final 95 turns the controller assigned the eventual return seat to a living player and ran one continuous autoplay interval. All original AI seats remained in the measurement cohort. The game recorded autonomous turns after seat zero’s defeat and produced the exact turn-500 autosave. The timing comparison excludes both reload intervals and the usual five-turn controller handoffs across all games.

The interrupted Full run reached turn 67. A cold load of its turn-65 save exceeded the controller’s original ten-minute deadline, and the controller returned to the menu and restored the player settings. The replacement run uses the verified turn-one Full save on the same opening. Its first 200 turns produced 370 active Service turns, compared with 268 for Lite and zero for stock across 199 common observations. Mean elapsed turn times were 8.28 s for Full, 6.33 s for Lite and 5.67 s for stock across 159 common popup-free intervals. This early Standard window gives Lite 72.4% of Full’s added Service turns for 25.3% of its added turn time.

Late in the Full run Windows reported about 56 GiB of committed memory against a 57 GiB limit and about 309 MB of available physical memory. Free disk space returned from 76.7 GiB to 101.6 GiB after Full exited. The Full late-game timing includes this host condition alongside simulation and guidance work.

## Small Online through turn 250

Lite delivered **81.0% of Full’s added Service turns** and used **36.2% of its added mean turn time**. It passed the Service target on this seed. The time target was 5.48 s per turn, 0.15 s below Lite’s observed mean. All three native endpoint saves and player settings restoration receipts verified.

| Small Online metric | Stock | AI Lite | AI Full |
|---|---:|---:|---:|
| Active Service turns, 249 common observations | 0 | 731 | 903 |
| Bakers Storekeeper turns / distinct links / operating at T250 | 0 / 0 / 0 | 636 / 9 / 4 | 903 / 13 / 9 |
| Tailors Dockmaster turns / distinct links / operating at T250 | 0 / 0 / 0 | 95 / 1 / 1 | 0 / 0 / 0 |
| Mean seconds, 187 common popup-free intervals | 5.29 | 5.63 | 6.24 |
| Maximum seconds | 21.17 | 21.94 | 16.98 |
| Mean seconds, turns 1–50 | 1.80 | 1.94 | 2.08 |
| Mean seconds, turns 51–100 | 3.25 | 3.49 | 3.87 |
| Mean seconds, turns 101–150 | 4.82 | 5.02 | 5.57 |
| Mean seconds, turns 151–200 | 7.21 | 8.03 | 8.23 |
| Mean seconds, turns 201–250 | 9.29 | 9.59 | 11.38 |
| Turn-250 AI cities / population | 45 / 565 | 51 / 614 | 47 / 579 |
| Production per turn | 1,415.3 | 1,810.2 | 1,685.9 |
| Gross Gold / net Gold per turn | 1,871.0 / 620.0 | 2,540.4 / 1,312.4 | 1,909.2 / 839.2 |
| Food surplus per turn | 219.0 | 302.2 | 362.0 |

Stock, Lite and Full founded 30, 42 and 21 Quarters. Of those, 24, six and zero lacked usable owned Base at foundation. The respective first losses of a final Base deposit were 3 of 6, 11 of 36 and 1 of 21 supplied foundations.

At turn 250 Lite had nine operating Bakers Quarters with an adjacent customer district and usable Base, down to five with an improved, working Base. Four of those five had both working buildings. Full had 12 in the first group, 11 with working Base and nine with both buildings. Stock had one such Quarter with working Base and an adjacent customer, with its producer built. Lite’s 731 Service turns included 95 Dockmaster turns, which brought the overall share up from 70.4% on Storekeeper alone. The Storekeeper observer recorded eight interruptions and three resumptions with Lite, and six and two with Full.

All three Lite Bakers with multiple Base suppliers at foundation reached an operating Service in their first 100 turns and retained at least one Base over that window. Three of the 11 single-Base Bakers in the comparable cohort reached a Service and six lost their final Base. Five of Lite’s 11 first losses across both Quarters followed confirmed harvests. Six followed district placement. Three affected Quarters that had previously operated a Service and all three links were already inactive on the preceding observed turn.

### Common 200-turn window across Online seeds

| Scope | Stock / Lite / Full Service turns | Stock / Lite / Full mean seconds | Lite share of Service gain | Lite share of added time |
|---|---:|---:|---:|---:|
| Earlier three seeds | 206 / 1,319 / 2,332 | 4.20 / 4.92 / 6.05 | 52.4% | 38.8% |
| New seed 301126083 | 0 / 462 / 454 | 4.30 / 4.65 / 4.97 | 101.8% | 52.7% |
| All four seeds | 206 / 1,781 / 2,786 | 4.23 / 4.85 / 5.78 | 61.0% | 40.3% |

The pooled time gives each common interval equal weight. On four seeds, 80:20 currently means at least 2,270 Service turns and at most 4.54 s per popup-free turn. Lite needs 489 more Service turns and a reduction of about 0.32 s per turn. The new seed offers a targeted first diagnostic. Check which real supplier losses can be prevented, while looking for duplicate work in placement reviews and distinguishing Lua execution from the resulting simulation workload.

### First performance experiment

On seed 301126083, 544 of 790 repeated successful site reviews again selected the same plot and native flags. The three prior Online seeds had 1,058 such repeats out of 1,482. Repeated outputs establish an opportunity to cache the search. Safe reuse requires identical inputs.

GPT-6.2 Astra’s first recommendation was a bounded cache for the vocabulary search. The experimental arm compares the ordered legal owned and frontier rows, their fog and neighbor counts, all clue names and counts, supplier eligibility, and the calculated rank of each owned target. A matching row set reuses the result and an incomplete survey still withdraws the cue. Every city still receives its fresh geometry survey and follows the ordinary publication and expiry path. The cache is in memory only and the qualified reference files remain separately reproducible.

The Lua checks preserved the reference results after changes to rank, frontier ownership, supplier eligibility and fog. A generated 240-layout CPU check produced identical decisions with independently generated inputs, and with each input repeated three times. The three-review sequence reduced median selector CPU time from 0.99 to 0.33 seconds for that offline workload. Actual in-game hit rates and matched turn times determine whether the experiment is worth keeping.

The turn-100 screen on seed 301126083 reproduced all 383 city reviews, 289 selected site patterns, 16 foundations, one weak foundation and 13 active Service turns. The turn-100 census matched exactly. The memo reused 139 of 542 searches at the turn-100 reporting point. Across 77 common popup-free intervals, elapsed means were 2.72 s for the qualified run and 2.65 s for the trial. The native Lua clock showed three and five whole-second changes respectively. Keep the wall-time result provisional while the full-length replay tests late-game behavior.

The full turn-250 replay reproduced all 1,499 city reviews, 859 selected site patterns, 42 foundations and 731 Service turns. The ten census snapshots had identical rows. Four serialized them in a different order. The memo reused 552 of 1,859 searches by its last reporting point. Across 194 intervals shared by the two Lite runs, the mean fell from 5.72 s to 5.55 s and the final-50 mean from 9.76 s to 9.45 s.

Across the 187 intervals shared with the pinned stock and Full controls, the cache replay averaged 5.466 s against 5.288 s for stock and 6.237 s for Full. The resulting share of Full’s added time was **18.8%**, with the **81.0%** Service share preserved. The time result cleared the 5.478 s limit by 0.011 s. The coarse Lua trace yielded 26 one-second changes with the cache and 15 with qualified Lite, so the end-to-end timing difference needs another run on a fresh seed. The seed 301 result passes 80:20. The four-seed Service gap through turn 200 still calls for a policy improvement.

### First supplier-retention experiment

GPT-6.2 Astra proposed adding 20 local ranking points to a site with an existing mapped customer and a second Base deposit. The qualified rank and partner model together give 16 points for going from one supplier to two. The trial raises this to 36 within the existing-customer tier. It uses the current supplier count and customer rank with the same native bid range. The Lua tests verify that the extra rank applies once in that tier.

The screen through turn 150 on seed 301126083 changed one of 479 selected site patterns. On turn 79 Ayr’s Bakers recommendation moved from plot 764 to 616. The reference also chose 616 on turn 81. Both runs later submitted the district on turn 87 and founded it on 616 with one Base on turn 88. Both recorded 25 foundations, four first losses of a last Base and 170 active Service turns through turn 150. A larger local rank on this evidence has little reach. The confirmed change to the recommendation preceded the same native investment outcome.

### Fresh Small Online confirmation through turn 250

Seed 31226089 used the exact SQL and Lua from the successful cache replay and no CE in the Lite arm. The runner verified all three openings and endpoint saves, the active Core modules and the settings restoration receipts. Lite delivered **51.2% of Full’s Service gain** at **31.3% of its added turn time**. On this seed the Service target is 1,511 active turns, 545 above Lite’s result. The 30% time mark is 6.434 s, about 0.05 s below Lite’s result. The 20% stretch mark is 6.096 s, about 0.38 s below it.

| Fresh Online metric | Stock | AI Lite | AI Full |
|---|---:|---:|---:|
| Active Service turns, 248 common observations | 0 | 966 | 1,888 |
| Bakers Storekeeper turns / distinct links | 0 / 0 | 705 / 9 | 1,623 / 20 |
| Bakers Innkeeper turns / distinct links | 0 / 0 | 188 / 3 | 235 / 4 |
| Tailors Dockmaster turns / distinct links | 0 / 0 | 0 / 0 | 30 / 1 |
| Tailors Sacristan turns / distinct links | 0 / 0 | 73 / 1 | 0 / 0 |
| Links operating in final UI reading | 0 at T250 | 10 at T250 | 17 at T249 |
| Mean seconds, 195 common popup-free intervals | 5.42 | 6.48 | 8.80 |
| Maximum seconds | 16.16 | 26.27 | 32.87 |
| Mean seconds, turns 1–50 | 1.90 | 2.21 | 2.23 |
| Mean seconds, turns 51–100 | 3.45 | 4.03 | 5.21 |
| Mean seconds, turns 101–150 | 4.96 | 5.62 | 8.49 |
| Mean seconds, turns 151–200 | 7.81 | 10.00 | 12.80 |
| Mean seconds, turns 201–250 | 9.13 | 10.71 | 15.56 |
| Turn-250 AI cities / population | 47 / 525 | 51 / 636 | 46 / 557 |
| Production per turn | 1,619.1 | 1,824.9 | 1,740.8 |
| Gross Gold / net Gold per turn | 1,599.9 / 468.9 | 2,135.5 / 877.5 | 1,808.6 / 148.6 |
| Food surplus per turn | 191.7 | 137.2 | 222.6 |

Full supplied 34 foundations and recorded four first losses of a final Base. Lite supplied 37 and recorded 13 losses. Four ordinary districts and two Wonders accounted for six of those. Four distinct harvests between turns 216 and 235 accounted for six more, with one cause unresolved. Two affected Quarters had operated a Service earlier. At turn 250 Lite had 27 functioning Bakers. Sixteen still had Base, 13 of those had a working adjacent Stage 2 district, ten had a working supplier too, and six had both working buildings. Full went from 25 functioning Bakers to 22 with Base, 20 with a host too, 18 with working Base and 14 with both buildings. Stock had 13 functioning Bakers, three with Base, two also beside a host and zero with working Base at either. Storekeeper accounted for 918 of the 922 Service turns separating Lite and Full. The losses explain part of that gap. The next comparison needs to capture earlier placement and investment opportunities as well. Lite also had 16 functioning Tailors, seven with Base and none of those next to a working Harbor at the last census. Full had four functioning Tailors with Base and no working Harbor by then. Full’s Dockmaster had stopped by the final UI reading.

Full reached Core turn 250 and retained the matching autosave after the inactive observer could not make a manual save. Its UI last reported 14 Storekeepers and three Innkeepers on turn 249. The matched Service comparison uses turns 2–249 for all three arms. Lite’s 976 through its own turn-250 reading includes ten links from that extra turn. The turn-250 economy census follows the surviving original players. All five survived in stock and Lite, and four in Full.

On the common turn-200 horizon across five Online seeds, the three earlier responsive Lite builds and the two cached runs pooled **2,329 active Service turns**, against 206 for stock and 3,857 for Full. The incremental share was **58.1%**. Across 758 matched popup-free intervals, means were **4.29 / 4.95 / 6.07 s**, a **37.3%** share of Full’s added time. The pooled figure describes the tested builds and seeds. The exact cache preserved gameplay on 301126083. On 31226089 it reused 572 of 2,019 requests and ran 1,447 searches. The fresh benchmark still calls for a Service policy improvement and faster reviews.

A read-only REA request coincided with Lite’s early turns. As a sensitivity check, removing its possible overlap window from all three arms leaves 120 intervals with means of 7.19 / 8.65 / 12.07 s. Lite’s share on those intervals is 29.9%. Keep the full popup-free window as the reported result and keep heavyweight analysis outside any final timing replay.

The per-review map cache shares revealed tile facts across adjacent footprints while each geometry calculation keeps its six directions and fresh cue counts. On 31226089 through turn 200, the trial reproduced all 1,250 city reviews, 673 selected Quarter patterns, 77 customer cues, 74 supplier guard activations, 117 investment requests, 548 active Service turns and eight census snapshots. Across 159 matched timed turns the mean fell from 5.516 to 5.447 s. The last 50 averaged 10.034 and 10.181 s, and the common window after the possible REA overlap averaged 7.752 and 7.792 s. The trial preserves choices but the timing observations give no late-game improvement.

Growth with an already open slot accounted for 271 of the 422 extra city reviews in that replay. Of those, 174 followed another review of the same city within three turns. In 145 of the 174 the recorded Quarter cues were identical to the previous review. The queued growth trial follows Astra’s suggestion to distinguish a newly available slot from growth at unchanged capacity. If capacity and open-slot status are unchanged and the last scan was within three turns, the city is marked due for its ordinary review four turns after the last scan. Further growth keeps that due date. A new slot or another meaningful event can still request immediate attention. Lua fixtures verify those boundaries. The matching game will measure changes in review count, late turn time, placements and Services.

The completed growth replay on 31226089 kept the original +4 buyer values.
It ran 1,026 city reviews instead of 1,250 and cut extra reviews from 422
to 253. It selected 684 Quarter patterns against 673 and 81 dynamic
customer cues against 77. Service turns through turn 200 rose from 548
to 651, including 47 additional Storekeeper turns, nine Innkeeper turns
and 47 Sacristan turns. Eleven links operated at turn 200 against eight.
Supplied foundations fell from 35 to 33 and last-Base losses rose from
six to nine. Across the same 159 timing intervals, mean seconds fell from
5.516 to 5.471 and the maximum fell from 26.269 to 19.554. The last 50
turns averaged 10.034 and 10.218 s. The schedule changed meaningful game
decisions and improved Services on this seed. It needs a matched replay
with the newer customer policy before treating the separate gains as additive.
The outcome shifted between sites. Three Storekeeper sites gained 121,
104 and 94 turns, while three others lost 107, 97 and 82. The replay
therefore tests whether the scheduling choice produces better openings
with the current policy and on the preselected fresh map.

### Native valuation of retained resources

The installed RHAI5 beta uses a private yield in `Resource_YieldChanges` for several strategic resources and luxuries. In the archived Windows XP2 reference, Ghidra links that table to the per-resource collection at offsets `+0x148/+0x150`. REA’s Ghidra analysis confirmed the same loader and collection offsets in the installed XP2 DLL used for these benchmarks (SHA-256 prefix `4de40abf`). Its `HarvestResourceValue` routine evaluates those ordinary resource yields over two horizons alongside the distinct harvest payout and Builder charge cost. A controlled gameplay change can test whether this existing valuation is useful for retaining CSC resources. A database resource yield is global, so a replay should inspect unrelated improvements and placements as well as the threatened suppliers.

## What to check on the new seeds

On the earlier three Online seeds, Lite founded 84 Quarters beside owned Base. The game recorded 30 losing their last Base deposit under the founding owner. District placement accounted for 17 first losses, including six Commercial Hubs. Eight followed a recorded harvest, two followed an ownership change and three had an unresolved resource removal. Seven of the affected producers had already operated a Service. Full lost the last Base on one of 67 initially supplied foundations. These counts show how often an initially good placement lost part of its chain during the observed game.

On the four Online seeds with a common turn-200 endpoint, Lite went from 49 working Bakers Quarter districts beside Base on turn 175 to 39 on 200. Eleven held by the same player were still working as districts but had lost Base, one was absent or under a different owner, and two gained or regained supply. Of those eleven, six first losses followed construction, three followed confirmed harvests and two had unresolved resource removal. Full kept all 59 supplied Bakers observed on turn 175 and added nine by turn 200. The game uses a census every 25 turns, so brief losses between the snapshots can be missed.

For Bakers at turn 200, Lite had 18 functioning Quarters with working Base and a mapped Stage 2 customer district. Eleven had both working buildings, five had only the producer and two had only the customer building. Full had 44 such sites, with both buildings at 31. Compare retention and building completion on the new seeds before choosing which part of that shortfall to address first. The Stage 4 comparison additionally requires working Specialty supply and checks the identity of a Wonder customer.

### Which Stage 2 gaps recur

The four Online seeds provide five matching censuses from turns 100 through 200 at 25-turn intervals. Each row below counts observations of completed, unpillaged Quarters. A Quarter can appear at multiple censuses. An active Service also depends on research and its gameplay conditions.

| Bakers at each observation | Stock | AI Lite | AI Full |
|---|---:|---:|---:|
| Completed and unpillaged | 147 | 279 | 259 |
| No mapped Base deposit | 103 | 73 | 8 |
| Base deposit, no working Stage 2 customer district | 13 | 46 | 32 |
| Customer district and Base deposit, no working Base improvement | 17 | 46 | 42 |
| Working Base and customer district, one or both buildings missing or pillaged | 7 | 40 | 64 |
| Working Base and both working buildings | 7 | 74 | 113 |

Of Lite’s 73 Bakers observations without a Base deposit, 52 already had a working customer district. A recorded loss of the last Base explained 38 of those 52 observations, including 13 after a Commercial Hub and eight after a confirmed harvest. Nine had no Base at foundation or in an earlier census, and five had had Base without a matched first-loss record. This puts supplier retention ahead of another general Builder recruitment increase for Bakers. There were also 15 observations with both working buildings and a surviving deposit where the improvement was down. Ten of those had already been down 25 turns earlier. Those are candidates for the Builder repair and completion work.

For Tailors, the Stage 2 customer footprint dominated. Lite recorded 140 observations of functioning Tailors with Base, and 134 had no working mapped Harbor. Three of the six with a Harbor had both working buildings and Base. Full had 38 Tailors observations with Base and none with a Harbor. This comparison supports retaining the practical coastal-layout diagnostic as its own test. It gives little reason to raise Builder demand for Dockmaster chains.

Astra’s read of the earlier Online games prioritises three questions. Check when working Base and a customer first coexist, how long the unlocked and legal customer building waits after the producer completes, and whether the chain keeps its last Base over a comparable exposure window. A replay candidate is seed 037. On turn 183 the watcher recorded a Commercial Hub on Flax 1458, removing the last working Base of both the Bakers on 1457 and the Tailors on 1459. The Bakers had an operating Service the previous turn. The Tailors had yet to activate a Service. The report now counts those two affected foundations and the one physical supplier loss separately. Test site guidance here only if the Hub had an owned, legal alternative with comparable ordinary adjacency when submitted. Follow the Hub through actual placement, then count supplier survival and Service turns. If the threatened site was the only strong option, test earlier Quarter siting with alternative suppliers instead.

In that replay, check Chalco’s Hub contract 3950 when submitted on turn 178, when issued on 182, and when its new site appears in the watcher on 183. The passive observer reads all legal owned and frontier footprints, their ordinary Gold and private adjacency previews, and which Hub protection flags are active. This distinguishes a missing spatial clue from a published cue that loses to the native bid.

Chalco’s reviews named site 1383 on turns 172, 176 and 179. The fallback in `ai_lite_customer_strength.lua` used it to request the Commercial Hub type through the native player strategy. That path relies on standing SQL adjacency to guide the site. The native contract instead put the Hub on supplier 1458. The log shows no Chalco Hub guard activation. The replay should compare 1383 and 1458 while both are available, including whether the Hub can use a stronger spatial hint on 1383 and how that would affect its other sites.

Astra proposed protecting a last supplier when at least one legal owned alternative is within one point of ordinary adjacency. The archived Xochicalco Campus survey is a check on that rule. Its Flax site had +2 Science, the two best owned alternatives had +1, and frontier candidates reached +3 and +4. The [offline screen](../../tools/native_ai/late_placement/screen_supplier_guard.py) found no one-match clue. Six adjacent Plains separated the Flax from all those sites and also matched one weaker +0 Science frontier plot. Requiring an equally strong owned site abstained on this case.

The completed Chalco replay reproduced contract 3950 on turn 178 at value 2697, the game’s order on turn 182 and the loss of the shared Flax on turn 183. The Hub was producible throughout the surveyed pre-submission turns, and no supply guard was active. On turn 178 the Flax site had +1 Gold and +2 private adjacency. Safe sites 1383 and 1308 also had +1 Gold, with +1 and +0 private adjacency respectively. The site screen found only the six-Plains threshold. A one-point deduction would also penalise owned site 1235 with zero Gold while leaving both +1 sites clear in the screen.

The matched threshold trial activated a stock city modifier from turns 174 through 190 with Amount −2 and `TilesRequired` 6. The native preview deducted two private points on six Plains, one on four or five Plains, and zero on one or two. Both +1 Gold alternatives therefore lost one private point, while Gold stayed constant. The updated screen accounts for this prorating. A two-point amount needs a native preview on partial matches even when the chosen tile satisfies the full count.

With the modifier, the native Hub contract still opened on turn 178 and began production on 182. It reserved the safe plot 1383 at value 2629, finished the Hub by turn 184 and both Quarters retained their working Flax at turn 200. The Bakers had 102 Storekeeper turns and one Innkeeper turn, up from 84 Storekeeper turns in control. Eighteen of the extra Storekeeper turns followed the placement. Map-wide Services rose from 271 to 293 turns, with six active links on turn 200 against three in control. The Tailors kept its supplier and had no operating Service in either arm. A lighter dynamic guard should preserve more alternatives than this fixed two-point fixture. Screen it on additional maps before broadening it to a general customer policy.

The separate dynamic-only trial sets `CSC_AI_CUSTOMER_*` standing private yields to zero and keeps their named trading edges for the Lua catalogue. The existing city cues still provide a private signal for eligible supplied sites, and the supplier guard and scored Quarter sites use their original rules. A standing-only fallback can no longer make an empire-wide customer district request. The stock `EFFECT_DISTRICT_ADJACENCY` cue accepts a receiving district type and a count threshold for neighboring districts. Its parser and apply path have no named neighbor argument. Lua can identify exact trading Quarters and express a safe footprint with available spatial cues. This trial measures the effect of replacing the standing signal before extending the cue vocabulary or its trade scoring.

| Seed 281126037 through turn 200 | Standing control | Chalco guard fixture | Dynamic-only customer cues |
|---|---:|---:|---:|
| Active Service turns | 271 | 293 | 170 |
| Storekeeper / Innkeeper / Dockmaster turns | 263 / 6 / 2 | 284 / 7 / 2 | 170 / 0 / 0 |
| Active links at turn 200 | 3 | 6 | 2 |
| Supplied foundations / first last-Base losses | 20 / 8 | 20 / 7 | 18 / 4 |
| Dynamic customer cues / standing requests | 42 / 25 | 38 / 25 | 74 / 0 |
| Mean seconds, 152 matched popup-free turns | 4.36 | 4.43 | 4.56 |

Dynamic-only recorded no Hub-driven last-Base loss. It also lost 101 Service turns and finished with no supplied Tailors adjacent to a working Stage 2 district. Chalco had no Hub contract in the observed window. A Theater took the Flax on turn 128. The dynamic cue count grew as the standing request path disappeared. This implementation cannot replace the standing guidance on this seed. Use the standing build as the next control and improve how its placement comparison prices threatened suppliers.

Astra reviewed a reusable guard based on the successful Hub move. The trial runs when the existing one-match guard has no usable clue. It requires an owned, legal alternative that preserves the threatened material, connects to the same mapped Quarter and matches or improves the threatened site's ordinary adjacency. The fallback can use a single −1 terrain descriptor with a count between two and six. It may affect weaker sites when the threatened site has an equal or higher value in every ordinary yield and a strictly higher value in at least one. It leaves equally strong, stronger and incomparable safe alternatives clear. The rules come from the loaded customer catalogue and the choice reuses the city survey. Lua fixtures check the captured Chalco geometry pattern, the need for a linked alternative and the refusal to penalise a stronger option. The matched game uses the original +1 standing bonus and tests whether the general rule reaches the same native comparison and protects working chains.

The general guard ran on the matched seed through turn 200. It added ten
guard activations across four cities and six city/district pairs. Chalco’s
survey showed a −1 effect on the Flax and no effect on the +1 Gold alternatives.
The native Hub still started on turn 182 and finished by 185. It occupied
plot 1531, a different safe site with +0 ordinary Gold in the surveyed preview.
The available +1 alternative stayed clear and Civ’s overall comparison chose
the placement. At turn 200 both Quarters still had working Flax. Chalco’s
Storekeeper added 18 local operating turns and the new Hub had no Market yet.

Across the map, the general guard produced **305 active Service turns**
against 271 in the standing control and 293 in the fixture. The split was
288 Storekeeper and 17 Innkeeper turns. Five links operated on turn 200,
compared with three in control. Lite founded 20 supplied Quarters in both
runs. Last-Base losses fell from eight to five, including a fall from three
observed Hub-driven losses to zero. The control had two Dockmaster turns
and the general guard had zero. Mean elapsed time across the 155 turns
shared with the standing control and fixture was 4.33 / 4.40 / 4.41 s for
standing / general / fixture. Promote the rule only after another seed
confirms more Services without an offsetting loss in other chains.

### Builder timing and supplier jobs

Lite already wakes the city on a mapped building queue change and checks for legal work on the Quarter’s material tiles. Its temporary stock `Units` strategy opens a Builder preference when a producer exists or is buildable and a required supplier is down. Any charged Builder within six tiles currently suppresses that request. The distance check cannot tell whether the worker can reach the supplier or is committed to another job.

Valladolid on seed 301126083 shows why Builder supply and job selection need separate measurements. The watcher recorded the Flax Farm pillaged on turns 120 and 129. The native improvement tree reserved that plot on turns 120–122, 126 and 152. The Bakers had a Wind Mill and a working Stage 2 customer at turn 200, with neither adjacent Base supplier working. Lite marked the city due when the Mill entered the queue on turn 224 and requested a Builder on turn 226, when the stock strategy also queried the request positively. Spain’s native improvement contract 5303 was submitted on turn 228 and bought a Builder in Madrid on turn 236. At turn 250 the Mill and customer were working and both Base suppliers were still down. The remaining question is which jobs took the available Builders and whether either Valladolid supplier could compete in those comparisons.

The retained Builder competition trace covers the first two interruptions. On turns 120 and 121 the tree found a Builder for Flax and immediately failed its movement node. Turn 122 opened a unit request and the tree issued repair on turns 125 and 126, before the next pillage. On turn 152 it reserved Flax again, opened a request at 295 and found a Builder on turn 154. Movement failed immediately. On the next turn the city selected a different Plantation job at 367 and issued that repair on turn 165. The Valladolid replay keeps the original cached Lite bytes and records the two material plots, nearby occupancy and Spanish Builders’ positions, charges and orders from turns 117–165. The native tree and operation logs resolve jobs inside those turn boundaries. This gives a direct check on movement and competing-job handoffs before testing a stronger signal.

The completed replay reproduced those reservations and movement results. An opposing unit occupied the Flax on turns 119–120. Builder 3080197 reached it on turn 124 with two charges and no movement left. A native repair operation was added for that Builder on turn 126, and the Flax first read as repaired on turn 127. It worked for two observed turn starts before the next pillage on turn 129. On turn 154 the Flax was empty and Spain had four charged Builders elsewhere, each with zero movement at the observed boundary. The Flax remained pillaged through turn 165. The other Base, Cattle, had no improvement throughout the survey. Native `UnitOperations.log` shows which Builder got an operation but does not name its target. The optional stock UI operation fields were unavailable for these observations. The practical opportunity is a completed alternative supplier or an earlier safe repair, so the reserved Flax job should not be counted as success and these observations do not support increasing empire-wide Builder demand.

First screen the last eligible supplier from the building queue event through plot job nomination, reservation, Builder acquisition and actual repair or improvement. Separate restoring a pillaged Farm from constructing a new improvement. Lite’s private `Improvement_Adjacencies` rule reaches the ordinary pre-reservation build valuation ([AI-N166](https://github.com/hennogous/civ6-ai/blob/main/references/engine/findings.md#ai-n166)); check which parts of that value a repair uses before changing the weight. Measure turns from producer commitment or supplier damage to the first working supply, plus active Service turns. Real Strategy’s Lua-controlled strategies and the unit and improvement preferences in RHAI5 and AI+ illustrate native ways to change priorities. Broad changes to their weights would affect many jobs unrelated to CSC.

### Ready customer buildings that lose production

On fresh seed 31226089, four Lite Bakers had an operating Mill, working Base
and an adjacent working City Center but no Granary at turn 250. Buhen was
already in that state at turn 125. Malinalco and Edinburgh were there by turn
200, and Kawa was there by turn 250. Stock UI readbacks showed the live +4
private potential yield on the missing Granaries. None of the four entered
production after the readbacks. The two recorded Edinburgh Granary submissions
were on turns 105 and 112, before its observed ready chain. Buhen spent its
production on units, districts, Wonders and multiple CSC buildings while the
Granary remained missing. This is a downstream opportunity even when placement
and the first working material succeed. Check the building nomination and the
queue separately. Native queue fallback can select a building without a
CityBuild contract.

Astra recommended a matched turn-250 trial at +12 private yield for a ready
Stage 2 customer building. Keep the existing readiness gate, producer values,
strategy requests and review cadence. The inputs come from the live building
catalogue and the adjustment ends when the city owns the building. Track how
long the Granary signal is active, whether the native comparison or city queue
selects it, first construction and the resulting Storekeeper turns. If the
higher live preview repeatedly fails to produce queue starts, trace building
nomination and fallback selection before trying a higher value. The four
ready-but-missing Granaries explain only part of the fresh benchmark deficit.

The +12 trial completed through turn 250 on seed 31226089. The 248 Service
observations shared with stock and Full show a gain of **459 active turns**
over Lite’s +4 control. Lite reached **75.5% of Full’s Service gain** at
**34.4% of Full’s added mean turn time** across the 192 intervals common to
all four games. The remaining distance to 80:30 on this seed is 86 active
Service turns and about 0.15 s per turn. The replay retained the endpoint
save and restored the settings.

| Small Online, common T250 comparison | Stock | Lite +4 | Lite +12 buyer | Full |
|---|---:|---:|---:|---:|
| Active Service turns | 0 | 966 | 1,425 | 1,888 |
| Bakers Storekeeper turns / distinct links | 0 / 0 | 705 / 9 | 1,080 / 16 | 1,623 / 20 |
| Bakers Innkeeper turns / distinct links | 0 / 0 | 188 / 3 | 306 / 7 | 235 / 4 |
| Tailors Dockmaster turns | 0 | 0 | 0 | 30 |
| Tailors Sacristan turns | 0 | 73 | 39 | 0 |
| Mean seconds per popup-free turn | 5.35 | 6.33 | 6.50 | 8.70 |
| Maximum seconds | 16.16 | 26.27 | 32.13 | 32.87 |
| Mean seconds over the final 50 turns | 9.15 | 10.62 | 11.02 | 15.61 |

Edinburgh received the +12 cue and completed its Granary on turn 169. Its
Storekeeper operated for 79 turns. The Bakers on plot 1713 in El Kurru,
called Kawa in the control, got a native Granary contract on turn 212 and
bought the building on 213. Its Storekeeper operated from turn 214 to 250.
Buhen’s queue began a Granary during a different owner’s tenure and did not
finish it. Malinalco still had no Granary queue record. At turn 250 nine
Bakers had both working Stage 2 buildings and supply, against six under +4.

The stronger building signal changed the wider game. Last-Base losses went
from 13 of 37 supplied foundations to 20 of 36. Of those 20 losses, eight
followed harvests, five followed ordinary districts, three followed Wonders
and four lack a matched cause. The three Wonder losses and one Campus loss
removed working suppliers, and three of those four Quarters had been running
a Service on the preceding turn. The general customer guard addresses the
mapped district choice. Harvest and Wonder placement remain separate routes.
The combined replay checks whether +12 and the general guard can keep the
building gains while protecting more suppliers under the same controls.

The combined replay reproduced all 1,425 matched Service turns, the same
20 last-Base losses and the same endpoint economy as the +12-only run.
It activated the added customer guard ten times across four cities. The
targeted Hub-loss class that responded on 037 did not occur in the +12 game
on this seed. Combined Lite averaged 6.448 s on the same 192 intervals, or
32.8% of Full’s added time. That puts 80:30 within 86 Service turns and
0.094 s per turn here. The nine functioning Bakers with working Base and a
working Stage 2 district all had both buildings on turn 250. Preserving
and recovering supply now offers more room than increasing the buyer
value again. The six distinct harvest losses included ordinary Build City
Improvement reservations on Sheep, Cattle, Wheat, Maize and Flax. Use the
native resource-retention valuation from AI-N171 as a candidate for that
specific route and keep Wonder placements separate.

At turn 150 Lite already had eight operating Bakers building pairs versus
seven for Full, with 12 working Base-and-customer layouts apiece. By turn
250 Lite had nine working layouts and nine pairs. Full had 18 layouts
and 14 pairs. All nine missing-Granary cases sampled in Lite received the
private buyer signal during the game. A source review with Astra found
that a seller or supplier event can leave a separate customer city on
its ordinary review schedule. At the next recorded census after each
of the 15 published Granary activations, the buyer city owned the adjacent
Bakers. Prioritise supplier survival in the next replay. If a separate-city
readiness delay appears in a matched trace, test the event wake with the
+12 weight and review budget held fixed.

The retention trial used the combined replay as its exact control. The
live database had one private retained-yield point on seven harvestable
Base resources. RHAI5 uses the same native resource-yield table for its
private resource weighting. Harvest payouts and real resource yields were
unchanged. The replay used the Firaxis core alone, saved at turn 250 and
restored the player settings.

| Small Online, common T250 comparison | Stock | Combined Lite | Lite with retention | Full |
|---|---:|---:|---:|---:|
| Active Service turns | 0 | 1,425 | 1,392 | 1,888 |
| Storekeeper turns | 0 | 1,080 | 1,122 | 1,623 |
| Innkeeper turns | 0 | 306 | 157 | 235 |
| Sacristan turns | 0 | 39 | 113 | 0 |
| Dockmaster turns | 0 | 0 | 0 | 30 |
| Mean seconds, 188 matched popup-free turns | 5.33 | 6.42 | 6.90 | 8.66 |
| Mean seconds, final 50 turns | 9.21 | 10.76 | 11.42 | 15.69 |

Confirmed harvests took the last Base from eight to three Quarters and
from six to three distinct plots. The three plots were different from the
control's, so the aggregate shift includes changed layouts and decisions.
Across the whole game, last-Base losses fell from 20 of 36 supplied
foundations to 15 of 34. Among foundations with a full 100 turns of
follow-up, first losses rose from seven of 29 to nine of 29, and the
Storekeeper gain came from fewer distinct links (11 versus 16). Eleven
Service links operated at the endpoint against 12 with the combined
policy. Park the global resource yield. Continue with the growth schedule
and the unchanged +12 buyer and supplier-guard policy.

### Combining the growth schedule with stronger buyer guidance

The turn-250 replay changed the scheduling module alone, with the
completed +12 buyer and supplier-guard game as its control. The runner
checked the opening and exact SQL and Lua fingerprints before launch.
Both games completed and saved at turn 250 without CE. The growth run
restored the player settings.

| Small Online, common T250 comparison | Stock | Combined Lite | Lite with growth coalescing | Full |
|---|---:|---:|---:|---:|
| Active Service turns | 0 | 1,425 | 1,337 | 1,888 |
| Storekeeper turns | 0 | 1,080 | 1,098 | 1,623 |
| Innkeeper turns | 0 | 306 | 86 | 235 |
| Sacristan turns | 0 | 39 | 119 | 0 |
| Dockmaster turns | 0 | 0 | 0 | 30 |
| Bakers Stage 4 Entertainment Service turns | 0 | 0 | 34 | 0 |
| Mean seconds, 190 matched popup-free turns | 5.34 | 6.40 | 6.84 | 8.69 |
| Mean seconds, final 50 turns | 9.15 | 10.71 | 12.07 | 15.61 |

The change reduced city reviews from 1,684 to 1,514 and urgent reviews
from 610 to 485. Supplied foundations rose from 36 to 39, with first
last-Base losses rising from 20 to 21. At turn 250, nine Bakers had working
Base, a working customer and both Stage 2 buildings in the combined game.
The growth replay had four. Active Service links fell from 12 to seven.
Keep the original schedule for fresh qualification. The new schedule's
earlier gain depended on the policy and the turn window.

### Independent qualification on 41226091

The independent qualification opening is Small
Continents map seed `41226091`, game seed `41226092`, with the same Online
speed, six seats, roster and turn-250 endpoint as `31226089`. The seed was
chosen before the last two screens. The selected Lite policy is the
completed `lite-combined-customer-t250` +12 buyer and supplier-guard run,
which had the strongest Service and timing outcome among those screens.
The game controller started the fresh benchmark using its exact SQL and
Lua fingerprints. Stock and Full retain their qualified presets.

All three games reached turn 250 and restored the player settings. The
opening maps, seats and starting sites matched. The Firaxis Core loaded in
all three, with the qualified CE build present only for Full. Its Core
census and verified autosave reached turn 250, and reloading the save
reproduced Core 250 and UI 249. The last verified Full Service count is
18 on turn 249. Stock had zero active links and Lite eight at turn 250.
The matched Service sum uses the 248 shared observations through turn
249. The timing summary uses 177 intervals with timestamp pairs in all
three games, excluding observed popup and five-turn handoff intervals.

| Small Online seed 41226091 | Stock | AI Lite | AI Full |
|---|---:|---:|---:|
| Active Service turns | 17 | 1,030 | 2,663 |
| Storekeeper turns / distinct links | 17 / 1 | 866 / 10 | 2,140 / 18 |
| Innkeeper turns / distinct links | 0 / 0 | 134 / 3 | 277 / 3 |
| Sacristan turns / distinct links | 0 / 0 | 30 / 1 | 246 / 3 |
| Quarters founded beside owned Base / all foundations | 10 / 26 | 33 / 39 | 28 / 28 |
| Supplied foundations that lost their last Base | 5 | 12 | 0 |
| Functioning Bakers with Base and an adjacent Stage 2 host at turn 250 | 0 | 10 | 21 |
| Of those, with an improved, unpillaged Base | 0 | 8 | 20 |
| Of those, with both Stage 2 buildings working | 0 | 6 | 16 |
| Mean / maximum matched seconds | 4.79 / 16.16 | 6.23 / 19.98 | 8.26 / 26.23 |
| Mean / maximum matched seconds, turns 201–250 | 8.27 / 16.16 | 11.24 / 19.98 | 15.24 / 26.23 |
| Endpoint AI survivors / cities / population | 4 / 40 / 379 | 4 / 45 / 501 | 5 / 51 / 598 |
| Endpoint production / food surplus per turn | 1,262 / 127 | 1,581 / 224 | 2,131 / 184 |
| Endpoint gross / net Gold per turn | 1,035 / 233 | 2,028 / 732 | 2,357 / 586 |

Lite produced 1,013 additional Service turns for 1.44 more seconds per
matched turn. Full added 2,646 Service turns and 3.48 seconds. Lite reached
**38.3%** of Full's gain at **41.4%** of its added time. That leaves 1,104
Service turns and 0.40 seconds per turn to the practical 80:30 target on
this seed. The 80:20 timing target is 0.75 seconds below Lite's result.
Pooling the exact same Lite policy on 31226089 and 41226091 gives 17 /
2,455 / 4,551 Service turns and 5.08 / 6.34 / 8.49 seconds per matched
turn, or **53.8%** of the added Services for **37.0%** of the added time.
The earlier seed 301126083 pass used a different, weaker buyer policy.

Lite guided initial placement well enough to put 33 of 39 foundations
beside Base. Six of the 12 last-Base losses followed district placement,
five followed confirmed harvests and one followed ownership change.
Teotihuacan's Aqueduct contract 2667 appeared on turn 128 and removed its
working Rice on turn 144, interrupting a Storekeeper. Xochicalco's Hub
contract 4014 appeared on turn 169 and removed the last working Flax at
plot 1929 on turn 176. The adjoining Tailors had a working Sacristan one
turn earlier. Lite reviewed the city on turns 165 and 172, so a replay
should inspect the eligible alternate footprints and guard coverage
before changing weights. At foundation, 19 Lite Bakers and 22 Full
Bakers already had both owned Base and an adjacent owned City Center.
At turn 200, the gap had widened to 10 versus 18 functioning Bakers
with both a surviving Base and an adjacent completed Stage 2 host.
Supply survival and continued access to that host explain more of the
late gap than an initial preference for City Center adjacency alone.

Joining the foundation to the same owner's endpoint census shows where
the 25 Lite Bakers fell out. Six had a working Stage 2 chain. Of the rest,
six lost their last Base, three founded without Base, five were absent,
held by another owner, or out of operation, three lacked an operational
Stage 2 host, one lacked a working improvement and one lacked one or both
working buildings. Full finished 16 of 23. Its seven remaining cases
included four with the producer alone, one without a working improvement,
and two absent or out of operation. Six of Lite's 14 Tailors lost their
last Base and four surviving supplied Tailors lacked a Harbor. Full also
had four surviving supplied Tailors without a Harbor.

The one extra AI survivor in Full explains 329 of its 1,633 additional
Service turns over Lite. The four seats alive in both games contributed
1,304 of the gap. Scotland contributed 504 of those. In Lite it put a
Tailors on plot 1361 on turn 65 and another on 1360 on turn 148. They
shared the same Cotton. In Full the Tailors on 1360 began operating a
Sacristan on turn 107. The turn-100 census already showed a Temple
operating at the Holy Site on 1433, while the other neighboring Holy Site
on 1361 was still unfinished. Later both carried qualifying Temples.
Lite's Dumbarton Tailor was trading with a Market by the late censuses.
That transaction is valid, but the Sacristan uses a mapped Temple. A
Stage 3 trading host is therefore a wider category than a Service host.
The two occupied tiles suggest checking whether Lite could keep a legal
producer and Service customer footprint open before the early Quarter bid.
The Lite planner proposed 1360 for Stirling on turn 63 and 1361 for
Dumbarton on turn 64. Both proposals depended on sole Base 1286. It
subsequently renewed the Stirling plan. The native readback had Stirling
at two of two district slots on turn 63 and Dumbarton at zero of one on
turn 64. Stirling had already submitted its Holy Site on turn 47.
During Dumbarton's turn-64 review,
four of its mapped customer district types were eligible, with no safe
customer pattern selected. A priority change among already expressible
patterns would leave that particular review unchanged. A short read-only
replay now records both cities' ownership, sites, available district
slots, and exact adjacency around the Holy Site and Quarter contracts so
we can test the order and geography of a joint plan.

Astra reviewed both routes. The optional terrain-threshold guard needs
a mapped customer and a safe replacement beside the same Quarter, so it
cannot help an unrelated Aqueduct. The existing Bakers rank already
rewards Stage 2 hosts. A real Stage 3 partner and better materials can
still outrank one. Napata, contract on turn 150 and foundation on plot
1915 at turn 158, is the first joined placement to test that ranking.
The diagnostic replay pins the fresh Lite SQL, Lua and opening and reads
three cases through turn 180. It surveys Aqueduct housing and legal
footprints, Hub alternatives and active guards, and Napata's owned Base
and Stage 2 geometry. Use any safer alternative to screen a subsequent
policy change. The two recorded interruptions alone cannot make up the
1,104-turn gap, so keep measuring how many working chains the AI opens.

### Last working supplier at reservation

The turn-180 diagnostic replay reproduced all three contracts. Teotihuacan
had one legal Aqueduct tile on turns 127–128. It occupied its Rice.
Napata's surveyed legal owned sites had either Base or an adjacent Stage 2
host, with no site having both at submission. A different site weight
could not give either city the missing alternative.

Xochicalco had six legal owned Hub sites. On turn 168 the offered Flax
site 1929 previewed +3 Gold and one private adjacency point. Safe site
2004 had the same Gold at zero private adjacency. Safe site 1928 also
bordered the Quarter and reached the full +3 Gold and one private point
on turn 169. It had only +2 Gold at the prior city review and turn-168
survey. The original guard showed zero active rules for this Hub. Every
terrain clue with a multiple-match threshold on 1929 also hit a strong
alternative. Four adjacent Plains Floodplains distinguish 1929 from both
strong alternatives and also reach the weaker +2 Gold site 2003.

The new matched trial keeps the existing guard, city review schedule and
ready-buyer values. If the terrain guard finds no safe clue, it may use a
signed feature threshold to deduct one private unit from a mapped customer
target on the last working Base of a completed Quarter. An owned, legal
substitute must match or exceed the target in every ordinary adjacency
yield. No equal or stronger alternative can take the deduction. The
fallback uses the existing city slots and native district comparison.
Follow the Hub through reservation, construction and the Sacristan link.

#### Feature threshold reached the Xochicalco contract

Through turn 180, the stock XP2 readback confirmed one private point
subtracted on both four-Floodplains footprints. The Flax site 1929 went
from +1 to zero private adjacency. Weaker site 2003 went from zero to
−1. Sites with three or fewer qualifying features kept their private
scores, and every site kept its ordinary Gold. The guard was active from
turn 137 in Xochicalco. The same Hub contract 4014 arrived on turn 169
at 2,925 instead of 2,932 and started on turn 175. On turn 176 the Flax
survived and its Sacristan continued through the last UI sample on 179.
The original Sacristan stopped on 175. The turn-250 replay also records
the Hub's actual construction plot and completion.

Across all 178 shared UI samples, the guard arm added one Service turn,
from 508 to 509. Sacristan gained four turns while Storekeeper lost three.
Last-Base losses fell from seven to six among 29 supplied foundations in
both arms. Across 137 matched popup-free intervals, elapsed means were
4.557 and 4.575 s. The local win warrants the full turn-250 comparison.
The treatment save's Core reached turn 180 and the settings restoration
verified. The UI observer stopped one turn earlier.

#### Full turn-250 result with supplier feature guards

The longer replay reproduced the same Hub contract. The city put the
foundation on safe plot 1928 by turn 176 and completed its Hub on turn
180. Plot 1928 had the same +3 Gold as the protected Flax plot. The
Sacristan remained active through turn 250. The treatment's save checksum
and settings restoration verified, with CE absent.

| Small Online seed 41226091 | Stock | Combined Lite | Lite with feature guard | Full |
|---|---:|---:|---:|---:|
| Active Service turns | 17 | 1,030 | 1,071 | 2,663 |
| Storekeeper turns / distinct links | 17 / 1 | 866 / 10 | 788 / 10 | 2,140 / 18 |
| Innkeeper turns / distinct links | 0 / 0 | 134 / 3 | 169 / 4 | 277 / 3 |
| Dockmaster turns / distinct links | 0 / 0 | 0 / 0 | 10 / 1 | 0 / 0 |
| Sacristan turns / distinct links | 0 / 0 | 30 / 1 | 104 / 1 | 246 / 3 |
| Last-Base losses / supplied foundations | 5 / 10 | 12 / 33 | 14 / 35 | 0 / 28 |
| Mean seconds, 177 shared popup-free intervals | 4.79 | 6.23 | 6.35 | 8.26 |
| Final 50 turns, mean seconds | 8.27 | 11.24 | 12.00 | 15.24 |

Nine Service links operated at turn 250, compared with eight in the Lite
control. The feature guard's 74 additional Sacristan turns account for
the improvement at Xochicalco. The wider game gained 41 Service turns,
lost more Bakers supply in other locations, and averaged 0.117 seconds
longer across the four-arm comparison. On its own comparison with stock
and Full, the trial reached 39.8% of Full's gain at 44.7% of Full's added
time. Keep the feature threshold as a proven local control and leave its
general promotion pending. The next policy opportunity is creating viable
producer and Service customer pairs earlier, which can gain more than
protecting the isolated chains that already work.

### Scottish Cotton survey and paused handoff

The final read-only replay reproduced Lite's opening and native contracts
through turn 100. At Stirling's turn-47 Holy Site submission, both of
Full's eventual Holy Site tiles, 1361 and 1433, were unowned.
Stirling placed its Holy Site on 1506 and had used both of its district
slots by turn 63. It had acquired 1433 in the meantime, and an Industrial
Zone claimed that tile before turn 82. Matching Full's first two sites
would have required different land acquisition, slot timing or both.

Dumbarton had a more direct opening on turn 82. Its completed Tailors at
1361 still used the working Cotton at 1286. It submitted a Holy Site and
owned legal adjacent sites, including 1362. The city-level customer review
found no safe clue. Its native contract started at non-adjacent plot 1509.
That gives a controlled case for moving a customer the AI already chose
to build. Record the ordinary yield comparison before deciding whether
the adjacent alternative was competitive. Record the Temple and actual
Sacristan effect as separate follow-through checks.

Astra's stocktake gives the largest payoff to making more early, durable
Bakers pairs. Storekeeper accounts for 1,274 of the 1,633 Service-turn
gap on the fresh seed, and 1,304 of the total gap came from the four
seats that survived in both arms. The stronger +12 customer-building
weight, exact-input cache and original city-review schedule remain the
comparison policy. Retain the feature guard as a proven local option.
On the pooled two-seed benchmark, 80:30 would take another 1,190 Service
turns and about 0.24 s less per matched turn. The older seed that met
80:20 used a different policy. Treat 80:30 as a stretch target pending a
repeatable gain across maps.

For a finite next push, first use the two existing seeds to count early
owned, legal and supplied layouts with an actual Service customer. Split
closed capacity and absent geometry from missed native placements and
missing customer investment. Check City Center access from the Bakers
Quarter side. For the Dumbarton-type district choice, test reusing the
bounded Quarter cue search when a single customer clue cannot distinguish
a competitive site. Screen one replay and one independent case before
spending two matched full games on the candidate. A repeatable Service
gain warrants held-out qualification. The original controller settings
and both endpoint saves verified. The goal is paused and no further
games have been started.

## Customer placement and non-Storekeeper Services

This resumed push gives first priority to the Services that need a customer
district other than a City Center. There is only one Storekeeper build
order. Track it as a regression alongside the total Service gains. The
same qualified Lite policy starts with these matched turn-250 results.

| Online seed | Stock non-Storekeeper | Lite non-Storekeeper | Full non-Storekeeper | Lite share of added turns |
|---|---:|---:|---:|---:|
| 31226089 | 0 | 345 | 265 | 130.2% |
| 41226091 | 0 | 164 | 523 | 31.4% |
| Pooled | 0 | 509 | 788 | 64.6% |

The first candidate reuses stock signed spatial clues for a customer with
an authored Service. It runs only if the existing single clue cannot
choose a site. It derives partners from the actual gameplay modifier
catalogue and requires an owned, legal, deposit-free site beside a
supplied Quarter or an owned planned Quarter. The pattern uses at most
two positive and two negative terms. No other surveyed site receives a
positive lift, and stronger ordinary sites keep their original scores.
It also abstains when a stronger owned ordinary alternative exists.
The short replay applies this candidate only in Dumbarton around turn 82
and holds the rest of the original starting policy fixed. Compare ordinary
Holy Site adjacency, slot availability, the actual chosen plot, Temple
construction and Sacristan operation.

At turns 80 and 82 the native UI showed +1 Faith on both candidate 1362
and the city's eventual plot 1509. The 1362 preview also carried the
standing +1 private adjacency for its Tailors. Two unowned alternatives
had +2 Faith. The first signed search found no Holy Site pattern and
the city again founded at 1509. The next replay published a threshold
pattern on turn 80. Two adjacent districts and two Plains Floodplains
each awarded one private point, and each adjacent Forest deducted one.
Before submission, the native preview for 1362 rose from +1 to +3 private
adjacency, with +1 Faith throughout. Plot 1509 kept +1 Faith and zero
private adjacency, and Dumbarton still founded its Holy Site there by
turn 84. On the qualified control, the Temple finished its production
on turn 98 and the Tailor on turn 200. If a placement changes, follow it
past that producer window to measure the realised Sacristan effect.

Both short replays reproduced contract 1350 at value 680 and finished
the Temple on turn 98. They reached turn 180, preserved endpoint saves
and verified settings restoration. Through the common turn-175 census,
the qualified Lite control and both trials each had 64 non-Storekeeper
turns (34 Innkeeper and 30 Sacristan), 416 Storekeeper turns, seven
completed Quarter-first Hub links and one customer-first Holy Site link.
Each lost seven last Base deposits and zero last Specialty deposits.
Across 134 popup-free turns, control, first signed trial and threshold
trial averaged 4.70, 4.61 and 4.77 seconds and peaked at 17.18, 17.77 and
18.02 seconds. The cue trial held normal production and placement here.

The threshold trial exposed a land-ownership condition. Unowned plot
1507 had +2 Faith and two adjacent districts. Its preview lost one
private point from Forest because the dynamic generic district bonus
only counted on a plot owned by the evaluated player. The reference
Gathering Storm DLL `324c51e9` checks the plot owner before the generic
district-count call in `GetPlayerYieldFrom`. The installed DLL
`4de40abf` retains that instruction sequence, with the owner comparison
at RVA `25f761` and the adjacent district-count entry at `260610`. The
feature and terrain descriptors run separately. The solver now checks
every frontier footprint in both ownership states. An offline search of
the 16 surveyed Holy Site alternatives found no safe bundle of up to
two positive clues and two deductions for 1362 on turns 80 or 82, even
with positive thresholds of up to six neighbors. The native preview
confirms delivery of the original cue. Per-site native comparison
scores would be needed to say why its boost did not change the winner.

A second offline search allowed a deduction on the target itself when
the bundle still gave it a net benefit. For example, +1 per two Plains
Floodplains and +1 per five Plains, with −1 per Farm and −1 per three
Plains, left the surveyed equal or stronger sites at zero and awarded
1362 one point. This is a geometry result. The current trial still uses
the smaller vocabulary. Astra recommended a single isolated strength
check if Stirling is also inert, then checking the other build order
with an operating Service customer. A stronger forecast needs a separate
readback because changing a descriptor's amount changes its partial-match
rounding. The candidate must preserve the stronger frontier sites.

The prepared strength probe uses six signed terrain and feature
descriptors. On all 80 recorded site previews from turns 79–83, their
integer sum is one on 1362 and zero elsewhere. The diagnostic private
yield weights that one unit by six before the native strategy weight.
That preserves descriptor rounding and adds no value to an equal or
stronger rival, including after frontier purchase. The Lua switch
checks the current legal plots again and withdraws if it can no longer
isolate 1362. Only the Dumbarton replay uses this diagnostic yield. Its
turn-225 endpoint covers the control's turn-200 Tailor completion so a
changed foundation can be followed through to the Sacristan effect.

The live strength probe isolated 1362. Across turns 80–83 the native
preview showed one raw diagnostic unit on 1362 and zero on every other
surveyed site. On turn 82 Dumbarton submitted the same Holy Site contract
1350 at 699 instead of 680. It selected the contract on turn 83 and the
turn-84 readback showed a foundation on 1362 instead of 1509. The Temple
finished production on turn 104, against 98 in the control. This closes
the placement question for the scoped probe. Through turn 225 the new
pair produced zero Dumbarton Sacristan turns. Scotland had Divine Right
on turn 91. Dumbarton's final census confirmed a working Temple at 1362,
working Cotton at 1286 and the Textile Workshop at Tailors 1361, with no
Tailor building. The control had the Workshop by turn 125 and the Tailor
by turn 225, with its Holy Site elsewhere. The changed game submitted the
Workshop on turn 202 and had chosen a Spaceport by turn 209. This was a
placement success with the Stage 3 producer still outstanding.

The building valuation signal reached the city. Lite flagged the
Workshop on turn 105 and the native preview read four extra private
building yield units on turns 125, 175 and 200. Its turn-202 Workshop
contract was 710. The city had selected a Seaport the previous turn and
submitted a Spaceport bid of 3,347 on turn 202. Lite switched the local
signal to the Tailor on turn 209 after the Workshop became available as
its prerequisite. The native preview still read four extra units on
turn 224. Ordinary production continued on the selected Spaceport.
This case calls for earlier producer follow-through, with the native
competition retained.

Across the map, the matched turn-225 window recorded 129 versus 114
non-Storekeeper turns for probe and control. The probe recorded 92
Dockmaster turns from Madrid and Toledo and 37 Sacristan turns from
Ixtapaluca, across three producer cities. The control recorded 84
Innkeeper and 30 Sacristan turns across four cities. Storekeeper changed
from 710 to 799. Over 165 matched popup-free turns, control and probe
averaged 5.70 and 5.83 seconds and peaked at 17.18 and 21.33 seconds.
The shared late window averaged 10.23 and 10.68 seconds. The timing
comparison includes downstream game changes from the placement. The
controller verified settings restoration and preserved an exact turn-225
autosave, with a hash-matched copy in the player's Load Game directory.
The saved Service reader can follow that same build from turn 225 while
the game controller is free. It records the follow-through separately
from the matched replay and requires the original save and package hashes.

The saved follow-through reached turn 255 with the same CSC policy. On
turn 227 Dumbarton's Spaceport contract was cancelled. The city put its
production into a Flood Barrier from turn 228, reaching 839 of 960
production in the last logged queue read. The build log recorded no
Tailor contract or queue entry in Dumbarton from turn 225 onward. The
Service observer recorded zero Scottish Sacristan turns during the replay
and at the exact turn-255 readback. The city chose a different competing
investment once the Spaceport left the queue. An earlier producer decision
is the next place to test a complete Sacristan chain.

The original queue identifies a window before that long delay. The AI
selected a Cathedral under Default Specialization on turn 104, before
the Workshop first received its +4 local yield on turn 105. The city
then selected Kotoku-in through a separate Wonder contract. The Scots
had held Divine Right since 91 and Guilds since 96. The player-level
Workshop preference had been queried since 74. REA and Ghidra reconfirmed
the installed XP2 nomination and fallback calls and the live yield
consumer described in AI-N025 and AI-N026. The next paired replay uses
the same +4 in Dumbarton when its committed Temple has one turn left.
An inverse native requirement prevents overlap with the usual +4 as
the Temple becomes operational. Follow the first eligible Workshop
comparison and the actual queue before judging the larger Sacristan chain.

The stock `4de40abf` selector at RVA `3e3fd0` walks the building definitions
and checks immediate eligibility in the queue path. Then it reads the
cached building value and the sign of a separate planner preference.
`Default Specialization` labels the fallback's winning item. The Workshop's
`Buildings` strategy returned true on every turn 96–112 in the archived
replay. Earlier Granary traces found that a strategy's callback and
`Following` entry can coexist with zero preference at the native selector.
The selector uses the preference sign. [Building preference routing](../research/mods/csc-ai-granary-priority-20261031.md#why-this-route-is-likely-ineffective)

In the first timing replay, the Temple still had two turns left at the
turn-103 read. Its Workshop gate opened on turn 104 when the queue said
one turn left. The UI preview still showed zero on that turn. It showed
exactly +4 from turn 105 when the ordinary rule also became eligible.
Dumbarton chose the same Cathedral and then Kotoku-in. All 7,298 native
city-build records and 4,680 queue records before turn 150 matched,
as did the turn-150 census and 293 observed Service turns across the
map. The follow-up moves only the gate's queue lead to two turns and
records whether its native modifier is active before the city compares
the Workshop.

The two-turn follow-up activated the modifier on 103. The native UI
preview first showed +4 on 104, when Dumbarton again chose the Cathedral
at 803.6 through Default Specialization. The diagnostic modifier was
inactive on 105 and the ordinary preview remained +4. The later Kotoku-in
contract also won as before. Both timing arms reached turn 150 with
identical pre-endpoint decision and production records, the same census
rows, 280 Storekeeper turns and 13 Sacristan turns elsewhere. The
controller verified each save and restored the player's settings.

Astra recommends one +12 test with the same two-turn lead and the same
ordinary +4 handoff. The scope is a sensitivity test on the first city
production choice. Read Workshop legality, native preview and the actual
queue. If the Workshop wins, keep following the Tailor and Sacristan. A
preview with no queue change leaves the selector's cached value unresolved.

The completed two-turn +12 replay showed a legal Workshop
on turns 103 and 104. The trial modifier was active on both turns and
the Workshop preview read +12 by turn 104. The city still queued the
Cathedral at 803.6 through Default Specialization, then selected the
same Kotoku-in contract on 109. All 7,298 city-build records and 4,680
queue records before turn 150 matched the +4 control, as did the
turn-150 census and 149 shared Service observations. Both readings had
280 Storekeeper and 13 Sacristan turns, with no Workshop work in
Dumbarton. The controller verified the endpoint and restored settings.
The next timing comparison starts the
same +12 while the committed Temple has four turns left. The observed
decision settles by turn 110. This moves the input earlier in the
valuation cycle while preserving its strength and building eligibility.

The commitment replay activated the +12 modifier on turn 101 while the
Temple had four turns left. The native preview showed +12 on turns
102–104, and the Workshop was eligible. The city still selected the
Cathedral at 803.6 on turn 104 and Kotoku-in on turn 109. The +12 arms
had identical pre-endpoint city-build and queue records, respectively
4,069 and 2,770 rows, and identical turn-100 physical censuses. Across
109 common Service observations both recorded 90 Storekeeper turns and
zero non-Storekeeper turns. The controller verified the turn-110 save
(`bc5fcf612cc45ccb857804be7a71df1889de21f5bbe26322d1070962445c9e87`)
and restored settings.

On the installed XP2 binary, the city analysis job's ordinary building
call at `3e379d` enters NetValue at `52a030`. NetValue calls BuildingValue
at `52b8e0`, and the ordinary path stores the result in the city-center
plot row's building array. The queue selector at `3e3fd0` reads that
prepared array and applies the separate favorite sign. Ghidra matched
this writer/reader path to the shipped `4de40abf` image. The replay shows
how long the Workshop adjustment was visible and which item won. A
candidate-specific read of the prepared value would establish whether
the Workshop was scored higher and how far it remained from the
Cathedral. [AI-N026](https://github.com/hennogous/civ6-ai/blob/9340c6c/references/engine/findings.md#ai-n026)

The general weighted-site candidate uses the same one raw unit and
default weight six. It checks all revealed legal sites with terrain and
feature terms, and only considers a completed Quarter with working
material after the ordinary cues abstain. A separate yield preserves
the integer rounding of each descriptor. The search compares the sums
of up to three positive and three negative terms. Within each host
review it deduplicates contribution vectors and stops before more than
30 unique terms. A weighted cue must sum to zero on every other site,
including the frontier. The same six-rule result was found on the
recorded turns 79–83, with 20 distinct vectors and 1,351 subsets per
review. The package registers four stock thresholds for actual Service
district families. Runtime Lua attaches only the chosen terms.

The two matched turn-250 candidate games use the weighted fallback, the
linked-site and neighboring-Quarter discovery options, and the reverse
rank for operating Service customers. They reuse the qualified controls
on 41226091 and 31226089. This measures the combined placement treatment
under normal production competition. The isolated Dumbarton fixture
remains the causal strength test if earlier changes change its opening.
Reserve the unplayed map seed 51226097 for confirmation before promotion.

#### First weighted game through turn 225

Seed 41226091 reached the matched census on turn 225. Its original
observer civilisation was eliminated during the turn-235 interval. The
controller closed the game, restored settings and retained a verified
turn-230 autosave for continuation with the same Lite policy.

| Policy | Non-Storekeeper turns | Storekeeper turns | Total Service turns | Non-Storekeeper producer cities | Mean / max seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stock | 0 | 17 | 17 | 0 | 4.25 / 12.33 |
| Qualified Lite | 116 | 716 | 832 | 4 | 5.54 / 19.98 |
| Weighted Lite candidate | 34 | 646 | 680 | 1 | 6.07 / 21.18 |
| Full | 455 | 1,766 | 2,221 | 4 | 7.17 / 20.49 |

The comparison uses 224 common Service samples and 157 shared popup-free
turn intervals. The candidate produced 34 Dockmaster turns in Madrid.
Qualified Lite produced 86 Innkeeper and 30 Sacristan turns. At turn 225
the candidate had one active Dockmaster and five Storekeepers. Qualified
Lite had two active Innkeepers and six Storekeepers.

The weighted fallback ran 27 searches and issued three offers across two
plots before exit. At Tenochtitlan it marked Entertainment Complex plot
1712 on turn 58. Production started on turn 62 and the completed district
was recorded alongside the neighbouring Bakers at 1711 by the turn-75
census. Teotihuacan's Industrial Zone took the Bakers' last Rice on plot
1786 by turn 74. Qualified Lite also lost the Rice eventually, on turn
144 to a different district. Full kept it through turn 225. This chain
had its intended customer footprint, a working Honey supplier and no
remaining Base. The Entertainment Complex also still needed its buyer
building at the final matched census.

Napata's two weighted Commercial Hub offers both pointed to plot 1990.
The native build log recorded no Commercial Hub contract in that city
before the observer exit. The offers show where to place the district
once chosen. Production interest and material retention can still decide
whether the paired placement produces a Service.

#### Independent weighted game through turn 250

On 31226089, both Lite policies delivered 306 Innkeeper turns across
seven links and 39 Sacristan turns from one link, all in eight producer
cities. Both delivered 1,080 Storekeeper turns. Each ended with three
active Innkeepers and nine active Storekeepers. The candidate matched
Lite's observed customer placement order by district. Both lost 21
last Base deposits, including four losses of a last *working* Base to a
district. One extra last working Specialty improvement dropped out in
the candidate.

| Policy | Non-Storekeeper turns | Total Service turns | Mean / max seconds | Mean seconds, turns 201–250 |
| --- | ---: | ---: | ---: | ---: |
| Stock | 0 | 0 | 5.35 / 16.16 | 9.15 |
| Qualified Lite | 345 | 1,425 | 6.45 / 33.09 | 10.71 |
| Weighted Lite candidate | 345 | 1,425 | 7.10 / 35.97 | 12.01 |
| Full | 265 | 1,888 | 8.70 / 32.87 | 15.61 |

The table uses 248 common Service samples and 192 shared popup-free
turn intervals. The candidate published 40 ordinary site cues and made
25 weighted searches. Ten searches exceeded the term limit and no
weighted cue was published on this seed. The added turn time measures
the combined policy, including all its additional layout work. Keep
the qualified Lite policy as the benchmark control and retain the
released CSC policy.

#### Matched turn-250 result across both seeds

The first seed resumed from its verified turn-230 save. The initial
continuous replay stalled at a hidden diplomacy warning. A guarded
controller interval to turn 234 cleared the warning, then continuous
autoplay reached turn 250 and handed control to another living seat.
The original observer survived in the recovered segment. The clean
timings exclude the reload and the extra controller handoff. The
uninterrupted turn-225 comparison already showed the candidate's deficit.

| Policy | Non-Storekeeper turns | Storekeeper turns | Total Service turns | Non-Storekeeper producer cities | Mean / max seconds | Late mean seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock | 0 | 17 | 17 | 0 | 5.06 / 16.16 | 8.69 |
| Qualified Lite | 509 | 1,946 | 2,455 | 12 | 6.30 / 33.09 | 10.88 |
| Weighted Lite candidate | 403 | 1,866 | 2,269 | 10 | 7.04 / 41.43 | 12.63 |
| Full | 788 | 3,763 | 4,551 | 10 | 8.43 / 32.87 | 15.33 |

The comparison uses 248 common Service samples per seed, 366 shared
popup-free intervals overall and 72 shared late intervals. Qualified
Lite retained 64.6% of Full's added non-Storekeeper turns and 53.8% of
its total Service gain, for 36.8% of its added turn time. The candidate
reached 51.1% and 49.7% at 59.0% of its added turn time.

| Service | Qualified Lite turns / distinct links | Candidate Lite turns / distinct links | Full turns / distinct links |
| --- | ---: | ---: | ---: |
| Innkeeper | 440 / 10 | 306 / 7 | 512 / 7 |
| Sacristan | 69 / 2 | 39 / 1 | 246 / 3 |
| Dockmaster | 0 / 0 | 58 / 2 | 30 / 1 |
| Storekeeper | 1,946 / 26 | 1,866 / 28 | 3,763 / 38 |

At the endpoints, candidate Lite had three Innkeepers, one Dockmaster
and 14 Storekeepers. Qualified Lite had five Innkeepers and 15
Storekeepers. Both had zero active Sacristans. Full's gameplay reached
turn 250 on both maps. The Service UI stayed at turn 249 even after
reloading the exact saves. It showed five Innkeepers and 30
Storekeepers across both maps on that last observed turn.
Madrid's Dockmaster used
the existing ordinary Harbor cue on plot 2569. The candidate first
offered that plot on turn 153 and Madrid submitted a Harbor contract on
166. The control began offering the same plot on turn 169 and recorded
no Harbor contract in Madrid. The weighted fallback's three publications
were for two other plots.

Across the two games, qualified and candidate Lite recorded 33 and 31
completed Quarter-first customer pairs. Customer-first pairs numbered
nine and eight, with one and three unresolved orders. Last Base deposit
losses rose from 34 to 41, and district placement over a last *working*
Base rose from seven to eight. Full recorded five last Base deposit
losses, and zero district placements over a last working Base.

Keep the native site cue as a proven technique. Astra recommends
Teotihuacan's Industrial Zone as the next paired supplier test. The
general guard covers ordinary placeable districts, including Industrial
Zones. The active threshold fallback and the separate working-Base
feature trial require a mapped customer. An Industrial Zone next to
these Bakers is outside both specialized paths. First read the legal
alternatives and existing guard at the native reservation. Screen a
narrow deduction if there is a competitive footprint that keeps the
Rice. Track district placement, Rice survival, buyer completion and
the realised Service individually. Use Dumbarton to check the native
Tailor decision once its queue opens. Reserve seed 51226097 for a
candidate that first improves the matched controls.

#### Teotihuacan's Industrial Zone reservation

The turn-75 survey replayed the same opening, Lua and SQL hashes as the
weighted benchmark. It reproduced Industrial Zone contract 1080 at 1,570
on turn 72, selection on turn 73 and the foundation on Rice plot 1786 by
turn 74. The in-game guard recorded zero active Industrial Zone rules on
every surveyed turn from 68 through 75.

On the submission turn, the city had ten legal owned sites and seven
legal frontier sites. The Rice was the strongest ordinary-adjacency
site at +5 Production. The +4 owned alternative on 1861 would consume
Flax, a Tailors Base material. The +3 owned alternative on 1934 would
consume an ordinary Farm and has no mapped deposit. Civ was choosing
between real adjacency and material retention. A successful focused
test needs to check both deposits. Merely moving the Industrial Zone
to the next-highest-adjacency plot would exchange one supply risk for
another.

#### Paired material guard moves the Industrial Zone

The treatment retained the archived control opening and policy, then
enabled two city-bound deductions only for the recorded Industrial Zone
decision. A grassland floodplain threshold isolated Rice plot 1786. A
plains mountain threshold isolated Flax plot 1861. Both used Amount −1
and the separate private yield with default value 6. The live preview
on turns 69–73 showed −1 on each deposit and zero on the other 15 legal
sites. Ordinary Production adjacency held. The same contract 1080 was
submitted on turn 72 at 1,356 versus 1,570 in the control. Both were
selected on turn 73. The treatment founded the Industrial Zone on
the native +3 site, 1934, by turn 74. It covered neither deposit.

At turn 75, working Rice and Honey still supplied Bakers plot 1711 in
the treatment. In both arms its neighbouring Entertainment Complex
was complete at plot 1712 without the mapped customer building. The
replay establishes site choice and working Base retention. Service
performance still needs a naturally completed producer and buyer. The
controller verified the turn-75 save and restored the test setup.

#### Stavanger is an independent supplier case

Across the two qualified Lite controls, districts occupied the last
Base deposit on 15 occasions. Five affected a producer with an observed
Service in the preceding five turns. Three of those producers operated a
non-Storekeeper Service. Teotihuacan's Aqueduct ran over its Rice, the
Xochicalco Hub covered Flax, and Stavanger's Campus took Rice plot 1461
from Bakers plot 1536. Stavanger submitted Campus contract 4571 on
turn 182, selected it on 186, and the same Innkeeper link last operated
on turn 186. Its last working Base was removed by turn 187.

The saved turn-175 Stirling replay gives a short, usable lead-in. It
has the same seeded start, each of the 8,831 native city-build records
and 5,669 queue records before turn 175, and the same turn-175 census
rows as qualified Lite. It carried an extra scoped Stirling display
and placement probe whose city window ended before turn 175.

The saved control reproduced the Campus. On reload the native contract
had ID 4572 and the same value of 1,935 and turn-182 submission. It won
on turn 186 and founded on Rice 1461 by turn 187. Stavanger had an
owned, resource-free alternative at 1684 with the same +2 Science.
There were nine legal owned sites and no legal frontier sites on the
bid turn. Only the Rice reached a threshold of two adjacent Rainforest
tiles. The existing guard appeared on turn 184 and applied its penalty
to plot 1760, a different Quarter's sole Base deposit. The private
adjacency on the Rice stayed at zero. The same Innkeeper link ran on
turns 180–186 and was absent on turns 187–190. The controller verified
the turn-190 save and restored the test setup.

The one-unit treatment reached the native decision. The rule was active
on turn 180. On the bid turn the Rice preview read −1 private adjacency
and the safe site stayed at zero. Both still showed +2 Science. Contract
4572 was submitted at 1,902 versus 1,935 in the saved control and was
selected on turn 186 in both runs. The Campus again founded on the Rice
by turn 187. The treatment reached turn 250 and saved with a verified
readback. The Stavanger Innkeeper stayed down through the endpoint.
The stronger paired arm kept one raw unit on the same footprint and
priced it at four times the original private yield weight. At turn 182
the weighted preview was −1 on the Rice and zero on the eight other
legal sites. The Campus bid was 1,887, won on turn 186 and founded by
turn 187 on the safe +2 Science site at 1684. The Campus was complete
by turn 190 and the Rice remained improved. The same Innkeeper gained
52 observed turns after the destructive choice in the weaker arm. It ran
on turns 187–235, lapsed through 247 and returned on 248 after the AI put
production into the Bakery on 247. The link was active in the verified
turn-250 save. Both runs restored the player's settings.

Over the 63 shared Service samples on turns 187–249, the stronger arm
recorded 286 non-Storekeeper turns and 490 Storekeeper turns, up from 209
and 456 in the one-unit arm. These totals describe the two continuations
from this save. The fresh matched games will measure the reusable policy.

Qualified Lite already reviewed Stavanger on turn 180 after the Bakery
completed. The initial Campus submission preceded the first working
generic guard. The reusable candidate uses that existing review with an
earlier eligibility check for the protected footprint. It applies the
calibrated weight and reads the Service's producer, recipient and material
gates from CSC's gameplay catalogue. It can add one focused
deduction for an uncovered supplier during the existing city review, even
when a different rule already covers a nearby deposit. It checks for a
comparable owned site without a resource and rejects feature clues that
can spill onto other legal sites. Building and improvement changes wake
the cities that own the adjacent suppliers through the existing review
queue. The offline checks cover a buyer in another city, single Base and
Specialty requirements, an existing guard on another site, and rejected
alternatives. A separate replay option runs this policy from the same
Stavanger save for a live timing and coverage check.

In that replay the reusable rule discovered the Rice on turn 180 and
the Campus followed the safe site again. Stavanger's Innkeeper was
active in the verified turn-190 save. The preview showed two raw private
points of deduction on the Rice. The early eligibility path had also
activated an Observatory rule for Norway. Resolve the real district
type from the player's civilization and inherited leader traits, then
repeat the same replay to verify a single deduction. Both site guidance
and the supplier guard use the same district-family check.

The corrected turn-175 replay activated the Campus rule on turn 180.
On turn 182 the live modifier list showed the Campus feature rule active
and no Observatory copy in Stavanger. The native preview deducted one
unit on Rice 1461 and zero on the eight other sites. Contract 4572 was
submitted at 1,887, selected on turn 186 and founded on +2 Science plot
1684 on turn 187. Construction completed on turn 189. The working Rice
and Innkeeper both remained in the verified turn-190 save
(`c44dfaf33027db041d387e065d4920f09da9ada37bd7b33094201365b413b05c`).
This verifies the reusable rule on the pinned continuation. The two
matched turn-250 runs test its effect alongside the bounded placement
guidance in ordinary games.

#### First matched bounded-policy result

Small Online Continents seed `41226091` completed through turn 250 with
stock Gathering Storm GameCore and no CE module loaded for candidate
Lite. The comparison uses 248 shared Service samples and 175 matched
popup-free intervals. The late window covers 37 matched intervals in
turns 201–250.

| Policy | Non-Storekeeper turns | Storekeeper turns | Total Service turns | Non-Storekeeper cities | Mean / max seconds | Late mean / max seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock | 0 | 17 | 17 | 0 | 4.73 / 16.16 | 8.27 / 16.16 |
| Qualified Lite | 164 | 866 | 1,030 | 4 | 6.16 / 19.98 | 11.24 / 19.98 |
| Bounded Lite | 258 | 837 | 1,095 | 5 | 6.88 / 21.76 | 12.92 / 21.76 |
| Full | 523 | 2,140 | 2,663 | 5 | 8.22 / 26.23 | 15.24 / 26.23 |

Bounded Lite reached 49.3% of Full's added non-Storekeeper turns and
40.7% of Full's total gain for 61.7% of its added turn time on this seed.
It added 94 non-Storekeeper turns and 65 total turns over qualified Lite.
The main Lua review clock rounded to whole seconds. It recorded 19 and 22
seconds in total over the 175 common popup-free turns, with 979 and 1,009
city reviews respectively. The candidate ended with 48 AI cities versus
45 for the control. Use the elapsed turn comparison for overall player
impact. Separating Lua, native planning and later changes in the game
state would require a finer timer and a common save.

| Service | Qualified Lite turns / links / active at 250 | Bounded Lite turns / links / active at 250 |
| --- | ---: | ---: |
| Innkeeper | 134 / 3 / 2 | 151 / 3 / 2 |
| Sacristan | 30 / 1 / 0 | 104 / 1 / 1 |
| Dockmaster | 0 / 0 / 0 | 3 / 1 / 1 |
| Storekeeper | 866 / 10 / 6 | 837 / 7 / 5 |

Xochicalco's Sacristan linked the same Tailors and Temple in both arms
and started on turn 146. The control's Commercial Hub covered the last
working Flax on plot 1929 on turn 176. The candidate kept the Flax and
the Sacristan was active in its exact turn-250 save. The candidate's
additional guard reported the Flax from turn 184 for other district
types. The Hub selection on turn 176 predates that guard's first
recorded activation. Madrid's ordinary
Harbor cue targeted plot 2569 from turn 166. The city completed the
Harbor on turn 219, selected the Lighthouse on turn 244 and operated a
Dockmaster from 247. The control also proposed the same footprint and
recorded no Harbor contract in Madrid.

Each Lite arm produced 15 Quarter-first and six customer-first adjacent
pairs plus one unresolved order. District coverage of a last working
Base fell from three to two, while all last Base deposit losses rose
from 13 to 15. No last Specialty deposit loss was observed in either Lite
arm. The candidate logged 12 distinct operating-supplier deductions and
94 distinct Quarter plans with prospective customer space. It published
no cross-city fallback cue on this seed. The two-seed comparison will
show whether the gains recur and whether they justify the turn-time cost.

Matching those 94 plans by player, city, Quarter type and both plots
found 21 proposed layouts whose Quarter was subsequently founded as
planned, across 19 distinct Quarters. One also had the exact prospective
customer district complete at a sampled census. Both arms founded those
Bakers on plot 1193 on turn 84 and had the Hub on plot 1118 by turn 175.
The two layouts specifically ranked for an already operating customer
did not reach Quarter foundation on their nominated plots. The first
seed's strongest positive result was longer operation of existing links.

In Dumbarton, the ordinary full-game candidate still built its Hub on 1362
and left the Holy Site away from the Tailors at 1361. The Textile Workshop
finished on turn 122 in both arms. Dumbarton in the candidate never
completed the Tailor, and ownership of the intact working Cotton shifted
to the Aztecs on turn 226. The full-game case has a different production
and material history from the scoped replay that placed the Holy Site on
1362.

#### Matched bounded-policy result across both seeds

Both Small Online games reached turn 250 and restored player settings.
The campaign compares 248 shared Service samples on each seed, 367
matched popup-free intervals overall and 74 in turns 201–250.

| Policy | Non-Storekeeper turns | Storekeeper turns | All Service turns | Non-Storekeeper cities | Mean / max seconds | Late mean / max seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stock | 0 | 17 | 17 | 0 | 5.05 / 16.16 | 8.71 / 16.16 |
| Qualified Lite | 509 | 1,946 | 2,455 | 12 | 6.31 / 33.09 | 10.97 / 20.02 |
| Bounded Lite | 591 | 1,948 | 2,539 | 12 | 7.01 / 37.78 | 12.46 / 21.76 |
| Full | 788 | 3,763 | 4,551 | 10 | 8.47 / 32.87 | 15.43 / 32.87 |

Bounded Lite reached 75.0% of Full's added non-Storekeeper turns and
55.6% of Full's total gain for 57.2% of its added turn time. Qualified
Lite reached 64.6% and 53.8% for 36.7% of the added time. The 30% time
target on this matched sample is 6.08 seconds. Non-Storekeeper turns
changed from 164 to 258 on `41226091` and from 345 to 333 on `31226089`.

| Service | Qualified Lite turns / links / active at 250 | Bounded Lite turns / links / active at 250 | Full turns / links |
| --- | ---: | ---: | ---: |
| Innkeeper | 440 / 10 / 5 | 438 / 9 / 4 | 512 / 7 |
| Sacristan | 69 / 2 / 0 | 150 / 2 / 1 | 246 / 3 |
| Dockmaster | 0 / 0 / 0 | 3 / 1 / 1 | 30 / 1 |
| Storekeeper | 1,946 / 26 / 15 | 1,948 / 21 / 10 | 3,763 / 38 |

Full's final gameplay clock reached turn 250. Its last verified Service
samples were at turn 249, with five Innkeepers and 30 Storekeepers
across both maps. Stock's single observed Storekeeper link had ended by
turn 250.

On `31226089`, the reusable guard kept Stavanger's Rice through the
Campus decision in the normal game. Qualified Lite lost the last Rice
to the Campus on turn 187. Bounded Lite submitted the Campus at 1,887
after applying the guard on turn 180. The Rice remained working at turn
200 and later went under a Spaceport on turn 220. The Innkeeper ran for
turns 180–219 versus 180–186 in the control. The Spaceport's first
recorded proposal was turn 218 and had no operating guard receipt.

Meroë's Tailors at 2450 was rated beside the working Holy Site at 2377
from turn 154. The qualified and bounded arms both founded that Tailors
on turn 163 and started its Sacristan on turn 191. It recorded 39 and 46
active turns respectively. Bounded Lite lost the last Flax to a
Neighborhood on turn 237. In the control the Flax improvement went
away before the deposit was removed on turn 232. These were differences
in how long the same layout could run.

Across both seeds, qualified and bounded Lite had 33 and 32
Quarter-first pairs, nine and 11 customer-first pairs, and one and two
unresolved orders. Last Base deposit losses changed from 34 to 33,
including seven and eight cases where a district covered the last
working Base. Last Specialty deposit losses were zero in both arms.
Across 167 distinct prospective layouts there were 38 exact-type
Quarter foundations with an earlier matching plan. The only recorded
prospective footprint observed complete was also built in the control.
The planning trace records the first legal future partner, so this
counts those named sites only. The customer-first rank in Meroë
matched a layout the control also chose. The candidate issued 18
additional operating-supplier deductions and zero cross-city fallback
cues across both maps.

Keep qualified Lite while following up on the placement and time gaps.
Astra recommends separating the supplier guard from the speculative
placement additions. Test Xochicalco's Hub with qualified Lite and only
the reusable guard. For a cross-city placement, log the Meroë Hub's
own-city cue competition, working supply, legal sites, ordinary
adjacency and final footprint. A cheaper discovery path can begin with
actual supplied neighboring Quarters and check only their eligible
customers. Validate a single decision before widening the search.

The archived Xochicalco preview already identifies a testable difference
between the guard rules. On turn 168 the Hub had six legal, fully revealed
sites. Plot 1929 held the last working Flax and offered +3 ordinary Gold.
Plot 2004 offered the same +3. The four-floodplain threshold also matched
plot 2003, a +2 Gold site, and that was the only qualifying feature cue on
the Flax. The older Xochicalco trial allowed it and moved the Hub. The
current reusable guard requires a unique feature match, so this geometry
predicts no deduction before the original turn-169 proposal. The
guard-only replay reads its separate weighted yield, the alternatives'
current land yields and the actual foundation.

The strict guard replay reproduced the original Hub decision. All six
weighted previews were zero on turns 168 and 169. Contract 4014 again
submitted at 2,932 on turn 169 and won on 175. The turn-176 readback
showed the Hub foundation on the last working Flax at 1929. Both matched
arms recorded 30 Xochicalco Sacristan turns, from 146 through 175. The
controller verified the turn-180 save
(`7311c329848d15e702d888768d53fec895f372d622709585dfe2a632e0194a0a`)
and restored settings. The next guard keeps the same one-unit deduction
and allows a second owned match only when it is strictly weaker in
ordinary adjacency. The resource-free +3 alternative must stay clear of
that deduction.

An offline Lua 5.1 timing check used the recorded clue arrays from the
six-site Xochicalco and 23-site Stirling Hub surveys. It held the target
and geometry fixed, called the current single-clue solver and capped the
signed solver at two or three total rules, including cancellations.

| Recorded layout | One clue | Up to two clues | Up to three clues |
| --- | ---: | ---: | ---: |
| Xochicalco, six sites | 0.009 ms | 0.23 ms | 0.42 ms |
| Stirling, 23 sites | 0.014 ms | 1.79 ms | 4.30 ms |

The figures are medians from three batches of 100 searches on Shadow.
They cover solving for one target with geometry already available.
The Stirling candidate produced no safe cue in either bounded search.
Use the larger search after a credible linked target passes the ordinary
site comparison. Whole-turn performance also depends on how often the
search runs, map reads, stock modifier evaluation and the resulting game.

A longer repeat timed the 17-site Industrial Zone layout from
Teotihuacan as a third geometry sample. The single-clue solver took
0.009 ms. The two-clue solver took 0.84 ms and returned no match.
The three-clue solver took 1.92 ms and found a feasible three-rule
encoding in the offline search. This measures the search on a recorded
footprint. The in-game Industrial Zone test used the separate supplier
deduction trial above.

The Meroë replay found the first gate that blocked a cross-city cue.
On turns 99 and 101 the ordinary review chose the Commercial Hub's
single clue for plot 2303. The separate cross-city search was skipped,
including for plots of that same district type. Plot 2600 beside the
other city's Bakers was legal, empty and resource-free before the
decision. Both sites offered +3 ordinary Gold and one standing private
point on the submission turn, 100. The AI chose 2600 anyway and the
Hub was complete by the turn-107 readback. This is a control for the
admission path. A broader cue will need a missed layout to show a
placement improvement.

For Dumbarton's missed Holy Site, the archived 16-site layout returned
no cue with the ordinary solver capped at two, three or four rules.
The earlier exact signed six-rule fixture did work in-game. A short
multi-clue search can cover some otherwise ambiguous sites. Keep its
ordinary adjacency and supplier safeguards, and reserve the deeper
search for especially valuable layouts that pass those checks.

The next opt-in cue uses at most three rules and attempts one competitive
site per city review. If the single clue already favors a candidate, the
signed search can replace it only with a more ready site for the same
district. It keeps existing district demand and evaluates every legal
owned and frontier alternative before publishing. The exact weighted
search enumerates only individual terms and pairs in this mode. A signed
three-term solution cannot need three terms on either side of the sum.
Run the Meroë fixture first to compare admission, native previews and the
same planned district's actual footprint before testing a missed case.
A direct dry run over the 16-site turn-99 Meroë survey found a safe
two-rule encoding for plot 2600 with the ordinary signed solver. On the
16-site Dumbarton survey the weighted solver found no three-rule
encoding and reproduced the earlier six-rule exact pattern when allowed
to search deeper. The three-rule weighted test built 211 subset entries
there, compared with 1,351 in the six-rule test.

In the live Meroë replay, the three-rule limit found a two-rule cue on
turn 99. A neighboring Mine added one private point and neighboring
Forest removed one per match. The city withdrew its old single hint and
the Hub site at 2600 showed two private units instead of one before the
bid. The 16 legal sites kept their ordinary adjacency. The withdrawn
hint and new subtraction lowered five other private readings. None
received a positive spill. Contract 1820 again submitted on turn 100,
at 1,398 instead of 1,367, and was selected on turn 101. The same Hub
was founded at 2600 and completed its production on turn 106. This
verifies delivery into the native comparison for a cross-city link.
The control chose the same footprint and the live run stopped before
the Market and Innkeeper window. Its turn-110 save was verified
(`a4bc3a150011103f50408518684f466fea08d78a422cac538b9abeb92f6511c2`)
and the controller restored settings.

#### Three-clue Lite on fresh seed 51226097

Stock, candidate Lite and Full ran on Small Continents at Online speed
through turn 250 with the same roster, map and starting plots. The Lite
arm used the Meroë policy with the city fixture removed. It kept the
three-clue cap, neighboring Quarter discovery and weighted fallback.
The separate weaker-match supplier trial was outside this comparison.
The controller verified all three endpoint saves and restored settings.

| Metric | Stock | Three-clue Lite | Full |
|---|---:|---:|---:|
| Non-Storekeeper Service turns | 0 | 198 | 167 |
| Innkeeper turns | 0 | 106 | 148 |
| Sacristan turns | 0 | 92 | 0 |
| Dockmaster turns | 0 | 0 | 0 |
| Groundskeeper turns | 0 | 0 | 19 |
| Storekeeper turns | 0 | 648 | 925 |
| Total Service turns | 0 | 846 | 1,092 |
| Distinct Service links | 0 | 11 | 12 |
| Active links at turn 250 | 0 | 7 | 12 |
| Mean popup-free seconds | 6.10 | 7.17 | 7.67 |
| Maximum popup-free seconds | 16.07 | 18.54 | 19.78 |
| Mean popup-free seconds, turns 201–250 | 10.24 | 12.19 | 13.31 |
| Surviving original AI players | 5 | 5 | 4 |

Across 249 matched Service observations and 193 timed turns, Lite produced
119% of Full's non-Storekeeper gains and 77% of its total gains, at 68%
of its added time over Stock. The 30% timing target was 6.57 seconds.
The timed measure includes differences in the workload of the resulting
games. Full finished with 44 AI cities, Lite with 50 and Stock with 53.

Lite published 22 signed patterns for ten distinct city, district and
plot combinations. It completed the signaled Harbor at Peairt and the
signaled Commercial Hub at Córdoba. Córdoba's corresponding Innkeeper
was active at the endpoint. Peairt completed the Textile Workshop and
Lighthouse, but a Neighborhood took the Tailors' sole Sheep at turn
202 and the run recorded zero Dockmaster turns. This is a whole-policy
comparison against Stock and Full. A matched Lite replay with the clue
switch isolated can establish whether it moved either foundation.

#### RHAI5 comparison on seed 51226097

The pinned Workshop v5.32 beta shares a mod ID with v4.21 and v4.4.
Civ's menu verified the v5.32 subscription as enabled, but the
gameplay loader resolved that ID to v4.21. That setup failed validation
on three Water Mill modifier attachments. A local test copy with only
its manifest ID changed booted successfully. The controller verified
the v5.32 database tags and kept Lite on Firaxis GameCore.

The RHAI5 opening used the same seed, speed, roster and terrain. All
six starting plots and 34 resource tiles differed from the opening
without RHAI5. Stock, Lite and Full matched within the RHAI5 opening.

Lite + RHAI5 recorded 124 Service turns across two Storekeeper links
and zero non-Storekeeper turns through the final UI sample at turn 249.
Its popup-free mean was 12.01 seconds and its maximum was 47.99 over
195 clean intervals. The game reached turn 250 with 26 Bakers and 11
Tailors. The native turn-250 autosave and the physical census were
verified. The controller resumed from turn 160 after dismissing the
exit-only colonial-war conversation. Scotland eliminated the observer
at turn 162. The surviving-seat handoff let the AI play autonomously
through turn 250.

After restoring mod preferences, Civ acknowledged the exit but stayed
in a Windows termination-pending state with one thread. When Windows
released that process, the controller restored the staged Lite inputs
and started Full. The standalone benchmark report, raw continuation
logs and exact saved endpoint are preserved.

Full + RHAI5 lost the original observer after the turn-101 reading.
The controller verified the turn-100 autosave and resumed with the
surviving-seat handoff. Stock + RHAI5 also lost its observer and
automatically resumed from the turn-190 autosave. Both arms finished
with zero Service turns. Across the 189 matched clean intervals,
Stock averaged 9.71 seconds, Lite 11.92 and Full 11.29.
See the [six-run comparison](benchmark-51226097.md) for all results.

The benchmark runner now handles an observer defeat once per arm
automatically. It requires a closed session and restored preferences,
then verifies the latest preceding five-turn autosave with both timing
and Service readings. It preserves the first attempt, resumes the same
policy and keeps the original AI cohort. A replay of the archived
turn-101 failure through the runner's offline harness selected the
same turn-100 save and advanced to the queued stock control after the
mock continuation completed.

#### Cross-seed qualification and the Stirling Hub

Use the same Small Continents Online format, with a fresh pinned opening
shared by stock, qualified Lite, the candidate and Full.
The benchmark runner accepts both completed policy protocols for this
four-way confirmation and verifies the staged SQL and Lua hashes in
each Lite arm. The campaign report pools the four-way matched windows
within each seed. It sums observed Service turns and weights timing by
the number of comparable turns, preserving both absolute gains and
shares of Full's gain. It also joins active non-Storekeeper effects to
their producer cities and checks that corresponding arms used identical
policy hashes across seeds before pooling them.

Astra found the independent Innkeeper case on 31226089. On turns 110–125,
Stirling had a resource-free Hub target at 718 beside Bakers 719. It
submitted contract 2573 at turn 123, finished the Hub at turn 128 and
built a Market at turn 131. The endpoint save confirms the Hub at plot
572, away from the Bakers. Both 572 and 718 are river sites on the opening
map. The saved plot reader verified all 88 distinct censused district
footprints before identifying Stirling's Hub. The Quarter's working Wheat
793 and Salt 645 were still present in the turn-125 and turn-150 censuses.
By turn 250 a Wonder stood on 793. Around turns 122–125, the replay
compares ordinary and private adjacency alongside current plot yields,
features, improvements, and worker counts. It tracks the actual foundation
and follows the Market and Innkeeper separately.

Stirling reproduced contract 2573 at 1,278 and founded on plot 572 on
the turn-126 readback. The signed switch stayed off. On turn 123, both
572 and 718 offered +2 Gold, with zero and one private adjacency point
respectively. Plot 718 was a worked Farm yielding 3 Food and 1 Production.
Plot 572 yielded 2 Food and 1 Production with no improvement. The opening
map places Oil on 572, separate from the Bakers' mapped materials. The
same survey saw owned plot 721 at +3 Gold and one private point. The
current screen withholds a reward to 718 in the presence of that stronger
ordinary alternative. The independent replay therefore tests the screen's
coverage and the real land trade-off. Dumbarton's next probe tests
strength separately on an ordinary-adjacency tie.

The opt-in linked-site fallback widens the target set only when a
single-site cue is unavailable. Each rewarded plot must independently
be owned, legal, deposit-free and at least equally qualified for that
customer. It uses the existing per-site allowance after standing
adjacency and protects stronger ordinary sites. Frontier plots are
checked in both ownership states. The offline fixture has two linked
plots with the same clue. It accepts their shared cue and rejects it if
the same clue also reaches an unrelated or frontier plot.

Stirling finished its Market on turn 131 in both arms. The replay reached
turn 175, saved and verified settings restoration. Both arms recorded
96 Innkeeper turns across three operating links at the endpoint, 524
Storekeeper turns, five completed Quarter-first Hub links and one
customer-first Holy Site link. Both lost six last Base deposits and zero
last Specialty deposits. Across 139 popup-free turns, control and replay
averaged 4.83 and 4.72 seconds, with maxima of 15.89 and 15.75 seconds.
They averaged 9.54 and 9.38 seconds over the shared turns 151–175. These
timings cover the short, one-city replay and its unchanged decisions.

The endpoint save audit also verified completed cross-city links with
working customer buildings. These include two Bakers–Market links and
the Tailors–Temple link at 1855–1781 on seed 41226091. Astra checked the
order against the foundation log. On 31226089, Bakers 2675 was complete
on turn 54 while the other city's future Hub plot 2600 was still owned,
empty and resource-free. Meroë submitted its Hub at turn 100, completed
it on 106 and finished the Market on 121. The Quarter's Innkeeper ran for
98 turns from turn 122 through 219. This is a useful discovery control.
The original signed planner starts from the buyer city's own Quarters.
The opt-in neighboring-Quarter trial reuses that city's candidate survey
and looks at the same owner's six neighboring plots for completed,
functioning Quarters. It runs each found Quarter through the same Service
catalogue and material gates. It retains neither cross-city plans nor a
secondary map cache. Stirling's comparison keeps the existing one-city
scope. The separate Meroë fixture checks discovery before its Hub bid.

For the reverse build order, a separate Lite trial lets an operating
Service customer improve the Quarter planner's local site rank. It reads
the actual benefit recipients from the gameplay catalogue, so a Market
trade alone does not count as a Tailors Service. A working Base receives
24 local rank points and an actionable supplier job receives 12. Stage 4
also needs Specialty supply. The Dockmaster's naval era window comes
from the latest unit era in its authored production effects. Ordinary
trade scoring still applies. These points only select a layout for the
existing native cue solver, and the strongest eligible recipient counts
once. Each city's review caches buyer state for that review.

Meroë is a positive control for the reverse rank. Its working Temple
preceded Tailors contract 3676 on turn 156, and the Tailors founded on
2450 beside Holy Site 2377 with working Base on turn 163. That placement
already occurs in control. Madrid initially looked like
a missed opportunity, but its Holy Site at 2864 has no adjacent
Quarter footprint beside a Tailors Base. Its only such neighbor at
2863 is a Mountain. This map would not test a different legal choice.

Astra located a better reverse-order footprint on seed 31226089.
Ixtapaluca had a slot and submitted Tailors contract 2774 on turn 129,
then founded on 1275. Plot 1350 is within three tiles and beside both
Antananarivo's Temple at 1424 and Sheep 1276. The same player held both
plots by foundation. The site had a Batey, which makes the land cost
important, and Sheep 1276 remained unimproved in the late control
censuses. The focused replay records purchase-city assignment, legal
Quarter options, exact Temple operation, the Sheep and any new ranking
credit before comparing the actual foundation. This distinguishes a
feasible chain from one linked by geometry alone.

The comparison now also checks the Quarter's original neighboring plots
for each completed customer link found at a census. This records which
district stood first without needing to infer an earlier contract from
today's ownership. It deduplicates physical pairs across captures and
leaves unavailable or conflicting order evidence unresolved. For the
two controls combined, Lite observed 18 Commercial Hub links, 17 with
the Quarter first, and three Holy Site links, two with the customer
first and one unresolved. These are mapped physical links. The active
Service totals use the separate native effect observer.

A turn-250 candidate can use any pinned opening with `--lite-reference`
and the same ordinary policy hashes, without installing the city-specific
observer. A four-way comparison takes one common Service and popup-free
turn window across stock, qualified Lite, candidate Lite and Full. This
keeps both Lite gain and added-time shares comparable within a seed.
Supplier losses distinguish Base from Specialty and record separately
when the last working improvement stopped and when the deposit was lost.

In both qualified Lite controls at turn 250, the main bottlenecks for
the three ordinary non-Storekeeper chains were suppliers and placement.
Count the first unmet condition per Quarter for the named Service.

| Actual Service customer | Completed Quarters | Without working Base | Working Base, customer district absent or down | Working Base and district, required building missing | Both buildings working |
|---|---:|---:|---:|---:|---:|
| Bakers’ Market (Innkeeper) | 48 | 30 | 12 | 1 | 5 |
| Tailors’ Temple (Sacristan) | 27 | 22 | 5 | 0 | 0 |
| Tailors’ Lighthouse (Dockmaster) | 27 | 22 | 5 | 0 | 0 |

The two Tailors rows count the same Quarters against different customers.
At turn 150 eight Tailors across the same saves still had working Base.
One of those bordered an operating Temple with both buildings working,
and none bordered an operating Harbor. The counts measure material and
building readiness. The native effect observer supplies the actual
Service turns, including timing and era gates. This makes protecting
working supply as important as finding an adjacent customer.

#### Bounded placement candidate for the next comparisons

Use the qualified policy plus `--operating-service-customer` and
`--bounded-service-placement`. In the customer-first direction the
Quarter rank credits an operating recipient when the input already works.
It also gives a small layout preference for an owned, empty, legal
future land footprint for a mapped customer. Specialty supply gates the
Stage 4 cases. In the Quarter-first direction the ordinary single-cue
review checks its own Quarters first, then looks for a supplied, completed
Quarter across a same-owner city boundary. It reads stock adjacency only
for hosts with a legal linked target and keeps genuinely stronger owned
placements in the ordinary competition. Recommended customer plots are
free of deposits and other planned Quarter footprints. Both additions
use the existing review cadence and the gameplay Service definitions.

The focused checks cover both directions, including rejected resources,
unowned land, an illegal land footprint, an existing customer district,
the stronger ordinary alternative, and the required material class. Both
qualified opening policies compile with either this placement change alone
or the separately staged `--operating-supply-guard`. The live comparisons
will measure customer-first and Quarter-first construction, material
retention, realised Service turns and popup-free timing.

## Timing scope

The 600 responsive callback samples on the earlier three seeds took only two reported values from gameplay Lua’s `os.clock()`. Seeds 037, 041 and 053 recorded 14, 17 and 18 one-second changes respectively. All other samples read zero. Use those readings in aggregate. The stock UI clock (`Automation.GetTime()` on `Events.TurnBegin`) resolved fractional seconds and supplies the matched turn-time metric. It includes game simulation, the effects of changed AI choices and observers running inside the turn. Lite’s extra native-preview observer sampled the first five AI seats in the Large run. The separate Service observer follows all nine original AI seats.
