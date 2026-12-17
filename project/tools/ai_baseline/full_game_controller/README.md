# Native validation limit —23 October observer defeat

The own-first pilot ended partial232 because return player0 was dead. All studied
AIs survived, but native One More Turn was disabled and GetWinningTeam returned
nil. The guarded handler correctly did not call the disabled callback. The shipped
Autoplay panel only lists living return players. A full250 run under this observer
setup remains unvalidated; do not treat this as a completed controller pass or
automatically take over a studied AI to work around it. The run was independently
audited and normally closed with preferences/current510 verified. Final outcome
report is documented in the project own-first research note.

# Opt-in fixed-endpoint continuation —23 October

The new fresh run02 can use `allow_one_more_turn=True` and `study_endpoint=250`.
If a finite operation ends short, the controller checks the shipped EndGameMenu
One More Turn button, actual native winner, current clock/control and exact
positive remaining budget. It calls shipped OnBack once, then reuses only that
remaining budget if still inactive. It never adds SetTurns or resends an ambiguous
action. The feature is off by default. Hidden/disabled UI, defeat without a winner
and wrong phases do nothing; they require preservation and investigation.
264 installed checks+35Lua guards pass, including guard and duplicate fixtures.
Native continuation proof is pending an actual eligible end-game event.

Fresh current game uses own-first shortfall funding, delta capture, unchanged510
and resource pass. Full status/ownership/pins are in the run02 monitor-context.
Earlier dated statuses below retain their original executed-version meaning.

Current performancev9 has accepted native progress beyond90 in the same world.
Installed240offlinechecks+35Lua guardsPASS; small ordinary-round timing sample
is roughly32seconds versus prior58.6seconds. Detailed evidence/limits and corrected
integration issues are in the performance research doc. Full250 remains pending.
All executed sources are frozen while the current worker runs.

# Opt-in faster diagnostic reads and delta evaluation —23 October

Fresh framed discovery is in `full_game_controller.discovery`; pass
`state_discovery=discover_contexts` to the factory. Context IDs are resolved anew
for every command. Busy simulation retains bounded pre-transmission read-only
discovery retries. Command transport and separated handoff samples are unchanged.

`service_planner.boundary_bundle` preserves current chain/full-primary and
research/Builder prefixes in one read-only transaction. `native_delta.lua` plus
`NativeAdapter.delta_mode=True` caches fixed city scopes and candidate routes,
compares native fingerprints each turn and refreshes changed/new/captured scopes;
reconcile unchanged scopes every25turns. Install the delta helper before enabling
the reader. Pass a bundle's Quarter facts to `collect(...,quarters=...)` and its
chain value to `record_chain_metrics(...,value=...)`; recapture after mutations.
Full current data and scheduled first-activation checkpoints remain distinct.
Native precommit/economic receipts are never replaced by cached opportunities.

Read `project/docs/research/mods/csc-ai-harness-performance-20261023.md` for
coverage, provenance, tests, two corrected integration failures and native limits.
Current donated test continues the same process; do not edit any pinned sources
while its worker is alive. Earlier status entries below are historical snapshots.

# Reusable CSC full-game controller

## Observer spy-warning cancellation —14 November2026

`allow_observer_warning_dismissal=True` additionally permits cancellation of
`WARNING_STOP_SPYING_ON_ME` addressed to the artificial observer0. This is a
separate `CANCELLABLE_OBSERVER_PROMPTS` set, **not a passive warning**. The
Pangaea campaign stopped at205 with this hidden conversation still open.
The reviewed stock `DiplomacyActionView.lua` functions `KeyHandler(Escape)` /
`CloseFocusedState` call `ExitConversationMode` and then `CloseSession` without
submitting a response. `spy_warning_cancellation.lua` uses that exact-session
cancellation primitive; it never invokes a positive, negative or ignore choice.
This can have implicit diplomatic effects and is recorded as an intervention,
not cosmetic playback. It does not change the five studied AI players' tuning.

Require fresh Core active/observer proof with the existing exact1–5 remaining
turn budget; UI clock equal to Core or one behind, and UI local player−1.
The newest CSV row for the same sender→observer0 must be this warning,
`NONE/INITIAL/Processing Immediately`. A newer deal or another phase blocks
fallback. At runtime, the loaded AI/NONE statement must map to the expected
`WARNING_STOP_SPYING_ON_ME_FROM_AI` selection group, containing positive and
negative and optionally the source-reviewed ignore key; changed definitions
fail closed. Resolve and recheck the open session and exact participants.
`GetSessionInfo` exposes participants, not the live statement; the CSV and
loaded-definition checks are scoped evidence, not a nonexistent native
current-statement query.

