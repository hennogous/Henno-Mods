# CSC adjacency replacement — 2 October 2026

## Current 28 October — edge-icon parity correction, source only

Henno reported Base missing/Sales generic/Spec working, yields apparently correct,
and requested recovery of all fork fixes including river edges. The wrapper used
a native-first collection followed by an occupied-face skip. Changed to a single
placement-aware collection; eligible authored CSC object icons outrank generic
source/native art, and existing faces update/deduplicate while incoming flags and
other faces survive. Preserves repeated wrapped-neighbor faces. River mapping
already matched the fork and stays unchanged; Count retains native river aggregate.

New offline test_edge_icons.py uses actual wrapper/native support and the read-only
fork matcher: 48 role/native-conflict +48 ownership/visibility/band combinations,
384 river comparisons (all64layouts), signed half-yield totals, remote mill gate,
civic visibility, cache duplicates, wrapped faces, and four art source chains.
Previous HEAD wrapper independently fails Base/native-resource-class conflict;
fixed wrapper passes. Existing frozen parity:61rules/610mods/55sources/1465cases;
policy returns:20base/unique/200mods/220cases; placement text checks pass. Both
Quarters' Base/Spec/Sales metadata verified. No art changes needed.

Current human QA restrictions respected: no live connection, launches, settings,
deployment or installed CSC edits. Source ready for next normal ModBuddy build;
native visual confirmation still pending. Exact screenshot native classification
and active installed cooked art not read. Do not claim observed in-game recovery.
See durable integration doc's 28 October audit for semantics and reproducibility.

User authorized building the first version after the source audit. Scope is current
Bakers/Tailors plus all fork additions/fixes and the self-contained exact-Wonder
matcher. Future Quarter design docs are stale/speculative; do not implement them.

Current implementation/status authority:
`project/docs/integrations/csc-adjacencies.md`.
Pre-migration source audit: `project/docs/integrations/mab-independence-plan.md`.

- New engine in `Civ Supply Chains/Lua_UI/Adjacencies/`. No external dependency,
  MAB globals/events or patch-helper step. Old Ruivo folder remains unregistered.
- New package generated with Firaxis manifest task; reuses existing cooked art.
  Installed CSC test build and complete original backup described in durable doc.
- Offline: 61 rules, 610 modifier bits, 55 source registry, 1,465 comparisons pass.
- Live CSC-only: 26 rules/260 modifiers, no Ruivo tables. Native yield deltas,
  BASE/SPEC, customer returns, ownership removal, remote mill gate/removal, all
  source evaluator calls, preview, dispatcher tooltip and edge dedup pass.
- Fixed actual city district manager API (indexed, not Members). Guard resets
  after errors. Native GetProperty can return no values; assign before tonumber.
- Unit GetExperience():GetLevel exists only in UI; use bundled read-only bridge
  through ExposedMembers.CSC_Adjacency. Gameplay alone writes properties.
- Firaxis discovers ToolTipLoader_* on the loading screen too. Guard absent
  gameplay DefenseTypes / custom table before including presentation.
- Clean restart/reload initialization passed: 26 rules initialized, UI bridge
  context loaded, zero Runtime Error entries in captured clean Lua log. Native
  yield tests (180 assertions) were completed before reload. Native actions cache across
  an in-process load; full restart required to discover newly registered UI context.
  Tuner can expose a listener on 4319 after reload; this observed endpoint did not
  answer LSQ, so do not assume it is a working replacement for 4318. --port added.
- Original enabled mods restored and verified with `restore_mod_preferences.py`;
  game left at main menu. Snapshot is `Desktop/Codex/csc-adjacencies/original-mod-preferences.json`.
  The new CSC test package remains installed; original package backup is intact.
- Original fork is read-only at d852b8466cf7152f4fd76cacec5fa8c2084d7c0a; no
  unpushed commits on checked-out integration branch. Do not claim PR currentstatus.
- Tailors foundation/stage3 gate hashes are stale in unchanged Git HEAD too.
  Migrated focused SQL assertions pass all three existing phases. Approval/design
  metadata untouched. Full contract validator fails only those pre-existing hashes.
