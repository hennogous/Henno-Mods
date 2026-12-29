# CSC Project Resources

**AI research:** [Start here](docs/civ6-ai/index.md) · [Current status](docs/civ6-ai/STATUS.md) · [Numbered roadmap](docs/civ6-ai/roadmap.md). Reusable engine knowledge lives in the [civ6-ai skill](https://github.com/hennogous/civ6-ai).

**CSC AI direction:** [Durable objective and decision principles](docs/integrations/csc-ai-objectives.md) — competent, worthwhile supply chains supporting empire priorities; confirmed 28 October 2026.


Working docs, reference material, and tools that don't belong in the mod source tree.

## Documentation split

| Location | Audience / purpose |
|---|---|
| `../design/` | Authoritative player and gameplay design Markdown. Changes flow downstream into reviewed contracts, implementation, localization and the website. |
| `../docs/site/` | Astro player site and GitHub Pages build. |
| `docs/` | Internal/project documentation: durable, human-readable reference for collaborators and future maintainers: implementation notes, MAB change logs, branch/PR notes, build/playtest procedures, art-pipeline notes, asset inventories, and non-public decisions. If a CSC collaborator should be able to use it without Hermes, it belongs here. |
| `../memory/` | Versioned agent/project memory: session carryover, working notes, feedback, local lessons, and historical context. Treat it as agent-facing scratch/reference; promote durable human-facing truth to `docs/` or public `../design/` when it matters. |
| Hermes `civ-supply-chains` skill | Agent operational context only: local paths, workspace rules, what Bill/Garfield should read first, and stable CSC gotchas. Do not use it as the only home for collaborator-facing project truth. |
| `civ6-gameplay` skill | Reusable gameplay implementation, SQL, Lua, and mod structure. |
| `civ6-art` skill | Reusable visual asset creation and integration. |
| `civ6-ai` skill | Verified AI engine behavior, native decision traces, and reusable AI-N findings. |

## docs/

Start at the [internal documentation index](docs/README.md). The [full documentation audit](docs/DOCUMENT-AUDIT.md) classifies every document and records known stale guidance.

| Area | Entry point |
|---|---|
| Current Quarter building art direction | [Building art plan](docs/art/quarter-building-art-plan.md) |
| AE placement authority and saved-asset renders | [AE-owned assembly](docs/art/ae-owned-assembly-workflow.md), [render runner](docs/art/2d/ae-asset-renderer.md) |
| Current L2 position, paving and fixed building props | [25 October source and AE migration](docs/art/l2-placement-and-fixed-props.md) |
| Art production, icons and strategic view | [Art plans and production](docs/art/README.md) |
| Storage crane animation investigation | [Native animation and Blender conversion](docs/art/storage-crane-animation.md) |
| Quarter implementation and validation | [Workflow references](docs/quarters/README.md) |
| Native engine symbol reference | [GameCore map and Ghidra resource](docs/research/mods/csc-ai-gamecore-symbol-resource-20261029.md) |
| Native AI prerequisite planning: Industrial Zone case | [Forecasts, requests and commitment](docs/research/mods/civ6-industrial-zone-planning-architecture-20261101.md) |
| Industrial Zone runtime check | [Observed Factory-to-Workshop value and production boundary](docs/research/mods/civ6-industrial-zone-decision-boundary-20261101.md) |
| CSC future materials and customers | [Forecast channels, interpreter limits and current Lua returns](docs/research/mods/csc-future-economy-forecast-20261103.md) |
| District type, site choice and custom incentives | [Native selection, empire needs and available controls](docs/research/mods/civ6-district-choice-placement-and-incentives-20261103.md) |
| AI carrier: CE fork parity and upstream release | [Workshop packages and preferred CE dependency](docs/civ6-ai/topics/native/workshop-delivery.md) |
| Packaged AI policy and native traces | [Completed CE/Lua Online100 parity test](docs/research/mods/csc-ce-policy-parity-20261104.md) |
| Gameplay systems and related projects | [System references](docs/integrations/README.md) |
| Automatic industry-material map assistance | [Runtime and build](docs/integrations/csc-material-map-assistance.md), [five-seed results](docs/research/mods/csc-continental-helper-lua-20261016.md) |
| Art studies, trials and reference-mod research | [Research index](docs/research/README.md) |
| Superseded Quarter checklist | [Archived playbook](docs/archive/QUARTER-PLAYBOOK-2026-06-26-outdated.md) |

Current pipeline and workflow documents retain their established paths. Art research
and reference-mod studies are grouped under `docs/research/`.

## firetuner/

FireTuner is Firaxis's in-game debug console. CE = Community Extension (the Lua API it exposes).

| File | What it is |
|------|-----------|
| `FIRETUNER-PROTOCOL.md` | Reverse-engineered TCP protocol for FireTuner ↔ game communication |
| `CE-API-REPORT.md` | Findings from CE API probing — what's accessible, what's not |
| `firetuner-research.md` | Research notes from FireTuner/CE investigation sessions |
| `AUTONOMOUS-LAUNCH-NOTES.md` | Notes on launching Civ 6 and loading mods autonomously via FireTuner |

## community-extension/

Community Extension (CE) is a Civ 6 modding framework that exposes game internals via Lua.

- `README.md` — CE overview and setup
- `wiki/` — Full CE wiki (offline copy):
  - `Home.md` — Getting started
  - `Objects.md` — Game object API
  - `Memory-Manipulation.md` — Direct memory access
  - `Singletons-&-Namespaces.md` — Global access points
  - `Events-&-Processors.md` — Event hooks
  - `Configurations.md` — Config options
  - `Contributor's-Guide.md` — Contributing to CE

## tools/

Scripts accumulated during development. Paths may need updating if the source data has moved.

| Folder | Contents |
|--------|---------|
| `asset_editor/` | Asset Editor IronPython helpers and [reusable crash capture](docs/art/asset-editor-crash-diagnostics.md) |
| `blender/` | Blender/art scripts — SV sprite rendering pipeline, mesh inspection, and PBR companion-map generation |
| `comfyui/` | ComfyUI scripts — icon post-processing, img2img, bakery/SV generation |
| `modbuddy/` | ModBuddy project helpers, including `.civ6proj` action CDATA export/check/patch |
| `scripts/` | Pipeline scripts — CN6 I/O, bone fixing, export pipeline, geo parsing |
| `training/` | LoRA training — data extraction, kohya-ss training launchers |
| `firetuner/` | FireTuner/CE automation — proxy sniffer, game control, CE probing |
| `qa/` | Native gameplay regression runner; [workflow and coverage](docs/workflows/gameplay-qa.md). |
| `quarter_contracts/` | Quarter contract validator for schemas, locked sources, traceability, approvals, and preserved inputs. |

### Key scripts

- `blender/render_to_sv_sprite.py` — Full Blender → ControlNet → SV sprite pipeline
- `comfyui/icon_pipeline/icon_postprocess.py` — rembg + canny + outline post-processing for icons
- `scripts/csc_export_pipeline.ps1` — Main asset export: Blender → FGX/GEO
- `scripts/io_import_cn6_b4.py` / `io_export_cn6_b4.py` — CN6 binary format I/O
- `training/prepare_sv_training.py` — Extract SV sprites from SDK pantry for LoRA training
- `firetuner/firetuner_proxy.py` — TCP sniffer for FireTuner protocol analysis
- `firetuner/firetuner_csc_test.py` — CSC mod test harness via FireTuner
- `firetuner/run_csc_demo.py` — **Full end-to-end script**: kill → Steam launch → new game → 50-turn autoplay → snapshot (~90s, confirmed working)
- `cn6libs/` — CN6 tool binaries: `CivNexus6.exe`, `CN6ToFGX.exe`, `FGXToCN6.exe` (pipeline dependencies)

## Shared Civ VI skills

- Use `civ6-gameplay` for gameplay implementation, SQL, Lua, and mod structure. [Repository](https://github.com/hennogous/civ6-gameplay)
- Use `civ6-art` for visual assets from creation through export, registration, and cooking. [Repository](https://github.com/hennogous/civ6-art)
- Use `civ6-ai` for AI behavior, native decision traces, and interpretation of tuning results. [Repository](https://github.com/hennogous/civ6-ai)

On Shadow the Git checkouts live together under `C:\Users\Shadow\.agents\skills`. Codex uses the corresponding junctions under `C:\Users\Shadow\.codex\skills`. CSC-specific plans and contracts stay in this repository.

CSC-specific art budgets, scale baselines, palettes and tool observations live in the [CSC skill](https://github.com/hennogous/civ-supply-chains), starting with its [production conventions](https://github.com/hennogous/civ-supply-chains/blob/main/references/art-production-conventions.md). Shared Civ VI guidance remains in `civ6-art`; the project art plan remains the source for asset decisions.

The generic skills refer to the modder’s projects without depending on CSC. For this project, `civ-supply-chains` supplies that context. ImageGen and deterministic building-icon/SV production remain project-specific; their publication has not been decided.

Shared gameplay SQL and load phases: [CSC shared SQL structure](docs/integrations/csc-shared-sql.md).