Reserve the action identity before one transmission. Only an explicit pre-action
skip may recheck, at most four times. BEGIN, an unconfirmed close, or transport
ambiguity never permits replay. The receipt records
`cancelled_observer_conversation` only after an immediate native closed-session
read; otherwise it remains a cancellation request, with a distinct pending
marker. No response, promise, refusal, war, deal or autoplay budget is explicitly
submitted. Test fixtures cover real Lua51 guards and fake controller routing;
live confirmation remains pending until an explicit cancellation receipt is
produced. Pangaea's continuation and the completed Fractal game do not produce
a spy-cancellation receipt. Fractal does naturally exercise the existing troop
warning handler at240 and proceeds to250. The final offline regression set
passes106 tests; the spy fixtures include the recorded205 CSV phase sequence
and visible-view cleanup without a second native close.

Offline verification (with the existing Lupa51 environment):

```powershell
python -B -m unittest project.tools.ai_baseline.full_game_controller.test_spy_warning_cancellation project.tools.ai_baseline.full_game_controller.test_session_guards project.tools.ai_baseline.full_game_controller.test_war_sessions
```

Maintained code: `project/tools/ai_baseline/full_game_controller/`.
Use this shared core for new CSC automated full-game drivers instead of copying
the controller from a dated experiment or chat output. The closed three-world
foundation study used it from game 2 onward; current material pilots also import
this package. Experiment seeds, package changes,
foundation placement, observers and acceptance conditions stay in their driver.

The next-version offline placement policy is maintained separately in
`../foundation_planner.lua`, with `../test_foundation_planner.py` covering its
same-type exclusion and Base-before-total ranking. It is not installed gameplay
and existing study drivers retain their archived planner until explicitly
rebound for a future authorized run. See
`project/docs/research/mods/csc-ai-service-aware-foundation-planning-20261022.md`
for Service-based planning, material retention and acquisition proposals.

## What it provides

- One transmission per command. A single socket receives delayed and fragmented
  replies for a bounded window (at least 15 seconds), retaining partial frames.
  Missing acknowledgment is ambiguous; it never resends a control or mutation.
  Refused or timed-out connection setup can retry at most three times within
  that window, before a socket is obtained or any command is sent. A send failure
  never reconnects. The supplied port may be a callable, resolved after native
  context discovery so the selected context and transport use the same port.
- A classified, bounded retry for its own read-only state query. Native Lua
  failures preserve the reply and fail immediately.
- Three separated native handoff samples and one finite autoplay activation per
  interval. Ordinary play uses at most five turns, with a ten-minute progress
  stall limit and a thirty-minute interval limit. Saved building comparisons
  can use `play_replay` for a single uninterrupted window of up to 50 turns.
  The disaster and completed Wonder guards accept that exact replay span
  with fresh active observer proof and the same endpoint. The controller
  discards the span on both success and failure.
- Independent handling of the known observer playback contexts. A visible
  `NaturalDisasterPopup` uses shipped `OnLocalPlayerTurnEnd()`. A visible
  `DiplomacyActionView` uses shipped cosmetic `Close()` only, after fresh Core
  observer/active/budget proof. A visible `WonderBuiltPopup` uses its shipped
  cosmetic `Close()` to restore the lens and release the presentation lock.
  It never calls diplomatic `OnClose()`, `AddResponse()` or
  `CloseSession()`. Hidden, human-control, wrong-phase and wrong-budget cases do
  nothing. Each actual request and raw Core/UI phase is archived.
- Command journaling before transmission, saved native replies, and independent
  best-effort research/primary/Builder exports before a driver's Menu cleanup.
  The optional active-command status index retries Windows sharing locks five
  times. A persistent lock is journaled without stopping a valid native command;
  the fsynced journal and unique command/reply files remain authoritative. No
  native command is repeated to repair metadata publication.

It does not launch Civ, host a world, select seeds, install files, place districts,
restart games, choose diplomatic responses or supply a crash watchdog. Those
remain explicit responsibilities of the authorized experiment driver.

## Integration

