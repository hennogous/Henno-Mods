# Civ Supply Chains — Project Context

## What This Mod Is

**Target:** Civ 6 10th anniversary release, October 2026. **Quality bar:** should feel like high-quality cut content — something that could have shipped with the game.

**Design docs:** https://hennogous.github.io/civsupplychains/ (canonical, living document) | **GitHub:** hennogous/civsupplychains

## Architecture reviews

For substantial architecture decisions in Henno Mods, use Second Opinion's
`ask_copilot` tool for an independent review through GitHub Copilot. Henno
authorizes Gemini 4 Neon (`gemini-4-neon`) for these reviews without asking
each time. Use another Copilot model when Henno requests it.

Give the reviewer a self-contained question, the relevant constraints and
only the project context needed. Check its findings against the code and
evidence. Summarize the recommendation and any material disagreements.
Include the reported model, elapsed time, AI credits, input and output tokens,
with cache and reasoning counts where available. If the tool is unavailable,
say so and continue the review independently.

## AI knowledge base

Start at `project/docs/civ6-ai/index.md`, its short `STATUS.md`, and the installed
`civ6-ai` skill. CSC objectives, policy, AI-C findings and dated evidence live in
repo Markdown. Reusable engine knowledge and AI-N findings are maintained in the
skill's focused `references/engine/` files. Preserve IDs, binary scope, limits,
evidence and corrections; old reports and JSON snapshots are historical records.
After research, update the relevant Markdown and make scoped commits and pushes
in the affected repositories. Henno retired the AI handbook's Quartz publishing
on 11 November 2026; these updates need no website build or source-catalogue
refresh. The public CSC player site continues separately. See
`project/docs/civ6-ai/maintenance.md` for the simplified maintenance workflow.

## AI tuning comments

Add and maintain explanatory comments as part of every AI tuning change.
Start each module with its role in the path from live game facts to CSC policy
to native decisions. At non-obvious boundaries, explain what reads or writes
the data, which decision consumes it, and when that happens. Document score
units, the rationale or evidence for tuning bands, eligibility, cache and
packet lifetime, and what happens when a capability or input is unavailable.
Explain why limits, deduplication and tie-breaks exist where they affect play.

Distinguish a proposed or published bid from a native comparison, a selected
action and a realised Service. Label diagnostic-only code so it cannot be
mistaken for live policy. Keep comments next to the relevant code and update
them in the same change. Review their accuracy and usefulness before committing.

For AI changes, review multiplayer determinism alongside performance. CSC's
Lua/CE publisher currently runs only in confirmed single-player sessions.
Keep gameplay choices independent of local UI timing, wall clocks and
unsynchronised random draws. Resolve competing plans and limited bid slots
by stable gameplay identities. Check save/reload and callback order whenever
a new cache, tie-break or writer can affect a decision. The roadmap records
the separate two-client checks needed before enabling native guidance online.

## Native code and Community Extension contributions

