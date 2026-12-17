# Standalone Lite placement, 15 December 2026

The active goal follows the three workstreams at the top of
[the roadmap](../project/docs/civ6-ai/roadmap.md). Henno added periodic
Neon reviews via Second Opinion, at most hourly during active work. Count
manual reviews too. The thread heartbeat covers this schedule. Stop the
heartbeat when this goal ends or is paused.

The first performance review started around 19:15 UTC. Check queue-head
and cross-city seller changes before skipping spatial work. The native
slot transition is important for supplier guards as well as district
offers. Keep the independent 12-turn fallback. The game clock in the
previous two runs returned whole seconds for the Lua marker.

The 15 December placement study under Desktop/Codex uses the current
installed manifest. Compared with the 13 December build, only the joint
R2/SR text action and its file had changed. Neither resource mod is active.
Keep the old study and its PAUSE marker intact.

The active study is `C:/Users/Shadow/Desktop/Codex/csc-lite-placement-20261215`.
Read `timing.log`, `price1.log`, `first-maps.log` and their `-errors.log`
companions. The timing pair verified T90 success versus T92 miss. The
five-city controller uses the frozen price1 release (source eb9f31af,
including the spatial review changes). Its Texcoco T75–101 replay chose
2618 T81, finished T84 and recorded seven Innkeeper turns from T95.

The first-maps driver waits for the short replays to close and restore
preferences. It starts 131226127 and 121226117 on price1 if Texcoco,
Faras and a third city hit their targets. Check results before deciding
which candidate to run on the other two maps. The matrix subfolder holds
the new study and references the seven compatible control games by path.
The benchmark driver is lite_investment_benchmark.py. For replays use
the parent PAUSE file and for full games the matrix PAUSE file. Keep the
Dec 13 folders paused. Use the thread game heartbeat at 15-minute intervals.
Review schedule 047446d3-bfbd-4b85-b021-cca044187d99 and game schedule
0a773f28-c112-40c3-8fb5-47bd516d52e7 are specific to this goal.

The second Neon review started 20:16 UTC (next review no earlier than
21:17). It caught the newly-legal footprint risk. The terrain1 variant
now takes the entire four-ring terrain union or falls back to all terrain
terms under fog. Neon suggested paused-writer replays with existing
bindings if the paired T1 test shows little time saved. Keep those
diagnostic-only, and remember that disabling publication alone leaves
existing native flags in force. Recheck the latest review time before
starting any additional Copilot call.

Faras intentionally withdrew its offer against superior Faith. The
matched-start driver follows first-maps and accepts that outcome once it
has checked the natural preview and withdrawal. Let it verify both
settings restoration and the planned Texcoco and Sarpsborg foundations
before the first two full price1 games.

All five replays restored settings. Results are in standalone-lite-customers.md.
At 20:31 UTC matched-start (22028) had started the first T250 game.
terrain-matched (12420) waits for it to exit and both comparisons to
verify, then adds the separate terrain1 profile and runs 131226127 from
the same native opening. The pin under matrix/release-terrain1 is from
82ff1ada and only the main Lite Lua differs from price1.

Third Neon review started 21:17 UTC. Next review no earlier than
22:18 UTC. Neon recommended checking lapsed district interest first,
then pricing ties, while keeping one pattern per city. The T220
observer-interruption archive on 131226127 shows nine upgraded cases
that founded in the 30-turn follow-up cohort. Eight hit the proposed
plot. The T179 Sedeinga Hub had two equally useful sites (1247, 1174)
and a player-level positive strategy query on its winning request turn
T181. It founded elsewhere on T184. Barcelona was a later eligibility
change, not one of those accepted ties.

peer-replay (23024) waits for terrain-matched, then tests Sedeinga T175–190
twice, using the interrupted game archive's verified original checkpoint.
Release peer1 changes only the diagnostic city. Keep primary and secondary
sites linked to the same seller, boost a two- or three-unit primary only,
keep the single-unit peer bounded and leave player demand untouched. The
baseline must reproduce the T179 shared signal before the second arm runs.
The first profile's controller automatically handled the observer loss
at T222 by restoring T220. Recompute final results with the latest reader
since controller drivers imported older readers before launch.

Fourth Neon review at 22:18 UTC. Next no earlier than 23:19 UTC.
Neon flagged stronger natural sites blocking Hub offers and suggested
accepting up to two points less ordinary adjacency. Preserve native
advantages. First test earlier terrain comparisons. On 121226117 only
5 of 13 Bakers founded with Base ever received a shortlist comparison
in the city beforehand. The other cases include sole viable locations
and districts still locked. Measure the actual gap in the new diagnostic
CSC_LITE_NATURAL_RIVAL when a focused site is rejected.