Add `project/tools/ai_baseline` to the driver's import path and compose with its
validated native interfaces:

```python
from full_game_controller import make_controller

Runner = make_controller(
    ExistingNativeInterfaces,
    diagnostics=diagnostics,
    boundary_decision=boundary_decision,
    tuner_port=4318,
    prepare_output=bind_existing_output_roots,
)
runner = Runner(output_directory)
runner.play(next_target)
```

The base interface supplies `__init__(output)`, `states()`, `state` (context name
to native ID), `seq`, `required_state`, and the experiment's config/capture/scan/
Menu/restore methods. Diagnostics supplies `write`, `sha`, `journal` (fsync), and
`checkpoint`. The boundary function returns `("wait"|"done", inactive_count)` and
rejects overrun or a persistent inactive state below target. `prepare_output` is
optional and binds any legacy output globals before base initialization.

`play(target)` starts from `last_interval_turn` (initially 1). A checkpoint-load
driver must prove its actual source clock, physical/production parity, native DB
and package identity before setting a different starting turn. Do not use this
factory as permission to replay or load an unverified state. If native hosting
returns unconfirmed, verify its native postcondition; do not resend it.

Archive and pin every package `.py` and `.lua`, the driver, observers, planner and
installed package before starting. One worker exclusively owns FireTuner. Freeze
all imported sources while it runs, including shared files used by later games.
Preserve actual clocks and evidence on failure. A process watchdog belongs in the
driver: require exact-PID exit or exception evidence; a reporter title or live
dump without an exception stream is insufficient to claim a native crash.

## Verification and current limits

Run without Civ or a tuner connection, from the repository root:

```powershell
python -B -m project.tools.ai_baseline.full_game_controller.test_offline --scratch '<Codex outputs>' --lua51-path '<existing Lua51 dependencies>' --output '<Codex outputs>/controller-offline.json'
```

Alternatively run `python -B -m full_game_controller.test_offline` with
`project/tools/ai_baseline` as the working directory. The Python tests use fake
sockets and simulated phases. `--lua51-path` uses an existing `lupa.lua51`; it
does not install packages. Without that runtime, Lua coverage is `UNOBSERVED`.

22 October 2026: 24 Python fixtures and 26 actual Lua51 guard fixtures pass,
including wonder phase/visibility/budget guards and actual command/snapshot
output filenames. The earlier packaged version completed audited game 2 at250
on DX11. Game 3 stopped at20 with an unhandled wonder presentation lock; the
wonder handler was added after its controller exited and evidence was archived.
The first human-authorized same-save recovery passed source20 parity and restored
both sites, then a refused TCP connection interrupted observer setup before any
turn advancement or wonder-handler request. This led to the bounded pre-send
connection handling above. Native wonder release→progress was then
confirmed in the next same-save continuation: shipped wonder Close/Unlock and
UI hiding were followed by the same finite operation reaching25, then50. At50
a Windows lock on the status index stopped that earlier writer; the optional
metadata publisher above now handles that separately. The disaster release has
native release→progress
evidence; diplomacy Close ran in game 1 without establishing subsequent full
turn progress. Passing offline checks does not establish full-game reliability.

The same update corrects malformed command and snapshot filename literals from
the original packaging step. Outputs now use `active-command.json` (matching
the watchdog) and `turn-025.json`, etc. Earlier run archives and executed pins
remain unchanged; their snapshots must be indexed by their recorded native turn.
Do not rerun native simulation to repair a filename or reporter assumption.
See `project/docs/research/mods/csc-ai-dynamic-foundations-three-games-20261021.md`
for current run results, same-world continuation provenance and telemetry gaps.
Neither a controller change nor a successful game proves a foundation gameplay
benefit. Keep placement/AI changes and measured outcomes separate in reports.


## Optional next-version Service planner

`../service_planner/` provides a separate policy, normalized observation builder
and coordinator for Service-aligned plans and native gold-spending requests.
Use this shared controller as its runner; do not copy its transport. Spending
is opt-in and requires fresh native facts and Core safe-boundary proof.59offline
checks pass; live AI purchase authority/collector integration remain unverified.
The previous three-world study is closed and is not resumed by this package.

