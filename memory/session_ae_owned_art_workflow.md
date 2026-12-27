# AE-owned 3D assembly workflow — 12 October 2026

## 22 December 2026 · Herbalist state AO

Henno wants the new AO atlas to follow Quarter allocations. The Herbalist
uses only the upper-left cell of CSC_Atlas_AO2_APOTHECARIES for both states
and foundations. Props stay on the original sheet. Rebuild with the
[state bake tools](../project/tools/blender/csc_model/README.md#herbalist-state-ao).
Review/AO-20261222 under the Herbalist masters has the matched comparison.
Source cook and native checks passed. The installed preview is unchanged.

## 22 December 2026 · Herbalist foundations

The Herbalist and shared shell now extend to −30 under all eight plinth
faces, −16 under the step and −18 under five yard supports. See the
[measurements](../project/docs/art/apothecaries-quarter-art.md#herbalist-architecture-and-state-review)
and Working Files Herbalist/Review/Foundation-20261222. Blender studies,
production masters, CN6 and mod geometry match. The source cook, hero audit
and strict Ancient checks passed. The installed preview is unchanged.
Check slope and river contact when next reviewing the hero in game.

## 21 December 2026 · Non-modern Bakery oven smoke

Both Bakery ASTs now follow the Firaxis `DIS_CTY_AB_Bld_05` Worked trigger.
`VFX_FireFX.xlp` registers `FireFX_Chimney_Smoke` as `FXm_Chimney_Smoke_Sml_01`.
Use that entry ID and trigger duration −1. Point 16 keeps its XY and now sits
at Z 4.29 on the oven rim (42.9 FGX units). Modern and pillage states unchanged.
Windows cooks passed for source and the installed Apothecaries preview layout.
The installed Tilebases package changed from 504bf6df to ccb26deb. The original
is in `Desktop/Codex/bakery-smoke/CSC_Tilebases.original.blp`. Visual confirmation
of continuous smoke on the normal and bread-cart variants remains open.

## Finished masters on Shadow

Desktop/Codex is disposable. Finish each 3D asset with the
[Working Files and atlas checklist](../project/tools/blender/csc_model/README.md#finish-a-3d-asset-on-shadow).
Earlier Codex paths below are historical. The approved plaster Herbalist,
expanded study and repaired shell now live in
`Desktop/Working Files/3D Art/APOTHECARIES/Herbalist`. Start at HANDOFF.md.
Edit the two high-resolution B PNGs there for tint changes. The sibling Atlas
folder holds the joint AO and production sheets. The top-left cell is in use
by the Herbalist and garden, with storage at bottom right. The installed
Classical 03 delivery preview remains separate from the source selector.

## Quarter architecture and the approved Herbalist

Use the [architectural progression](../project/docs/art/quarter-building-art-plan.md#architectural-progression-for-new-quarter-buildings)
in every hero brief. Within historically plausible choices, prioritise recognition
of the function by shape at game zoom. Show how the craft, customer and construction change across
the three stages. Keep the shared designs culturally ambiguous. The plaster
Herbalist stands. The stone and timber comparison lives under
`Desktop/Codex/CSC-Apothecaries-03/Herbalist-materials/` and is a study only.
Bakers likely retains Henno's kit. Revisit bespoke Tailors later if requested.

## Apothecaries · Classical stores and Herbalist review

The current shared Herbalist Construction and Pillaged shell is
`Desktop/Working Files/3D Art/APOTHECARIES/Herbalist/Herbalist-Shell.blend`.
Use the tracked `herbalist_shell.py` recipe and the saved CON+PIL FGX as
the production reference. The earlier relief shell has a short hip rafter
and unsupported roof tiles. Keep the rafter seated on the corner post,
the surviving roof supported and the unfinished window frames open.
See `joints/compare.png` and the native renders in `joints/seated/`.

Both Classical layouts use the [medium store](../project/docs/art/apothecaries-quarter-art.md) with a fuller deck. Include the default rows in the base audit when moving between eras. The Ancient-only check cannot catch a carried-over S store.

Discuss the architecture with Henno at concept stage. The six-part brief now lives in the skills. Show a corner view alongside the standard game angle before painting. Henno chose the wider ground floor with an inward taper on both Herbalist models. Check all wood grain along the timber, especially the upright corner posts.

See [Herbalist architecture and state review](../project/docs/art/apothecaries-quarter-art.md#herbalist-architecture-and-state-review) for the shared window atlas, loft as living space and shell with separately scaled debris. The workbench carries its own debris. On Shadow, `Desktop/Codex/CSC-Herbalist-States/review.html` compares the Classical 02 game frames. The editable blends are in `final/` and the saved AE placements remain authoritative. Tests used a temporary package, leaving the installed CSC mod untouched.

Henno wants the [custom hero checks](../project/tools/art/heroes/README.md) every time. Match Worked openings on the CON+PIL shell. Broken windows retain timber frames with real openings. Never leave part of a painted dark window behind. Verify the emitter stays hidden as the plume moves, and measure debris planes and raised prop supports from actual geometry.

Run the [texture checks](../project/tools/blender/csc_model/README.md#generated-texture-checks) on all future generated B and N maps. Inspect each material separately. Match painted shadows and edges in Firaxis B as well as the N relief. Storage M sets the local roof scale. The Herbalist uses constant density along the actual slope on both meshes. Its 13 × 10 tile field spans 60 × 60 model units before cropping. Keep glaze and plaster quieter than overlapping tile, wood and stone.

## 20 December 2026 · Herbalist opening rebuilt from Henno’s save

The new Ancient 02 removes district construction attachments, their anchors
and decals, opens the foreground and keeps the fire beside the garden wall.
See the [opening checklist](../project/docs/art/apothecaries-quarter-art.md#herbalist-opening-in-ancient-02).
Check both hero footprints with `quarter_density.py --check-herbalist`.
The shared roads, storage and public well stay fixed. For the standard
Herbalist see `Desktop/Codex/CSC-Ancient-River/reopen/review` on Shadow.
The parent folder holds both Blender variants. The game used a temporary
preview package. Existing installed CSC content was left alone.

## 20 December 2026 · Henno’s AE landscaping pass

Use the [revised Ancient 01 example](../project/docs/art/apothecaries-quarter-art.md#landscaping-reference-from-hennos-ancient-01)
before dressing another base. The saved AE edits supersede the forest pass
below. Compare the routes, tight cottage joins, framing trees and clear
ground at play size. Keep the hero opening clear by actual location.
The [fence entries](../project/docs/art/reusable-prop-library.md#rural-timber-fences)
are searchable in the local prop gallery and Firaxis browser by native ID.
DryingShade’s lowered frame and AO were checked on the exported FGX.
The Blender and Construction studies are in
`Desktop/Codex/CSC-Ancient-River/shade-fix`. Check the live save before
acting on them. Henno moved the outlying construction stones. The revised
Construction assembly passed the six-sided hex check.

## 20 December 2026 · Shared forest trees replace the custom canopy

The pointed lime foliage at the well read as a palm. Henno chose Firaxis
trees after seeing the darker custom pass. Both versions of the custom tree
are retired. The top-left AO quadrant again contains just the bed and shade.
Use the [six reusable forest TileBases](../project/docs/art/apothecaries-quarter-art.md#shared-forest-trees)
in future Quarters. The well uses Decid_02, the western cottage Decid_01,
three gardens Decid_03. Two Pine_02 placements include the small triangle
between the roads just above the fenced garden. Keep the rear cypresses.

On Shadow open `Desktop/Codex/CSC-Ancient-River/grove/comparison/compare.html`
for the final in-game views and `grove/Forest-TileBases.png` for the six
silhouettes. The reference render seats each tree on the ground. Check
the native pivot offsets in the table before placing a pine. Only the four
placed variants have a live district check. All six are registered in the
CSC XLP and local AssetCloud cache. The older journal entries below describe
the preceding studies.

## 19 December 2026 · Medicinal garden in the game

Henno wants the bases to set the scene and hint at the trade. Save the
recognisable process, specialist tools, shop counter and production scale
for the hero. Use the generated concept for composition, shade and shelter.
The shared roads, stocked store, central well and approved hero stay fixed.

The two scenes in `Desktop/Codex/CSC-Ancient-River/village/Apothecaries village.blend`
record the design. Compare against the earlier game captures using
`Desktop/Codex/CSC-Ancient-River/production/comparison/compare.html`.
The update drops from five beds and two shades to one of each,
with a fenced kitchen garden, a domestic front court and a broad shade tree.
The [Blender recipe](../project/tools/blender/csc_model/recipes/courtyard.py)
uses existing paint and is the third custom base prop. Two trees
share the design at different scales. Worked snapshots measure 81 and 72
instances, 15.50% and 13.44% projected coverage, minimum clearance 53.61.
Both hero variants clear the surviving gardens in plan.

Use the main ASTs as placement authority. The old Blender study scripts
use temporary citrus stand-ins. The production tree has an independent
UV2 bake and an editable master in the local `production` folder. See the
[atlas allocations](../project/docs/art/apothecaries-quarter-art.md#what-was-built).

Henno pointed out the Asset Editor Hot Load button. On Shadow the installed
`Firaxis.ATF.dll` exposes `IHotLoadService.RequestHotLoad` for documents or
consumers and `IHotLoadData` for package and ArtDef paths. A future controlled
test should compare the same Worked view before and after a small recook
and check whether the tile needs restaging. No live reload verified in this
pass. Use the documented APIs only and avoid competing for the tuner socket.

## 19 December 2026 · A district should be a little world

Henno wants each Quarter to have a distinct atmosphere across its yards.
Start with a shared outdoor place, repeat an occupational cue at several scales
and check that the place survives the first hero. For the Ancient Apothecaries
the pink flowering plants lead from shaded well to drying yard, beds and store.
See the [comparison notes](../project/docs/art/apothecaries-quarter-art.md#give-the-whole-district-an-identity).

Local studies in `Desktop/Codex/CSC-Ancient-River` compare the saved attachments
of City Lights (Workshop 2190389813) with native Civ VI renders. In its English
text, RURALCOMMUNITYA is Farming Town and RURALCOMMUNITYB is Mining Colony.
The Workshop build includes ASTs. Resolve populated attachment entries in the
Pantry and check the owner and bone before using an identity anchor for these
two scenes. Missing source ground geometry and procedural fringe housing make
the Blender scenes partial. Use the in-game views to judge actual composition.

Open `Desktop/Codex/CSC-Ancient-River/review.html` for the six final game
views in `garden2` and the references. The earlier `garden1` showed the
copied Tailors tint and damaged cottages in Construction. Check the district
Landmark tint separately from Blender preview blue. Henno accepts some
riverside culling. Keep base props OPTIONAL. This was an isolated game
preview with the standard Herbalist. The installed CSC package is unchanged.

## 19 December 2026 · A yard should feel like a place

Henno found the first Ancient pair sparse even though the coverage checks passed.
Compare matched Bakers’ pictures first. Judge shelter, connected activities,
foreground and background, the walk from the lane and enough space to stop and
sit. A well needs a tree. Use chunky rural stone walls in these yards and join
corners, short runs and taper pieces. Pale limestone belongs in formal scenes
such as the Stage 4 ring. Avoid exposed sharp ends on path cards. Use the
projected area check to catch crowding, never as proof of a welcoming place.
The [yard review](../project/docs/art/apothecaries-quarter-art.md#base-review)
records the revised pair. See `Desktop/Codex/CSC-Ancient-Polish` for comparisons.

## 19 December 2026 · Ancient bases on main

The Apothecaries gameplay branch merged into main at 8aaad663. Its previously
uncommitted art, including the Herbalist and both Ancient rows, followed in
d478e5d8. Work from main going forward. Earlier notes about a stub on main or
an active branch-only pilot are superseded. No need to reapply the art overlay.

Always use Pantry Hex.fgx as a separate review guide, never export it. Keep the
shared road models and exact central well, switching to the fountain for Stage 4
including the route without Stage 3. Use normal OPTIONAL culling for base props.
Keep river edges clear on all sides. Compare density against vanilla and Henno's
matched occupancy. Aim for at most three custom props per base family. New decals
are allowed. Use blue tint-mask previews. Two new models serve both Ancient bases.

See [the checked baselines](../project/docs/art/apothecaries-quarter-art.md#base-review).
The local source masters, state previews, checks and Windows cook receipt live at
`Desktop/Codex/CSC-Apothecaries-Ancient`. The blank sky around the tile and
hex border are review only. Still test on a river bend, in-game flag FX and night.

## 19 December 2026 · Quarter bases before modelling

Henno confirmed [the Apothecaries’ plan](../project/docs/art/apothecaries-quarter-art.md).
Always check when Stage 2 unlocks to decide Ancient 02. Irrigation means
Apothecaries needs Ancient empty and Herbalist, then six Tailors-style rows.
Support Alchemist before Apothecary. Bakers’ Water Mill is a special branch.
Start with a fully dressed medicinal garden, small herb beds, shaded drying and
terracotta stock. Preserve streets, remove groups by occupied zone, grow storage,
test the Campus construction flag and check the same tile in damage and at night.

Keep the approved Herbalist loft. Stage 2 needs a real donkey doorway and space
to hide the whole load. Check the full animation against the Service cart.
The donkey starts with large storage. Test the existing path first.

One 1024² set per Quarter including N/M/G/AO, one quadrant per hero and the
fourth for S/M/L. Integrated details share their building quadrant. Reusable
CSC props use the shared atlas. Check existing art first, then ImageGen or
procedural artwork with visual approval at gameplay scale. Keep native props
and known-good references. Worked-only applies to hero and storage props.
Fillers inherit native states. Do not spend an asset on Unworked alone.
District selection of that state is unverified.

Run `project/tools/art/audit_quarter_bases.py` from main against the playable
worktree's mod path. The 19 December reports in `Desktop/Codex/CSC-Quarter-Audit-20261219`
cover 14 Bakers and 7 Tailors selections and 19 pilot findings. No district
modelling or game changes during this review.

## 19 December 2026 · Playable Herbalist hookup

The installed Windows CSC matched the Apothecaries gameplay worktree
`Desktop/Codex/csc-apothecaries`, branch `codex/apothecaries-quarter`.
That worktree now has the uncommitted `CSC_APOTHECARIES_Herbalist` and
`_2` assets, three props and ArtDef/XLP wiring. The live mod uses its
original identity and the merged `Landmarks/CSC_Tilebases` package.
Rebuilding from the main checkout with the old Quarter stub would lose
the hookup. No changes were made to gameplay or to Tailors' own entries.
The installed base borrows Tailors' Ancient 01 and Classical 01/02.

The installation receipt, previous files and checks are under
`Desktop/Codex/CSC-Herbalist-Playable-20261219`. The installed files and
cook passed offline verification. Henno chose to play personally and keep
FireTuner open. No launch or new saves for this installation. The captures
below show the matching earlier isolated trial.

## 19 December 2026 · Apothecaries and adjacent Service art

Henno likes the Herbalist drying loft. Keep it and focus on the Apothecaries'
Quarter. Park the Stonecutter. Its upper level felt added to reach a height.
Design levels together around a real use, connected structure and useful
clearance. The benchmark of 110 units belongs to comparable two-storey forms.
Hero buildings must read above filler at vanilla maximum zoom. A larger
footprint, a strong silhouette and an integrated working yard can do this for
a single-storey Stage 2 / Level 1 building. Give the yard a unifying job.

An alternate communicates a Service reaching an adjacent tile. Keep normal
activity, add an outward delivery such as a cart carrying relevant goods and
use part of the actual road. Stationary works and storage still stay clear.
Sample the Quarter icon for both roof states. Standard uses a muted dark roof
with muted light accents. Active uses brighter colours with a light roof and
dark accents. Compare the Bakers' and Tailors' base and _2 atlases. Inspect
the delivery in plan and the pair together in game. The Herbalist dispatches
incense to a Shrine. See the CSC skill's art production conventions.

Henno wants only terracotta for the three extra Herbalist pots. Omit
them if suitable clay pieces are unavailable. The earlier green and
purple pots introduced competing colours. Use the Pantry when the local
library lacks a good match. The saved assemblies in
`Desktop/Codex/CSC-Herbalist-Terracotta-20261219/pantry` use a pot left
of the door and two beside the drying rack in both states. Check the
door pot is visible past the cart in game. The Blender build alone omits
these native attachments.

Open `Desktop/Codex/CSC-Herbalist-Terracotta-20261219/index.html` for the
matched vanilla-zoom pair. A Shrine on the adjacent Holy Site switched
the Service source and art mirror together from 0 to 1 in the same city.
No forced property or direct ArtDef selection was needed. The trial uses
the installed CSC build's gameplay and a temporary identity. See the
[Herbalist pilot](../project/docs/art/herbalist-assembly-pilot.md).

## 19 December 2026 · Loft comparisons

Start at `Desktop/Codex/CSC-Loft-Study-20261219/index.html`. The current
candidate is in `revised`. The opt-in `--loft-study` flag preserves both
110-unit silhouettes and the original vertex counts. The painted Herbalist
drying bay and quieter canopy read more clearly together. Stonecutter's
side vent clears the lower roof and the open arch echoes the portal.
Compare the Workshop, production Watermill, Water Mill, Classical Granary
and FillerShopA on the Firaxis shelf. These are Blender comparisons only.
Keep the earlier in-game results tied to their original versions.

## 19 December 2026 · Firaxis reference browser

Open `Desktop/Codex/CSC-Reference-Browser-20261219/shelf/index.html` or
`Desktop/Codex/CSC-Workshop-Review-20261219/with-references.html`.
See `project/tools/blender/csc_model/references/README.md` for extension
and rebuild commands. Keep the ZIP and packed studies local. Use the
Civ Asset Tool resolver for discovery and CSC's FGX reader for geometry.
Quarry requires resource filtering even for a single worked state.
Static comparisons support the in-game check at vanilla maximum zoom.

## 19 December 2026 · Working routes and upper floors

Current workshop reviews live in `Desktop/Codex/CSC-Workshop-Review-20261219`.
Keep ground wear part of every occupation review. Compare cards off/on
at play scale and in plan, then check the game. Use the existing shared
model or organic and curved attachments as appropriate. Henno's Stonecutter
feedback concerned visual clutter upstairs. The Herbalist needed more
exposed wall height. See the [pilot notes](../project/docs/art/herbalist-assembly-pilot.md).

## 19 December 2026 · Procedural Herbalist

The new procedural trial is separate from the earlier kit pilot. Start at
`Desktop/Codex/CSC-Herbalist-Yard-20261219/review.html` for the fuller
drying bunches and shared Level 1 dirt. Retain the sibling
`CSC-Herbalist-Phase5-20261219` folder for the original frames. Use the
[phase 5 notes](../project/docs/art/herbalist-assembly-pilot.md) for the
source, saved trial assemblies and verification scope. Both intact variants
were visible at vanilla maximum zoom in real cities. The expanded run used
direct ArtDef selection. Keep the existing kit and placements intact.
No production approval or CSC commit.

## 18 December 2026 · Camera for building review

Henno sets final acceptance at **vanilla maximum zoom**. Use Enhanced Camera
for closer diagnostic feedback only. FireTuner works with both profiles via
`PlotInfo` and native screenshot files without any desktop capture. See the
[Herbalist pilot](../project/docs/art/herbalist-assembly-pilot.md) for the
tested control and real-city Herbalist. The isolated Windows cook is visible
with a loaned Tailors’ site. It has not been installed in production or
approved. Use `Desktop/Codex/CSC-assembly-pilot-20261218/phase2/master`
for the corrected timber and `phase2/pantry` for the latest saved assembly.
Keep manual AE placements intact. Use the saved assembly for recooking.

For landmark previews set both the era and a valid set of hero buildings.
Recreate the district on era changes. An isolated Bakers' Bakery without a
mill has no matching tilebase and can overlap filler in preview. Check the
era, hero set and selection rules before diagnosing placement defects.

## October assembly agreement

Henno is changing the working method. **Asset Editor owns final placement and assembly.** Blender remains the geometry/UV/material authoring workspace and an optional concept/progress-review area. Blender compositions must not overwrite AE placements on later geometry exports. This supersedes the Blender-master composition guidance for the new workflow; tooling has not yet been adapted.

## User-directed deliverables

- Alternate building versions retain the standard building and standard props, with additional service-specific props. Final placement is done in AE with the surrounding district base available.
- Deliver a Blender kit containing a building's custom props and its alternate's custom props. Continue using/extending the shared prop material.
- Export each custom prop as an independent AE asset, register it in the XLP, and hide it in Construction and Pillaged. Set prop attachment Cull Mode to PERMANENT.
- Deliver each new custom decal in its own Blender file and export it for AE use.
- Initial AE setup includes intact building geometry, the CON+PIL version, the shared building PIL decal, custom decals, and one copy of each prop for Henno to place/duplicate. These copies are starting inventory, not an authoritative assistant-authored layout.
- Build a saved-AE-asset-to-Blender reconstruction tool for standardized icon/SV inputs, including materials and attachments. Henno requests the building's light-roof `_2` image texture for icons. Do not conflate that texture substitution with choosing an alternate runtime assembly; whether SV uses that substitution remains unspecified.

## 13 October agreement and delivery

- Later clarification: retain optional bundling of close, non-reused CSC props into bespoke main building GEO/FGX. AST then references that bespoke geometry, while separately placed/reusable props remain attachments. Bundled props keep shared prop material groups and disappear in Construction/Pillaged. AE owns assembly placement; Blender owns the bundled geometry's internal layout. Initial setup attaches only standalone props, avoiding duplicated bundled props. Skill and durable workflow updated; no asset/tool changes needed.

- Base-building PIL decal is created once to match the shared building's pillaged geometry. Henno manually attaches his reusable single-debris-decal asset to deserving props. This supersedes proposals for layout-wide or automatically generated prop debris.
- Canonical CSC skill updated in `.agents/skills/civ-supply-chains`, with `references/art-ae-owned-assembly-workflow.md`, a top-level priority override and overrides in the older production/reuse/integration/icon/SV references. Skill validation passes. Unrelated dirty skill changes preserved; no commit/sync.
- Durable collaborator reference: `project/docs/art/ae-owned-assembly-workflow.md`.
- Implemented `project/tools/blender/render_ae_asset.py` + `ae_asset_render_blender.py`: saved AST, native FGX, material overrides and recursive AE placements to packed Blender snapshots and transparent icon/SV inputs. Documentation: `project/docs/art/2d/ae-asset-renderer.md`. No source asset or authoring blend is modified.
- Tested Workshop: 20 AE attachments, 24 visible mesh groups. Icon uses `_2` light roof, SV retains runtime roof. Fixed documented cameras/worlds/suns, AO Fac .5, CPU Cycles seed 0. Numeric object IDs and multilayer normal/depth/ID passes accompany images.
- Firaxis R8 DDS decodes red-only: scalar AO/gloss/metalness/opacity must use Red, not RGB-to-value averaging. Packed alpha preserves base-color RGB. Fixed before final delivery.
- PNG timestamp/path stamps caused hash differences; stripping volatile metadata preserves pixel/color chunks. Both 1024px inputs and ID masks match exactly across runs. Ten regressions pass, cached rerun verified, reopened snapshots preserve transforms/packed textures.
- Initial reviewed output: `C:/Users/Shadow/Desktop/Codex/asset-renders/CSC_TAILORS_Textile_Workshop/ca2725004affa958/`.
- Henno accepted the icon view, then requested no Emissive texture for these renders. Both icon/SV material builders now omit emissive image nodes and explicitly set emission strength zero for buildings and props. Rule added to CSC workflow reference and repo docs. Updated output: `C:/Users/Shadow/Desktop/Codex/asset-renders/CSC_TAILORS_Textile_Workshop/44cb654393389185/`. Source AE materials remain authoritative and unchanged.
- Windows inline image embeds load with `/C:/Users/...` absolute targets; `C:/Users/...` failed in this chat.
- Output correction: final icon/SV PNGs now default beside the input AST as `<asset>_Icon_Input.png` and `<asset>_SV_Input.png`, with atomic updates on fresh and cached runs. `--image-output-dir` overrides that folder. Supporting blends/passes/cache remain under Desktop/Codex; `--output` still controls that package root.
- 14 October: require `--L1`, `--L2`, `--L3` or explicit `--auto-frame`. Fixed profiles in `project/tools/blender/ae_render_camera_presets.json` freeze absolute camera/framing independent of props; L1/L2 preserve saved Workshop/Tailor cameras, L3 is calibrated from the starter with 25% reserve. Six actual Blender registration cases pass exactly for eight main-building landmarks after props move/grow/are added; two automatic controls move as expected. Full-size Workshop/Tailor and small Fashion House previews checked. Off-frame rock/tree/shrub placements are reported, not moved or used to reframe. The native extractor's active InitialPlacement scale/shear guard exposed the new Tailor shrub; fixed read-only native +32 access with flags/position validation (managed getter incorrectly uses +16), preserving authoring metadata without applying it to geometry.
- L1 icon calibration: Henno manually moved the image 35 px upward and enlarged it from 1024 to 1050 px. Implemented centred 1050/1024 enlargement with lens 37.939453125 mm and film shift Y=-35/1024; camera pose/elevation stay unchanged to preserve the exact resize perspective. Output remains 1024²; SV keeps its separate profile. Actual Blender projection checks verify eight landmarks to <0.00004 px and all six fixed registration cases still pass. Updated Workshop icon package: `Desktop/Codex/asset-renders/CSC_TAILORS_Textile_Workshop/f602c30b6e42b09e/`.
- L2/L3 icon calibration: L2 up 47 px (shiftY=-47/1024); L3 right 41/up 71 (shiftX=-41/1024, shiftY=-71/1024). Translation only; original 37 mm lenses, camera poses and SV registrations retained. Eight main-building landmarks per icon verify requested image-space offsets within 0.0001 px; all six fixed class/mode invariance checks pass. Regenerated icon packages: Tailor `94ecd6f71fbcdad5`, Fashion House `4829286098ab73cd`, with PNGs beside their ASTs.
- Legacy `export_assets.py` still regenerates whole assemblies and defaults attachments to OPTIONAL. Selective prop export/initial setup remains a separate future task; never use legacy exports to overwrite Henno's AE edits.

## Level 3 interior binding repair — 19 October 2026

- Henno's saved `3D Art/Level 3/CSC_Level_3.blend` and exported GEO correctly use `CSC_Level_3_Interior` for the intact mesh's second material group (8 triangles). Existing AST rows retained the former `CSC_Level_3_CON+PIL_Bldg` name. FGX native extraction verified group ranges 0/1050 and 1050/8; its restricted-process access violation disappeared with normal desktop permissions.
- Migrated only the five matching state bindings under `CSC_Level_3` in `CSC_BAKERS_Cafe.ast`, `CSC_BAKERS_Cafe_2.ast`, `CSC_Vertex_Test.ast`, and Henno's `2D Art/Quarters/Bakers/CSC_BAKERS_Cafe_2D.ast` fork. All other XML, including AE placements/materials/visibility and the separate CON+PIL model, matches pre-edit backups exactly. Backups: `Desktop/Codex/asset-binding-repairs/20261019-121915/`.
- Renderer now strips terminal null/whitespace padding from native SDK XML (observed `DIS_ENC_Ikanda.mtl`); embedded nulls remain errors. All 12 resolver/assembly/XML/PNG tests pass. All three production references to `CSC_Level_3` match current GEO groups in every state.
- Full L3 icon/SV render completed and visually inspected: `Desktop/Codex/asset-renders/CSC_BAKERS_Cafe_2D/bc47f00df18859e8/`; final PNGs beside the 2D AST. Production cook/game review was not run. The renderer guide documents stable mesh/material-slot identifiers and migration after renames.