Both price1 games are complete and documented. At 22:17 UTC terrain1
was starting. controls-1 (20848) waits on peer-replay, then runs the
121226117 Full and 131226137 stock controls. Do not start a parallel game.

Fifth Neon review at 23:19 UTC. Next no earlier than 00:20 UTC on
16 December. Terrain1 preserved the entire T250 game with 940 fewer
bindings. The practical savings were 0.365 s mean and 0.928 in T201–250.
The installed district-yield flat effects use existing district subjects,
so keep that idea exploratory. Do not omit frontier rivals. AI-N198 in
the reusable skill records the T250 comparison.

At 23:18 UTC the first Sedeinga replay had started. controls-1, then
terrain-probes (14088) run automatically. The latter uses dbe8a98e
future1, on 121226117 T25–66 versus terrain1, and Roxburgh T175–198
to check the natural rival. long-pattern-replays (7324) waits on it
to test Meroë T100–135 and Malinalco T150–179. All scripts and same-name
logs are under the Dec 15 placement study. Verify the last results and
decide which candidate to run before spending the remaining full games.

00:20 UTC, 16 December, sixth Neon review. Next no earlier than 01:21.
The Full control on 121226117 verified all 249 packets, 1,491 Service
turns, 148 outside Storekeeper. Use the pooled five-profile report in
standalone-lite-investment-matrix.md. City exposure uses simultaneous
observations on T25, T50 through T250, not two summed endpoint counts.

The Sedeinga control reproduced both sites on T178 rather than T179
and still selected T181 contract 4160. peer-after-pricing (22920)
checks that the correct pair preceded that nomination and follows
long-pattern-replays. controls-2 (1616) waits for it, then runs the
131226137 previous Lite, restore5 and Full controls. 141226147 remains
held for the integrated qualification. At 00:19 UTC controls-1 was
running stock on 131226137. If the driver stops, check current game
ownership, receipt and error logs before requeuing. Benchmark games
keep their T1 control identities in matrix/study.json.

01:21 UTC, 16 December, seventh Neon review. Next no earlier than
02:22 UTC. Three short terrain-probes completed and restored the
settings. AI-N199 verifies the locked Hub preview. Meroë and
Malinalco are next, then Sedeinga, then three controls on 131226137.
Exchange-replay (18940) follows controls-2 with one matched T175–198
Roxburgh overlay. This is diagnostic only. The physical supply analysis
is in standalone-lite-investment-matrix.md under Storekeeper. Keep the
natural-site veto on speculative investments. The fourth map stays
unseen until the candidate is frozen.

02:22 UTC, 16 December, eighth Gemini 4 Neon review. Next no earlier
than 03:23 UTC. Adopt the Sedeinga result on exactly one equivalent
alternative by the same working seller. Protect defensive locations
by requiring at least one ordinary point. Among 40 shared records,
39 city-turns after removing the duplicate T220 from the handoff,
eight distinct site pairs included three Encampments. The integrated
check monitors a Holy Site and an Encampment as well as Sedeinga.
Both longer-pattern overlays yielded unchanged production contracts,
so keep their definitions diagnostic. See AI-N200 and the paired tests.

The frozen integrated release is matrix/release-pair1 (76f99de0,
traced Lua hash 9378a4913a1f5939ba208c294b4132426b1ac30b1eafb9f1e04bafc1785a38e8).
356 tests passed. The T175–190 replay moved Sedeinga's Hub to plot
1247 T184, complete T189, under the isolated treatment. On the first
two recorded maps in four games, all 138,600 test scores matched
under simulated coastal fog. Do not mix in release-coast1. It is an
unused intermediate pin without the customer change.

Controller order at 02:27 UTC: controls-2 (1616) on map 131226137,
exchange-replay (18940), paired-qualification (8024). Check their log
and -errors.log files every 15 minutes. The last waits for Roxburgh,
tests the integrated candidate twice from T175 (sedeinga-pair1 and
encampment-pair1), registers pair1 in study.json, then runs the three
known maps on pair1 followed by stock/current/restore5/pair1/full
on 141226147. Treat a short-replay gate as a cue to inspect the logs.
Compare all four with lite_investment_results.py using --arms stock
current restore5 pair1 full. Record pooled and individual outcomes.
Settings and the installed build must restore after every game.