- MAB coexistence UI not verified: global AdjacencyBonusSupport.lua import can
  override unrelated MAB preview support. No promises of old-save migration.
- No Git commit/publish. Ruivo and Zegangani credited in manifest/source/docs.

Installed CSC skill references still describing MAB are historical for this task;
current AGENTS.md and durable implementation doc take precedence.

## Tooltip regression follow-up

Henno's screenshot showed icon/+amount without localized yield names, generic
"from Source (count)" lines. User explicitly asked to inspect current MAB. Its
preview uses five localized arguments: signed amount, yield icon/name, count,
object, distance; source templates pluralize their nouns and use "the" for one.
Restored this contract in own Presentation and localization, including provider
names and singular/plural generic source labels. Six material/sales text cases
match MAB's English templates; river/local/range/negative/percent/detail cases and
full gameplay parity pass. Rebuilt/installed package. User must restart Civ for
the new text/Lua; did not disrupt the active DX11 test game or mod preferences.
DX11 PID11460 listened on4319 but no LSQ response; no live rendering verification
claimed. Future tooltip tests must assert actual wording, not merely nonempty text.

Henno narrowed localization to effects/tooltips actually authored by CSC. All
61 frozen rules use SelfBonus and five source families (resource tag, district
tag, specific district, hills, river edges). Removed unused provider labels,
named-source templates and generated source/terrain labels. Kept shared
formatting and native yield/entity names, river edges and hills; the full
evaluator/provider capabilities remain. Generator uses the generic fallback
for unused source metadata. Add dedicated text alongside future authored rules.

Latest user Lua.log check: 3 SourceName crashes at Presentation.lua:64 in
civic-tree, map-pin and world-tracker district tooltip paths; indexing an absent
GameInfo table. Fixed by guarding each table lookup. Tooltip regression now
disables the world mock's auto-empty-table behavior, removes ResourceClasses,
and exercises river descriptions and both native tooltip dispatch wrappers.
Passes. Fixed package installed; fresh native confirmation pending. Gameplay
initialized 61 rules in the reported log; separate TunerMapPanel.lua:136 error
is stock Firaxis code. Do not claim this old log is clean after installing files.

Henno clarified the tooltip request: restore MAB's behavior for now, rather than
remove its existing section. Restored heading Modular Adjacency Bonus:, bullet
placement-format source sentences with count one, parenthesized owner names,
and local-player ownership gating (mill rows hidden until owned). Removed our
extra MustOwn/Requires explanatory sentences and unused localization. Uses
KIND_DISTRICT dispatch and numeric ID normalization like MAB. Native district
source icons, Hills/River capitalization and yield icon/name spacing restored.
Direct read-only execution of MAB's actual detail builder/helpers now compares
all five CSC source families plus mill ownership false/true; passes. Native
visual confirmation of the restored format remains pending.

12 October 2026: Henno reversed the earlier static tooltip presentation decision.
Remove the MAB-style Modular Adjacency Bonus appendix because authored district
descriptions already explain the effects better. Deleted/unregistered the loader,
removed Description/RuleDescriptions and the heading localization. Keep placement
preview and edge overlays. Updated wiring helper and existing text/live fixtures
so they cannot silently reintroduce the block. Installed only the affected
Lua/text plus removal of the loader from the existing manifest (no art rebuild).
Focused placement text and manifest/localization checks pass. Workspace-wide
diff whitespace check reports unrelated existing art/SQL whitespace; scoped
checks are used for this change.

9 November 2026, Detailed Map Tacks source review. Workshop 2428969051's
calculator already resolves adjacent tacks into projected plot features, but its
modifier allowlist omits the effect used by CSC SelfBonus. An optional calculator
wrapper can add CSC SelfBonus rows for all affected district tacks using the
bundled evaluator with a hypothetical plot/ownership reader. Keep future local
Mill choices separate from the ordinary district total. DMT has no public yield
provider hook in the inspected build. Conditional replacement of only its
calculator context is a proposed integration and needs in-game verification.
Building and Service forecasts require explicit assumptions beyond district tacks.