Recovery policy22Oct: recovery is allowed by default unless Henno explicitly prohibits it. Preserve exact-save provenance and observer prefixes, validate native world/production/package/database state, and avoid ambiguous mutation replay. Diagnostic native sessions/context state are now captured before cosmetic teardown. continuation.py restores only whitelisted observer records; it does not load saves or alter gameplay. Finite play command unchanged.

Observer warning recovery: explicitly enabled drivers may dismiss a native-log-verified WARNING_TOO_MANY_TROOPS_NEAR_ME conversation addressed to AI-controlled observer player0, after fresh exact phase/participant/session checks. This uses shipped CloseSession semantics and is recorded as an intervention; it does not choose AddResponse/AddStatement or treaty options. resume_active continues the existing exact finite budget without a second activation. Exit-only DIPLOMATIC_KUDO, DIPLOMATIC_WARNING, DIPLOMATIC_HIDDEN_AGENDA_KUDO and DIPLOMATIC_HIDDEN_AGENDA_WARNING are also supported: the shipped KudosAndWarnings XML defines only CHOICE_EXIT for their KUDO_EXIT/WARNING_EXIT selections. Deals/demands/promises and unreviewed statements remain excluded; the latest message per participant wins. Same-process native validation at turn91 closed the hidden agenda-warning session and reached92 using the existing one-turn budget, with no second activation or replay. Human control/wrong phases do nothing.


### Confirmed skips versus attempted conversation dismissal

The optional warning guard reports an explicit pre-action skip reason. Only an
acknowledged skip without BEGIN/REQUESTED permits a later fresh check, bounded
to four at the normal stall cadence. A send/ACK ambiguity or any actual dismissal
reserves the warning identity and cannot replay. Native92->93 confirmation in
the material pilot followed one dismissal while attaching to the original active
operation, with full physical/UI/database/package parity and no new activation.

When attaching a new source owner, archive inherited log bytes separately and
start current observation offsets at the reviewed boundary. Retain and review
earlier failed diagnostic ACKs; a prior read-only probe traceback must not be
relabeled as a fresh native gameplay error in a later owner. Positive new Lua
errors and native faults remain blocking evidence.


## Connector routing / passive-message handling —version9

Material-first v2 can opt into at most two connector tiles with
`max_connectors=2` and adapter `connector_limit=2`. Required source/Base/Spec
remain at most three, hence five total native buys. Routes stay in revealed
city purchase radius3, avoid foreign/unsafe tiles, and start from actual native
purchase reach. Future adjacency is projected, not command permission. Every
step re-reads native reach/price/ownership/treasury; missing quotes remain unknown
and cannot fund speculative connector purchases. A currently unreachable good
site remains a watch mark for natural growth. Rolling/lifetime caps and durable
one-shot receipts remain unchanged.118 planner/collector/native-Lua fixtures pass.

The collector now records terrain/water/impassability plus native CanProduce
rejection details. Broad scans cache fixed ring-four geometry, and focused
checks iterate only watched sources/materials/connectors; current ownership and
reveal still refresh. Exact current Quarter sites use a district-only native
read instead of a second full-world census. Tests prove focused and cached broad
checks do not iterate the full map again. Metrics label functioning fields as
structural proxies until exact resource-improvement/customer requirements are
independently checked; raw identities remain available.

Shared controller additionally handles the actually observed passive
`DIPLOMATIC_KUDO` session, using the same fresh observer/budget/session guards.
It does not fall back to an earlier warning behind a newer deal/demand statement.
Unknown or choice-bearing messages remain diagnostic, with no response selected.
An explicit active-operation source handoff can archive the live budget and exit
without stopping, reloading or issuing another activation.41 Python+35 actual
Lua5.1 shared-controller fixtures pass. Native101 kudos release remains pending
until guarded request plus observed102 progression. No actual purchase claim.

## Exact checkpoints, export receipts and unavailable purchase paths — version12

`checkpoint.save_inactive_boundary` uses one supported `Network.SaveGame` request
at a verified inactive boundary. Require a unique name, native `SaveComplete`, a
stable CIV6 file and equal archive hash, and unchanged native phase. Missing ACK
never sends another save. File handles close promptly; the temporary callback is
removed. The material pilot saves after25-turn planner cycles, including their
placements. This API saves state only; it introduces no automatic load/restart.