02:51 UTC update supersedes the earlier queue. The original waiter 8024
was verified idle and retired. Controls-2 (1616) and exchange-replay
(18940) remain in order. New coastal-qualification (12756) waits for
18940. Keep the game controller check cadence at 15 minutes. Follow
coastal-qualification.log and -errors.log in the same folder. It compares
edinburgh-pair1 to edinburgh-sea1 from T100 then runs sedeinga-sea1 and
encampment-sea1 from T175. It registers sea1 for the first three seeds,
then stock/current/restore5/sea1/full on 141226147. Keep pair1 as a
matched control for the new lake filter only. The new frozen Lua hash
is cb4b753136adabe7d4023e0695dcf7a6612bf27d13612abaa4d8693a2a61e71f
from 34588f49. 358 tests passed. AI-N201 documents the lake penalty.

At 02:50:54 UTC the previous Lite control on 131226137 was T210.
REA inspected the live version of the game file around 02:41–02:48 UTC
while that control ran. Check sensitivity to that timing window if needed.
The 65e40fc7 report now counts Service turns with the intended seller.
The earlier two maps yielded 16/17 conversions. Oslo lost Sheep to
Tromsø's St. Basil's Cathedral just before Opera and Ballet.

03:23 UTC ninth review with Gemini 4 Neon. Next no earlier than 04:24 UTC.
After the four-map queue, holy-site-comparison (13568) waits on 12756
then compares tenochtitlan-price1 and tenochtitlan-ceiling from T175
to T190 on 131226127. Only this two-unit isolated offer uses the existing
weight-18 channel for both signs. The integrated four-map build is unchanged.
Use Sedeinga's T175 control to check reproducibility. Oslo changed to
one unit on the replay so avoid that case for this two-unit test.
The previous Lite control on 131226137 finished with 2,342 Service turns
including 1,288 outside Storekeeper. In the 191 pairwise timing samples
the mean over stock was 1.85 seconds. Removing 13 intervals overlapping
the REA file analysis on the same host leaves 1.61 seconds on the other
178 samples. Retain all common turns as primary in the final comparison.

04:24 UTC tenth Neon review. Next no earlier than 05:25 UTC. Use
early_customers from lite_investment_results.py on all four games
and report both turns and opportunities. Previous Lite had 681/10
on 131226137 against 445/13 in restore5. The third map's two Lite
controls share an early failure in Meroë (941 vs 866). Corrected
timing and count in the investment report: survey before reservation,
7/17 barren restore5 foundations from T228 onward. The Full control
was at T115 at 04:22:15 UTC. Recompute final reports using the current
reader. Drivers imported older versions when the processes started.

05:25 UTC eleventh Neon review. Next no earlier than 06:26 UTC. In
Roxburgh the exchange diagnostic changed contract 4122 to a Commercial
Hub at 688. Wait for the Market before considering a release change.
Queued roxburgh-outcome (18856) behind holy-site-comparison (13568)
to follow the exact pair through T225. At 05:35:59 coastal-qualification
(12756) had verified both Edinburgh replays and Sedeinga, and was running
encampment-sea1. The corrected Scottish cities made zero lake offers
and Sedeinga's Hub again went to 1247. No issues with the saved pins.
See standalone-lite-customers.md and the pooled three-map control table.
05:51 UTC. The Encampment retained its original price. All four checks
passed. The first sea1 game on 131226127 reached T77.

06:37 UTC twelfth Neon review, next no earlier than 07:38 UTC.
At 06:45:45 UTC the second sea1 map 121226117 was at T100.
The first is complete. Compare just stock/current/restore5/sea1/full
for the headline results, as including the extra pricing and terrain
trials changes the matched timing coverage. See the investment matrix
report. Neon suggested lazy attachment. The publisher already attaches
on first use, then keeps the modifier. Check permanent cost separately
from the contribution to today's site score.

07:38:52 UTC thirteenth Neon review, next no earlier than 08:39 UTC.
Second sea1 map 121226117 completed. The investment matrix now splits
output by originating settlement and industry. Neon suggested checking
the seven-start Bakers deficit at shared cities. Only one of five missing
early starts there ever served. The player on centre 951 lost the new
site's Base. Check the T201 Atzcapotzalco Theater request, whose guard
first appeared on T205. Keep the frozen candidate and replays unchanged.
Recalculate the comparisons after all four maps with the new reader.