Use [cru121/civ6-dev-ce `dev`](https://github.com/cru121/civ6-dev-ce/tree/dev)
for CSC development. Its working checkout on Shadow is `Desktop/Codex/civ6-dev-ce`.
Start each change on a feature branch based on the latest `origin/dev` in that
repository. The former `hennogous` `csc-dev` branch is historical.
Use the [Dev CE setup](project/docs/civ6-ai/topics/native/workshop-delivery.md)
to build and verify the development package.

Treat maintainability as a high-priority review requirement from the first
implementation. Start with the nearest feature on Dev CE `dev` and follow its
C++ style, module structure, hook and runtime APIs, and lifecycle. Keep raw
MinHook calls inside CE's shared hook layer. If it lacks a required behavior,
document the gap and keep any shared change small and reviewable.
Use idiomatic C++ for ownership, locking, types and cleanup. Keep a thin C or
assembly boundary only where the native ABI requires it.

Give every new native address and layout offset a descriptive name. Record
its role, binary identity and evidence, and explain the ABI and failure behavior
beside code that relies on them. Check these requirements separately from
functional tests. Review the contribution with Henno before any upstream PR.
See the [CE contribution handoff](project/docs/research/mods/csc-ce-develop-port-20261105.md#maintainability-is-a-contribution-requirement).

**Civ Supply Chains** is a Civ VI mod by Henno that adds 8 industry-based "Quarters" (custom districts) with a 5-stage economic model:

> materials extraction → intermediate goods → consumer goods → specialty goods → goods sales

Quarters: Bakers, Tailors, Apothecaries, Stonemasons, Carpenters, Blacksmiths, Goldsmiths, Brewers.

- Requires: Rise and Fall (XP1) + Gathering Storm (XP2)
- Bundled adjacency engine: first implementation in `Lua_UI/Adjacencies/`; MAB is no longer a declared dependency. See [implementation and test status](project/docs/integrations/csc-adjacencies.md). Ruivo's fork remains a read-only behavioral reference; its older changes are in `project/docs/integrations/MAB_CHANGES.md`.
- Optional integrations: Sukritact's Resources, Resourceful 2, Cannabis & Hemp, Latin American Resources
- Mod ID: `c5e66bd1-d804-443b-ac3d-1917a20dba3c`

## Directory Structure

The local ModBuddy solution workspace is `C:\Users\Shadow\Documents\Firaxis ModBuddy\Civilization VI\Henno Mods`.

Taxes & Politics has its own private repository, `hennogous/taxespolitics`, checked out beside this workspace at `..\Taxes And Politics`. Its solution is `TaxesPolitics.civ6sln` and the project folder is `TaxesPolitics`. Keep the companion design and prototype there.

CSC mod content lives under `Civ Supply Chains/`:

| Folder | Contents |
|---|---|
| `Data/` | Core SQL — one `CSC_Q_*.sql` per Quarter, plus resources and M&C mode support |
| `Text/` | Localization SQL/XML — names, descriptions, Pedia entries |
| `Lua_UI/` | UI/gameplay scripts: notifications (Suk MCUIS), bundled CSC adjacencies, lenses |
| `ModSupport/` | Compatibility patches for ~6 other mods (R2, LAR, SR, 6T, CL, LGD) |
| `ArtDefs/` | Art definition files linking geometry/textures to game entries |
| `Geometries/` | 3D models in FGX + GEO format (Firaxis export format) |
| `Textures/` | DDS/TEX textures and atlases |
| `Icons/` | Icon SQL definitions |
| `Settings/` | Player-facing game options (XML) |
| `XLPs/` | Xlayer project files for clutter, icons, tilebases |
| `Archive/` | Superseded earlier implementations (do not use) |

Documentation outside the mod content tree is split by audience:

| Folder | Purpose |
|---|---|
| `design/` | Authoritative player and gameplay design Markdown. Changes flow downstream into reviewed contracts, implementation, localization and the website. |
| `docs/site/` | Astro player site and GitHub Pages build. |
| `project/docs/` | Internal/project docs: durable, human-readable reference for collaborators and future maintainers — implementation notes, MAB change logs, branch/PR notes, build/playtest procedures, art-pipeline notes, asset inventories, and non-public decisions. If a CSC collaborator should be able to use it without Hermes, it belongs here. |
| `memory/` | Versioned agent/project memory: session carryover, working notes, feedback, local lessons, and historical context. Treat it as agent-facing scratch/reference; promote durable human-facing truth to `project/docs/` or public `design/` when it matters. |

## Naming Conventions

| Pattern | Used for |
|---|---|
| `CSC_*` | All core mod identifiers |
| `MOD_CSC_*` | Game modifiers |
| `MODIFIER_CSC_*` | Modifier type registrations in `Types` table |
| `RESOURCE_CSC_*` | Custom resources |
| `CLASS_CSC_*` | Resource class tags (TypeTags vocabulary) |
| `CLASS_CSC_[Q]_BASE` | Base material resource class for a Quarter (e.g. `CLASS_CSC_BAKERS_BASE`) |
| `CLASS_CSC_[Q]_SPEC` | Specialty material resource class for a Quarter |
| `DISTRICT_CSC_[Q]_QUARTER` | Quarter district type (e.g. `DISTRICT_CSC_BAKERS_QUARTER`) |
| `BUILDING_CSC_[Q]_*` | Buildings within a Quarter |
| `MOD_CSC_[Q]_*` | Modifiers scoped to a Quarter |
| `CSC_[Q]_*` | Adjacency yield change IDs (in `Adjacency_YieldChanges`) |
| `LOC_DISTRICT_CSC_[Q]_*` | Localization keys for Quarter districts |
| `LOC_BUILDING_CSC_[Q]_*` | Localization keys for Quarter buildings |
| `LOC_CSC_[Q]_*` | Other Quarter localization keys |
| `CSC_Q_*` | Quarter-specific SQL files |
| `ModSupport_XX_*` | Compatibility patches (XX = mod abbreviation) |

`[Q]` = Quarter abbreviation in all caps, e.g. `BAKERS`, `TAILORS`, `GOLDSMITHS`.

## SDK & Asset Locations

| Label | Path |
|---|---|
| **Pantry** (SDK source assets) | `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization VI SDK Assets\Civ6\` |
| SDK Assets root | `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization VI SDK Assets\` |
| Game root | `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization VI\` |
| ModBuddy solution workspace | `C:\Users\Shadow\Documents\Firaxis ModBuddy\Civilization VI\Henno Mods` |
| ModBuddy projects parent | `C:\Users\Shadow\Documents\Firaxis ModBuddy\Civilization VI\` |

## Desktop Working Locations

Henno's workspace convention (30 December 2026) follows the life of a change.

1. **Develop and test in `Desktop\Codex`.** This is temporary space for active work. Put trials, previews, staged exports, builds, logs and short-lived rollback copies here. Pass explicit output paths. Retire superseded runs and old builds when the work is finished. Record the Git revision and any necessary build instructions so we can rebuild from source.
2. **Promote accepted editable sources to `Desktop\Working Files`.** This is Henno's long-term authoring workspace. Use the existing `3D Art` and `2D Art` folders for masters, paintings, external textures, rigs and the inputs needed to edit them again. Preserve Henno's edits. Verify the promoted files and their links before removing the trial. A master must remain usable after the Codex copy disappears.
3. **Integrate what ships in the Henno Mods repository.** Put the mod's authored gameplay, registrations and build inputs in `Civ Supply Chains/`. Preserve the existing rules for tracked cooked assets. Keep reusable project tools and durable documentation in `project/`. Git holds the history. Avoid retaining old build directories as an archive.

Before cleaning up, check for active experiments, current replay inputs, user saves, unpromoted work and tool dependencies. Existing exceptions under `Desktop\Codex` include Git checkouts and worktrees, Dev CE, the reference browser and configured development tools. Protect those in place until deliberately migrated. See [workspace handoff and cleanup](memory/feedback_workspace_lifecycle.md).

- **Modding Resources** = `C:\Users\Shadow\Desktop\Modding Resources\` — reference PDFs, tech/civic tree PNGs, ERD, MC_MasterTemplate, tutorial docs
- **Ruivo's Mod / MAB** = `C:\Users\Shadow\Documents\My Games\Sid Meier's Civilization VI\Mods\NEW_ADJACENCY_BONUS_BY_RUIVO` — read-only reference for CSC's bundled replacement, local git repo. Ruivo's tutorial: `!参考性文件(reference_folder)\Modular_Adjacency_Bonus_Tutorial-by_Ruivo.md` in that folder. Historical schema reference: `project/docs/integrations/MAB_MANUAL.md`
- **CivAssetForge** = `C:\Users\Shadow\Desktop\Working Files\Tools\CivAssetForge` — purpose-built replacement for the Civ6 Asset Editor, built for CSC. Local git repo, also at `https://github.com/hennogous/CivAssetForge`. Prototype viewer (FGX → Three.js) is working; Electron app to follow. Plan: `PLAN.md` in the repo root.

## Key Architecture Points

- **Each Quarter is self-contained**: follows the same SQL structure. `CSC_Q__TEMPLATE.sql` exists but is outdated — a new template will be created once the Bakers' Quarter is complete (~April 2026). Until then, use `CSC_Q_BAKERS.sql` as the reference implementation.
- **Load order matters**: files use `LoadOrder` values (50–99999); dependencies must load before dependents.
- **ActionCriteria system**: files load conditionally based on active game modes, other mods present, or Settings values. Check existing criteria before adding new conditional content.
- **ModSupport is additive**: compatibility patches are separate SQL files loaded only when the target mod is active — never embed cross-mod logic in core Quarter files.
- **Art pipeline**: geometry goes through Blender → `.cn6` export → CivNexus6 (→ `.fgx`/`.geo`) → Asset Editor (`.ast`/`.mat`/`.tex`) → ArtDefs → cook. See the `civ6-art` skill (`art-pipeline.md` and `art-export-pipeline.md`) for the full workflow.
- **Expanded building art**: CSC owns normal and alternate models, source-property rows in its Quarter SQL, the shared `Lua_UI/ArtProperties/CSC_ArtProperties.lua` mirror, `CSC_GamePropertyRanges.artdef`, and variants in `CSC_Landmarks.artdef`. Source modifiers reuse the complete Service requirement sets; Lua only mirrors their values. The separate Art Pack trial is retired. Build CSC normally in ModBuddy; see `project/docs/art/expanded-building-art.md`.
- **Quarter architecture** follows the [building art plan](project/docs/art/quarter-building-art-plan.md#architectural-progression-for-new-quarter-buildings). Within historically plausible choices, prioritise recognition of function by shape at game zoom. Show refinement through the work, clientele and construction. Keep default buildings culturally ambiguous. Preserve approved models and placements.
- **M&C integration file**: `Data/CSC_Q_BAKERS_MC_MODE.sql` — separate file, loaded only when M&C mode is active.
- **Specialty Products boundary**: Product substrate/shims, Aristocrat hidden building/slots/grant scripts, Product GreatWorks UI handlers, Product icons/text, Specialty Product project rows, and the option that removes vanilla M&C Product projects are parked in the separate Taxes & Politics repository. CSC keeps only Industry/Corporation improvement interactions plus the M&C remove-city-bonuses option.
- **Art collaboration**: Henno directs the base kit and reviews concepts; the assistant is authorised to develop contextual concept images and build the agreed 3D prop scenes in Blender. Recolouring may be done by the assistant or Henno using the existing GIMP path templates. In-game review remains a shared checkpoint; follow the current task's scope.
- **AE placement authority (13 October 2026)**. AE owns final assembly, placements and duplicates. Preserve AE edits on export. Alternates retain standard props and add Service props. Preserve existing kit debris placements. For custom heroes the agent fits and verifies debris against the actual damage. Final 2D inputs reconstruct the saved AST through `project/tools/blender/render_ae_asset.py`. See `project/docs/art/ae-owned-assembly-workflow.md` and the overriding CSC skill reference.

## 3D art direction and review

For **every custom Quarter hero**, including partial fixes, start with the
[hero checklist](project/tools/art/heroes/workflow.md) and run
`python project/tools/art/hero_progress.py <standard-AST-stem> --details`.
The agent maintains the building's record across sessions, captures approvals,
reopens affected checks and records the next action before switching tasks.
Respect holds and partial scope. Require current evidence and `--ready`
before declaring the whole asset complete.

For substantive CSC 3D work, load `visual-development` by default alongside
`civ6-art` and `civ-supply-chains`. This includes new props, buildings and scenes,
and substantial changes to composition, modelling or materials. Define what the
player should recognise at gameplay zoom. Check it with neighbours at that scale
before inspecting detail. Preserve approved concepts, Henno's edits and AE placements.

- For new building scenes, develop one composition with matched standard and
  expanded concept images. Explore competing designs only on request or when
  review shows the composition needs rethinking. The pair does not require two models.
- For each custom hero, agree the architectural brief, maintain its
  [review profile](project/tools/art/heroes/README.md) and run both the
  Quarter and native hero audits. Compare Worked, Construction and Pillaged
  from the same camera. Preserve doors, windows, storeys, supports and roof
  lines wherever structure survives. Leave open frames at broken windows.
  Check raised props against the actual platform and verify in game.
- Whenever a building interior is visible, model inward-facing surfaces.
  Inspect exported meshes with backface culling on through open doors, arches,
  exposed bays and roof breaks. Check all visible states and moving poses.
- Plan ground wear with every occupational scene. Trace the walk from the
  district road to the door and the movement of tools, goods and workers.
  Inspect existing baked and attached decals first. Reuse the shared organic
  patches or curved path where they clarify that activity. Compare the same
  view with and without wear at play scale and overhead. Keep deliberate
  grass and clear roads. Check the cooked result at vanilla maximum zoom.
  See [ground wear in the modelling toolkit](project/tools/blender/csc_model/README.md#ground-wear).
- For every Quarter base use the Pantry Hex as a review-only guide. Keep it
  out of exports. Reuse shared roads, preserve the well through road 03, and
  switch to the fountain with Stage 4. Check all six river clearances, normal
  prop culling and [matched density controls](project/docs/art/apothecaries-quarter-art.md#base-review).
- Reserve independent visual and technical reviews for consequential decisions.
  For small fixes, compare matched before/after views and run the affected checks.
  Clearly label self-checks when independent review is unavailable.
- The skill's A/B sheet tool is optional. If the sandbox blocks hard links,
  compare the original renders side by side. See the CSC skill's
  `references/art-production-conventions.md` for the review workflow.

## Quarters Status

| Quarter | Gameplay SQL | Art | Status |
|---|---|---|---|
| Bakers' | Complete (5 iterations) | Kit in progress | Reference implementation |
| Tailors' | Stub | Not started | Next up |
| Apothecaries' | Stub | Not started | |
| Stonemasons' | Stub | Not started | |
| Carpenters' | Stub | Not started | |
| Blacksmiths' | Stub | Not started | |
| Goldsmiths' | Stub | Not started | |
| Brewers' | Stub | Not started | |

Current task list is here: `project\TODO.md`

## SQL Structure Per Quarter

Each main Quarter SQL follows this seven-section reading order (reference: `CSC_Q_BAKERS.sql` and `CSC_Q_TAILORS.sql`):
1. Type definitions, including notification identifiers.
2. Resources: material/district classes and their core mappings.
3. Stage 1 material-improvement host registrations.
4. Quarter definition, adjacency configuration and Quarter-owned attachments.
5. Stage 2–4 buildings and Services: definitions, prerequisites, specialists,
   active Service attachments, and ordinary material/building/route declarations.
6. Plumbing: stable native bindings, amount consumers, modifier details,
   requirements and bounded temporary-table generators.
7. UI and art: descriptions, notifications, previews and Service-gated art properties.

Keep authored economic terms with the buildings in section 5. Batch compatible
literal INSERTs while preserving conflict policies, column layouts and dependency
order. Put detailed requirement wiring in section 6, and keep every dependent
temporary-table generator with its setup and teardown. Preserve the CSC SQL
formatting rules and per-value column labels in Districts/Buildings. Remove or
rewrite comments when their code moves; do not retain empty migration headings.

~65–70% is directly templatable by substituting names/yields/resources/customer districts. The ~30% variance is thematic: stage 2 mechanic variant, customer districts, stage effects.

## Asset Editor Notes

- **Dependency cache**: `%APPDATA%\AssetCloud\mod-Civ Supply Chains-asset-deps.json` — maps every asset to its dependencies; what AE uses to populate the asset browser. Assets created outside AE need to be added here to appear in the browser.
- **Browser UI state**: `%APPDATA%\AssetEditor\1.1\BrowserData\browser_data.dat` (.NET binary, UI layout only)
- Setting "Add New Assets to XLP" is enabled — auto-registers assets when creating via the tool.

## Lua UI Subsystems

- **Notifications** (`Lua_UI/Notifications_Suk_MCUIS/`): Uses Sukritact's MCUIS framework. `CSC_UI_Notifications.lua` is the main entry; `CSC_UI_NotificationPanel.lua` handles panel rendering.
- **Adjacency** (`Lua_UI/Adjacencies/`): CSC's bundled replacement, credited to Ruivo's architecture. `CSC_AdjacencyCore.lua` shares matching between gameplay/UI; `CSC_AdjacencyGameplay.lua` writes properties. The old Ruivo folder is unregistered historical reference. See `project/docs/integrations/csc-adjacencies.md` before changing rule generation or test fixtures.
- **Lenses** (`Lua_UI/Lenses/`): Custom map lens overlaying Quarter placement. `ModLens_CSC_Quarters.lua`.

## Settings / Game Options

Defined in `Settings/Settings.xml`. Current toggles:
- `CSC_MC_REMOVE_BONUSES` — strip M&C resource bonuses (default: On)
- `CSC_INCLUDE_ANIMAL_RESOURCES` — animal resource support (default: Off)
- `CSC_REMOVE_UNUSED_MODDED_RESOURCES` — clean unused modded resources (default: On)

## Codex Memory

Session memory for this project lives in `memory/` at the repo root — versioned with the code, not in Codex's default projects folder. Read `memory/MEMORY.md` at session start. Write to the typed files there (`project_*.md`, `feedback_*.md`, etc.) as things happen during a session.

## Project Notes

Working docs, tools, and reference material live in `project/` at the repo root. See `project/README.md` for the full index. Key subdirs:

| Path | Contents |
|---|---|
| `project/TODO.md` | Active task list |
| `project/docs/` | Current Quarter, art, adjacency and build workflows; historical research stays separate. |
| `project/firetuner/` | FireTuner protocol docs + CE API findings |
| `project/community-extension/wiki/` | Offline CE wiki — memory manipulation, objects, events |
| `project/tools/` | Blender/AE rendering and export, deterministic XCF/atlas/postprocessing, CN6 I/O and FireTuner automation. |

## Testing via FireTuner

**Shadow host restriction:** Henno reaffirmed on 9 November 2026 that agents
must not use Computer Use or desktop automation on Shadow. Use command-line
tools and documented app APIs such as FireTuner for Civ VI testing. Leave any
required desktop interaction to Henno.

The game exposes a TCP debug console on `127.0.0.1:4318`. A working Python client and test harness live in `project/tools/firetuner/`.

- `run_csc_demo.py` — kill → Steam launch → new game → 50-turn autoplay → snapshot (~90s end-to-end, confirmed working). Requires one human click on "Begin Game".
- `firetuner_csc_test.py` — place districts/buildings, inspect modifier chains, verify adjacency bonuses in a live game
- FireTuner protocol fully documented in `project/firetuner/FIRETUNER-PROTOCOL.md`
- Enable with `EnableTuner 1` in `%LOCALAPPDATA%\Firaxis Games\Sid Meier's Civilization VI\AppOptions.txt` (already enabled on Shadow)

## AI Art Tools

ComfyUI is at `C:\Users\Shadow\ComfyUI`, API on `http://127.0.0.1:8188`.

- **SV LoRA**: trained and ready — 457 sprites, 1,500 steps, loss 0.0443. Trigger: `civ 6 strategic view sprite`. Full pipeline in `project/docs/art/2d/strategic-view-sprites.md`
- **Icon LoRA** (`game_icon_v1`): trigger `2d icon. [description]`
- **Isometric LoRA** (`cartoon_3d_isometric`): trigger `j_game_background`
- Full setup + prompt templates in `project/docs/archive/tooling/COMFYUI-SETUP.md`

## Skill / Documentation Boundaries

Use the skills and docs according to audience:

| Location | Belongs there |
|---|---|
| `civ6-gameplay` skill | Generic, reusable Civ VI gameplay knowledge: SQL schema, modifiers, Lua/UI logic, general `.modinfo` / `.civ6proj` structure, compatibility and engine gotchas. Keep this shareable; do not add CSC-specific notes. |
| `visual-development` skill | 3D art direction, comparisons at gameplay scale, independent critique and visual checkpoints. |
| `civ6-art` skill | Civ VI concepts, models, materials, icons, strategic view, overlays, export, Asset Editor, ArtDefs, XLP/BLP and cooking. |
| `civ6-ai` skill | Reusable Civ VI AI engine knowledge, native decision traces, modding controls and the AI-N finding register. |
| `civ-supply-chains` skill | Bill/Hermes operational context for CSC: local paths, workspace rules, what to read first, stable CSC gotchas, and pointers to canonical repo docs. |
| `docs/` | Astro player site. Author public text in the root design/ folder. |
| `project/docs/` | Internal human-readable project documentation for collaborators and future maintainers; if it should survive beyond agent session context, put/promote it here. |
| `memory/` | Agent-facing session carryover, working notes, feedback, local lessons, and historical context; not the final home for durable collaborator-facing truth. |

Put reusable rules and Lua guidance in `civ6-gameplay`, Civ VI art workflows in `civ6-art`, and verified AI engine findings in `civ6-ai`. Put durable CSC decisions and evidence in the repo docs. Keep local operating guidance in `civ-supply-chains`.

## Shared skill ownership

On Shadow, the canonical Git checkouts for `visual-development`, `civ6-art`, `civ6-gameplay`, `civ6-ai` and `civ-supply-chains` are siblings under `C:\Users\Shadow\.agents\skills`. Codex loads them through junctions under `C:\Users\Shadow\.codex\skills`.

`civ-supply-chains` owns CSC-specific operating guidance, including art budgets, kit scale, palettes, tool recipes and host observations. Load its `references/art-production-conventions.md` for CSC art work. Project design decisions remain in the art plan.

The generic skills refer to the modder’s projects without depending on CSC. For this project, `civ-supply-chains` supplies that context. ImageGen and deterministic building-icon/SV production remain project-specific; their publication has not been decided.
