# Procedural CSC buildings

The two recipes generate editable Blender studies with material maps, local AO,
standard and expanded states, and reproducible review views. They do not update
the production kit, shared prop library, Asset Editor placements or mod files.

Use the [Firaxis reference browser](references/README.md) to compare a full
build with Pantry models at shared scale, inspect meshes and check ground
patches. Pass `--references` to `review.py` to link both building states.

## Finish a 3D asset on Shadow

1. Use `Desktop/Codex` for trials, intermediate exports and logs. Move the
   approved editable masters, texture sources, final export files and review
   evidence to `Desktop/Working Files/3D Art/<QUARTER>/<Asset>`. Keep shared
   Quarter sheets in the sibling `Atlas` directory. Put reusable art in its
   library. Preserve existing user edits. Keep recipes and validators in Git.
2. Pack finished art into its production atlas. For new Quarter buildings,
   use matching 1024² B, B_2, N, M, G and AO sheets. Stages 2–4 occupy the
   top left, top right and bottom left 512² cells. Storage shares bottom right.
   Keep bespoke details with the building, reusable props on the prop sheet
   and native materials intact. Keep the independent emissive layout on UV3.
3. Check both paint variants and every state, including attachments that
   sample the same pixels. Verify UV1, isolated UV2 islands, mip gutters and
   unchanged neighbouring cells. Update the material slots and hero profile.
   Retire pilot textures only after checking all consumers. Reopen from the
   permanent directory with relative or packed dependencies. Verify that a
   rebuild and future edits need no files from Codex.
4. Preserve AE placements, run the [hero and Quarter checks](../../art/heroes/README.md),
   cook, and inspect the actual package at vanilla maximum zoom. Record the
   editable entry points, atlas allocation, validation and remaining limitations
   in `HANDOFF.md`. A study or partial handoff stays labelled as such.

## Generated texture checks

Check every generated building, storage, prop and district surface, including
shared atlas edits, alternate paint and outsourced or hand-generated maps.
Run the check after the last bake and again on converted files. From the repo
root, before committing, include staged, unstaged and untracked DDS changes.

```powershell
python project/tools/art/audit_texture_changes.py --out "$HOME/Desktop/Codex/changed-textures.json"
```

Use `--since <commit>` for a wider comparison. Check the printed names
against the delivery. The scanner follows material BaseColor and Normal
bindings and recognises unbound `_B`, `_B_2` and `_N` suffixes. For other
names or standalone sources, run the checker explicitly.

```powershell
$kit = 'project/tools/blender/csc_model'
python "$kit/texture_check.py" --base "$run/Herbalist_B.png" --base "$run/Herbalist_B_2.png" --normal "$run/Herbalist_N.png" --profile "$kit/textures/herbalist.json" --out "$run/texture-review.json"
```

- Full recipe builds check final PNGs after projection. Drafts and historical
  Stonecutter studies still render for comparison and report any defects.
  Scene export checks newly converted B, N and G DDS files before marking a
  conversion ready. The hero audit checks the actual bound maps. Use host
  Python with Pillow and NumPy. AO, emissive and masks have separate checks.
- Add `--gloss path/to/G.png` for the linear scalar map. The filtered red
  medians across the occupied swatches must span at least 12 levels out
  of 255. A single unnamed surface uses its 10th to 90th percentile range.
  Define `"gloss_pairs": [["porcelain", "plaster", 35]]` in the profile to
  require that much separation in the intended direction. A uniform matte
  wall is fine. Check the bound quadrant independently of adjacent materials.
  For the Apothecaries run `python project/tools/art/apothecaries_gloss.py OUT`
  with `--shop PATH_TO_STANDALONE_TEXTURES` for a staged dispensary.
- Assign one profile per atlas layout. See [the 16 Herbalist cells](textures/herbalist.json).
  Give every occupied material its own sample clear of padding. For irregular
  sheets use e.g. `{"regions":{"oak":["timber",[0.01,0.02,0.48,0.24]]}}`.
  Coordinates are fractions from top left within the allocation. A missing
  profile on a standalone map checks the whole image as one standard surface.
  Always give atlases a profile so busy adjacent cells cannot hide a flat one.
  Use the profile stem in `texture_profile` on heroes. For other maps, supply
  a JSON object mapping DDS stems to profile stems as `--profiles` on the
  change scan or `texture_profiles` in the scene export job.