07:45 UTC. Queued theater-flax-survey.py (21564) after both extended
Roxburgh runs. Unchanged sea1 from the 121226117 T200 save b517cd36a4c4
through T208, player 3, city 458758, district THEATER, supplier 2365.
Use the customer window, alternative plots and supplier state to see
what actually competed with Flax when contract 4288 first appeared.
At T199 the full run guarded against Campus and searched for a Holy Site
guard. At T203 the other city's new Bakers caused a supplier custody
refresh. At T205 ten types, including Theater, got a desert hills clue.
This could be a change of rival options rather than a missed review.

For performance, grouping the two finished games' logs by first event
shows 746 full surveys attributed to mapped_building. In 257 the prior
spatial review was at most three turns earlier and the recorded Quarter
suggestions, exchange and customer prices repeated. Hidden changes to
eligibility, guard state and trigger coalescing still need checking before
estimating the safe saving. Test on a separate pin only. Profile code is
unchanged. All 364 offline tests passed, including repeated-offer
accounting with the single-supplier and withdrawn-offer traces.

08:34 UTC. 131226137 sea1 complete. 141226147 stock T25. 15/20
qualified. Three Hubs destroyed the only Base beside Bakers T88–93.
One T75–97 passive replay for all three queued behind 21564, launcher
three-hub-survey.py PID 18780. No live pin changes. All 366 tests pass.
Use current summaries with the same five arms, then inspect the three
city-specific opportunities before choosing any new guard. Qasr Ibrim
did take its reranked site but lost the host to Holy Site contract 860.

08:39:47 UTC Neon review 14. Compare shared geometry for threats to
the same deposit and cheap guarded alternatives with limited collateral.
Recheck legal sites and ordinary adjacency separately for each district.
09:41:05 UTC review 15. Next no earlier than 10:42:09 UTC. Neon recommended
a third matched diagnostic arm omitting the turn pass at T225, which
leaves lifetime modifiers and ordinary gameplay active. Queued trace,
quiet and skip T225–240 after three-hub-survey. Launcher PID 19940,
late-clock-comparison.py. Check planner-clock.json, UI clock resolution
and AI orders before quoting timing. The three release pins are diagnostics
only. 369 offline tests pass. Fourth map stock finished with zero Services.

10:49 UTC Neon review 16. Next no earlier than 11:50:25 UTC. Assess
median, worst case and seed wins alongside totals. The 141226147 previous
Lite game earned 1,708/446. On first three maps sea1's 19 post-T175
starts without recent offers had no viable Base. 7/30 with offers worked.
Test a narrower existing terrain deduction in the isolated Madrid T150
replay, PID 828 after late-clock-comparison 19940. Control must repeat
Bakers 2935. Confirm the price, the rival and the selected district.
Use lite_compact_floor.py for offline bounds and regeneration. 372 tests
passed. This is diagnostic only. All qualification pins remain unchanged.

11:50:38 UTC Neon review 17. Next no earlier than 12:51:40 UTC. Test
ownership transition before considering a compact floor. Simulated
foreign-to-owned, reload and withdrawal passed in test_lite_compact_floor.
Keep the separate native readback and fresh lifetime binding questions.
At 12:05 UTC fourth map sea1 completed 1820/537, Full T75. All native
profiles finished. Tailors failed even with precise Holy Sites in three
cities. Check earlier complementary Shrine forecast on T125 before
Edinburgh's T130 IZ request. Two T125–140 replays, launcher 15104,
edinburgh-early-sale.py after Madrid. 374 offline tests passed.

12:53 UTC. All 20 games finished. See four-map section of the investment
matrix. Controller running Tenochtitlan first of 13 short replays.
Neon review 18 finished around 12:54 UTC. Next no earlier than 13:55 UTC.
Recommended removing locked previews, testing last-Base protection against
actual placements and separating trace from review cost. Verify whether
native controls can redirect each loss type. Test preview and protection
changes separately to preserve attribution.

13:42 UTC. Tenochtitlan and Roxburgh pairs restored. Tripling the Holy
Site price had no effect on submissions. AI-N202 pushed in civ6-ai.
Roxburgh gained 22 matched Innkeeper turns, 23 including the final turn.
Integrated population-sale check uses the compiled buyer lookup. All 378
tests passed. The sale1 T175–210 check is queued behind Edinburgh via
roxburgh-integrated.py (23436). The two-host supplier overlay is ready
for review against the T75 Hub survey before scheduling. Only the main
Lua differed from frozen sea1 in the sale1 pin.

13:57 UTC. Neon review 19, next no earlier than 14:57 UTC. Prefer a
penalty on the sole Base with a close substitute. The suggested single
district-agnostic private adjacency has no equivalent in our active SQL.
Three Hubs and Theater reproduced in their short controls. Scheduled
kerma-guard.py 15484 after 23436, then atz-guard.py 21252 with its
own T175 control and treatment only if the Flax loss repeats.