For observation-only runs, `SavePermissionUnavailable` means the UI permission
poll expired **before any SaveGame request**. A caller may log an unavailable
optional checkpoint and continue collecting observations. A later save/file
timeout remains a separate error: the one-shot request may already have run.
The no-CSC controls use this distinction after Pangaea completed250 but the
observer's local turn stayed inactive, preventing its final save. The completed
game's censuses and district journal were recovered offline.

`continuation.read_research_export(root, turn=...)` accepts the maintained
supplemental or preservation filename only with matching actual clock/schema;
conflicting current exports and duplicate player-turn observations fail. Avoid
assuming `preserve_telemetry` creates `research-latest.json`.

The actual exact124 checkpoint and full restoration are locally validated with
17 physical/production targets, unchanged gold and615 research rows. A separate
frozen45 one-shot AI tile request remained unconfirmed and is excluded from main
outcomes. That diagnostic does not establish native purchase authority.179
installed tests plus35 Lua guard fixtures pass; these counts are not a full-game
or general native API guarantee. See the material-first research doc for current
branch status, evidence and limitations. The former three-world study is closed.

## Rejected command-actor route — native evidence

`command_actor.probe_command_actor` is disabled by default. It temporarily
transfers human control, not just the camera. The across-frame query at131 proved
UI synchronization, but restoring actor0 advanced the native clock to132 without
an autoplay request. It is rejected for production purchasing. A caller must
explicitly opt into an unsafe diagnostic; ordinary controllers never call it.
The clock guard caught the side effect, original roles were restored, and exact131
world/gold/19physical+UI/650research prefixes were independently restored from the
pre-test manual save. Preserve the discarded/replayed diagnostic interval; never
label it zero raw AI replay. A simulated guard test does not establish native role
switching safety. Recovery remains autonomous; this guard is not an approval rule.

Checkpoint/performance hardening (23 October): exact-save names include a stable hash of the resolved archive path; existing namespaced native files or archives still block before any SaveGame command. This preserves other runs and makes ambiguous same-boundary saves one-shot. Inactive handoff confirmation still needs three separate replies, now separated by 0.15s idle spacing; progress polling starts at 0.5s, then1s. The finite play command is unchanged. Same-world native100 checkpoint/SaveComplete/hash and subsequent101+ advancement verified. Initial local normal-turn timings: 26.1s before, 19.9s after; small sample, not player-install latency.

Material-care pilot (23 October) was human-stopped partial170, not a225/250 pass.
An isolated same-save zero-turn probe used this maintained transport, verified
exact native160/80/20 plot-yield deltas, and restored all private properties and
world/treasury state. Cached production/Builder recommendations did not change;
native district-site/harvest decision response remains unverified. Use a fresh
primary capture for post-probe parity, not a frozen `snapshot(turn)`. Full evidence
and restoration limits are in `project/docs/research/mods/csc-ai-material-care-decision-paths-20261023.md`.


The follow-up candidate uses sustained actionable material-work urgency rather
than total empire Builder charges to activate work demand. Native resource/no-
district guards were verified on the same170 save: stale private marks added0
on empty/district tiles and160 on a valid material. No turn advanced. Saved-turn
recommendation scores remained unchanged after lower blanket improvement pressure;
this is not a fresh native decision test. Both diagnostic packages were removed
and original510/preferences restored. The separate offline `log_intelligence.py`
reconstructs archived byte-offset segments, deduplicates production contracts and
keeps repeated tree evaluations, unit events and current cohorts distinct. It
never connects to the game. See the decision-path report for evidence and limits.


## Opt-in Congress results acknowledgement —25 October

Profile workers enable `allow_observer_congress_review`. Only the shipped results
screen qualifies: Core observer/finite positive budget, UI same clock or lag1,
visible enabled Return + LastResults, hidden vote/proposal/next/pass controls and
review rather than resolution container. The shipped ClosePopup can request
WORLD_CONGRESS_LOOKED_AT_AVAILABLE; journal it as a results acknowledgement,
never as no-effect cosmetic code. No votes or proposals are submitted. Reserve
identity before transmission; an ambiguous/actual request cannot repeat. Native
140->145->150 progress followed a single acknowledgement with unchanged original
finite budget and frozen gameplay. This proves this recovery, not universal
Congress safety. Seven focused Lua51/Python tests cover guards and one-shot use.

An active source handoff may race normal native progress. If its fresh phase no
longer matches the proposed target/budget, defer and finish the existing operation
rather than raising before preservation. Two actual-method moving-phase fixtures
cover the observed transient143/remaining1 and completed145 cases. Avoid requesting
a handoff merely because a results acknowledgement did not advance instantly.