- The report records hashes and material measurements. The B test measures
  luminance range and second differences at 30 pixels across the sample.
  A solid fill or linear gradient fails. The N test measures tangent XY
  variation at 60 pixels, including both axes for tiles. Both check loss
  under filtering to catch high-frequency noise. These sizes provide
  comparable measurements across source resolutions. Inspect real mips too.
  Choose roof, timber, masonry, joinery, standard or quiet according to
  material. Revisit unexpected results against an actual Firaxis B/N pair.
- A pass cannot judge whether a shadow belongs under a sill, grain runs with
  the board, relief is inverted, or deliberate wear tells the right story.
  Inspect unlit B, paired neutral normals off/on under two oblique lights,
  aligned B/N crops and the combined result on actual consumers at game zoom.
  Repeat affected views after B, N or UV changes. Keep this evidence with
  the generated report outside Git.

## Rebuild on Shadow

Use the repo root, host Python with NumPy and Pillow, and background Blender 5.1.
The host writes the painted atlas. Blender has its own NumPy and needs no Pillow.
The study's two packed fixtures live outside Git. The stage contains the Classical
02 roads, grass, review cameras, light and world. The neighbour file contains
the borrowed Tailors' context. Neither supplies the subject building.

```powershell
$lib = 'project\tools\blender\csc_model'
$study = "$HOME\Desktop\Codex\CSC-Model-20261219"
$blender = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'
$options = @('--blender', $blender, '--stage', "$study\stage.blend", '--neighbours', "$study\neighbours.blend")
$run = Join-Path $study ('review-' + (Get-Date -Format yyyyMMdd-HHmmss))
python -B "$lib\prepare_ground.py" "$run\ground.json"
python -B "$lib\build.py" stonecutter @options --output "$run\stone" --ground "$run\ground.json"
python -B "$lib\build.py" herbalist @options --output "$run\herbs" --ground "$run\ground.json" --project --herbalist-service
python -B "$lib\review.py" $run herbs stone
```

Open the new folder's `review.html`. The arrow keys change buildings at the
same camera. For quick iterations add `--draft` and inspect the PNGs
directly. Draft mode still saves both states and runs the placement checks.
Build directories must be new. Keep output under Desktop/Codex.

The parked Stonecutter studies live together on Shadow. Set
`$studies = "$HOME\Desktop\Working Files\3D Art\STONEMASONS\Stonecutter\Studies"`.
To reproduce the original height study omit `--ground` and use `--legacy-stonecutter` with
`--reference "$studies\CSC-Stonecutter-Height-20261219\hero"`.
Its B/N/H maps live in sibling `skin3`. To regenerate the stage, run
`stage.py` with the Blender flags below followed by `--`, the earlier
`"$studies\CSC-Stonecutter-20261218\concept\Stonecutter.blend"` and a new stage filename.
Use that study's `neighbours.blend` unchanged. The stage helper appends only
the specified context collections, cameras and world.

## Ground wear

Start at the road and name the job. Where would a mason set down a slab,
turn a load or brace a block? Where would someone walk between the herb
racks and the mortar? Check what the stage, building and saved AST already
provide before placing cards. Leave the quieter edges grassy. A separately
placed patch is unnecessary where the existing wear already explains the work.

Each recipe declares a `GROUND` list of `Patch` instances with a unique
name and a reason. Use the existing `CSC_Level_1_Decals` geometry in its
original asset frame when it fits. For local wear use the TileBase assets
`CSC_ALL_Organic_Patch_S`, `CSC_ALL_Organic_Patch_M` and
`CSC_ALL_Organic_Patch_L`. Use `CSC_ALL_Curved_Path` when a route needs to
bend from the entrance to the main road. Align the visible dirt with both
endpoints. Its centre can be well away from the centre of the card.