14:10 UTC. The timing pin's first game finished T240 and restored. The
report stopped all waiting processes on duplicate turn marks. The stock
observer already owns the clock, so the diagnostic now installs only its
UI bridge. All 15 pairs of turn and time stamps matched exactly. Recovered
the report from a temporary copy with one of each pair. The original trace
is intact. Mean 0.228s, max 0.633s inside the pass. Observer 0.125s.
All earlier controller handles exited. One sequential driver under
Desktop/Codex/csc-lite-placement-20261215, continue-after-clock.py (PID
2112), started quiet at 14:10 UTC, then skip, Madrid pair, Edinburgh pair,
integrated Roxburgh, Kerma, and the two earlier Theater checks. Next
game check 14:25 UTC. Next Neon review no earlier than 14:57 UTC.

14:59 UTC. Timers and Madrid pair complete, see investment matrix.
Review 20 by Neon finished about 14:58 UTC, next no earlier than 15:59.
379 tests after the clock fix, 380 after the rejected layout gate.
The short queue was at Edinburgh control on 14:55 check, PID 2112.
compact-qualification.py PID 11792 waits for its terminal receipts then
runs 131226137 T1–250 with compact1, a test-only overlay on sea1.
This keeps the new sale rule separate until we have the timing contrast.
Next game check 15:11 UTC.

15:11 UTC. Edinburgh control and early comparison restored. Earlier
Shrine displayed +48 on T127 vs T131 but left 23 city records unchanged.
Do not promote. Integrated Roxburgh T175 live, subsequent Kerma and
earlier Theater pair on 2112, then compact1 on 11792. Next check 15:26.

15:26 UTC. Integrated Roxburgh delivered six Innkeeper readings T205–210.
Kerma five-term shared guard reached Hub on T83 but moved the T90 choice
to an Aqueduct on the same sole Base 643. Keep diagnostic only pending
Atzcapotzalco. Next scheduled check 15:41:30. Helper sup29 checks both
PIDs. No changes to the main release beyond the sale exception.

15:43 UTC. The T175 Theater control diverged and closed with preferences
verified. 2112 exited. At the 15:41 check 11792 had started compact1 on
131226137 (Civ 6136). 9536 kerma-water-check.py waits for that comparison
to finish, then uses the T75 pin to check the Aqueduct alternatives.
17828 theater-load-pair.py waits for 9536 then gives both arms a fresh
T200 review before the Theater request. AI-N203 pushed to civ6-ai.
Next game check 15:57 UTC, next Neon review no earlier than 15:59 UTC.

16:02 UTC. Compact1 at T102 at 15:57. Next game check 16:12:30.
Neon 21 at 15:59, next no earlier than 17:00 UTC. Agreed on testing
visible-only terrain for pure penalties. Keep all signed offers intact
and isolate from repricing. 383 tests passed. visible-qualification.py
PID 21928 waits on 17828 after the water and Theater checks, then tests
visible1 on the same T1 opening as sea1 and compact1. It is an experiment
on the old release. Main standalone Lua includes the repaid-sale rule.

16:45 UTC. Compact1 T250 completed and compared. 2,178 total, 996 outside
Storekeeper, 9.02s vs 8.91s on sea1, 14 unsupplied in both. Leave out of
release. At 16:43, 9536 had launched Kerma water check. Then Theater T200
17828, visible1 21928 and T150 Madrid price check 13584. Next check
16:58 UTC, next Neon no earlier than 17:00 UTC.

16:56 UTC. User-requested queue check at 16:47:53 moved next check
to 17:03. Two diagnostic jobs follow Madrid. PID 10812 replays the
three Hubs with a counted neighboring-district deduction, then 8880
measures unused B-rule retention on the quiet T225 pin. The B gates
must remain off. Check the game and timing receipts. 387 offline
tests passed, including the two new overlays. No changes to the mod.

17:02 UTC. Neon review 22 started 17:00:17, finished 17:01:09.
Next due after 18:01 UTC. Isolate the cost of registered yields before
pooling. Copilot suggested 24–48 extra inert yields. Use 12 to match
the actual recovery catalogue. PID 14312 waits for 8880 then replays
T225 quiet to T240 with those 12. Check city choices, links, timers.
388 tests passed. These are isolated replay experiments.