### Hidden observer first meeting (25 October 2026)

A hidden FIRST_MEET_NEAR_RECIPIENT session can stop finite autoplay even after a visible Congress results acknowledgement. Inspect the newest current-turn DiplomacyManager record and native session participants. The shared controller now permits only the shipped CHOICE_EXIT/busy decline for that exact first-meet type, requiring its native exit definition, observer0 phase, matching open session and one-shot transmission. It never selects the positive invitation or submits AddResponse/AddStatement. This is a diplomatic decline, not cosmetic playback. Native same-process recovery165 onward is verified; support for other first-meet types remains unproven. Preserve the current partial operation and resume its existing remaining budget without another activation or replay.



### Eliminated return player and uncontrolled AI-only flow

An inactive autoplay counter is not a stable boundary when the original return
player has died: a live test continued175->192 with local player-1/counter0.
State replies now include observer liveness without another roundtrip. The core
raises ObserverEliminated in active waits and ready checks; installed-profile
drivers preserve the terminal journal, leave through the supported Menu and
restore the test package/preferences. Keep studied AI seats autonomous
through the endpoint and record overruns as partial runs.

A Small Online Lite benchmark verified this exit after observer elimination
during the turn-235 interval. The turn-230 autosave reloaded with a pending
diplomacy warning. A normal guarded interval advanced to the last observed
living turn, 234. A finite continuation then ran to 250 and returned control
to a living seat at that endpoint. The original observer survived in the
reloaded segment. The comparison excludes the reload and extra handoff from
measured time and preserves the original and recovery records separately.
Targeted fixtures: ../test paths are in project/tools/ai_tuning/
test_observer_firstmeet.py and test_observer_elimination.py. Missing liveness in
legacy fixtures is unknown, not proof the observer is alive.


## Native probe boundary — 30 October 2026

The finite-play core and an experiment's surrounding lifecycle are different
components. The core does not launch/load Civ or attach a native observer.
Recent producer probe failures were in driver setup and input assumptions;
successful paused DLL observation is separate from AI decision exposure. Do not
diagnose DLL instability from a Python exception or a failed load readiness guard.

`log_capture.capture_log_baseline(path)` now supplies a shared read-only boundary
for native logs: a fresh paused load may not yet have created an AI CSV. It records
that absence explicitly, with offset0 and no observed prefix hash. After play,
`read_log_delta(path, boundary)` requires an actual file extending the same prefix.
It fails on absent post-play evidence, changed generation, wrong path or access
errors. Save the returned evidence metadata; a missing initial log is not proof
that no native decisions occurred. A replaced/truncated generation must be
preserved separately rather than silently merged.

Probe drivers should reuse this helper and the finite core rather than copy
dated Desktop executors. Native-save load paths must have a working precedent;
ACK is not load success. Declare any post-load reference difference explicitly
before intervention, compare the entire chosen baseline across arms, and never
silently omit fields or restore gameplay values to force parity.

Focused check: `python -B -m unittest -v full_game_controller.test_log_capture`
from `project/tools/ai_baseline`. No launch, native API or game-file mutation is
performed by these tests. This addition does not make a full probe lifecycle or
an observer part of the controller core, and is not an AI efficacy result.


## Shared session lifecycle —30 October2026

`session.NativeSession` now surrounds the unchanged finite core for fresh full
games and maintained probes. It takes explicit `inventory`, `hold`, `write` and
launch callbacks; it does not choose worlds, scientific gates or observer ABI.
Use `start`, `issue_load_once`/`load_once`, `issue_once` for a host,
`ready_after_issue(...,eligibility=...)` and `close`. Launch callbacks should
return the actual held process (including a supported Steam successor if their
protocol permits it), not a bootstrap PID. Attach requires complete inventoried
creation/path identity equality. Intent files use exclusive creation and fsync;
never reuse a partial output directory to retry an ambiguous operation.

`close` orders `before_menu` (observer freeze/capture/treatment restoration),
Menu, verified preference restoration, one ExitOK, exact held exit,
`after_native_exit` (observer exit verification), fresh owner absence, then the
guarded package callback. Callbacks must verify their promised postconditions.
Failure preserves evidence; it never kills foreign owners or overwrites changed
installations. Nonzero native exit cannot pass even after safe restoration.