`prepare_ground.py` reads the repo FGX files with the native CivNexus6
reader. Regenerate the fixture after an input hash changes. Without
`--ground`, the build prepares a fresh fixture in its output directory.
The Blender stage bypasses the old simulated yard in its copy of the grass
material. Review cards use the source UVs and packed decal alpha with
no second transparency mix. They approximate projection on flat ground.

Press **G** in the viewer to toggle wear at scale or on the standard plan.
Check the empty spaces between props and the edge where the path meets
the road. Look for an uninterrupted approach, plausible loading space
and distinct wear near the work. Compare the expanded view as well.
Remove or reposition any mark that suggests a blocked route or an unused
work area. Confirm the result with neighbours in the game at vanilla
maximum zoom. A geometry count or an alpha measurement cannot decide this.

The per-building `ground.json` records the intended asset and footprint,
with native placement proposals for an identity root. XY and angles in
the recipe are Blender units and degrees. The converted attachment uses
one tenth of the position, reversed Z in radians and uniform scale.
Resolve the actual parent and bone frame before applying any proposal.
Keep the preview cards out of CN6. Use the shared model or attach the
registered assets in the assembly and preserve any saved AE edits.

## Upper-floor comparison

For either recipe, add `--loft-study` to the build command above and use a
fresh output directory. Keep `--project` for the Herbalist. The default build
still produces the earlier version. The historical Stonecutter reproduction
uses its own maps and cannot be combined with this option.

The trial keeps the existing geometry and changes the roof and upper wall
maps with their UVs. The Herbalist has separate street and side treatments
and broader canvas stripes. Stonecutter roof UVs follow distance over the
bend. The short wall vent clears the lower roof. Compare the same neighbours
and ground wear in both versions before checking the openings up close.

Use the [reference browser](references/README.md) to add both builds.
The trial names include **Loft study** so both versions remain selectable.
The shelf keeps one current study per recipe, treatment and state. A new
trial of the same treatment replaces the displayed trial. Rebuild the
linked review if its study changes.

## Herbalist and Incense Bearer

Use `--herbalist-service --project` for current Herbalist work. This includes
the retained drying loft. The old no-flag build remains a reproduction control.
For a Shrine delivery, the same Herbalist geometry uses `Herbalist_B_2.png`
with lighter tiles and dark trim. Keep the existing normals and AO. The
standard material uses `Herbalist_B.png`. Both colour maps use samples from
the Apothecaries' icon at cell zero in the 256 atlas. The cart carries herbs
and incense along the Classical 02 road. Only the Service cart is flagged
`road_delivery`. Check the road contact, remaining route and all stationary
props in plan in addition to the reported alpha coverage.

The three terracotta pots use native meshes with CSC visibility tables in the
saved assembly, outside the procedural meshes. Preserve those placements in
both variants. See the [pilot notes](../../../docs/art/herbalist-assembly-pilot.md).
The individual Blender builds omit the attachment layer. Use the saved
assembly or in-game captures to review the whole scene.

The loft meets the lower wall at 66 × 60 units on either side of the
timber sill. `align_timber` turns UV1 on standalone oak and strapped
boards whose long axis runs up the panel. Beams already run along U.
Check the posts, window jambs, rack, table and cart with `check_model.py`
and a close corner view. The window frames and wheel spokes are painted.

`window_light.py` builds the shared 512² `CSC_ALL_E` from
the loft openings and maps the four loft walls onto its top-left 128² cell.
The upper strip holds the wide drying bay and the lower strip the divided
side window. Preserve the silhouettes of the bundles. Reserve the bottom-left
corner for dark UV3 islands. Add future cells to the same generator so
rebuilding this house preserves the other quarters' lights.

The next cell across holds the Apothecary's upper windows. Map the two
double-window walls and two single-window returns with `map_dispensary`
after UV2 packing and before remapping UV1 into the quarter atlas. Keep
the recessed shop, stock room, workbenches and Surgeon cart on the dark
reserve. Verify the Herbalist cell pixel for pixel when regenerating E.

The separate `recipes/herbalist_shell.py` recipe returns the open frame.
Place it at (18, −162) with 16° rotation, like the intact house. In the
CON+PIL model, retain the separate Scaffolding mesh from CSC_Level_1_S_CON+PIL
in its existing tile coordinates. The shell uses the corresponding hero paint
with baked UV2 and dark UV3. Keep the native scaffolding material separate.
The saved ASTs control smoke, scaffold visibility and separately sized debris.