17:11 UTC. Last check 17:03:12, next 17:18:15. Kerma survey shows
the only available Aqueduct used the last Base. Theater T200 control
reproduced the T205 Theater, treatment in progress at the check.
PID 5444 follows 14312 and replays T125–156 Dumfries on the same
131226137 pin. Inspect 1578 for both industries, and the Hub alternative
1504. Added foundation_mix, recompiled the four games x five arms,
389 tests passed. No change to release or installed package.

17:20 UTC. Checked 17:18:27. Visible1 at T65, theater guard repeated
the loss. Added the six-term retry, PID 3872 after 5444. 390 tests passed.
Next game check at 17:33:30, next Neon after 18:01 UTC.

18:05 UTC. Last check 18:04:07 visible1 T245. Next 18:19:10.
Neon 23 18:01:22–18:02:21, next after 19:02 UTC. First test +18 with
12 lead and at most five flags for multi-Base offers. Keep single-Base
decisions. PID 4768 waits on 3872 and runs only if Dumfries T125 control
actually founds Apothecaries on 1578. 391 offline checks passed.

18:22 UTC. Checked 18:19:22. Visible1 saved 0.009s with identical
gameplay. Madrid -12 worked, Harbor replaced Bakers. Three Hubs running.
Next check 18:34:30, next Neon after 19:02:21 UTC. PID 22524 follows
4768 to run price12 T250 on 131226137 with sale1 and strong prices,
keeping original visibility. 392 tests passed. Actual release unchanged.

18:53 UTC. Last check 18:49:54, next 19:05 UTC. Neon due after 19:02:21.
The three Hubs test saved 2 suppliers, including six Storekeeper turns.
Integrated the pair fallback and fixed generic district ownership and
completion accounting. See AI-N204 in civ6-ai 739f9c9. 394 tests passed.
PID 22388 follows price12 to verify the integrated release-livecount
on the three Hubs. Dormant replay ran before REA, +0.834s for 2703
extra bindings. The separate yield replay may overlap REA (started
18:38:07 and finished by 18:45:55), check clock and repeat as needed.

19:12 UTC. Last check 19:05:17, next 19:20:20. Neon review 24 ended
19:06:41, next after 20:06:41 UTC. Yield trial +2.371s, after first two
intervals +2.462s. All 1,497 common city rows matched. Compare using
lite_clock_comparison.py. PID 12524 waits for integrated count and runs
T225 quiet with 5 job signals. 395 tests passed before next edits.

20:18 UTC. Shadow restarted after T85. The previous benchmark and
waiting workers vanished. Recovered from the verified T85 autosave with
the original preference file. Checked 20:12:40 UTC at T152, next check
20:27:40. In Desktop/Codex/csc-lite-placement-20261215, worker 1576
(shadow85-resume) now handles price12, three-hubs-livecount and
late-clock-pooled. Worker 4008 (partners-verify) follows that with
theater-200-integrated. Worker 20016 (paired-clock) then compares
late-clock-restart, late-clock-both and the two Opera T200–211 arms.
Each waits for settings restoration. Keep the existing pins.

Neon 25 ended 19:57 UTC, next due by 20:57 UTC. Separate activation
per research topic. The actual GS database has Gunpowder on a path
to Chemistry. Six research signals, separate Farms in the next T1
candidate (total 21 yield types). See research overlay in 2e7b5da9,
supplier sharing in de875b23 and civ6-ai 29b8ff1. No release change
to research or recovery yet. New contract audit found 16/48 unsupplied
starts came from a request the turn after settlement. Through T150 of
price12 and sea1 on 131226137, both had 33 starts, four without owned
Base, 546 Service turns and 207 outside Storekeeper. 399 tests passed.

20:47 UTC. Next check 20:58 UTC, Neon 26 completed around 20:45,
review again by 21:45. T250 price12 verified 2079 / 925 with original
preferences restored. Compare with 2152 / 1039 for sea1. See roadmap.
PID 9084 (balanced-first-pair) has frozen the integrated balanced1 pin
and waits for 20016, then runs 131226137 and 121226117. No −12.
Inspect all predecessor receipts if the chain stops. The controller
refuses missing session-closed and preferences-restored receipts.

21:45 UTC. Last check 21:43:51. Next 21:58:51. Neon 27 finished
21:29:55, next by 22:29 UTC. T75 Hubs integrated confirmed 88 vs 82.
The T200 partner survey needs the gameplay district objects. The UI
trial did close and restore settings. Worker 8236 waits for 9084 and
repeats with gameplay context in theater-200-core. Use partners-retry
logs instead of partners-verify. Performance 30/23/20 yields gave
13.497/13.234/13.591 seconds, no reliable saving in that range.
Control Opera T211 closed, paired running. PID 20016, then 9084 and
8236. 399 tests passed. Do not mix pending adjacency edits into commits.

