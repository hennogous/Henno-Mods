# CSC bundled adjacencies — first implementation

_Implemented 2 October 2026; local Mill/unit-step source correction 4 November. Not a Workshop release._

## Scope and provenance

CSC now ships its own adjacency schema, modifier compiler, gameplay evaluator,
placement preview, overlays and localization. Its ModBuddy project
no longer declares MAB as a dependency. Players of this build do not need a fork
or a patch helper. Normal ModBuddy packaging includes the replacement.

The scope is implemented Bakers' and Tailors' gameplay, all additions/fixes in
Henno's MAB integration branch, and the historical specific-Wonder capability.
Future Quarter designs do not define additional requirements for this version.
This is a CSC engine, not a general replacement for every inherited MAB feature
or an API for other mods that write Ruivo's tables.

Credit **Ruivo** for [Modular Adjacency Bonuses Core](https://steamcommunity.com/sharedfiles/filedetails/?id=3429735059)
and its [source architecture](https://github.com/revoltl/NEW_ADJACENCY_BONUS_BY_RUIVO):
declarative rules, plot counting, ring traversal and property-backed modifiers
made this work possible. Credit **Zegangani** for the specific-Wonder approach.
The shipped manifest includes both acknowledgments. The new engine is independently
implemented; MAB source is used read-only by differential tests, not vendored.
The renamed stock adjacency support file preserves Firaxis' native UI behavior.
Keep these credits in CSC's release notes and Workshop description.

Reference: clean local `test/all-features` at
`d852b8466cf7152f4fd76cacec5fa8c2084d7c0a`, compared against upstream base
`e978e6c`. See the [audit and migration plan](mab-independence-plan.md) for the
commit inventory and distinction between fork work and the older Wonder helper.

## Source layout and loading

All shipped engine files are under `Civ Supply Chains/Lua_UI/Adjacencies/`.

| File | Responsibility | Order |
|---|---|---|
| `CSC_AdjacencySchema.sql`, `CSC_AdjacencySources.sql` | Own rules, objects, providers, bits and source metadata | 90 |
| Quarter / ModSupport SQL | Existing resource and district tags, material config | Existing orders |
| `CSC_AdjacencyProcessor.sql` | Generate CSC rules and object labels from those tags | 3000 |
| `CSC_AdjacencyModifiers.sql` | Unique clones, signed bit modifiers, requirements, attachments | 4000 |
| `CSC_AdjacencyCore.lua` | Shared matching, ring traversal, eligibility, amounts | Imported 490 |
| `CSC_AdjacencyGameplay.lua` | Event refresh; sole writer of plot properties | 501 |
| `CSC_AdjacencyPresentation.lua` | Shared signed previews and edge selection | Imported 490 |
| `AdjacencyBonusSupport.lua` | Native placement support plus CSC preview/overlays | Imported 501 |
| `CSC_AdjacencyUI.xml/.lua` | Native UI unit-level read exposed to gameplay | InGame 501 |
| `Text/CSC_ADJACENCY*_TEXT.sql` | Generated from `project/localization/` Markdown | 4000 |

Edit `project/modbuddy/CivSupplyChains.actions.json`, then run the normal ModBuddy
action check/patch tools. Localization is regenerated with `loc_md_to_sql.py`.
The old `Lua_UI/Ruivo_Adjacencies/` directory remains historical reference but
is unregistered and absent from the new package, including `patch_mab.py`.

## Detailed Map Tacks

When the Steam Workshop mod (item 2428969051) is active, CSC replaces its
`dmt_yieldcalculator` entry point with `CSC_DetailedMapTacks.lua`. The wrapper
loads DMT's own exported calculator and adds CSC's district base yields after
DMT computes ordinary adjacency and its multipliers. DMT owns pin updates,
placement warnings, cache and display. CSC reads the same projected district
and resource types as DMT's own yield calculator, including resource removal
when a tack replaces a luxury. Neutral tiles count as future local holdings
for CSC's ownership gate. Mill options appear as tooltip lines with the Mill name in
parentheses. A functioning local Mill contributes to the ordinary tack total.

In a disposable turn-one game with the Steam version, FireTuner exercised real
pin add/remove events, a planned Campus consuming Wheat, a native tile purchase,
river rounding, and a local Wind Mill. The Bakers', Tailors' and Commercial Hub
forecasts matched the actual completed districts in the fixture, including the
Hub's normal Gold adjacency. The adapter covers district yields. Building
transactions and Services need a separate forecast with their own assumptions.

## Coverage matrix

| Behavior | Implementation | Evidence |
|---|---|---|
| Bakers/Tailors BASE and SPEC materials, ownership, optional material tags | Own processor plus visible resource tag matcher | 61 frozen rules equal; native BASE/SPEC production and ownership transition |
| Quarter sales and customer return yields, unique customer tags | District tag matcher; processor propagates tags to replacements | Frozen generated rows and 610 modifier effects/collections; native yields |
| Water Mill river bonus and Wind Mill hill bonus | Local functioning Mill; CITY wrapper; one Wind/three Water unit steps |20 native payout/locality cases pass; direct repair fails; normal queued repair also fails to recover the affected checkpoint. Earlier remote-Mill result is historical and superseded. |
| Tailors river segments, fractional totals | Native river count; truncate total toward zero | Native yield delta; positive/negative fractional fixture |
| Ring min/max bands, ring zero, wrapped-map deduplication | BFS over native neighbors | 7×7 and tiny wrapped worlds; ring bounds and ownership combinations |
| MustOwn across changed gameplay source families | Per-source ownership semantics | Differential comparisons to fork; native resource ownership removal |
| UI ring sources retain fork ownership semantics | UI ring variants ignore MustOwn as the fork does | Differential comparisons; all 55 sources execute live |
| District TypeTags and vocabulary | Cached tags plus district/resource vocabulary validation | Synthetic tags and real frozen database tags |
| Unique clones retain options, including DistrictModifiers/NewMethod | Copy complete authoring row before modifier generation | Dormant SQL clone fixture |
| Negative provider amounts and ten-bit encoding | Signed modifier amounts; magnitude bits; cap 1023 | Negative SQL fixture, fractional values, overflow, decreasing to zero |
| Signed previews and negative loyalty icon | Shared presentation helpers | Signed formatting fixtures; district tooltip appendix intentionally removed |
| Overlay priority and ring-1 applicability | Eligible object icon before source fallback and native art | Full collector regression, ownership/visibility/bands and cached-face deduplication |
| River overlay on all six directions | Shared geometric edge matcher | Six-direction fixture; native overlay call |
| Resource visibility changes | Query current tech/civic knowledge on each evaluation | Discovery transition without cache rebuilding |
| Exact named Wonder | Completed, player-owned BuildingType presence in band, capped at one | Wrong/incomplete/foreign/out-of-band dormant fixture; no external helper |
| Property matching and absent keys | Forward key correctly; absent native values count zero | Independent correction tests; all property sources execute live |
| Unit levels in gameplay and UI | Bundled UI read bridge for native UI-only GetLevel | Mock bridge regression; live read matched UI; UI context loads on clean restart |
| Refresh after errors, incomplete/removed districts | Native indexed city district manager; reset guard even on error | Entry-point regression, injected failure/retry, completion/removal |

The 55-source registry is declared explicitly in `CSC_AdjacencySources.sql` and
checked against the evaluator registry. Inherited MAB city population, governor,
and other unrelated statistical sources are not promised by this inventory.
Unused provider types are compiled, with native effect existence checked; their
individual effects have not all been exercised in a live game.

## Important semantics

**4 November local Mill correction:** Henno explicitly confirmed that a Mill
enables only the bonus of its own Quarter. Both generated Mill rows now specify
CITY scope. Their active building graphs use one conditional +1 step for Wind
and three for Water; generic rules keep signed ten-bit encoding. The shared
core checks local functioning ownership and publishes Boolean step properties,
clearing legacy Mill bits during synchronized reconciliation. Old numeric
modifier definitions remain dormant for saved references, without their old
building attachments. See the [implementation and offline checks](../research/mods/csc-ai-local-mill-unit-steps-20261104.md).

**5 November native follow-up:** the [combined Mill/building study](../research/mods/csc-ai-mill-building-study-20261105.md)
verifies actual Wind0/1 and Water0–3 payouts, local scope, removal and building
pillage/repair. Direct Quarter repair leaves native Production0 despite healthy
objects and STEP1=1, including after a turn and exact reload. This failed case
is preserved. Normal queued repair later completes at4 without recovering this
affected checkpoint; a pristine gameplay lifecycle remains untested. The AI consumes
only the smaller roots, but still omits their geographic/property eligibility.
This supersedes the previous intentional-parity description of remote activation.
The installed package and native behavior have not been updated/validated: Henno
chose offline checks only, keeping FireTuner open. Smaller capacity does not repair
the AI's omitted conditions; native forecast and save behavior still need checking.

- Rings are inclusive; `MaxRings` takes precedence over `Rings`. Max zero means
  the placement tile. A positive max below min normalizes up to min.
- Resource quantities count matching plots, not deposit units. Hidden resources
  contribute only after the owning player's required technology/civic.
- Mill rows explicitly use `COLLECTION_CITY_DISTRICTS`: a Mill elsewhere does
  not activate a receiving Quarter. Gameplay verifies the exact local building
  location; UI uses the validated OnePerCity/prerequisite contract and supported
  district lifecycle checks. Planned-Mill site evaluation remains an explicit
  future-benefit branch, separate from actual-state activation.
- For generic rules, negative amounts are generated in SQL. Bits store magnitude;
  raw/encoded amount properties retain sign, capped at magnitude1023. The two
  Mill rules instead have validated nonnegative maxima1/3 and `_STEP_n` flags.
- The gameplay script refreshes relevant districts across alive major players.
  It clears removed/changed rules and writes only changed properties. City district
  managers use `GetNumDistricts()/GetDistrictByIndex()`.
- **Local updates (29 December).** When all loaded rules have known local
  dependencies, a resource event only checks resource rules on the source
  tile and its neighbours. Building changes and district progress check all
  rules in that same area, including incomplete districts. The lookup spans
  city borders, uses current ownership and visibility, and sorts writes by
  plot index and rule ID. Features, improvements and roads have no direct
  source in this rule set. Their accompanying deposit, ownership or district
  changes have separate events. The first update still reconciles the world.
- Player turn starts, production completion, research, civics and policy
  events refresh the owner's empire, including exchanges across cities.
  Mill repairs can end with only `CityProductionUpdated` after the pillage
  flag clears. Match its third argument against the building indices from
  unit-step rules, then read the live building state. The same event also
  fires during progress, so it cannot establish that a repair succeeded.
  An ownership event checks the changed tile and its neighbours on both
  sides of the border. First compare city IDs and district counts against
  the last full inventory. Civ can expose a distant new foundation here
  before the district event arrives. Any inventory discrepancy or ambiguous
  location triggers a full refresh before local writes begin.
- Game turn starts, district additions/removals, pillage, terrain changes,
  city lifecycle and `BuildingConstructed` retain full reconciliation.
  Construction can expose a changed return in a different empire. Only a
  full pass replaces the previous inventory. The optional [event audit](../../tools/native_ai/late_placement/adjacency_event_audit.py)
  checks each scoped callback immediately against a read-only global pass.
  A new source, nonlocal building gate or wider band disables the shortcut
  for the whole game until its dependencies are understood. Keep this default
  when adding future rules. See the [five matched replays](../civ6-ai/core-performance-20261229.md)
  and [local event tests](../../tools/adjacencies/test_event_refresh.py).
- UI previews evaluate without writing gameplay properties. Unit-level reads
  use a bundled InGame UI bridge because native gameplay lacks `GetLevel()`.
- Multiplayer hardening (20 October): mutation and stale-clear order is sorted;
  script initialization only builds caches. Reconciliation uses shared
  `GameEvents.PlayerTurnStarted` / `OnGameTurnStarted` and gameplay changes,
  without local load callbacks. See [runtime hardening](csc-multiplayer-hardening.md)
  for validation evidence and the unverified dormant unit-level bridge boundary.
- The property argument forwarding, empty-key handling and stale-bit clearing
  are deliberate corrections. Do not preserve fork crashes as parity behavior.

### Policy cards and unified placement totals — 20 October 2026

**Quarter cards.** Give `Data/CSC_Policies.sql` its own database action
at 3500, between rule generation at 3000 and modifier compilation at 4000.
In the first live run Civ loaded the policy file first within a shared
action, despite the order in the manifest. All three cards could be slotted
but none had any modifiers. A replay against an already populated database
can mask this failure. The file registers Assize of Bread at Feudalism,
Cloth Halls at Medieval Faires and Pharmacopoeias at The Enlightenment. At 16000,
Grand Eras moves only Cloth Halls to Estates alongside the Tailor.
See [industry policy effects](csc-industry-policies.md) for the other six cards.
The policy file maps each receiving Quarter's bounded
base rules to its Economic card in `CSC_QuarterAdjacencyCards`. The 4000
compiler pays a second copy from the base rule's existing `_TOTAL` count.
River segments round down in pairs before doubling. The Wind Mill checks
one tile. Both Mill counts depend on the functioning building in that city.
These three adjacency cards leave the stored base amount, transactions and AI placement yields unchanged.
Placement, map tacks and the Quarter lens apply the active card once to the
rounded amount. BRS estimates one extra copy regardless of slot state.
Policy and government changes clear the pin's formatted text cache.
The next hover reads the current card even if the open lens keeps the
same marker snapshot.

**Live regression, 30 December 2026.** On DX11 with Gathering Storm, CSC
and official content, the first build (`9c0dede4`) registered zero policy
effects. The corrected build loaded 13 source mappings and 64 active-card
modifier bindings. For a fresh test, check the actual order in `Modding.log`
and count `PolicyModifiers` for each policy in `DebugGameplay.sqlite`.
Optional integrations can add sources.

On turn 1 of a disposable game, FireTuner placed all three Quarters next
to the same Commercial Hub, each with a matching improved resource.
Bakers also had a working Wind Mill on hills. Each lens stayed open through
two calls to the Government screen's `RequestPolicyChanges` API, first
equipping the corresponding card and then replacing it with God King.
The same pin's mouse-enter callback was invoked at each step. The test
copy displayed the button's tooltip text in a fixed native tooltip grid
for screenshots. It did not clear the cache or compute any display values.

| Card | Plot | Production before / active / removed | Gold before / active / removed | Hub return shown throughout |
|---|---:|---|---|---|
| Assize of Bread | 1313 | 2 / 4 / 2 | 1 / 2 / 1 | 1 Food |
| Cloth Halls | 1254 | 1 / 2 / 1 | 1 / 2 / 1 | 1 Culture |
| Pharmacopoeias | 1193 | 1 / 2 / 1 | 1 / 2 / 1 | 1 Science |

The ledger matched the district's `GetAdjacencyYield` for Production and
Gold at every step. Removal restored the entire original tooltip string.
The other Quarters and Hub kept their yields. This checks re-hover with
an unchanged pin, not continuous repaint beneath a stationary pointer.

**Customer cards.** Quarter SQL declares `CSC_QuarterPolicyAdjacencyConfig` rows. The late processor
copies each matching customer return into a policy-owned `SelfBonus` rule,
retaining its actual yield, rings, ownership and direct unique replacements.
Since 13 December 2026, the card pays its share directly to the receiving
district. Six thresholds read the exact base return's `_TOTAL` property,
which counts matching owned neighbors. Each pays the difference between
the current and previous rounded totals. Two neighbors at +1 give +2
normally and +4 with the card. At +2 the same layout would give +4 and
+8. Fractional rates accumulate before truncation. No per-district child
modifiers are created by the new card bindings.

The compiler still declares the original IDs in their original order.
Existing saves can carry old active modifiers until the next card change.
Removing those definitions gave one Harbor 3,069 Production on reload.
The Lua writer maintains old flags only on plots that already have them.
Ordinary district adjacency, the two local Mills and unrelated providers
retain their respective encodings. See the [wildcard replay](../civ6-ai/apothecaries-lite-121226117.md#replaying-the-fix).

| Receiving district | Quarter return doubled | Policies |
|---|---|---|
| Commercial Hub | Bakers Food, Tailors Culture, Apothecaries Science | Town Charters, Economic Union |
| Harbor | Tailors Production | Naval Infrastructure, Economic Union |
| Holy Site | Tailors Culture, Apothecaries Faith | Scripture |
| Campus | Apothecaries Science | Natural Philosophy, Five-Year Plan |
| Theater Square | Tailors Culture | Aesthetics, Sports Media |

The shared core already checks the receiving player's active policy. Gameplay
now refreshes on native `GovernmentPolicyChanged` and `GovernmentPolicyObsoleted`
events as well as `GovernmentChanged`; the old `PolicyChanged` name was incorrect.
The native policy binding activates and removes the extra yield. The UI
and tooltip properties still use the player's current card choices.

Placement previews expose numeric custom totals to the Firaxis yield formatter
through an optional fourth argument. It adds them to the native adjacency before
formatting one icon/amount per yield. Correction, 16 November: the native
`GetAdjacencyYield` badge query returns base adjacency, so the shared formatter
now applies active vanilla policy percentages to that native amount first; CSC
additions already contain their policy returns and are added afterwards. Numeric totals remain independent of tooltip text. Quarter base and policy
contributions share one source-detail sentence. Non-yield providers stay separate;
ordinary native-only callers and Housing previews retain their existing behavior.
The retired district tooltip appendix remains absent.

`project/tools/adjacencies/test_policy_returns.py --database <read-only-gameplay-db>
--dependencies <lupa-folder>` verifies SQL policy graphs, duplicate-safe generation,
native modifier preservation, policy events, 0–6 adjacent sites, ownership/removal,
unique replacements, mixed Bakers/Tailors returns and merged native/custom UI.
The three-Quarter replay database covers **14 mappings, 32 base/unique
policy rules, 192 direct steps and 383 gameplay/UI cases**. The fixture
also checks rates of 0, ±0.5, 1.5, ±2 and 200 at all seven counts,
including the existing cap. The earlier two-Quarter suite covered nine
mappings and 20 rules with the previous encoding.

Tailors records this user-authorized amendment in its implementation contract.
The Bakers gameplay-reference hash was refreshed only for the authorized SQL
change. Full Tailors validation still has the pre-existing Bakers localization
source-lock mismatch and unreconciled canonical Bakers material declaration;
these are not policy-return failures.

## Edge-icon parity audit — 28 October 2026

Henno reported missing Base Materials icons and generic district icons in place
of Sales, while the shown yields remained correct. The previous wrapper collected
native icons first, without the placement plot, then skipped faces already occupied
when adding CSC art. It could therefore mask the authored material/Sales role.

The CSC collector now selects once per direction with the placement plot, following
the fork's five-argument call path. An eligible object's authored art takes priority
over source fallbacks and native art; an existing face is updated rather than
blocking the custom icon. Incoming flags and unrelated faces are preserved,
duplicate records are collapsed, and repeated wrapped-map neighbors retain their
distinct faces. Native-only districts still use the native collector.
Giving CSC role icons priority over native art is an intentional correction to
the older native-first behavior, including that legacy behavior in the fork.

The six-direction river mapping already matches `test/all-features` at `d852b84`
and is retained. Counts still use the same native `GetRiverCrossingCount()` as
MAB; fractional signed totals retain truncation toward zero. Ring zero, inclusive
bands, MustOwn, current tech/civic resource visibility and owner-building gates
remain shared with the gameplay evaluator. The district-tooltip appendix remains
removed as requested; this audit does not reinstate it.

`project/tools/adjacencies/test_edge_icons.py --reference <fork> --dependencies
<test-deps>` runs entirely offline using the real CSC wrapper and native support:

- 48 role/native-conflict cases cover Base, Specialty, Sales and reciprocal Goods
  on all six faces. The previous wrapper fails the Base/native-resource-class case.
- 48 combinations cover ownership, visibility and ring bounds; civic discovery,
  negative rules, cached empty/generic faces, repeat calls and wrapped faces are
  checked separately. Explicit object art also outranks an earlier river fallback.
- All 64 river-edge layouts produce **384 comparisons to the fork's actual
  matcher**, plus native aggregate counts, positive/negative half-yield totals
  and remote-city mill activation.
- Both Quarters' Base/Spec/Sales mappings and all four role art chains are checked
  through Overlay, XLP, AST, material and texture sources. No art edits were needed.

All pass. The broader offline MAB suite also passes **61 frozen rules, 610 bit
modifiers, 55 sources and 1,465 comparisons**, retaining negative providers,
clone flags, ownership and ring coverage. The policy-return suite passes **20
base/unique rules, 200 policy modifiers and 220 gameplay/UI cases**; placement
sentence and removed-tooltip-hook checks pass too.

This is source-level evidence. The running human-QA game, installed package,
preferences and settings were not accessed or changed; no live controller or
new game was started. Normal ModBuddy rebuild and in-game visual confirmation
are pending. The screenshot's native classifier and cooked art were not inspected.

## Tests and reproducibility

Tools are under `project/tools/adjacencies/`; fixtures under
`project/tests/adjacencies/`. Review outputs are in
`C:\Users\Shadow\Desktop\Codex\csc-adjacencies\`.

1. `capture_baseline.py` records an immutable runtime database and rule inventory.
   `mab-rules.json` pins the database SHA and fork commit.
2. `test_parity.py --reference <fork> --database <snapshot> --dependencies <test-deps>
   --output <review-folder>` reads the reference, never edits it. Result: **61 rules,
   610 bit modifiers, 55 sources, 1,465 differential comparisons passed**, plus
   independent correction, gameplay-entry and UI formatting tests. All 24 provider
   effect/collection mappings match the reference; dormant negative rules verify
   signed bits and provider-specific arguments for each provider.
3. `build_test_package.py` uses Firaxis' native manifest task and existing cooked
   art to create a gameplay/UI package. It does not perform a new art cook.
   `install_test_package.py` backs up the installed CSC first, overlays the package
   and verifies file hashes. Final package: **404 files**, no MAB dependency/helper.
4. `test_live.py --disposable-turn-1-game --output <review-folder>` explicitly
   requires a disposable fresh game. It mutates cities, districts, resources,
   ownership, rivers and mills. It compares actual native district yields against
   a separately captured baseline with CSC properties cleared, rather than only
   checking Lua counts. Result: **passed** with CSC alone, **26 base-game rules /
   260 bit modifiers**, no Ruivo tables. **180 native yield assertions** passed.
   Preview, tooltip and edge-face checks pass.
5. The saved fixture was loaded after a full process restart. Both gameplay and
   the new UI bridge initialized, with **zero runtime errors** in the clean Lua log.
   In-process reload had retained cached action metadata; restart was needed to
   discover the new UI registration. `reload-report.json` records initialization
   evidence; yield delta assertions were run before the reload.

Installed test build:
`C:\Users\Shadow\Documents\My Games\Sid Meier's Civilization VI\Mods\Civ Supply Chains\`.
Recoverable original:
`C:\Users\Shadow\Desktop\Codex\csc-adjacencies\installed-mab-backed-backup\`.
Disposable fixture save: `CSC adjacency parity 2026-10-02.Civ6Save`.
Original mod preferences are recorded in `original-mod-preferences.json` and were
restored and verified after testing (`restored-mod-preferences.txt`). Civ VI was
left at the main menu. The CSC test package remains installed. For another CSC-only
test, capture/restore preferences again; `restore_mod_preferences.py` uses the native
Modding API. Do not mistake a test's disabled optional mods for a user's preferences.

## Remaining release checks

### District tooltip appendix removed (12 October)

Henno requested removal of the MAB-style **Modular Adjacency Bonus:** block
because the authored district descriptions explain these effects more clearly.
The tooltip loader is deleted and unregistered; its description helpers and
heading localization are removed. Placement yield previews and edge overlays
remain active. Future wiring must not restore this appendix.
The focused tooltip check still compares placement sentences to MAB and verifies
the retired loader is absent from both source actions and the ModBuddy project.
The installed CSC package received only the affected Lua/text and manifest changes.

Customer district info tooltips use `ToolTipLoader_CSCQuarterCustomers.lua`
to append base sales returns to the stock adjacency list with its localization
template. The loader reads the generated rules, so it picks up unique replacements
and enabled mod integrations. Policy doubling remains conditional and is shown
in placement previews.

### Private AI yields in tooltips

CSC reserves `YIELD_CSC_AI_*` for planning. Keep those rows available to
gameplay and out of player-facing text. `CSC_ServicePresentation` provides
the following UI helpers.

* `FilterUIYields` gives the current UI context a filtered view of yield
  and adjacency iterators. Native indexed lookups remain available.
  `ToolTipLoader_CSCQuarterCustomers` installs it for ToolTipHelper,
  including the stock CitySupport, report and PlotInfo paths. The
  Civilopedia page installs it independently. Do not install it in
  gameplay or the AI's separate adjacency reader.
* `VisiblePlotData` gives the stock and Simple UI tile tooltips a clean
  view of both `Yields` and `DistrictYields` before formatting. This also
  handles specialist output. The Quarter lens uses `IsPlanningYield`
  when formatting its own totals.
* RHAI5 v5.224 replaces the map reader at order 10950, after both CSC
  wrappers. Its `ToolTip_Adjust.lua`, district Civilopedia and report
  support consult `RHAITags` by **yield name key**. The RHAI5-only
  `ModSupport_RHAI5_UI.sql` registers the private names at 800014 after
  both AI catalogues. Keep this independent of the Lite profile so the
  shared connector stays hidden even when the Workshop planner is disabled. The 25 December database
  had 177 private adjacency entries under one missing key. The patch
  covered all 177 in a copy. Run `project/tools/ai_baseline/test_rhai5_ui_filter.py`
  with `--rhai <Workshop folder>` and `--lua-dependencies <lupa folder>`
  to replay the installed map reader against district, worker and tile yields.

The 13 December three-Quarter database contained 60 private adjacency
entries. Running the installed stock formatter offline removed all 60,
including the twelve lines on Apothecaries, and preserved ordinary
adjacency text. The Gathering Storm plot formatter kept 4 Gold,
2 Production, Herbalist and Apothecary when given a private score of 5.
Use `test_tooltip_text.py`, `test_ai_ui_filter.py`, the Pedia tests and
the Quarter lens suite when changing those paths. A third-party UI that
replaces these readers entirely needs its own check.

### Tooltip regression corrected (2 October)

Henno's screenshot caught a wording regression: the initial placement line omitted
localized yield names, distance, and source nouns, and appended the count in
parentheses. CSC class labels themselves were already localized. MAB's current
preview passes signed amount, yield icon/name, count, object name and distance to
localized source templates. The bundled presentation now follows that contract
with CSC-owned text, including singular/plural resources/districts and native
localized yield names. District detail lines also include the yield name.

Localization is scoped to authored CSC gameplay: all 61 captured rules use
`SelfBonus`, with resource tags, district objects/tags, hills and river edges.
Only resource/district/terrain preview templates, river-edge and hill labels,
the shared fallback template and the tooltip heading are shipped.
Unused effect names and source labels were removed at Henno's request. The
55 evaluators and 24 provider mappings remain; unused source metadata points to
the generic fallback label. Add dedicated text when CSC first authors rules
using another family, rather than prewriting speculative localization.

`test_tooltip_text.py` compares six material/sales sentences to the read-only MAB
English templates and checks river, local terrain, wider ranges, signed yields
and detail wording. It also verifies the reduced label inventory; negative
loyalty icons and percentage encoding remain covered separately. These text
checks pass; native visual review of the
corrected package remains pending. The updated package is installed; restart Civ
VI before loading the test game to refresh Lua and localization. Gameplay parity
remains unchanged and passes. The running DX11 game's 4319 debugger endpoint did
not answer this client's queries, so no live session or mod selection was changed.

### Release checklist

Henno subsequently requested restoration of MAB's district tooltip presentation.
It now uses **Modular Adjacency Bonus:**, bullet lines using the placement source
sentence with count one, and owner names in parentheses. Building-owned lines
appear only when the local player owns the required building, as in MAB.
The replacement's extra ownership and building-requirement sentences and their
localization were removed. Native district source icons, Hills/River capitalization
and yield icon/name spacing follow MAB. The loader uses `KIND_DISTRICT` dispatch
and normalizes numeric district identifiers, matching MAB's hook.
`test_tooltip_text.py` executes MAB's detail builder and helpers read-only and
compares all five authored source families plus a mill with ownership off/on.
The comparisons pass; updated native visual review remains pending.

The subsequent live Lua log exposed a missing-table lookup in `SourceName`,
triggered by river descriptions through the civic tree, map-pin popup and world
tracker. The lookup now skips unavailable `GameInfo` tables before indexing.
The text regression uses strict native-style missing tables and exercises both
tooltip dispatch paths; the original mock's automatic empty-table creation had
hidden the failure. The corrected package is installed; confirmation in a fresh
native session is still pending. The same log also contained an unrelated
Firaxis `TunerMapPanel.lua:136` startup error.

- Human visual review of placement icons/tooltips and usual playtesting.
- Live optional-mod smoke test; the 61-rule SQL fixture already covers the
  captured optional integrations, but it does not prove every active mod combination.
- Coexistence with MAB used by unrelated mods is **not verified**. CSC currently
  imports the global `AdjacencyBonusSupport.lua`; this can replace MAB's placement
  UI support even though gameplay IDs/properties do not collide. Resolve/test that
  combination before advertising coexistence. Do not add a dependency to hide it.
- Old MAB-backed campaigns are not claimed to migrate. Test with a new game.
- Current Tailors contract validation reports pre-existing stale foundation and
  stage3 design-slice hashes (also present in Git HEAD). The migration does not
  change design approval metadata. Focused migrated SQL assertions pass foundation,
  materials/stage2 and stage3 independently.

No Workshop publication or Git commit was made by this implementation.


### Native policy adjacency badges - 16 November 2026

Henno's vanilla screenshots establish that the ordinary lens badge reports +2
Gold / +3 Production while plot tooltips report the policy-adjusted 4 / 6.
The shipped `DistrictPlotIconManager.lua` calls `GetAdjacentYieldBonusString`,
which formats `plot:GetAdjacencyYield` without applying policy percentages.
The previous CSC wrapper comment claiming that query included them was wrong.

`CSC_StockAdjacencyBonusSupport.lua` now discovers direct
`COLLECTION_PLAYER_DISTRICTS` / `EFFECT_ADJUST_DISTRICT_YIELD_MODIFIER` policy
links from GameInfo. It accepts unrestricted subjects or a single non-inverted
district-type requirement, reads Amount/YieldType, and handles direct unique
replacements. Unknown compound or owner requirements are excluded. Static
configuration is cached; the receiving player's active policies are checked on
every badge draw. Policy percentages add together before CSC's already-adjusted
flat contributions are added. This covers native-only districts as well as CSC
customers. Gameplay yields are unchanged. The source-breakdown amounts now use
those same policy percentages while retaining their existing categories.
For example, Town Charters shows +4 Gold and +2 Food for base +2 Gold and one
adjacent Bakers Quarter. Five-Year Plan plus Collectivism shows +9 Production
from base +3, retaining unrelated yields.

The current gameplay database supplies all 12 vanilla direct policy effects.
Executed Lua 5.1 / in-memory SQL regression passes 251 gameplay/UI cases,
including policy on/off, foreign-player isolation, all direct unique replacements,
native-only districts, mixed native/CSC yields, stacked percentages and Housing.
This is source/offline validation; a ModBuddy rebuild and in-game check remain
pending. No installed game files or gameplay modifiers were changed.


### Policy-adjusted placement tooltip categories - 14 December 2026

The placement tooltip now scales the amount next to each native yield icon by
the same active-policy multiplier used for the badge. For example, Naval
Infrastructure changes the existing sea-resource line from +2 Gold to +4 Gold.
Source names, counts, ordering and placement requirement text stay as supplied
by the engine. Locale number formatting handles grouping and decimal separators.
CSC sentences are appended after this adjustment, since their source amounts
already include the corresponding policy return.

The policy suite checks all 12 vanilla direct adjacency effects and direct unique
district replacements, policy activation/removal, foreign-player isolation,
multiple source categories, stacked percentages, mixed native/CSC yields,
fractional amounts, grouping and decimal-comma formatting. The Harbor screenshot
case accounts for +4 native Gold and +2 CSC Production in the existing categories.
This is source/offline validation; a rebuild and in-game review remain pending.

### Extended Policy Cards / Better Report Screen estimates - 16 November 2026

Extended Policy Cards calls `ExposedMembers.RMA.CalculateModifierEffect` from
Better Report Screen. Its displayed figure is the additional income a policy
grants, not the district total after doubling. The optional
`CSC_PolicyCardEstimates.lua` adapter now runs in a separate paired XML/Lua
context. BRS keeps its original `RealModifierAnalysis` initialization; CSC attaches
through the exposed API after it is ready. Workshop files remain untouched. The
optional context is conditional on Better Report Screen's ModId, so it also
benefits that mod's policy report without requiring Extended Policy Cards.
The former replace-and-include approach was removed after the Government-screen
regression report. See [loading, fallback and regression details](csc-policy-card-estimates.md).

The adapter recognizes exact registered CSC policy-return attachment IDs. It
forecasts each rule once from completed, unpillaged receiving districts using
the shared ownership/rings/count/amount evaluator. Only the active-card gate is
bypassed, so unslotted cards and slotted cards report the same intrinsic policy
benefit. It returns the full forecast on the first registered step and
zero on its siblings. This also covers a fractional rate where the first
paying threshold requires two neighbors.
Numeric yield tables, compact summaries and detailed tooltips all receive the
CSC return. Forecast state lasts for a single synchronous RMA request.

Installed RMA 7.0's `YieldTableGetInfo` uses `ipairs` over engine yield IDs and
can omit Food at ID zero. A numeric probe detects that behavior; the adapter
includes Food in affected policy summaries and CSC detail text without
duplicating it if the installed formatter is already corrected.

`test_policy_card_estimates.py` executes the adapter with the installed RMA's
actual aggregation and formatting functions under Lua 5.1. The 128 fixtures cover
all 32 base/unique policy rules at 0/1/2/6 adjacent sites, unslotted/slotted cards,
pillage/construction, city filtering, foreign ownership and refreshes. Additional
mixed Economic Union checks retain native Gold while adding Bakers Food and
Tailors Culture, and check missing-player and unrelated-modifier passthrough.
All pass offline. Separate-context lifecycle tests now cover immediate, delayed
and missing APIs, duplicate events and failure recovery; EPC's actual card
renderer also runs with stand-in controls. ModBuddy action round-trip and 11
packaging tests pass. On 31 December 2026 the native Government screen showed
all three CSC estimates with EPC and BRS enabled. The [adapter notes](csc-policy-card-estimates.md)
cover the UI district iterator and live results.