### Herbalist state AO

The Herbalist occupies the top-left 512² quadrant of the 1024² Quarter
`CSC_Atlas_AO2_APOTHECARIES`. The intact house and shared Construction and
Pillaged shell use independent islands in that cell. Both paint variants
use this layout. Include all buried geometry. Keep props on the original
Quarter AO via `CSC_APOTHECARIES_Herbalist_Prop_Paint`. The first atlas bake
and its `Quarter_A.png` remain inputs for props, garden and delivery.

Run from the repository root. Start with matching quad studies and CN6
geometry in Working Files. A topology change requires a fresh matching
export first. These commands stage files outside the source folders.

```powershell
$q = "$HOME/Desktop/Working Files/3D Art/APOTHECARIES"
$o = "$HOME/Desktop/Codex/Herbalist-state-rebake"
$b = 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe'
$tools = 'project/tools/blender/csc_model'
& $b -b --factory-startup --python-exit-code 1 -P "$tools/herbalist_state_bake.py" -- "$q/Herbalist" "$o/bake"
python -B project/tools/art/pack_quarter_ao2.py "$o/bake/Herbalist_States_A.png" "$o/atlas" --quarter APOTHECARIES --cell 0
& $b -b --factory-startup --python-exit-code 1 -P "$tools/herbalist_state_masters.py" -- "$q/Herbalist" "$o/bake" "$o/atlas/CSC_Atlas_AO2_APOTHECARIES.png" "$o/masters"
```

Cycles uses local AO with a 20-unit distance, 5 px padding and 4 px
extension in the 1024² bake. The cell is reduced 2× in linear space.
Keep `Herbalist_States_A.png`, its `islands.json` renamed to
`Herbalist_States_islands.json`, and the AO2 preview PNG in the sibling
`Atlas` folder. Reopen the five staged blends from their permanent paths.
Transfer the matching CN6 pair to `_FINAL/CN6`, convert both using static
three-UV format 2, and verify against the existing GEO. Confirm the only
changed vertex field is UV2. Keep the scaffold unchanged. Check the
staged AO2 DDS/TEX, active material references and cache before cooking.
Run both [hero checks](../../art/heroes/README.md) with the cooked package.

### Herbalist yard in Construction and Pillaged

After the house and shell bake, run the yard pass before packing cell 0.
Use a staging copy of the Quarter with the matching `Herbalist/_FINAL/CN6`
and `Atlas` directories. Retain the house-only `Herbalist_States_A.png`
as `Herbalist_House_A.png` before promoting the first yard bake.

```powershell
& $b -b --factory-startup --python-exit-code 1 -P "$tools/herbalist_yard.py" -- "$q" "$o/yard"
python -B project/tools/art/pack_quarter_ao2.py "$o/yard/Herbalist_States_A.png" "$o/atlas" --quarter APOTHECARIES --cell 0
```

The script rebuilds the two yard groups from the original occupied rectangles
and clean house bake. Keep the resulting `Herbalist_States_islands.json`
alongside the combined bake. Preserve the shell and scaffold when exporting
the four-group CON+PIL model. Verify the alternate and standard ASTs select
`YardStock` with the scaffold during Construction and `RackBreakage` with
burn material during Pillaged. Both use the house paint. Existing terrain
debris stays attached. The yard groups stay hidden in Worked, Unworked and
Unbuilt. In Blender hide RackBreakage for Construction or hide YardStock
and Scaffolding for Pillaged.

### Apothecary state AO

The shop uses cell 1 (upper right). Use its current production CN6 files
with the corrected slate seams. The earlier study has different topology.
Keep the four exports together since Standing, Furnishings, Shell,
TerraceBreakage, the ground bench and Surgeon handcart share this cell.
The scaffold, barrel and cobbled apron use separate materials.