21:59 UTC. Check again 22:14 UTC, Neon due by 22:29 UTC. Matched
Opera complete and restored. Both 480.2 to 8520.2 with identical
tech/civic logs. Worker 9084 running the balanced1 pair at T50 on
131226137, with 21 loaded yields, all nine topics and 12 supply edges.
8236 waits behind it. Earlier workers finished. After both games
review the gains and decide on 131226127 and 141226147. Keep previous
Lite and restore5 via matched_controls. Latest civ6-ai 1e65b89.

22:18 UTC. Next check 22:29:15. Neon review 28 finished 22:15 UTC,
next by 23:15. At T135 balanced1 had 416/111 vs sea1 358/109, 4.91s
vs stock 3.36. After the T250 pair and the partner-health replay,
worker 2012 (clock-absent) runs a T225 matched pair dropping 11,400
unbound rules for absent natural wonders, then worker 300
(empty-yield-run) runs stock-empty-yields T250. Both use 131226137.
Verify predecessor receipts. In a hard shutdown during stock-empty-yields,
the original-connectors.sql backup is pinned in the run folder. Check
the exact staged SHA before restoring it. 401 tests passed.

23:14 UTC 16 December. Neon 29 at 23:01 UTC, next by 00:01. User
requested status at 23:05, seed 121226117 balanced1 T120, worker 9084.
131226137 finished at 2201/1023, 8.39s. See investment matrix and
civ6-ai 3a9ba6a AI-N206 for the early Solar Farm loss. Queue after
the above now adds 20648 shared-input-trial (T175–199) then 8552
first-request-trial (T125–129 Huexotla). Check CSC_TEST_SOLAR_SITE
against Builder reservations, then CSC_TEST_FIRST_BOUNDARY, customer
previews and the first Huexotla district contract. 404 tests passed.

23:55 UTC 16 December. Game checks at 23:50 then 00:05. Gate pair
complete, settings restored. Balanced1 pooled 3366/1777 8.010s,
versus sea1 3327/1633 8.127s. See investment matrix. After 8552,
worker 21804 queues ben150-baseline and, if an alternative exists,
ben150-working. Tenochtitlan 2248, Wonder 69. Neon review 30 at
23:53 UTC advised evaluating matched tests before committing the next
two full games. Next by 00:53 UTC. Record findings from the T200
partner census, performance tests, then shared-input and settlement
trials. 406 tests passed. No policy change since previous checkpoint.

00:44 UTC 17 December. Next game check 00:51. Review 31 Gemini 4
Neon finished 00:39, next by 01:38. Worker 300 stock-empty-yields
was at T153. Dockmaster and absent-feature tests complete, both
documented. Then 20648 → 8552 → 21804 → 19388 ordinary-preview-trial.
This last test includes the existing UI bridge in its frozen release.
Its folder late-clock-ordinary has original-adjacency-ui.lua if a
power loss interrupts staging. Original SHA-256 57ae93d554b3d88037c6ab3d939feb0d20fe498a5eb0d62b7fc3ebea769cc67b.
Require the exact pin hash before any desktop restoration. The new
short replay observer records CSC_TEST_VOCAB_BINDINGS at startup.
Review its pressure by sign and the stock timing curve before choosing
further reductions. Keep research, placement and recovery independent.

02:12 UTC 17 December. Review 32 started 01:37 UTC. Next review by
02:37 UTC. New integrated comparison queued behind the T225 bridge
timing test by worker 15576. It has already frozen release-lean1
under matrix. Reuse this exact pin if interrupted. The launch script
used a research overlay now integrated into main in 49bc3f1e. That
overlay is retired. Source plus the recovery, backup Base and shared
input experiments reproduces the pinned SQL tokens. No new settlement
callback for release. Huexotla's first Tailors bid fell from 921 to
807 under normal timing and stayed 807 with earlier review. The live
three-signal job test needs an audit with lite_recovery_history.py.
Record service, time and shared-supplier outcomes before extending
to the other three seeds. Engine findings AI-N208–209 pushed.

06:02 UTC 17 December. Resumed lean1 on 131226137 at T60 after
Shadow restarted. Reached T105. Chain of desktop workers under
csc-lite-placement-20261215 is lean-resume60, lean-second-map,
stock-plot-diagnostics, madrid-sale100. Each checks prior completion.
The last pair isolates a spare buyer slot from T100 for Madrid.
452 tests passed. Review 33 started 05:47 UTC, next by 06:47.

