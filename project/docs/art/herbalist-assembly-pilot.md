# Herbalist assembly and in-game review pilot

18 December 2026 · Assembly pilot and in-game measurements. No change to production
ownership, permission to edit existing placements, or acceptance of a new asset.

## 19 December 2026 · Herbalist and Incense Bearer

The retained design is the blue Herbalist with the recessed drying loft.
Use [the Service build](../../tools/blender/csc_model/README.md#herbalist-and-incense-bearer)
and the local trial folder `Desktop/Codex/CSC-Herbalist-Terracotta-20261219`.
The inactive roof and trim use muted colours from the shield and border
of cell zero in `CSC_APOTHECARIES_256.dds`. The active roof mixes wing cyan
and lower shield blue and uses a dark shield accent. Only the roof and trim
swatches differ between base-colour maps. Both materials use the same
normal and baked AO. The cart replaces the earlier freestanding incense
display. It adds 220 vertices and 160 triangles on the road bend. The
bespoke total rises from 1,967 to 2,187 vertices before shared ground.

In the trial's saved ASTs the two standard attachments stay in place.
Both states also reference these native library assets from
`landmarks/tilebases`. Coordinates are Blender XY, with Z zero and a
uniform placement scale. Use the saved assembly for future edits.

| Asset | XY | Rotation | Scale | Function |
|---|---|---|---|---|
| DIS_Pot_Orange | −4, −207 | 18° | 0.96 | Left of entrance |
| DIS_Pot_Orange | 134, −190 | −20° | 1.08 | Rack stock |
| IMP_Camp_AN_Pot | 120, −199 | 32° | 0.65 | Rack stock |
| CSC_Herbalist_P5_Cart | 18, −254 | −12° | 1 | Active Service only |

The three pots add 145 referenced vertices and 127 triangles. They retain
the native Pantry materials. The road and intersection checks used the
matching reference browser meshes. The
temporary package uses a separate identity and the Classical 02 trial
tilebase. Do not copy its trimmed ArtDefs into the production mod.

The first capture in `CSC-Herbalist-Delivery-20261219` showed that a cart at
(−9, −240) could pass the footprint checks and still screen the door pot.
The next version moves it around the bend and reduces the cyan contribution
in the active paint. Check the actual camera in addition to the road plan.
The multicoloured pots in `CSC-Herbalist-Service-20261219` are superseded.
Use the terracotta folder's saved ASTs and `pot-placements.json`. Its
`terracotta.py` records the targeted change from the second trial.

The test package in `package-cook1` reuses the installed build's Herbalist
source modifier and Lua mirror. The local GamePropertyRanges classifier
reads `CSC_APOTHECARIES_STAGE_2_EFFECT_FAITH_ART`. A priority-one Landmark
selects `CSC_Herbalist_P5_2` when the corresponding interval is active.
The lower-priority model has no rule. To isolate the switch, start in the
Medieval era with Mysticism, an adjacent Incense Plantation and an adjacent
Holy Site. Capture the working Herbalist, then add a Shrine to the same
Holy Site and read both properties before capturing again. Keep the plot
and zoom fixed. The stage in the test uses the Tailors' tilebase and filler.

The terracotta trial verified the transition on turn 136 in city 65536.
The Herbalist occupied plot 1061, the Incense Plantation 1121 and the Holy
Site 1062. Completing the Shrine changed both the Service source and the
mirrored art property from 0 to 1 without a direct property write. The
roof, trim and cart changed in the same city without a reload. Both 4K
frames use vanilla maximum zoom. See `index.html`, `city/results.json`
and the before/after gate replies in `city/commands` under the trial.
This tests the active switch in the isolated package. It does not establish
production registration, switch-off behaviour or other art eras.

## 19 December 2026 · Earlier upper floors and working routes

The earlier Blender studies are in `Desktop/Codex/CSC-Workshop-Review-20261219`
on Shadow. Open `review.html` and press G to toggle the foreground wear.
The [ground wear workflow](../../tools/blender/csc_model/README.md#ground-wear)
uses existing CSC cards. Each building folder includes a `ground.json`
placement proposal and a `loft.png` before/after comparison. The older
`CSC-Upper-Yards-20261219` is the first test, before the threshold and
straight-post corrections.

The old stage coloured the grass under a specific Stonecutter yard. That
could conceal missing game decals when reviewing other workshops. Current
builds bypass that colour mix on the disposable stage and use the registered
ground geometry. The district roads and filler remain visible with wear off.
The Herbalist keeps the prior Level 1 assembly. The Stonecutter uses the
curved path, small patches under the arch and splitting bench, and a scaled
large patch under the swing of the crane. The secondary patch at the arch
addresses a green gap visible in the first game capture.

Both roof ridges remain at 110 units. The Herbalist wall between the plate
and roof grew from 19 to 28 units. Its two window bays use planar UVs to
preserve the vertical posts. The Stonecutter retained both roofs and dropped
the flanking windows and small timber divisions around the central shutters.

The trial reuses the Herbalist XLP name, with both workshops in the same
Windows package. Identify the revision by its BLP SHA-256
`e5c0f2dcbf766cf5fd70757c00378c4e03feca5529a05f3116d17756f150b030`.
The Stonecutter uses the Tailors’ Textile Workshop slot in a renderer
preview. The Herbalist uses the city's build queue. Treat the two as
different kinds of evidence. Neither registers production art.

## 19 December 2026 · Revised drying yard

Open `Desktop/Codex/CSC-Herbalist-Yard-20261219/review.html` on Shadow.
Views 1 and 2 compare the first and revised procedural Herbalist. Views
3 and 4 compare the same change with incense. The original phase 5 folder
supplies the earlier frames. Keep both folders together.

The revised Blender masters and maps are under `Herbalist-review` in the
yard study. The `model` subdirectory is a superseded trial. Each of the five
drying bunches uses a flared six-sided body with staggered tips and two
outward leaves. The tie, stems and flower heads share the upper part of
the foliage tile. The lower part supplies the loose leaves and basket
swatches. The house gained 80 triangles at the same vertex count.

The game assembly uses the existing `CSC_Level_1_Decals` dirt patches
on the intact building. They belong to the assembly, outside the four
procedural objects. The study checks the prior pantry hashes and copies
the saved ASTs. Removing the added decal model from each new root yields
the prior XML structure, including all prop placements.

| Version | Building and props, vertices / triangles | Including both shared dirt cards |
|---|---:|---:|
| Standard | 1,967 / 1,488 | 1,975 / 1,492 |
| Expanded | 2,171 / 1,658 | 2,179 / 1,662 |

Two Windows cooks matched across ten files. The revised BLP has SHA-256
`b3499478883018e458bd0a799d7c1670c1bd05121466c809078b43aaeac546dc`.
The isolated mod ID is `976cb2fd-181f-4f48-9542-2d755651b82a`. The two
packages again select their assembly directly. They share the original
test site's limitations described below.

## 19 December 2026 · First procedural Herbalist in the game

The [procedural toolkit](../../tools/blender/csc_model/README.md) produced
the second Herbalist without the base building kit. On Shadow, open
`Desktop/Codex/CSC-Herbalist-Phase5-20261219/review.html`. The earlier kit
view uses the previous pilot’s `phase2/city2` capture. The two studies have
separate directories, assemblies and package names.

The source is `Desktop/Codex/CSC-Model-20261219/Herbalist-review`.
The phase 5 study scripts run from the Henno Mods root. They are a record
of this trial and rely on the prior pilot’s native FGX reader. Preserve the
saved assemblies and use a fresh working directory for another initial build.

- `decode.py` opens both packed Blender files in the background, checks
  their hashes and selects the four study objects. The house includes its
  authored district offset and rotation. Each free-standing assembly keeps
  local geometry with its own ground pivot. Read the incense placement from
  the expanded scene where it is visible. Its hidden world matrix in the
  standard file differed even though the local transforms matched.
- `assemble.py` writes static CN6 weights, converts to FGX and reads back
  the triangles, vertex frames, three UV sets and mesh groups. The standard
  assembly has 1,967 vertices and 1,408 triangles. The additional incense
  stand brings that to 2,171 and 1,578. The cooker flagged coincident
  positions on the house but reported zero duplicate vertices. Welding
  positions alone risks destroying normals and UV seams.
- The new TileBase assets share a material with colour, normal and local AO
  from the matching external maps. Height remains an authoring input. The
  attachment points use Pivot Height and PERMANENT culling. Both roots
  reference the same house geometry. Only intact Worked and Unworked groups
  are enabled. These assets have no matching damage, construction or yard
  decals yet. The initial XML was cooked directly without an interactive AE
  save. Preserve any subsequent AE changes.
- Recooking the saved pantry produced identical output in `cook1` and
  `cook3` for the BLP and five shared resources. See `reproducibility.json`.
  The only difference between the two disposable mod manifests was
  `ArtDefs/CSC_Landmarks.artdef`, which directly selects the standard or
  expanded asset. This bypasses automatic Service selection.

The temporary package uses the installed CSC gameplay data and borrowed
Tailors’ bases. A Medieval start provides the Classical art needed to
open the foreground site when the city adds the Herbalist. Compare the
empty and built frames before diagnosing overlaps. The purple structures
and textile clutter belong to those bases. They are provisional.

FireTuner verified the completed building in city 65536 on flat plot 1061
at (41, 17) on turn 136 in both runs. The only community mod enabled was
the trial. The native camera read back 0.000000477 after requesting zero.
Use `city1/herbalist.png` and `city2/herbalist.png` for standard and expanded
at 1080p. The corresponding `herbalist-detail.png` images are unscaled
880 × 620 crops at (1480, 700) from the matching 4K screenshots.

At this distance the blue roof and pale mortar distinguish the shop.
The burner is visible beside the basket in the expanded view. The herbs
are hard to identify on the racks. The old yard treatment helped connect
the bench to the road. Consider a worn ground decal and larger groups of
leaves for the next review. Terrain slopes and other building states
still need separate checks.

## What Henno should be able to approve

First approve the intended picture, reusing an existing approval where applicable.
Then review the actual in-game result against that picture. The agent should handle
assembly, repeatable views, corrections, packaging and restoration between those
decisions. An approval should identify the revision it covers. Reopen a decision
only when the intent must change or a human edit conflicts with the proposed work.

Use the existing Herbalist to test this before investing in new modelling tools.
The [AE assembly rules](ae-owned-assembly-workflow.md) remain in force. Start with
a disposable candidate. Asset Editor (AE) owns the saved assembly. A Blender scene
provides initial placement proposals for a new assembly. Never regenerate a saved
assembly from that scene on re-export.

## Source and evidence

Under Shadow's Working Files, use
`Dropzone/codex-outputs/CSC_APOTHECARIES_Herbalist/ao-vertex-optimization-final/`.
The source is `CSC_APOTHECARIES_Herbalist.blend`, SHA-256
`7fc230cf1fcf11c41ca42811169b39fc41ecf6d74677607559aa4a2a7c58ec32`.
The four matching prop masters are in `masters/`. Use the final optimisation
and [r018 AO record](reusable-prop-library.md#apothecaries-shared-ao--2-october-2026).
Keep the current prop atlas intact. All six Herbalist AO cells still match the
historical bake in greyscale on this host.

The 18 December offline run used background Blender 5.1.2. The saved-file validator
reported zero errors and zero warnings with manual review findings outstanding.
The building contributes 1,718 vertices, the four custom attachments 441, and the
remaining placements 2,747. That gives 2,159 budgeted and 4,906 visible vertices.
All 21 placements matched their source meshes, UVs and relative component transforms.
Replaying the exported transform convention on the review controllers gave less
than 0.000001 maximum absolute matrix component error under an identity owner bone.
The test never saved over the source. It did not load an AST or test terrain.

All five models passed an isolated CN6 to FGX conversion and readback. The verifier
compared triangle indices and remapped material indices, vertex attributes including
all three UVs, and full static weighting to Bone. Maximum attribute error was below
0.000008. The FGX files are diagnostic. Their group names still include preview
material names. Native geometry parity alone says nothing about runtime bindings.
Local evidence is under `Desktop/Working Files/3D Art/APOTHECARIES/Review/2026-12-26/CSC-assembly-pilot-20261218/` on Shadow.

### Current Level 1 Small revision

Use the **Herbalist-L1S** copy in the evidence directory for the next trial.
Keep its relative textures and four prop masters together. The original r018
file remains the comparison baseline. The 13 October historical kit from
`Working Files/3D Art/Level 1/CSC_Level_1_S.blend` replaces its 402-vertex,
364-face base. The saved replacement matches all 411 source vertices, 367
faces, three UV layers and custom normals. Keep the Herbalist preview colour
for the blue roof and dark timbers. The kit supplies the other building maps.

The reopened scene retained all 21 placements and passed the saved-file checks
with review items still open. The new building exported to 1,740 vertices
including the fixed props. Adding 441 custom attachment vertices gives 2,181
budgeted, up 22. Including shared props gives 4,928 visible. The revised
building passed a separate CN6 to FGX readback. Its diagnostic export is
for geometry checks only.

Open integration issues

- Verify construction and pillage alignment against the updated foundation.
- Resolve the blue roof, beam colours, fresh and dried tray paint and sprigs to
  actual runtime textures and materials. Confirm the result by reading the
  converted asset back. Never assume an external material name preserves a
  Blender shader, or overwrite a newer shared atlas with the r018 snapshot.
- Resolve each pantry binding by package, class and entry. In particular check
  the five tea and four jungle plant instances against their actual clutter
  bindings. The current generic catalogue helper looks for TileBase entries.
  Preserve native assets. Verify position and terrain response for the
  bench/mortar, bin/herbs and basket/shrub pairs.
- At inspection, `codex/apothecaries-quarter` at `86da2d5a` supplies
  `BUILDING_CSC_APOTHECARIES_HERBALIST`. Main at `3a481d77` lacks that building.
  Neither checkout supplied a registered Herbalist building assembly. Recheck
  before using an isolated copy of the gameplay branch as the fixture.

## Phase 1 · Game-native feedback on Shadow

The [FireTuner art probe](../../tools/firetuner/native_art_feedback.py)
starts a disposable single-player game with installed CSC and official content.
Use host Python with Pillow, Steam running, the tuner enabled, no existing
game or tuner session, and a fresh output directory under Desktop/Codex.

```powershell
python -B project/tools/firetuner/native_art_feedback.py --output "$HOME\Desktop\Codex\CSC-camera-study"
```

In the 18 December control run (`native-4`), the tuner exposed the required
APIs in `PlotInfo` without loading `TunerAssetPreviewPanel`. Two visible sites
gave distinct camera views. Avoid revealing the whole map as discovery popups
can interrupt framing. Use `UI.LookAtPlot(x,y)`, let the camera move, then
set the zoom explicitly. `UI.GetMapZoom()` returned 0, 0.5 and 1 within 0.000001.
Passing zero directly as the third LookAtPlot argument had produced framing
very similar to the previous middle distance.

On turn 1 at (50, 20), the Roman Classical Bakers’ Quarter appeared. Clearing
the landmark returned the plot to grass. Standalone asset creation returned an
ID without a clearly visible Bakery. Use the district path for this comparison.

**Rebuild the district with the right ArtEra and hero set.** The visualizer
accepts combinations the game would never build. An early camera test added a
Bakery without a mill and left a filler building across its counter. Discard
that stage for placement review. CSC requires a Wind Mill or Water Mill and
provides no Bakery-only base. The installed and source CSC_Landmarks.artdef
matched during the study. For the Wind Mill route, use these controls.

| Game era | ArtEra | Hero buildings | Expected standard base |
|---|---|---|---|
| Ancient | Ancient | Empty | Ancient_Base_01 |
| Medieval | Classical | Empty | Classical_Base_01 |
| Medieval | Classical | Wind Mill | Classical_Base_02 |
| Medieval | Classical | Wind Mill and Bakery | Classical_Base_03 |
| Renaissance | Classical | Wind Mill, Bakery and Café | Classical_Base_05 |
| Modern | Modern | Same three | Classical_Base_05 with applicable Modern heroes |

These are expected `CSC_BAKERS_` entries from the ArtDef, not runtime asset-ID
readbacks. Classical bases have the DEFAULT era tag. The expanded base needs
the corresponding Service properties. Use a real city to test that selection.

In the corrected vanilla-camera run (`native-6`), the second tower appeared
between the Ancient and Medieval empty views. Within Medieval, the Wind Mill
replaced the front filler. Adding the Bakery removed the left filler and
exposed the oven and striped awning. The Renaissance group added the Café
and fountain. With the same three heroes in Modern, a silo replaced the mill
sails and the Bakery changed while the Café remained recognizable.

**Henno's acceptance view is vanilla maximum zoom.** Show the full frame
with neighbours in the real city. Disable camera mods for that run. Use
[max_zoom.lua](../../tools/firetuner/max_zoom.lua) in PlotInfo after panning.
Both camera profiles report effectively zero at maximum zoom, so identify
the loaded profile alongside the number. A crop or a renderer preview can
support diagnosis but cannot establish acceptance.

For closer inspection only, run the probe again in a separate directory with
`--enhanced-camera`. This temporarily selects Enhanced Camera v5 (Workshop
2484412297) alongside CSC. Its Camera.artdef changes the near height from
120 to 30 and changes the tilt curve. The same Lua command produced a much
larger Quarter in `native-5` on the same plot. A zoom of 0.03 kept both
towers in view with more room around the windmill. At zero, details such as
the Bakery oven and counter become particularly clear. The local
`review.html` in the study root compares the runs.

The game wrote native 1920 × 1080 and 3840 × 2160 TGA files in the Civ user
Screenshots directory via `AutoProfiler.RunCommand("screenshot noui")`. Check
the new file, actual image, plot, requested and reported zoom together. Cloud
shadows and animated units change pixels even when the asset stays unchanged.
The output includes PNG copies and per-frame records. Inspect
`preferences-restored.json`, `session-closed.json` and `autosave-check.json`
before discarding any backups. This tests the installed renderer and selected
landmark preview. The Herbalist still needs an assembly, cook and real-city test.

## Phase 2 · Herbalist in a real city

The installed mod already contained the Apothecaries gameplay SQL matching the
development checkout. Use the evidence under `phase2/` in the study directory.
The isolated Windows test copied the installed gameplay and cooked dependencies
under a separate mod ID, `dd32ec31-9b1d-40c9-90fc-24a4e75181fe`. It added a
new TileBase XLP and a Windows BLP with its shared textures, registered the
BLP in the dependency file and linked Buildings, Districts and Landmarks.
The Tailors’ empty and Textile Workshop bases provided the matching Level 1
Small site. Textiles, neighbouring buildings and district colours are test
scenery. Final Apothecaries tilebases, strategic view, audio and alternate
states are outside this intact building test.

On turn 136, FireTuner created city 65536 for player 0, placed the
Apothecaries’ Quarter at (41, 17) and added the Herbalist through the city
build queue. The gameplay check confirmed the correct owner, district 36
and building 137 at plot 1061. These numerical indices belong to this
particular run. Look up the types again before retesting. Both the actual
package load in ArtDef.log and the empty and occupied game frames were
checked. No renderer-only placement was required.

Use `city2/herbalist.png` for the vanilla maximum-zoom frame and
`city2/herbalist-4k.png` for inspection. In `city1`, five RES_Tea_01 and four
Jungle_Plant_01 attachments referenced the Clutter XLP directly. Their
foliage was absent. For `city2` the same locations referenced two new
TileBase ASTs using the Pantry geometry and material, with Worked and
Unworked visibility. Both plant types appeared. The root AST under
`pantry/Assets` and the readback copy under `review-source/Assets` have
SHA-256 `4fbc88cab4b70cc2f634e39024317a3803c8de44d1ead093179f3b825b5df590`.
The tested `cook7` BLP has SHA-256
`6e4e4bcdece91e8505d8f6a09d5fd687772250b8a6083e56f176ad9bfedf5722`.
Recooking directly from the saved assembly in `cook8` reproduced all 50
BLP and shared-data files byte for byte without changing the 43 staged inputs.

The enhanced diagnostic run (`city3`) verified the same building on the
same plot. Setting its pillage flag showed the burnt shell and debris.
Clearing it restored the blue roof, workbench, drying racks and foliage.
The game also changed neighbouring filler in the borrowed district.
Use `phase2/review.html` to compare frames. This does not test the
construction sequence, save/reload, uneven terrain or a finished district.

The trial uses a new AST with 21 placements, four custom prop masters,
the shared Level 1 decal, Level 1 Small CON+PIL and Level 1 pillage decals.
The corrected Blender source under `phase2/master` supersedes the earlier
review file. Seven faces on the fascia and gable underside now use wood.
The lower-storey trim previously had adjacent triangles in different materials.
All vertices, UVs and placement transforms were retained. Export omitted
52 zero-area triangles in the two basket props and mortar. The stock
Level 1 Small construction/pillage geometry still reports two degenerate
triangles in the SDK cook. Verify it separately before releasing.

### Reviewing a saved assembly

Preserve the AST Henno saves. Make a separate review copy with the corresponding
source geometries, materials, textures and XLPs. Use
[`render_ae_asset.py`](../../tools/blender/render_ae_asset.py) with
`--auto-frame --mode icon --icon-texture runtime` and explicit output folders.
Open its generated snapshot in background Blender with
[`review_ae_layout.py`](../../tools/blender/review_ae_layout.py) and pass
`-- --output FRESH_DIR --turn 13 --elevation 36`. The output contains three
orthographic views, camera settings, an object-to-attachment map and a review
Blend. The render path excludes decals, clips foundations, suppresses emission
and uses static poses. Inspect game screenshots for actual terrain and culling.

The pilot wrote a fresh XML assembly based on CSC examples and used the SDK
cooker directly. It did not automate Asset Editor, test an interactive IronPython
save, or register production assets. For later edits capture the saved AST hash,
retain user placements and duplicates and cook the reviewed file. Do not rerun
the initial assembly generator over any edited copy.

## End-to-end test plan

1. **Describe the scene.** Put the mortar on the wide bench outside the eaves,
   keep the square wall window open, expose the three drying trays beyond the
   shelter and leave a path from the road to the door. Record an instance ID,
   source ID, owning model and bone, local transform, support, required states
   and allowed edits per prop. Keep a separate list of visual judgements.
   The mortar must read at play distance even if every numeric check passes.
2. **Stage and inspect.** Start with a new isolated package. Write only resolved
   assets. For a revision, read the current AST, verify its digest and match a
   unique attachment path and source before applying a change. Apply world-space
   intent in the parent and bone frame. Reject ambiguous identities, unexpected
   edits and unsupported transforms. Preserve unrelated nodes and duplicates.
   Re-read the saved result, check the intended differences, then run again
   expecting no changes. Keep the previous revision for rollback.
3. **Use IronPython where it adds evidence.** The installed SDK's
   `AssetModTools/AssetEditor/Scripts/Update_Asset_Attachments.py` demonstrates
   attachment sets and undo operations. `Assign_Geo_To_MultipleAssets.py` shows
   document access and saving. `Preview_Unit.py` shows preview sets for units.
   First prove read-only identity and attachment enumeration against a known
   asset. Then test one reversible transform and a save/reopen on a scratch copy.
   Require a supported invocation path before depending on unattended execution.
   Keep the interface to named operations and local results. No general command
   server, desktop control, dialog handling or capture of the streamed screen.
   [Earlier AE research](../research/art/asset-editor-ironpython-automation.md)
   does not establish a dialog-free TileBase screenshot facility.
4. **Read back the candidate.** Reuse `project/tools/blender/render_ae_asset.py`
   and its Blender worker. Add a dedicated review view separate from the fixed
   icon and Strategic View presets. Use the existing Bakery state review and
   `project/tools/art/l2_context_render.py` as examples. Render matching concept,
   top, reverse and player-scale views with relevant roads, decals and neighbours.
   Use object IDs to locate missing or occluded workpieces. Inspect real pixels
   and report approximation limits. Check native material references, visibility,
   PERMANENT prop culling, states and the level-specific CON+PIL and PIL sources.
5. **Cook and identify the package.** Verify unique XLP entries, Building and
   Landmark selection, and dependency resolution. Prove an isolated SDK cook,
   then assemble a disposable game package with freshly cooked art, ArtDefs
   and matching dependency data. Verify the loaded identity and package hashes.
   A gameplay build that only reuses existing cooked art cannot prove this step.
6. **Prove native capture early.** In an authorised, owned test session, first
   test the camera and screenshot path on an already shipped control. Firaxis
   ships `Debug/DebugOptions.ltp` with `AutoProfiler.RunCommand("screenshot noui")`
   in `UI:TunerAssetPreviewPanel`. Check command availability, fresh output file,
   decoded image, framing and a second distinct camera target. If this fails,
   report the exact missing capability. Never fall back to desktop capture.
7. **Separate preview from gameplay.** The shipped `Debug/LandmarkVisualizer.ltp`
   demonstrates `AssetPreview.CreateDistrictAt` and `CreateBuildingAt`.
   Use a disposable preview for rapid diagnosis. Then verify a real city with
   the real Herbalist, district, building state and applicable gameplay conditions.
   Compare the same camera at two distances on flat and uneven terrain, check
   construction, intact, pillaged and restored states, and check a reload.
   Only test a Service alternate when one actually exists. Record the package,
   city, plot, turn, state and image together. Restore the original environment.

The native capture test can run independently of Herbalist packaging. It is the
first feasibility test for an approvals-only workflow. An offline reconstruction,
AE preview, game preview instance and actual building in a city are four distinct
levels of evidence.

## What to retain after the pilot

Keep repeatable code in the project tools. Record tested AE and FireTuner
capabilities and limitations in `civ6-art`. Keep CSC instance conventions, kit
bindings, review expectations and host-specific recipes in `civ-supply-chains`.
Retain the production ownership rule until Henno adopts a tested replacement.

Return to procedural modelling with the same placement and verification interface.
Start with connected profiles, beams, sweeps and openings that share dimensions
with their UV paths and support anchors. Output editable meshes per model, with
the generator separate from the manually edited master. Demonstrate reuse across
two prop families before turning helpers into a larger library.