```powershell
$q = "$HOME/Desktop/Working Files/3D Art/APOTHECARIES"
$o = "$HOME/Desktop/Codex/Apothecary-state-rebake"
$b = 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe'
& $b -b --factory-startup --python-exit-code 1 -P project/tools/blender/csc_model/apothecary_state_bake.py -- "$q/Apothecary/_FINAL/CN6" "$o/bake"
python -B project/tools/art/pack_quarter_ao2.py "$o/bake/Apothecary_States_A.png" "$o/atlas" --quarter APOTHECARIES --cell 1
```

The baker uses UV1 panel seams for UV2 and unfolds the broken timber ends
where opposite faces share paint. Confirm 763 padded islands and 3,192
distinct triangle centres on the current meshes. Retain the bake and
`Apothecary_States_islands.json` in the Quarter Atlas directory. Convert
all four CN6 with static format 2, check GEO counts, update the matching
Blender masters and reopen them from Working Files. Preserve painted UV1,
emissive UV3, AST placements and sibling cells in each destination. Check
the cooked AO at the footings and repeat both native audits.

### Raised construction stock and pillage debris

After the shop and distillery base exports, stage both production shells with
`blender -b --factory-startup --python-exit-code 1 -P project/tools/blender/csc_model/platform_stock.py -- "<APOTHECARIES folder>" "<scratch folder>"`.
The generator keeps existing groups, replaces its own groups on repeated runs
and reuses the approved painted sheets. It welds scaffold corners that differ
only in unused UV channels. Check that the Pantry material still has no AO
or emission and that every triangle retains its positions, frame and UV1.

Merge only the new padded islands from each bake into the original 1024²
state map. The rectangles in `islands.json` start at the bottom left.
Include four pixels of baked margin. Preserve the rest of each atlas mip
and both untouched cells. Use the shop's box filter and the distillery's
Lanczos filter. Reopen the weighted masters and compare all three UV sets
against the converted FGX. Check the GEO counts and both saved ASTs.

Construction shows the shell, scaffold and `TerraceStock` or `HearthStock`
without burn. Pillaged shows the shell and `TerraceBreakage` or
`StillBreakage` with `DefaultBurnMaterial` on both. Check the shop steps
and doorway, and the two hearth heights, from above and from the game
camera. Keep the ground debris attachments in place.

## Authoring

- `recipes/` controls the silhouette, colours by tile, height, work stations,
  placement and service additions. Make a `Part` per assembly. Call
  `scene.place(part, name, xy, angle, expanded=True)` only for additions.
  Prefix the main building name with 01 for the height check. Use a distinct
  recipe for each occupation. Compare storeys with the Wind Mill house
  and Bakery. Aim for 35–39 units from threshold to floor break and another
  20–30 to the wall head. Check the footprint beside neighbours. Roof pitch,
  towers, chimneys and sails vary independently. Use uniform scale first
  and check separate entrances against native-size moving equipment.
- `architecture.py` supplies posts, beams, roof surfaces and octagonal tiers.
  Use `tier(..., planar=True)` on tapered walls with painted vertical posts.
  Projecting onto a common axis stops the lines bending across the two
  triangles of a face. Check at an angle from which the eave hides part of
  the wall. Keep the loft details simpler than the main feature below.
  The Herbalist uses two tall bays on a 28-unit wall. The Stonecutter uses
  a single shutter pair over the arch and a narrow opening at each end.
  `props.py` and `pottery.py` cover working parts, turned profiles and caps.
  A shared patch keeps the UV continuous. Split a patch for a hard boundary.
  The AO packer accepts disconnected rectangular grids with UV1 only.
  Freeform swept solids need their own unwrap before integration.
- `atlas.py` defines the common 4 × 4 layout. `paint.py` builds deterministic
  colour, height and normal maps. `botanical.py` replaces Herbalist swatches.
  Keep the seed and sequence stable when reproducing an existing recipe.
  Use the same shapes to place shadows in colour and actual relief in height.
  To add a recipe, register its name and palette, then implement `build(scene)`.
- `--project` replaces the Herbalist leaf tile's normal via an isolated Cycles
  selected-to-active bake. The sampled height surface has 181 × 181 points.
  The receiver is a single quad with a unique UV square. The same normal
  tile can then be reused on many boards. This path handles surface relief,
  not undercuts, arbitrary sculpt pairs or projecting onto overlapping UVs.
  `projection.json` records the axis check and outside-tile comparison.