06:39 UTC. Review 34 started 06:32 UTC. Next review by 07:32 UTC.
After madrid-sale100, the two additional workers shared-farm-ceiling
and madrid-absent use the recorded Farm and producer comparisons.
The ceiling changes only the activation bias of the existing Farm
strategy on a replay. See AI-N210. Run the plot reader on Madrid
only after checking the stock trace. 455 offline tests passed.
For timing sensitivity remove matching intervals in all arms during
06:06–06:14 UTC of lean1 131226137 when offline PE analysis could
have overlapped the game. Keep the original overall comparison.

08:39 UTC 17 December. Both lean1 maps closed and restored. See
standalone-lite-investment-matrix.md for the two-map comparison on
359 intervals, the Builder timing split and the new native plot
scores. AI-N212 pushed. Review 36 started around 08:24 UTC. Next
by 09:24 UTC. Neon recommended earlier supply and seller forecasts.
Checked strategy history. No player preference for Tailors in
Huexotla. Only Bakers adopted on T127. Retain separate research
prices where the AI quotes competing topics.

Desktop study csc-lite-placement-20261215 uses placement-queue2.py
(PID 13464), hub-farm-replays.py (19064), huexotla-seller-first.py
(14016). The first worker recovered an import mismatch in the stopped
older chain. plot-hub75b is the completed T75 control. The worker
logs a completion line before its successor can proceed. Check original
UserOptions AICityBuildPlotLog 0, mod and session restore receipts after
the last game. The replay-only overlays are independent of shipping
Lite. First five plot diagnostics and Madrid T100 control completed,
Madrid treatment in progress at 08:38 UTC. Check every 15 minutes.
466 tests passed. Do not mix the unrelated adjacency UI work into
these commits.

09:32 UTC 17 December. Supersedes earlier queue notes. Main fe7d229e
is frozen in matrix/release-links1 (18 yields, earlier buyers, 468
tests). See STATUS.md, the investment matrix and the roadmap. AI-N213
and AI-N214 pushed. Review 37 by Gemini 4 Neon started 09:14 UTC.
Next due by 10:14 UTC. Keep six research signals after the 16-game
overlap check. Use early_conversion with min_reviews=1 to compare
benefits from same-city and neighboring sellers.

The old workers exited after Valencia T125 stalled on WonderBuiltPopup.
Confirmed settings restored and native exit 0. Only use valencia125-retry
as control once it completes. Controller now admits that exact cosmetic
handler in verified longer play_replay windows. No other popup changes.
Resume-valencia.py (21024) owns the diagnostic queue, ending with
ben125-decision. Links1-resume.py (19876) waits for its verified finish,
registers the pin and runs four T250 seeds starting with 131226137.
Scripts and matching logs under Desktop/Codex/csc-lite-placement-20261215.
Check PIDs, logs and receipts every 15 minutes. Keep the 5-turn Wonder
budget in ordinary benchmark play. No RHAI5, CE or desktop automation.

09:46 UTC. Valencia control verified and restored after T158. The T125
Wonder close succeeded with 33 turns remaining. Tea 1572 returned T150
in the replay control, earlier than T197 in the full game. Compare the
early arm with valencia125-retry. The controller checks passed 56 Python
and 39 actual Lua fixtures. Next 15-minute game check 10:01 UTC.

17 Dec, after Shadow reboot. The T175 Golf Course replay stopped
during load. At 18:37 UTC recover-dumfries17.py verified the frozen
files and restored the original CSC installation before reloading
the same save with preference recovery. One worker now sequences
the remaining short tests, pinned links1 and then Meroë. Check
recover-dumfries17.log and its errors file. After the links1 pin,
b556dbd2 adds preparation of the missing input. The T76 Dam
reservation was verified and documented in AI-N215. Use
lite_pair_followthrough.py and lite_customer_misses.py to compare
the next four arms. The review by Gemini 4 Neon prioritized the
working-input, weight-six opening over introducing Appeal rules.

19:25 UTC. The recovered Dumfries treatment preserved 19 link-turns
on the 14 common readings. Huexotla's Mill forecast changed zero
of 333 Quarter rows. Teotihuacan's first Workshop forecast changed
all 22 Tailors sites but lost the T112 comparison. See the matrix.
After recover-dumfries17 (21180) closes cleanly, isolate-opening17
(16304) and teoti-ceiling17 (18768) run one short case apiece.
The guards check preceding completion text and game ownership.
All three logs live in the 15 December study directory. Check
results only every 15 minutes. Keep isolated prices and competing
improvement deductions outside the four pinned links1 games.