`probe.make_probe_controller` supplies the native interface/diagnostics without
old Desktop executor imports. `ai_tuning/native_session_probe.py --help` exposes
the maintained zero-turn integration exercise. Source gate, reader, saved inputs,
target, optional observers and any finite play remain explicit probe policy.
Fullgame `native_profile_test.worker` now uses the same session for its fresh
path; historical live125 recovery remains separate. Full games keep light
capture and do not require a DLL observer.

Tests: `python -B -m unittest -v full_game_controller.test_session` (24 cases,
no native connections). Actual zero-turn110 integration and limits are recorded
in `project/docs/research/mods/csc-shared-native-session-20261030.md`. This is
not a new full-game or instrumentation-neutrality validation.

## Standard presentation recovery — 3 November 2026

Every controller constructed by `make_controller` now installs the shared
`presentation_playback` handlers. Probe and full-game callers receive them
automatically; individual trials do not need a special adapter. Existing
disaster, diplomacy and wonder-built handling is preserved. The additional
handlers acknowledge Natural Wonder discoveries and project-completion
cinematics through their shipped `Close()` routines.

A cold autosave can reopen a visible `WonderBuiltPopup` at its starting
turn. In Valencia the UI still displayed seat zero while Core confirmed
observer playback with 33 turns remaining. For continuous diagnostics
`play_replay(target)` now gives the Wonder and disaster handlers the
verified replay length, up to 50 turns. Ordinary intervals retain the
five-turn limit. The Wonder handler uses the shipped cosmetic close
function and records the result in `playback-recoveries.ndjson`.
The 17 December Valencia control reopened the same save (`ee71a8fcf56a`).
The receipt shows a visible T125 Wonder, a matching 33-turn Core budget
and a successful PopupManager unlock. The game reached T158 and restored
the original 144 installed entries and preferences.

Each acknowledgement needs fresh Core proof of an active, finite observer
operation, a matching UI clock and a visible exact popup context. Project-built
also requires its unique highest-priority popup-stack entry. Receipts preserve
the pre-call proof, result and stack read. Each handler has a per-interval cap
of eight acknowledgements and refuses to replay an ambiguous response. These
handlers issue no gameplay choices, production orders or turn activation.

Focused regressions: `python -B -m unittest -v full_game_controller.test_presentation_playback`
from `project/tools/ai_baseline`. The actual saved-game verification and its
limits are recorded in the native Quarter placement-choice report.

## Busy discovery during autoplay — 18 November 2026

The Pangaea customer-placement control progressed from130 through135 after a
Wonder popup closed, while a later optional guard could not obtain a fresh
Tuner context list. The controller now defers only `StateDiscoveryUnavailable`
inside progress polling and optional presentation checks. That exception means
the failed discovery transmitted no Lua. The next loop reads fresh progress on
the existing finite autoplay operation. Activation is never repeated; guard
reservations remain intact. Ambiguous sends and native Lua errors still fail.

The original interval deadline and ten-minute confirmed-progress bound remain.
If discovery stays unavailable, the latter reports missing confirmation rather
than diagnosing a native stall. Tests include an acknowledged popup close,
failure discovering the next context, and normal completion with one close.

## UI control lag and probe handoff — 4 November 2026

During the Quarter-penalty game at75, Core proved active finite autoplay with
local player-1 and observer0 AI-controlled, while the UI player object retained
its pre-autoplay human flag. The original warning guard skipped once, then its
next scheduled retry closed the troop-warning conversation and play resumed.
Warning, already-declared-war and whitelisted first-meet guards now use that
fresh Core control proof, retaining the independent UI clock/local-player gate,
session identity, participants and native exit-choice checks. A stale UI human
flag is recorded explicitly. Actual Core human control still prevents dismissal.
New Lua5.1 cases cover the discrepancy and all retained refusal conditions.

An attempted repair handoff arrived after play resumed and exposed a missing
`capture` method in the small probe adapter. The driver preserved its partial
80→81 interval and closed normally. `ProbeInterfaces.capture` now archives an
explicitly limited read-only phase receipt; both active and inactive handoffs
have adapter regressions. It does not invent a full experiment world snapshot.
See [the complete penalty investigation](../../../docs/research/mods/csc-ai-placement-penalties-20261103.md)
for the actual recovery, native observations and remaining scope limits.
