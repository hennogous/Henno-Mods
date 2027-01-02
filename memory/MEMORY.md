# [Food Subsidies, 2 January](../project/docs/civ6-ai/food-subsidies-20270102.md)

Reyna replaces Renewable Subsidizer with Food Subsidies. Native specialist Food scales by active Service in the district up to +2. Keep the plot total and split Worked Tiles in the city tooltip. Two AI capitals staffed real Holy Sites at both rates. Watch displaced Production and low Food reserves on withdrawal.

# [Governor requirements for new Quarters, 2 January](../project/docs/quarters/QUARTER-CONTRACT-WORKFLOW.md#governor-promotions-in-a-new-quarter)

Use the shared governor patterns and run all three producer phase checks. Add the Stage 2 wholesale channel with the Stage 3 supply modifier. Register both regional reward attachments and the specialty goods label. The [Civilopedia workflow](../project/docs/workflows/localization-markdown-workflow.md#civilopedia-sections-for-producers-and-customers) separates Description, Services and Supply Chains. Check the assembled text after late overrides. See test_building_service_pedia.py.

# [Regional Markets, 2 January](../project/docs/workflows/regional-markets-20270102.md)

Regional Markets supersedes Consumer Credit. Reyna governs the buyer. Liang governs the Quarter. Two-tile sales pay ordinary rates. Each supplied producer adds full bonuses to an existing Stage 3 Service under Reyna. Keep activation and Market Rights adjacent. The host observer can lag during repair, so check the adjacent producer’s independent supply flag. Great Exhibitions appears only in the established, promoted Pingala city.

# [Wholesale Trade and Storekeeper, 2 January](../project/docs/workflows/wholesale-trade-20270102.md)

Magnus replaces Division of Labour with Wholesale Trade. Surplus Logistics now gives domestic origins +1 Food and retains +20% local Growth. The first Wholesale Trade checks predate the reduction. See the follow-up in the linked report. Stage 2 exports require an established Magnus in the supplier city. Storekeeper gives the Granary +1 Food per supplying Base improvement, capped at +3. Keep the adjacent activation gate. Count distant suppliers with Liang once active. Use native counts because the purchase mirror can lag. See [earlier growth experiments](project_storekeeper_food_20270102.md).

# [Governor replacements, 1 January](../project/docs/workflows/governor-replacements-20270101.md)

Use the seven Economic cards and four replacement promotions in design/gameplay/policies.md. This supersedes the earlier additive design. Keep the four vanilla tree positions. Great Exhibitions belongs to Pingala alone. Use the customer city's population for both sides of Stage 3 sales at ordinary rates. Prices stay unchanged. Liang's reach affects purchases only. Dismiss the Wonder movie before reading Governor events in FireTuner.

# [Gameplay QA, 31 December](../project/docs/workflows/gameplay-qa-20261231.md)

Henno prioritises ordinary play before the edge cases. He approved flour
exports to replace the extra Granary Food in 6c296bbe. Each eligible
incoming Trader gives the Mill 1 Production and 1 Gold and receives
1 Food at origin. Keep the ordinary Granary exchange and Engineer point.
Use both ProductionPanel CanProduce tests for unlocks.
Recipient checks in 542d47e7 protect new transfers and recaptures.
Loading a pre-fix save does not repair income already lost. Even a
rebuilt Fashion House retained the old deficit in the turn 11 copy.
Use 3ebc61a6 or later for immediate Service art and Great Exhibitions
updates after a real Pillage operation. A direct damage toggle has
different event timing.

Follow the coverage record for cases still open. Check Service pins after
reload with the lens open and verify the host and supplier separately.
Wait for Wonder popups to close and allow a turn for remote Amenities.
In FireTuner pass the Great Person class index to GetPointsPerTurn.
Colonial Offices reproduced Storekeeper's growth loss without changing
any CSC supply. Flour exports in 3b362f28 supersede the growth bonus
and the temporary Granary change. All twelve Great People have been
recruited. Keep multiplayer open. The local hotseat run disabled the
FireTuner listener and Shadow has no paired client.

# [Material plot QA](../project/docs/workflows/gameplay-qa.md#material-plot-returns)

For tile bonuses use settlement or normal purchase. WorldBuilder ownership
can leave a worked improvement without a yield target. Check the child
modifier's subjects and UI plot deltas. All seven ordinary producer returns
passed after purchase on 31 December 2026.

# [Workspace handoff and cleanup](feedback_workspace_lifecycle.md)

Use Desktop/Codex for active trials, promote accepted editable sources to
Working Files, and integrate mod inputs in the Git repository. Retire old
builds after testing and restoration. Protect active work and tools.

# Shared Civ VI skills

On Shadow, use the Git checkouts under `C:\Users\Shadow\.agents\skills`.
The sibling `civ6-gameplay` skill covers SQL, Lua, and mod structure.
`civ6-art` covers asset creation and integration. `civ6-ai` covers engine
decisions, native traces, and reusable AI-N findings. `civ-supply-chains`
supplies CSC-specific context. Codex discovers all four through junctions
under `C:\Users\Shadow\.codex\skills`. Start CSC AI work from the AI index
and numbered roadmap, with reusable engine findings in `civ6-ai`.

For custom Quarter hero work, resume the [hero checklist](../project/tools/art/heroes/workflow.md)
and the building's record in `memory/hero_reviews` first. Preserve holds and approvals.
For wider Quarter art, see the [19 December decisions](session_ae_owned_art_workflow.md)
and [Apothecaries’ base matrix and checks](../project/docs/art/apothecaries-quarter-art.md).
Henno requires [painted textures only](../project/tools/art/heroes/workflow.md#painted-textures-only)
for custom Quarter heroes, including their props (24 December 2026).
General prop permissions for procedural artwork do not apply to hero work.

For in-game CSC checks on Shadow, use a build of current `main` as the
baseline (Henno, 22 December 2026). Verify the build revision or rebuild
from `main` before testing. For temporary art previews, layer the candidate
assets onto that build so the game also gets the latest load-time fixes.
Do not reuse an older installed or archived package as the baseline.

Use `cru121/civ6-dev-ce` on Shadow at `Desktop/Codex/civ6-dev-ce`. Start CE
changes on feature branches from the latest `origin/dev`. The old `hennogous`
`csc-dev` branch is historical. Use the [Dev CE setup](../project/docs/civ6-ai/topics/native/workshop-delivery.md)
to build and test the current package.

# Latest completed CSC AI milestone

On 22 November, the Problems 6–12 qualification finished for Bakers and
Tailors. All ten in-scope decisions have representative live follow-through,
and the three matched turn-250 comparisons are complete. Strategy problems
6.2, 9.2 and 12.2 remain deferred. Read the [benchmark and replay evidence](../project/docs/research/mods/csc-ai-stage-investments-20261121.md)
and the [numbered roadmap](../project/docs/civ6-ai/roadmap.md). Check the active
goal and shared controller's state before touching an existing game.

# CURRENT: new-chat handoff,17 November

Start at project/docs/civ6-ai/HANDOFF.md, then STATUS.md and the numbered roadmap.
Latest complete run: ordinary-economy Continents250,22 foundations/8Store/2Inn,
guidance2.03s average/4.61s max. Tailors customer coordination and profiling are
the clearest remaining AI gaps. No active goal; do not resume games automatically.
Source cleanup is complete; latest UI repair ad774e85 preserves original BRS
initialization. Rebuild/reload and native Government-screen review remain pending.
Read session_csc_startup_load_order_20261117.md for corrections; don't blame EPC
alone. Keep unrelated art/lens/Pedia/localization work separate.

# CURRENT: population transaction alignment qualified,16 November

Read session_ai_transaction_catalogue_20261116.md and the population migration /
manual QA report.67-city zero-turn250 property equivalence and288 offline worlds
pass; native customer replay100→125 complete/restored. Fixed/local/material/trade/
staffing and joint customer residual remain open; SQL1 unchanged. No active game.

# CURRENT: Commercial Hub retrospective complete; user session preserved,16 November

Read csc-ai-commercial-hub-audit-20261116.md/json and session_ai_customer_first_20261116.md.
Recorded-onlyperuserKeepCiv/TunerOpen. No connection/query/replay/policy.19Hubs:
3adjQ,6noexistingcompleteQinreach,10nearQbutnonadj. Twoadditionalcitiesownedopen
footprints:Aberdeen788besideBakers789(complete109,Hubchoice110),Napata1751beside
Bakers1826(complete45,choice122). BaseGoldrecon2matcheschosen2,afterCLruralpenalties.
Actualnativecounterfactuallegality/modifiers/losingcellsmissing. NoextraLuaHuboffer
109–111/121–123;existingQuarterlinksrelySQLprivate1. Aberdeen788latergoodTailors187,
sofootprinttradeoffimportant. Napata1751laterSpaceport168(noassertpriorreservation).
CLruralA/B/C−1GoldonHubs/Harbors;COREX_CoreSHA13b976b1matchesoriginalmanifest.
Offlineaudittoolverifies52nativepaths/19records/3connectedHubs. AI-C199;next2.1
customerplanningafterQuarterfoundation,nativecellcomparisonwhenmachineavailable.
SmallDockstep1949abd6 remainslatestpolicy,notusedincompleted250(old19e29a42).
Noactiveagent-ownedgame/PR;user'sforeignsessionuntouched. UnrelatedWIPpreserved.

# CURRENT: small Dockmaster siting policy implemented; no new game,16 November

Read session_ai_customer_first_20261116.md and csc-ai-dockmaster-siting-20261116.md.
Tailors+1maybidbesideownedcompletedHarborinclunique;Lighthousecanfollow,Base/
positiveeconomics/protection/nativeeligibilityremain. Sharedgeometry/full/grace
floorhelper;realadjacency/incomeunchanged,minimum48fallback/8%referencepremium,
.5referenceweakcap. Harbor-firstTailorsmaterialpreference8..16→16..24(+8),cap32,
strictbestordinaryadjguardstays:0vs3and2vs3return0.95economy/Lua51testsPASS.
NoSQL/CE/API/gamechange. LogdockmasterHarborPlot. UserwantsfullprospectiveService
valuationlater;roadmap14.3nowqueuesdemand/recipients/cost/unlocktime/usefullifetime/
eraandnodoublecounting.ExistingnarrowStage2streamvaluationunchanged.AI-C198.
Latestcompleted250used19e29a42beforethisstep;coastfindingsAI-C197stillbaseline.
Noactivegame/PR;preserveunrelatedWIP.

# CURRENT: customer-first250 complete; coastal Dockmaster gap located,16 November

Read session_ai_customer_first_20261116.md and report csc-ai-customer-first-
continents-20261116.md/json.21foundations14B7T allBase/+3,6both,88/88nativebest;
endpoint22inclcapture.8Store2Inn2Sacr/0Dock;879nativeStorechain-turns.2481customer
writewindows/21foundationspreviouslyoffered/13same-choice-turnwrites. All10censuses
andfullgame+3zero-turncoastsurveysclosed/restoredexit0. Noactivegame/PR.
Coast:11/21TailorsBasegeometricallyseanear,9AIowned. Dumbartonq434Base360Harbor433
owned/legalbutq+1;Harbor0Goldvsbest3→preference0. Selkirkq271+1/waterunowned/fullslot.
Shaatq513LAKE(correctearlycoastupdate). PasargadaeTailors2244on35,RayHarbor2319on48
2hexesaway,FishingTown2245on54adjacent,ownHarbor2171on67also2away. All7newTailors
Workshop/improvedBase/noadjHarbor. Next2.1:jointQuarter/Harborfootprints,postfoundation
coordination,opportunitycostgate. No policychangeafterrun. UnrelatedWIPpreserved.

# CURRENT: customer-first planner implemented; fresh250 requested,16 November

Read session_ai_customer_first_20261116.md. MainCSC19e29a42 reverses nativegameplay
partnergraph→Quarter→materials; triangles supported. Onebonus per suppliercity×
Quartertype, sharedmaterialscanfeedseveraltypes, max16each/32total approved.
Bestordinarycustomeradjacency retained. 90Lua/economy+31controllerchecksPASS;
48loadedreverseedges/16syntheticwithoutCL. Nativefollowthroughawaitsnewrun.
Userrequests freshOnlineContinents250, stockAI/CL/R2/Suk,15minchecks,reportplacements
andallServices. NoactiveCiv/Tuner atpreflight; CEupstreamrefsunchanged2986/e59b.
Use acceptedgameplaypackage + currentmainAI/SQLoverlay, preserveunrelatedWIP.

# CURRENT: native customer adjacency repaired; City Lights AI inspected,16 November

Read session_ai_city_lights_20261116.md and session_ai_native_customer_signal_20261116.md.
Native partner edges now derivefromgameplayregistries+SALES/PROVIDERtags,48/48live.
Matched0/1/4/8shortreplays:default1switchesHubtolocalriversideBakerssite;keep1.
CityLights ownSQLAIguidance/bonusesloaded; urbanFood/ruralGoldadjacency andeconomic
assistance, noLua/DLLplanner. NoCLruralnegativeadjacencytargetsCSCquarters.
AI-C194/195 reports,skillN135. Noactivegame/PR. UnrelatedworkspaceWIPpreserved.

# CURRENT: calibrated Continents250 completed; old tests pruned,15 November

16 November follow-up: read session_ai_innkeeper_followthrough_20261116.md.
Two Innkeepers/one Bakery; ten Bakeries but only one Bakers beside Hubs.
Extra customer-layout bids cease after Quarter foundation:2.1 needs persistent
customer planning for existing Quarters, including riverside Hubs. AI-C193.

Read session_ai_calibrated_continents_20261115.md FIRST. Replacement02 reaches250,
23Q13B10T allBase/+3+,10+4,5both;63/63exactnativewins. 8Storekeeperproperties250,
2Sacristans, nativeaudit793chain-turns2–249/4chains100+. NoTailorsHarbor/Dock.
22complete/21workingBase/19completedcustomers/20workingStage2producers.
2Tailorssitespurchased25/28→built37/67.10supplierpillages,1ownershiploss,
1Cattleremoval(alternativeBase survives). NextcustomerHarborlayouts,Spec-rich
sites,repairlatency; keepcurrentbidcalibration. AI-C192/reportcsc-ai-calibrated-
continents-20261115.md/json. Desktoprootcsc-ai-calibrated-continents-20261115,
continents250-02;analysis02.json. All10censuses/exit0/prefsrestore PASS. Extra
endpointdiagnosticrequiresProduction>0,failsvalid0; fixed>=0+13tests. No rerun.
Natural250autosavehash9ce30d40…preservedalongsideverified200. No game/task/PR.
Initialseedpartial100checkpointfailure,resumeobserverdeath108preservedseparate.
Cleanup24.4GiBassetdedup+32obsoleteexperimentfolderspurged18.254GiBnet,~64GiBfree.
Baselines/currentNov10–15tests/tooling/source retained. Newretentionpreference:
writeusefullearningsinrepo,keeprelevanttests/baselines,purgesupersededrawruns.
See session_disk_cleanup_20261115.md/feedback_ai_evidence_retention.md.

# PRECEDING: native Quarter valuation calibrated and live-qualified,15 November

Read session_ai_native_valuation_20261115.md FIRST. MainCSC now uses native
context/sitecosts/GetTurnsLeft; raw economy preserved, separate futureincome
weight and quality/reference caps. Sourceprotectedmaterials excluded. Closed
Online50:8Qvs4 prior sameworld,6B2T,allBase,7+3+,3+4+,1both;8/8exact native
wins allmatchfoundations,0resource loss/faults,exit0/restored. Mature200reload
advancesZEROturns;98/98structurematch. Weak+2cap1050 despite2391/2541raw;
strong+4bids3020–3264 vsnative1920–2616.79Lua+38integration/continuation+243native+Runtime
checksPASS. CEbranchcodex/native-quarter-valuation committed2d200ef, skillN134
e387d5b pushed. NewCE1be0545b needed; noPR. Report/JSON csc-ai-native-valuation-
20261115. No game/Tuner/worker. AuditC190CORRECTED: optionalplans alreadyworked.
Nextbroaderlateoutcomes,customer/Spec/repair,remainingGPP/trade/laterServices.
Preserve unrelatedWIP. Standing15minmonitoring+postgameanalysis remains.

# PRECEDING: whole Quarter bid audit completed,15 November

Read session_ai_bid_calibration_audit_20261115.md FIRST. Offline auditAI-C190:
nativeQ8 and Online50h/4discountcorrect; +2Campus medians554/1054/1920vs
publishedQuarter138/247/323. Concrete gaps optionalfutureinvestmentlosses,
omittedServices/specialists/trade, serialcurrentProductiontiming, workedterrain
debitvsnativeimprovementcost; nativeearlysubtotal1+2depthheuristic separate.
Nextfixprofitablephaseoptions/sitecostalignment,credibleServices,readinessthen
wholebidcalibration. No multiplier/tuningchange/newgame. Reproducer1124native/
7591offers/5Qandcomponent/binparityPASS. SkillAI-N133 records speedhorizon.
No worker/game/PR/goal. Preserve unrelatedWIP.

# PRECEDING: Quarter bid calibration question,15 November

Read session_ai_bid_funnel_20261115.md FIRST. Closednewseedrecords:99positive
+2identities but3nativewins allfullcapacityNiani.918samecityround owned+2with
freeQuartercapacity: otherchosenvaluesallhigher; medians2539vs397. Main+2
policyactive48bonus, afterBase/profitabilitygate. Needwholebidcalibrationaudit,
notjustcapacity/timeoutfixes; no multiplierimplemented. AI-C189/report+JSON.
Passiveobserverqualifiedstale3fixedtoreadliveminimum;24checksPASS. Rawlogs
preserved; old+3summarylabelannotated. No livegame/worker/PR/goal. PreserveWIP.

# COMPLETED: new-seed Continents250,15 November

Read session_ai_new_continents_20261115.md FIRST. Same9f450233 qualified policy,
map20851115/game31051115 Small/Prince/Online,CL/R2/Suk. Completes250,saves,
closes/restores exit0; no owner/game/task. Full analysis complete, AI-C188,
report+compactJSON csc-ai-new-continents-20261115. Artifacts Desktop/Codex/
csc-ai-new-continents-20261115/continents250-01; all10censuses verified.
3B2T allBase/+3+,1both/1+4; all5endworkingBase+producer+mappedcustomer.
Storekeepers142/171/57=370active chainturns; MeroeSacristanactive250/absent225.
No adjacentTailorsHarbor, otherstagecustomersvaluable.16/16exactnativebest,
10memoryepisodes5foundation/5expiry;63baselinequotesnoneworked,1reprice,
nosupportwithdraw. NoQuarterpurchase;114paid9280Gold allmatched.0Lua/nativefaults.
Maize132->170 andFlax138->161 pillagesrepaired; noresource destruction.
Next1.6admission/queue/reconsideration: fullslots+positive15turnwaitsexpire;
Winnipeg/Iken native cases documented. No blanketbidincrease. Specdevelopment/
recoverylatency downstream. No newgame/goal/PR. Preserve unrelatedWIP.
Standingalltest15minchecks+finalanalysis saved CSCskillba386aa/repof49713c7.

# COMPLETED: coherent Quarter investment,15 November

Read session_ai_coherence_20261115.md FIRST. MainCSC39bee15e continuity plus
9f450233 signed-ID fix committed/pushed.68 economy/lifecycle+18 integrationPASS.
Both ordinary same-seed Online50 runs saved/closed/restoredexit0; no owner/task
or game running. Desktop/Codex/csc-ai-coherence-20261115/fresh50-01 and02.
Corrected02: Pella pays30Gold27, acquired28; positivebid28–43 despite worker1.
Nativepacket35 reads21178Q8/82.73 vs old-262144/-1024. Stillaccepted82.7 on41/42;
wait14/15 then15/15, expires43; CSCmemoryexpires44. Same4B/0T by50,5/5exactbest,
zeroLua/nativefaults. AI-C187/report+JSON; coherence fixed, next1.6competition/
requestlifetime, no arbitrarybonusincrease. Skill AI63115a3/gameplay9cfc9ff pushed.
Prior unchanged spatial recovery50->250 also completed/saved/closed/restoredexit0.
Nevermerge abandoned original50–65 branch. No newgoal/PR. Preserve unrelatedWIP.

# COMPLETED: Astra gaps and Online250,15 November2026

Read session_ai_astra_goal_20261114.md and results report FIRST. Fullgame
fresh250-02 and isolated payout-qualification-01 completed/closed/restoredexit0;
noownedgame/worker.7Qvs6,allBase/+3+,3bothvs2,51/51exactbids,Storekeeper582vs437
chainturns(4chains100+). ActualMapleCafeFood+1/BambooWorkshopCulture+1 verified,
Farmcontrol/unmapped/removalPASS;zeroAIturns/sourceunchangedinfixture.
Root Desktop/Codex/csc-ai-astra-gaps-20261114. Astraapprovesgoalclosure.
Native23745rows0faults/active/buffer. Lastcriticaldepositdestruction0;lateFlax
pillage243notrepaired250. NextworkTailorscustomerlinks/acqcoverage/forecast
productionfeedback/recoverylatency. No newgamesorPRs. Humanreport/AI-C185/status
pushed ed774cc8; thismemoryhandoffandfinalauditfinishgoal. PreserveunrelatedWIP.

# COMPLETED: timing-corrected freshOnline250,13 November

Read session_ai_timing250_20261113.md FIRST. Completed250/closed/restored exit0,
noactiveworker.7guidedfound(5B2T),allBase/>=3;6Base+customer,4improvedBase+customer.
57/57nativewinners exact;153Storekeeperchainturnsallguided,TailorsStage2zero.
All10corecensusesandnativecityCSVreproduceearlierungatedrunexactly. No newbest
claim. FullreportAI-C180. Oldgoalpaused.NoPR.PreserveunrelateddirtySQL/art/UI.

# COMPLETED: publication/growth timing fix,13 November

Read session_ai_capacity_timing_20261113.md FIRST. Both50-70replays closed/restored
exit0; noactiveworker. Same-roundgrowthAFTERglobalpubconfirmed2cities. Candidate
Hobartbid84211positivebeforegrowth/nativewrite exact,2newQnomsvs0control,0guided
foundationsboth. Sourcekeepsfuturebids/nativelegality; noformula/premiumincrease.
Skill6referencespushed3b529a8 (N128+reconciledlearnings). Oldgoalpaused.NoPR.

# COMPLETED: capacity-aware Online250,13 November

Read session_ai_capacity_20261113.md FIRST. Fresh250 under Desktop/Codex/
csc-ai-capacity-20261113 completed/closed/restored exit0. No active testworker.
8/8nativeBakerswinners exact;4guidedfoundationsvs7previous,0newTailors.3/4have
Base+customer,2/4improvedBase+customer;155Servicechainturns includes97captured.
Do not claim broad improvement. Post-run diagnosticfinalQ8counterfix,30testsPASS.
Oldgoal stayspaused. NoPR. PreserveunrelateddirtySQL/art/UI work.

# COMPLETED: native delivery fix and fresh Online250,13 November

Read session_ai_coverage_fix.md FIRST. Test completed250/closed/restored; no
ownedtestworker remains. All7AI-foundedQuarters actual>=3/Baseat250;57/57exact
nativecomparisons,153Storekeeperchainturns. See outcome report AI-C176. Oldgoal
staysPAUSED. NoPR/newgame. PreserveunrelateddirtySQL/art/UI work. EarlierACTIVE
headings below are historical and superseded.

# ACTIVE: fresh Online250 outcome, shared controller owns console

Read session_ai_coverage_fix.md FIRST. Worker60300 is runningfresh250-01 under
Desktop/Codex/csc-ai-placement-coverage-20261113. No secondconsole/importedsource
edits. MainCSCbe00cad9, CEdbfb93b/DLL400e6755frozen03. Checkabout15min. Replay04
completed175 deliveryqualified4exactcomparisons,0newAIfoundations; nooutcomeclaim.
Native243/regressionsPASS. Oldgoalpaused; thisfreshgameisexplicitlyauthorised.

# ACTIVE: fix misidentified district flag before new game

Read session_ai_coverage_fix.md FIRST. No game active. Replay03finished175/restored
butfoundRow50=improvement, notdistrict. CorrectCE243checksbuilding64143, neednew
DLL/package/shortqualifier04beforefullOnline250. Do NOTusea95/91f2830f asqualified.
Oldgoalpaused; userexplicitlyauthorisesnewfix/test. NoPR. MainCSCdirtysource/docs
notyetcommitted; skill2bdcf6cpushed. See detailedcurrentnotes.

# ACTIVE: managed delivery qualification, 13 November

Read session_ai_coverage_fix.md FIRST. Shared controller owns replay150-175-03,
worker70224/process7864; no second console. New Online250 stillpending. CEa95e697
and skill2bdcf6c pushed; CSC changes/docs await scoped commit. User values output
quality over architecture subject to performance. Old goal paused; new test
explicitly authorised. Earlier stop notes below are superseded for this task.

# ACTIVE: authorised delivery fixes and new test game

Read session_ai_coverage_fix.md FIRST. Latest go-ahead supersedes earlier stop.
No game currently active. Candidate fixes under review; do not run until gated.

# ACTIVE: REA investigation; all game tests stopped by user, 13 November

REA static investigation COMPLETE, exported and closed. Main result report
project/docs/research/mods/csc-ai-reservation-write-gap-20261113.md, AI-C174.
Native GetBest considers reserved cells via threshold; CE completewriter skips
ALLnonemptyIDs. Sinope Farm163 reserves26,14SUCCESS165, Quarter1736 reserves/
accepts166; actualnative444512Q8vsourpublished-15437. Guardmismatch confirmed,
specificruntimebranch/IDnotcaptured soSinope cause stronginference, notsolecause
proven. Ownedfuture-candidate/currentBUILDtargetgap independentlyconfirmed.
No native/policyimplementationchanges, no furthergames/PRs. Sourceparserfix
distinguishes faultfree from incompleteundrainedrun;17offlinechecksPASS.
SkillnewAI-N124 reservationtakeover+20utility, needscommit/pushalongrepochanges.
Read session_ai_placement_time.md finalREA section. Userstopremainsinforce.

LATEST USER: "let's just stop right now and figure out what is going on", then
"use rea to figure out what the ai is actually doing". STOPPED fresh250 at160
via owning shared-controller source-update handoff, nativeexit0/ownersabsent/
preferencesrestored/packagecallbackcomplete. Worker99392 exit1 EXPECTED userstop,
notnativefault. Latestverifiedsave150 ed599084d04dfbbb84015c1e08bea976710dbff7d7043a4a9436aa578b343c92.
No new outcome games/tuning changes. User now explicitly wants REA investigation.
REA open_binary actual Steam XP2 SHA092abfbb..., providerghidra autoanalysisready.
GetBestDistrict dossier parent ev_49575d181044b9b03810d26e24bcb69da5aec49fb7c420eac9a1547a40e08e49.
See memory/session_ai_placement_time.md for evidence and current exact open issue.
The running-game instructions below are historical and superseded.

The new250 outcome run COMPLETED exit0, all preferences/packages restored.
See project/docs/research/mods/csc-ai-economy-250-20261113.md and
memory/session_ai_placement_time.md for CURRENT work. User asks to diagnose
poor placements and suggests recording adjacency at placement. Added read-only
diagnostic observer (NOT policy). Replay150–175 completed closed/restored but
globalobservercompletenessfailed(staleeventIDs); readableSinope+1foundation/
completionandactualBest444512vsourbid-15437pointtoamissedreplacement.
Fresh250NOWRUNNING shared-controllerworker99392,
root Desktop/Codex/csc-ai-placement-time-20261113/fresh250. Same639+6packages,
newread-onlyobserver/stale-eventhandling; no policy changes. Checkabout15min.
Do not open another console. No policy weights/native code changed. Old goal
stays paused. Earlier ACTIVE run notes below are historical.

# Completed: new 250-turn central-economy outcome run

User authorised one new Online250 game after implementation. Running shared
controller session23629; rootDesktop/Codex/csc-ai-economy-250-20261113,
run-continents. See memory/session_ai_economy250.md FIRST for pins/protocol,
check cadence15min, finalauditandcomparison. Noexternal/testpolicy. MainCSC+CE
only. Do noteditimported/pinnedcode oropena secondconsoleclient. Originalold
automaticgoalremainspaused. Previouscompletionnotesbelowarethesuperseded
NOACTIVEGAMEstate beforethis NEW explicitrequest.

# Latest completed work: central Quarter economy, 13 November

User scope: all Problems1.1–1.8 and2.1–2.2 through central model + decision
adapters + native systems, plus a readable architecture diagram. COMPLETE as
an integrated candidate; outcome improvement is not claimed. Start with
`project/docs/civ6-ai/architecture.md` and `session_ai_economy_model.md`.

CSC code/tests/evidence pushed `34fb0921`; initial architecture `de392005`.
CE API pushed feature branch `codex/quarter-economy-forecast` code `6f53037`,
docs `3421b37`; NO PR. Skill AI-N123 `b8b384c` pushed. Astra reviews all ten
paths and independently reproduces22 economic tests;15frontend,28scanner,
1SQLslot and184native+4hookgroup/instruction checks pass.

Three shared-controller windows closed/restored: initial3 pricing-only negative,
corrected30 main-policy delivery (4628 entries,413/448 sampled receipts with
writes), final3 source-parity acceptance (16/16 writes/cache/comparisons).
Artifacts Desktop/Codex/csc-ai-economy-20261113. No games or workers remain.
No new full outcome game was launched. Earlier goal remains paused; don't resume
it automatically. All own changes committed; unrelated existing work is preserved.

Following material is historical context from the previous outcome run.

# COMPLETED: harmonised main CSC + normal250 full run, 12 Nov

No game/worker running. session49403 worker17260 TERMINAL exit0. Originalgoal
was user-paused; subsequent NEW task completed: native-system inputs/consumption
+integration suffice (isolated changed-choice gate optional); verifyall10main
solutions, runONE250turnnormalgame, baselinecomparison. No moregames/matchedSQL
trials untilrequested. Goalcontrolleftpaused;doNOTresumeold2.1causalfixturehunt.

Astra independentlyreviewsall10mainpaths(Bakers/Tailors,nofixturepolicy).
Harmonisation source: removedexistingQuarterCE+40customerbranch;nativeprivate
adjacency+1 does thatrole. FuturefootprintCE+16 retained;allotherbands/material
protection/acquisition/decline/Builder/building/repairlogicpreserved. Maincode/
setup/tests/docspushed857fdb4d; standalonecomparison+tests/memory84e5e511.
Tests10scanner+12CEfrontend+6fullobs+40sharedcontroller+7resultsPASS.

FullartifactrootDesktop/Codex/csc-ai-harmonised-250-20261112, run-continents.
Complete634fileCSCpackagebuiltcurrentdeclaredgameplay/UI(nativeFiraxismanifest)
plusinstalledcookedart (notunrelatednewartcook), temporarycarrierA17+CEdependency.
All6AIfilehashesmatchmainCSC. SupportedCE03a849eff8;stockXP2092abfbb… .
WildWdevelopunchanged2986a746beforelaunch. NoFrida,externalpolicy,AItestmodes,
forcedunlocks/worldedits/RHAI5. NormalSmallAncientPrinceContinentsOnline seeds
18461107/29461107;originalAI1–5/observer0. Nativeprefightall9healthgood,private3
links/default1/bias25/directDBverified. Entireinitialmap74x46/-935087381,
leaders/starts/units/roles EXACTMATCHbaseline. Currentcontent/CEdifferent:
historicaldescriptivecomparison,NOTAI-onlycausaltreatment. All5AIsalive250.

AstraAUDITPASS: ALL634CSC+6CEfiles rehashed;all10censuses25..250reconstructed
fromrawLua;comparisonexact;nativeStorekeepereffects2..249248samplesnogaps,
noambiguousattribution. 250publications,max632entries,omitted0;decline/exclusion
omissions0;nopolicy/industry/observer/Storekeeperfaults. All9healthx11checks.
Exact250inactiveboundary/saveComplete/unchangedphase/normalexit0/ownersabsent/
preferences+packageRestorationPASS. TemporaryModsfoldersremoved(retiredinto
archive),originalinstalledCSCunchanged. Saves50/100/150/200+250preserved.
Endpoint250sha5b4a41cc16b33a010b87896b3f4accc9084c25ef58da41b6a745b01b8d38bf36.

KEYSTATS baseline200→new200→new250 (originalAI1–5ONLY):
CompletedQuarters30→29→36; adjacentownedBase6→24→30; improvedBase3→16→24;
noBase24→5→6; bothmaterials0→4→5;bothimproved0→3→4;river2→9→10;
allstageadjSales10→16→20. Improved=compatible/unpillaged,notcitizen-worked.
Bakerscomplete16→14→16,producer2working7→11→15,Stage2customer5→8→9,
workingcustomerbuilding1→8→8, physicalchain/nativeactiveproperty1→6→8.
Tailorscomplete14→15→20,Base0→12→16,improved0→8→12,producer2working7→10→16,
Stage2customer0→1→1,workingcustomerbuilding0→0→1,physical/activechain0→0→0.
SoleTailorHarbor isP5/c196610Quarterplot2762→Harbor2836;at200nolph,250working
Lighthouse,BUTQuarterhasNOMATERIAL/PRODUCERrowsbothclocks. Customerbottleneck.
AllB/TStage3/4Serviceproperties0,despiteTailors6stage3(5working)/3stage4producers250.
NativeStorekeeperMATCHED2..199baseline39→new312chainturns(8x),NOT19baseline.
Full2..2499chains685activechainturns;2chainsresumeacross3gaps,causesunisolated.
Endpoint250propertiesarenotsameclockasUIeffecthistorythrough249.

Economybaseline200→new200→250:
Cities37→35→43,pop372→383→489;Prod946.75390625→873.23046875→1461.94140625;
grossGold792.0859375→890.83203125→1744.83984375;
netGold310.0859375→346.83203125→807.83984375;FoodSurplus226→247→282;
treasury1064.1484375→1475.29296875→2720.0234375.
At200Prod-7.8%,netGold+11.9%,Food+9.3%,pop+3.0%;2fewercities.
PerCityProd25.59→24.95(-2.5%). Mixedeconomy,notgeneralproductionincrease.
8nativeownershipacksobserved,NOTindependentlymeasuredpayments;ZEROunowned
supplieracquisitionoffers,ZEROfuture16customerreceipts. Existingnativeadjseparate.
All10wired/healthy≠everyconditionalpathtriggeredinthisworld;oldproofsscopeintact.

Durableprojectreport project/docs/research/mods/csc-ai-harmonised-250-20261112.md
hasfulltables/protocol/hashes/limits. NewAI-C169;STATUS/roadmap/acceptanceupdated.
Standalone full_game_results.py usesoldbaselineaggregation withclock/roster/
footer/denominatorguards;compareall3windows200/200/250,all10trendclocks;unmatched
inputslabeldowngraded;cityless/eliminatedseatszerooriginalaverages/percityNone.
Astrareviewapproved. No newenginefindingneededforsingleCSCoutcomes;AI-N122
andC168remainnativeconsumptionproof;skill50094fflatest. No PRs.
Results AI-C169/report/status/roadmap/acceptance now recorded and link/diff checks pass.
Final scoped documentation push and user result complete this task. Do not start additional testing.

# CURRENT2.1 Native private-yield consumption VERIFIED; choice still open

User steering: native SQL/private yield FIRST; if a fresh start is needed,
make it a full integrated run also observing the other capabilities. User
correctly asks direct loaded gameplay DB checks. Other nine capabilities
(1.1–1.8 and2.2) remain Astra-closed levels1–3. Goal active/incomplete; no
new acceptance gates. Full qualification separate; no PRs. No game currently.

BOTH native pair workers TERMINAL complete208→210, exit0, normalclosed:
customer-hamburg-native-on-01 and customer-hamburg-native-off-01 under
Desktop/Codex/csc-ai-problems-1-2-20261110. Same common source SHA
35407699072ab37774799ea4cb7bd4aa45e43b8d00f1fc5147a227ad61e7ec0e,
current CE03 a849eff8. WildW develop rechecked unchanged2986a746… .
Only package difference Data/CSC_DIAG_NATIVE_CUSTOMER_LINK.sql contents;
metadata identical, optional Hamburg CE +10240 customer entries REMOVED
botharms (zero rejected by bridge), other guidance/protection unchanged.

Direct DebugGameplay.sqlite and GameInfo show OFF removes Harbor–Tailors
link after cold saved-world load; rule156/Yield row7/default1/bias25 and
replacement links preserved. ON DB captured afterclose/beforenextload;
OFF beforeplay. Therefore fresh game NOT needed for THIS SQL change.
ACTUAL native208 full36x38 matrix ONminusOFF FOUR changes: Harbor4/1156
+11113Q8,4/1082 +11117; WaterEntertainment24/1156 -5568,24/1082 -5569.
Other1364cells and ALL row eligibility/ownership/frontier/reservation same.
Both Theater8/1231=558486, request4489 value2181.0. NonadjHarbor1303 exactly
458350. NOT pure additive Harbor bonus, not universal43.4point conversion;
WEC exactbranch untraced (consistentknownalternative-landdeduction only).
Astra independent allpackagehashes/trace-streams/matrices/DB/cleanupauditPASS;
285 filtered native records sameMULTISET (orderdiff), not fullworldpacket.
AI-C168partial mechanism, AI-N122 generic. 2.1actualchoiceeffectNOTCLOSED.
Skill updated+PUSHED50094ff; priorfixturefindingAI-N121 fad9b91.

Common208 preparation customer-hamburg-common-02 SUCCESS: atinactive208
CoalPowerPlantqueued, pop7/gold400.59765625 unchanged. Exactly3declaredwrites
removeordinaryLMill/Woods1083 + completedTailors37 (object3604529); Sheep1084
preserved, legalHarbor1082/1156. TailorsRequiresPopFALSE,HarborTRUE;onefreeslot
suffices. Not AIQuarterconstruction. Source202common-01UNSAVEDfailure retained,
combinedaftercheck failed exactfieldunknown; nativefactory canpopqueuedDistrict.
Revisedpreparationwaits208 nonDistrictqueue, logsindividualafterfields.
No PopFront invocation captured. GhidraAI-N121 evidence archived common-01.

NEXT: native-only customer guidance promising; no need to forceHarbor over
legitimateTheater. Astra suggests naturalTheatercompletion217/fresh218 lead
(bound219), qualifyACTUALcapacity/legality beforecontinuation. No ON210save
was made, so existing208common remains source. Do not removequeuedTheater.
Native1yieldalready~43effectivepoints here; existingQuarterCE+40 potentially
overlaps, but this DOESNOTproveharmfuldoublecredit/equivalence. Astra sayskeep
shippingpolicyfixed throughnextnaturalcomparison; futurefootprintCE+16distinct
becauseSQLcannotseeunbuiltQuarter. No native-only shipping change yet.

WholecurrentnormalCSC/currentCE deployment preflight needed before fullruns:
controlledpairs stage5currentmainmodules in frozen carrier, not wholelatestmod.
User askedother9ready: candidatesforfullqualificationYES, not longrunreliability.
ModBuddy actionJSON checkPASS; AI manifestmodules/publisher/connectors present,
connectors gatedcurrentCE modIDa6ce92d2…. Ordinary installedmod lastbuiltNov11
19:43, so rebuild/deploy currentcandidate beforeclaimfullnormalpackagevalidated.
No automatic freshfullgame launched yet; userconditionfreshneededNOTmet.

Built diagnostictools + guards/readDBchecks; 35focusedtestsPASS. Connection
lifetime fix closing(sqlite3.connect) aftercompletedpair avoidsWindowsfilehold;
fixturefailed-temp tmp0gzcz3wm explicitlycleanedinsideworkspace. No mainAIpolicy
bandchanges; CSC_AI_Connectors.sql COMMENTSONLY documentsbias/nativeevidence.
AI-C168 report/STATUS/roadmap/acceptance/findings andtools ready scopedcommit.

# PREVIOUS NEXT2.1 ONLY;1.7 CLOSED; nineof10 closed

Worker95962 TERMINALexit0,22→24normalclosedverified, no ownedgame. Washington
remainingleg SUCCESS, Astra INDEPENDENTLYAPPROVESWHOLE1.7levels1–3 COMPOSITEscope
withC165causaldeferral. Source9675be27…currentCE03a849eff8;644packagehashes/
main5reconstruction/4completeprefixes/source/save/actualrequest/normalcleanupPASS.
Actual22/v1noBaseDecline870staged1. TemporarilyabsentoriginalCattle796restoredpaused22
resource1count1writes2, no forcedpub/gold/pop/queue/owner/terrainchange. Ordinary23/v2
withdraws, exact24/v2staged0. Net40267+6144=46411, cacheBestPV46411, nativeBakers870,
reserved56,11, submittedcontract241value181, accepted181. LiveBase796readytrue/
workingfalse (UNIMPROVED). NoPasture/Service/constructionclaim. No uninterrupted
singlecitycycle: C165causaldeferralNicopolis + C167Washingtonwithdrawal/choice are
SEPARATErepresentativecases; C166Nicopolis254negativepreservedpermanently. DoNOT
addsamecitycyclegateorcallCampusplanpolicydeferral. Allgenericmainpolicyunchanged.
Newreport csc-ai-quarter-reconsideration-washington-20261112.md andsealed-audit.json;
audit_washington_opportunity.py reproduciblePASS,27focusedfixture/drivertestsPASS.
STATUS/roadmap/acceptance/findingsAI-C167 updated9of10,2.1active. Stale1.7openwording
reconciledinC165/C166/reports. Washingtonhelper/driverflag/test/audit/docs readycommit.
NoPR. Previousnegativecommit22a2455cpushed;fixtureearlierebb379a7pushed.

NEW2.1ASTRALEAD: Hamburg P3/c393221 source202, exactoldsurvey
continents-owned-comparison-01/cases/run-v3-continents/owned-comparison-202/
gameplay-survey.json. Confirmedofflinepop7,currentEncampment,ownedemptyTailors1083,
soleBaseSheep1084readytrue/unimproved, potentialHarbor1082+1156, noexistingadjHost.
Native nuremberg-ownership-integrated-01 showsEncampment4192complete207→freshTheater
4493at208value2195. NativeHarborMARGINUNKNOWN! Firstread-onlyqualification current
symbolicHarborID/currentlegalownedunprotectedHarborplots/capacity(needroom2districts)/
Quarter1083emptyresourcefree+supplier1084. OnlyifpasscommoncontrolledcompletedTailors
1083canexercise+40path; preservecommonfixture+SQLprivateyieldbotharms, ablateonly
citycustomerCEbid. ObserveactualnativecompetitionbeforecommittingA/B. No140turnreplay,
noforcedqueue/tech/pop, no marginassumption. Currentpinned200sourcecouldwarmup202
usingfrontier_discovery --compare-owned; oldverifiedpaused202sourcescheckmainhashes
andmayrejectnewdeclinecode. Reusesharedcontroller, existingnativeobserverall38columns
andCEtrace; no newaddressneeded. Astrahascompletedreview; followupfornextdesign/audit.

CURRENT2.1offline report csc-ai-customer-placement-20261112.md; no newlivegame.
CurrentCE+SQLcustomerpaths Stage2ONLY; BakersCityCenterexplicitlyexcluded,
soeffectivelyTailors→Harbor/replacements. LaterBakerscustomerdistricts onlyaffect
Quartersiting; don'tclaimcustomerbidsforthose. Astra independentlyconfirmed.
CurrentexistingQuarterbid40Q8 units*256; futureQuarter16*256 butsamecitybothpop
districtguardwithholds. Noevidenceconsumerinert. Fractalarchived141P4c5898322383,
167P2c5242951437notwin,169/176samepairwins,178P5c65536648notwin. All28offerswritten/
eligible. FractalDistrict4=HARBOR, ContinentsDistrict4=HOLYSITE; per-worldcatalog!
ExistingFractal200→207hostscoutcustomer0;Washington22→24zero;Nicopolis200→254zero.
No pre141saveidentified; don'trerun140turnsspeculatively. NeedmissingTailorsHarbor/
resourcefreeownedlegalcandidates+knownfreshcomparison. Astraagentcurrentlyread-only
reviewingexistingarchives/candidatequalification; followupifidle.1.7C167COMMITPUSHED
bbd48940; negative22a2455c; allourscode/docs werecleanbeforethis2.1scopeupdate.

NEXT2.1acceptance STATED: isolate actualmainmappedcustomer-site contribution,
show nativecustomerDistrictchoice/requestchanges towardadjacentexistingQuarter
orcrediblefutureQuarterfootprint, preservestandalonevalue/legality/otherpolicy/
materialprotection. Scorewritealoneinsufficient. Constructionnotnewgate.
FirstoutsideCiv: existing28Harborreceipts/3wins(2383,1437) inFractalv3report:
project/docs/research/mods/csc-ai-shared-stage-two-fractal-20261108.md.
Findspecificcompetitivecomparison, thenonecitycustomer-offerablation matchedarms.
DoNOTstartspeculativelonggames. MaincustomerSiteBid40*256,projectedfuturequarter
smaller. Existingprivateyieldmayalsodriveneighborvalue—identifyactualactivepath,
don'tassumeCEbidnecessary. Relevantmain AdjacencyScan.lua nominateCustomer blocks.
UseAstrareviewandvalidateclosure. GoalACTIVE/incompleteuntil2.1closed.

# PREVIOUS LIVE1.7 Washington remaining leg — worker95962

Worker95962 sharedcontroller LIVE (do not console/edit pinnedmain5,frontierdriver,
washington_opportunity.py,early_host_policy,hostreader). Outputdeferral-washington-
opportunity-01 under .../csc-ai-problems-1-2-20261110. Original22source9675be27…
exists/hashverified. CE03a849eff8 same. WildWdeveloprecheck2986a746 unchanged.
New Washingtonfixture/helper+driverflag/tests UNCOMMITTED,27focusedPASS. Astra
PRELAUNCHAPPROVED afterfixInitialize: includedCorehasEMPTYtags; explicitly
A.Initialize() readonlyDBcache BEFOREallBasevisibility/neighborchecks; teststarts
emptytags. No livepolicychange. SoletempCattle796Resourceabsence(beforemain22pub)
thenEXACTrestore atpaused22 requiringactualCEdecline870staged1. Alloriginalsource
guardsbeforeremoval; restorepreservesowner/terrain/noimprovement/queue/pop/gold and
CEversion(no forcedpub). Ordinary23mustwithdraw andfreshBakers870requestmustoccur.
Driverbounded22→24 only, flagsdisallowotherablations; supportedCEpinrequired.
Snapshotprecommitlogsread-onlymaterial+declinepreviouspublication; HOSTreaderactual
Best/cache/Net records+AI_CityBuildrequests. No Frida/newnativeaddress needed.
Astra explicitlyaccepts COMPLETIONCOMPOSITEscope: C165causaldeferral + Washington
actualpriorNoBaseScope→ordinarywithdrawal→supportedQuarterchoice/request canclose1.7.
DoNOTaddsameuninterruptedcitycyclegate orsecondcausaldeferral; doNOTclaimWashington's
pre-existingCampusplanwaspolicydeferral. Nicopolisnegative254remainspermanent.
StillOPENuntilactualrequestandAstraaudit; eightof10closed,2.1next.

Previousnegative/docs/auditCOMMITTEDPUSHED22a2455c (fixtureearlierebb379a7).
Nextawaitworker95962 terminal, auditallpackages/onlytwoResourceedits,priorstaged1,
ordinary23activepublicationstaged0,exactBest+request. Ifpreparefailscheckfailure
andnormalcleanup, no blindresourceeditretry. NamedHenno savesprotected.

# NEXT1.7 competitive early window; worker45043 TERMINAL

Finisheddeferral-nicopolis-opportunity-01 200→254exit0, normalclosedverified,
nativeinventory[]. Controlled471ownershiponly204; mainworkingBase397/472;
ordinary205/version6 withdrawal exactreceipts206. NO Bakersrequest. Fresh203
Hippo31/472306049;220Holy4/327379115;235Commercial6/472280910;252WaterEntertainment24/
327706175. Bakers472cached347924,216784,217353,307724.203→220 exactledger:
nativeNetbase413460→210317 (−203143), main−65536→+6144 (+71680), later+323.
Thus lostcompetitionnotstaleDecline/notdownstreamcliff. Through254Farmintact/
ownerNicopolis,397472legalempty,pop6,currentModernArmor,newtree95092769. Noimminent
competitivewindow→NOadditionalNicopoliscontinuation/resources/customer/bandinflation.
Audittool audit_deferral_opportunity.py + sealedcsc-ai-quarter-reconsideration-
20261112-audit.json passes642hashes/main5reconstruction/completeprefixes/withdrawal/
exactmatrixcomponentjoins. Neutral397omitted→NOCEcomponentrecords; keepselectoronly,
flagcomponent_split_availableFalse, doNOTforcecachejointhere. Astra independently
reproducesaudit+62receipts/56prefixes/noerrors; APPROVESwithdrawal+NEGATIVEonlyAI-C166.
Whole1.7OPEN, eightof10closed,2.1after. Report/STATUS/roadmap/acceptance/findings
updated; currentuncommittedaudit/docs/memoryreadyforscopedcommit. Fixtureebb379a7pushed.

NEXTconcreteleadexistingWashingtonP3/c65536/Bakers870, source22→fresh23 (AI-C153).
Nativeinput40267+ordinary6144=46411 beatsHoly42385, request241. Sole documented
BaseCattle796. FIRSTOFFLINEqualifyexact22sourceinventory/alladjacentBase/visibility/
ownership. Minimalabsent→restoredexistingBase couldtestordinarywithdrawalbefore23
knowncompetitivechoice. ThiswouldjoinremaininglegwithC165causaldeferral, NOTprove
oneuninterruptedcitycycle; don'tsilentlyreinterpretacceptance. AskAstrareviewdesign.
DoNOTlaunchanotherlongrun/speculativenewprobe. No1.7closurewithoutfreshQuarterrequest
andAstrareview. No currentgame; main/source/driverunpin. NamedHennoT3/T204/T216protected.

# PREVIOUS LIVE1.7 opportunity continuation — worker45043 (Python6480)

Usage renewed12Nov; sharedownerworker45043 LIVE, gamePID19264. Do NOT use
another console or edit pinned main5/driver/helper/observer/hostreader files.
Artifact .../csc-ai-problems-1-2-20261110/deferral-nicopolis-opportunity-01.
CSC fixture/tests/docs committed+pushed ebb379a7;29focusedPASS+nodecheck.
WildWdevelop unchanged2986a746. Same supportedCE03 a849eff8; no PR.
At204 repeats original full203Hippodrome31/472306049. Sole controlled ownership
transfer farmedFlax471 (54/Farm1) owner11/C65536→P1/Nicopolis524295. Resource,
Farm/terrain/river/queue/pop/funds unchanged. Free legal397, UIallowed2/zoned0,
pop5/Settler. MainReadSuppliers now workingBase471 for397+472. Ordinary
publications205+ retire both declines (exact staged0 receipts verified through212).
CONTINUING naturally214/224/etc through254max, stop atfirst qualifying fresh
Quarterchoice/request; NO planreset/cancel/production/grants. No acquisition claim.
Success parser binds actualfresh selection atpreviouslydeclined471-supportedsite,
unique request, activepublication/nativeBest completecheckedprefix, maintracked
material, andexactpriorversionstaged0. Astra read-onlyreview APPROVED boundeddesign
after actual_endpoint savefix+prefixfailurefix. Asked preaudit files; fullclosure
stillrequires terminalevidence+Astravalidation. Deferralhalf AI-C165 closedlevels1–3;
whole1.7open, eightof10closed,2.1after. Usernamedsavesprotected. No desktopautomation.

# NEXT1.7 reconsideration; deferral half PROVED, allworkersTERMINAL

PreviousgoalturnPROGRESS: implementedtypedDeclineCE+main3Lua, controllednative
causaldeferral. Full02(worker19268) andcontrol01(worker90477) complete200→204exit0,
normalclosedverified. Prototypefull01(12145) alsoterminal. NOcurrentgame/worker.
Native sourceforkcommit e4f3228pushed codex/ce-purchase-ownership-ack, NO PR.
CEcorrectedbuild03 a849eff803d68f7dc4061421c98812ae466b50f0d96a790f884f0f7bcf60eafb
Desktop/Codex/csc-ce-develop-port-20261105/environment/outputs/decline-api-20261112-03/
Binaries/Win64/GameCore_XP2_CE_FinalRelease.dll. Builds01/02prototypeonly.
Native166selftests+4hookgroup+instructionrelayPASS. CurrentMSVCbuildmetadataretained.
WildWdeveloprechecked2986a746unchanged. Nativeprojectworktreecleanatsourcecommit.
SkillAI-N120cdd1bebpushed. CSCmaincurrentchangesreadytocommit; latestoldcommitf1f6944e.

SEALEDproject/docs/research/mods/csc-ai-quarter-decline-20261112-audit.json,
maintainedaudit toolaudit_quarter_decline.py. Artifactrootunchanged.
Full deferral-nicopolis-full-02 vs deferral-nicopolis-control-01 bothsourcee333251…
sameCE03/Main5/samebalancedradius4knowledgefixture. ExactlyONEfilediffpublisher
controlstripsONLYP1/c524295/d36declines. Numericentries+physicalfacts+ALL36x38
postselectorcache/flags/reservationsEXACTEQUAL. 11fullmasks/0control; originalscores
restored. 203fullHipprodrome31/472306049 request4333priority1195;controlBakers36/
472347924 same4333priority1359. D31runtimeCONFIRMEDHIPPODROME (earlierPreservewordwrong).
Astra /root/astra_purchase_followthrough_review independentlyrehashes642filesperarm,
exactjournals/matrices/scopes/requests. APPROVESlevels1–3forDEFERRALHALFonlyAI-C165.
Whole1.7STILLOPEN. Eightof10closed;2.1after1.7. DoNOTclaim9yet.

Currentmainfeature: basePotentialAt cachedperplayer/profile/publication,6neighbors+
1resourceDefpass. Unknownneighbors/hiddenBasetypes/missingdefs/ANYrevealedownedOR
unownedadjacentmappedBase preventsdecline. RawBasepotentialkeepssiteeligibleeven
locked/unknownimprovement. Weakbidmetadata declineNoBaseonlyforprovenabsenceof
currentadjacentpath. Publisherusesretainedentries, boundedoptionalcapability,
Begin/Allow/Commit replacement, priorversionexact64receipts(limitlogged). APIabsent/
overflowkeepsfiniteguidance. BridgeABIparsesNUMERIC1(10notaccepted). Main3files
explanatorycommentsupdated.65focusedLua/driverPASS inclbothprofiles/withdrawal/ABI/
fallback/rejection. NativeAPIStage/Status/Receipt keyed4tupleversioned,existinghook
RAIIpercellnotwholerow. Noaddresses/MH/newDLLinCSC. Registry/contextlifecycleexisting.
Maskuses DeclinedScore=InvalidScore-1=-2559745; MASKORIGINAL>=floor inclzero/negative/
atfloor, preservebelowfloor+extremeprotected. GetBest nativepredicatereservation<cell
&&runningBest<=cell; reservedprioritybelowfloorcouldadmitflooritself.166testscoveredge,
reserved/frontier/nesting/retirement/all-or-nonejournalcapacity/badrowpointer/INTMAX.
Vectorreservebad_alloccaughtBEFOREwrites; sortedcityrangeboundslookups. Receipts
considered≠masked,originalQ8onlymeaningfulmasked>0; retirementrestoresnotnewcounters.

NEXTacceptanceremaining: credibleBaseopportunity→automaticdeclinewithdrawal→FRESH
Quarterchoice/request. Astrarecommends existingFARMEDFLAX471 currentlyowner11/C65536,
resource54/improvement1, adjacent472. DiagnosticterritorialtransfertoP1/Nicopolis
isminimalfactchange; PRESERVEresource/improvement/terrain, NO nativeacquisitionclaim.
FIRSTINSPECT freelegalQuarter397/398 outsidecurrentHippodromereservation472 and
actualmainviability/Base/customergeometry; inspectpopulation/districtcapacity/queue/
retainedcontract. DoNOTcancel/reset/clearanyplanoraddproduction/gold/tech/pop.
AftertransferverifyGetPlotPurchaseCity=Nicopolis+mainSupplyrecognition; nextordinary
publicationwithdrawsrelevantscopes. LetnormalAIplanningresume. Nativefreshcomparison
mayoccurbeforecompletion; completionisNOTanewgate. Ifretainedplanmeanswait, wait.
Queue203Settler25.2/175,Prod8.4; couldtake20–50turnsnaturally. Needqualificationnot
skiptoanotherfixtureorforceplanreset. MainCscnewcodeisallactualpolicy.

No treatment204checkpointpreserved: full02autosavesoverwrittenbycontrol01. Easiest
isREPLAYsame200→204fullonceinnewsharedowner, inspect+transfer204, continuebounded
214/224/etcuntilfreshQuarterrequest. Extendexistingnicopolisdriverpurposefullyfor
thisremainingtest; current--deferral-knowledge-scoutforces204. DiagnosticREVEALprefix
only200, stagehostreaderwindow200–204 currentlymax8 guard. Canstopnativehostreaderafter
204anduseexistingselectorFridajournal+mainDeclinepriorreceipts/modelmetadataforlater
phase; don'texpandtoolingunlessneeded. Observer64recordbound, keeponecityscope.
FuturefollowthroughneedsCommonFactfixturewriter+read-onlyexactaudits; no external
policywriter/nativechoice. PreserveallnamedHenno saves(T3/T204/T216). Externalnative/
skill/git/networkwritesrequiresescalation. NoComputerUse. Sharedcontrollerexclusive.

# NEXT1.7implementation: typed district-site decline; NO LIVE WORKER

76102TERMINALexit0/completeverified/normalclosedverified.96151/59223terminal.
Latestnativeartifact deferral-nicopolis-knowledge-01 sourcee333251…200→204CE73eed.
SEALEDproject/docs/research/mods/csc-ai-quarter-deferral-20261112-audit.json:
36rows;11eligibleowned/frontierBakersrows allknownnoBase/allBasetypesvisible,
retainedweak−65536==nativeNetexact==cache, including2reservedrows. Actual203v4g10
Bakers472413460→347924wins; bestUNRESERVEDothercache306049,d31,472 isleadonly,
NOTcounterfactualactualwinner. PositiveQuarter324406590owned0/frontier0notselectable.
AstraindependentlyAUDITED/APPROVESnegative AI-C164. 1.7OPEN; noclosureorbandchange.
KnowledgefixturebalancesVisibility+1/-1; exploredpersists/livevisionunchanged;
main5exactexceptdeclaredpublisherdiagnostic/knowledgeprefix. No otherfactwrites.
Nativeprobeall38Q8columns usesexistingreturnhook/noaddresses/newMH. No faults.

Astrarecommends actualpolicyrevision NOTlargerpenalty/numericalceiling: genericCE
TYPEDDECLINE keyed(player,city,district,plot) duringoriginal_bestONLY, restoreexact
scorebytesbeforeCEcache/Bestreaders/nativepreparation. FollowSupplierRowMask idioms.
NATIVEFLOORimportant: GetBestDistrict canselectZERO/NEGATIVEabovefloor; maskALL
above-floorcells, leavefloor/belowflooralone. RESERVEDCANWINabovepriority: doNOT
reuse resolve_late_cell unreserved-only restriction. Keepreservationhandles/trees
untouched. Freshcomparisonadmissiononly, noabort/cancelqueuedplans. Boundedversioned
stage/status/exactreceipts, noexpectedBefore/native-scoreLua handshake, nonewaddress.
CurrentCEcleancheckoutDesktop/Codex/csc-gamecore-hotfix-20261106/ce-purchase-ownership-review
branchcodex/ce-purchase-ownership-ack pushed d8df459…; AIDistrictScores.cpp Policy,
SupplierRowMask533,hook_best586,l_supplier_exclusion908 are nearestpatterns.
No native/API/mainpolicyimplementation written yet. Proposal documentedroadmap/STATUS.

CSCguard MUST proveabsence ofcredibleadjacentBasepath, NOTjust#ReadSuppliers.base0.
Sharedpotentialhelperuseperprofile/playerpublication: unknownneighbors OR mappedBase
notvisible OR adjacentREVEALEDOWNEDORUNOWNEDpotentialBase preventsdecline.
No needimprovementguesswhennoresourceexists; unknownfeasibilitystaysneutral.
LimitinitialpolicytoNoBaseonly, NOTbelow4/noHost. Withdrawdynamicallylivefacts.
NoCEcapability→existingfiniteguidancefallback. KeepBakers+Tailorsgenericprofiles.
Per-celldeclines naturallydeferprofileonlywhenALLnativeselectablepairsdeclined;
neverassumeoutsidefrontier/unknownpairsareweak. Reusecachedgeometrybounded6neighbors.

Acceptance SAME: matchedcommonknowledgefixture/fullmainbotharms, controlomitsONLY
newtargetdeclines(scopedP1c524295), allotherpolicy/earlypenaltiesremain. Actualnative
Other/noQuartervscontrolBakers request; thencredibleBaseopportunity→dynamicdecline
withdrawal→FRESHQuarterchoice/request. Nofoundation/completiongate. RetainedOtherplan
mayneednormalcompletionbeforefreshcomparison; no forcedreset/nativechoice. Do notraise
numericbandjusttooutbid306049. Commonknowledgefixture/physicalfacts mustmatcharms;
manualsavesunreliableinold22source, avoidblindretries orbroadercontrollerdetour.
Astrareview eachclosure required. Eightof10closed;1.7then2.1open.

Currentchangesreadytocommit: nativeprobe/helper/tests+AI-C164/report/STATUS/roadmap/
acceptance/memory. Lastpush8caeaee6; controllergates2500bb07. NoPRs. Preserveallnamed
Henno games(T3/T204/T216). Externalnativewrites/git/buildrequiresescalatedtool.

# LIVE1.7 Nicopolisknowledge screen — worker76102

96151TERMINALexit1/closedverified Native ten-minute stall at36. No ownedearlysGame.
Partiallogsarchived2447uniqueHOST/7freshchoices/0strictleads; no complete.json.
59223manualsavefailurestillpreserved; causeunresolved despiteUIgatestrue.
Currentworker76102 deferral-nicopolis-knowledge-01 source200e333251…→204, shared
controllerexclusive, noexternalconsole. Main5AI/nicopolisdriver/deferralhelper/
hostreader/dam_site_observer.js PINNED. MainCE73eed exactnormalcarrier.
Diagnosticcommonknowledgeedit radius4 aroundP1/c524295 BEFOREmainpublication;
balancedVisibility+1/-1, assertrevealpersist/livevisionunchanged. Resource/owner/
Treasury/bands/nativeactionsunchanged. MainpublisherlogsRETAINEDnotPUBLISHED,
Basevisibility/allsitefacts. Existingselectorhookcapturesall38Q8columns with
nativeeligibility/frontier/owned/reservation. ScoutleadONLY, no1.7closureclaim.
Astraread-onlyreviewAPPROVEDboundedlead screen. EveryselectableBakersrowmustjoin
matchingversionfacts+consumedweakentry;neutral/possibleBase/hiddenresource/missing
entrypreventsallweakclaim. CachednonQuartervalueisleadnotactualcounterfactualchoice.
23fixture/hosttests+nodecheckPASS. Newcode/docsuncommitted; lastpush8caeaee6
boundedscout/negativeevidence,2500bb07savepermissiongates. NoPRs. Eightof10closed,
1.7then2.1open. StopNicopolisifnomargin; nobandraising toforcefixture.

# Current1.7 continuation — worker96151 LIVE

User says usage renewed; activegoalunchanged. Eightof10closed;1.7then2.1open.
Currentworker96151 defer-resume30-scout38-02 exclusive sharedcontroller, qualified
raw30 source41a7640894bf722177169f2d2fb832a4958d30d31d1d7aadb98fb13ffb24f616.
Main5AI/driver/hostreader/checkpointfilesPINNED untilterminal. Noexternalconsole.
SameCE73eed; all6roles/clock30/inactive/human0/worldchecks repeated, no normalization.
NOmanualsave requests in02; archivepostlaunchautosavesprovenanceONLY forfuturecoldqualification.
Earlier59223 defer-resume30-scout38-01 TERMINALexit1/normalclosedverified. Actual
cold30qualified, all6UIpermissionflagscorrect true,true,true,false,false,false;
solemanualsaveACKtrue/nofile,timeout. ThisrulesoutmissingUIgatesforTHISrequest,
notnativecausesgenerally. Causeunresolved. Noresend. Astraapprovednextbounded
30→38continuationafterverifiedclosure. Savehelpergatesfix+testscommitted/pushed
2500bb07.41focusedtestsPASS withTMP/TEMPworkspace toavoid sandboxTempACLerrors.
Scoutearly30completed2640uniqueHOST/7freshchoices/no strictmarginlead;reportupdated.
DriverexplicitCEoverride,raw30provenance/coldchecks,18maxoriginal22windowor8turn
resumed30window,newtests/docsuncommitted. Agent /root/astra_purchase_followthrough_review
completedread-onlyfallback:ifscoutnone,onecommonNicopolis200radius4revealedfixture,
qualifyprofileallweak+allBasevisible,thenfresh203withALLdistrictnativecachevalues.
Current401neutralbecause402fog;owned472raw413460/full347924,otherdistrictunknown.
No bandchanges toforcepass. LiverpoolremoveMaize2496negativepriorraw23107<Holy23425.
C153partialreconsiderationonly; no1.7closureyet. NoPRs. Keepuserpreservedsaves.

# Live1.7boundedscout — exec41544

PreviousgoalturnPROGRESSclosed1.5/1.6; current1.7discriminatingfirststagecase.
LIVE41544 defer-scout-early30-01 original22→30, inspectNEWchoicesafter24.
Pollsamehandle; noexternalconsole; 5mainAI/driver/early_host_policy/host_choice_policy
PINNED. Noablation/mapedits/scorewriters. LatestCE73eedexplicitlystagedbothnormalCE
andoldBostonembeddedproxy. Driverfrontier_discovery.py --ce-dll/--ce-sha newpin
plumbing;10source/diagnosticguardspass. WildWdevelop2986a746unchangedchecked.
Commandargsreferenceweak-site-scout-continents-01,previousowned-site-survey-01,
worldsDesktop/Codex/csc-bakers-natural-20261106, --caseboston-selection
--early-host-scout --early-through30 --require-model. Orig22save9675be27…390f55a.
ArtifactrootDesktop/Codex/csc-ai-problems-1-2-20261110.
Mainrolesmigratedfromqualified6leaderspreviousprotocol; currentpolicyall5AI,
originalhuman0excluded. No1.7closureyet. NeedstrictmarginweakQuarterraw>OtherWinner
andfullpolicyresult<Other; allcity/profileoptionsmustknownweak. NativeHOSTtrace
existinghelpercapturesNet/cache/best beforepublicationretirement.
Newreportcsc-ai-quarter-deferral-20261112.md recordsacceptance/oldnegativewindows/
newscoutpurpose. Report/evidence/driver/memoryuncommitted. C153cannotclosefirst
stage(Astraaudited); profile-specificBakersweakonlyscopeallowed, NOTallindustries.
Eightof10closed; open1.7then2.1. CSCfdc1a611+skill77c6130pushed. NoPRs.

# 1.7 screen result — do not repeat non-discriminating windows

Astrareviewcompleted: C153partialreuseONLY. Washington22Campusretainedplan,
notpolicycausedfreshdeferral. At23Bakersrawmax40267<controlHolySite42385;
otherthreeearlyfreshchoicesalsoallRawQuarterbelowVanilla(Pokrovka15464<63630,
Boston31918<39269,Delhi17391<37221). Weakdeductionablationtherewouldnotchangechoice.
ScopeBakers-weak-onlyispermittedrepresentative;TailorsviablelimitsallQuarterclaim.
NeedfirstdiscriminatingweakQuarter→otherinvestment comparison, thennewcredible
factbeforepublication→dynamicfreshQuarterchoice. No newnativedeferralcontract,
constructioncompletionorlongqualificationrequiredfor1.7. Keep1.5/1.6closed.
Rootscreenedhost-choice-fractal-scout-01 rich281nativeHOSTrecords: noNonQuarter
winnerwithweakQuarterrawabovewinner. weak-site-scout-continents-01 usesold6tuple
samplelog+weak-site-trace.json (notHOSTformat). Its30comparisonsyield4strict
penalty-marginleads, allNicopolisP1/c524295 weakBakersplots474/475/400/472 vs
Quarterwinner398; theseproveplacementreranking, notdeferral. No newqualified
firststageleadfromthesearchives; don'tclaimCSVPresentValueisGetBestDistrictcache.
Nextstepboundedscoutforfreshmarginalcomparisonwherealltestedprofilepotential
sitesareknownweak. Canreuseexistingweak_site_scout.js/earlysharedcontroller;
avoidbuildingnewtoolingunlessneededfornativecomparison/weak-scopefacts.
No1.7implementationchangesornewlivegameyet. No liveworker. CSCpushfdc1a611,
skillpush77c6130. Onlynewmemorycarryoveruncommittedbesideunrelateddirtywork.

# Current 1.7 review after pushed 1.5 closure

Latestpushed CSCfdc1a611; skill77c6130. Noownedlivegame/worker.
Astraexistingagent /root/astra_purchase_followthrough_review RUNNINGread-only
reviewof1.7reuse. Acceptancealreadyannounced:policycausedweak-onlyQuarterdeferral/
otherinvestmentthencrediblechangedfacts→dynamicnativechoice/request;nocounterclosure.
CurrentcodeonlycountsdeferCities whennobest/noFrontier, per-sitepenalties/nooffers
areactualmechanism (notnativecitydeferralcontract). EarlyC153ispossiblepartialreuse:
host-choice-early-scout-01 vs host-choice-early-without869-01;22Bakers870nohost
-32768,23newfutureCommercialHub869 +6144→nativeBakers46411/request241.
Controlled869withheld23nativeHolySite42385/request241. Entirepacketisolated.
Gaps:why869becamerecognizednotphysicallyreconstructed;Source22Bakersallweakbut
Tailors1020viable+6144 (soNOTwholecityallquartersweak). ToldAstraexplicitly;
don'tclaim1.7closedfromthiswithoutreview. CurrentFutureHostrequiresownedneighbor,
emptyresource-freeplot,allowedactortype+CanHaveDistrict;cacheonlyperpublication.
Maybe869naturallyacquired22→23 orfeature/unlockchanged;thisisHYPOTHESISonly.
Archivedsource22rawsurveyhasno869record (surveyonlyfrontier+Boston721neighbors).
Usefulfiles: project/docs/research/mods/csc-ai-customer-access-choice-20261111.md
andproject/tools/native_ai/late_placement/early_host_policy.py. Sharedcontroller
frontier_discovery.py alreadyhas--early-host-scout/--without-washington-future-host.
No1.7codechangesornewgameyet;reviewnextneededacceptancetestnotnewtoolbacklog.

# Latest closure — 1.5 and 1.6 complete, eight of ten

AstraindependentlyAPPROVESAI-C163:1.5levels1–3 withpriorC162footprint. Eightclosed:
1.1/1.2/1.3/1.4/1.5/1.6/1.8/2.2. NEXT1.7defer/reconsider; then2.1customerplacement.
Allworkers4405/36648/4865TERMINALexit0/closedverified; NOownedlivegame/worker.
FullsuppliernativeFarmforecast+6656exactfirst3turns; solecandidate861unchanged.
Paid45Gold220(-11520Q8), ownedintendedP3/c458758221; offerretires221. Native
FarmSUCCESS226, physicalFlax54+Farm1unpillaged227→230. No Serviceclaim.
Control6purchase/3selector,full22/8,follow0/7 exactjournals/nofault/pending0;
Astrahashesall642packagefilesperarm, validatespaid224858c4af…→230cfd13b36…savechain.
SealedrepoJSON csc-ai-supplier-acquisition-20261112-audit.json; maintainedauditscript
samepurpose. Sourcecommonrelease861explicitNOTpurchase; noextraBUYnecessitygate.
STATUS/roadmap/acceptance/findings/reportupdated. Changesneedscopedcommit/push.
AI-N119skillneedsruntimebid/purchase/Farmupdate+commit/push. Preserveallusersaves.
Before1.7investigation stateacceptance:weak-onlycitypolicycausedeferral/other
investment,thencrediblechangedlivefacts→dynamicnativereconsideration/request.
Astrareviewrequired. No tools/fixtures merelyforadditionalqualification.

# Current live supplier follow-through

EXEC4865 LIVE nuremberg-supplier-follow-01,224→230 from858c4af2…739d855b.
Poll4865, notterminal4405/36648. MainAI/driver/supplierhelper/observerfilesPINNED;
noexternalconsolewhileexclusivesharedcontrollerlives. NoextraCEhooks or mapedits.
4405full216→224 TERMINALexit0/closedverified:22purchase8selector exactjournals,
nofaultpending0. Control6/3exact. Farm1 exact+6656 (42255→48911 first), sole
candidate861unchanged. ActualnativeXP1purchase220 price45Gold(initialquote40),
108531→97011Q8 debitmatched-11520, annexP3/c458758, physicalowned221onward.
Mainunownedofferretires221. FarmABSENT224. NativeCityImprovementtree223reserves
47,11, findsBuilder, MoveUnitRUNNINGtowardtarget. Continuealreadyassignedplan,
notbid escalation. Source224verifiedSaveComplete/inactive0/phaseunchanged.
Astrareviewpaidpartialpending;1.5stillopenuntilactualFarm+terminalAstraaudit.
Audithelpernewuncommitted audit_supplier_acquisition.py --full/control/follow/output
joinsnativepayment+exactmappedscore+physicalFarm; willnotpasspaidbutunimproved.
Docs/STATUSupdatedpaidpartial;uncommittedsincelastpush e57cb3b7. Drivernewcasefollow
withstrongparentdebit/source/main5fileguards;13qualificationtestsstillpass.

# Latest live worker — supplier full arm

EXEC4405 LIVE nuremberg-supplier-full-01 through224 fromcommon216SHA9eff6d…,
unchangedmain+CE73eed, readonlyobservers. Pollsamehandle, notold36648.
AllAI/driver/supplierhelper/observerfilesPINNED. Noexternalconsole.
Control36648 TERMINALexit0/closedverified216→219. Nativeentry216cacheinvalid,
Analyze216861 solefrontierresource Farm1max42255;21732347;21831937.
No861paymentthrough219. BothMillsabsent, workingGranary787; existingownedjobgate
willholdafterbuying. Fullfirst3turnsexactdeliverycompare,tailfollowacq/improvement.
Astraacceptanceaudit: supplierBUYvsNOTBUY isNOTanotheragreedgate. 1.5controlled
actioneffectalreadyfootprint; separatelyqualifysupplierpayment/ownership/improvement.
DoNOTinventcompetitortosatisfyextraacceptance. Preservecontrolsolecandidateand
nosupplierpurchase-necessityclaim. NeedAstraauditfullafterterminalforclosure.
CSCpush e57cb3b7, skillpushb1c25c2 (AI-N119static). Currentdocs/memoryuncommitted
clarification whileworkerlive. Alloldclosedscopesremainvalid. NoPRs.

# Active supplier replay — 12 November 2026

LIVEworkerexec36648 nuremberg-supplier-control-01,216→219; pollsamehandle.
AllmainAI/driver/supplierpolicy/routine+purchaseobserversPINNED. Do notedituntilterminal.
Noexternalconsolewhileexclusivecontrollerlives. Mainpolicyuncommitted4Lua+JSfixture
work: dynamicSupplierAcquisitionOffers inQuarterPlacement +publisher append/log,
modest26*256 onquotedunownedBasewhenhealthycompleteQuarterhasZEROviableownedBase.
ReuseexistingCEImprovementNet hook; noCEchange. CorrectownedqueryGetTeam→GetID.
Controlonlyexact861bidnil; allowances/protectionsretained. Nativeobserverreadonly
AnalyzeCityPlots rowscachedcandidate +routineENTRYfunds (NOTactualcitygatefunds),
targetscoresfullarraytomatchmappedFarmbid. AstrareviewnoABI/policyblocker.
Tests4supplier+5publisher+4ownership+13qualification+Nodeobserverfixturespass.
Preparedsource nuremberg-supplier-source-01 turn216SHA9eff6d6c10e7c95af1f5ac37ee64c364f3174e4beefd1116c33769a905ff1d49.
Explicitcommonrelease861fromcompletedQuarter788,notpurchase; quote40uniqueall7,
bank236.0195; adjacentBuilder9306118at47,10charges3. Originalzero-turnwrapper
FAILEDcopyabsentAI_CityBuild afterverifiedSaveComplete; normalclosedverified.
DoNOTfabricatecomplete.json; prepared-source-audit.jsonseparatelyqualifiessource.
NextcontrolreadyINSPECTrecordsproducer/customergatesbeforeAI; readoutput.
No1.5supplierconsumption/choice/purchase/improvementclaimedyet. Needfullmatchedarm.
WildWdeveloprechecked2986a746 unchanged. EngineAI-N119staticfindingaddeduncommitted
skillrepo. Reportcsc-ai-supplier-acquisition-20261112.md. Priorclosurebelowvalid.

# Latest CSC AI result — 12 November 2026

AI-C162 closes representative1.6 levels1–3, Astra-approved; footprint1.5 also
complete, supplier purchase/improvement remainsopen. Sevenof10closed:
1.1/1.2/1.3/1.4/1.6/1.8/2.2. Nextsequential1.5supplier, then1.7/2.1.
CE branchcodex/ce-purchase-ownership-ack commitd8df45989 pushed, noPR.
DLL73eed1070742ba9a8bb9ba722a09b0229aebcc35c7423e81b7e8f075928d1eed.
MainCSC2files dynamiclive scopes, nativeowned prerequisite3→7 (notpurchase).
Fresh nuremberg-ownership-integrated-01:38purchase/17selector exactstreams,
40Gold203; foundation209/physicalcomplete213. Reload nuremberg-ownership-reload-01:
13/12exact, retained4316ack206 nofreshcreation/newtargetpayment, samephysicaltimeline.
Bothterminalclosedverified, noownedliveworker. SealedJSONcapsules/report
csc-ce-ownership-completion-20261112, Astraindependentlyaudited hashes/traces.
UpdatedSTATUS/acceptance/roadmap/findings. Do not inventextraBUYnecessitygate.
Currentowned-supplyreaderexcludesunownedland; nointegratedsupplierbuyingoffer.
InspectCityBuildAnalyzeCityPlots3de990 +EconomicPurchasePlots458530:
cacheCityBuild238/23c, onefrontierresourcecandidate, nativecost/savingschecks.
FirstGhidra324c… identityconfirmed. No newnativehookimplementedforsupplier.
Previousmemorybelowishistorical; preserveprotectedT3/T204/T216saves.

# Current CSC AI work — 12 November 2026

Active 1.5: Nuremberg released source202 SHA d579ecc2…; execution repeat202–204
closed verified. RequestBuilt/CommandAdmitted true, physical ownership P3/c458758.
Culture Annex caller71c69a proves dispatch through XP1 Purchase::Start71c3b0;
the old observer covered only base680f70. No measured payment in that repeat.
Astra verified XP1 quote71c63e/debitcall71c671/return71c676/annex71c69a,
RDI City, RBP+38/+3c XY, R15 Treasury, EBX negative Q8 debit. Shared descriptors
now cover both handlers; Node guard suite and13 purchase-fixture checks pass.
Full `nuremberg-purchase-paid-full-01` exec87194 is terminal exit0/closedverified.
36purchase/18selector records exactly match streams; actual788debit203 is
196668→186428 Q8 (-40Gold), owned intendedcity204–216, no foundation. Purchase
4316 waits10/10 thenfails213; Campus selected214. Sealed full JSON inrepo.
Paused216endpoint SHA2d567261de7ba582dded065ab5f6d039639ad990200f3ad6206e3b422f51421c.
Control `nuremberg-purchase-paid-control-01` exec74748 is terminal/closedverified.
Bothprofiles excludedat788; nativewinnerTailors788277289 vsfullBakers788286075;
bothpay40Gold203andownintendedcity204. Negative acquisitioncausality, Astra
validated. Local Bakers36rowsonly788diff(-12288); packet502→500,bids27→25,
otherarraycounts/previews match (notcompleteallplayerpacketproof). Sealedcontrol
JSON inrepo. C159paidpartial/C160negativeacceptedbyAstra. Do notbroadenablation.
Lifecycle `nuremberg-purchase-lifecycle-01`, exec17117, is terminal/closedverified
202–205.27purchase/5selector streamsexact/faultnull/pending0, Astraauditpassed.
Runtimevtable9fa930 execute3f82c0/update3fa260/eligibility3fa880. Createdstate1;
203eligibletrue/state3, pay40/commandreturnstate3/decorator3;204eligibilityfalse/
state3/decorator3. Ownershipcorrect205/nofoundation. Endpoint205SHA6977d48d856ea1f08f8f1876371898495a3e182d9b8d7cffbee0de09fdab1a03.
SealedlifecycleJSON inrepo. Ack-01 exec99408 FAILEDi8unsupportedbeforeanywrite,
ran216/finallyclosedverifiedexit0, no complete.json/endpointsave. Fixedu8signed
decode; stricttypefixtureadded. Ack-02 exec16377 is TERMINAL closedverified
202–216.41purchase/17selector exactlymatchstreams/faultnull/allpending0.
One4316payment40Gold linkedcontract/pointer/control/root, nativeTreeTuplematch,
oneintent+ack2033→7. NativePurchaseDone/request4349SUBMITTED2031117,
selected208, physicalB36at788first209, nativeCOMPLETED2122489.7. Noindependent
physicalIsCompleteflagyet. Baselineallpackages/source/CE/firstselectorincluding
matrixexactidentical butNOQuarter216. AstraauditeddiagnosticcausalityPASS.
SealedackJSON inrepo. Paused216SHA75b47c2b62aa60d2058368ed22604909a66bd67094e463a64685e1ea072df83d.
Noownedliveworker/game remains. NEXTgenericCE stage(player,city,district)scope
+typedDecorator55a030entryhook anddynamicmainCSCpublisher, noexternalwriter.
Needreload205nativeplanfromlifecyclecheckpoint toverifyreconstructionalongside
integration. CEisolatedcheckout preparedunchangedatd8df47d:
`Desktop/Codex/csc-gamecore-hotfix-20261106/ce-purchase-ownership-review`, branch
codex/ce-purchase-ownership-ack. NoCEcodechangesyet. Newfactorytests+observerguards
pass: nullgame/map, contract-linkedadmittedpayment, reservedintent/outcome
journal(includingcapacityrace), signedowner, nativeassignment/deduplication.
AtdecoratorR14actualexecutingtreeanalysisdistrict29c/city2f0/plot308 and
parent120rootIDs mustmatchindependentfreshcreationbinding beforeack. This
runtime tuple supportsproposedCEdynamicpath; reloadstillunverified.
Diagnosticcode isseparatefromshippingintegration, source-reviewedbyAstra.
Controlled
acknowledgement prototype verifiesactualcurrentintendedcityownership and
use nativearchive-aware assignment64a6d0(contract+a0,&int32seven), neverraw+b0
write; leave normaldecorator/handlecleanup. Generictrackedassignment, NOTa
semanticCompleteContract helper. Provennativeidiom BuildingCreated3f81d0 /
DistrictCreated3f8210. Astrafindingownershipreadpath beforeprototype. No shipping
fix/integrationyet. CorrectCEreviewcheckout (f812) is
`Desktop/Codex/csc-gamecore-hotfix-20261106/ce-guidance-receipts-review` d8df47d;
develop-port/source atba06976 isolder, do notaccidentallybasefixthere.
No1.5closure: CE/mainintegration andseparatesupplierroute stillrequired.
Astraacceptanceaudit: BUYvsNOTBUYwasOURstrongerresearchtarget, notuser's
acceptancegate. Integratedcausalpaid-but-stuck→foundation qualifiesfootprint
workflow; preserveC160negativepromotionnecessity andDON'Tmanufacturea
differentEconomicbidtestmerelytoclaimnecessity. Updatedroadmapmustsaythis.
Report csc-ai-nuremberg-
acquisition-20261112.md. Existing Lua51 dependency root for offline checks:
`C:/Users/Shadow/Desktop/Codex/csc-adjacencies/test-deps` on PYTHONPATH.
Frida17.24.3: `C:/Users/Shadow/Desktop/Codex/csc-ce-ai-tooling-probe-20261028/dependencies`.

Henno requested preservation of the current game. The shared replay had already
closed normally at turn 204. Its endpoint autosave is now preserved byte-for-byte
as `Saves/Single/Henno_Preserved_Nuremberg_T204_20261112.Civ6Save`, with backup
`C:/Users/Shadow/Desktop/Codex/csc-ai-preserve-nuremberg-20261112/preserved-game.Civ6Save`
and `preservation.json`. All three SHA-256 hashes match:
`819d36af685d313d1a3d089bc0cf923991972b1a25aadd20547bdc55fcfcc39f`.
Do not delete either copy. This is a preserved rotating autosave, not a qualified
inactive-boundary checkpoint; do not silently substitute it for the verified
202 source in controlled replays.

**Latest: AI-C158 closes1.4 levels1–3, Astra-approved.** liverpool-adjacency-
full-01 vsviable-01 sameflatsource4603843…; nativeweak2571/adj3/+6144/result29251
→strong2497/adj4/+12288/result32096, request263/reservation55,34→55,33.
Full175 vsviable174completeNet+Cache;173commonrecordsexactequal;3unionchanges
owned2497/frontier2423 strongpromotions vsweak2571viablepromotion; arrayszero.
Bothclosedverified2turns/exit0/restoration. AI-C157negativeblankpromotion
controlHolySite2721/23425preserved. No premium/comparatornecessity or1.6claim.
Fullendpoint27savedonce inactivehuman0 SHA
2fa681ca4ac55a7aa4bb5e0b260a42c157a28ea179fd643f996c8d1d3ededf80,
endpoint-checkpoint.json in fullrun. Audit-adjacencychoice passessealedrepoJSON.
31offlineguards pass; priorriversealedJSONreproducesexactly. Noownedliveworker
orCivremains. **Next1.5** acceptedrequiredoutcomes paidQfootprint/nativecorrect-
cityownership/foundation PLUS separateSupplierpurchase/improvement. Review
existingbuyingfixtures/budget/quotes/required-buyerprototype beforeliveaction.
Closed6of10scopes:1.1/1.2/1.3/1.4/1.8/2.2. Stillopen1.5/1.6/1.7/2.1.

AI-C156 closes **1.3 levels1–3**, independently approved by Astra: matched
liverpool-river-full-01/control-01 both25→27 normalclosed. Shared source270fd8a…;
one exact river-rule model ablation makes2497 forecast4→3; mainownedoffer
RERANKS +12288 from2497 to2571, notfixed+48→+24. NativeQuarterwinner/request263/
reservationmoves2497(32096;input19808)→2571(35395;input23107). Eachpacket175Net+
175Cache;174commonkeysidenticalinputs/results/cache/eligibility; onlytwounion
differences. Otherarrayszero. CEdoesnottraceunbidcounterparts: zeroCSCdelta,
unknownrawnativescores. Actualfuturehosts2498full/2645control; conditional2571
remainsphysicalalternative. BothlaterStonehengequeue; NO1.4/1.6claim.
Sealedrepoauditcsc-ai-river-choice-20261111-audit.json and maintained
audit_river_choice.py. No liveownedworker/game remains. Currentitem **1.4**:
combinedadjacency preference must changechoice towardstrongsitevsweakeroption,
ordinarybands. Beforelaunch inspectexistingcandidatefacts/ranking forbounded
discriminatingcomparison. PreserveC151/C153/C156/C138-139/C065closures.

1.4 setup approved by Astra: common flatten2571plainsHills→plains removes
WindMillSELFhillpoint (MinRings0/Rings0), notbuildingeligibility; otherterrain
yield/nativeeffectscommonbotharms. Source liverpool-adjacency-source-01 now
closedverified0turns/SaveComplete/inactive25human0/restoration, SHA
460384303aca0195cdec133f4660522baffa14ae3c906a026e4fd8417605ac52.
Strong2497forecast4, weak2571forecast3; legalownedtargets/suppliercount1each.
Current liverpool-adjacency-control-01 sharedworker live: --liverpool-adjacency-arm
control removesONLYP4/c131073/Bakerspositiveowned+frontiersiteoffersaftertrim,
no scorewriter, negatives/otherprofiles/arrayskept. Stopifnativechoiceisnot
weakerQuarter2571; onlythenrunfullunchangedmainarmfromsamesource. Acceptance
strong-sitepromotionchangesweakQuarter→strongQuarter, NOT48vs24necessity.
No1.4closureyet. Pinnedtoolsunchangedwhileworkerlive. Report
csc-ai-combined-adjacency-choice-20261112.md.

Latest river work: 1.3 remains active. liverpool-source-inspection-01 rejected
raw rotating25 at actual27/AIobserver before facts; normal closure verified.
Replacement liverpool-paused-source-01 replayed exact22→25 and saved once through
shared helper, SHA72929ef428403116ad9b34ce7fcaa4133ed44aa572513c07c2678ab97930c9b4,
inactivehuman0; exit0/ownersabsent/preferences/packagesverified. AI-C155:
Base3=Flax2572underCC(nonviable),Wheat2498(viable),LondonMaize2496(viable).
River2edges→prospectiveWaterMill1,actualhost2571emptyowned/permitted/geometrytrue.
Astra auditedfacts+scope. New --early-save-liverpool and strictcheckpointloader
rejectrawdescriptors. Common one-Base derivative removesFlax2572+Wheat2498,
retainsMaize/rivers/CC/host, alloriginalsprevalidated. Inprogress run
liverpool-one-base-source-01 uses sharedcontroller; do not edit pinnedtools
untilterminal. Then matched25→27 full/control --liverpool-river-arm, exactriver
modelablation only2497, ordinary4/+48vs3/+24; requirefreshnativechangedchoice,
wholepacket/baselineaudit+Astravalidation. No1.3closureyet.

Henno authorized docs simplification: repo Markdown for status/roadmap/CSC
findings/evidence; generic engine chapters and AI-N findings in the separate
`civ6-ai` skill repo. AI Quartz publication is retired, public CSC site remains.
See the current maintenance doc and memory/feedback_ai_publishing.md.

User goal is Problems **1.1–1.8 and 2.1–2.2**, with demonstrable native
effects for each and Astra validation. Use the current handbook roadmap.
Nicopolis's owned-site deduction has a matched choice/request effect
(AI-C138). The integrated conservative frontier scan also reached CE
and changed the winning frontier site (AI-C139). The longer replay through
216 left plot 401 unowned and empty (AI-C140). The recovered budget
diagnostic recorded eleven native targeted attempts: positive Nicopolis
quotes but insufficient earmarked plot funds (AI-C141). Funds accumulated
and quotes changed; actual Treasury was not captured. N113 identifies
the ownership-only purchase-contract update predicate. Astra verified
the native ABI, savings arithmetic and exact stream/trace equality.
`nicopolis-purchase-budget-03` closed normally, restored original preferences
and retired exact packages. No game/controller remains owned by this work.
The zero-turn `frontier-discovery-three-saves-01` completed and closed normally.
It found 4/10/20 known-Base frontier pairs in Continents/Pangaea/Fractal, with
34 positive UI quotes, two working Base leads and zero existing mapped hosts.
No supplier-only lead was found. AI-C142 documents its scope. Gameplay quote
calls were unavailable; independent UI reads succeeded. UI CanStart was false
for all at the inactive observer boundary: do NOT treat it as native Economic
legality or discard every lead on that basis. Read caller/turn/overload first.
The exact zero-turn model survey found no +4 among 30 Fractal/Pangaea frontier
pairs: Szeged 1365 = +3 (Cotton 1P, river 1P, future 1G), Takamatsu 756 = +2.
Neither is a +4 site or Stage 2 Harbor chain. Raw CanHaveDistrict accepted
foreign unique districts. Preliminary run frontier-filter-two-saves-01 closed
normally with zero turns advanced: alternatives 94->42 and 60->26, no maximum
forecast changed. Final guards, ordering and direct-family refinements passed
8 helper / 10 scanner / 7 discovery checks and Astra review, after live staging.
AI-C143 scopes this. Future sites still allow growth/research; unknown static
metadata stays neutral. Host 1290 is Debrecen 524292 (3/4 specialty slots);
Szeged has 2/2. Loaded Quarters do not require specialty capacity.
Positive frontier offers now share the suppliedSite evaluator with owned
sites, +24 viable/+48 at+4, one frontier alternative per city/profile. They
require known owned Base and an actor-permitted host, plus an unambiguous
positive proposer quote. Missing/tied/cheaper other buyer stays neutral; no
Treasury veto. No long-lived quote cache. Main publisher logs committed offers
and bounded32 previous-version frontier receipts before counter reset.

Szeged control01 stopped before autoplay: six quotes, Debrecen524292 and
Szeged589829 both85; four others-1. Normal cleanup. This is qualification
failure, not native buying failure. UI city order does not prove native order.
N115/C145: PurchasePlotNode accepts player ownership; ReservePlotNode and
TryReservePlot require original purchase-city ownership. No automatic swap in
this path; do not generalize to every AI command. Current quote uniqueness is
NOT durable buyer binding. Debrecen owned1143 is+4, so do not force frontier
995(+3) as an inferior purchase fixture.

nicopolis-purchase-lineage-01 completed200->206, normal closure, no native
faults. All24purchase receipts=stream; remove2creationrecords+lineage fields
and they exactly equal C144's22 records. Selector identical. At203 city524295
created tree60686355/control60817429; contract4333 initialized for401 and
accepted in behavior log. 204/205 matched exact target pointer, revalidated
contract and originCity524295. Bank60.00390625/44.28515625 vs145 quote; funds
[0,0,0,bank]. Target401 remained unowned;398becameNicopolis-owned, causeunknown.
C146. C147 frontier counters:9staged,8attempts/writes/eligible reads,9cacheReads,
summedcitySelections2,siteWins0; no errors/omissions. Three p3 pairs: city393221
Bakers1011, city458758 Bakers/Tailors862. Native delivery only, not causalwin.

Next: explicit required-buyer prototype A/B under identical Szeged offer and
staged UI quote-screen bypass for that exact tuple. Diagnostic prototype now
implemented in project tool only (--prototype-buyer observe/restrict); source
CSC stays conservative. No native buyer mutation tested yet. Keep ordinary
quote/funds/commands. Bind selected Quarter/site to same
CheckForDistrict invocation (thread+CityBuild+frame) before tree/contractjoin;
replace/invalidate on every selector result, consume on tree installation.
Require fully revalidated contract and selected district/target before excluding
other-city positive quote at459169 (RAX=-1). Comparison A unrestricted vs B
restricted tests buyer constraint; later no-offer arm tests bid causality.
Synthetic mismatch/stale/unknown/disabled/capacity cases pass. Later CE typed API needs
contract-lifetime cancellation/reload binding; no upstream PR authorized.

Observe01 stopped0turns on UI queue getter mismatch; use UI
GetCurrentProductionTypeHash, Gameplay CurrentlyBuilding. Optional preflight
metadata now safe/unknown; core quote/bank/ownership checks stay mandatory.
Observe02 passed source85/719.7734 but stopped0turns on fingerprint: first
dam_site observer had already hooked3e0f3c. Both closed normally. New coordinated
guard requires selectorObserverVerified from successful original full16-byte
window verification, checks untouched3e0f37 call5bytes +3e0f29 XYinit14bytes,
then shares Frida's same interception point. Need live SAME-selection receipts
from both observers before launching restrict. Eight Python fixtures +Node
matrix pass; Astra reviewed source/ABI/scope.
Observe03 completed200->208, normal cleanup/faultnull. Selector10records and
purchase2records exactly equalstreams. Bothlisteners205district10/1360
(Neighborhood percitybuildlog), tree50135054/control50266128. TargetTailors1365
173875Q8 vswinner277389, no targetcontract. NOT an activeoffer loss: no publisher
logs/initializedCottonBase. Baselinefractalsource turn1 asserted seatproperties
nil; productionfailsclosedatlateunknownseats. AI-C148.
Gate01 stopped0turns, normalcleanup: bridgetrue/singleplayertrue/CEready1
enabled0/version0/fault0. Diagnostic tostring(Game:GetProperty()) threwbecause
nativezero-return; localassignmentfixed. Explicit --seed-source-seats nowpins
source/protocol/checkpoint/acknowledgedturn1command+reply, validatesALLsix
leaders/currentcontrollers/existingpropertiesBEFOREwrites, seedsonlynilfrom
archivedoriginalAI[1..5]/human0. Productionunchanged.11Python+Nodepass;
Astrareviewpassed. Newpreflightrequiresactiveversionedpacket/admittedpid/tag
andrecordsoptionalexacttargetreceipt beforeautoplay.
Observe04 completed200->208 normalcleanup/faultnull, bothstreamsexact.
All6preseednil, enabled1version1/448entries/targetstagedpreflight.9offers
8completedreceiptwindows8writes/eligiblecache,1citySelection,0siteWins.
Tailors1365=180019Q8 (+6144vsinactive173875), Neighborhoodunchanged277389.
No targetcontract/purchase/foundation; notisolatedablationotherpolicyactive.
Astraindependentlyverified. AI-C149. Do notforceSzegedbidtomanufacturepurchase.
Next naturallyfoundedNuremberg(201) frontier862vsowned788 at202; verifyID458758.
Hamburg393221 frontier1011vsownedalts. Newfrontier_discovery --compare-owned
Continentsonly stages3mainfiles, requiresactivepolicy200, plays202, readonly
surveyscorrectpurchase-cityownedemptyplots+allcityquotes862/1011.8tests pass.
Continentsownedcomparison01 completed200->202 normalcleanup. Nuremberg458758
founded201, owned788BakersprojectedMill3/maxfuture4 vsfrontier8621/2 at85Gold.
Hamburg393221frontier1011max2vsfree1085max2.1084max4coversSheep, notfully
policyqualified. Sevenallcityquoteseach862/1011complete, solepositiveintended
city; Germanbank942.6484375. No worthwhilepurchasefixture. Autosave202archived
comparison01/source-autosaves/source-202.Civ6Save SHA0a9aba59a79e82097abbc17071d62cd2b14ec7d22c2771f611b6e96896608e2c.
Futurecontrolledrelease788Astrareviewed,butqueuedbehindsequential1.1.

RESUMED GOAL finitelevels1mechanism,2causalchoice/action,3dynamicmainCSC;
qualificationlevel4outsidegoal. acceptance.md canonical. Astraapproved1.8scoped
weaksite(C138/C139)and2.2finiteprotection(C065) levels1-3COMPLETE. Active1.1
materialawarepromotion. Boston22candidateoldpulse10730wasgapderived; don'treuse.
Current24band6144<old10474gap;48bandonlyifmodelactuallyqualifies+4.

UsercurrentgameSAVEDturn3 BEFOREauthorizedclose: Henno_Preserved_20261111_5914d40a484a.
NativeSaveComplete+hashmatchedbackup verified Desktop/Codex/csc-ai-preserve-henno-game-20261111/checkpoint.json.
SHAda1b0a14957201601e9ac380d93a52f5f7cf70e749febe2ae177815bef1f82c5.
Civ/FireTunerclosed normally. No user'ssave removed.
Bostonmaterialsurvey01 stopped0turns, normalcleanup: oldsaveactivatedonlystock
GameCore despiteCEenabledmenu. Needdocumentedadd_fixture_carrier patternwithin
itsCSC09package, notjustrelabelheader. SurveyextensionnowaddsdiagnosticConfig
order11(afterCE10) PackageId09/DllPrefixCE_AI andidenticalf812DLLinCSCpackage.
Nativehash/pathguardretained. No gameplaypolicyororiginalroleinjection.
Bostonmaterialsurvey02 completed0turns normalexit+preferences/packagecleanup.
ActualmainmodelBoston721=adj3/+6144/pending0/Base1/riveredge1. Notactivepubproof.
Newboston_material_policy.py addsfixturep3rolemetadataonlyfromPINNEDscout:
searchresult22e69e2e... andarchivedscout4993fb5c...civicsrow3 excludeshumans,
checkpointinactivehuman0. Turn22/leaderTeddy/cityBoston/controller/property
conflictguardbeforemissing-onlywrite. All4mainAI+UIstaged, no nativepulse.
Controlremovesonlypositive(3,131073,36,721)AFTERcapacitytrim; otherarrayssame.
Prefixcallbackregisteredbeforepublisherreadsfullstatuschunks+versionreceipt,
physicalQuarter/queue/supplier. Manualinitial+terminalstrictready/enabled/fault0;
sourceinitialmatch1/delta6144/removalexpected andexactReceiptstaged0vs1required
beforeautoplay. Endpointrejectsdiag/mainpublisher/industryfailures.4Luahelper
checks+9surveychecks passed; Astrareviewfixesapplied. Useroriginalturn3save
remainsverified, bothcopiespreserved.
Bostonmaterialcontrol01/treatment01 bothTERMINAL22→33 verifiednormalcleanup.
Astraauditedexactone-pairablation:6144onlypacketdiff,60otherentriesretained,
physical13snapshotsidentical. Actual28795→34939,onewrite/eligiblecomparison,
0wins; bothCampus944purchase225. 1.1OPEN, deliveryonly. AI-C150/report.
720onlyfuturecustomerfootprint;Sugar720tradesfuture+1formaterial+1.
Base/SpecMustOwn1. Nextread6neighbors;Astraapprovescontrolledderivative
otheremptyrevealednativelyvalidSpecneighbor+explicitfixtureownershipifneeded,
samepreparedsavebotharms,requireactualmodel+4/+12288,neverraisebidtogap.
Geometry01terminal0turnsnormalcleanup:722unownedrevealedGrassMarshSugarvalid;
720GrassHillsSugarINVALID/Teavalid. Strongprepare01TERMINAL0turnsnormalcleanup,
SaveComplete/hashnativebackup bdcd0d5e9f77e494ef2e7467fa8ad3c29c0167260561bfca07401ebd241aedd1.
Exactfixtureedits722Bostonownership+Sugar;bankunchanged45;actualmain721
adj4/+12288/Base1Spec1/pending0,retainedfuturehost720. No buyingclaim.
Maintained--boston-preparedsamecheckpointbotharms;5helper+9discoveryPASS.
Strongcontrol01/treatment01 BOTH TERMINAL22→33/verifiednormalcleanup.
Astraapproves1.1levels1–3CLOSED ownedBase+SpecQuarterchoice/request.
Initialpacketdiffexact721+12288,otherarrays0/0/0/0;sample19623→31911;
v1onewrite/eligible/selection/WIN. Government79696→Bakers721124,
request22522/reservation721. QuarterNOTfounded/completed33;planreplaced
Preserve29. ControlGovernmentdestroyedCattle29;treatmentretainedunimproved.
C151. Not1.4:raw19623+6144=25767alreadybeatsGov96. Active1.2customer
contribution;reviewmeaningfulmarginalcasebeforepoint-ablationexpectednegative.
No controllerownednow. Neverclaimconstruction/acquisitionfromthiscase.
1.2archiveauditC137all15155districtrows/85freshchoices each:only8value-row
diffs Nuremberg+24, same788reservation; nohiddenchangedchoice. Fractal20
hostchangedpairsnoneQuarterwinnersinobserve04. AstrarecommendsMakwaP4/655369
2678 consumer206, oldBakers+24→48/Tailors-128→24, Neighbor892; rawgap/thresholdunknown.
Newhost_choice_policy.py read-onlyexistingCETraceReadfixedprefix(append-safe,
samegen/version,exactoffset/count,rawindices), 20pairs+nativeBestcityrecords.
ExplicitArmAFTERmainpreflight avoidsstartupfalsefault;strictafterarm;bound207
capturesMakwa206 NOT Diara207.5reader+9discovery+5BostonchecksPASS/Astrareview.
Host-choice-fractal-scout01 TERMINAL200→207/7turnsverifiednormalcleanup.
9BEGIN/ENDmarkersmatch;5445prefixrecordsfiltered281unique=136net136cache9best,
no failures. NativeCEprefixreader validated WITHOUTFrida/newhook/pulse.
Makwa2678initiallyvalidBaseFlax2603+TailorsSpecSilver2752/futurehosts2604,2677;
TailorsNOexistingHarbor/otherhost. First2pubs+12288/+6144;frompub3both-65536.
206Neighborhood2677wins228579;priorcache2678Bakers111521/Tailors111094.
2603Flaxcoords13,35=heldMistawasisEncampmentplan,production201/buildqueue202;
likelysupplylossbutNOendpointphysicalfacts, don'tstateexactclassifiercause.
Otherpositivecomparedcandidategaps>=150145;no1.2case. C152/report.
Nextearlyarchiveddecisionwindow withcurrentfactsATcomparison, notlargerbid.
No controllerownednow. AstraindependentlyvalidatedC152negative/counts/cleanup.
NextsourceAstraapproved: originalBostonworld22→24, earlyDelhi23Preserve145
vsBakers1061Base987 (Pokrovka22Preserve248;Washington23Bakers181at870 secondary).
PinnedscoutcivicsEXACT1..5 supportsall5originalAIrole migration; validateALL
players/configs/propertiesBEFOREnil-onlywrites, sameall5setupbothfuturearms.
P3-onlyoldrunsnotmatchingcontrols. CaptureCURRENTmodel/supplyatcomparison.
CURRENT sharedcontroller host-choice-early-scout-01 exec29643 original22→24.
Maintained--early-host-scout addsNOmapedits; expected6leadersfrompinned
scout03setup+ACK/turn8ancestor/discoveryload ancestry; all6checksBEFOREnil-only
rolewrites. HostTraceprefixreadsall5AIpublishedQuarterrows+nativewinners.
PassivefutureDistrict/Plotmetadata+RETAINED_OFFERbeforeCommitlogs supplies/
withoutfuturemodel/rules; joinversion/nativeCEbeforeclaimingdelivery.
3early+6reader+9discovery+5BostonPASS, actualancestorhashesPASS/Astrareview.
Earlyscout01TERMINAL22→24/2turnsverifiednormalcleanup/Astraaudited.
4prefixpairs599unique=297net297cache4best1pv. Allpacketdistrictentriesconsumed
uniquely145v1/152v2 reason0eligible1, noomissions; noStage2chains/summaryrows.
Delhi1061+48but23cache23659vsPreserve37221, notclose. BETTERWashington3/65536
Bakers870 source22noHost-32768, raw40267→7499. At23futureCommercial869 yields
adj3vswithoutfuture2/+6144, SAMEbase40267→46411winner+pv/request241/reserve870.
LaterstageCommerciallink, NOTGranary/S2Service. Noexistinghost; actualcause
new869eligibilitynotphysicallycaptured—doNOTinferpurchase/harvest.
Host-choice-early-without869-01 TERMINAL22→24/2turnsnormalverifiedcleanup:
sameall5source/telemetry, ONLYstagedscannerfutureHost869false forpid3/BAKERS
BEFOREcache. Ordinarymodelmayfindalternatives; inspectWHOLEpacket beforechoice.
4early+6readerchecksPASS. ASTRA APPROVES1.2LEVELS1–3 CLOSED atfutureCommercial869
eligibility/projection→QuarterTYPEatSAME870/request scope. FullBakers46411 vs
controlHolySite42385; bothrequest241/reserve56,11. ALL297rawNetinputsidentical;
v1all145net/cachematch;v2ONLY870delta6144vs-32768/cache46411vs7499.
OtherarraysEXPLICITzeroallowances/nominations/repairs/exclusionsmatching22/23/24.
Noomissions/faults;modules/source/surveyidentical;SCANNERdiffONLYguard,remove
guardgivesbyteequality. Derivedaudit host-choice-early-comparison-01/audit.json.
C153/STATUS/acceptanceupdated. NotmarginalGoldonly,notlocationrelocation,
NOTquarter/customerconstruction/Granary/Service. No game/controllerownednow.
ACTIVE1.3 river/Millgeometry→offer→changednativeQuarterchoice; reusecurrent
component/native datasets beforechoosingreplay. Preserve1.1/1.2/1.8/2.2closures.
River-london-full01TERMINALunchanged22→26/4turnsverifiednormalcleanup.
LondonP4/c65536/Bakers2495sourceadj4/+48 =BaseMaize2496+CC+futureCommercial2569
+prospectiveWaterMillRIVERcount3→amount1. Cache22=26984/23=25329. HolySite143
completes23;fresh24outsideoldendpoint. Astraapprovesbounded26observation FIRST,
noRivercontrolunlessusefulcomparison. RuleGATEScompanionlogsactiveNow/inPlan/
requiredMill; existingruleformatpreserved.4early+6reader+9discovery+5BostonPASS.
Astraaudit6prefixpairs/1251unique. Londonfresh24RND2566=53439 vsQuarter2495=25329;
later41021busyplanNOTfreshloss. NoRivercontroluseful. NaturalLiverpoolP4/131073
founded24/fresh25Bakers2497=37520(raw25232+12288);adj6Riveroff→5still48band.
RawBasecount3vsReadSuppliers2(Maize2496/Wheat2498). FrozenAdjCore countsbool
matchingplotsNOTquantity; exactthirdplotunreconciled. Astrarecommendscontrolled
one-countedVIABLEBaseLiverpool25fixture, preserveRiver/CC/futurehost2571,
commonsavedderivativebotharms andindependent4→3ordinarymodelqualification.
BEFOREprepare:reloadsourceclock/state/neighbors. Archivedowned-sessionAuto25
river-london-full01/source-autosaves/candidate-25.Civ6Save SHA
c598a84182c5c716e9f9626d4ece83ce77c89bc461d22d03d932cead03623b35;
originmtimewithinownedrun/header/bytesverified, SAVEDCLOCK/PREDECISIONUNVERIFIED.
Companioncandidate-25.jsonoriginproof. No mapeditsyet; no controllerownednow.
1.2closurecommitted4c08a42f. C154Londonnegative/report/STATUSupdated.
FirstCLIpreflightusedwrongprevioussurveyshape andstoppedBEFORElaunch/output;
correctrunusesowned-site-survey-all-customers-01. Inspecthandlebeforeanynextgame.
before1.1closure; unchangedchoicewouldretainonlydeliveryevidence.
No feature-offer ablation allowed in buyer A/B arms.

Read-only lineage hooks:3e10fd RDI CityBuild,RBX newtree,ESI rootTreeID;
55dc9f R15 initializedcontract,RSI executingtree,RBP player. Contract+110 ID,
+128 ownercontrol,+140 player,+178 XY. Tree+120 parent,+1b0control,+1c8ID.
Existing45918f R12 must exactly equal observed contract+178, then revalidate.
Control IDs are not city IDs. Do not call allocating GetMyCities as shortcut.
Astra independently validated ABI/code/tests/live counts/hashes/cleanup.
Unobserved tree can mean known contract but originCity=null. Cold-reload
contracts outside minimal trace. Source artifacts and proof hashes in report.
Five purchase fixture tests,8type tests,10grouped scanner checks,Node observer
including unknown/stale bindings pass. Current CE develop still2986a746 checked
13:16local. No game/controller remains owned. Goal remains open.
Evidence is `Desktop/Codex/csc-ai-problems-1-2-20261110`, especially
`nicopolis-original-durable-01`, `nicopolis-frontier-durable-01` and
`nicopolis-integrated-frontier-01`. The durable shared-controller
fixture is `project/tools/native_ai/late_placement/nicopolis_replay.py`.
The source-verified original run preserved an unverified turn-203
autosave as `purchase-lead-turn203.Civ6Save` with adjacent provenance.
Budget attempts 01 and 02 were interrupted during Shadow instability;
neither is a game-engine failure or completed test. The runner now
supports exact integrated recovery, immediate host-synced partial native
receipt journals and failure-path cleanup. Final streams matched all
121 purchase receipts and two selector receipts in the successful run.
Canonical findings and scope are in maintained Markdown and skill references, including frontier
uncertainty guards and the remaining owned-supply/purchase asymmetry.

## Earlier Bakers AI work — 8 November 2026

Active next tests **13.1, producer repair**, and **14.1, earlier chain
investment**. Supplier retention **2.2** needs an eligible threat and
alternative. Builder recruitment remains a **3.2** calibration problem
for a different fixture. `development-early-portfolio-200-01` closed
normally at 200 with all interior turns observed. Alexandria 69,
Melbourne 50, Charleston 38 and Townsville 19 actual active turns.
Alexandria's Quarter and Water Mill were pillaged at the saved boundary
with Pasture and Granary intact (**13.1**). Heidelberg's old Quarter
did not recur. Charleston's active chain has sole Maize at 2100 and
existing Dam at 2026. The read-only survey found both on river 273 and
no legal new Dam. Selector turn 204 recorded the invalid Dam score on
2100. It remained a working Farm at 206. See AI-C117 / AI-N106.
The Alexandria repair replay from 200 through 214 found ten false
Mill requirements, two advisory Mill wins at 263688 Q8 and no
observed Mill repair offer. Both district and Mill remained pillaged.
AI-N107 traces the native building gate and separate district location
and zone checks. AI-C118 records the live comparison. Follow the
Quarter legality and district tree admission from the same source.
The selector replay verified legal Quarter repair at 200. Twelve
checks were occupied. Aerodrome beat the positive Quarter score on
201 and 209 by 402096 and 1302348 Q8. Both repairs remained outstanding
at 214. The exact continuation found tree 67567670 at all 15 checks
through 228 and both repairs still outstanding at 229 (AI-C119).
The turn-214 UI queue reported legal repair and 22/30 Production.
District NetValue doubles its own value on a matching pillaged footprint,
before later aggregation (AI-N108). The exact threshold replay reproduced
both turn-201 scores and found the default −2559744 Q8 threshold. The
cached reservation had no live AI controller. Next verify a separate native
repair offer's owner, deduplication and expiry without replacing the
active district tree.
The exact separate-offer treatment `-01` failed before mutation on
the footprint lookup. `-02` used `City::Districts::GetDistrictAt` and
submitted Quarter request 4421 alongside Aerodrome 4422 on 201. The
repair decoded to an unexpectedly inflated value and FireTuner lost
its contexts at 202 (AI-C120). The menu recovery verified original
preferences and archived both temporary packages. `-03` stopped at 201
before a repair receipt and needed the same verified recovery. `-04`
decoded to 5645 but the scratch cleanup read faulted. The guard rejected
the repair and the controller closed cleanly. `-05` recorded native
plot 1445266 Q8, decoder and submit 1445120 Q8, then acceptance at
1528530 Q8 on 209 and controller release on 210. Quarter healthy at 214,
Water Mill still pillaged, no Storekeeper (AI-C121). Clean close.
Read-only `development-alexandria-water-mill-after-quarter-01` from
`-05`'s verified 214 save found the Mill eligible, stock request 4993
on 217, acceptance at 566288 Q8 on 219, repair on 220 and active
Storekeeper 221–228 (AI-C122). Clean close at 229. Packaged CE repair
admission on branch `codex/ce-district-repair-admission` at `e175f17`
and main CSC Lua reproduced the Quarter repair through 214, with one
admission, a duplicate rejection and zero candidates after repair
(AI-C123). The same-package Mill-only arm closed at 229 with active
Storekeeper 221–228 and zero CE faults. The active repair saved at 206
and reloaded through 214 retained request 4421. CE counted one
duplicate and zero new admissions. The Quarter recovered and the Mill
was still pillaged at 214 (AI-C124). The same-DLL empty candidate
control reached 214 with both repairs outstanding (AI-C123).
High-resolution performance measurement remains open.
Ancyra's turn-120 Wind Mill observer closed cleanly at 135. Walls
won both ordinary comparisons by 107675 and 236742 Q8. Ancyra ran
Walls and Line Infantry after Art Museum and still needed both
buildings. The paired Granary replay closed at 135 and lost to Walls
by 139132 and 298150 Q8, with identical Ancyra city-build and production
logs (AI-C125). The normal-start `development-integrated-repair-249-01`
used stage-12 CE and CSC and closed at 249. All eight censuses and
247 interior Service samples completed. The four exact active ranges
matched the earlier run, with Melbourne 132, Launceston 60,
Magdeburg 35 and Heidelberg 26. The Dam took Heidelberg's only
Maize after the same 24576 Q8 deduction. No CSC repair candidates
were published. Alexandria's Quarter was healthy at 240, with
the Mill pillaged and the Cattle still bare (AI-C126). The
`development-heidelberg-pre-dam-200-01` matched all 202 census
rows at turn 200 and verified the inactive source before the Dam
reservation for **2.2**. The exact `development-heidelberg-dam-sites-01`
control found the legal resource-free Farm 1169 on the same river
138 as sole Maize 1317. The t202 Maize score won at 461089 Q8
against 418427 Q8 cached on 1169, and the Maize was gone at 208
(AI-C127). `development-heidelberg-supplier-exclusion-01` matched
the t202 score and replaced only the Maize row threshold. Harbor
won at 457534 Q8 and used contract 4536 at 206. The alternative
Dam passed its live threshold but ranked below Harbor. Storekeeper
worked on 201–207 and the Maize Farm remained at 208 (AI-C128).
Follow the treatment save through 222 with the same packages and
no probe. Next evaluate a bounded CE joint-selection exclusion.
The frozen
ordinary-start development run `development-ordinary-exchange-249-01`
bought Melbourne's Mill on 113 and first confirmed Storekeeper on 114.
The closed turn-249 audit found Melbourne 132, Launceston 60,
Magdeburg 35 and Heidelberg 26 cumulative turns. Melbourne rebuilt
its Rice Farm and resumed on 242. Heidelberg's Dam replaced the
only Maize on 206 despite the exact 24,576 Q8 deduction. See AI-C107.
Heidelberg completed its multi-link chain on 178. At 150, Aigai's
only missing link was the unimproved Cattle. Its 14,336 Q8 bid reached
the scorer repeatedly while other improvement jobs held reservations.
The preserved turn-154 autosave loaded with the return player still
AI-controlled. The shared controller rejected the clock drift and
restored the session. The same-seed fresh run diverged. Its city at
the same site, Alexandria Troas, built the Pasture on 118 and had 35
confirmed active turns through 153. The guard skipped the 154 probe
because the Pasture already worked. The verified 105–120 trace
selected the Pasture in the first three open slots. Recruitment
failed on 109 despite two charged Builders. Builder 2359298 built
it on 118, and Storekeeper operated on 119. The 105 pause is the
only unsampled clock in the recovered diagnostic summary. See
AI-C111 and AI-N104. Aigai's divergent branch remains unresolved.
The shared Granary publisher now emits one preference per variant
when two working Mills share a customer. Offline packet fixture passed.
Under **14.1**, the verified turn-105 source has Melbourne's
working Granary and Rice Farm and an unbuilt Wind Mill with Machinery unlocked.
Use the same diagnostic Farm removal in both arms and first
measure the Mill's immediate exchange with the working Granary.
That forecast is measured in AI-C112. The archived prepared save
`233f30e7…` retains the Granary and bare Rice. Native valuation
already credits +1 Production and +1 Gold. The omitted Food is
about 18 points. Repeat `development-melbourne-opening-components-03`
priced the missing CSC effects at about 85 utility points with immediate
supply and Storekeeper, below the 121–281 Castle gap. Both diagnostics
reserved the Rice Farm on 106 and failed six recruitment checks. Builder
contract 1731 was submitted across six Australian cities with no later
logged event. The repeat started with one adjacent charged Builder and
closed cleanly at 112. The trace confirms Melbourne validated the
offer at 76,800 Q8 while Kōtoku-in occupied its queue, with no queue
comparison. See AI-C113/C114. Trace recruitment and cross-city queue
comparison separately before changing a bid.
`development-melbourne-builder-offers-01` closed cleanly at 116.
All six cities accepted the Rice offer and nine later queue passes
revalidated and refreshed it at 76,800 Q8. It lost every pass.
Adelaide's winner at 94,976 Q8 was Sydney's Farm Builder, still in
production on 115. Melbourne chose Campus on 114. Rice stayed bare.
AI-C115 records the queue evidence. The next replay observes the
nearby Builder's controller, processed flag and evaluator membership.
Recruitment run `-01` caught Builder 2752514 controlled elsewhere and
already processed at the first Rice check on 106, with no candidate
pool delivered. The probe faulted on a later unsuccessful callback's
null result slot. The controller closed cleanly and the fixed `-02`
replay captured all ten calls. Sydney used 2752514 for a Farm repair on
108, then Canberra built an Outback Station with it on 115. Melbourne
had no Builder candidate. See AI-C116. Astra concurs that Melbourne does not justify a higher
general Builder bid. Consider a matched alternative-site test for
Heidelberg's Dam and an earlier chain-opportunity census under 14.1.

CSC `dac8591` and
CE fork `abf5d58` reproduce Melbourne's Mill nomination, native
production and Storekeeper from the exact turn-125 save. The same
CE DLL with zero nominations retained Amphitheater. The 448-unit
Mill preference is an initial fixture calibration. AI-C093 carries
the evidence and scope.

In Trebizond, a one-shot Granary comparison changed the nomination
from Library. Native offer 3238 validated at 46,336 Q8, then the AI
bought it on turn 164. A turn-167 yield receipt verified +1 Granary
Food and +1 Mill Production and Gold. The later turn-178 census
found the Mill pillaged. Charleston received the ready-chain Maize
Farm bid on plot 2100 and became the third active Storekeeper
chain on 176–177. These are development replays. The short
turn-167 save timed out after the yield receipt and exited cleanly.
See handbook AI-C094–AI-C100 and AI-N102–AI-N103. In Trebizond's
component capture, the four Granary-owned exchange roots returned
zero. The clean CE replay applied 18 Food points and Library
kept the nomination. Native Production and Gold references
valued another 17.5 points each. CSC now rounds the immediate
exchange to 52. The combined replay applied 13,312 Q8 and Library
still won. The passive milestone watcher recorded both requested
censuses during autoplay. The next development run starts on turn
one with frozen coefficients and the existing Small Continents
seed. Leave the three preselected validation seeds in reserve.

The turn-100 normal-start development game established four Bakers
Quarters and no active Storekeeper. Alexandria Troas had only the
Pasture missing. It lost the open Pasture comparison by 5,888 Q8.
On its matched turn-112 checkpoint, the extra 6,144 Q8 changed the
new job and delivered Storekeeper on 119–121. CSC `a9a6741` and CE
`11fc033` reproduced that in a separate integrated replay. CE
advertises a 64-unit cap and CSC requests 56 for a ready chain with
its sole owned supplier missing, clamped to the carrier's limit.
See handbook AI-C084 through AI-C088. The fresh calibrated run and
Melbourne's missing Wind Mill are separate next checks. CE calibration
is on the fork's review branch `codex/ce-builder-bid-calibration`.

The main CSC publisher's automatic district protection and optional CE
Builder protection pass separate matched Boston replays on patched Steam
DX11. Current review branch `codex/ce-builder-protection` at `1b63d6a` uses
the ordinary improvement NetValue function and existing CE Runtime hooks.
Only the treatment enabled Builder protection. It kept the Cattle Pasture
and verified Storekeeper at 63 and 66. Already assigned work, direct
harvest routes, fresh-seed qualification and Workshop delivery remain open.
Stock recovery from Boston's archived turn-210 damage reached 234 with the
Pasture and Mill still down. The matched CE Wonder policy redirected the
Cattle reservation to Országház at another site. Both links were still
down at 222. Review branch `codex/ce-wonder-protection` at `60a5a68`
uses the coordinate-bearing building NetValue caller. Its ordinary caller
already doubles the computed repair score. Trace actual selection and
production separately.
In the stock contract replay from turn 234, Boston received and validated
Water Mill repair 5997. At turn 250 it refreshed to 639,408 Q8 and lost
to Encampment 5954 at 3,694,136 Q8. Cold reload of the archived t249
autosave reproduced both values, then stock queued the same Mill contract
on t252, finished it t253 and restored the actual building yields.
Pasture and Storekeeper stayed down. The isolated t66 Mill-only damage
test repaired through stock fallback after University, with working
Storekeeper at t72 and t75. Keep building recovery in wider validation.
Next trace admission and assignment for the missing Pasture, then verify
actual Service output after legal AI rebuilding.

Henno asked to make decision checkpoints and joined evidence the normal
way of running focused AI replays. Preserve fresh saves near a decision,
qualify the cold-load census, and link native trace, job, worker operation
and actual payout while retaining their original clocks and raw records.
The Pasture observer and controller autosave archive are the first
implementation. Improve this workflow proactively as missing links surface.
The corrected turn-66 supplier-only run reached 75. An occupied ordinary
job preceded the live Irrigation boost claim. Builder 2228225 harvested
Cattle 796 on turn 73. The exact turn-72 autosave was captured before the
claim and supplies the matched CE Builder-protection comparison.
The turn-72 CE comparison changed Farm scores to the ineligible floor
but both arms still lost Cattle to the same harvest. Starting at turn 69
reached the boost's selector and diverted the job. The treatment kept the
Cattle through turn 81 with no Pasture or Storekeeper. Camp won the
first two empty ordinary slots by 6,376 and 7,422 Q8. The matched
8,192 Q8 Pasture test kept protection in both arms. Treatment raised
29,056 to 37,248, admitted the Pasture, and verified its legal completion
and Storekeeper output at 75 and 78. Control still lacked both at 87.
The next reusable implementation can share the existing CE Builder
NetValue hook and add a scoped positive bid. Keep the test at actual
Service output. The CE review branch `codex/ce-builder-supplier-bids`
at `32e6edb` built with SHA `b769ff9a…` and passed 58 score and four
hook checks. The main CSC publisher replay reproduced recovery without
Frida. Native growth instance 16874 was active on Boston's exact
City Center recipient object 782 at 75 and 78.
The separate one-shot Clear Plot test rejected the exact turn-73
harvest while control lost Cattle. Boston claimed the plot for
Pasture at 78, built at 79, and verified Storekeeper at 81.
A reusable CE gate and other destructive routes remain open.
The no-edit Wonder-protected continuation reached turn 264 with
developable Cattle and functioning Granary, but a pillaged Mill
and no Pasture or Storekeeper. The queue log has no Mill request.
Pasture bidding requires the Mill. The final ten autosaves are
preserved in `ce-natural-supplier-followthrough-01/treatment/decision-saves`.
Trace the Mill's ordinary proposal and competing production at
an exact replay boundary before tuning simultaneous recovery.
The 258–264 read-only trace found the Mill eligible in all six
building comparisons. Military Academy index 27 won and its
contract 6344 refreshed to 746,032 Q8. The Mill's 685,413 Q8
at the fallback was a cached value. Boston ultimately used
Generic Offense for Modern Armor. Trace the effective Mill
operand and fallback queue alternatives next.
The exact 261–264 repeat measured the Mill's effective fallback
operand at 685,413 Q8 and Academy at 746,032. Project index 25
won at 1,428,800, then failed to start. The city skipped the
other categories and queued Modern Armor. See `AI-C079` and
`AI-N098`. The diagnostic bid arm uses a bounded 98,304 Q8
effective uplift and traces both native project rejection gates.
`development-smoke-01` loaded separate local CSC and CE from
ordinary setup, published for five original AIs each turn 1–8,
and logged all six expected interior Storekeeper turns. No active
Service existed in this early window. Use the strict clock audit.
The corrected `staged-03` owned-site publisher passed the normal-start
Continents pair (`development-placement-02` and its matched control).
Native changes from positive-only packets totaled 99. Ancyra reserved
(24,19), submitted Bakers contract 422 on 39 and queued it on 44 in
both arms. Treatment proposal 349 vs control 325 matches +6,144 Q8.
No major-AI Bakers choice change, completion or Service by 45.
Gameplay `CanProduce` is a stub, so the publisher uses the UI cache
read-only targets plus an authoritative gameplay plot check (AI-N099).
The Mill bid changed the default building winner and still lost to
unadvanceable project 25. The earlier comparison is threat review.
The isolated project-screen comparison now tests CanAdvance before
ranking without changing Mill values. A valid earlier contract may win.
Civic goal scoring is separate from the legal step. Use QueueNextCivic
at 418860, comparator 40de20 and row details in AI-N100 for Feudalism.
The CE harvest gate review branch `codex/ce-builder-harvest-gate`
at `4f6f235` built with SHA `74fe0149…` and passed 70 score/policy
and four hook-group checks. The main CSC publisher match reused
the turn-72 fixture without Frida. The native rejection and
subsequent Pasture and Storekeeper reproduced. Direct harvest
and non-harvest replacement are separate routes.
Use the [roadmap](../project/docs/civ6-ai/roadmap.md) and
[dated evidence](../project/docs/research/mods/csc-ai-bakers-natural-research-20261106.md)
for exact scope and next checks.

# Native target baseline — 6 November 2026

Steam 26407122 XP2 SHA `092abfbb…`, timestamp 1793649108, image 12976128.
Exact prior XP2 SHA `324c51e9…` remains an offline reference. All XP2 code,
hook RVAs and caller instructions match. The main DX11 executable has a new
hash, so qualify shared CE separately before any patched CE run. Isolated fork
topic `feature/ai-district-scores-xp2-november-hotfix` is the profile candidate.
Use `--hotfix-baseline` only for stock observation and keep old treatment
receipts on their original build. Its turn 1–2 replay matches the old stock
control exactly, with zero writes and verified restoration. Candidate
`e67b4a2` builds and passes 54 isolated checks. See the hotfix comparison report.

# High priority: native code maintainability — 5 November 2026

Follow the closest CE `develop` feature's hook/runtime conventions and C++
idioms, and label native addresses and offsets with their roles and evidence.
Check this separately from runtime correctness before a CE scope review or PR.
The C++ refactor at CE `ba06976` uses shared Runtime hooks and typed HKS. Its
late Lua entry passed the matched Online1–2 replay alongside the early API.
Evidence is under `Desktop/Codex/csc-ce-late-placement-20261105/run-03`.
See `feedback_ce_api_maintainability.md` and the CE contribution handoff.

# Latest AI result: late Quarter placement write — 5 November 2026

Henno authorized a late-write proof followed by corrections priced in native Q8.
The policy destination is main CSC `Civ Supply Chains/Lua_UI/AI`. The retired
placement-yield UI filter and its active registrations are removed. ModBuddy
imports the adjacency scanner and calibrated placement policy as libraries.
Preserve unrelated lens work.

The shared-controller evidence is under `Desktop/Codex/csc-late-placement-20261105`.
`run-02` proves a diagnostic late pulse switches Delhi's winner from Neighborhood
to Bakers and reaches native reservation and the Craftsmanship civic goal.
`run-04` applies the calibrated 4,398 Q8 deduction for false Wind hill credit
and Water recipient credits. Bakers falls from 104,621 to 100,223 Q8 and Delhi
submits the same requests as the control. The temporary package and preferences
were restored. Capture raw building inputs at aggregation entry: a raw pointer
can alias the mutated prerequisite vector. The existing CE development API is
an earlier boundary in the original trial. CE `ba06976` now provides a guarded
late entry. Recurring late correction needs current component evidence. Keep
Mill repair deferred.

Future customer forecasts require a qualifying adjacent district or credible
specific neighboring site. Existing, missing, and future customer buildings
have distinct readiness and cost. The live scanner reads current districts;
the offline Tailors review can price conditional future footprints. Record
new engine results and scoped CSC conclusions in the handbook.

# Earlier priority: CSC gameplay-to-forecast coverage —5 November2026

Henno explicitly defers the Mill repair issue: watch for comparable states in
longer ordinary test games, do not get stuck on dedicated reproduction. No
new game is authorized by this priority note. Current task maps which CSC
benefits the later native building uplift represents, misvalues, misses or has
not measured. Source22groups+4common/39hashesmatch, all88BM attachments/176
observations uniquely assigned. Maintain topics/csc/forecast-coverage.md and
ledger/forecast_coverage.json. Important: accepted-zero Services without child
calls are not proved unsupported. Improvement/customer/CityCenter-owned income
is outside producer-root scope. Preserve amenities/local exchanges, distinguish
false Mill alternatives/WonderGPP from missing material/tourism/grants. Population
sales, incoming materials, routes/staffing remain attribution priorities. No
new tuning, CE API, native hooks or runtime sessions in this mapping work.

# Current: combined Mill/building study completed —5 November2026

Native observation finished in run03, all game/Tuner owners closed normally,
153 preferences/autostartfalse verified; isolated study package retired by hash.
Human CSC/stock CE unchanged. Three fresh attempts total: run01 repair failure,
run02 same failure plus slash-path guard mismatch before hooks; run03 full
Online1→2 six-hook observation and clean-process exact2 reload. No CE/score
policy/API or upstream PR changes. No active native session; do not restart one
from stale working notes below.

20 Mill native payout/locality cases PASS; paired direct Quarter repair FAILS:
healthy Quarter/Wind, STEP1=1 but actual district Production0 through next turn
and exact reload. Retained failed oracle, overall driver exit1; observation
complete, not all contracts passed. Follow-up normal queued repair on exact
source1 also completes at4 but native payout remains0, healthy STEP1=1. Missing
human Craftsmanship explicitly granted; ordinary Production only, no hooks.
No pristine normal-pillage reproduction or fix yet. All3 follow-up exact-load
processes closed/restored; evidence Desktop/Codex/csc-mill-normal-repair-20261105.
Do not grant/recreate as an assumed fix.

361 complete pairs/28132 callbacks/0 faults; all19 buildings/88 roots per city,
modifier totals/148 district cells reconcile. Amenities dominate later buildings;
alternative Mill recipients and absent-Wonder GPP get false credit; material,
tourism/Service paths have missing consumers here. Raw district sums differ from
propagated construction vectors. Specialist/negative residual/hidden Service
structural income/CityCenter property consumers remain unattributed.

Report: project/docs/research/mods/csc-ai-mill-building-study-20261105.md.
Evidence: Desktop/Codex/csc-mill-building-study-20261105/run-03 and restoration.json.
Source checkpoint7c6f9bc pushed; final closeout includes driver guard/checkpoint
fixes and reconciled handbook. Preserve unrelated lens work. See session note.

# CE develop port: supported build and Online100 passed —5 November2026

Henno returned and resumed the approved plan. VS2022/MSVC14.44.35207 and SDK26100
are installed at C:/BuildTools/CE-v143, no reboot required. The manual desktop
launcher succeeded after automation-launched elevation was not visible. Do not
relaunch the installer. Both unchanged upstream develop2986a746 and API source
87f48fc build through the existing Release/x64 MSBuild/vcpkg setup, with144
upstream warnings/0errors and unchanged157 export contracts. No CE source fix or
alternate full-CE builder was needed. All36 native checks also PASS with MSVC;
prior24Lua/17harness/164controller offline checks remain valid.

Exact feature DLLb1090682…139b completed the shared-controller Online100 test:
101 matching plans/100 publications/27,775 complete trace records,62 increases
and13,746 deductions, all four trace families, zero native API faults. Off-context
1–2, exact saved6 reload facts, native exit0, all153 subscription preferences and
content pins verified. Test copies retired and both older dedicated development
packages restored by hash; human CSC and stock CE unchanged. No game/Tuner owner
remains. The isolated CSC copy included reviewed adjacency files, so this is
method qualification, not a controlled Mill/forecast/economic comparison.

PR9 is CLOSED; old a928 fork preserved. Feature branch is clean/pushed at
c2355d664 (README-only qualification/log-scope follow-ups; compiled inputs remain87f48fc).
NO replacement PR is authorized before scope review. Keep maintainability/comments
requirements in feedback_ce_api_maintainability.md and PR review preference below.
Evidence: Desktop/Codex/csc-ce-develop-port-20261105, session_ai_ce_develop_port_20261105.md,
project/docs/research/mods/csc-ce-develop-port-20261105.md. Earlier dated offline
holds and in-progress states below are historical, superseded by this closeout.

# Upstream PR review preference —5 November2026

Henno expected discussion BEFORE CE upstream submission; draftPR9 was opened
tooearly relative to that expectation. Prepare in fork and obtain explicit
approval for upstream creation/ready-for-review, including agreed API scope.
Read feedback_upstream_pr_review.md. PR9 was subsequently closed with Henno's
explicit authorization. No replacement PR or maintainer message is authorized
before scope review and approval.

# Latest native Water Mill gate —4 November2026

UserconfirmedWateronlyriverQuarter, Windanywhere. VanillaRequiresAdjacentRiver
checksCITYCENTER, notPrereqDistrict. MissingRiverprereqcanleavegrey; present
NoRiverexclusionhides. Existingtwoflagsservelegality+presentation; no gameplay
changesauthorized/performed. AI-N073/nativegate report, session_ai_river_access_flags_20261104.md.
Prior offline-only/noFireTunercontrol persists.

# Latest River Access audit —4 November2026

User asked recover flag logic, not change it. SQL Water requires River, excludes
NoRiver/Wind; Wind excludes Water but allowed onriver. Markers owncapturedscore0
+MustPurchase directsumexcluded; still indirectdepth/canonicalization effects.
No new gameplay/runtime actions. See session_ai_river_access_flags_20261104.md
and AI-C057/report. Prior offline-only constraint still applies.

# Latest local Mill repair —4 November2026

User confirmed each Mill bonus only in its own Quarter. Source implements
CITY scope + functioning local gate + Wind1/Water3 Boolean unit steps. Generic
encoding/policy weights unchanged; dormant legacy IDs kept, old roots removed.
Offline actual SQL/Lua checks; NO installation/game/attachment/save test. User
explicitly chose KEEP FIRETUNER OPEN, OFFLINE CHECKS ONLY. Do not launch/control
Civ or FireTuner, install, attach, or resume a game for this task. See
[session](session_ai_local_mill_steps_20261104.md) and AI-C056. Prior proposal
status and unresolved scope below are historical.

# Latest Mill simplification review —4 November2026

Both Mills share MAB-style phantom10bitforecast. Water differs by readiness
discounting and is separately canonicalized out of district sums, not immune.
All46currentbundledrules fitmax1/3/6;317actualLua countcases match bounded
representations. Recommend narrow Windone+1/Waterthree+1flags prototype before
new native hook; no production change or game performed. Smaller encoding still
does not fix skipped conditions. Current global Mill activation vs public local
wording unresolved; do not silently change scope. Read
`session_ai_adjacency_simplification_20261104.md`, new report and AI-C054/C055.

# Latest AI guide and Bakers attribution —4 November2026

Human reading surface is now curated `project/docs/civ6-ai/index.md` + `guide/`;
technical/evidence corpus behind `library.md`, default search guide-only. New
AI-C053 measured Mill encoding-bit phantom forecast dominates both weak Bakers
building sums. Read `session_ai_bakers_components_20261104.md` and the final report
before resuming. One archived80→81 observation closed normally, all settings/
content restored, no native owners. No score correction implemented or pending
game. Update the curated explanation as findings change, not only the reports.

- 4 November CE PARITY RESTORED / DRAFT PR9: currentv2runsinsidepackagedLua+completeCEfork, noPython/Fridapolicyworker. Online100run02 exit0,101exactLua/Pythonplans,73positive+14584negativewrites,29479complete4kindtraces/0nativefaults;12Qfound11complete(observationonly). Sameprocessoff1->2zeroreset+saved6reloadscannerfactsequal. All152entries149IDs/autostartfalse/contentrestored/noowners. NativeDLLd8081765, source17f7c75;CEdocshead a928eb8, openDRAFT Wild-W/CivilizationVI_CommunityExtension#9 (useragreedfork->prove->PR), no separate message. CSCcode600a71f alreadypushed/PagesPASS; finalcloseout follows verified source-catalog/build/push checks. Gameplaylessonab5524apushed. Firstfailedrun3 preserved; HKS511+Lua.log2047fixedbypublicconcat+chunking. TreatedAutoSave0100archived(notloaded/clockunreverified). StockCEAPIabsent;MSVC/RH/MP/Workshoproundtrip/generalCElifecycleuntested. No moregames/oldcampaignresumption. See session_ai_ce_parity_20261104.md and handbook AI-N072/AI-C052.

- 4 November WORKSHOP DELIVERY GATE: Further AI tuning HELD; Henno prefers CSC Lua/SQL +Community Extension dependency, no ownCSC DLL. NativeDLLs CAN loadfrommodpackages viaGameCoresPackageId/DllPrefix; separateinjector/manualcopyNOTinherent. Independentcarrieronlyexperiment: zero-writeOnline2;42captured+256writes Online6; sameprocessnewworld2reset; nativeexits0/prefscontentrestored. Driverpostassert1 reconciledoldlogs,no replay. CEproposednumericAPIobjectscompile/patchcheck,butNOTstockCE1.3/fullCEbuild/adopted. Existinggeneralcallbackunfinished; CEreadprobe/CEfrontend separate. See session_ai_workshop_delivery_20261104.md and handbook topics/native/workshop-delivery.md. Noexternalmaintainermessage/Workshopupload.

- 4 November NATIVE SCORE ANATOMY: [article](../project/docs/civ6-ai/topics/native/district-score-anatomy.md), [6questionreport](../project/docs/research/mods/civ6-district-cache-timing-and-purchases-20261104.md), [session](session_ai_native_score_components_20261104.md), AI-N066..069. Offlineonly. Alltypesx37inclfuture+frontier; normalperturnasyncanalysis vsfreetreeproposals/emptyqueueproduction. Laterbuildingvaluescity/type; exactDelhi/Majcomponentsunmeasured. NEWfirstprereq-depthheuristic earlyincome*(1+2d), notentirevalue; hiddenCSCprereqsmaymatter. Economicroutine/targetedplotbuysdifferentbudgets; actual2latecaselogsNotBuyinganything ->notprovedpurchases. Henno direction: understandallcomponents, supplementmissing/misestimatedCSC, preservelegitimatebenefits/avoiddoublecount beforefinalaggregatepenalties. No tuning/gamechanges.

- 4 November WEAK-SITE PENALTY TEST CLOSED100: [report](../project/docs/research/mods/csc-ai-placement-penalties-20261103.md), [session](session_ai_placement_penalties_20261103.md), AI-C050. V2gradedsub4:13881deductions/75additions/0nativeerrors;10promoted+4weak foundations/12complete, versus23weak previously(descriptive). Twoearlyunlistedrequests retainedoldvalues despite laternegativePV; Delhi/Majapahit stayedpositive thennativeforecastupliftwon. Next earliercandidatecoverage+finalaggregatepenalty, notjustlargerweight. Handoffadapterrepair afterrootprematurerequest; source80 exactscannerfacts recovered04Nov, partialintervalseparate, finalallownersabsent/prefsrestored. Current20policy/40host/9scanner/161controller+35Lua checksPASS. No extra games; oldcampaignpaused.15mincheck-ins persist.

- 3 November FULL-ADJACENCY +4 / ONLINE100 CLOSED: Fresh Bakers/Tailors policy includes all loaded adjacency and planned first Bakers Mill, caches geometry, refreshes per turn, skips founded city/types, promotes one best >=4 pair per original-AI city without banning other sites. Recovered after Shadow interruption5->autosave6; accepted scans1-100.52nativewrites/0errors/9Best returns;7promoted Bakers foundations and completions,23otherfoundations below4 in preceding scan;30total/26complete. No Tailors site qualified. Normal game+daemonexit0/preferences145IDs148entriesAutoStartfalse restored/original installed unchanged. See session_ai_adjacency_policy_20261103.md and handbook AI-C049/report. No matched-control causality or benefit claim; first-Mill building incentives next. Henno requests15-minute game check-ins with durable per-turn/command/native-window evidence. Allrepo commits/pushes authorized; newprivatehennogous/civ6-ai created. See session_repository_cleanup_20261103.md. Old tuning stays retired; broad historical campaign stays paused.

- 3 November QUARTZ PUBLISHING FIX / TESTING RESTORED: Henno noticed failed Pages jobs and requested documentation tests again. This supersedes the earlier skip-docs-QA preference. Roadmap deletion missed COR-006 affected_sources; remove that retired target, retain real reports. prepare.py now rejects uncatalogued correction targets before Quartz. Two retirement/publication regressions pass; hosted-profile build and verifier pass locally (241 pages,10861 links,0 errors/warnings). CI now runs focused tests/source preparation before dependency installation. Build/verify before publishing, and confirm Pages success after a publishing correction. See feedback_ai_publishing.md and session_ai_quartz_fix_20261103.md. No game or AI tuning changes.

- 3 November AI ROADMAP RESET: Henno requested complete removal of the stale roadmap. Deleted `project/docs/integrations/csc-ai-roadmap.md`; the sole current plan is `project/docs/civ6-ai/roadmap.md` ([site](https://hennogous.github.io/Henno-Mods/ai/roadmap)). Retain the confirmed objectives. Fresh sequence: offline site evaluator, bounded native incentives, decisive shared-controller contrasts, measured chain-development gaps, sustained benefit and release integration. Old weights/thresholds/assistance and historical sequencing are not defaults. See `session_ai_roadmap_reset_20261103.md`. Documentation only; no game or broad campaign started.

- 3 November NATIVE QUARTER CHOICE/CONSTRUCTION COMPLETE: Old CSC AI tuning archived/retired in `project/archive/ai-tuning-20261103/`; installed reset preserves all other bytes. Clean P5/Sydney trial: +342655 Q8 changes Neighborhood to Tailors at SAME preferred plot2272 (52,30); native request6527 waits for Bomber, is selected at boundary254 and completes physically at255. This proves choice/request delivery and treated native construction, not Quarter site relocation or economic quality. Shared controller now automatically acknowledges Natural Wonder and project-completion cinematics; default fix4264f8a passed the formerly blocked254. Normal exit0, preferences restored, source save/package/frozen inputs unchanged. No forced order/foundation/grants/queue clearing; new implementation imports no old tuning heuristics. See `session_csc_ai_native_choice_20261103.md`, `feedback_shared_controller_presentations.md` and `project/docs/research/mods/civ6-district-placement-choice-20261103.md`. Publish by commit/push without extra website QA (`feedback_ai_publishing.md`). Older broad optimization campaign remains paused.

- 3 November DISTRICT TYPE/SITE/INCENTIVES OFFLINE COMPLETE: User asked placement scoring/custom incentives then district TYPE choice and empire needs. OrdinaryGetBestDistrict jointly compares cachedtype+site pairs (up to37plots), no>0test; score includes timing/netbenefits/costs/futurebuildings/preferences. PositiveDistrictpref*1.5 beforelaterbuildingaggregation, negativeexclude. FullmaxalternativeSTATICadjacency deduction exceptAqueductmask04. Proved dynamicYieldSensitivities catch-up ownvsmetplayers ->bonus ->normalizedsitevalue; active strategy+housing/growth/coverage alsofeedscore. Winningdistrict stilltree/reservation/contractqueue/immediateCanZone beforeproduction. Nativeadjacency/customYields and type/yield/BooleanLua strategies supported; no ordinarynumericalperplotLua callback established; propertypreview!=consumer, privateyieldnotAI-only/inert. NativehookarbitraryF conceptualonly, no implementation.3111instructionbytes/24sourcefilesverified, independentreviewsPASS; REAsavedDBschema1recordexported/closed. No game/tuning/deployment; oldcampaign/failedobserverpaused. [Report](../project/docs/research/mods/civ6-district-choice-placement-and-incentives-20261103.md), [session](session_ai_district_placement_20261103.md).

- 3 November CSC FUTURE ECONOMY OFFLINE COMPLETE: User authorized material/customer forecast investigation after IZ. Native foresight partial: live per-building adjustments + explicitRH80/40 bridges usable beforetargetbuildingexists, but ordinaryHasBuilding requiresactualcustomer, PLAYER_IMPROVEMENTS unsupportedhypointerpreter, unknownrequirements SKIPPED/emptyALLtrue, +60Subjectonly/Ownernotcompiled. CurrentpopreturnsCITYCENTER/Luaactualstate distinctfromoldbuildingroots; nojointfuturechainmodelproved. Correctedoldplotiterator mapping: PLAYER_PLOT/SINGLE_PLOT share supplied+88once, notcityenumeration; directDistrict/ordinarynonplacementcontextsleave+88unset,fallbacknoeffect. SevennewREAcompleteparents/33recordbundle exported+closedopenfalsecleanupfalse;813instructionbytesverified/14sourcespinned; no game/deployment/tuning. [Report](../project/docs/research/mods/csc-future-economy-forecast-20261103.md), [session](session_ai_future_forecast_20261103.md). Olderbroadcampaignstayspaused; exactscore/benefit/followthroughremainunmeasured.

- 1 November IZ RUNTIME COMPLETE/CLOSED: User's follow-up go ahead authorized one bounded existing-save check. Two loads: first reader context error beforeAI/hooks, closed0; corrected run02 sharedcontroller250→253, nofreshworld/tuning/deployment/current632CSC diagnosticrebase/profileOFF. SixCalc Wdelta=max(0,FactoryENTRY) exactly, including missingWorkshopToulouse; FactoryRETURNadditionalvalue doesnotreachWwithinpass. NicomediaexistingFactorycompletednative252/physical253 thenQueue10 nestedBest11Lighthouse butNeighborhoodcontract6381actuallystarts. ToulousecontinuesFloodBarrier; Best139WindMill !=queue112. Noordinary0/0/newWorkshop/BuildBuilding observed; no persistentFactoryplan/benefit proof. Frozen904callbacks13pairs0errors/pending; nativeexit0/save+632installed+29pins+12depsunchanged/145IDs148prefsAutoStartfalse/ownersabsent independently21checks. ClosedDBcopied/e1a73e2d/integrityok. [Runtime report](../project/docs/research/mods/civ6-industrial-zone-decision-boundary-20261101.md), [session](session_ai_iz_architecture_20261101.md). Nextofflinequestion material/customer forecast !=BuildingPrereqs. Old broadcampaign stayspaused.

- 1 November IZ ARCHITECTURE OFFLINE (preceded runtime above): New user scope questions old tuning direction; investigate IZ→Workshop→Factory with REA, minimize games/shared controller only. No game/tuning/deployment during offlinephase. Current324c DLL loader+ASM proves prerequisite-delay forecasts, direct dependent-building value propagation Factory→Workshop/IZ, eligible next-item selection; no persistent Factory-rooted construction graph found in inspected ordinary city/tree/request route. District tree does coordinate multi-step preparation/research. Waiting limit5 exempts executing5, not five-turn completion. REA18records exported/closed;420 ASM instructions PE-checked; independent review. [Report](../project/docs/research/mods/civ6-industrial-zone-planning-architecture-20261101.md), [session](session_ai_iz_architecture_20261101.md). Broad old campaign remains paused; runtimefollowup separatelyscopedabove.

- 1 November REA SKILL+MCP INSTALLED BY USER REQUEST: Allofficialbundledskills=one reverse-engineer-anything(all8files/version49) now.codex/skills; matchingREA6.8.0 user-levelmcp_servers.rea registered in.codex/config.toml. ExistingportableNode24.22.1/Ghidra12.1.4/JDK25 reused,0runtimeclones,oldconfigbytes/settingspreserved. Nativeproviderstartup900s/hosttool1020s/startup120s/heap4GiB/outputschemaoff(all229tools). Actualstdioinitialize+toolslist+binary_sessiontargetfreePASS6.062s/Nodeexit0; Codexmcpgetrecognizesenabledrea. ActivechatcatalogmayrequireCodexrestart/reconnect; skillnextturn. H/rea-integration-20261101 receipts+PRIVATEconfigbackup(noGit/publish); KEEP H/rea-trial-20261030 runtime whileMCPpointsat it. No binary/game/nativeAI/goal/otherMCP changes; broadgoalstillPAUSED/nativebranchclosed. [Integration](../project/docs/research/mods/csc-ai-rea-trial-20261030.md). OlderNOTinstalled/noGlobal notesHISTORY.

- 1 November NATIVE PLACEMENT/WEIGHTS BRANCH CLOSED, NO ACTIVE GAME: Bothdiagnostics endedactual2(oneAIintervaleach), RootCLOSEDauditsPASS: v1342pins/global882774callbacks→freeze1029621; correctedv2345pins+53textarchives/local294437→freeze343344,0errors/0targetpairs/0hosteffects. Target131073absent; NO nativechoice/weightdelivery/efficacyclaim, NOweightschanged. Corrected100000costgateFAILED; NOthirdretry/capraise/autoNativegame. Exact619installed/raw145IDs148prefsAutoStartfalse restored; native+workerexit0/daemonretained/alloriginalexactowners+allCiv/Tunerabsent independentlyverified. RootH/native-quarter-placement-consumer-20261101/probe-v2/root-closed2-independent-audit.json. NativecoldUIcapturedA/P/version2/methods/noimport/manualinit nowactualPASS; notpositiveplannerbenefit. Canonicalnativeobserverpostprofile10/tools/tests28Py39Node15driverPASS; own/compRAWUNKNOWN, wrapperrawDIRECT/privatecappedbiasconditionalINFERENCE only. StaticrouteYields/customDistrictAdjacencies preplacement VERIFIED: DefaultYieldBias25=+25%, default-onlyprivate1.25/unit; conditionalfullcompetingstaticdeduction, DistrictsFavoredsignpositive1.5(300→900notstronger). ExactneighborCSCTypeTag/namedresource unsupportedtracedroute; material40notprovenlocalprospective, no universalzero. AstraSTOPbranch/consolidate; futureinstrumentationPREREQnative-sidefilterBEFOREJS, notaddressshuffle; offlineplannerchoice/dependencylossreview useful. Broadtoolgoal remainsPAUSED; currentexplicitnativeweightsscope findingsconsolidated. [Evidence table](../project/docs/research/mods/csc-native-quarter-placement-control-evidence-20261101.md). AllolderLIVE/startup/sourcefreeze labelsHISTORY.

- 1 November LENS NATIVE FADE v5 SOURCE READY: [lens session](session_quarter_lenses.md), [rendering evidence](../project/docs/integrations/csc-overlay-rendering-options.md). Native shader proof: Pressure quartic fade, Path none; 80% now actual wave RGBA204. Conveyor private FlowConveyorWaves Pressure layer; padded48-unit quad/glyphV1/6 shiftsforward16 across sharededge, stride8/5.6slat retains70/30. Defaulton, oldartfallback, cached/noLuaanimation. Full regressions/generator/action/nativecook+BLPchecksPASS; nativeappearance stillhumanQA/fullartbuild. Desktop/csc-conveyor-service-lenses-20261101/native-fade-evidence. No installed/game/console/settings/AI changes; other native scope below unchanged.

- 1 November NATIVE PLACEMENT CORRECTED POST BASELINE STARTUP: Desktop/Codex/csc-native-quarter-placement-20261101/active-run ->baseline-post-v2/run-01. Soleinvestment_native_pilot/exec9810, worker23564 birth134379927549826896, DX11Civ8720 birth134379927592646428; actualsource1loading/checks/0AI, daemon/readypacketpending.345pinsFROZEN/no source/install/otherconsole edits. RootGO7586fca7, prepared5d623592 after28Py+39postNode+15driver/LuaPASS; source1SHAcontrolthenfirst2costgate<=100000callbacks/0errors before<=40/firstuseful. ONEcorrectedattempt/no thirdretry/capraise/auto treatment. V1diagnosticCLOSED2(oneAI), Rootaudit342/619/raw145ID148prefsAutoStartfalse/all3ownersabsent/native0 PASS;882774callbacksfirst2/1029621freeze/0pairs/0hosteffects, notAIweightnonresponse. V1coldUIeagerfixactualnativePASS. Currentpostprofile10removesglobalNorm/bonus: wrapperraw+normalizedDIRECT; own/comprawUNKNOWN, normalizedDIRECT; privatecappedbiasINFERRED_CONDITIONAL only. Nativepostdelivery/choice stillUNOBSERVED. Broadgoal remainsPAUSED/currentexplicitnativeweights scopeonly. [Scope](../project/docs/research/mods/csc-native-quarter-placement-weights-20261101.md). OlderV1LIVE/source342labels HISTORY.

- 1 November NATIVE PLACEMENT BASELINE SOURCE1 VERIFIED / FIRST STEP RELEASED: Desktop/Codex/csc-native-quarter-placement-20261101/baseline/run-01 active-run/status authority. SoleSol investment_native_pilot/Tuner worker22492 birth134379911987142790, DX11Civ2588 birth134379912028661123, Frida daemon5884 birth134379913527175102. ALL342pins FROZEN/source+runtime+RH/deps; no source/installed edits/other nativeclient. Rootsource1PASS3404grid/12units/sixGold5/477DBtablesZEROchanges/roles/0hosteffects/nativecoldUIcaptures+v2allmethods/no manualinit. Ninehooksdisabled17.24.3/0errors/pending verified. Source1control6bd70d90 ACTUALLYreleasedsingle1->2; first2SHAcontrolpending before<=40/firstusefuldecision. Readlateractualclock; no score/weightbenefitclaimyet. Canonicalnamedobserverprofile21Py+18Node anddriver11PASS; sourceUIcoldfixnowactualnativeverified. Weights/RH/econunchanged/hostsolemutator; noSQLtreatment/autoextend/replay/newworld. Broadtoolgoal remainsPAUSED; currentexplicitnativeweights scopeonly. Normalclosure/exact619/rawprefs/ownerexit/independentaudit pending. [Scope](../project/docs/research/mods/csc-native-quarter-placement-weights-20261101.md). AllolderNOcurrentgame/preparing labelsbelowHISTORY.

- 1 November NATIVE PLACEMENT STATIC CONSUMER/WEIGHTS VERIFIED: District_Adjacencies/custom dynamicYields reach DistrictValue before native candidate cache. DefaultYieldBias25 is +25%, default-only privateunit1.25; actualaggregatebonus/duplication/fullalternative deduction/PV/finalselection need LIVE proof. Standardexactnamed/TypeTag-neighbor resource route unsupported; currentmaterial40 not verified candidate-local, no universal gameplayzero claim. H/native-quarter-placement-consumer-20261101/FINDINGS.md+observer-spec1895676f/evidence-index; Root9fingerprints+9math PASS. Hard40 unchanged-weight baseline PREPARING only, no nativeowner/GO/treatment; pending sharedobserver named-profile/overhead/ABI tests. Broadgoal staysPAUSED. [Scope](../project/docs/research/mods/csc-native-quarter-placement-weights-20261101.md).

- 1 November LENS CONVEYOR + SERVICE ICONS SOURCE READY: [lens session](session_quarter_lenses.md), [current docs](../project/docs/integrations/csc-quarter-lenses.md). Default v4 rectangular links width18/repeat16/scroll.10, existing yields/links unchanged; one exact check-mark notification icon per functional selected-Quarter customer in both views. Live notification benefit anchors/exact district subjects, no duplicated gates or persistent-grant inference. Full regressions/art generator/native isolated cook+BLP payload checks PASS; native visual QA pending full art rebuild/restart. Desktop/Codex/csc-conveyor-service-lenses-20261101. No installed/game/console/settings actions; other AI scope below unchanged.

- 1 November CURRENT USER SCOPE NATIVE QUARTER PLACEMENT+WEIGHTS: broad toolgoal PAUSED byhuman; laterhuman explicitly requests this scopedwork. NO currentgame/nativeowners. Latestcustomer-awareV2 COMPLETE/AUDITED150:60cities540pop56Q15Base2Both39producer2full vspriorselective56cities466pop53Q19Base4Both38producer3full. Oneassistedfull119+retainedobservations;5foundations/3paidtiles200=24own176sub,85late149unfounded/rightcensored. 50clearlynativeQ+1crosscitypaidmaterialoverlap; no blanketbenefitclaim. Rootfinalaudit745research/149intervals/0replayloadreset/619restore+145IDs148prefsAutoStartfalse/ownersabsent PASS; denseFALSE gap11..14/old16retained. SourceUIrepair+diagnostics AFTERclosure now UIf3196fce/Policy298b9cec, canonicalfocused55PASS0skip; freshnativecoldstart PENDING. Historical378pins verifyARCHIVES, notnewsource. Native sourceagent selective_host_pilot resumes H/native-quarter-placement-consumer-20261101 read-only trace; initialnativeDistrictValue52d500→adjacency25f570/25f890→dynamicYieldsDefaultValue path, exactweights/collectionsemanticsstillreviewing. PrivateDefault1/bias25 vsRHG0.66/bias16/P1/bias28; DON'Tassumebias25=25x. Rootweight-definitions.json readonlyactualDB. [Roadmap (historical)](https://github.com/hennogous/Henno-Mods/blob/819b67c/project/docs/integrations/csc-ai-roadmap.md), [scope](../project/docs/research/mods/csc-native-quarter-placement-weights-20261101.md). Noautoresumeoldarms/newgame/commit/push; newscopedNativecalibrationonlyafterconsumerproof. AllolderLIVE/current65labelsbelowHISTORY.

- 1 November CUSTOMER-AWARE V2 ACTUAL65 FIRSTELIGIBLE GATE PASS / CONTINUE150: RootH/driver/recovery15/root-first-candidate65-audit.json independently378pins/exact3liveidentities/old16exact0NEW/freshCoreUI65/allAI64/P0excluded. FirstnaturalSAMPLE P3city327684Bakers2638@60 Base-onlyreal4, estimatedcurrent2/projected4, GranaryCC2565/Engineeringselected; DIFFERENT fromactualFOUNDATION P3city196610Bakers2781@63. Actualtypedintent Base-only+4 boundMaizeFarm2707+ownedCC2855missingGranary/WindMillMachinerycurrentlyresearching; estimatedP3+G2=5 current/projected, NOTvalidatednativeunbuiltgetter. Physical65threeworkingBase2707/2856/2782,noSpec; QINCOMPLETE/open/noproducer/customer/benefit. Confirmed63nativelegal0%cost35positiveunchanged/queue+Goldsame;0tiles0own0sub/onefoundation. RootSHA1480d5d...first-v2-evidence-control ACTUALLYwritten, samefixed150/noextraordinarygateunlessfault. Same18732soleTuner/SAME9232/retired23972OSonly/oldcloseABSENT/378FROZEN. Nativefollowthrough+150audit/normalclosure/original6195backup+145ID148prefs/sourceeagerfixpromotion PENDING; fullBasic+RHgoalACTIVE/incomplete. Readlaterclock. [Pilot](../project/docs/research/mods/csc-ai-customer-aware-planner-v2-native-20261101.md).

- 1 November CUSTOMER-AWARE V2 CLOSED50 OBSERVATION / STILL LIVE150: fresh50=25AIcities7nativeQ3completeunpillaged3workingBase1Both0producers/customers0assistance; priorv1matched50=21cities10Q(7native+3assisted), native5complete2Base0Both, total4Base1Both,145Gold31own114sub. Same nativeQcount at50; no isolatedBONUS/efficacyclaim. NativeTailor3:65536:2563 consumedinitialMaizefootprint(notseparateBuilderharvestproof); Flax2636unimproved35→working50. RootsmallhashlinkedH/matched50-review.json; sampledsitereporterNOTexhaustivecensus. Astra saysunchanged150/firsteligiblegate; currentfutureexactpermission+selectedresearch limits admissionhorizon. After150 useexposuretochooseboundedearliersitereservation versuscustomerfollowthrough, notblindwidening. Same378frozen/sole18732/SAME9232/old23972OSonly; noextraqueries/edits/automation. BroadgoalACTIVE/incomplete. [Pilot](../project/docs/research/mods/csc-ai-customer-aware-planner-v2-native-20261101.md). Readlateractualclock.

- 1 November CUSTOMER-AWARE V2 ACTUAL25 REVIEW PASS / CONTINUE150: same recovery-live15 worker18732/Civ9232/old23972 OS-only; all378pinsFROZEN/oldparentcloseABSENT. Rootdeferral25audit verifies freshinactiveCoreUI25/9AIcities0Q/0spend0pending0NEWerrors/old16exact/120unique research1..24x5/orderedparentprefix primary48,research70,Builder55 EXACT. Onecheckpoint25 native/archive SHA35c776b6...; observers continuity VERIFIED, essentialplanner11..14 stillUNAVAILABLE. RootSHA079fc05a...ordinary25continuecontrol ACTUALLYwritten; firstnaturalELIGIBLEgate remains, no positiveeligiblecandidate yet. Natural P1/3/4/5declined; source generic mapping_unknown can encode failedfutureproducerprojection, exactnativeprereqsubcauseUNOBSERVED/notregistrybugproof. Astra offline periodic review requested; no extraqueries/midrunedits/newworld. Readlateractualclock; fullBasic+RHgoalACTIVE/incomplete. [Native report](../project/docs/research/mods/csc-ai-customer-aware-planner-v2-native-20261101.md).

- 1 November CUSTOMER-AWARE V2 SAME-WORLD ACTUAL16 VERIFIED: [native pilot](../project/docs/research/mods/csc-ai-customer-aware-planner-v2-native-20261101.md). Current Desktop active-run ->run-01/recovery-live15; sole Sol investment_native_pilot/Tuner18732 birth134379831094680915/exec86011, SAME DX11Civ9232 birth134379813076622059. Old23972 birth134379813034538320 OS-only; parent failure-attention-control MUSTSTAYABSENT. At15 actualUI179 A/P/V allnil despite ImportFiles; ONE reserved exactfrozenhelperinclude ->P1/V2; originalread structureddecline unreachableRice1531. No load/replay/reinstall/econresend/observerreset. RootrecoveryauditPASS+single15->16; Rootfirst16auditPASS378unchangedpins/threeexactliveidentities/freshCoreUI16inactive0/local0humantrue/allAIlastcycle15/P0nil/0cost0foundations0pending. NATURALAI15 P5source1457 structureddecline Base_capture_unverified,3declined+3nocustomerpath;0NEWerrors, historical16first11last14 retained EXACT. No positiveeligiblecandidate/benefitclaim;11..14essentialplannerevidenceUNAVAILABLE. RootSHA65a5b1ff...first-advance-control ACTUALLYcontinuefixed150 retainingfirstnaturalcandidate/ordinary25deferral gates; orderedobserverprefixcomparisonPENDINGscheduled25. ALL378source/runtime/RH/tests/helpers FROZEN; eagerUIstartupfix+36Lua51tests H-only until ALLownersabsent. Restoreonlyparent5backup/full619+prefs145IDs148entries after normalclosure. BroadBasic+RHthroughoutgamegoalACTIVE/incomplete/noautomation/commit/push. ReadLATERactualclock. Older actual2/oldworker labels HISTORY.

- 1 November CUSTOMER-AWARE V2 ACTUAL2 VERIFIED / LIVE: [native pilot](../project/docs/research/mods/csc-ai-customer-aware-planner-v2-native-20261101.md). Authority Desktop/Codex/csc-customer-aware-planner-v2-20261101/active-run.json ->run-01; sole Sol investment_native_pilot ownsTuner worker23972 birth134379813034538320 /DX11Civ9232 birth134379813076622059 /realexec61487. ALL363pins FROZEN (canonical/runtime/RH/tests/Hdriver/imports), no source/installed edits orothernativeclient/UI. RootprelaunchPASS619baseline/363pins; approvedcontract4485278f... currentpinsa2b09017..., onlycontractchangedafterreview. Exactinitial1loadedONCE f1d53f...; Rootsource1auditPASS3404grid/12units/all6Gold5/zeroecon/freshUI1/all477DBtablesONLY1BONUSdefinition+2attachmentsremoved, sameGranary3rows/R&F+GSnativecontrols/resourcepassNOTreplayed. Rootsource1-controlACTUALLYreleased1->2; RootfirstadvanceauditPASSactualCoreUI2inactive0remaining/local0/humantrue/3AIcities/0Q/all5AIlastcycle1/P0nil/zeroecon/0all5V2evidenceerrors/363pins. Rootfirst-advance-controlACTUALLYcontinue SAMEworker bounded150 withfirstnaturalcandidateRootgate ORonce-only25ordinarydeferralRootgate; latterMUSTcontinue sameworker ifapproved, notRuntimeError/handoff. NaturalV2binding/benefitstillUNOBSERVED/noeligiblepacket/candidates2. Drivercumerrorsfatalworldhold/noambiguousresend; no extraqueries/deepcaptures/hooks/newworld/replay. Temporary5delta scope4canonicalV2texts+unchangedGranaryappend; original619/prefs145IDs148entries restoreonlyTHISbackup afternormalendpointclose. No automation/commit/push. BroadBasic+RH throughoutgamegoalACTIVE/incomplete. ReadLATERactualartifacts, current2isnotforeverclock. Older no-native/preparation/approvedfalse/H-only labelsbelowHISTORY.

- 1 November CUSTOMER-AWARE V2 SOURCE PROMOTED / NATIVE PREP ONLY: [implementation](../project/docs/research/mods/csc-ai-customer-aware-planner-v2-20261101.md). Root exact7targets per H/customer-aware-planner-v2-20261101/promotion-manifest.json6b9cd95c...; canonical4 SQL368be981/Hostd1b02035/Policy07d8d491/UIfb9f6752,2tests+33KiB6casefixture. Canonical actualdefaults157PASS0skip +Root7 +477tableSQLscope (ONLY1BONUSprivate12definition+2attachmentsremoved). Publichelper native_probe_artifacts a4ee09fa +newportabletest2406cd05 promoted separately,15PASS0skip. FreshCIMnoCiv/Tuner/controllers beforepromotion; installed/prefs/RH/art untouched. V2explicitprivate SCREEN{version2}; nil/v1compatibleexceptdeclaredsharedBONUSremoval. CredibleBase+BothorrealP/G>=4 +exactS2/S3customerpath, boundidentity/materials/customerfresh; attachmentawarecurrent/projected separate. Astra boundedfutureclarification approvedHdesignSHA9300ddbe...: namedDBbuildingbranch ifunlocksowned/EXACTactiveTechCivic, noarbitraryfuturetree/dates; site-derivedfutureRiverAccess/NoRiver vsactualSQL, exclusions; newcustomerdistrictCURRENTexactlegality+capacity (inclQuarterifrequired) stillneeded. Rootcaught/fixedUIGetDistrictAtLocationGameplayonly/CoreInitialize/intentretarget/fulfilledreservationreuse; naturalcumulativeerrorcounters andfirstpacket/candidate snapshots cannotbefakedbyInspect. Sole investment_native_pilot preparingHdriver schema/gates, contractFALSE/noNativeGO. Fivefutureinstalldeltas=4replacements+unchangedGranaryappend; allgoal Basic+RH throughoutgame ACTIVE/incomplete. NextRoot exactdriverreview/newpins/source1/firstadvance/naturalV2gate; ordinaryno-candidate25 review SAMEworker, notRuntimeError/handoff. NO newgame/automation/commit/push. Oldpaired150pins now ARCHIVEscope afternewsourcechanges. Older H-only/f6bhash labelsbelowhistorical.

- 1 November CUSTOMER-PLANNER V2 OFFLINE PROGRESS: [native legality finding](../project/docs/research/mods/csc-native-future-customer-legality-20261101.md) verifies current DLL wrapper18001c380 reads3numericargs, virtualCities+58->363180->25a360 throughrecordedfactory/vtable. CanHaveDistrict isplotpotential/removal-permissibility, NOTfullcurrentCanProduce/unlock/capacity orpreservation. No fourthfutureflag; runtimecontrastsUNOBSERVED. NativeUIcapacitymethods foundinshippedCitySupport. SmallHpacket verified; noDB/DLLclones/nativeactions. Root11pureV2/SQL/11archivedattachmentcontrols PASS0skip; runtimewiring stillINPROGRESSbyselective_host_pilot inapprovedH-onlyphase. Canonicalguard0c6bccd/825bce2/UI38c0unchanged; noCivownerfoundOScheck, no sourcemodulepromotion/newgame/automation/commit. Rootrequestedexactcustomer/materialboundintent/foreignBaseguards andactual4failureacceptance. GoalBasic+RHthroughoutgameACTIVE/incomplete. Oldercompletedpaired150evidencebelowremainsauthoritative.

- 1 November PAIRED150 COMPLETE/AUDITED/CLOSED; NEXT CUSTOMER-AWARE V2 H-IMPLEMENTATION: currentDesktopstudy active-run statuscomplete/audited, noCiv/Tuner/controllers live. Rootindependent-candidate150-audit.json PASS368pins+archives BEFOREsubsequentsourcechanges,745uniqueresearch1..149AI1..5, parent44+child105 noReplay/noLoadhandoff,7saves25/45/50..150,619exactbaseline/raw145modIDs148entries/autostartfalse,0%finance+actualownerproof. Native0/new24928exec213700/retired23592exec421071historical40guard; originalCiv23932closed0. UI115114gapkept/denseFALSE/final150fresh. Finalcandidate56cities466pop53Q19Base4Both38S2producer3fullALLNATIVE; reference52cities411pop53Q19Base10Both38producer4full(2S2+2S3), plus2S3pairswithoutBase. Candidate195=81own114sub vs795300own495sub. Fourassisted3Bakers1Tailors allBase/Both/producerready but0customers/fullop: Kerma2165/Beja1862/Tokyo2052 noS2customergeometry; Choir2711 adjacentCC2710/noGranary; all4lackS3customergeometry. GranarytraitnativeKookeqota selected108/completed111elsewhere; Choir0proposals/Granaryabsent. TokyoWindMillrepairselect110/126, physicalrestore115/130, contractsCANCELLED111/127(notcleancompletion); materialsretained. Native49=32Bakers17Tailors, full3Bakers. ReportsH/candidate150-comparison.{md,json}; durableproject/docs/research/mods/csc-ai-paired-selective-chain-screen-results-20261101.md. Afteraudit/ownerabsence SOURCEONLYguardpromotedhost0c6bccd34a06fa24fbd39ae47eb1a04137104225c521677e08d37b7dc2a28dd1/Policy825bce2b9c791281c2a30d8700d2a2cb47aef20a23dae359753bdbe68b1a22a1/newtest4af9...,119canonical+ROOT21PASS; installed619unchanged. OLD368pins nowARCHIVEscope, neverassertnewsource==oldtestpins. Astra saysnextcustomer-awareBoth-or-realP+G>=4+credibleBase+exactS2/S3path; Bothnotwaivecustomer; removeCURRENTsharedallBONUSprivate12cuewrongindustry; keepcap/Granary/Builder/economicsfixed, no nativeplacementcalibrationprerequisite/DLLshipping. selective_host_pilot nowH-onlyimplementationatH/customer-aware-planner-v2-20261101/design.json+phase-contract.json approvedACTUALBYTES_SHA f6b42664f8ece892332437d99e0bd7313246cbd1c43dd409e0c22af4f6229209 (LFnormalized cba... differsWindowsCRLF; contractcorrected). NOcanonicalplannerpromotion/newnativegame/automation/commit/push yet. Rootroadmaptopupdated. FullBasic+RHthroughoutgamegoalACTIVE/incomplete; oldrunning/holds belowHISTORY.

- 1 November CANDIDATE SAME-WORLD ACTUAL46 VERIFIED / CONTINUE150: active-run nowcandidate/run-01/continue-live45; sole Tunerworker24928/realexec21370/SAME DX11Civ23932birth134379744672750015, old23592 OS-onlypassivehold. RootH/root-candidate-first46-audit.json PASS freshinactiveCoreUI46/all5AIlastcycle45/P0nil/prior4receiptsunchanged/145Gold31own114sub/4tiles/3confirmedfoundations/strictnewlogs0errors/all368pins; SHA-boundcontinue150written. Exactsource45parity+170primary/220research/338Builderprefix in-memory, NOload/reinstall/observerreset/replayedAI/tuningchange. Acceptedparent1..44 +child45..149=149intervals; newfirst46passed, nofurtherRootpermissionifhealthy. All368+361+349+340executedinputs FROZEN/exclusive24928. OLD23592failure-attention-control MUSTSTAYABSENT; newownerholdsoriginal6193filebackup+145modIDs148prefscleanup, canonicalnormalMenu/Exit onlyendpoint, oldworkerexit1historicalafterCivexits notcrash. Rootreview6tests andfixedpostclosedhandlepoll beforelaunch; allfuture ANYNEWerror worldhold. SourceguardH/screen-route-preflight-draft-20261101 has119checks/SCREENcachedfuturefilter+freshlatebenignrefusal+diagnostic, NOTPROMOTEDwhilealive (actualT40failedpredicateUNOBSERVED). No currentpolicyweightschanged. After150+allownersclosed auditacceptedparent+child745research/saves25,45,50..150/finance/0%/screen/physical+material+customer/S2andS2-or-S3fullsupply/paymentsunobserved/exactprefs619restoration. Comparematched50/75/100/125/150 referenceH/reference-matched-stage23.json; fullgoalBasic+RHwholegameACTIVE/incomplete. Olderpreservation/close-reloadproposalbelow HISTORY.

- 1 November CANDIDATE45 PRESERVED / SAME-LIVEWORLD CONTINUATION CHOSEN: Root H/root-candidate-preserved45-audit.json PASS exactoneSaveComplete/source45inactiveUI45/noAI, native+archiveSHA971527944f09fbea3b2bc30ade360b4f00941b4c62561731cc9251d5e3de0c86 (1522152bytes),361pinsunchanged/SAME23932birth134379744672750015+passive23592birth134379744630485310 LIVE. OLDfailure-attention-control MUSTREMAINABSENT. NOclose/fix/reloadnow: sole nativeagent preparing H-onlyunchanged-codeattachcontinuation45->150 withfirst46Rootgate, parent3filebackup/prefscleanuptransfer, newstrictlogepoch45 andANYNEWerrorstop; no observerreset/reinstall/econresend/AIreplay. GuardfixH-onlyfutureafterALLownersclosed. Preservation firsthelper18580exited1BEFOREsave on overlystrictprimarycomparison: newcanonicalbundle adds5AIgoldfields missingoldexport; allequalstrictfinancialwallets/allotherfields+170orderedprimaryevents+research/Builders EXACT, RootreadbackauditPASS. No worldchange; rawfailedhelperretained. Save-only22768/exec73102exit0, oneSave; no extraAI/nativecleanup. CurrentDesktopstudyactive-run pointerupdated; allold340+new349/361executedinputs frozen. Nextreviewcontinuation/approve/actual46gate thenresumeUNCHANGED150, no newworld/sourceoverlay. FullBasic+RHgoalACTIVE/incomplete, noautomation/commit/push. Priorclose/fix/reload proposalbelow HISTORY.

- 1 November CANDIDATE HELD45 / PRE-ECONOMIC ROUTE GUARD: currentcandidate/run-01 sameworker23592/native23932 creation134379744672750015/realexec42107 LIVE OS-only passivehold; oldfailure-attention-control.json MUSTremainABSENT until exact45preserved. Closed45freshCoreUI/19AIcities6Q/145Gold31own114sub/4tiles2foundations/current0pending0errors/all340pins ROOTverified H/root-candidate-held45-audit.json. HistoricalLua T40P4Acquire762assertRouteownership/reveal/rangechanged BEFOREscreenCommit/PENDING/grant/assignment/debit; laterlegit43/44P4buys90Gold16own74sub keptonce. Exactfailedroute/quoteUNOBSERVED;range4futurestep is hypothesisonly. Raw524218byteLua+40verifiedprefix/51090delta preservedH/candidate-held45-diagnosis (evidenceSHA/path); driverraisedBEFOREsavingbadLua delta so rawpreservedmanually noquery. NOcrash/restart/replay/close/extraAI. Sole nativeagent preparing H-onlycanonicalattach/3inactive45reads/full45facts+singlecheckpoint/noAI/detachhelper forROOTreview, thennormaloldownerclose+restore619/prefs, minimalguardselectionfixAFTERownersabsent, same45resume possible no newworld. Sourceagent H-onlystagedLua51repro/fix; ALL340canonical/imported/source/runtime frozenwhileownerslive. Candidate broader150comparisonincomplete; no midrunpolicy/weights changes. Astra nextmajorlever materialANDcustomer-aware native+assisted siting, notblanketBuilders;3readycustomerbuildinggaps noneGenghis, overlapgapsnotadditive;2extraS3pairswithoutBase notzero-benefit. WholeBasic+RHgoalACTIVE, noautomation/commit/push. Olderhealthycontinue150labelsbelow HISTORY.

- 1 November CANDIDATE ACTUAL2 ROOT VERIFIED / CONTINUE150: Desktop/Codex/csc-paired-selective-chain-screen-20261101/active-run.json now currentcandidate/run-01; sole investment_native_pilot worker23592/realexec42107/nativeDX11Civ23932 creation134379744672750015 LIVE exact verified. ROOTsource1 audit full3404grid/12units/Gold5all6/exact3additiveGranaryDBrows/619manifest/340pins/0econ/5screenactiveempty PASS; first1->2 freshCoreUI2/all5AIcycles1/P0cycleNIL/3AIcities+1originalhuman city/0Q/0econ/errors/pending/closedrequiredlogs PASS. BothSHA-boundcontrols written; healthy candidate authorized unchanged150 in<=5intervals, no further permission needed. ALL340executedinputs FROZEN/exclusiveTuner; Root artifacts+OS only, avoid transient metadata reads. source1 gatesH/root-candidate-{source1,first-advance}-audit.json; finalStage23 release andcap+directGranary package, benefitUNPROVEN. Accepted matchedreference50/75/100/125/150 combinedoperation0/0/2/2/4;strictS2 0/0/2/2/2; cost540/625/675/795/795. No automation/commit/push or extension. FullBasic+RHthroughoutgamegoalACTIVE/incomplete. Older candidateunapproved/preparation labels below HISTORY.

- 1 November CANDIDATE ROOT APPROVED / SOURCE1 HOLD STARTING: H/paired-selective-chain-screen-v1/root-candidate-prelaunch-review.json verifies all340 inputs, accepted reference150 provenance, exact source1 SHA, actual Stage3 TransactionId registry,27 independent bundled/Lua51 checks PASS. Root approved contract/protocol, reprepared pins e3157c8a994356fc089ebfbe20f21e65febed6014277971e154abb49090545b6 independently reverified. Driver43757f5b/phaseb3fce4cf/UI19fbf71b/Assistance65a4fb7d/Policy35303ca2/canonical writer unchanged. Sole investment_native_pilot authorized initial1 LOAD/HOLD only; source1 and first1->2 SHA-bound Root gates pending, NO candidate AI outcome yet. Exact619 baseline/3temporary AI deltas, initial3404grid/Gold/setup units parity and exactly3 additive directGranary DBrows required. All340 executed inputs FROZEN; no other native client or source/install edits. Candidate scope one open commitment + corrected suppliedS2-or-S3 release +directGenghisGranary; Both-only admission, no new Builder/weights. Goal Basic+RH full-game competence remains ACTIVE/incomplete. Storage cleanup verified ~97.4GiB freed and auto managed-session cleanup; no large archive clones. Older candidateFALSE/preparation labels below HISTORY.

- 1 November STAGE23 RELEASE IMPLEMENTED / CANDIDATE FINAL PREPARATION: canonicalAssistance65a4fb7dae2833b090aff54a424bd7d116b5b71657fb32803d20ce7690cdacd4/Policy35303ca2a36921154f54785e80ed1218d9deb67f6264e9fea7ae60be6a40c25f; newtest_selective_stage23.py.133bundled/Lua51checksPASS(98prior+8actualcase+27reporter), ROOT8independentPASS. CorrectsreleaseONLY: registryS3 SellerBuildingType/customerpair withfunctioningupstreamProducer+workingBase+ownedfunctioningQuarter/customer; noHarbor/BothforS3, flagscorroborationnotauthority; noS4improv. Admission/ranking/backend/cap/funding/turnprocessing byte-exact; nillegacydifferentialPASS. H/selective-chain-stage23-v1 verification/2Lua.diff/contract-draft/reference-stage23-at150; historicalS2count2 retained, combined4 includesBuhenpaid50ownGold+QaraqorumnativeTailorTemple. Canonicalwriter73checks+ROOT12inclrealWindowslocksPASS. NativeagentHcandidateprotocol/phasecapture/emptyqueueguard27PASS; candidatecontractFALSE/pinsSTALE waitingfreshstage23reprepareandROOTreview. Native/TunerALLABSENT, original619/145modIDs148entries/AutoStartfalse restored. Next: verifyfinalcandidateprovenance(initial1parent, completedresume150+Rootaudit), pinnewstage23test, freezeinputset, ROOTsource-onlylaunchGO theninitial1/first2 gates; no candidatehaslaunchedyet. GoalBasic+RHsustainedsupplychainsACTIVE/incomplete/noautomation/commit/push. Roadmaptopnowcurrentcandidate/matchedclocks; olderstaged/held/native labelsbelow HISTORY.

- 1 November REFERENCE150 CLOSED/AUDITED; S2-ONLY RELEASE CORRECTION: Acceptedfinal=Desktop/Codex/csc-paired-selective-chain-screen-20261101/reference/run-02/recovery-45-v2/finish-145/resume-150. ROOTfinalauditPASS before sourceedits:355/346/329pins+archives,745research149cohortintervals/checkpoints25..150/14legal0%foundations/econreserves+300site/rolling/cooldowns/raw145IDs148prefsAutoStartfalse/full619restored/allCiv+4660/7368/19096absent. Native0/final4660exec24862exit0; old19096exec11956exit1UIclock,7368exec81084exit1WinError5 retained. Original145->150activatedONCE, canonicalresume_activeexistingbudgetonly/no reload/no secondactivation. FinalUI150fresh, UI145144separate =>densepassFALSE. H/root-reference150-independent-audit.json snapshotatclosure; AFTER authorizedsharedsourceedits usearchivesnotcurrentoldpins! Final52AIcities53Q,795Gold=300own495sub/18tiles14foundations(10Bakers4Tailors). S2strictop2: nativeAmanitore1932+zero-costassistedChoir2711. BUT2ADDITIONALproductiveS3TailorTemplecontexts:Buhen1/458758/2165(has50ownGoldrouteplot2091turn86)andQaraqorum3/65536/2562(noassistance), workingBase+Textile+Tailor+Temple/Faithflag1. DoNOTclaimall795nooperatingreturns; thatonlyappliesS2metric. Stage2TailorscustomerHarbor/Lighthouse (1/20sitesadjHarbor,alreadybuiltLighthouse); S3separateMarket/Temple registry. Astra saysFIXRELEASE beforecandidate: supported suppliedS2ORmatchingS3 producer/customer, noHarbor/BothgateforS3, no improvisedS4; flagscorroborateonly. Sourceagentimplementingminimalregistrycorrection+realcases/legacy98tests; nativeagentOFFLINEHdriver11checks(initial1parent vsacceptedcompletion+audit, UIphaselaggedseparate). NOcandidateNativeGO/pinsuntilnewpolicyfinalhashes+ROOTreview. Keeponeopenlimit/directGenghisGranaryunchanged/no newweights. SharedwriterPROMOTED afterownerabsence:probe.py+controller.py+portabletest_json_publication+endpointfixture,73bundledchecksPASS/ROOT12inclrealWindowslocksPASS; sourcehashesreceiptH/shared-json-publication-promotion-20261101. Canonicalcontroltransport/finitebudgetsunchanged. Rootcurrentfinaldocs updated. BroadBasic+RHfullgamegoalACTIVE/incomplete; no automation/commit/push. OlderHELD145/ACTIVEbudget/sourcefreeze labelsbelow HISTORY.

- 1 November EXISTING145->150 OPERATION ACTIVE / STATUS PUBLICATION FAULT: sameCiv19776 birth134379685947812817; old19096 and finishowner7368 bothLIVE OS-only passiveholds, BOTHclosecontrolsMUSTstayabsent. Source145 independentROOTgatePASS720research/2207Builder/financial+physicalexact/old329+new346pins; singlecanonicalr.play150 ALREADYissued once. It stoppedmonitoring onWindowsWinError5 replacing live-status.json.tmp whileCore145ACTIVEremaining5/local-1/P0humanfalse (likelypublication reader collision), NOTnativecrash/AIreceiptfault. DO NOTSetTurns/SetActive/load/replay again. Nextsoleowner mustNativeSession.attachsamecreation, readactualphase, canonicalresume_active150 EXISTINGbudget ifactive target-turn==remaining<=5, orfinalizeonly ifalreadyinactive150. No source145parityafterlegitAIprogress. Keep346+old329frozen; NEWHwrapper neededresilientdiagnosticwrite (onlyI/O retry, optionalstatusfailuremustnotabortnative; criticalfilesstillfail). Nativeagentpreparingminimumresume/finalizeadapter forROOTreview; no newNativeactionauthorizedyet. Originalprefs145IDs148entriesAutoStartfalse+2file619backupcleanuptransfersnewowner. Rootoldactivecmd712/newactivecmd66 frozen; failureCore/primary/research/Builder145 retained. Existingcanonicalcheckpoint validatesCoreT/UI T-1inactivehuman0; source145UI144keptlagged/no fabricatedcompact. FinalfreshUI andfulldensepassseparate (145gapforcesdensefalse). AfterALLnative/workersclosedMUSTfixsharedprobe.write_json+controllerlive-statuspublication withfocusedsharing-locktests beforecandidate, andfinishprovenancesplit. Relevantdocs csc-native-test-controller.md updated. BroaderBasic+RHgoalACTIVE; candidateUNRUN. Older145sourceonly/running100 labels HISTORY.

- 1 November REFERENCE HELD145 / UI PUBLICATION LAG: same native19776 creation134379685947812817 and worker19096 realexec11956 LIVE; passive failure hold is OS-only/no implicit close. Core/receipt/physical145 versus PlotInfoUI144 caused strict capture mismatch; actual145 inactive/local0/humantrue/remaining0 x3, AIcycles144/P0nil/pendingerrorsnone,795Gold=300own495sub/18tiles14foundations. Lastcompletecompact140; raw145receipt/physical/UI144+primary145/research720/Builder preserved. ALL329pins+live deployedmanifest ROOTreverified unchanged. NO closecontrol/forcekill/reload/advance approved yet. Native is direct CHILD of oldworker; avoid forcekill. Astra endorses explicit retired-oldworker(OS-only)/new soleTunerowner via existingNativeSession.attach_pid and SAME nativeidentity, boundedreadonlyUIclockcatchup145 then EXACT5remainingto150. Originalprefs/deployment619 cleanup responsibility transfers to newowner; oldfinally on nativeexit onlylogs/OSinventory/rethrows, no nativecleanup/assets. Nativeagent preparing H-only finishadapter+tests for ROOTreview; no execution yet. DO NOT write old failure-attention-control.json close sentinel; no old sourcedits whileworker alive. H/root-held145-preflight.json verifies329+manifest/failureSHAeb8b2b7b5d0692012a3bb5ec447aeba8676567460e786d6763f44b113ea4e2aa. SharedUIreadiness helper promotion only after BOTHworkers/nativeclosed. No candidate launch. FullBasic+RH functioning-chain goal ACTIVE. Independent native repairSTART+sampledrepairedstate matches6/6 through105 (Flax2604turn99,Flax2489turn84,Maize2563turn83,Flax2860turn68,Rice1684turn96,Dyes1976turn102); no causal/treatment/continuousrepairclaim. H/root-repair-start-state-matches105.json +repair_corroboration.py tests5; transition16tests avoid replacement-as-repair and future-mapping hindsight. Older100/running labels below HISTORY.

- 1 November REFERENCE ACTUAL100 / SAME45 RECOVERY GATES DONE: current child Desktop/Codex/csc-paired-selective-chain-screen-20261101/reference/run-02/recovery-45-v2; exclusive investment_native_pilot worker19096/heldDX11Civ19776 creation134379685947812817/realexec11956 independently live. ALL329inputs FROZEN; source45+first46 ROOTaudits PASS, no earlier accepted AI replay. Continue unchanged150; candidate UNRUN/unapproved. Current10038AIcities/38Q,675Gold=242own433sub/16tiles12foundations. First operatingS2 chains: nativeTamar2/65536 Bakers1545 at80+85+90+95, workingRice1619/WindMill/adjGranary; observedGranaryFood1->2 andmillP1G1F1. AssistedGenghis3/131073 Bakers2711 customer appears90+95, millP0G0F1->P1G1F1/GranaryFood2. Sparse endpoints, not continuous uptime/isolated treatment/net benefit/payments. ALL5producertechs by75; TamarMachinery74->mill80, distinguish maturity from queuefailure. H/root-first-stage2-chains-confirmation.json +root-reference-outcomes-through095.json +reference-producer-readiness-through095.json;27offline reporter checks PASS. Acceptedbranch reporter preserves parent1..40+child45.. clocks/path/hash; no native queries. Earlier recovery45 worker22580/Civ10572 CLOSED0AI on Builder cachedexport; diagnosticcheckpoint45invalidated only, actual331prefix now matches. Financial45original UNOBSERVED; new warm45readback only, closed40prefix/noPENDING retained. Passivefailurehold preserves world until SHA-boundROOTclose, no timeout closes. Astra keepcandidate unchanged, compare transitions/eligiblebacklog/allinvestments. Post-closure driver must separate parentinitial1 from childfinal150 provenance beforecandidate. No active-source edits/automation/commit/push; broaderBasic+RHwholegamegoal ACTIVE/incomplete. Older pending gates/IDs below HISTORY.

- 1 November SAME45 RECOVERY ACTIVE / SOURCE+FIRST46 GATES PENDING: child=Desktop/Codex/csc-paired-selective-chain-screen-20261101/reference/run-02/recovery-45; sole investment_native_pilot reports worker22580/realexec32006/heldDX11Civ10572 creation134379675022134959. Single stableSource45 alias d91c0cd0208cd9dca5738182453c66ea01765bbb0b58bccd9d7fdb795acb7eb6 (1.5MB) loadACK; actualsource45parity/AIadvancement stillPENDING. ALL329inputs FROZEN/exclusiveTuner; drivere8ad807e/UI717a29db/physical8af6100d, contractreference-contract-recovery45 ROOTapproved/pinsSHA1ef664fce2cc6cbaa61e54d24c4debb14bb025e7897f5450d16d261d38340d25; no gameplaychange/candidate. Firstsource45ROOThashgate then45->46gate; EXACT105remainingto150/nooldAIreplay. Parent reachednative45/44intervals; lastcompletecompact40/full25, actual45GPphysical+primary/220research1..44/331Builderevents/178primaryevents preserved. UIgetterfailedGetBuildingLocation (UIcontextunavailable); normalnative9980exit0/worker13592exit1/exact619/raw145IDs148prefsAutoStartfalse/allownersabsent ROOTclosureauditPASS. UI nowuses suppliedGameplayb.plot; root30focusedtestsPASS (actual45fullobserverJSONroundtrip; inventoryordersemantic/eventhistoryordered; censusguard+out.turn bound45, unchangedfresh1guard). 45wallet/UI/ledger ORIGINALUNOBSERVED; childreadbacksNEW, require40closedreceiptprefix+noPENDING/errors+savedAIclocks44, notfakewalletparity. Knownphysical/world/Builder/nativeDBparity beforeAI; asymmetricloadconfoundexplicit. H/root-recovery45-{prelaunch-review,input-verification}.json +root-reference-run02-partial45-closure-audit.json. Actual40:8Q=4assisted(3Bakers1Tailors) allrawBoth vs4native(1Bakers3Tailors)2rawBase/0Both; workingBase2assisted1native/workingBoth1assisted.220Gold=60own160subsidy/6tiles/4foundations (differentcostsiteskept). CRITICALactualprimary45+DB all5haveNOproducertechunlock (Engineering/Machinery/Construction); missingproducersnotqueuefailureyet. H/reference-producer-unlocks-through045.json. Astra: keep150, separateplacement/producereligibility/customereligibility clocks, retainpreunlockcosts/Stage1benefit/unfinisheddenominators, no newweights. ReporterH/chain_screen_report.py +15fixtures ROOTPASS; root-reference-outcomes-through040.json acceptedcompleteclocksonly/censored/nopaymentclaims. Candidatefalse; afterclosedreference150 needs split parentinitial1DB vschildcompletion paths (currentcandidateprecondition assumesonefolder; fixonlyafterchildclosed). No automation/commit/push; wholeBasic+RHfullgamegoalACTIVE/incomplete. Older referenceCONTINUE1509980 labels below HISTORY; read childactualartifacts beforeactions.
- 1 November PAIRED RH REFERENCE ACTUAL2 VERIFIED / CONTINUE150: R=Desktop/Codex/csc-paired-selective-chain-screen-20261101/reference/run-02; sole investment_native_pilot worker13592/realexec70617/SAME DX11Civ9980 creation134379656605429208 live independently verified. Source1packet427c9784... ROOTaudit: full3404freshgrid/knownhistoricalworldsignature/12exactsetupunits/Gold5all6/0econ/0foundations/RH+GS/noDirectrows/noScreen,327pins+deployed2filemanifest exact,3inactive1human0samples; firstadvancepacket2f17323e... ROOTaudit actualinactive2x3/all5AIcycles1/P0cycleNIL/3AIcities/0Q/0econ/strictclosedlogsPASS. Both SHA-boundROOTcontrols written; now reference may continueUNCHANGEDto150 in<=5finite intervals. Source1/firstadvance gatesDONE, no furtherrootpermissionneeded forhealthyreference. Candidate remainsUNAPPROVED and mustwaitclosed/auditedref150. All327executedinputs FROZEN/exclusiveworkerTuner/no competingclient/UI/source/installchanges; rootreadsartifacts only. H/paired-selective-chain-screen-v1/root-reference-run02-{source1,first-advance}-audit.json. LIGHTnativefix ACCEPTEDactualsource1+advance: directglobal f314c67c replacesunsupportedrawget; ROOT21driver/capture/LIGHTchecksPASS. Prior zeroAIrun01 CLOSEDnormalnative0/worker1/exact619/raw145IDs148prefsAutoStartfalse/allownersabsent; rawfailure/archive preserved, noacceptedAI/econreplayed. H/root-reference-run01-zero-AI-audit.json qualified fullcensusunobserved. Readlateractual latest-boundary/compact/outcomes25 toreportprogress; dispatchnotprogress. No automation/newworld/commit/push. WholeBasic+RH throughout-game functioning-chain objective ACTIVE/incomplete; paired150 package notisolatedcausality/fullgoalproof. Next artifact-only score/comparison preparation whilehealthy, actual25/finance/materials/customer/real-yield inspection, thenfinal150 normalclosure/619exactprefs/ownersabsence+independentaudit beforecandidateROOTGO. No native reruns forreportererrors orambiguousresends.
- 1 November PAIRED RH REFERENCE RUN02 ACTIVE / SOURCE1 GATE PENDING: soleoperator investment_native_pilot; realexec70617/worker13592/Civ9980 DX11 creation134379656605429208. ROOTGO approved source1 load+hold ONLY; no AI yet, gameplaycontexts available/source-ready samples in progress. R=Desktop/Codex/csc-paired-selective-chain-screen-20261101/reference/run-02. H/paired-selective-chain-screen-v1/reference-contract-run02.json approved;327pins SHA31f2493074140629fbe392f3225fb9b96a9ef894ef7374165a86610f3536a43f FROZEN incl hostc7ba25b6/policy3b99881/observerf314c67c, driver956d2b8f; exclusiveworkerTuner/no competingclient/sourceedits. NextROOTreadactualsource1packet+3inactive1samples/knownworld12units5Gold/full3404grid/DB+noecon/runtime+currentowner; writeSHA-boundadvancecontrol ONLYthen first1->2packet/rootcontinue gate. CandidateUNAPPROVED. Run01 stopped0AI at new rawget nil Gameplayhelper in LIGHTobserver; native0/worker1 normalclosure/raw145IDs148prefsAutoStartfalse/exact619/allownersabsent/all327inputs ROOTauditPASS, fullcensus/GoldreceiptsUNOBSERVED. Archivedraw/pins retained. AfterclosureONLYobserverflagread changed to directglobal; sandbox rawget=nil/_G=nil fixtures; ROOT21 driver/capture/LIGHT checksPASS; no gameplay/control/host/economics change or newworld. H/root-reference-run01-zero-AI-audit.json +root-run02-repair-review.json +root-reference-run02-input-verification.json. No native rerun for reportererrors; this zero-AI setup correction has no acceptedAI/econ prefix to repeat. Heavyarchiveinputs hash/pathonly, twochangedLua archived57KB. No automation/commit/push; whole Basic+RH functioning-chain goalACTIVE. Readlateractualstate, older PREPARING/no-native labels below HISTORY.
- 1 November SELECTIVE SCREEN SOURCE IMPLEMENTED / NATIVE PREPARING: [protocol](../project/docs/research/mods/csc-ai-paired-selective-chain-screen-20261101.md). Canonical opt-in screen preserves nil legacy route; action-scoped one open assisted chain/original AI, credible Base/native mapping/fresh unowned quote, footprints, structural Stage2 producer+actual customer release, damage maintenance, failed-sunk history/rehabilitation. Existing registries and direct building/district replacements; no new weights/orders/Builder policy.98 canonical focused checks PASS; ROOT35 Lua51 independent PASS+exact legacy reconstruction/differential economic receipts. Root exposed malformed saved record `{bad={}}` permitting assignment; FIXED before player filtering, actual reproduction now FALSE/0assignments; pending financial reconciliation independent. Final host c7ba25b68069a8ba3543203da921208729890c6be978fe0896d28f495652a75a/policy3b99881d.../testf2d95c2c...; H/selective-chain-screen-v1/{verification,root-source-review}. Nativeagent preparing common RHsource1->150 paired reference nil/no directSQL vs candidate screen+verified direct Genghis Granary trait preference. ROOT3 LIGHT observer checks PASS, no perturn geometry/automatic deepcensus; lean physical/UI readers and driver still pending review. H/paired-selective-chain-screen-v1/{protocol,source1-provenance,root-prelaunch-review}; native_GO=false. Fresh root privileged Civ/FireTuner inventory EMPTY. Sole native operator investment_native_pilot; source agent completed. No native launch/install changes/automation/commit/push. Storage heavy inputs hash/path only. Broad fullgame Basic+RH functioning-chain goal ACTIVE;150jointpackage screen cannot complete it. Next: finish/review driver+capture fixtures/pins, explicit ROOTGO, source1 and1->2 gates; compare absolute benefit AND investment/unfinished obligations/military/econ/nonCSCGranary tradeoffs. Older source09f251/120906 references HISTORY; prior direct131 result remains qualified below.
- 1 November DIRECT GRANARY CLOSED131 / INTEGRATED SCREEN PREPARING: [result](../project/docs/research/mods/csc-ai-granary-direct-priority-20261101.md).21acceptedAI/no restart;339+8pins/619/raw145IDs148prefs/AutoStartfalse/exactownersabsent ROOTauditPASS;315text+24heavyreferencehashesverified.20/20GetBestGranarypref1 vsold0;2nativeGranarywinners exact2x. TargetQaraqotoKnight→Market→Campus→PikeShot107/125; Granary/Bakeryunbuilt, Both+Millretainedall21. TargetproductionCSVexactequalqualifiedacceptedcontrol. WiderChoirGranary18/32native117interruptedWalls/Musketman/resumed51.4/32native127/completed; Bakery51.5/80stillunbuilt131. ControlNOGranaryproduction; directONEGranary/11cities withFood2vsDBbase1; extra1consistentCSC, currentofftargetBase/pillage/reciprocal/growthUNOBSERVED. New143StorekeeperconsistenteligibilitynotcontinuousService/paymentproof. Wallsdelayed1turn+differentmilitaryallocation; netbenefitunproven. Astra: mechanicallyvalidatedEXPERIMENTALlever, no weightraise/forcedtarget; nextSMALLpairedRHsource1→150 directtrait+unchangedlocal40+selectivecap1credibleBase/footprints/backend; all-chain/absolutebenefit+perinvestment+tradeoffs. SourceagentownsoptinCSC_AI_SELECTIVE_SCREEN_V1={version=1}/defaultnillegacy/failclosedmissingafterrecords; nativeagentpairedcontroller/lightcapturePREPAREONLY/noGO. ProperRHsource1f1d53f7a...708653bytes/existingnativealias/0AI0cities12units5Goldall6/historicalfullgridUNOBSERVED; freshpairedinitialfullcensusrequired. No nativeactive/automation/commit; broadBasic+RHwholegamegoalACTIVE. Olderactive24108labelsHISTORY.

- 31 October GRANARY STRATEGY ROUTE CLOSED113 / DIRECT ROUTE NEXT: [report](../project/docs/research/mods/csc-ai-granary-priority-20261031.md). Run03normal0/3acceptedAI/113;342+8pins/full619/raw145IDs148entries/AutoStartfalse/exactownersabsent ROOTauditPASS. Callback19/true3/error0+Following110 buttwoKNOWNlaterGetBestBuildingprefs0 (queue112,threat113),4cleanpairs. Granary0/11cities, Both+Millretained/noincrementalreturns/895receiptsunchanged. FullEXPORTEDCore113equalpriorworkadmission113, nothidden/RNG/neutralityproof. Astra+rootexact324c: StartStrategy538fb0NOBuildingsdispatch (Districtsyes), scopedsubscriptionsnoalternative; CityPlannerInitialize4b4250directtraitBuildingsroutefeedsobservedvector, Deserialize4afde0rebuildsonload/nooverwrite. NativeAiLists.LeaderTypeexpectsTRAIT, verifiedGenghisabilityTRAIT_LEADER_GENGHIS_KHAN_ABILITY. NEXTdirectpersistent+1+existinglocal40, explicitlyNOTconditional/playerlocal; originalAI/traitshare/offtargetchecks, actualpositiverequired beforeefficacy<=131/completion+3later. Solsourceagentpreparesgranary_direct_priority_v1 SQL+fixtures; nativeagentPREPAREONLYnew3filestage/driver, NOnewGO/native. Prior0AIstartup-epoch+111wholeledgerdriverfaultsfixed/archived; exactfiveclocksseparatefinance. BroadBasic+RHwholegamegoalACTIVE, noautomation/commit. Olderactive20268labelsHISTORY.

- 31 October CONDITIONAL GRANARY PARTIALS CLOSED / REPAIR PREPARING: [report](../project/docs/research/mods/csc-ai-granary-priority-20261031.md). Run01zeroAIstartup-logepochfault, actualregistration+eligibleInspect; Run02actualinactive111/1AIthenoverbroadwholeledgerguard: ONLYTURN1..5 109→110normal, allotherledger/financeexact. NativecallbackAI3true+Following110observed; solethreatGetBestBuildingpref0/cache327411/Market663706, orderrelativeadoptionunknown, positiveinputNOTproven. Bothclosednormalnative0, full619/raw145IDs148entries/AutoStartfalse/exactownersabsent ROOTaudits337and338+8pins. Astra: onecorrectedsource110repeat, not111saveparity; actual110/111+completion/withdrawalfixtures, explicitclockvsfinancialdomains; post-Followingevaldeliverybeforeefficacy, bounded113undelivered/unobserved distinctions, then<=131/completion+3subsequent ifpositive. NoGO/newnativeyet, oldarmsseparate/no splicing; broadBasic+RHfullgamechaingoalACTIVE. AllolderactivePIDlabelsHISTORY.

- 31 October GRANARY LIVE DECISION CLOSED112: [result](../project/docs/research/mods/csc-ai-granary-decision-20261031.md). Source110repeatmechanismarmstoppedafter2AI/3cleanpairs/errors0: actualnestedQueueNextBuildGranarypref0/cache423625 vsbestbuildingMarket9/output901448; actualqueueKnight0/110/6turns. Threatreviewcall111pref0/cache327411/Market663706 separatelymapped3ea150. No treatment/private40causality/cachefreshness/neutralityclaim. SamecachedpositiveGranary847250stillbelowMarket901448, notguaranteedimmediateswitch. All323static+8runtimepins/current619/source/raw145IDs148prefsAutoStartfalse/native+worker+daemonexit0/freshownersabsent ROOTauditPASS. Frozenpending0beforeMenu/noexplicitdetach; automaticprocess-terminatedcallback~0.185sbeforeheldabsencequalificationretained. Astra/root NEXTconditionalGranaryFavored+1/private40unchanged, originalAIworkingBase+Mill+adjownedmissingGranary gate; player3scopebutplayerwideGranarybias/offtargetstartsmeasured. Bounded110→131/earliercompletion+3subsequentobservations; existingqualifiedcontroldescriptiveonly, nolongcontrolrerun/noautoescalation. SelectiveagentpayloadSQLLua+fixtures andarchive-reusepromotion PREPARING; nativepilotdriver/4existingAIdeltaoverlayprotocol PREPARINGONLY/no newGO. AllCivclosed/noautomation; broadBasic+RHsustainedchainsgoalACTIVE. Olderactive25408labelsHISTORY.

- 31 October GRANARY DECISION PROBE ACTIVE110: Desktop/Codex/csc-native-granary-decision-20261031/run-01; soleSol investment_native_pilot worker24568/heldDX11Civ25408 creation134379554023943980/Frida daemon23688. Source11062e623f/Coreexact/current619/323frozenpins/Granaryindex3hash+catalog156/2entryfingerprints/module324c validated. DisabledattachmentcriticalUI+GP+persistentreceipts/Coreequal; private40/legal32/workingBoth+Mill. Rootpacket65fb92a9 independentlyverified andhashboundobserve_decisioncontrolwritten. Startonce/max3AI113/earlierusefulGranarysign-cache-caller-winner+queue stop; separate repeatedmechanismarm, NOTold131resume/neutrality/efficacyproof. Review-only/noassistanceactions, nogrants/orders/newworld. AllimportedsourceSQLLua/tests/helper/driver/dependenciesFROZEN/exclusiveworkerTuner, NOothernativeclient/source/installchanges. Typedreadonlyretryf32... sourcecheckspass, sessionguardsunchanged. Sourcehelpertext<=1MiB/hashheavy avoidsarchivebuildup. WholeBasic+RHsustainedchainsgoalACTIVE; noautomation. OlderallCivclosed/preparinglabelsHISTORY.

- 31 October INVESTMENT CLOSED131 / DECISION LEVER NEXT: [report](../project/docs/research/mods/csc-ai-investment-pilot-20261031.md). Accepted21intervals110→131 withqualified121recovery; Both+Millretained/Granarylegal0of32private40unbuilt/Bakeryunbuilt/MarketpresentGold2Food0. ChoicesKnight→Market→Campus→PikeShot; partialAI131tailBuilderselectionNOTaccepted132. PrediscoveryRuntimeErrorstop; normalnative4152exit0/worker22420exit1,304pins/current619/source/raw145IDs148prefsAutoStartfalse/exactallownersabsent ROOTauditPASS. No reloadtofill135. Sharedtypedreadonlydiscoveryretryrepair91Python35LuaPASS/root6checksPASS; transport/guardsunchanged. StaticCheckForUnitOrBuilding3e1580→GetBestBuilding3e4710→treeprovesproactiveprefroute, notruntimeGranaryeffect. RHauthorsGranarypositives, actualaggregateunknown. Astra: FIRSTonebounded<=3AIintervalfixedGranarypref/cache/winner/caller+physicalread; noeval=>stop, positive=>rejectredundant+1, noautomaticweightincrease. Solselective_host_pilot preparesexplicitmaintained2hookprofile/newJS24checks; Solinvestment_native_pilot thinprotocol/driver PREPARINGONLY/noROOTnativeGO. AllCivclosed, noautomation; wholeBasic+RHsustainedchainsgoalACTIVE. Olderactive121prefixesHISTORY.

- 31 October INVESTMENT121 QUALIFIED RECOVERY ACTIVE: [report](../project/docs/research/mods/csc-ai-investment-pilot-20261031.md). Parentrun02 accepted110→121 elevenintervals: Knight→Knight→Market→Campus, Granarylegal32/private40/unbuilt, Both+Millretained/noassistancechanges. Active121warning exposedDiagnostics.USERadaptermissing; sharedexplicituserrootfix85Python+35LuaPASS, originalnativeexit0/current619/prefs145IDs148entriesrestored. Source121f2fc78f9 knownfacts, notfullworld/RNG/fractionalparity. First0AIrecoveryfailedonresetdiagnostics/UIinteger24vsCSV24.2; rawpreserved. V2explicitpersistentdomains/fullledger/wallets/physical/queueexact; diagnosticresetseparate/newUI24readback,24checks304pins. SoleSol investment_native_pilot launchedworker22420/Civ4152 creation134379535307915826, max135/14remaining, root121+122packetreview required. ImportedinputsFROZEN/exclusiveTuner; noextraquery/midrunedit/finance-resend/newworld. BroadsustainedchainsgoalACTIVE; oldpreparingprefixesHISTORY.

- 31 October Q+1 INPUT REPAIR / MANUAL QA PENDING: [lens session](session_quarter_lenses.md). Native single global slot also used by Firaxis TunerUtilities; reattach after load/reload/focus + one settled tick, no polling. Overwrite regression fails old package/passes source. Examined log belongs to another automated game with NO manual keys, so absent key logs not causal evidence. Automated game/runtime/console/settings untouched; no deployment/package refresh. Human rebuild/manual check pending.

- 31 October INVESTMENT110 READ CLOSED / REAL FOLLOW-THROUGH NEXT: [result](../project/docs/research/mods/csc-ai-investment-pilot-20261031.md). Native22396/filetime134379501740031532ExitOK0/worker19608exit1optionalGameplayqueuegetter; 0AI/0economic, sourcecompleteCorePASS/all300pins/current619/prefs145IDs148entriesAutoStartfalse/ownersabsentverified. New619UI/art preserved (no611rollback). Partial47cities42Q/35completeunpillaged/16workingBase/4workingBoth; hostBothclearcatalog0starts, notall+4future. ThreeexistingBakerscasesneedGranary; chooseAI3city196610/Q2711 currentFlax2636Farm+Olives2784Plant+WindMill, CC2710noGranary. Astra sayscurrent+40unchanged, targetlegality/queue/effects thenactual<=135followthrough/retention, no morecatalogrerun. Optionalreader repairedoffline69run63pass6SQLskip; no nativevalidation/retry yet. Sol investment_native_pilot preparesrun02; ROOTGO stillrequired. BroadusergoalACTIVE, notcompleted/blocked/paused; noautomation.

- 31 October ACTIVE USER AI GOAL / ACTION-SCOPED PILOT PREPARING: goal now explicitly active (older no-goal prefixes historical). Astra finds offline reviewer can deadlock on exactly-one/all-unknowns/global commitments; keep audit, stop perfect-archive gate. [Pilot](../project/docs/research/mods/csc-ai-investment-pilot-20261031.md), [roadmap (historical)](https://github.com/hennogous/Henno-Mods/blob/819b67c/project/docs/integrations/csc-ai-roadmap.md). Sol selective_host_pilot owns two AI Lua source files/tests; Sol investment_native_pilot sole prospective native owner prepares sharedSession source110 one-load/readallAI packet and <=140 bounded pilot; ROOT GO still required/no installed/native effects yet. No newweights/Builder/RH edits/forcedorders; existing economic guards solehost. All source edits freeze beforelaunch. Broadgoal remains actual sustainedchains Basic+RH, not pilot-only pass.

- 31 October GHIDRA STORAGE CLEANUP COMPLETE: 186 abandoned clones/96.44GiB removed with human authorization; four live sessions preserved, both master/template trees byte-identical. Process-creation leases + startup/shutdown orphan GC installed; 10 safety checks and real MCP SHA/28-tools/graceful cleanup PASS. Small receipts only; uncertain/recent clones preserved for later eligible sweep. [Session](session_ghidra_cleanup_20261031.md), [retention guide](../project/docs/research/mods/csc-ai-ghidra-mcp-20261029.md). H/ghidra-session-cleanup/final-verification.json. No game/settings/AI policy/automation/goal/commit/push changed; unrelated WIP preserved.

- 31 October INVESTMENT DRYRUN COMPLETE: [result](../project/docs/research/mods/csc-ai-investment-dryrun-20261031.md), [session](session_ai_investment_dryrun_20261031.md). Thinreview composesstrictshortlist/coordinator; actualLuaHostRoute/Funding preview—notduplicatefinance.9new/49combinedchecksPASS; historical40Gold=37own+3sub matchesreceipt. Existingnativecommitments/footprints/missingcosts/humans guarded, allactionauthorityFALSE/no nativecalls. +4-only/non-Both hostroute stillUNSUPPORTED. Realarchives: current2338noBase→defer; old1278BothgeometrypositivebutBaseworkinglater29 vsfoundation16/completion71; nofullyreadyrealinvestmentpacket. No hindsight/ROI/AIbenefitclaim. Nativeadmissionprobeclosed/audited5pairs: citycanadmitcompetingFarm/Mine; Honeyassignmentfailureunproved. Astra saysSTOP selectortracing; nextcompleteoneinvestmentcase throughdryrunseam. No activegame/automation/goal/commit;145IDs148entriesAutoStartfalse/611fixedUIrestored. OlderactiveprefixesHISTORY.

- 31 October WORK ADMISSION CLOSED/AUDITED: [result](../project/docs/research/mods/csc-ai-work-admission-20261031.md), [session](session_ai_work_admission_20261031.md). 3AI/5pairedcalls: occupiedslot source110 then two freshsamecity slot→rootID handoffs, Farm2271/11408 andMine2494/9204. Honey notcaptured asjob, noassignmentfailureproof; predefinedFarm2346selectedentryUNOBSERVED/logstaterepeats. Slotnotcontinuouslyblocking; no weight/capacitychangejustified. Rootjoins+logs+316source/7runtimepins/611/prefs145IDs148entriesAutoStartfalse/ownersabsencePASS; native8208+daemon12128exit0; fullfinalCoreequalprior113 branch(notneutralityproof). Noactivegame/automation/goal. Astra: STOP selectortracing, nextonearchivedplannerdecision+thinDRYRUNhostpolicybridge; offlinepreparing, no newgame. OlderactiveprefixesbelowHISTORY.

- 31 October NATIVE WORK ADMISSION ACTIVE STARTUP: [session](session_ai_work_admission_20261031.md), [protocol/result](../project/docs/research/mods/csc-ai-work-admission-20261031.md). Sole Sol material_followthrough_native, Desktop/Codex/csc-native-work-admission-20261031/run-01; native8208/filetime134379111248684671, readactualworker/status. Two reviewedhooks Check3e1150+Decode55a680,64pairs,maxsource110→113; no advisoryAPI/treatment/orders. Actualsource/attachment/progress pending, launchnotproof. AllinputsFROZEN/exclusiveTuner; no competingclient/sourceedits. Root PE+ABI+14JS/22PythonchecksPASS. Freeze/retain/normalexit/prefs/audit pending, no automation/goal. Olderclosedlabelsbelowhistorical.

- 31 October MATERIAL RECOMMENDATIONS CLOSED/AUDITED: [result](../project/docs/research/mods/csc-ai-material-recommendations-20261031.md), [session](session_ai_material_recommendations_20261031.md). Separate source110→113/3AI repeat, no hooks/orders/treatment/weights. HoneyCamp2344 seen8092 behindFarm11257 at110, then TOP8242/7966 at112/113 yet unbuilt. Farm2346 built and disappears by111; useful freshness control. Flax2489 absent expandedlists, genericgetter44opaque wrappers UNKNOWN.231Buildercalls/426records; percity lists identical acrossBuilders≠available-workerproof. Need allocation/commitment/eligibility evidence, not blindweight/waitrepeat. Rootaudit PASS298pins/full611fixedUI/source/Core/prefs145IDs148entriesAutoStartfalse/ledger; native5128ExitOK0/allowners absent freshCIM. No activegame/automation/goal/commit. Older active labels below historical.

- 31 October MATERIAL RECOMMENDATION PROBE ACTIVE: [session](session_ai_material_recommendations_20261031.md), [plan/result](../project/docs/research/mods/csc-ai-material-recommendations-20261031.md). Sole Sol native owner material_followthrough_native, Desktop/Codex/csc-native-material-recommendations-20261031/run-01. Native5128 exact creation134379084033909406; read actual files for progress, startup not advancement. Separate source110→max113 diagnostic repeat, unchanged611+fixedUI/no hooks/orders/treatment. Executed inputs FROZEN/exclusiveTuner. Normal closure/audit still pending; no automation/goal. Older no-active labels below historical.

- 31 October UI EXIT FIX AND FOLLOW-THROUGH CLOSED: [UI report](../project/docs/research/mods/csc-ui-exit-crash-20261031.md), [material result](../project/docs/research/mods/csc-ai-material-followthrough-20261031.md). Native fault resolved to RadioButtonControl:SetCheck(false); narrow mirrored-state/idempotent/shutdown guard applied source+installed31b3f49c, only611-package delta. Three zero-AI exits plus bounded110→115 material session all normal ExitOK0. Root independent audits verify pins/package/prefs145IDs148entries/AutoStartfalse/owners absent. Material run02 both legal/unlocked FlaxFarm2489 and HoneyCamp2344 remain unimproved at six accepted checkpoints; closest Builder moves elsewhere, not proof of idle availability/blanket shortage. Bakers2488 WaterMill repaired naturally, separate from unchanged Flax. No causal incentive failure/benefit claim, no extension. No active game/automation/goal/commit. Older preparing/active labels below are historical.

- 31 October UI EXIT FIX VERIFIED: [report](../project/docs/research/mods/csc-ui-exit-crash-20261031.md), [session](session_ui_exit_crash_20261031.md). NativeAV188/Havok+genuineunwind identifiesRadioButton:SetCheck(false); panelmirror/idempotence/noShutdownSetCheck fix31b3f49c appliedsource+installedONLYone611delta. Three0AIexitcases(2unopened+BAKERS/TAILORSactive) allMainMenu+ExitOK0/fullCoreequal/298pinsequal/exact145IDs148entriesAutoStartfalse/ownersabsent; rootindependentauditPASS. No renderer/art/inputpolicychange. Originalmaterialprobe0AI partial+separateCoregettererror preserved; original3452crashnormalOK/noforce, cleanupcomplete. Materialfollowthroughresume PREPARING withCoreguardfix afterUIgate; noAIactualyet, rootGOrequired. AllolderactiveUIcasePIDlabelsbelowHISTORY; readnewtestartifacts.

- 31 October USERPRIORITY UI EXIT FIX / VALIDATION ACTIVE: [report](../project/docs/research/mods/csc-ui-exit-crash-20261031.md), [session](session_ui_exit_crash_20261031.md). Materialtest0AI stopped by reporterCoregettererror, thenactualnativeC0000005 hiddenbehinddialog. Dump+genuineunwind provesRadioButton:SetCheck(false) path. NormalcrashOK/noforce, Menu-onlyrestore145IDs148entriesAutoStartfalse/alloldownersabsent. Narrowpanelmirror/idempotence/shutdownguard applied/source+runtime31b3f49c, ONEdelta611;4fixturesbaseline3fails/candidate4passes/full256+MorePASS. SoleSol material_followthrough_native now0AIexitregressions(first9444/filetime134379053429237664); readactualDesktop/csc-ui-exit-regression-20261031. InputsFROZEN/exclusiveTuner; noAItestresumeuntilnormalexitgate. NativepassesPENDING, oldnoactivegamebelowhistorical.

- 31 October OFFLINE PLANNER STEP COMPLETE: [result](../project/docs/research/mods/csc-ai-selective-planner-20261031.md), [session](session_ai_selective_planner_20261031.md). Attachment/pillage-aware model matches11/11 captured existing controls (prior9/11):3workingWindMill empire attachments,1pillagedWaterMill. NativePlotpreviewSTILLFAILED/sharedUIunpatched/no newnativeproof. Reusable strictBoth-or-+4shortlist+projection/CLI,17new/66combinedchecksPASS. All12onecitystarts lackBase =>noneproposed; Flax2489(twochains)/Honey2344 existingworkcandidates, legality/capacity/costunknown. No game/AI/settings/install/automation/goal/commit; prior145IDs148entriesAutoStartfalseclosure untouched. Next usefuldecision existingmaterialfollowthrough/richerarchivedsites, notsource110reporterreload. Nativejobpayloadinterfaceparked.

- 30 October CLEANUP COMPLETE / NO ACTIVE GAME: user explicitlyapproved exactforceclose6516(rawexit1 plannedcleanup, notnormal/crash).17guardedSQLiteflagupdates restore145IDs/148entries, otherDBcontentunchanged. ONE menu-only verification11656/worker9992 supportedExitOK0, exactoriginalnativeflags+AutoStartfalse VERIFIED, 4commands/0loads/worlds/AI. Freshownersabsent; parentCIM+persistedflags/sourceauditPASS.611files294pins/archive/saveSHAunchanged. [Session](session_ai_native_material_feasibility_20261030.md), [result](../project/docs/research/mods/csc-ai-native-shadow-sites-20261030.md). SciencePARTIAL remains12opps/6sites0Base0Both; plotpreviewfailedcontrols10positiveexisting/11zero; computed9/11match. Nativejobpayloadinterfaceunknownparked. [Roadmap (historical)](https://github.com/hennogous/Henno-Mods/blob/819b67c/project/docs/integrations/csc-ai-roadmap.md) nextOFFLINEcapturedsite/controlprojection+selectiveplanner, no repeatedsave/reportergame. Olderpending/rejectionlabelsbelowHISTORY; no cleanup/automation/goal remains.

- 30 October HISTORICAL cleanup-approval checkpoint (RESOLVED ABOVE): OUR Civ6516/filetime134378659664242877 remainsalive afterMenu180stimeout+normalwindowclose. Worker22088exit1; exactprefs145/148/AutoStartfalse backup NOTrestoredyet. Automaticapprovalreview REJECTED forcedclose without explicithumanapproval; no terminationeffect; asyncquestionpending. SoleSol /root/shadow_capture_verified ownscleanup; NOparallelconsole/extraexperiment. [Session](session_ai_native_material_feasibility_20261030.md). Actualrun02 source110capture12legalopps/6sites,0Base0Both,123tiles11controls, exacttwoCore+twoshadows/0AI; ALLplotpreviews0vs10positivedistrictcontrols =>partialgeometryNOTvalidatedforecast. Current611package/294pins unchanged. OfflineBuildImprovement/Repairconsumer verified; arbitraryplannerpayloadstillunknown, nativegoalprototypesparked; [packet](../project/docs/research/mods/csc-ai-native-material-job-feasibility-20261030.md). No newgame/goal/automation/tuningchange.

- 30 October ASTRA POST-REA ADVICE: [session](session_ai_astra_rea_next_20261030.md). Moreoffline mechanismdiscovery; REA selective/static notsavedworldexecution. Oneboundedjobinterfacepacket, economicconsumerBEFOREmilitarylifecycle. Clarified [roadmap (historical)](https://github.com/hennogous/Henno-Mods/blob/819b67c/project/docs/integrations/csc-ai-roadmap.md): zero-turncandidatecapture needsitsownbindingpreflight, NOTfullgoalroutecompletion. Thenoneactualeconomicjob ifinterfacepasses; otherwiseexistingguidance/backend. Liveowner/activation/assignment/physicalwork/release+BasicRHbenefit remainessential; nofullcampaignnow. Thisturnconsult/docsONLY,no game/probe/automation/goal/commit.

- 30 October REA TRIAL COMPLETE/OFFLINE: [report](../project/docs/research/mods/csc-ai-rea-trial-20261030.md), [session](session_ai_rea_trial_20261030.md). REA6.8.0/Node24.22.1/isolatedGhidra12.1.4; existing12.2 rejected. Known building0.5/2x reproduced; automatic wrapper6c6220->setter4d10a0 dossiers useful. NEWstatic visibility+knowledge refresh BEFORE -1opIDcheck, PEcalls+assembly verified: invalidID notno-effect control. Livejob/ownership/lifecycle stillUNPROVEN. Partialgraphs/12records10dossiers; cold347.672s,warm0.032..1.219s notcontrolledspeed/tokenproof. Keepcurrentworkbenchdefault/REAoptional. Exacttrialownersabsent/privateRuntimeRemoved/sourceDLLunchanged/noCiv/globalMCPconfig/gameplaychange. Roadmap cautionadded; no nativegame/automation/goal/commit.

- 30 October ASTRA ROADMAP UPDATED at explicit humanrequest: [governingsequence (historical)](https://github.com/hennogous/Henno-Mods/blob/819b67c/project/docs/integrations/csc-ai-roadmap.md), [Astrareview](../project/docs/research/mods/csc-ai-native-goal-roadmap-review-20261030.md), [session](session_ai_roadmap_astra_20261030.md). Fivegates: nativecandidateevidence+boundedofflinegoalfeasibility; oneeconomicjobownership/lifecycle; integratedplanner; matchedBasic/RHbenefit; Services. Nativegoalroute EARLYbeforemoreweightcalibration, with workingcontrols fallback. FirstactionOFFLINE bindingpreflight+entryroutes; firstfutureNATIVEsame repairedonecity110capture, notcombinedtreatment. Explicitplayer-ownedAiMilitary/operationIDoption; RHSettlerSnipe globalcacheNOTproofcorrectcaller; crossAInegativecontrol. Historicalorderssuperseded. ThisturnONLYdocs/memory, no native/gameplay/deployment/automation/goal/commit.

- 30 October COMMUNITY NATIVE JOB ROUTES: [review](../project/docs/research/mods/csc-ai-community-native-job-routes-20261030.md). Supplied currentBT/operations pages fetched/Hsnapshot hashes. Author reports live authoredtree+GameEvents condition Extra and scriptedtarget->recruit/contract/move, NOT locallyreplicatedCSCwork. Trigger one-slotcollision/testdisablesupgrades; script-target IsFinished incompatibleattacknodes; movementfailures unresolved; emptycallbackcontext AI/cityidentityOPEN. Added nativegoal-provider researchroute to roadmap, no newtest/deployment/sourceAIchange. LocalUnitRequestproof remainsstrongerforselectedlifecyclepaths; shadowreader repairednativevalidation stillpending.

- 30 October COMMUNITY TOOLING CROSSCHECK: [note](../project/docs/research/mods/csc-native-tooling-community-crosscheck-20261030.md). Alreadyhave localpublishedLinux-derived1915layouts/1920LuaMethods124objects/2281signatures plusheadless+MCP+old/currentmap/aliases. FullrawDWARFcorpus notimported; external76%/99.9%/depotcounts reportednotlocallyverified. Concreteavoidablemiss: existinglua_methods marks CityDistricts.GetDistrictByIndex registered_on gameplayONLY; lastPlotInforeader shouldhaveconsultedit. Futurepreflight checkexactcontext/interface/shippedusage; staticverified!=nativeobserved, Linuxminus8notuniversal. Automaticlookup/linter notimplemented; no newgame/download/binary/Ghidramutation.

- 30 October ASTRA NEXTSTEP/SHADOW SLICE CLOSED PARTIAL: [result](../project/docs/research/mods/csc-ai-native-shadow-sites-20261030.md), [session](session_ai_native_shadow_20261030.md). Astra recommends geometryquality separatefrom executionreadiness, nativeonecitysource110AI3/131073. Maintainedshadowreader/adapterimplemented; sourceparitypassed but UI district-enumerationbinding failed before marker: candidatecount/PG/getter/comparison UNOBSERVED, nofinalCore. Sharedcleanup native10196exit0/worker22308exit1;145IDs148entriesAutoStartfalse/604files/294executedpins+archive/freshCIMabsent independentlychecked. AftercloseUI Members+partialretention+scientificgates repaired offline,11checksPASS;3laterfilehashchangesexplicit. NO native retry/AIweightchange/game/goal/automation. Nextrepairedcapturenativevalidation remainspending, not evidence AIguidancefailed.

- 30 October SHARED SESSION IMPLEMENTED/NATIVE-CLOSED: [result](../project/docs/research/mods/csc-shared-native-session-20261030.md), [session](session_ai_shared_controller_20261030.md). NativeSession+heldWindowsowners+minimalprobeadapter; freshprofileworker uses sharedlaunch/load/host/closure/observerloss; finitecore unchanged. Native one110load/zeroAI/twocompletecensusmatch/20commands/291pins604files unchanged/prefs145IDs148entriesAutoStartfalse/native11276+worker16812exit0/freshCIMabsent. IndependentSolrawauditPASS.24newfailurechecks+54core6checkpoint/6log;53profiles6skips. No game/goal/automationactive. Fullgame+instrumentedprobe end-to-end stillpending; oldlive125/captureadapterchain unchanged. No tuning/DLLhooks/commits. Usergo fulfilled sharedboundary, notoldarmrevival.

- 30 October ACTUAL PRODUCER OBSERVATION CLOSED110→111: [result](../project/docs/research/mods/csc-ai-producer-decision-20261030.md), [session](session_ai_producer_decision_20261030.md). AI3Kobdo147 freshNet73 nestedgetter80; Best525085→1050170exact2x/Favored+1; DefaultSpecializationWorkshopchoice4102.2/UI111queue147. NoOff/+80marginal/completionbenefitproof.122pairshealthy; diagnostic256journalcap endedpair, notsourcefactfailure.2.509mgetterentries/470.55s interval+handoff, overheadunisolated.343pins12deps604package/prefs145IDs148entriesautostartfalse/exactownersabsent/native+daemon0/heldworker1guard. Noactivegame/automation/retry. Sharedloghelper6+11checks; offlinecoordinator35checks, no liveAIpolicychange.

- 30 October USER DIRECTION: [shared controller for full games AND probes](feedback_shared_controller_full_games_and_probes.md). ActualAIobservationpriority; finitecoreworks, outerlifecyclemuststopcopyingdatedDesktopchains. [Durable boundary](../project/docs/integrations/csc-native-test-controller.md): sharedlaunch/load/owners/settings/logs/cleanup, fullgamevsprobeadapters, lightfullgames/narrowhooks. CompletecommonSessionnotyetimplemented. UserdidNOTpause/STOP—theleadbrieflystoppedrepaircycle, userclarifiednativepriority. Don'tinventhumanapprovalbarriers orreviveoldgoals.

- 29 October MODEL POLICY — thread `01a12a24-6714-7540-8d23-154b092106fe` ONLY: Henno switches to **GPT-6.1 Sol lead** next turn; **Terra** for bounded extraction/reporting/simple tested edits; **Astra** for focused experiment/ABI/architecture and milestone advice, not routine polling. Supersedes Astra-main preference here. [Full policy](feedback_ai_thread_model_split.md). No global config/model switch claimed; existing worker stays owner.

- 30 October FOUNDATION OBSERVATION CLOSED/AUDITED110: exact Nuri Bakers accepted103/105 while Builderqueued, later2186selected109/ExecuteAL1;110incomplete0/45/queued, completioncensored.129pairs3gatesclean;340pins12deps604package145IDs148entries/autostartfalse/exactallownersabsent/native+daemon+heldworker0. Maize1863 absent beneath Tailors, no harvestproof. [Durable report](../project/docs/research/mods/csc-ai-foundation-observation-20261029.md), [session](session_ai_foundation_observation_20261029.md). No finish-first efficacy claim. User approved producer fresh-decision on/off comparison then planner; separate preparation only until actual launch. Idle root did NOT auto-wake on completion; don't promise it.

- 29 October direct GhidraMCP follow-through COMPLETE: tools exposed/currentDLL SHA verified. District tree priority4, separate Present Value and required City; RH5.097 source leaves bindings unchanged. Submit/ReceiveContract acceptance traced; queue-clear exception only incoming score > default AND currentTurn <= foundedTurn+1, constructor names+assembly verified. No established-city finish-first control/benefit claim. [Report](../project/docs/research/mods/csc-ai-foundation-decision-path-20261029.md#MCP-follow-through-request-creation-and-city-acceptance). No game/tuning/automation/commit. Next bounded passive acceptance+competing-score capture.

- 29 October GhidraMCP INSTALLED/REGISTERED: [guide](../project/docs/research/mods/csc-ai-ghidra-mcp-20261029.md). Upstream1e980252 package2.0.0 builtGhidra12.2/JDK25, isolatedPython3.13. RealMCP initialize/28tools/currentDLLSHA/CanZoneVA1800f97b0decompile PASS. Codexghidra enabled, onlyaddedconfigtable verified/privatebackup. Static canonicalproject and game unchanged. Concurrentclients isolatedcopies verified; snapshot noauto-refresh/discardannotations; currentparenttoolinventory nothotloaded. Root Desktop/Codex/csc-ghidra-mcp-20261029 receipts. No game/automation launched.

- 29 October foundation decision-path static increment COMPLETE: [report](../project/docs/research/mods/csc-ai-foundation-decision-path-20261029.md), [session](session_ai_foundation_decision_20261029.md). Existing-plot admission/remaining-production into cache, separate finallegality, emptyqueue+contract gate verified by independent assembly review. NuriV7 placed99/proposed103/selected107/nativecomplete108/contractcomplete109; Tailors thenWalls occupied preceding production. Exactsource100queue/progress/nativeindices unknown. No complete runtime competing-score explanation; no game/hooks/tuning/automation. Five decision-tracing priorities added to roadmap. GhidraMCP install separately pending actual smoke.

- 29 October producer LIVE EFFECT diagnostic CLOSED/AUDITED: [report](../project/docs/research/mods/csc-ai-producer-live-effect-20261029.md), [session](session_ai_producer_live_effect_20261029.md). Inactive100 CoreBase1→0→1, owner-setMet/NotMet/Met and activeT/F/T. NativeChange109dc0 targetAI3/Kobdo458758/Workshop147/yield7: Remove872f32−80 exactrow80→absentNULL, Apply871fbc+80 absent→80. UI80/80/80 masks actualliveadjustment; naturalGetYield10c0e0 entries0, nofullgetter0/AIefficacy/aliasmapclaim.2pairs0errors/drops/identity/pending,0AI,fullknownCore/UI/econ+finalfactsrestored. Independent326pins12deps604files145IDs148entries/autostartfalse/exactworker21484/native13948/daemon708absent/all0.23session+13observerchecks. PriorclosedGameEffects remove/reapplycorrelation recovered too. Nextpersistenttargetedoff/on thenAIvaluation; rolebridge overwritesbarepropertyperturn. NOactivegame/automation/shippingedit/follow-on; SQLzeroarmcause remainsunresolved.

- 29 October producer property calibration CLOSED/AUDITED: [report](../project/docs/research/mods/csc-ai-producer-property-calibration-20261029.md), [session](session_ai_producer_calibration_20261029.md). Inactive100 Base1→0 actual, UI80unchanged3samples; NOAI101/102. Base1readbackrestored, fullrestoredCore/forecastUNOBSERVED; normalnative10016/daemon21896exit0, worker11984guard1;322pins12deps604package145IDs148entries/autostartfalse/ownersabsentPASS. ALL4rawhooks0, noAIconsumerconclusion. NEWnativecachetrace proves UIgetter68a790→75aa0→75b30 reads storedvectors, NOTlive10c0e0; UI80 cannotlocateeffectfailure/stalecachecause. PlotPropertyMatches has eventsubscription/Test/SetState route; actualexecutionUNOBSERVED/rawstatesnotbool. Nextproperty→boundrequirement/effect→liveyield→UI publication; noautomaticnewarm/weights/shippingedits/automation. Earlier UI80 deliverywording qualified.

- 29 October producer forecast probe CLOSED/AUDITED: [durable report](../project/docs/research/mods/csc-ai-producer-forecast-probe-20261029.md), [session](session_ai_producer_forecast_20261029.md). Control100→105 KobdoWorkshop nativepositive+1/output2×cache sixcalls; Harbor1988selected101, Workshop2114proposed102VALUE1167, stillunbuilt105. FreshNetValue/getterUNOBSERVED despitecachechanges. ZeroarmSTOP100/noAIhooks:473DBtables onlytwoAmount80/40→0/0, actualprivate80unchanged; initialexportsidentical. NOTefficacycomparison/savedbindinghypothesisonly/noextension. Run01sparsehumanreaderfailurepreserved, run02fixed35checks+15observer. Independent324pins12deps604package/fresh145IDs148entries/autostartfalse/exactownersabsentPASS; bothgamesnormalexit, worker1declaredguard. Noactivegame/automation/tuningchange. Nextsignal-delivery/freshconsumercheck, notlargerBuildingsValue.

- 29 October reusable GameCore symbol resource READY: supplied gamecore_xp2.zip archived locally at Desktop/Codex/csc-gamecore-symbol-resource-20261029/input/original-attachment.zip. Historical DLL138b6477/map60d0e5a5, separate Ghidra CSC_GameCore_SymbolReference_2023; current DLL324c51e9 exact supplied newer copy. 295934 indexed rows/43806 function addresses; all43803 community old RVAs present. Map/DLL timestamps DIFFER, section/entry match; retain qualification. Imported94171 names/31872 existing functions renamed,0finalerrors,3decompilation controlsPASS; map GetBestBuilding FixedPointT<8> text confirms historical signature. No prototypes/bodies imported/currentproject or game changed. New prepare_linker_map.py/ImportLinkerMap.java and durable guide project/docs/research/mods/csc-ai-gamecore-symbol-resource-20261029.md. Use on concrete native questions, validate version transfers; not a reason for exhaustive engine catalogue.

- 29 October NEXT STEP COMPLETE: firstofflineevaluator+actualbuildingexposure CLOSED/AUDITED. Newsite_evaluator/archived_site_cases modules29checksPASS;3realpartialcases nofullranking/livepolicy. Nativeoneexistingvanilla1->2 thenstop (max21): AI1Uruk GetBestBuildingMonument0 Q8 6713=26.22265625 withinQueueNextBuild, rawturn1Scout31.2 selected+boundaryUnit20matches; Monumentcost30builtfalseCanProducetrue onlyboundary2. No at-hooklegality/effectiveFavored/x2/CSCproducerbenefitclaim. 2pairs/0errorsdrops;49pins12deps604packageverified,initialoracleexact,2Urukrowsmatchpriorbaseline; noCore2baselineparity, currentDX11vspriorDX12disclosed. Worker10812/native13956/daemonexit0; exact145IDs148entries/autostartfalse restored, owneridentitiesabsent (PID10812reusedconhostexcluded). No activegame/automation/follow-on/tuningchange. Report project/docs/research/mods/csc-ai-planner-and-building-step-20261029.md; roadmapupdated. NextusefulworkCSCproducerinputcomparison+directcandidatefacts, notbroadenginecatalog. Olderprepared/runningbelowhistory.

- 29 October NEXT STEP approved: major mechanisms first; bounded building-decision probe being prepared (not launched untilreview), plus firstofflineevaluator. New site_evaluator.py/test_site_evaluator.py/EVALUATOR.md + archived_site_cases.py/test_archived_site_cases.py;29checksPASS. Threeactualpartialcases sameBasicA100/DB: MeroeTailors2678 workingmappedmaterials, LisbonBakers2564 pillagedsupply, originalhuman0candidate2934 excluded/Flax2860CityCenter futureFarmwithheld. d:GetYield P/G totals NOTcandidateadjacency; zero complete/rankedarchivedsites; no livebackend or tuningedit. Nativeownerbuilding_probe; protocol/Desktop csc-native-building-exposure-20261029/run01; exactcurrentpackage604files stagedmetadata, noold598assumption. Alloldstudiesclosed. Humanwantspracticalprogress notcompleteAIreverseengineering; no broadgoal/automation.

- 28 October native control + contract trace CLOSED/AUDITED: user handedgameback. Loaded-v-loaded countcontrol run02 initial/finalCoreUI +17rawAI CSVsexact; priorrun01 preCoreloadabort preserved/noAI/hooks. Separate csc-native-contract-trace-20261028/run01 also exactendpoints/17logs;36calls34pairs2budgetdrops,0read/identityerrors, explicitlypartial. ActualAI1 Builder5/10 priority2 withPV74/13; Builder5selected3 bindsrequiredCity-1->65536. WarCart7PV24->47.9375/priority2 selected4. Settler3base4->5 consistentnativeValue1. CSCdisabled: no runtimeBuilder+50benefitclaim. StaticUnitsValueaddstopriority, distinctPV; cityrestrictionnotuniversal. Bothcompletedstudies native/worker/daemon0, exact145IDs148entries/autostartfalse/current598package; allownersabsent. Rich130pins12depsverified. New durable reports csc-ai-native-loaded-control-20261028.md + csc-ai-native-contract-observation-20261028.md; roadmapupdated. NOactivegame/automation/follow-on, gameplayunchanged. Earlier QA/pendinglabelsbelowhistory.

- 28 October HUMAN HANDED GAME BACK: coordinated short native research authorized; earlier QA/offline-only restriction is historical. Sole native operator /root/native_trace_control owns run02 under Desktop/Codex/csc-native-trace-control-20261028. Two loaded1->6 arms, baseline then three count-only hooks; sources/deps frozen, no CSC/RH tuning or new world. Run01 load ACK never reached Core, no autoplay/hooks; original failure preserved, exact145/148/autostartfalse restored/nativeexit0. Run02 corrects path to identical-SHA existing Saves/Single file and phase-aware cleanup; no automatic third arm. Actual loaded1 and baseline6 verified; instrumented outcome pending. Static Units Value -> initial contract m_priority additive link now established; not a percentage or direct logged VALUE boost. See csc-ai-native-builder-priority-20261028.md. No old goal/automation revival.

- 28 October offline AI pass COMPLETE, human QA still owns game: source/action audit confirms separate Basic/RH gates, RH already has improvement30 + conditional friendly-start Builder movement1, dormant MaterialCare unregistered. Units native parser uses integer Value (unlike Buildings/Districts Favored); aggregation confirmed, final Builder score conversion unresolved. Required-city -1 bypasses identity gate only; setter/recruitment untraced. Reusable offline_cases extractor +5 integrity tests and archive assertions pass:888 site records/819 same-city pairs; pairs are NOT choices/profit. Coimbra has no Harbor decision, Workshop completion then Builder cancellations; Rice1087 repair execution unknown; Maize1863 precommitment case retained. Docs: csc-ai-profile-source-audit-20261028.md, csc-ai-native-builder-consumers-20261028.md, csc-ai-offline-chain-cases-20261028.md under project/docs/research/mods. No live access, gameplay edits, new tests/games/automations/deployment; scored planner/live calibration still pending.

- 28 October HUMAN QA / OFFLINE ONLY: user is using Civ. No live client/FireTuner/Frida, launches, closes, loads, advances, deployments, installed swaps or settings changes. Source/copy-DLL/archived-data work may continue. Both Basic and RH add only what CSC needs; RH Builder additions are allowed in principle for demonstrated gaps, not blanket duplication. Durable objective/roadmap updated; initial source-only inventory at project/docs/research/mods/csc-ai-offline-profile-inventory-20261028.md. No gameplay edits or runtime claim.

- [28 October proposed AI roadmap (historical)](https://github.com/hennogous/Henno-Mods/blob/819b67c/project/docs/integrations/csc-ai-roadmap.md): evidence workbench → focused native calibration/production routing → explainable chain planner → development/repair reliability → multi-map Basic/RH validation → strategic Services. Responsive inputs are distinct from proven beneficial outcomes; retain guarded assistance, calibrate customer signals, investigate building/contract and material decisions before speculative weights. Native tools are research-only unless separately decided. Roadmap does not launch tests/automations or revive old goals.

- [28 October durable CSC AI objective](../project/docs/integrations/csc-ai-objectives.md): user-confirmed goal is increased empire benefit and eventual victory/priority alignment through competent supply chains, not Quarter count. Material/Base/Both + rivers + customers/future space; graded combined +3/+4/+5 potential (not fixed thresholds); balanced customer opportunity cost; improvement/retention/repair; producer/customer buildings; eventual strategic Services. Credible future development allowed but separate from realised benefit. Whole-chain costs, sequencing/capacity, shared-space coordination and replanning recorded as proposals, not approved algorithms. Governs Basic and RH branches; does not reactivate tests/goals/automations.

- [28 October native production decompilation](../project/docs/research/mods/csc-ai-native-production-analysis-20261028.md): portable Ghidra/JDK installed, pinned Windows DLL decompiled, reusable exporter in project/tools/native_ai. Buildings/Districts handlers read Favored, not Value magnitude; sign routes to building x2/x0.5 and district x1.5/negative rejection in traced paths. QueueNextBuild requires empty queue; districts use contracts; contract Update retains max(previous,current score). Reconsider invalidates contracts, not queue promotion. Current-task bias80 traced to threat-gated interruption; discount2.0 consumed/game-speed adjusted. Static evidence, no new game/hooks/tuning; runtime benefit and previous Frida neutrality unproven. Full controls catalog/evidence/limits in report. No active test or automation created.

- [28 October native AI instrumentation](../project/docs/research/mods/csc-ai-native-instrumentation-probe-20261028.md): first Frida count-only probe completed on native build15296837, no CE replacement/CSC/RH tuning. Exact initial1 parity; baseline1→6 + one traced1→6,7 CalculateDistrictValues/5 QueueNextBuild/0 BuildDistrict calls, direct caller edges verified. Production14rows byte-identical, other AI values differ; neutrality UNPROVEN (fresh-v-load confound). Baseline endpoint census failed Core GetSize; full final physical parity UNOBSERVED, no baseline replay. Both sessions normal exit;145IDs148entries/autostartfalse restored, all native/trace owners absent.31pins+12deps verified. No active test/automation from this probe. Next useful check: loaded-v-loaded control before interpreting native scores.

- [28 October resource-class probes](session_resourceclass_probe_20261028.md): new Wheat class **works**; follow-up comma/reversed/spaced/semicolon/pipe/space/JSON/two-custom forms match ONLY whole literal strings, not constituents. All30 follow-up preview/complete-district samples verified; economic ticks untested. Original145IDs/148entries/autostartfalse and prior probe files restored, game closed. Follow-up captured original probe flagtrue and restoredtrue; do not claimdisabled. No CSC package edits. [No computer use on Shadow](feedback_shadow_native_game_control.md); reuse project controller/native-profile tools.

- [28 October modern L1 CON+PIL retake](project_modern_level1_states.md): current reusable building/silo shells and Water derivative, exposed timber grain/AO checked, native scaffold survey, AE state updates and isolated cook. Worked sources/placements preserved; atlas buildings r008/props r005 AO-only; no game deployment. L2 paused.

# CURRENT 25 October: mechanism probes CLOSED; no active AI game/monitor

Seven matched V7/RH100→105 arms audited; no shipping gameplay edits. Customer
reverse adjacency0/10/30 reaches native values and next-turn rankings; five-turn
physical placements equal. BONUS12 removal changes siting7→6 new native Q but
quality/long-term gain unproven. Private build-specialization AND shipped offset
control unchanged, so route inconclusive. Fresh160/80/20 material values land,
scores change, preservation/repair benefit unproven; Maize1863 competing Tailors
contract already accepted99 before source100. Safe99 preparation complete, final
pair NOT observed: control host poweroff before load, later520-file rebuild
preserved. All Civ/FireTuner/old probe owners absent. Each seven completed arm
restored517files/144prefs147entries/autostartfalse; don't assert current rebuilt
package equals old. No retry/automation/broad-goal revival. Next redesign deferred
until human direction: combined Both-or-+4 real P+G, credible future development,
fewer better chains. Full evidence + lag/caching/positive-control limits:
project/docs/research/mods/csc-ai-mechanism-tests-20261025-results.md.
Older CURRENT/active campaign labels below are HISTORY, not pending work.

# CURRENT: V7 CLOSED150/audited/no observed response; next CSC-only mechanism needed

Read campaignactive-run first. CurrentV7rootstrategy-coverage-v7/A/run01 is
COMPLETE150/job+sup0/independentaudit745research/all7exactsaves/433archives.
All scopednativeAI1..5 construction8824/strategy736/behavior678877 records,
physicalknownworld andeconomics EXACTLYequalV6.27additiveBuildingpreferences
registered+strategiesadopted butNOobservedresponse. All6percitygatesFAIL;
57cities55complete39producer21Base5Both8links4flags/929subsidy. Notparity.
Independent raw144prefs147entries/autostartfalse/currentpretest517/allCivand
8436/5524/Civ14852ABSENT verified. Currentprojectsource stillV7, noweditable.
Next provisional route nativeAiBuildSpecializations hasnoCSCpprivatebuilding
channel; see session/researchdoc, NOTimplemented/nativeproven. No blindValue
increase or realyield grants. All3map requirements unchanged/goal+monitorACTIVE.

# CURRENT: V7 RH strategy counterpart A actual6 startup verified

Read campaignactive-run FIRST. New candidates/strategy-coverage-v7/A/run-01,
initialsup8436/worker5524/Civ14852 exactCIM verified; read actualinit/progress.
V6 CLOSED150/audited745research/all7exactsaves/432archives,raw144prefs147entries/
pretest517/allCivabsent.57cities55complete39producer21Base5Both8links4flags;
ALL6percity gatesFAIL,customer/flag totalsFAIL,1290cost929subsidy. No parity.
V7 ONLY27additiveCSCbuilding counterparts inexistingRHstrategyBuildingslists,
copiednative500/600+metadata,noRHauthoredrow/global/Builder/economicchanges.
114offlinechecksPASS; newoptin native27inputpreflightBEFOREautoplay, no extra
perturncapture. NativeadoptionV6 loggedFollowing developmentP1/4andindustrial
all5. ActualV7native27inputs verified:allDBtables SAMEexcept27adds; exactinitialgrid/
Gold/units matchV6,433pins518runtime. Choices/outcomes stillUNPROVEN.
Allliveexecuted/imported/project/runtime/RHsources/testsFROZEN/exclusiveTuner.
H/verify-strategy-v7-startup.py(currentinstalledonly),H/audit-strategy-v7.py.
Existing15minmonitor+goalACTIVE/all3mapgates remain; no oldstudy revival.

# CURRENT: V6 fresh A after same100 bounded-fact native proof

Read campaign active-run.json first. Current fresh root is candidates/workshop-
forecast-v6/A/run-01; supervisor1772 initially, exact worker/Civ/progress from
actual files. All executed sources/runtime/RH files frozen; worker owns Tuner.
V5 closed partial100: Heh expected120/actual0 despite bought, visible, farmed
Flax. Role gateMet, BasecounterNotMet; cause unisolated. Exact100save22b992ac.../
495research432pins/raw failure preserved; normalexit/144prefs/package restored.
V6 rolebridge2 mirrors bounded6-neighbour material facts. SAME80Base+40Both,
all other policies unchanged.104checks passed. Independent zero-AI same100 probe
proved Heh0->120/all other values unchanged/all mirrored facts match UI; probe
closed/restored/allownersabsent. No AI-choice/parity proof. New freshA1->150
required; publicCulture getters added only to scheduled captures, not backfilled.
Use H/verify-workshop-v6-startup.py and H/audit-workshop-v6.py(role2 customer-v6).
All3map pooled+percity/episodes/retention/historical/tradeoff gates unchanged.
Goal+15min monitor active; never revive closed V5/probes/old studies.

# CURRENT V5 fresh A dispatched after same50 native0->120 proof

Read P/active-run FIRST, currentroot candidates/workshop-forecast-v5/A/run01;
initialsupervisor7516, exactworker/CivIDs fromactualfiles. All executed sources/
runtime/RHfiles FROZEN/exclusiveTuner. V4 CLOSEDpartial50: unsupported collection
PLAYER_PLOTS yielded expected120actual0/InvalidDefinition enginewarnings. All432
pins245research/exact50save/failedraw preserved, normalexit+exactprefs/pkgrestore.
V5 corrects to nativePLAYER_PLOT_YIELDS, adds preflight+negativeenumfixture;77
checksPASS, NOamount/RH/sharedBasic/Builder/economicchanges. ZeroAI same50probe
independently verified identicalknownworld/recordedallunitcensus/Gold/DBexcept2
args; SAMEunbuilt legalWorkshop0->120. Probecomplete/restored/allownersabsent.
NativeVALUEobserved, AIchoice/outcome/parityUNPROVEN; qualifyinghuman0 and
Base-only80 notyetexposed. FreshfullA1->150 required, all3mapcampaigngates intact.
Goal+15minmonitorACTIVE. See session/researchdoc; olderCURRENTlabels history.

# CURRENT Workshop V4 A test dispatched — read actual artifacts

P/active-run points candidates/workshop-forecast-v4/A/run01. Maintained observer
driver new --workshop-forecast-controls; originalrole script gates Tailors-owned
Workshop futureprivate80 Base+40Both. Native ownercontext/value/choice UNPROVEN
until actual controls.76offlinechecksPASS. Allshared/Basic/RH/Builder/economics
unchanged. WorkerexclusiveTuner/all executed sources/runtime FROZEN; no competing
nativeclient/UI/sourceedits. Initialworld/Gold/units need independent verification.
V3A closed150/audited/restored but FAILED all6percity parity gates. All3map gates
unchanged; goal+15minmonitorACTIVE, no completion from fixtures/getters/onegame.
See session+researchdoc/currentmonitorcontext for evidence and reporters.

# CURRENT V3 A150 audited/restored, parity failed; next hypothesis preparing

AllCiv/owners absent;433archivedpins745research/full150outcomes verified. Explicit
final150savegap(noresend); nativeUIlocalturninactive late, originalcauseunproven.
V3:48cities46complete29producers12Base2Both12buildinglinks3flags/521subsidies.
BasicA33cities44complete36producer15Base3Both25links11flags/302subsidies.
13Granariesvs5priorRH,butall6percitygatesfail. Goal+monitorACTIVE. NextTailors
material-backedWorkshop forecast DRAFTonly; no newBuilder/globalRHpolicy. Read
campaignactive-run FIRST; olderCURRENT labels below history.

# CURRENT V3 recovered same-world80, native100 controls verified

Read campaign active-run FIRST. Current child resume-080-war-exits-v5, sup10496/
worker11740/Civ17712,432pinsFROZEN/exclusiveTuner.2already-declaredwar exit-only
sessions closed once; actual85and100 verified/no reload/replay/secondactivation.
HumanCHERTMill2130marker0/unbuiltGranary0 and7AIpositive40 at100 allpass. Human
builtactual0 notyetobserved. Gameplay/RH/runtime unchanged. Basicstill ahead at
matched100, subsidy417vs164Basic; goal+15minmonitorACTIVE. Keep unchanged150.
Older CURRENT labels below arehistory. See session/researchdoc.

# V3 native25 now verified — see current artifacts

430pins/518runtime/native role gate/fullinitialworldGold12units verified; positive
AI and qualifying-human exclusion stillUNOBSERVED (noMills). Continue unchanged.

# CURRENT 25 October — customer v2 rejected125, V3 scope correction testing

Goal ACTIVE/evidencefirst. Read campaign active-run.json FIRST. V2 partial125
closed/restored: actual+potential human0Granary40 confirmed afterautoplay;
negative-human control genuinely failed, no150/parityclaim. Exact125save,
620research/430pins/raw failures preserved. New V3 RH-only original-role source
plot gate keeps40/production90-60/allBasic/shared/RH/Builder/economics unchanged.
77offline checks PASS; native scope/application PENDING later actual artifacts.
Current root candidates/customer-forecast-v3/A/run01; all executed/imported/runtime
pinsFROZEN/exclusiveworkerTuner. No competingclient/UI/sourceedits/ComputerUse/
subagents/newworld/reroll. All3Basic refs complete/frozen, whole3map parity gates
stillrequired.15minmonitorACTIVE. See session notes and durable campaign doc.
Older CURRENT labels below are historical.

# CURRENT 25 October — customer-forecast v2 native candidate

All3frozenBasic references COMPLETE150/audited/restored; pooled102cities1107pop/
140completeQ122producers38workingBase8Both85eligiblecustomerbuildinglinks28flags.
BasicB explicit final150savegap; all other exactsaves present. Read campaign
active-run.json FIRST at C:/Users/Shadow/Desktop/Codex/csc-rh5-parity-campaign-20261024.
Current candidates/customer-forecast-v2/A/run01 sup8000/worker8340/Civ3368; actual
startup/advance must be read from later artifacts, not dispatch. SameRH5.097,
bothXP/assistance+subsidies/resourcepassOn, fixedA830405/940411 to150only.
CSC-onlyv2retainsV1Buildings90/60; functioningAI Mill owns private40 Granary
future-yield attachment to adjacentOWNEDCityCenter, directunique replacements.
NoRH/global/Basic/Builder/shared/economicchanges.67offlinechecksPASS:44profiles+
6SQL+11Lua51reader+6actualdriverintegration. Nativegetter/choice/benefitUNPROVEN.
Optin--customer-forecast-controls captures sameUIframe potential yields after
exactcheckpoints1/25..150, unbuilt/built/negative/unknown separated. Mismatch
stopsaftercheckpoint preservation. No positiveexposure=UNOBSERVED. No extra
perturndeepcapture. FourinstalledAI delta paths only;art/unrelatedwork preserved.
Allimported/executedsource/runtime/RHpinsFROZEN/workerexclusiveTuner. No UI/
competingclient/sourceedits/ComputerUse/subagents/newworld/reroll. H offline
unimportedreporters only. Goal+15minmonitorACTIVE; all3candidatearms and full
parity/episodes/retention/historicalanchor/tradeoffs stillneeded. No parityclaim.

# CURRENT 25 October — evidence-led RH parity campaign

Goal ACTIVE; no parity claim. Read campaign active-run.json FIRST. BasicA and
BasicB are now audited150. C dispatched under fixed-reference series; read actual
current native evidence before claiming loaded/advanced. Freeze all executed
sources/runtime/RH files; worker exclusiveTuner. No ComputerUse/subagents.
RH productionv1 A fails all6per-city gates:55cities/48completeQ/35producers/
16Base/4Both/4eligiblecustomer-buildinglinks/1Serviceflag. BasicA33cities/
44complete/36producers/15Base/3Both/25links/11flags. BasicB33cities/45complete/
43producers/14Base/1Both/31links/12flags. No causal attribution from one map.
Customer evidence: all8 district-present-but-building-missing RHv1 sources are
Bakers Mills with no Granary, servicecivic unlocked. Closed city-name logs have
zero Granary mentions/proposals in these8 while other production is selected.
H/customer-forecast-v2.sql is DRAFT ONLY: functioningAI Mill ->owned adjacent
CityCenter ->private40 Granary potential yield, before Granary exists.5actual
archived-schema/isolation/idempotence fixturesPASS; nativegetter/choiceUNPROVEN.
Do not edit/apply live sources until current frozen C arm exits.
BasicB recovery: original140->145 budget resumed in SAME Civ12376, no loads/
AIreplay/repeatedeconomics. Guarded shipped Congress RESULTS acknowledgement
followed by actual145 and150; not purelycosmetic (looked-at operation), no votes.
An unnecessary read-only diagnostic handoff hit a moving143/remaining1 phase;
controller now defers moved phases (2actualmethodfixtures). Recorder reattached
at native145, retained695research prefix,720current then745final. Parent failures
unchanged. Final SaveGame issued ONCE but no file/SaveComplete; explicit150save
gap, no resend/replay. Current finalization branch in campaign accepted docs.
Final150 data/pins/Gold/receiptsverified, job+sup0, exact pretestpackage/prefs
restored/allCivabsent BEFORE C launch; current C staging is a separate live state.
15minmonitor ACTIVE, old studies remainclosed; full3map+pooled/percity/episodes/
retention/tradeoff gates remain. Actual payments UNOBSERVED. See session notes.

# CURRENT production-v1 RH candidate — 24 October

CSC-only RH Buildings preference candidate is in native test; referenceA150
audited/restored, B/C pending. Read campaign active-run.json FIRST at
C:/Users/Shadow/Desktop/Codex/csc-rh5-parity-campaign-20261024 and plan.md.
Row-loading/startup proof is not decision benefit/parity. All live sources frozen,
worker exclusiveTuner. Goal+15minmonitorACTIVE. See session_csc_ai_tuning.md.

# CURRENT RH parity campaign — 24 October

GoalACTIVE, CSC-only changes/RHread-only, evidencefirst. Read campaign active-run
C:/Users/Shadow/Desktop/Codex/csc-rh5-parity-campaign-20261024/active-run.json
and plan.md. FirstRHpilot150complete/audited/restored; freshBasic-A reference
running, see session_csc_ai_tuning.md latest. No parity claim/oldgoalrevival.

# Trade-route UI fix — 24 October

Human manual turn8 Alexandroupoli->Pella Bakery supply1, missing Food/Amenity
traced to hidden empty route UI context suppressing SetUpdate. Live SetHide(false)
restored normal import/export1, Food+1/Amenity1; human confirmed SUIA display.
Permanent source visibility/load-close fix plus Bakers/Cafe per-route import bits
and SUIA metadata corrected; source ONLY, rebuild/reload stacking unverified.
Human also requested Tailors: Tailor/FashionHouse Culture/Amenity now use matching
countbits, SUIAmetadata and contract assertions.35focused/lifecycle/phase testsPASS
(17actualLua51), SQLlayoutPASS. Existing source
edits preserved, human game left open. See session_trade_route_yields.md and
Human also requested equal international exchanges: same fixed CSC bonuses,
supply/origin gates and shared counter/SUIA handling; removed domestic gate in
gameplay/BTS/Traderpanel. GP.TRADE.SUPPLIED_ROUTE replaces old pattern.39focused
testsPASS(21actualLua51), plus6routecontract regressions=45PASS; no native
install/test this turn. See
project/docs/integrations/csc-trade-route-yields.md. Fullcontract's existing
BakersSHA/material-declaration blockers preserved; latest validation also sees
concurrent BakerslocalizationSHA/generatedtext drift, left untouched. Installed
CSCtrade reference updated. No native stacking/international validation claim.

# CURRENT 24 October — CSC Basic/RH source package; human game remains open

Human chose one CSC_AI_ASSISTANCE master(default On): Basic when RH absent,
automatic CSC extension when supported RH present; Off means no CSC AI inputs or
interventions even with RH. CSC_AI_SUBSIDIES is dependent, default On in either
enabled mode, independently Off for safe-own-funds-only acquisition. Resource pass
stays independent. Source settings/SQL/Lua/actions prepared, NOT built/deployed.
Read project/docs/integrations/csc-ai-profiles.md and project/tools/ai_tuning/README.md.

Basic: improvement30/Builder50/+1 AI Builder movement/any-city contracts. Shared:
existing CSC placement/material/research signals plus new normal-turn Lua Both
acquisition/zero-progress host. RH keeps global weights, movement and existing
tree parameters; missing any-city parameter only is filled. CSC yield registered
in native RHAITags instead of replacing RH reports. Registry project/config/
csc-ai-profiles.json currently reviewed beta5.097 UUID2501be3e-9780-4e9f-9506-
4ff71cf076cb; public ID unknown, no invented match. configure_profiles.py generates
mutually exclusive actions, supports future reviewed aliases.

Old material-care/early all-owner forecasts/harvest bans are NOT promoted. New
assistance host is an offline-tested source candidate; normal-turn and actual RH
combined native qualification pending. Single-player economics only until MP
synchronization tested. Assisted quoted city assignment+actual debit, NOT proven
native AI PURCHASE. Compact saved receipts, no deep capture. Experimental Python
mutation adapters refuse an installed host; future tests need observation-only
drivers, no dual interventions/replaying old studies.

Current human turn150 game was reopened under archived517 and is HUMAN OWNED.
No source build or live install performed. All installed hashes must stay517;
source ArtDef DEFAULT fallback and AI source edits do NOT affect this open game.
Cleanup remains pending human finished. Automation update returned “Automation
does not exist in the app and could not be updated”; do NOT resurrect or claim a
deletion by this agent. No scheduled cleanup currently confirmed. Old studies
closed, broad goal paused; no new native game authorized by this source request.

VERIFIED mapped-improvement test run03 native7; startup proof independent-startup-confirmation.json, 231 pins/517/native446/full source1 parity/mapped20 SQL pass. Sup9652/worker9868/Civ7860. Actual Mine bonus/decision response PENDING natural positive controls;15minmonitorACTIVE.

CURRENT mapped150 test active-run->run03/sup9652. Priorrun02readonlyreaderfailedsource1 BEFOREAI/econ; native ModifierID spellingfixedafterexit/Lua51fixturesPASS; original510/prefsrestored. SameSQL/workerpolicy. Oldrun01stagingandrun02preflightdiscarded/0outcomes. Newactiveartifactsauthority.

# CURRENT24October mapped-material improvement native150 test
Human requested Mines/all mapped BakersTailors improvements INCLUDINGmodded,
thenexplicitlyin-gametest. Newrule usesliveTypeTags+nativevalidresources; preserves
directPasture/Camp/Plantation80/resourceFarm80, adds missingconditional80. Current
20pairs; newSalt/SilverMines only, terrain/unrelatedMines0extra. Moddedresource/
customimprovementfixturesPASS. Existingadjacent80/presence40/care160/80/20 and
worker30->60/Builder50/anycitycontracts UNCHANGED; investigateavailabilityfromlogs
beforeanotherblanketbonus.19offlinechecksPASS, nativeproofmustreadactualartifacts.
New D csc-mapped-material-improvements-20261024 active-run->run02, initial1->150
samepreservedsave/map/noresourcepassreapply.517/NINEdeltasrestoreoldS/run01pre510.
Run01onlystagingFAILED BEFOREnative/commands/AI/econ; reconciledoriginal510/
all9stagedhashes; rawpreserved, noextraworld. Newmonitor csc-mapped-material-
improvements-to150 ACTIVE15updates. Old csc-material-care-v2-test DELETED/CLOSED,
oldbroadgoalPAUSED. Freezeallcurrentexecutedsource/exclusiveworkerTuner. Final
material_mapped_start1_audit.py andHmapped-improvements150-review.py offline,
no native reporter reruns. ActualServicepaymentsUNOBSERVED/no causalclaim.
Design csc-ai-mapped-improvements-test-20261024.md.

FINAL24October scoped Farm150 monitor DELETED, actualreceipt childmonitor.json deleteStatus=deleted. Studyclosed/audit/report/restorationcomplete. OldbroadgoalPAUSED.

# CLOSED24October resource-Farm/Plantation pilot native150
Same initial1 v9 -> source134 poweroff continuation v10 COMPLETED150, owners0,
normalCivexit/original510/prefs144autostartfalse independentlyverified. Counts:
31cities324pop49Q46complete41producer13functioning5Both13structuralsales10Service
flags.7assisted6complete;17tiles830Gold=448own382fallback. AssistedproducerBase
proxy4/6 vsnatural9/35 DESCRIPTIVE/agesdifferent/notcausal.7resourceFarmcontrols
pass/81terrainFarmcontrols0. Actual Rice1619repair139 matched native+working,
pillagedagain143/still150; Cattle2533stillpillaged. Retention75links6/10 at150,
125links18/21; perQuarterlinks/sparseNOTcontinuous. Research700actual45missing
125..133; observergap/rawpartial134 replaydisclosed, nofakefullpass orsites/buys
repeated. Audit observedchecksPASS/full_dense=false. ActualpaymentsUNOBSERVED.
Fullreport childfinal-report.md/JSON; project resource-farm150 doc updated.
Monitor closing actualreceiptpending until tool; broaderoldgoalPAUSED/noextension.

# CURRENT24October same134 host-poweroff recovery to150
Parent Farm-v9 stopped134->135 due System1074 host poweroff07:55UTC, boot08:13;
noCivApplicationfault. Parent artifacts/pins213/current516 preserved unchanged.
Human goahead; active-run child resume-134-poweroff-v10/sup11152, exact native
worker/PID from child. Known134 wallets5/cities29/fresh27 scopes1621plotrecords
PASS; full134 building/unit/UIprogress reference unavailable. Pending remaining
saved17ledgers/7sites/nativeDB/Farmcontrols until child resume-validation verifies.
Source134actionsNONE, firstnewcycle135, no recreation/econresend/newworld.
Rawpartial134->135 replay disclosed/countacceptedonce. Research/Builder/care
125..133 UNOBSERVED45researchrows; prefix620 inherited once, no fake fullpass.
Final H/farm134_final_audit.py child after150+ownersdone, offline logs separate
generations parent<=133/child>=134, original510/prefs144/report then stop scoped
monitor. Old broadgoalPAUSED. Currentchildartifact reads override pending labels.

# VERIFIED24October scoped resource-Farm150 now running beyond25
Initial1 source/pins213/runtime516/native446/processidentity independentlyPASS.
Closed25 nativevalue3resourceFarms(Maize1459/Rice1531/Flax2604)120=40raw+80Farm,
3terraincontrols0, allpass. NativeFarmapplicationOBSERVED, notAIcausality.
LogsHojoMaize2score5448 vsold5124644, Flax11/5451 vs13/4634; Rice1531newplan13.
FirstthreephysicalFarmsconfirmed25. Fullbundle/first15timingconfounds isolatedFarm
scorecausality. 16build/2repair/0harvest/0remove nativeSTARTrecords, notjobcompletions.
25:6cities29pop6Q2complete/0producer,2assisted/4tiles145=63own82fallback.
RunUNCHANGEDto150/currentresource-farm001-150-v9; all213importedpinsFROZEN,
workerEXCLUSIVETuner. 15minhumanupdates ACTIVE. BroaderoldovernightgoalPAUSED,
noextension/revival. Final150/audit/normalexit/original510/prefs144/reportpending.
Design/latestresults csc-ai-resource-farm150-test-20261024.md; currentcontextproofs.
Older PENDINGnativeapplication labels below HISTORY; earlier pausedstudiesclosed.

# CURRENT24October new USER Farm/Plantation test150
Latesthuman resumesONLYscopedtestto150, terrainFarm0/resourcesFarmhigher,
watchnativeAIlogsvaluesANDdecisions. Olderbroadovernightgoal staysPAUSED.
Current S/active-run -> resource-farm001-150-v9, status: initial1 parity VERIFIED; later progress must read live artifacts.
PreservedINITIAL1SHA9a9e94c37183710663dae7b2a47db95c197f1e0ed571033e688c43927a9cefb2,
ZEROcities/improvements, no newmap/resourcepass/pre1replay.516/eightdeltas, Farm
conditionalprivate80 ONLYRice/Wheat/Maize/Flax, terrain/Niter/CattleFarm0;
noflatFarmrow. Pasture/Camp/Plantation80+raw40/20+care/funding/0%rulesunchanged.
Source16attemptv8ENDED0AI/econ: definitionsloadedbutexistingFarmvaluesunchanged;
independentnoeffectreview/normalexit/original510/prefs144 preserved. Serialized
attachmentcauseHYPOTHESIS; newrulebeforeanynewFarmconstruction nowtested.
NativeapplicationPENDINGuntilnewFarmcontrols; thennativejobscore/reservationvs
actualBuilderoperation/materialwork separate.15offlinechecksPASS notnativeproof.
Allimportedcode/tests/pinsFROZEN, workerEXCLUSIVETuner, no otherclient/UI/assets.
Source1changesfirst15treatmenttimingvsold16arms; comparisondescriptive/notpurecausal.
LIGHT1/25/50/75/100/125/150, Builder5,745researchminusdefeats. UIisolatedresource
Farmraw+80/terrain0guardsatclosedoutcomes; no control UNOBSERVED. Failpreservesave
beforeadvance. Gameplaygetter/CoreUI distinctionsretain; nocallbacks=decisionproof.
Monitor csc-material-care-v2-test ACTIVE15min/EACHhumanupdate, scoped150only.
Afteractual150+job/sup0+ownersabsent independent material_farm_start1_audit.py,
nativeAIlogreview/report/normalexit/original510/144prefs thenstopscopedmonitor.
No extension175/revivalolderstudies/forcedorders/improvements/actorswitch/deployment.
Design csc-ai-resource-farm150-test-20261024.md. Older PAUSED/currentlabels HISTORY.

# HUMAN PAUSED24October
Human: "let's stop here... give me an update". Goal PAUSED and actual automation csc-material-care-v2-test PAUSED; returned receipt in currentroot/human-pause.json and monitor.json. No Civ/controller remains alive; original510 and preferences144 restored. Do not launch further probes or resume native75 without a new human instruction. Investigation incomplete: native75 material-viability audit passed4/4validBoth foundations,7functioningBase/0workingBoth; zero-turn acquisition delivery control complete/audited, UIownedSugar+80 vsnewlyassigned0, Gameplayplotgetter0both lackspositivecontrol. City-level valuation test/mature175/finalovernightguidance pending. Earlier ACTIVE/currentworker labels below are HISTORY.
# CURRENT24October acquisition-signal control completed; goal ACTIVE
Current S/active-run points acquisition-signal-delivery16-probe-v2, nowCOMPLETE16,
zeroAIadvance/newworld/foundation,1rawdiagnosticpaidtile40=37own3fallback EXCLUDED.
Independent audit215pins/native446/515/flagsrestored/worldGold/unitdeclaredonly/
normalexit/original510/prefs144/allCiv+ownersABSENT. No liveworker ownsTuner now.
OwnedSugar1501 vsnewlyassigned1204: UIon +80 vs0, all6samples/twocycles; Gameplay
plotgetter0BOTH, so no positivecontrol and NOTproofnativeAIgetsnosignal.
GameEffects activeinstances/subjectsEMPTYevenUIcontrol, noabsenceclaim.
Nativecityvaluation/turntiming/controlpath NEXT, beforebackendfix/75recovery.
Failedfirstprobe phasecomparison initialvsfinal had0effects; sourcepreserved and
v2strictlychecksBOTHmatchingphases. Auditerfixedsource15budgetprefixOFFLINE.
Mature75continuationfailedBEFOREAI/econ on4paidmaterialprivategainsreload;
physical/ordinarycity+plot/AIcash/citizenparityPASS, nativecityPRIVATEalsochanged
Tamar216/Joao108. Rootcauseunproven; don'trelaxgate/blindrerun/reattachmodifiers.
Parentv7 audited75:4/4validBoth vsv6 4/5;8tiles345=206own139fallback;7Base0Both.
Mature175/decisionanalysis/overnightsynthesis stillPENDING; 7closedarms evidence
index maps8requirements, no completionclaim. Keepgoal+monitorACTIVE15min,
humanupdate EACHcheck. Docs acquisition-signal-delivery20261024 authority.
Older CURRENT/nativeworker labels HISTORY. No ComputerUse/subagents/newworld/
forcedorders/improvementgrants/actor switching/deployment. Recoveryauthorized
preserve/reconcile/never repeatambiguousfinancialeffects.

# CURRENT24October mature material follow-through
Parentv7 independently audited75:4assisted/all4exactdistrict-freeBoth; parentv6
5with1falseCityCenterSilk. Native guard removesfalseopportunity, workingBothstill0.
Counts75:14cities96pop23Q17complete10producers7workingBase7saleslinks5flags.
8tiles345=206own139fallback, source15tileincludedonce; runtime510/prefs144 restored.
Currentstudy active-run points v7/continue-075-175; SAMEtrajectory/no newworld or
pre75replay/reconstruction. State: native source75 validation PENDING; dispatch is not progress.
Same515/native446/tuning, careage reset75 explicit and censored, no timerinjection.
Parent75capture-only; firstnewcycle75once. 370researchprefix once;870through174
expectedminusdefeats. FullnonBuilder75inventory/observer0Gold UNOBSERVED; fresh
setupbefore/afterunit+Gold gatecannotfillhistoricalmissingness.13offlinechecksPASS.
AllsourcepinsFROZEN/workerEXCLUSIVETuner, no competingclient/UI/assets/newworld.
Monitor csc-material-care-v2-test ACTIVE15min; humanupdate EACHcheck. Final175/
independentaudit/normalexit/original510/prefs144/matureloganalysis/overnightsynthesis
pending. GoalACTIVE, no tests/partialpositivecompletion. Docs material-viability75-
results and material-mature-followthrough20261024; old CURRENT labels HISTORY.

# CURRENT material-viability v7 native test
Study active-run.json -> raw-resource016-075-material-viability-v7. Sup1712/worker11664/DX12Civ5728/192pinsFROZEN, exclusiveTuner. Strict16source/parentworldGoldunitsproductionprivatecitizen/native446+515runtime equality independentlyverified; actual18inactive. Onlydistrict-free supply guards change; no newweights/AIorder. Nativefixpositive/latecase75/audit pending.256guard+38configchecksPASS, testscriptsMUSTNOTrerunalive(writepins). Goal/15minmonitorACTIVE, actualreceipt currentmonitor.json. V6/oldstudiesclosed; original510restorationpendingwhilev7live. OlderCURRENTlabelsbelow HISTORY.

# CURRENT: v6 audited75/cleaned; material viability fix offline
Read study active-run.json. ALL native/workerowners absent/original510+prefs restored. Newrealbug: CityCenter-covered resources counted as future improvable supplies;1/5assisted precommit69 invalidBoth. Fixed maintained planner/guards afterexit,256checksPASS; NOTnativeconfirmed. Nextsame16v7prep515 UNWIRED/readyfalse, no nativeissued. Prior v6CampPlantation80 no material benefit75 overPasture, but AIcitizen/economic spillover observed. Goal/15minmonitor ACTIVE. Latest results doc csc-ai-resource-improvement-forecast75-results-20261024.md. Oldlive/currentlabels below HISTORY.

# CURRENT resource-improvement v6 same-source16 diagnostic
Read study active-run.json then childcontext/status/shortlogs. Sup11316/worker15708/DX12Civ18472 verified; all executed/imported sources FROZEN/exclusiveTuner. Strict native16/source/three-row proof independently verified. Nativeendpoint75; no newworld. Prior v5auditedpositive localFarm->Pasture response/original510restored; candidate515nowlive. Goal/15minmonitorACTIVE. Earlier currentlabelsbelow HISTORY.

# CURRENT resource-improvement v6 same-source16 diagnostic
Read study active-run.json then childcontext/status/shortlogs. Sup11316/worker15708/DX12Civ18472 verified; all executed/imported sources FROZEN/exclusiveTuner. Loading, sourceparity/advance pending. Nativeendpoint75; no newworld. Prior v5auditedpositive localFarm->Pasture response/original510restored; candidate515nowlive. Goal/15minmonitorACTIVE. Earlier currentlabelsbelow HISTORY.

# CURRENT audited Pasture75 result; next staged only
See session_csc_ai_tuning.md and csc-ai-pasture-forecast75-results-20261024.md. Current native owners absent/original510 restored. Follow study active-run.json; older live225 labels below are HISTORY. Overnight goal/15min monitor ACTIVE.

# ACTIVE overnight material-access investigation
See session_csc_ai_tuning.md and project/docs/research/mods/csc-ai-material-access-overnight-20261023.md. Current frozen v2game must finish225/audit/cleanup before any bounded follow-up. Offline harvest attribution/probe SQL is new unpinned work, not a live treatment.

# VERIFIED current startup: native completed cycle 4, endpoint225
Supervisor18868/worker10500/trueDX12Civ16996; exact CIM identities verified.
All91 executed pins FROZEN and all512 runtime hashes verified. Native improvement30/new work callback/Lua3 loaded, zero care errors. Worker EXCLUSIVELY owns Tuner. Native advancement confirmed; no preservation outcome claimed. Monitor csc-material-care-v2-test ACTIVE15min, progress update EACH check. Read later actual artifacts for current progress.

# CURRENT material-care v2 fresh test —23October
Human: "test game pls,15min checks". One fresh225 endpoint world830405/940411,
Tomyris0;Amanitore,Tamar,Genghis_Khan,Joao_III,Hojo; native startup/progress must
be read, not inferred from dispatch. Study Desktop/Codex/csc-material-care-v2-20261023,
active-run.json then current monitor-context/status/logs. Monitor actualid
csc-material-care-v2-test ACTIVE15min; human wants a progress update EACH check.
All executed sources FROZEN/exclusiveworkerTuner/no other nativeclient/UI/assets.
Candidate512 FOUR deltas overpretest510 (CSC_AI.sql+careSQL+careLua+modinfo).
Base30/generalBuilder50/noextraBuilder100; sustained actionablework urgency and
native material/noDistrict guards; same160/80/20. Ownfirst shortfallfallback and
0%foundations unchanged, assistedassignment not proven nativePURCHASE. LIGHT
outcomes25+225, native work/strategy/research/Builder histories. No perturn deep
profiling/newweights/orders/grants. Recovery authorized preserve/reconcile first,
never ambiguouseconomicresends/rehost. Prior v1partial170/probes/studies CLOSED.
Final225+ownerscomplete+offlineaudit/report/normalExit/allCivabsent then restore
THISpretest510 FOURdeltas/preferences144/autostartfalse, human,actualmonitordelete
and receipt. Design project/docs/research/mods/csc-ai-material-care-v2-20261023.md.
Earlier no-newgame/current labels below HISTORY where conflicting.

# Material-care log synthesis and revised source candidate —23October
Human-stopped pilot remains CLOSED partial170; monitor deleted, no new game.
Native original pins preserved; source candidate intentionally changed AFTER owners
exited. Reusable offline log_intelligence reconstructs accepted parent1..24 plus
child25..169; inspected bytecoverage no gaps/conflicts.127 actual Builder training
completions+18purchases,266 deduplicated Buildercontracts(227multicity),99CSCbuilding
contracts/42complete. Repeated FindAvailable777/Move146/Protect402 failures are
EVALUATIONS, not unique CSCjobs.150:36producers13improvedBase4improvedBoth,
11/13functioning with structural saleslinks; no actualpaymentledger.
Revised carev2/Luaversion3: blanket improvement90->30, generalBuilder50 unchanged,
remove extraBuilder100; sustainedwork +100% improvement(30->60) after safe/actionable
lastBase repair1/otherrepair2/Base develop3/Spec5/redundant8 turns. Readyage resets
on nonactionable transitions/reload; nearbyBuilder6 diagnostics NOTavailability/path.
Continuous strategy true/false counters; old empirecapacity gate diagnosticonly.
160/80/20 unchanged; native mappedresource/noDistrict guards block stale marks.
25care checks(23Lua51+2SQLreplay)+4logtestsPASS. Cold exact170 scoreprobe verified
nativebase30/newcallback/worldGold but identical recommendationrecords(cache or
serialized limit, no AI decisionproof). Separate exact170guardprobe verified
empty/district0 vs validmaterial160 privateyield, propertiesrestored/worldGoldsame.
ZERO AIturns advanced each; no rehost/reconstruction/purchase/unit/resource effects.
Latest guardhelper shadowed delta variable during filecleanup AFTERnormalexit;
independent-package-cleanup.json proves finalallCivabsent/exactoriginal510 hashes/
144prefs/autostartfalse; rawfailurepreserved. No deployment/newgame/outcomeclaim.
Durable project/docs/research/mods/csc-ai-material-care-decision-paths-20261023.md;
Desktop study guidance-v2-{score-probe,native-guard-probe}/final-restoration.json.
Earlier single-probe/running labels below HISTORY; no native work pending.

# CLOSED material-care pilot and zero-turn decision checks —23October
Human stopped native170; NOT225/250. Eight foundations/allpresent7complete,
13paid assignments685Gold=297own388fallback;845research1..169/no gaps.
Originalworker3588/sup12264 exited0; no nativefault. Same170save loaded ONCE
for isolated diagnostics: ZERO AIturns/economic/unit/resource/production effects.
31materialplots nativeprivateyield on/off/restored exact160/80/20; ordinary
sixyields/gold/world preserved.37cities/52Builderrecommendationrows incl two
marked supplies: no exposedscorechange. Recommendations maycache; no district-
site/harvest score/cacheinvalidate API found. This is NOT proof AIignores yield.
Marginal improvement80 wasn't isolated. Native logs: Campuscontract134->placed145
removed repairedWheat; many FindAvailableUnit/Move/Protect failures despiteglobal
capacity. Shortagefalse at allcheckpoints, not continuousactivationproof.
RandomEvents125 Capelinhoseruption55,19 supports lostBanana56,19 disastercause.
Through1507matchednative materialrepairs,9resourcelosses(5directdistrict,3unknown,
1probablevolcano). Post150finecarehistoryUNOBSERVED; terminal170census preserved.
NormalMenu/ExitOK/allCivabsent; exactPRETEST510 restored(3deltas),144prefs/
autostartfalse verified. No old528/artsource rollback. No currentgame/newtest.
Study Desktop/Codex/csc-material-care-v1-20261023; decision-path-verification/
decision-path-findings.json +fresh-final-parity +final-restoration authoritative.
Durable project/docs/research/mods/csc-ai-material-care-decision-paths-20261023.md.
Automation csc-material-care-test deletion receipt recorded after finalclosure.
Earlier running labels below are HISTORY; NEVER resume this human-stopped pilot.

# CURRENT recovered material care —23October
Study active-run points run01/resume-025-district-iterator-v2. Native60+ confirmed;
worker3588/sup12264/DX12Civ8996,91pins FROZEN/exclusiveTuner. Parentfailed25 on
invalid CityDistricts.Members; HOSTpoweredoff16:35UTC,boot17:13UTC/noCivcrashrecord.
Fixed native indexed iteration + realistic15Lua51fixtures, commitd08e31e pushed.
Strict exact25SHAf371f302c5837bb124c223754853d7b28e307235dd67b9d82673db7529e6c8c2
passed fullworld/gold/2physical+UI/5savedledgers/120research/nativeDB/current512.
ONEload/noAIturnreplay/recreation/newworld;25cycle completed(noactions), starts26.
Materialcare INVALID1..24; validfrom25 only. Builder25unit/charge/position parity;
oldBuilder eventprefix proved50. Firstcare50 has0errors/151nativecallbacks.
Two nativeAI REPAIR opsHash147469951: JoãoFlax2489turn28, GenghisRice1619turn36.
Flaximprovementgoneagain50; RiceFarmintact50. Preservationstillfails: Maize2563
under naturalTailors31, TamarRice1353gone35/rawdistrict13/no remainingdistrict50;
DO NOTclaimharvest or permanentWonder. No causal efficacy claim.
Independentproof currentR/independent-recovery-and-care50-confirmation.json.
Inherited2foundations/5tiles170Gold=76own94fallback. Latercountsreadartifacts.
Target225 not250; generic state live-status endpoint250 metadata is stale.
Light25outcomes, currentfunding/planner unchanged. Automationcsc-material-care-test
ACTIVE/requested15minuteupdates. Final225/audit/report/normalMenuExit/allCivabsent,
restore PARENT run01/pretest-runtime-package510 +manifest, original144prefs,
autostartfalse. Childoriginalmanifest512 is candidate, notfinalrestoration.
Keepcurrentgamegoing;noextraWorld/pinnededits/competingTuner/ComputerUse/subagents.

# CURRENT material-care v1 test —23 October
Human requested clean commits/push, strongest reviewed material-care ideas and
one fresh game with explicit15-minute updates. CSC cleanup six commits through
0d5becd; candidate71b005b pushed; civ-supply-chains skilld3a7f99/art646e007
pushed; gameplay skill unchanged/clean. All repos clean before native launch.
R=Desktop/Codex/csc-material-care-v1-20261023/run-01; declared endpoint225,
not250, common comparison and before previous observer defeat232. Native2+
verified, worker15460/sup21440/DX12Civ20880.88sourcepins FROZEN/exclusiveTuner.
Native3preservation attachments,2Builderproductioncontracts and callback1
observed; no care errors; actual AI preservation/repair response UNPROVEN.
Candidate512 over backed-up pretest510: only newSQL/Lua+modinfo. No art swap.
Own-first fallback, assisted quoted acquisition,0%foundations and light25-turn
outcomes unchanged. LastBase160/lastSpec80/redundant20 private signal; original
improvement80; live capacity-shortage strategy and any-city Builder contracts.
No direct Builder orders/grants. Work/pillage/repair/loss compact events retained.
Automation csc-material-care-test ACTIVE,15-minute requested progress updates.
Recover autonomously only after preservation/reconciliation; no ambiguous resends
or extra worlds. After225+ownerscomplete/absent independentofflineaudit/report,
normalMenuExit/allCivabsent/pretest510restore/prefs144+autostartfalse verify,
humanreport then delete newmonitor and recordreceipt. Old games remain CLOSED.
Design project/docs/research/mods/csc-ai-material-care-v1-20261023.md.
Customer comparison same225: baseline stock5worlds pooled80/325noncenteradj,
99/325eligibleQ/106links; firsttuning51/65,42/65,69links; latertuning37/56,
34/56,46links; lastown-first45/67,36/67,47links. Payments UNOBSERVED.
See csc-ai-customer-comparison-20261023.md. Do not claim general improvement.

# Final closure confirmed —23 October
Automation csc-own-first-fresh-game DELETED; app returned deleteStatus=deleted,
exactreceipt currentR/monitor.json. Partial232 independentlyaudited/reportedsaved,
normalCivexit/allabsent/144prefs+autostartfalse/current510verified. No pending
nativework/newgame/schedule; do NOTresurrectmonitor. Finalreport V/run-02-final-report.md.

# CLOSED own-first fresh run02 —terminal observer defeat232,23October

Latest study is CLOSED partial232, NOT250. Source R=C:/Users/Shadow/Desktop/Codex/csc-donated-both-diagnostic-20261023/run-02/resume-114-light-v16.
Independent partial audit verified9/9assistedcomplete+originalowner+producer,
6ownedBoth,4bothmaterialsimproved/unpillaged,15tiles940cost=263own677fallback.
51AIcities658pop/69quarters67complete/16nativeServiceflags (not transactions).
Joao route2711 acquired200 then AIplacedsameQuarter2708elsewhere; no assisted
conversion for that route. Three assisted sites lost Base; material development/
preservation and native-placement coordination remain design gaps. No causal gain.

At232, excluded player0Tomyris dead; five studied AIsalive. EndGame visible,
OneMoreTurn disabled, nativewinnernil. Shipped Autoplay return list only living
players. No disabled callback/role-switch/defeated-player reconstruction used.
All accepted effects/archived branches/source versions retained, no nativecrash.
1155research rows1..231 complete;10primary+6Builder checkpoints andterminal232.
Builder50 recovered from original rawreply offline. Dense historythrough113 then
human-requested25turn/light outcomes, so post113 losses/repairs interval-censored.

Terminal exactsave unconfirmed/noresend; verified225save and232exports retained.
Supported Menu/Exit completed,allCivabsent; original144prefs,
autostartfalse/current510hashes verified. NOold528overlay/sourceart writes/newworld.
Run report V/run-02-final-report.md; R/final-results-partial232.json and independent
audit/restoration receipts. Human informedterminalreason; delete actual monitor
csc-own-first-fresh-game after finalnotification and record returnedreceipt.
No new games or overnight schedule authorized; old studies remain closed.

# CURRENT performancev9 native95 verified —23October

Same donatedBoth game R=Desktop/Codex/csc-donated-both-diagnostic-20261023/run-01/
resume-090-performance-v9, worker10476/sup2036/SAME DX12Civ4476. Actualaccepted
rounds[91, 92, 93] mean32.0s vs priorordinary58.6s;
collection+policy3.6s excludesnativeplay/handoff.
Current95pinsALLIDENTICAL/FROZEN. No competingTuner/UI/source/assets/newworld.
240installedchecks+35Lua guardsPASS. Noautomationcreated; oldmonitorsstaydeleted.

Warm88handoff retainedworld/sites/435research. V6lostlegacydiscoveryretry, reached89
thenunsentreadonlyqueryfailure; V7fixedretry but at90firstcity foundcachetimestamp
withoutmarks invalidation consistency. V8fixedboth, completed90/actions0 then
reportermissingrun-start. OFFLINEreportermetadata repair/nativecommands0; V9
preflightsrequiredreporter+watchdogmetadata, skipsCOMPLETED90 andstarts91.
Allpriorfailedbranches/rawartifactspreserved. No load/AIreplay/reconstruction.
Exact90 world/twoUIphysical/445research/closed2ledgers passed before91.
Twofoundations/fourtiles/165donatedcharged inheritedonce; lateroutcomesreadcurrent.
Independentperformance-verification.json inR; shared doc csc-ai-harness-performance-
20261023.md. Full250/audit/restoration PENDING. Current510/resourcepassUNCHANGED.
Allsource/core/service/Hdriver/job/testpins FROZENwhileworkerownsTuner.

# Same-world performance and delta continuation —23 October

Human superseded fresh-next-game instruction: pause current diagnostic, improve
performance, continue SAME game. Oldv5cleaninactive88handoff; ownersabsent/all78
pinsverified. Shared fresh framedLSQ stops oncomplete response, no cachedIDs;
boundedread-only3attemptdiscoveryretry retained. OneGameplaybundle preserves
perturnchain/fullcurrentprimary/research/Builderprefixes; removesduplicateexport.
OptinUIcheapnativefingerprints overcachedfixedgeography, onlychanged/new/captured
cityscopes reevaluated;25turnreconciliation. Rawdelta+expandedUI/cacheage retained.
Everymutation stillfreshnativequote/legality/gold/owner/queue/0%checks/tokens.

Current R=Desktop/Codex/csc-donated-both-diagnostic-20261023/run-01/
resume-090-performance-v8; SAME DX12Civ4476; supervisor1548,worker in supervisor.
Read actualjob/live/active first. ALL executedcore/service/Hsource/testsFROZEN.
Native90dispatch; verify later progress beforeclaim. Noautomation/newworld/reload/
reconstruction/AIreplay. Twofoundations/fourtiles/165donatedcharged inherited once.
Full90world+UI+445research+closedtwoledgerparity required before90cycle.

V6optimized88cycle3.78sec then discoveryread failedbeforetransmission during89
autoplay becausefastcallback bypassedlegacyretry. Cleanupactual89inactive; no
nativefault/replay. V7fixedretry, reached90 then cachetimestamp-onlyinvalidation
causedfirstcitywide_dueKeyError BEFOREeconomic action. V8invalidatesbothmarks+
timestamp; allpriorfailedbranches/rawcommands preserved.237fullsuite+35Luaguards,
64discovery/core and66cache/material/transaction checksPASS; native88readbundle
matchedworld/435research/phase, finiteplayASTIDENTICAL. End-to-endspeedmeasured
onlyaftersuccessfulcurrentrounds. Installed510/resourcepass unchanged/noold528F.
Currentdonation remainsASSISTEDGameplayassignment+nativequoteddebit, notnative
CityManagerbuy. Alloldstudiesclosed/oldautomationdeleted/no newmonitor.
Durable detail:project/docs/research/mods/csc-ai-harness-performance-20261023.md.

# Native first donated Both acquisition confirmed —23October

Same fresh world reached native25 after the24transaction. Amanitore/Meroe,
Tailors source1100 cost25gold, Sheep Base1173 cost40gold, already-owned Dyes
Specialty1026. Total actualnativequoted assisted acquisition65; originaltreasury
48.58203125 so RAWaffordability/reserve/80pctsurplus allFAIL. Exactgrant65 and
verifieddebits65, finaltreasury48.58203125. Nativeownership and city65536 verified
forboth purchasedplots; nativephysicalcensus confirms1ownedBase+1ownedSpec.
Legalzero-progress incompleteTailorsfoundation verified; positiveunchangedcost
andqueue retained. BOTHmaterials currentlyUNIMPROVED; productivechain/Services
notproven. This is ASSISTEDGameplaycityassignment, NOTCityManagernativecommand.

Current R=Desktop/Codex/csc-donated-both-diagnostic-20261023/run-01/
resume-024-gameplay-writer-v5, worker4400/supervisor23452/SAME DX12Civ4476,
78executedpinsFROZEN/current510unchanged. First independentreceipt and material
census atR/independent-first-acquisition.json.224offline+35Luaguards+1coordinator
fixturePASS. Knownpartialfailurespreserved: oneWindowsfilenameerrorBEFOREsend;
UIcacheguard thenunsupportedUIownershipwriter. Eachunused25gift removedwithexact
ledger/treasury/ownersproof, net0/0assignments, rawhistoryretained. V5 keepsUI
read-only andusesnativeGameplayWorldBuildercitywriter, stagedfuturequote/topup/
assignmentverification/debit, no rolechange. No reload/newworld/AIturnreplay.

Unknownfuturepricesarenull(not0/affordable); requirednativefirstquote thenquote
nextafterconnector. CompareREALIZEDfullcostagainstFROZENpregrantwallet. Core
artifactfilenamesarenowWindows-safeonly, logicallabel/code/fsyncjournal/token/
onesend/playunchanged. Allrecurringschedulingremainsoff; oldautomationDELETED.
Finitecurrentjobcontinues250. Nativefirstacquisitionproofislocal, notfull250,
formalbenchmark, nativepurchasecountercompatibility orcausalgain.


# LIVE donated diagnostic23Oct: native2 verified

Desktop/Codex/csc-donated-both-diagnostic-20261023/run-01, worker10484/sup12104/
DX12Civ4476.70sourcepinsFROZEN/current510unchanged. No acquisition yet.
No competingTuner/UI/livecode/liveassets. OldautomationDELETED; nonecreated.
Read activecontext/job/live first.216offline+35Lua+1coordinator integrationPASS.

# CURRENT23Oct — donated-gold Both diagnostic (fresh game authorized)

Human requested: find revealed Both sites within3 of current AI cities, record
originalgold vs complete nativequoted source/material/connector cost and normal
budget decisions, donate that cost, acquire the route, place nativelegal0%Quarter.
New maintained service_planner.donation_diagnostic optin; directenginecityassignment
+exact nativequoted debit is labelled ASSISTED, not CityManager/nativebuy. No
role switching or RH enabled.216offline+35Lua fixturesPASS; native proof pending.
Read project/docs/research/mods/csc-ai-donated-both-diagnostic-20261023.md and
Desktop/Codex/csc-donated-both-diagnostic-20261023/run-01/monitor-context.md.
Earlier pending paid-backend question superseded ONLY for this donated diagnostic.
Previous materialpilot ended167 after hostpoweroff; alloldrecovery/T18/studywork
closed for this fresh test. Automation csc-material-first-recovery DELETED at
human request and MUSTremain deleted. No new recurring monitor authorized here.
Finite newgame supervisor is separate. Current installed510preserve/noold528F.

# Current material acquisition development — version14, 23 October

Current SAME-world `run-01/resume-131-actor-rejected-v14`, supervisor19912/
worker11220/DX12Civ21332. Read active-run.json/current monitor-context first.
Exact131 attach PASSED all19 physical+UI/fullworld/nativeDB/current510/650research
parity; accepted131→132 operation completed and133 is in progress. Sources FROZEN.

The across-frame command actor experiment proved UI can follow actor1, unlike
an instantaneous query. However restoring humancontrol0 advanced131→132 despite
ZERO autoplay/purchase requests. It is UNSAFE/rejected as purchase backend.
Canonical command_actor defaults to disabled; its only purpose is an explicitly
opted-in unsafe diagnostic. This is a technical guard, not a general recovery
permission rule. Original roles restored. Exact pre-probe131 save
SHA bed45b4cb67ef15a6fd8f02dca52475c0242e28a5ed2cb43e2b7fff8f1cf69ff
was loadedONCE; all19/world/gold/production/650research+observer prefixes match.
Raw diagnostic interval131→132 is discarded and replayed in the accepted timeline;
do NOT claim no raw replay. Preserve both branches and count accepted turns once.
No foundation reconstruction. Role query/failure/restore evidence remains archived.

Native tile purchase remains unconfirmed; current capability=false records
unavailable buys without consuming another legal foundation choice or retrying
an ambiguous command. Same material-first v2/realwallet/net/reserve/connector
policy, no strategy/Service/customer matching, newweights or gameplay assets.
Exact post-cycle25-turn saves preserve committed sites. No ownership setters in
current run. A human design choice is pending in P/acquisition-backend-choice.json:
keep native command only, or test paid assisted acquisition(native quote + real
negative treasury change + direct city assignment).12 actualLua offline fixtures
pass in H/paid-acquisition-proposal; it is NOT installed or invoked natively.
Do not ask the question again. Recovery/current game continue without waiting.

Reusable service_planner.benchmark_report adds assisted/natural physical-site
cohorts(captures remain assisted), observed improved material-link endpoint and
sampled-checkpoint retention, coverage/missingness, accepted purchase ledger,
and excludes privateYIELD_CSC_AI_* from economic yield totals.193 installedchecks,
35 Lua guardfixtures and3 actual driver handlerfixturesPASS, not nativebuy or
fullgameproof. Through130:19assisted/12complete/9producerbuilt/15ownedBase/0Both;
25natural/24complete/16producerbuilt/5ownedBase/0Both. ImprovedBase producer proxy
4of9 vs3of16; different ages/interventions, NOT causal gain.96..13035checkpoints:
9of9 initially improved-owned links present at endpoint,8of9 present at every
observed checkpoint; this small cohort does NOT mean all materials are secured.
Exact Service gates/transactions and common baseline benchmark remain incomplete.

Current510 unchanged neverold528/F. Old studies/T18/Servicepilots CLOSED. Recovery
authorized by default, no routine permissiongate; never blind-repeat ambiguous
mutations or rejected role switching. Goal+monitor csc-material-first-recovery
ACTIVE; paid acquisition and250/audit/final restoration still outstanding. No
ComputerUse/subagents/generalQA/deployment. Finepre67coverage missing and76
planner omission explicit. Future matched baseline has normal CSC+resourcepass
ONLY, remove all AI interventions; current changing-policy pilot is not baseline.

# CSC Memory Index

- [Agreed CSC AI benchmark](../project/docs/research/mods/csc-ai-benchmark-metrics-20261022.md) — Baseline is stock nativeAI+normalCSCgameplay, NOAIintervention. Sharedresourcepass ONLY commonexperimentalintervention; removeALLlegacy/privateplacement/improvement/Builder/pseudoyield/research aids aswellasnewplanner/purchases frombaseline. Matchedinitialmaps/read-onlytelemetry; sixheadline metrics+guardrails accepted. Currentrun02 remainsunchangedtunedpilot; noextra benchmarkgameslaunched.


- [ACTIVE: Service-aware planner v1 NEW run02](../project/docs/research/mods/csc-ai-service-aware-foundation-planning-20261022.md) — HumanclosedCiv/abandonedT18/requestedNEW. Native7verified, trueDX12Civ8836/sup10980/worker1804 running/exclusiveTuner/frozenpins. Seeds830304/940310/Tomyris0+fiveAI Ancient→250/currentbuildunchanged;64offlinechecksPASS, nativeplacement/purchaseconfirmationpending. MonitorACTIVErun02; nooldT18loads orold3worldrecovery. run02/monitor-context authoritative.


- [Closed dynamic-foundation study](../project/docs/research/mods/csc-ai-dynamic-foundations-three-games-20261021.md) — Human closed22Oct: partial1/240, full2/250, partial3/lastverified60. All528runtime/144mod settings restored; source5fixes preserved; monitor DELETEDconfirmed. No more study recovery. Service-aware planner v1 is separate,59offlinechecksPASS/native integration pending.

- [Windmill tower](session_windmill_tower.md) — 24 October r044: split cloth panels with four rungs per blade visible from both sides; eight cloth-covered rungs removed. Fresh sail AO only; weathered canvas/tower/CON+PIL/placements/8s clip preserved. Installed1584v intact/1034v CON+PIL; source/native/cook/241-frame motion and clearance pass. Front/back previews inspected; live AE/game pending. [Handoff](../project/docs/art/windmill-tower.md).

- [Bakers mill unlocks](session_bakers_mill_unlocks.md) — 21 October: approved Water Mill → Engineering/Classical and Wind Mill → Machinery/Medieval; design, SQL and matching Tailors reference hash updated. Offline row-diff/schema/style checks pass; source only, build/game/site publication pending.

- [ACTIVE: three Ancient guidance candidates](../project/docs/research/mods/csc-ancient-guidance-three-games-20261021.md) — Explicit user chose THREE new guidance games/no new controls. Ancient1→250, three established seeds/rosters, legacy preferences removed in temporary installed overlays, player0 explicitly excluded. Supervisor24448/worker12216 exclusively own Tuner; evidence Desktop/Codex/csc-ai-ancient-guidance-20261021. Follow-up csc-three-ancient-guidance-games ACTIVE. Historical comparisons descriptive only; known restart gap retained, no baseline deployment.

- [Lua comments](session_lua_comments.md) — 21 October: 35 active Lua files reviewed, 31 documented; intent, SQL bridges, multiplayer ordering, UI integration and engine quirks. Executable tokens unchanged; syntax/offline suites pass with existing contract blockers retained.

- [SQL readability](feedback_sql_readability.md) — 21 October: guidance promoted to CSC skill entrypoint; 1–6 columns aligned, 7+ vertical. Formatter and localization generation share it; active SQL pass preserves tokens and SQLite results. Baseline validation blockers recorded separately.

- [Long CSC research-guidance comparison21Oct](../project/docs/research/mods/csc-long-guidance-comparison-20261021.md) — COMPLETE exact250/895 each; Services18→12, Naval5/5both, natural restart gap and unintended autoplay0 exposure recorded. Baseline/prefs restored; automation deleted. Historical result, not currently running.

- [CSC research-influence findings21Oct](../project/docs/research/mods/csc-research-influence-findings-20261021.md) — Automatic series ends with terminal evidence: Quarter/material-aware native civic valuation works, zero idle + inert private channel proved; explicit Disqualifier/Forbidden withdraw scores but no re-adoption after recovery in probes. C12 audited61source122installed46RST4RH/80obs+85states per arm/144prefs+accepted SQLLua restored. No release candidate/natural validation/deployment; restart/UI/lifecycle gaps remain. Follow-up deletion recorded in heartbeat.json. See session_csc_ai_tuning.md.

- [Multiplayer runtime hardening](session_multiplayer_hardening.md) — 20 October: deterministic writes, host-authorized route snapshots with revisions, and shared gameplay turn reconciliation; 64 offline tests, policy220/parity1465 pass. Source only; no games/build/deployment; native multiplayer pending.

- [Storage ground pivot](session_storage_ground_pivot.md) — 20 October: accepted Base 03 setup extended to all six Storage L variants/twelve district placements, split donkey on all eight delivery placements; cargo unchanged. Placement/state checks and both platform cooks pass. Reported in-game pillaged disappearance not reproduced in saved-asset preview; runtime recheck pending.
- [Water Mill fixed flour](../project/docs/art/water-mill-fixed-flour.md) — 20 October: both variants share geometry with building-side flour baked at saved placements; carts/cart loads remain attached, material mappings preserved. Editable original updated with backup. Native/source/state/preview checks and both platform builds pass; in-game riverside check pending. Cafe wall assembly was also centered with compensated parent offsets (see ground-pivot session).

- [Policy adjacency returns](session_policy_adjacencies.md) — 20 October: Bakers/Tailors returns double per adjacent owned Quarter under the matching six vanilla cards, including direct uniques; native/custom placement totals merged numerically. Focused 220 cases and historical parity pass; rebuild/game review pending. Full Tailors validator retains two prior source/material blockers.

- [Building tooltip stat omission](feedback_tooltip_engine_stats.md) — 20 October: M&C + Garden Café override fixed; every production-building variant now checked by generation and shared pattern validation. Keep engine-rendered stats out of authored descriptions.

`memory/` is agent-facing scratch/reference, not the durable home for collaborator-facing project truth. Durable notes should live in `project/docs/` or public `docs/`.

This folder was cleaned in June 2026: stale session notes were removed, and reusable implementation notes were promoted into durable docs.

## Active notes

- [Civic modifier investigation20–21Oct](session_csc_ai_tuning.md) — TERMINAL EVIDENCE, baseline restored. C1/C4–C9 selective valuation and inert channel proven; C10 callback-only persists; C11 disqualifier and C12 Forbidden stop value but do not restart. C2A inconclusive; harness failures preserved and bounded. Final human report above; do not resume automatic tests or deploy diagnostic200 weights without new direction.
- [Civic unlock investigation20Oct](session_csc_ai_tuning.md) — STOPPED at mechanism gate: native goals strongly steer research (T2selected4vs0/completed3vs0); staticfavorites+50%work, strategyCivicsnull. T3 Extra gate works but first12callsno playerargs and 1turn follow-up did not establish reliable late-goal withdrawal. Both16roundprobes audited, no worker, baseline/prefs144/files restored. No T4/T5/natural6games. Final human report project/docs/research/mods/csc-native-civic-goals-findings-20261020.md. Follow-up DELETED confirmed; no further automatic games.

- [AI+ review20Oct](session_csc_ai_tuning.md) — static research same1/0; native tree investigation reveals Add Goal Tech accepts Civics and native contract wiring, distinct untested guidance lead. Trigger/cancel feasibility unresolved. Builderanycityproduction flag confirmed; no games/tuning changes.

- [Real Strategy review20Oct](session_csc_ai_tuning.md) — installed1617282434 uses same research pipeline; historical techF1bug/civicF0inert distinction. Offline Civic5002candidate scores incl327Naval identical across cleanarms. Next proposed positive civic reproduction in originalRSTcontext plus researchscorecontrol; no games launched or tuning changed.

- [Clean research strategy comparison20Oct](session_csc_ai_tuning.md) — COMPLETE: sham/stock/custom each1/5 Naval (Germany78), all400 civic histories identical;9–15natural decisions/AI after activation across80Online rounds. Independent6case native/archive/parity/cleanup audit PASS; positivecontrol not established. V1sham recovered without replay, missing endpointcensus explicit. Source/installed/prefs restored, worker exited, follow-up DELETEDconfirmed; no further games.

- [Astra research audit20Oct](session_csc_ai_tuning.md) — user-requested review found no verified civic reset after setter and residual unlinked research items in fixedOFF/ON; consumptionunknown. Prior null-choice results retained with limits. Recommends clean sham/stock/custom strategy comparison at a natural civic decision; NOT launched. Reports corrected.

- [CSC extreme fixed civic test](session_csc_ai_tuning.md) — COMPLETE19Oct retry-02: Value10000 gives no observed change,1/5Naval botharms/Germany78; full60row histories identical and match priorValue0. Initialworld/census/nativeexactrow/44source+122installed hashes/142prefs/autostartfalse/d4f restoration pass. Worker exited; follow-up DELETEDconfirmed. Startup blocker was competing FireTunerGUI; no further tests scheduled.

- [CSC visible ON continuation](session_csc_ai_tuning.md) — COMPLETE19Oct exactly250, all3404tiles revealed/visible viewer0; Civ left open. extended-250b endpoint/native save hashes/census pass;6players39cities,890unique research rows72–249, explicit missing71.142prefs/autostartfalse/source-installed SQL restored. Worker exited; follow-up csc-visible-game-to-250 DELETEDconfirmed. Synthetic fixture viewing extension, separate from matched fixed control and natural baselines; no new games scheduled.

- [Cafe prop scene](session_cafe_prop_scene_redo.md) — revision09 fits limestone paving to saved wall assembly and road05; B/H updated, AE prop edits preserved. Active decal master and PNGs now in `3D Art/Decals`; moved-image links repaired, validator passed. Atlas r035 unchanged. Handoff: `project/docs/art/cafe-regular-prop-delivery.md`.

- [Bakery prop-scene redo](session_bakery_prop_scene_redo.md) — revision08: oven UV3 uses original CSC_Atlas_E coals, shared material switched;49 emission flags disabled across20 affected ASTs to prevent stray glow. Geometry/othertextures/placements preserved; Currentr034 unchanged. Sources08 and evidence in bakery-props.md; cook/game pending.

- [Bakers completed Quarter bases](session_bakers_completed_quarter_bases.md) â€” Wind/Water bases 10/11 require all three service flags, reusing the shared art bridge and Tailors pattern; source checks pass, build/game review pending.

- [CSC map lab and native luxury study](session_csc_map_lab.md) — v4 Tailor2x Base-only/4x both+scaledfloor DEPLOYED and native-tested: six fresh paired Standard/Abundant maps, all targets/quantity/replay/pins pass. Tsites Std200/12,208/28,198/12; Abund199/24,232/24,172/44. Added73/94copies(total167). Original141flags/autostartfalse/diagnosticsfalse restored. No activecontroller. Report csc-tailor-density-native-20261017.md, fullresource inventories. Historical140-entryviewer unchanged.

- [CSC AI baseline](session_csc_ai_baseline.md) â€” COMPLETE: ten Online/Prince games to250, five vanilla Standard and five TAR-enabled Standard;110snapshots/20saves/115installedfiles verified,141originalmodflags/autostartfalse restoredfresh. B/Tcomplete259/132vanilla,252/133TAR;Basechosen153/287B,24/62Twhereavailable;Baseimproved32/115B,4/19T. Current report csc-ai-paired-standard-20261016.md; noAIchanges,noactivecontroller. Excludedtrial and game6same-turnweather/save recovery documented.

- Material returns: Henno confirmed during AI baseline work on 15 October that the prior material-return bug report was false; the mechanic works. Historical QA uncertainty is superseded.

- [Relationship icons and service labels](feedback_localization_relationship_icons_and_service_names.md) â€” category icons required across visible text, except plain Civilopedia chapter headings; MCUIS names omit venue suffixes. Shared contracts and generator checks enforce both.

- [Terrain-aware QA / manual handover](feedback_csc_terrain_aware_qa.md) â€” Henno is testing manually; automated game runs deferred. Terrain-aware planner draft is untested; qualify old ocean/forced-terrain evidence.

- [Scope and reuse](feedback_csc_scope_and_reuse.md) â€” audit across Quarters; prefer proven patterns and stronger contracts/validators over unnecessary new gameplay systems.

- [Gameplay QA trial](session_gameplay_qa_20261015.md) â€” expanded Tailors report: five confirmed defects; native auto-start works; five fixes now authorized. Follow the linked fix report for current verification and preference-restoration status.

- [Tailors completed Quarter base](session_tailors_completed_quarter_base.md) â€” all-three-flags base and Stage4 Fashion House alternate wired; source/logic checks pass, rebuild/game review pending.

- [SV interior outlines](feedback_sv_interior_outlines.md) â€” 14 October: thicker black contours around whole props and major building parts; keep small surface detail quiet.

- [Tailors storage direct-wall trial](session_tailors_storage_direct_wall.md) â€” Astra rebuild selected; new storage family now published with a shared 512Â² quadrant, canonical atlases and archive-bound backups; state UV/runtime integration pending.

- [Fashion House mustard dress](session_fashion_dress_mustard.md) â€” gown/sleeves recoloured; atlas r024 and native UV-only update installed, AE placements preserved.

- [Fashion House coach](session_fashion_coach.md) â€” revision 02, 937 exported vertices, standalone AE asset and shared atlas r023; fine trim removed per Henno's feedback.

- [Prop detail in paint](feedback_prop_geometry_detail.md) â€” Henno's coach feedback: omit small trim geometry, including seat rails; spend geometry on the main shapes, openings and support.

- [No Civilopedia referrals](feedback_localization_no_civilopedia_referrals.md) â€” player-facing text states information directly; never tells players to consult another page for requirements/effects/details.

- [Tailors Stage 4 Tourism](session_tailors_stage4_tourism.md) â€” all four services changed to +2 Tourism per supplied Fashion House; text and automated checks updated, in-game review pending.

- [Tailor garment rack](session_tailor_garment_rack.md) â€” wall rack and three garments extracted as one installed asset; 312 vertices, native readback and saved-source checks pass.

- [AE-owned 3D assembly workflow](session_ae_owned_art_workflow.md) â€” 13 October: skill workflow overridden; saved-AST icon/SV renderer delivered and repeatable on Textile Workshop. AE owns placement; selective geometry export remains future work.

- [Level 1 open ground interior](session_level1_foundation.md) â€” requested intact and S CON+PIL kit thresholds/floors removed, inward foundations completed; both FGX/GEO pairs installed and native readback verified.

- [Storage AE crash investigation](session_storage_asset_crash.md) â€” AO2 DDS header fixed and user-confirmed; six extension attachments restored; automatic full-dump capture runs at sign-in and re-arms after AE sessions.

- [Storage S/M AO rebake](session_storage_sm_ao_rebake.md) â€” four sources + canonical AO2 PNG rebaked in existing regions; CON+PIL UV2 repaired; all four FGX/GEO pairs and AO DDS installed, native readback verified.

- [CSC AI feasibility](session_csc_ai_feasibility.md) â€” native virtual-yield placement precedent, custom preview/AI boundary, exact material and builder scoring experiments still needed; research only.

- Supply-chain trial v3 (31 October): human confirms v2 visible across borders,
  but thin/fast/offset. V3 uses private native PathOverlay for filled chevrons or
  trade-route pattern: width18/repeat32/scroll.13/alpha224, source-centre->target.
  SetStyle("trade") /("chevrons") events enable mode; Enable(false) restores normal
  pressure waves. Default off. Working-chain/yield data unchanged. Full suite and
  native cookPASS; native v3 visual QA pending, fullartrebuild required. Earlier
  v2 hosting/geometry notes below HISTORY. No game/install/settings changes.
- Latest fill opacity (31 October): unimproved Base30% (#7a3700), other
  unready sites20%, all ready60%. Both surfaces share palette; separate 30%
  BaseUnready sprite mask keeps fallback correct. Full regressions pass;
  source/art rebuild needed. Earlier blanket20/60 notes below are historical.
- Midpoint trial v2 (31 October): human saw no lines; Lua.log confirms v1
  enabled=true/2workinglinks/no trial error. Hosting/clipping hypothesis patched:
  normal UI context, full-screen WorldViewControls parent, explicit/resized frames,
  nonzero seed lines, Ready guard preserves native arrows if no usable host.
  Added loaded-v2/received-links/host/first-frame metrics. Full regressions PASS;
  native v2 visual QA pending. No art changes/cook needed or live game action.
  See latest session_quarter_lenses.md/current overlay docs; do not claim v1 drew.
- Latest Quarter arrows/Base (31 October): Base now #7a3700; native arrows use
  original recovered mip texture/private width14 (70% of20), clean native cook.
  Main mod has opt-in world-line midpoint chevrons (25%-75% path), enabled by
  LuaEvents.CSC_QuarterFlowTrial_Enable(true) in a UI console; false restores
  native. Default off; source/geometry/lifecycle verified, visual QA pending.
  See latest session_quarter_lenses.md and current overlay rendering docs.
- Current Quarter UI palette (31 October): both lens/placement use Base #7a3700,
  Specialty #ea8706, Sales #b6a835; 20% unready/60% ready, opaque outlines/legend.
  All eight Quarter identity colours are mapped (Bakers green, Tailors purple),
  replacing earlier white. Flow colours use the exact user hex palette, replacing
  native aliases. See latest section of session_quarter_lenses.md; older notes
  below are historical. Full regressions/cook pass; normal full-art rebuild needed.
- [Quarter lenses and placement](session_quarter_lenses.md) — 30 October: native arrows visible but backwards; corrected pos1source/pos2target (Farm->buyer Quarter->customer). Latest states10%unready/50%ready everywhere, including white Quarters; opaquewhite Quarter edge; real Stage2/3/4 building upgrades Quarter, hidden flags excluded. No unreadygrey; legend8native swatches. Native wave call only plot endpoints/speed/colour/type, no scale/free offsets. Flow/ownership/pillage/gates and cache tests pass; revised playback QA pending. Clean art cook, no install/game changes.
  31Oct opacity correction: native Appeal forcibly replaces alpha with0x80;10/50palette alone neverchangedmanualstrength. NewprivateFill Texture/HEX_GEO layer bakes10/50intotwo masks (26/128), preservesopaqueedges; nativeonlygrey. PlacementRGBApathunchanged, humanhasnottestedplacementyet. Actualclampfixture/fullsuite+cleanXLP/ArtDefcookpass; rebuildart/restart/nativeappearancepending. See latestsessionsection/evidenceindurabledocs.
  Latest31Oct: humanconfirmsopacityimproved/Tailorsfine, Bakersflickersstationary. Removedunchangedsprite/backgroundteardown via exactassignmentcache; forcedsettlednativebackgroundrepaint preserved. Readyfills70%bothviews/unready10%, DDS178/26; newrebuilddebugflags and fullregression/cleanartcookpass. Nativeflickercorrection/70%QA pending, noinstalls/gamechanges.
  Newest31Oct:20%unready/100%ready (DDS51/255), sharedtexturefillstyles nowalsoin independentCSC_QuarterPlacement_Fill; legacyBorderOverlayfallbackonly. Territory/nativeplacementrules preserved. Fullsuite/cleanartcook/package615PASS; nativeplacementappearance/priorflickerQA pending. Noinstall/gamechanges.
  Later31Oct RESEARCHONLY:humanconfirmsstablemanual,but20/100contrastweak. InstalledBLPmatchescook, inputalphaisnotverifiedfinalopacity. MoreLensesitselfnotesalphanoeffect/usesAppealRGBgroups. NewverifiednativeHexHighlightOverlay+HighlightColoredHexes preservesRGBAwithoutAppealclamp, shippedBlackDeath/WB. Recommendnext20/50trial/privateowners/cache+spritefallback; NOTimplementedyet. See latestsession/durableoverlayoptions.
  NEWEST31OctAUTHORIZED/IMPLEMENTED: nativeprivateTintlayers nowprimarybothviews,20/50requestedRGBA/channel0/exactassignmentcache,Sprite+legacyfallback retained. EmpireandCSCdualcheckedfixedbyclearingotheractualmenuradiosinclnestedmodrows/settledcallbacks. Fullnew+fallback/nativePlotInfo/More/hotkeys/teardownsuite+cleancookPASS/package615. Nativecontrast/menufixQA pending; noinstall/gamechanges.
  Latest31Octstyling: sameDirectHexHighlightmethod now20unready/80ready bothowners; fallbackDDS51/204. FullsuiteincludesstrongalphasignedRGBAandpasses; currenttooltips/debug/docsupdated. Menufix/cache/territoryunchanged; nativeQAafterbuild/restartpending.
  NEWEST31Oct:humanaccepts20/80appearance; placementnowincludesSELECTEDCITYtoo(allrelevantrevealedentries). Oldoutside-city-onlyconstraintREMOVEDbyexplicitrequest. Nativelegal/purchase/masks/standarddistrictsunchanged; bothTint/fallback/More/fullregressionsPASS. Lua-onlychange/noartcookneeded; rebuild/reloadreviewpending.
  Lateststyling31Oct:20unready/60ready replaces20/80, samedirectrendererbothviews/selectedcityincluded. FallbackDDS51/153,tooltips/debugupdated; fullsuitePASS. Otherbehaviourunchanged.
  Latercrash31Oct:actualDMPGameCoreSetFocus->CitydefaultDistrictNULL->read0xc0; humanconfirmsCityCenterdeleted. NotoldHavokradioexitfault. Archiveddump/logs+genuineunwind; nochanges/gameactions. ExtraGreenmaybedamagedcitystaleUIorAppealcarryover; validintactCityCenterretestneededbeforelensfix. Reportcsc-lens-switch-crash-20261031.md.

- [Storage animation research](session_storage_animation_research.md) â€” v12 deck aligned to sled runners and gait, geometry-only update; v11 clip retains Cargo_TipUpright 90-degree sack lift and concealed rightward reset. Native/clearance checks pass; AE/cook/game review open.
- [Storage L open interior](session_storage_interior.md) â€” open upper floor/inward walls, foundation entrance extensions and 0.9 resize exported; current AO2 DDS already refreshed. CON+PIL later.

- [Bakers flour replacements](session_bakers_flour_integration.md) â€” original names retained; 156 placements updated; vertex savings and cook evidence in the durable report.

- [Stage Manager service-icon studies](session_stage_manager_icons.md) â€” four venue variants; latest crossed ballet shoes and tilted microphone head, with 100%/80% layers and review paths.

- [Fashion House export](session_fashion_house_export.md) â€” revision 12 exported and installed; authored paving, native vegetation bindings and unused material-slot fixes.

- [CSC adjacency replacement](session_csc_adjacency_replacement.md) â€” bundled first implementation, parity/live yield evidence, clean reload check and test preference restoration.

- [Expanded art merged into CSC](session_art-pack-merge-20261007.md) â€” six variants, shared Service gates, current ModBuddy setup and export repairs. [Art Pack split trial](session_optional-art-pack-test.md) is historical; current ownership is in [expanded building art](../project/docs/art/expanded-building-art.md).

- [Bakers Storage_L rev 01](session_bakers-storage-l-rev01.md) â€” additions + 27 reused props built; crane (animated) next; PIL/CON+PIL/AO/flour cataloguing open.
- [Reusable prop library](project_reusable-prop-library.md) â€” initial 33-asset Blender library delivered; preserve source identities/transforms/materials; source Construction/Pillaged behavior catalogued.
- [Pantry plant intake](session_pantry-plant-review.md) â€” 47 approved vegetation assets added to the live library; selection, verification and review-package paths.

- [Quarter building art plan](../project/docs/art/quarter-building-art-plan.md) â€” agreed 12 September 2026: retain Hennoâ€™s kit, Quarter roof/beam colours, assistant-built chunky prop scenes, storage/crane animation, Industrial Era variants and later cultural additions. [Internal docs index](../project/docs/README.md); studies now live under `project/docs/research/`.

- [Art Dropzone location and catalog intake](project_art-dropzone.md) â€” current Google Drive art/output root; research catalog scope and validation notes.
- [Civ VI 3D art skill development](../project/docs/research/art/civ6-3d-art-development.md) â€” first portable skill draft, texture-generation directives, trial plan and tool assessment; blacksmith 1,491-vertex Asset Editor parity confirmed by Henno.
- [Blacksmith v5 texture refinement](session_blacksmith_v5.md) â€” latest blend/package paths, authored relief, generator changes and validation.
- [Civ VI shape hierarchy feedback](feedback_csc_shape_hierarchy.md) â€” chunky structural forms must read in clay; bargeboard thickness must be measured across the slope.
- [Working Files reachable from Mac](project_working-files-mac-access.md) â€” Shadow's Working Files syncs via Google Drive `Other computers/My PC/`
- [Art performance & material architecture](project_art-performance-and-materials.md) â€” revised evidence boundary: resource discipline and geometry budgets; no measured universal Civ VI bottleneck ranking.

## Promoted docs

- Dynamic art properties â†’ `project/docs/art/dynamic-art-properties.md`
- Bakers service notification UI â†’ `project/docs/integrations/bakers-service-notification-ui.md`
- ComfyUI icon implementation notes â†’ `project/docs/art/2d/icon-pipeline-implementation-notes.md`

## Resolved feedback

- Decal geometry visibility feedback was applied to the generic `civ6-gameplay` skill: `DecalGeometry` supports normal `GroupStates`; the limitation is reveal-animation keying, not general visibility.

## Local tooling lessons

- Attachment orientation correction (14 September AE screenshots): AST `m_orientation` is radians; AE displays degrees. Serialize `radians(-Blender_Z_degrees)`, not negative degrees directly. Prior exporter tests repeated the wrong degree formula and missed visible rotation errors. Unit scales within 1e-6 of 1 may be serialized as exactly 1; keep intentional non-unit scales. Bench dark-wood/UV work was explicitly deferred and reverted; focus remains placement parity.

- Scene export owns its TileBase templates; no existing output Workshop AST is required. Revision-08 metadata maps to bundled `level1_small`. Henno clarified 14 September: normal runs must install FGX/GEO/AST and merge the XLP, reusing existing MTLs. The runner now installs by default; `--no-install` is the opt-out. CSC defaults use explicit existing-material bindings and reject unmapped materials. Earlier 13-DDS preview runs predate this preference. Details: [scene exporter](../project/docs/art/blender-scene-export.md). Use local `project/tools/directxtex/texconv.exe` when texture conversion is needed; the old CivNexus6 copy fails at startup. Provenance/checksum: [DirectXTex](../project/tools/directxtex/README.md).

- Shadow's normal Windows environment has Python installed at `C:\Users\Shadow\AppData\Local\Programs\Python\Python312\` with the launcher at `C:\Users\Shadow\AppData\Local\Programs\Python\Launcher\py.exe`. If Codex command execution cannot resolve or run `py`/`python`, describe it as a Codex sandbox/runtime limitation, not as "Python is not on PATH" for the user. For Codex-side tests, use the bundled runtime at `C:\Users\Shadow\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe` unless the user's local Python environment is specifically required.

## Active implementation reset

- Tailors contract-first restart â†’ `session_tailors_contract_restart.md`

## Removed stale notes

- old session startup order;
- obsolete project notes location pointer;
- Q2 2026 roadmap snapshot;
- old memory-discipline feedback now superseded by repo documentation boundaries;
- CivAssetForge viewer prototype notes, which belong with the separate CivAssetForge repo rather than CSC memory.

- [Tailor lean-to atlas propagation](session_tailor_leanto_atlas.md) â€” both variants/state previews remapped, CON+PIL normal shading fixed, square cobbles synced; complete 11-FGX re-export installed and verified.

- [CSC map setup preferences](feedback_csc_ai_map_setup.md) â€” future AI tests Online speed and Abundant; map surveys need counts rather than native saves. Fifteen-map [resource comparison](../project/docs/research/mods/csc-map-material-opportunities-20261016.md) complete for all eight Quarters.

- [CSC AI tuning](session_csc_ai_tuning.md) — COMPLETE19Oct single250: [result](../project/docs/research/mods/csc-ai-improvement-research-20261019.md). Improvement-owned80 + Lua/native Service research, Builder50/improvement90 fixed. Common225 BBaseimproved9/17→16/19,T2/4→3/3;Growth6→13,Housing4→5; sales48/70→34/56. Research still noNavalby225;2lateadopters250,all5BaseTailorslackLighthouse. Final17/20B+5/5TBase improved,25Builders49cities; exact250/no gap/allchecks/prefs passed,38source122installed hashesverified, autosaves250retained/namedfinalunconfirmed. War/renderer/combinedtreatmentlimits; experimentalcandidate. MonitorDELETEDconfirmed; no furthergames. Historical sales audit appended to baseline report; prior Quarter-owned run ended251/export225, preserved.

- 19Oct [Medieval research check](../project/docs/research/mods/csc-ai-research-priorities-20261019.md) CLOSED at3attempt cap (2setup failures,1validcomparison): identical OFF/ONcivic histories; Naval1/5both, Germanyturn79. Native strategy Following all5 proves activation, no choice response at180/120. NO250game launched. Restored previous0researchweights/source SQLd4f565..30a1,142prefs/autostartfalse verified; monitoringDELETED. Prior5games remain deferred.

- [Fixed civic control](../project/docs/research/mods/csc-ai-fixed-research-20261019.md) COMPLETE19Oct v3/retry-02: ON+OFF freshMedieval bothcompleted, exact60rows each; identicalchoices, Naval1/5both/Germany78. Fixedrow/nativegate/world/census/sourcearchives verified. Controllerresilientreadretries tested;142prefs/autostartfalse/SQL restored. MonitoringDELETED; no250/all6scope. Prior2harnessfailurespreserved.

- [Civic unlock tests](session_csc_ai_tuning.md): static favorites raise scores about 50%; historical Value10000 equals Value0, so Value is not a demonstrated strength knob. Dual gate OFF recovered offline after report-only empty-map error (all40 observations/hash/native/prefs gates pass); v2 PID16044 runs ONLY missing ON. SQL/callback unchanged; one branch repair consumed. Series and follow-up remain active.

- [Civic unlock series](session_csc_ai_tuning.md): dual trait+strategy gate AUDITED null (134.1 both; OFFfalse/noFollowing vsONtrue/Following71), so trait path is unconditional here. T2 prototype1 district prerequisite goal pair now launched PID15676, `t2-district-goal-v1`;20 rounds, common diagnostic Bakers/DivineRight prerequisite and demand, only native DesiredCivics binding differs. Actual civic-goal acceptance is required; no claimed Lua create/cancel path. Up to2T2prototypes, no T2repair used.

- [Civic native-goal breakthrough](session_csc_ai_tuning.md): T2 district pair AUDITED: goals accepted5/5ON vs0, DivineRight selected4 vs0/completed3 vs0 in71–90; primaryGermany notselected. At72 ONLY2/55scoreschanged by exact requested district PresentValues10930/11159. Traitfavorite50% and strategy-list null remain separate. All archives/parity/100obs/prefs144/files restored. No worker. Next T3 offline supported LUA Script Condition callback/contract gating; official CivRoyale targetInfo.Extra pattern found, player payload/withdrawal unproved.

Long guidance pair: OFF exact250/895 observations recovered offline after localization-only validator failure; one controller repair consumed. ON-only continuation supervisor4108, sibling .v2 logs. Concurrent UNINSTALLED worktree edits preserved; archived original-installed AI baseline is authoritative for pair. See project/docs/research/mods/csc-long-guidance-comparison-20261021.md and evidence study/controller-recovery-v2. No OFF replay or deployment.

Long guidance pair COMPLETED exact250/895 each; no candidate deployed. Dynamic valuation works but Services18→12, Naval5/5both; Opera0→2 completes were nevereligible directguidance. Restartgap reproducedNubia88stop/94ready/noadopt. Scope defect: autoplay0alsofollowedtwochannels, metrics1–5notuntreated0. Baselineinstalled/prefsrestored/concurrentsourcepreserved. Fullresults project/docs/research/mods/csc-long-guidance-comparison-20261021.md; no furthergames/QAframeworkwork.

Completed long-pair follow-up csc-longer-guidance-comparison DELETED (app confirmed), saved heartbeat.json. No automatic games remain for this comparison.

NEW AUTHORIZED three Ancient guidance candidate games (no freshcontrols; explicit userchoice3only), legacyresearchcleanup/testoverlay, player0scopefixed. Plan project/docs/research/mods/csc-ancient-guidance-three-games-20261021.md. Offlinegatespassed; awaitinglaunch. Historicalcomparisonsdescriptive; no unrelatedQAframeworkwork.

Ancient3candidate series launched supervisor24448/worker12216; follow-up csc-three-ancient-guidance-games ACTIVE/confirmed. Nativeautoplay pendinglogconfirmation; stage/status authoritative, workerexclusiveTuner.

Ancient3series Game1COMPLETE/audited250/1245:Naval5/5by89(onlyNubiadirecteligible),Services16/60Q/41cities642pop/21Builders50charges. Game2running/worker12216exclusiveTuner. Native re-adoption nowOBSERVEDGermany37→57/Greece66→86, both20afterstop; previousrestartgapmaybedelay, notpermanentbug (hypothesisnotverifiedrule). Report project/docs/research/mods/csc-ancient-guidance-game-01-20261021.md. Reporteachcompletion; remaining2only.

Ancient3series Game2COMPLETE/audited250/1245:50cities697pop69Q/10Services(8Growth1Housing1CafeTourism)/23Builders56charges. Naval5/5by91(3directeligible);Opera3/5(onlySejongdirecteligible96→213), materialsstillbottleneck. NO recoveryopportunity, notfailedrestart. Game3started SAMEworker12216. Deliveredreports1,2; report3+combinedwhencomplete. See project/docs/research/mods/csc-ancient-guidance-game-02-20261021.md.

Ancient3series COMPLETE/audited all3×250/1245; Game3stats46cities641pop63Q/13Services/24Builders59charges. Nativeidentical/prefs144/autostartfalse/originalinstalledAI+120othersverified. Naval15/15butdirectadopters6/15;Opera6/15; placement/materialgates stilllimitServices. Re-adoptionpossible(Game1delayed20turns), notpermanentbug. Combined report project/docs/research/mods/csc-ancient-guidance-three-games-results-20261021.md; no candidate deployment/extra games; monitor closure in rootheartbeat.json.

Final monitor `csc-three-ancient-guidance-games` DELETED; app returned deleteStatus=deleted, actual ID and confirmation saved in root heartbeat.json. All three requested games and reports complete; no further automatic games.

NEW user-authorized unfinishedQuarter test: one Medieval world, zero-progress foundations aftersettlement,75rounds; worker23984/DX12Civ18720. Monitor csc-unfinished-district-probe ACTIVE. RootDesktop/Codex/csc-ai-district-foundations-20261021; plan project/docs/research/mods/csc-ai-district-foundations-20261021.md. Installedpackageunchanged; no nativeAIcompletionclaim beforeevidence. WorkerexclusiveTuner; no extra worlds/restarts.

Foundation diagnostic TERMINAL PARTIAL: native73 Ludwig Bakers plot1195 accepted0% call and readbackpresent/incomplete, twoCattleBase+TeaSpec. NO postplacement AI turns/75rounds; progress/cost/queuesize unavailable in gameplay observer, assertion incorrectly rejectedmissingfield. Notproductiongrant/notAIrefusal/notCivcrash. One priorhashguard repair consumed; stop no3rdattempt. Sameautosave73 exactphysical/cityparity verified. All122installedhashes and144prefs/autostartfalse restored; monitorcsc-unfinished-district-probe DELETEDconfirmed. Report project/docs/research/mods/csc-ai-district-foundations-20261021.md; terminal-audit.json rawscope. FuturetestneedsUI-context productionreader andrenewedscope, notsilentnative retry. TemporaryDistrictsstrategy idea remains source-backed/unexecuted.

## Renewed authorization — active again
Human explicitly: feel free to repair and improve and rerun tests in line with latest ideas until working. This supersedes priorone-repairterminalbound. V3worker19908 loadingexactpreserved73world; newUIproductionreaderpreflightsnumericcost/progress/queues BEFOREanyfoundation; gameplay0placementthenUI0validation,75rounds148. No installedchanges, noforcedBUILD/progress. Sourcev1/v2failuresretained. NextconditionalDistrictsstrategytrial authorizedifnativefoundationsidle; playerwideQuarterpreferences, verifyFollowingANDactualcompletion/withdrawal. Monitor csc-foundation-completion ACTIVEconfirmed; previouscsc-unfinished-district-probe remainsDELETED. Rootjobstatus and .v3logs authoritative. Fullcode in writablevisualroot district-foundation-run-v3.py/district-foundation-probe-v3.lua/district-foundation-ui.lua. Keepnewfollowupuntilworking+verifiedorclearremaininglimitation, notstopafteroldrepaircap.

V3 FOUNDATION COMPLETION POSITIVE:4/4Bakers zero-progress foundations atchosenlegalplots completednative75/76/77 fromplacement73, noextra completionpreferences/noBUILDorders/progressgrants. UIbeforeafter0/17cost+emptyqueue; nativequeuedcorrectplots later; Vietnam14/17at76; all4completeownedretainedthroughnative140. Export276native/296UIsamples through140/141, lastpoll147, planned148NOTverified. CONFIRMEDnativeDX12accessviolationnear147; causeUNKNOWN, logs/dumps/autosavesarchived. Cleanup-onlymenurelaunch/restoration status in final-restoration.json; installed122hashesunchanged. Fullcompletionaudit continuation-v3/completion-audit.json andprojectreport csc-ai-district-foundations-20261021.md. No automaticplanner/Tailor/stability/releaseclaim. Noextra strategytestneededforobserved4cases.

Foundation v3 closure: cleanup verified by native MainMenu readback: all144 original mod preferences restored, autostartfalse, all122 installed hashes unchanged. No test game restarted or loaded for cleanup. Independent completion-audit refreshed with restoration_verified=true. csc-foundation-completion monitor DELETED; app confirmed deleteStatus=deleted, full result saved in Desktop evidence heartbeat.json. Core4/4 Bakers mechanism demonstrated; crash cause unknown and endpoint148/stability not validated. No additional completion incentive test or deployment.

NEW authorized dynamic foundation diagnostic: user requests ongoing good material-adjacent placements, especially both Base+Spec. One100round Medieval study73->173, five-turn scans, Bakers/Tailors, native CanProduce/BUILD legality, ownedvisibleBase, both-first ranking, one unfinished CSC Quarter per city. No completion incentives/orders/progress or installed edits. Root Desktop/Codex/csc-ai-dynamic-foundations-20261021; plan project/docs/research/mods/csc-ai-dynamic-foundations-20261021.md. Uses exact original unplayed73 world, not crashed continuation. Offline planner/syntax gates passed; native launch pending. Previous4/4 static mechanism remains separate evidence; prior crash cause unknown. No strategy-aware balance or deployment claim.

Dynamic foundation study launched supervisor6072/worker13552 on Civ7304DX12; monitor csc-dynamic-quarter-foundations ACTIVE/appconfirmed, actualID saved in heartbeat.json. Native original73 loaded and snapshot matched; native database parity gate before any foundation. Worker exclusively owns FireTuner; do not change pinned dependencies. Use rootjobstatus/live-status/shortlogs, no native claims beyond recorded evidence.

Dynamic foundation v1 native planning stopped BEFORE ANY foundation or postloadautoplay on gameplay city district collection Members absent. Sameworld73/nativeDBparity passed, no targets/history, all122files+144prefs restored/readback. Originalcommands/sources/failure/status preserved controller-recovery-v1/recovery-audit.json. Grounded v2 instrumentation repair uses GetNumDistricts/GetDistrictByIndex exactly as working paired_observer; same ranking/settings/saveSHA/0mutation, no newworld. V2source names dynamic-foundation-trial-v2.py/job-v2.py/probe-v2.lua, output continuation-v2. Offline syntax/planner checks PASS; native continuation pendinglaunch.

Dynamic foundation SAME-WORLD v2 now running supervisor10608/worker9020 in continuation-v2; native73/census/nativeDB gates passed. Collection repair only; first native scan/placement/autoplay status must come from childlogs. New independent UNPINNED readonly reporter dynamic-foundation-audit.py OUTPUT --current-pins (visualroot) is ready for completed data only; validates20scans/endpoint173/nativeplacements/events/122files/144prefs, writes post-run-audit.json+audited-results.md. Root oldfailure/supervisor/restoration are historicalv1; childcurrentstatus/restoration authoritative. Monitor updated/appconfirmed andheartbeat.json recordsv2.

Dynamic v2 corrected native collection and selected4legal material sites (Germanyboth), but stopped BEFOREANYfoundation/postloadautoplay on Firaxis assert secondargumenttable from CanProduce multiple returns. All144prefs/122files restored; sourcepins/emptytargets/history audit preserved controller-recovery-v2. Grounded v3 controller-only fix binds CanProduce boolean before assertion; same probe-v2.lua/ranking/world/settings/zero mutation. Offline native-shaped multi-return/assert reproduction and planner/syntax PASS. New output continuation-v3, dynamic-foundation-trial-v3.py/job-v3.py. Lua probe retains v2collection version intentionally; controller v3native-results provenance explicit. Nativeplans and failures are separate from AIbehavior; no placement/play yet.

Dynamic foundation current V3: supervisor18576/worker23024, outputcontinuation-v3, controller dynamic-material-foundations-medieval100-v3-native-results. V2Lua probe intentionally unchanged; controllerbinds CanProduce boolean beforeassert. Both priorinstrumentationfailures werebeforeANYfoundation/postloadautoplay and fullyrestored; original73save reused/no newworld. Monitor csc-dynamic-quarter-foundations ACTIVEupdated/appconfirmed andheartbeat recordsactualIDs. Childcurrentlogs/status/restoration areauthoritative, rootoldsupervisor/failure/restoration historical. Do nottouchFireTuner/pinnedcode whilealive. Independentreadonly audittool ready.

Dynamic V3 nativeDX12crash: lastpoll100, exports98, autosavefilename103unverified. Partialaudit11foundations/4complete+retained98/7later/2both; NubiaBakers8of23progress98. BOTH thisPID7304andpriorstaticPID18720dumps:0xc0000005 D3D12Core.dll+0x23bf54, rootcauseUNKNOWN. Crashlogs/dumps/autosavespreserved; DX11PID1712MainMenucleanup verified144prefs/autostartfalse/122files. V4 grounded SAME-world resume98 (strictphysical/city/research/buildings/11UIqueuesprogresscost/DBparity BEFOREadvance), no placementreplay, no newworld, interrupted98to103tranche reexecuted underDX11. Addsreadonly nativecheckpointcapture only; unchangedLua/ranking/noincentive. Outputcontinuation-v4-dx11. Lastcompleteexport98; reportpartial data not173success. See partial-crash-audit.json anddoc.

DX11 V4 menu-only setup stopped on missing enable-csc ACK before loadingANYcheckpoint/advancing/placing. Native mod changes refresh MainMenu context; all144prefs/122files were then verified restored. Full sources/failure/readback retained controller-recovery-v4-menu. V5 menu instrumentation separates mutations from actual flag readback and skips redundant EnableMod(CSC already enabled); no blind mutation replay. ActualgeneratedLua51 menu code tested on native-shaped144mods with lostACK simulation PASS. SameDX11PID1712/samepreserved98checkpoint/strictworld+11queuecostprogressgates/no placementreplay. Newcontroller dynamic-foundation-resume-dx11-v5.py/job-v5.py; outputcontinuation-v5-dx11. Lua/planner/weights unchanged; no newworld/testadvance inV4.

Current grounded recovery V5: supervisor22496/worker12936/Civ1712ACTUALDX11. Outputcontinuation-v5-dx11; rootjob.output+childstatus authoritative. V4MENU-onlyfailurebeforeANYsave load, 144prefs/122filesrestored thenV5separatemodreadbacks/skipsredundantEnableMod, testedactualLua144rows+lostACKoffline. Samecheckpoint98strictphysical/11productionqueuescostprogress/DBparity BEFOREresume; no11placementsreplayed. BothD3D12faults sameD3D12Core+0x23bf54/rootcauseUNKNOWN. Monitor csc-dynamic-quarter-foundations ACTIVEupdated/appconfirmed, rootheartbeatID+actualworker/provenance saved. Original173endpointnotyetvalidated; oldpartial11placed/4complete/7later/2both, NubiaBakers8of23progress98. Readonlycheckpointcapturefix included, planner/installedbaselineunchanged.

V5 DX11 RESUME98 NATIVE PASS: saveSHA840642a39d0f7f7bd599f9f996610c68a842ff7068c8c37f15937168e977e843; exportedphysicalstate/cities/pop/districts/buildings/researchidentical, ALL11nativeUIcost/progress/queue/currenthashreadbacksidentical. No foundationplacementreplay; nativeproof continuation-v5-dx11/resume-validation.json and18:49:18log. Worker12936/supervisor22496/Civ1712DX11 continuingoriginal173endpoint, notyetcomplete. Independentreadonly wrapper dynamic-foundation-audit-resume.py OUTPUT --current-pins ready aftercomplete; checksoldscanbyteidentity/resumesave/productionstate/crashchain anddisclosesmixedrenderer/interrupted98to103overlap. MonitorACTIVEupdated/appconfirmed. Final144prefs/autostartfalse/122filesstillrequiredaftertest, notwhileworkeractive.

V5DX11resume98 FULL native state+11queueprogresscost parityPASS, advancedto103 WITHOUTnativecrash. Next103plan validNubiaTailorsplot2161/progress0/cost23/unplaced, butUIphaseGame.GetCurrentGameTurn102 vsCore103 causedbefore-rowfilter assertion. NOnewscripted103foundation; nativepartial11targets retained, completionevents/history copied controller-recovery-v5-ui-phase/recovery-audit.json. Original144prefs/autostartfalse/122files restoredagain. V6instrument-onlyphasefix uses unique capture reason+target identities and verifiespausedCoreturn beforecommit, keepsRAWUIturn and explicitgameplayanchor; allowsobservedphaseoffset<=1. SameLua/planner/legality/zero/cost gates. Actualnative102/103fixture testedofflinePASS (wrongscope rejected). Reuseexact98savewithALLstate/11productionparityagain; reexecuteinterrupted98to103secondtime, replayNOplacements/newworld. Source dynamic-foundation-resume-dx11-v6.py/job-v6.py, outputcontinuation-v6-dx11; sameDX11PID1712. No timestamprelabellingofrawUIevidence, no productiongrants.

CURRENT V6 supervisor3088/worker12776/Civ1712DX11 outputcontinuation-v6-dx11; monitorACTIVEupdateconfirmed andheartbeat saved. V5actualnative103 had7/11completed, NOTindependentadditionaloutcomes; no new103scriptedfoundationbeforephaseassert. V6Readonlyphase-selectorrepair testedactualUI102/Core103 nativefixture, no rewrittentimestamps; cost0/nativelegalrules/Luaunchanged. Reuseoriginal98/save+11queueparitybeforeadvance, interrupted98to103reexecutioncount2explicit. Finalauditwrapperupdatedrawphaseanchors/replaycount; oldwhole100endpointstillunproved. Do nottouchTuner/pinnedimports whileworkeractive.

Dynamic V6 stopped on ten-minute native stall at103 trying108; no new crash reported, all144prefs/autostartfalse/122files restored. Independent partial audit:12placed/7complete/2both; last NubiaTailors2161 zero0/cost23. Full failure/source/native logs preserved controller-recovery-v6-native-stall. V7 grounded controller variant removes redundant PlayerTurnActivated stop hook, uses native AutoplayManager turn limit as established long-game harness/Firaxis examples. Cause remains hypothesis. Resume archived V6 AutoSave103 by exactSHA; require11existing target states+allUIqueue/progress/cost equal, sameDB; recreate ONLY same post-autosave zero-progress103 foundation after exact plan match and native legality preflight. No73to103 AI turns replayed/new world. All previous failed branches preserved, not independent outcomes. New mandatory named save after each scan avoids losing post-autosave placements; Lua planner/weights/installed files unchanged. Outputcontinuation-v7-native-limit; offline actualLua51 native-limit control/hookguard/exactplan mismatch rejection passed.

CURRENT V7 supervisor22620/worker21140/Civ1712DX11 outputcontinuation-v7-native-limit; existing monitor updated/appconfirmed, actualIDs+confirmation in heartbeat.json. ExactV6autosave103 origin; native103/all11production and target-state parity required, then only same twelfth0% foundation reconstructed under exact plan+native legality. No AI turns replayed. Native-limit-only autoplay removes redundant activation stop hook; root cause not yet proved. Existing resumed-audit wrapper assumes98/V6 and must adapt OFFLINE forV7; no false exhaustive103census parity claim. Current childstatus/restoration authoritative.

V7 same103 native load/all11 target+productionstate parityPASS and exact same twelfth zero-progress plan recreated; NO AI turns advanced and native-limit-only autoplay NEVER started. It stopped on newly introduced mandatory named-save confirmation, not gameplay/placement failure. CommandACK did not prove filecreation. All144prefs/autostartfalse/122installedfiles restored and independently checked; source/version/failure preserved controller-recovery-v7-save-policy/recovery-audit.json. V8 restores diagnostic saves to OPTIONAL/NONFATAL (original testing contract), with byte-identical native-limit-only control/unchangedLua/weights/site rules/0mutation. Uses same V6archived103SHA67c2921459929eb795c9ae4f688ec56ec474e23a88e16a655ab68105ba88bd6c, repeats NO AI turns; verifies11existingstate and reconstructs ONLY same post-autosave twelfth foundation once, not independent outcome. Outputcontinuation-v8-native-limit; no freshworld/Civrestart.

CURRENT V8 supervisor11640/worker15940/Civ1712DX11 outputcontinuation-v8-native-limit; monitor ACTIVE updated/appconfirmed, IDs+confirmation in rootheartbeat. V7 had NO autoplay/AI-turn advancement; save-confirmation policy only is now optional/nonfatal. Existingall11stateparity/exacttwelfth0% reconstruction/103binaryorigin required unchanged; no73to103 replay. New UNPINNED read-only final auditor dynamic-foundation-audit-v8.py OUTPUT --current-pins prepared (syntax only, run aftercomplete); nativeDB/source/hash/reconstruction/optionalwarning/currentprefs gates, no false98wrapper. Lastverified12placed/7complete/2both remains partial, not173.

V8 stopped BEFORE gameplay context on103load timeout; no new AIturns/foundationcreation, no newcrash reported,144prefs/autostartfalse/122files restored. Both native listeners independently inspected afterworkerexit:4318 MainMenu only/4319empty. Pending SAVE reason3 fromV7 and failed LOAD request retained inlogs; session/serialization cause notproved. Shipped LoadGameMenu.OnLoadYes explicitly Network.LeaveGame BEFORENetwork.LoadGame; shipped LocalPlayerActionSupport refuses saves for observer/no local player/inactive turn, prior generic helper lackedgate. One supported MainMenu LeaveGame cleanup ACK preserved v8-load-diagnosis (no load). V9 same103saveSHA67c292..bd6c native parity/11target+production/exact12th0% reconstruction unchanged; adds shipped LeaveGame-before-load and NOmidrun save requests (exports/autosaves only). No newworld/AIturn replay/Civrestart. Variant controller only; oldstall cause hypothesis. FullV8sources/audit controller-recovery-v8-session-load; newoutputcontinuation-v9-session-clean.

CURRENT V9 supervisor12656/worker18508/Civ1712DX11 outputcontinuation-v9-session-clean; monitorACTIVEupdated/appconfirmed, actualIDs+confirmation rootheartbeat.json. V8loadtimeout was beforegameplay; no new nativeAI data. V9source-backed sessionleave-before-load+nomidrun saves, same103save/parity/reconstruction/native-limitcontrol. NewUNPINNEDreadonly auditor dynamic-foundation-audit-v9.py OUTPUT --current-pins syntaxPASS/ready aftercomplete; checksnativeDBalltables/noSavecommands/normalLoadsequence/11state/SHA/20scans173/restoration. Do notblindretryanotheridenticalload iffails. Lastverified12placed/7complete/2both through103, notend173.

V9 same-process load again timed out BEFORE gameplay context; no AIturns/placements,144prefs/autostartfalse/122files restored. Fullsource/failure preserved controller-recovery-v9-session-load/recovery-audit.json. Grounded one explicit ENGINESESSION reset after two uninitialized load requests: verified MainMenu/original144prefs/122files, archived all native logs+autosaves; used shipped FrontEndPopup.ExitOK Events.UserConfirmedClose, oldDX11PID1712 exited normally/no forcedkill. Reset-helper absentPID Get-Process exitcode was misclassified aftersuccessfulclose; independentCIM provednoCivprocesses, finishhelper launched ONEfreshDX11PID19868 toMainMenu,144prefs/autostartfalse/122files verified/no world loaded. Evidence engine-session-reset-v10/menu-reset-validation.json. V10 fresh-engine continuation otherwise sameV9 native-limit-only/no midrunSaveRequests/Lua/site rules/weights/103save+11stateparity+exacttwelfth0% reconstruction. No newworld or73to103AIturnreplay. Reset is source-backed bounded recovery, NOTrootcause/fix proof. Newoutputcontinuation-v10-fresh-engine, finalreadonly auditor dynamic-foundation-audit-v10.py ready aftercomplete.

CURRENT V10 supervisor2240/worker1832/freshDX11Civ19868 outputcontinuation-v10-fresh-engine; monitorACTIVE updated/appconfirmed and actualIDs saved heartbeat.json. Old1712 closed normally via shipped confirmed-close event/no forcedkill; engine-reset validation verified144prefs/autostartfalse/122files/no world loaded before continuation. Newengine origin is same103archive, no world reroll/AIturn replay, source/installedplanner unchanged. Readonly final auditor dynamic-foundation-audit-v10.py ready aftercomplete; helper normal-exit-check reporting failure recovered offline+independentCIM, no duplicate close/relaunch. Lastpartial12placed/7completedBakers/2bothcomplete through103; Tailors pending,173unproved. Nativeautoplay must be confirmed from currentcommands/logs, not launchstatus.

## User ended the current world — 21 October2026

Henno restarted Civ and explicitly asked to start a fresh game later, after he says the machine is free. The recorded test worker1832 and supervisor2240 and matching investigation Python workers were confirmed absent. The csc-dynamic-quarter-foundations automation was deleted by the app (deleteStatus=deleted); actual confirmation is saved in evidence heartbeat.json and user-stop-20261021/user-interruption.json. No Civ/Tuner commands, preference restoration, installed changes or new game were performed for this stop. Preserve the partial evidence; do not resume this world or start a fresh game automatically. Last archived result remains12foundations/7completed (allBakers),2both-material sites; planned173endpoint unverified. V10 did verify103resume/11productionstates and reconstruct same twelfth0% foundation before interruption; not an independent extra case. Final preference restoration for the interrupted V10 run is unverified and deliberately deferred to avoid touching the user's restarted session; original144preference evidence remains in continuation-v10-fresh-engine/original-preferences.json. Check this only once user releases the machine, without overwriting later human choices. Wait for fresh-game go-ahead.

Explicit user settings reset completed offline while Civ was closed. Restored all144 saved pre-test mod selections (15enabled) in the currently selected mod profile only, with full Mods.sqlite backup and independent persisted readback. Other mod profiles/unlisted mods and other game options unchanged. Native autostart flag was not queried because Civ is closed; no game/test/automation was launched. Evidence Desktop/Codex/csc-ai-dynamic-foundations-20261021/user-requested-preferences-reset/preferences-restored-offline.json. Initial live-restoration attempt made no mutations because no MainMenu existed. Investigation remains stopped pending user machine-free notice.

Henno explicitly released the machine and authorized a FRESH dynamic-foundation test with good crash diagnostics. New study Desktop/Codex/csc-ai-dynamic-foundations-diag-20261021; plan project/docs/research/mods/csc-ai-dynamic-foundations-diagnostic-20261021.md. One fresh DX11 Medieval71->73settle->173, five-turn material-site scans, unchanged0%planner; actual script Continents.lua (prior prose incorrectly SmallContinents). No old-world resume or old-monitor resurrection. Offline Lua51/planner/real child-minidump/parser checks PASS. Actual installed package has been rebuilt:97of old122codefiles changed, critical reviewed diffs largelycomments/formatting but newUI/hardening also possible. User informed currentbuild tested as-is; notcleanrenderer-only contrast, no reinstall/revert. Command journal-before-call, per-creation/turn markers, incremental logs/autosave SHA archives, independent10sec process watchdog, native dumps/Windows events, live dump BEFORE stall cleanup. No midrun SaveGame requests, no activation stop hook, no automatic crash reruns. User wants cause evidence; one DX11 pass does not establish causality.

## Steam launch and actual renderer

The direct DX11 process failed before initialization: CPU0, one thread in LpcReply, only the executable and ntdll loaded. Its live startup dump and thread/module evidence are archived; no world or CSC Lua/test command ran, and this is not a foundation crash. After the controller exited, only that confirmed uninitialized PID816 was terminated. Steam-managed launch initialized normally but selected CivilizationVI_DX12.exe PID7972 despite the requested-dx11 argument. Native MainMenu and absence of gameplay contexts were independently verified.

The actual test is therefore an explicitly labeled DX12 diagnostic reproduction on the current rebuilt package, under attempt-02. Henno was informed of the renderer change. This is more capable of reproducing the prior fault with command markers and dumps; success or failure alone still does not establish cause. No world has yet been hosted. The fresh host/settings/0%planner/100round target and independent diagnostics remain unchanged. The worker attaches only to this verified MainMenu/PID and does not spawn a second game process. Old direct-launch evidence is preserved separately.

CSC fresh foundation diagnostic crashed after107; native third D3D12Core.dll+0x23bf54 read0xcc confirmed, cause unresolved. Partial11placed/7completed incl2Tailors; currentfiles133/full528unchanged and144modprefs restoredoffline. Three full Ancientgames conditionalgateheld; menu-only trueDX11preflight14968/7756 active, no newworld. Evidence csc-ai-dynamic-foundations-diag-20261021/attempt-02/independent-failure-review; currentmonitor csc-foundation-crash-diagnostics staysactive.


## Human clarification: stability required in BOTH DX11 and DX12

Henno clarified Astra's intended role: diagnose/debug the overall native game crashes in either renderer. The prior controller-race review was useful but too narrow. A successful DX11 diagnostic does not satisfy the progression gate while repeated DX12 native crashes remain unresolved. The three full Ancient games remain authorized conditionally, held until grounded crash investigation/fixes and targeted regression validation support stability in both renderers. No DX11-only workaround is accepted as completion of this requirement.

Parent explicitly broadened /root/astra_crash_review (gpt-6-astra) to investigate native dumps, archived CSC gameplay/assets/art properties and crash-adjacent logs, evidence limits, supported exception analysis and the smallest discriminating follow-up tests. Its work stays read-only while the frozen current worker owns FireTuner. On native crash recurrence in either renderer, consult Astra on the game defect/test/fix, not just harness assertions. The fault location in D3D12Core or normal Lua return does not exclude indirect CSC code/assets/native interactions.

The current DX11 continuation remains useful evidence and continues under its existing scope; do not interrupt it or alter pinned dependencies. Further diagnostic contrasts must follow observed evidence/Astra review, preserve exact versions/checkpoints and change one relevant input at a time. No arbitrary seed rerolls, general weight sweeps or permanent deployment. Concurrent uninstalled source edits remain preserved.

- 22 Oct current game1 restart stopped105 (13 placed/11 completed); three stalls45/158/105 share unreleased NaturalDisasterPopup event locks. Historical full-game popup-release handler was omitted in basev4. Native release/progress confirmation pending; see session_csc_ai_tuning.md. No new native art crash.

- 22Oct game1 reached240/49scans/18placed17complete; diplomacy presentation stall (noPSO/newexception), exact240 same-world continuation sup14316/worker19992/Civ11960. Cosmetic shipped Close guard only; native confirmation pending. See session_csc_ai_tuning.md. Shared games2/3 controller includes both known playback handlers independently.

- Reusable full-game controller: project/tools/ai_baseline/full_game_controller/README.md; canonical core+transport+guards/tests, CSC skill routed. Both remaining study games import it via adapters and pin all shared sources. Offline12Python/16Lua51 pass; full native validation tracked separately.

- Human stopped game1 at240 (18placed17complete, partial NOT250); no more240 recovery. Remaining original games2/3 use maintained controller. Original528 cleanup verified before game2 F reinstall; game2DX11Menuhelper3096 preparing agreed world. See latest three-game research doc / human-stop-game1.json.

- Game2 DX11 actual250/audit PASS:16 foundations evercompleted,13 same-owner/3 ownership changes, all1,245research rows; report saved. Original528 cleanup verified. Last agreed game3 DX12Menuhelper18280/native17560 starting, no nativeprogressclaim. Shared controller frozen; fix malformed output filenames only after study.

- Game3 DX12 stopped20 on unhandled WonderBuiltPopup lock;2placed0complete,5scans, noPSO/newexception; prefs restored. Latest20save predates placements29s. Human scoped continuation/recreate-two decision PENDING; no load/retry or fourthworld. Independent stall review +10 offline wonder-guard fixtures saved; canonical pins frozen.

- Human APPROVED Game3 same20save/two foundations restored once; shared controller now wonder guard +metadata filename fixes,16Python+26Lua51+6recovery checksPASS. Resume20 sup2740/worker12820/sameDX12Civ17560 loading/parity, native release/progress pending. Updated shared pins FROZEN; no new world.

- First Game3 resume20 passed parity/restoredtwo but TCPconnectrefused BEFORE observer assignment/no autoplayissued; worker12820/sup2740 ended/prefsrestored/F528verified. Shared transport now pre-send connectretry+freshselectedport,20Python+26Lua51PASS. SECOND scoped two-site restoration decision PENDING; no new load.

- Human “what are you waiting for? go ahead” APPROVES same20 retry. CURRENT game3 resume-020-wonder-connect-v4, sup24828/worker25464/sameDX12Civ17560.21Python+26Lua51+6recovery checksPASS; updated shared pins FROZEN. Read actualparity/live/Unlock receipts; no dispatch-based progress claim. No pending approval.

- Game3 reached50/all6retained3complete, then status-file atomic rename Win5 before scan50commit. Shared optional metadata publisher fixed,24Python+26Lua51+6exact50checksPASS. CURRENT resume-050-metadata-v5 sup13520/worker2180/sameDX12Civ17560; strictall6/native50parity, no recreation, inherit245research/10scans. UpdatedallpinsFROZEN. No pending permission.


### Human pause, 22 October 2026

Human: “let's stop here for now”. Study and csc-foundation-crash-diagnostics automation are PAUSED, not deleted; no automatic continuation or new native world/load. Current game3 remains last-verified60 after host power-off, not250 or a finalized partial closeout. Saved data, exact60 source, all prior branch provenance and deferred one-site reconstruction decision remain preserved. Resume only on new human instruction; the pending restoration question is deferred.

Offline cleanup verified no Civ/controller owner alive, restored all144 saved mod preferences in the selected profile with Mods.sqlite backup and independent persisted readback, preserving other profiles/unlisted mods. Restored the single temporary F Tilebases overlay to its original runtime BLP; all528 original runtime hashes now match backup. Five art-source repairs preserved unchanged. No game was launched; native autostart readback is therefore UNOBSERVED (saved originalfalse, no runtime active). user-pause-restoration.json records exact cleanup and PAUSED tool confirmation. Game1 remains permanently partial240; Game2 audited250; Game3 pause does not create a fourth world or waive the one-site exception.


### Previous study formally closed,22October

Human: “the previous study is now closed”. Final outcome: partialGame1/240, auditedfullGame2/250, partialGame3/lastverified60. All528originalruntime and144mod settings restored during priorpause; five sourcefixes retained. Monitor csc-foundation-crash-diagnostics DELETE returned deleteStatus=deleted; receipt Mheartbeat.json. No more study recoveries/reconstruction/worlds. PartialGame3report and finalcombined report in S/per-game-reports. Service-aware planner build/testing is a separate newly authorized task.


### Service-aware planner v1, separate from closed study

Human requested more forward real-gold purchases for strongly aligned Services,
then explicitly closed the previous study. Monitor deletion and partial/full
reports are recorded in the previous study. New maintained package
project/tools/ai_baseline/service_planner contains Service profiles, need evidence,
candidate construction from normalized native observations, cached wide/light
planning,25%strong-vs8%general purchase allowance after reserve, safe-boundary
coordinator and one-send native PURCHASE Lua via shared runner.59offline checks
PASS, including actualLua51 command path with simulated treasury. No live gold
spent/native world launched or mod installed. A native world-reader binding and
AI command authority validation are still required. Unknown facts block spending.
Design csc-ai-service-aware-foundation-planning-20261022.md has all defaults and
limits. Outputs Desktop/Codex/csc-service-aware-foundation-v1-20261022.

24 October AI-profile source verification: 40 focused + 12 foundation + 18 funding
checks PASS; ModBuddy metadata round-trip PASS. New profile/native/RH session NOT
tested. Final read-only runtime comparison found 26 differences from archived517,
including new profile/settings metadata and art; no deployment/restoration was
issued by this source task. Do not claim current517 unchanged or original510
restored. Leave inspection game alone; reconcile manifest/prefs after human done.
Evidence: H/ai-package-v1/final-verification.json. Automation absent/not recreated.

CURRENT 24 October manual-testing handoff: human requested saved settings restored. Former inspection Civ was already absent. Launched DX12 PID2908 to MainMenu ONLY (no loads/hosts/autoplay), helper initially timed out while human FireTuner was open. Human closed FireTuner; restoration then PASSED independent native readback for all144 saved mod preferences (15enabled), auto_start=false. Helper exited0, main menu left open for human; no runtime files restored/deployed. Receipt H/manual-preferences-restoration-20261024/preferences-restored.json and run03/human-inspection-150/manual-preferences-restored.json. Do not resume old tests, restart a monitor, close human game or revert current installed files for the old inspection cleanup. New AI profile testing is explicitly deferred by human.

CURRENT RH5 test24October: study csc-rh5-profile150-20261024/active-run.json -> run-05/resume-025-ui-ready-v3, sup204/worker17040/DX12Civ19972. Native50 independentlyverified, 426pinsFROZEN/exclusive worker console, 7tiles295=41own254fallback/3confirmed0%foundations/noerrors/pending. Initialsameworld25 reload fullknownworld/units/Gold/120researchprefix once verified; no earlierAIreplay/newworld. Host-v3 UI readiness deferral + persisted INITIAL_HUMANS fixed native Gameplay missing getters, UI city publication lag and autoplay-human-flag mutation. Observer0 lastcycle remainsparent24, AI1..5 reach49.44offlinechecksPASS plus actualnativeowner/Gold/queue/cost/caps. Source1..24 hostv1 economic effects0, mixed coverage explicit. Nativepaidassignment NOT native AI PURCHASE. RH5.097 subscription3792072489 only; sameModId legacyRH copies keptoff, exactper-subscription settingsrestore. BothR&F+GS loaded, Basic+1 notattached. Continue150, lightoutcomes25, monitor csc-rh5-profile-to-turn-150 ACTIVE15minupdates. No newworld/recoveryofoldstudies. Allactualsource/runtimepinned noedits/client/UI. Finalofflineaudit/report/normalexit/exactpretestmanual3delta/prefs restoration and actualmonitor delete+receipt pending. Never historical510/517 rollback. See current monitor-context and independent-native-actions50-confirmation.json. Old CURRENT statuses above/below superseded.

- [L2 placement and fixed props, 25 October](session_l2_placement_fixed_props.md) — installed tested-wrapper relocation, curved 189-vertex cobbles, Bakery/FashionHouse/Cafe bundling, both variants and preserved L2 cameras. Sixteen saved masters/native55meshes/eight assembly parity checks pass; cook/game river review pending. Durable source paths and backups: project/docs/art/l2-placement-and-fixed-props.md.

- [Modern Quarter road draft, 27 October](session_modern_quarter_roads.md) — angular layout proposal, full gravel01 + incremental Modern tarmac02–05; editable Blender and overheads in Desktop/Codex/Quarter-Roads-Modern/draft-01. Source/runtime untouched; Henno review pending.

- 28 October modern Bakery first Blender proposal: reusable L2 r03 unchanged, sheltered deck oven, bread display/canopy, rack, trays and hexagonal bread sign. Per-model sources and native checks; candidate atlases only, no AE/ArtDefs publication. See [modern Bakery](project_modern_bakery.md).

- 28 October modern Bakery v2 / concept C: current Bakery authoring masters in BAKERS/Bakery/modern/revision-02-concept-c, reusable L2 in Level 2/modern/revision-04-bakery-corrections. Short forward shelter return replaces long side/back strip; oven45deg plus bread trolley under cover, delivery truck in _2. Restored upper windows, compact dormers, warm ground B/upper-only E. Native and saved-file validation pass; candidate textures only, no AE/runtime publication. See project_modern_bakery.md and project/docs/art/modern-bakery-first-version.md. Older concepts-first/blank-wall instructions superseded.

- 28 October modern Bakery v3: authored from human-edited revision02 _2 Review (19:29), not regenerated. Current Bakery revision-03-height-interiors; reusable L2 revision-05-height-interiors. Ridge lowered to historical109.044, signbottom35.328; human dormer/chimney edits retained, orphan mouth fixed, eaves closed/crossbeam intersections removed. Fresh AO excludes viewport-hidden historical reference. Painted mixed bread trays + aligned normals/contactAO reduce display612->432vertices. Ground room-box/O/G trial shows parallax but darker than flatpaint; native coverage untested. No AE/Current/runtime publication. See project_modern_bakery.md and durable Bakery report.

- 28 October modern Bakery AE install COMPLETE: final human v3 save20:02 (bargeboards), fresh AO, 9 native masters, standard and truck variant. Current Bakery revision-04-ae / reusable L2 revision-06-ae are registered to historical district coordinates; do not reapply transform. Buildings r012 merges user's L1 B edits with new Bakery quadrant; propsr006. Existing ASTs preserved, automatic AssetCloud index and isolated cook pass. Historical L2 CON+PIL retained for first review; live AE viewport denied and game/opacity/terrain untested. No game deployment. See project_modern_bakery.md and modern-bakery-first-version.md.

- Bakery installation final verification passed: buildingsr012 / propsr007 (supersedes propsr006 above). Preserve human prop-colour edits in cells0/1/9 and later external Wind_Mill_Modern_2 AST save. All Bakery dependencies indexed automatically; no cache repair. Final receipt Desktop/Codex/modern-bakery-ae-20261028/final-verification.json.

- 28 October interior-lighting update: Bakery daytime B lightened; soft room E;
  fixed reusable UV3; Bakers historical/modern emissive families installed and
  browser-indexed. Buildings r013 / emissive r001. No Service edits. Current
  source paths unchanged; native geometry/UV1/UV2/AO and all assemblies preserved.
  See project/docs/art/quarter-emissive-atlases.md and project_modern_bakery.md.

- 29 October modern Café C first candidate and dedicated interior B/N/E atlas:
  [modern Café](project_modern_cafe.md). L3 silhouette retained, standard/coffee
  van reviews, Bakery migration copies, no Café runtime install. Authorized
  Bakery alternate trolley move completed with 1-unit clearance.

- 29 October modern L2 CON+PIL complete: main building only, no extension. New
  reusable state master in Level 2/modern/CON+PIL/revision-01, installed in modern
  L2 and both Bakery assets; historical placeholder superseded. Buildings r015
  changes only independent state AO. Worked meshes/placements and painted maps
  preserved. See project/docs/art/modern-level2-con-pil.md and project_modern_bakery.md.

- 29 October modern storage M/L first Blender candidates: historical scale, balanced cross-gable, compact flatbed and separate handling props; candidate shared atlases only. See [modern storage](project_modern_storage_concepts.md) and project/docs/art/modern-storage-first-version.md. No AE installation.

User-requested preservation (latest): verified shared-controller reload replay
finished at turn 216 and closed normally. Keep
`Saves/Single/Henno_Preserved_Nuremberg_T216_20261112.Civ6Save` and backup
`C:/Users/Shadow/Desktop/Codex/csc-ai-preserve-nuremberg-t216-20261112/preserved-game.Civ6Save`.
Both match the verified inactive endpoint, SHA-256
`43f3aaaa6abbb21cdc54d08590e50d510ee084fd2b9c124ec29bbab68e62cc10`.
SaveComplete observed, phase unchanged; provenance in backup preservation.json.
Do not delete. This adds to, and does not replace, the protected T204/T3 saves.


- 12 November conservative Quarter forecast trial COMPLETE200: see
  [current trial and terminal state](session_ai_conservative200.md). No future
  customer credit; finite penalties below+3. All200 packets accepted/no faults,
  but19/32 complete Quarters remain below+3; Bakers4 chains/287chain-turns,
  Tailors0. Normal exit/restoration and full package/save audit pass. Old goal
  remains paused; no ongoing game/controller. AI-C170 contains full results.