9 November implementation and native test. CSC conditionally wraps the Steam
calculator by context and imports the original DMT Lua. FireTuner exercised
actual DMT pin events and a native Wheat purchase. Five before/after district
yield comparisons passed for Bakers, Tailors and Commercial Hub, including
ordinary Hub Gold. Both future Mill options were shown separately, and a built
Wind Mill raised forecast and native Production from two to three. CSC also
started normally in a fresh game with DMT disabled. Test receipts are in
`Desktop/Codex/csc-dmt-20261109/`. Henno reaffirmed the Shadow Computer Use
restriction, now explicit in project AGENTS.md. Testing used FireTuner only.

9 November screenshot audit. Reloaded the screenshot map's turn-one autosave.
Cairo's City Center (plot 930) retained owned Flax, which supplies both Quarters.
Bakers had two Production from Wheat and Flax, then one from Flax after the
Campus consumed the Wheat. Tailors had three from Cotton, Flax and two river
edges. Settled DMT forecasts and completed native districts agreed before and
after. The earlier UI receipt predated synchronization of the fixture writes.
See `Desktop/Codex/csc-dmt-20261109/screenshot-yield-audit.txt`.

9 November DMT follow-up. Henno wants neutral tiles treated as future local
holdings in the badge, with no claim preamble. DMT uses its own Mill tooltip
format while CSC placement keeps its existing text. Preload the edited tack's
projected features before checking its neighbors so the old tack does not
trigger a false occupied-district warning. Focused checks using Workshop Lua
passed for edits both ways, real blockers, material visibility, and both Mill
lines. Three revised files were installed in CSC's local mod directory.

9 November DMT Sales correction. Henno confirmed DMT's conventions govern the
projection and CSC only adds its yields. The prior extra clearing and placement
checks rejected a Holy Site tack on Olives that DMT accepted. CSC now reads the
same projected tile features as DMT, with no placement checks, cache priming,
or separate refresh listeners. Verified on Henno's live plan without changing
the pins: Tailors at (20,24) receives +1 Gold and keeps +3 Production, and
Bakers at (21,24) loses the Olives Production while keeping +2 Gold. Installed
the updated CSC adapter on disk for the next game load.


## 16 November 2026: native policy badge correction

Henno supplied vanilla +2 Gold/+3 Production badges alongside 4 Gold/6 Production
plot tooltips. Shipped badge code directly formats GetAdjacencyYield; old CSC
comment claiming native policy percentages were included was incorrect. User
requested accurate policy-adjusted badges including doubled CSC returns. Stock
formatter now discovers direct policy adjacency effects and simple type gates,
applies active receiving-player percentages to native base only, then adds CSC
totals (already policy-adjusted). No gameplay change. Updated policy regression
runs Lua 5.1 and covers all12 direct vanilla effects, native-only/unique districts,
foreign policy, removal, mixed CSC/native and additive stacking:251cases PASS.
Durable details: project/docs/integrations/csc-adjacencies.md. Source only; no
rebuild/deployment/live confirmation. Existing unrelated WIP preserved.


## 16 November 2026: Extended Policy Cards estimates

User requested Quarter policy returns in EPC. Added optional
CSC_PolicyCardEstimates.lua RMA context wrapper, conditional BRS ModId
6f2888d4-79dc-415f-a8ff-f9d81d7afb53, LoadOrder12347. Original installed analyser
and native estimates retained. Exact CSC attachment IDs use shared live forecast
once per rule; other bit wrappers return zero, avoiding live policy/property
gates on unslotted cards. Additional card yield only, not postdoubling total.
RMA7.0 formatting omits Food0 with ipairs; numerical formatter probe handles
Food for affected summaries without duplication on corrected versions.
80Lua51 real-RMA aggregation/formatter fixtures + mixedGold/Food/Culture PASS;
actions JSON roundtrip PASS. No Workshop edits/gameplay changes/runtime deploy.
See durable csc-adjacencies.md. Existing WIP preserved.
14 December: placement tooltip now updates native source-category numbers with the same active policy multiplier as badges. CSC source lines are appended afterwards. Existing policy suite extended across all native cards/uniques, multiple categories, foreign cards, stacking, requirement text and localized fractional/grouped numbers. No live-game changes.