- `occlusion.py` packs independent UV2 rectangles in a 1024² map with five
  pixels of margin on each side and a four-pixel bake extension. Preserve
  patch insertion order for equal dimensions. AO is local to each assembly.
  UV3 is a small neutral placeholder for non-emissive studies. The scene uses
  a 0.5 multiply for AO. This layout is provisional for prototype review.

## Checks and boundaries

```powershell
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$lib\check_profiles.py"
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$lib\check_model.py"
```

The second test builds both recipes twice without art files. It checks winding,
determinism, the height datum, and that two UV2 patches cannot claim one box.
Full runs reopen the saved files. `validation.json` records UV-split counts,
mesh and placement signatures, road alpha samples and intersections across
assemblies and neighbours. Check placement warnings visually. This is a static
surface check and cannot establish every internal join or moving clearance.
The 1,800–2,200 range is advisory. The Blender decoder runs without rig weights
and only measures geometry here. Packed study materials are not export bindings.

`--reference` requires matching geometry, UVs, assignments to states and
transforms, then checks rendered colour and maps. Colour, authoring height
and normal maps must match exactly. Other checked RGB images allow one code
value of mean absolute error per channel on average. Inspect maxima and
changed pixel counts in `comparison.json`. Use the same Blender version,
seed, platform and thread count for repeatable images. `manifest.json`
records source and output hashes and the runtime versions.

The viewer includes unlit colour and two neutral lights with normals on/off.
Check the material on the mesh before approving it. Native DDS conversion,
rigging, terrain pivots, state wiring, cooking and game review are separate.

## Blender profiles

Use these builders from Blender Python. They return unlinked Mesh data in the
coordinates supplied by the caller. Keep the pivot, collection, material and
placement with the assembly that owns the part. A review scene can then vary the
composition without changing a prop or overwriting an Asset Editor placement.

```python
from csc_model import profiles as p

leg = p.beam("Trestle", (0, 0, 0), (0, 10, 50), 4, 5, cut=.35, taper=.8)
strap = p.sweep("Strap", [(0, -6, 8), (0, -6, 1), (0, -5, 0), (0, 5, 0)],
                p.rectangle(2, .5), axis=(1, 0, 0))
```

- Use `loft` for irregular blocks or coping. Supply matching, simple loops in
  the same order, counterclockwise as seen looking back from the end. Use
  planar cap loops. Consecutive section centres must be distinct.
- Use `sweep` for a centred section along a polyline. Width factors scale both
  section dimensions. The initial axis sets the width direction. Allow enough
  bend radius for the section and inspect sharp turns for self-intersection.
- UV1 runs along the path in U and around the initial section in V. Caps use
  local planar coordinates. These islands overlap by design. Pack or remap
  them for production and check the exported vertex count separately.

From the repo root, with Blender 5.1 on PATH, run

```
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P project/tools/blender/csc_model/check_profiles.py
```

The check covers winding, manifold edges for solids, distance-based UVs, an open
sleeve, bends, a subdivided cap, roof patches, arches and invalid inputs. It does
not open or save a project.

## Architecture and painted detail

Use `panels.py` for broad, visible sheets such as roofs, facades and arch reveals.
Build a separate surface where an edge has real thickness. Each grid shares
vertices internally and starts a new UV island. Reuse an atlas tile across
islands for colour and relief. Lay out AO separately.

```python
from csc_model.panels import Panels, roof_courses

sheet = Panels(columns=4, rows=4, gutter=8.5/256)
front = roof_courses(100, 34, 45, 17, kick=2, sag=1.5, inset=5)
sheet.patch(front, 1)
sheet.patch([[(x, -y, z) for x, y, z in row] for row in front], 1, flip=True)
mesh = sheet.mesh("Roof slopes")
```

These are the two roof slopes only. Add gables, fascia and undersides where
exposed. See the [Pantry study](../../../docs/research/art/pantry-stonecutter.md)
for the measured examples and the scope of the Stonecutter trial.
