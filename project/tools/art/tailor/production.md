# Tailor 19 • Standard and Sacristan

The current editable masters are in Working Files/3D Art/TAILORS/Tailor/Pair-19.
The live ASTs own the yard. Keep the two saved Orders crate poses and scales
(0.50 Standard and 0.44 beside the Sacristan's cotton basket). Both versions
have the same permanent half-scale oval table as a stool, the Fitting-18
armless dress form, workbench, cloth and kiosk. The revised kiosk pivot is
(−72.1938, −92.07502, 0). The 26B icon and Strategic View composition omits
the kiosk, rotates the house 15° counterclockwise and halves the distance
from the wall to the table, cutting cloth, dress form and stool for 2D only.

Six casements use the existing Shop.png painting on the wall itself.
Three upstairs windows on the west, east and rear share the amber mask
and map spill onto the plaster. All three ground-floor windows stay dark.
The sales casement sits beside the shelf at local X 42.5 and Z 18.75.
Keep its two faces aligned on Y 16 and 19. In Construction and Pillaged
the six windows are shuttered and the projecting front bay stays open.
The walls retain their original AO coordinates across the flush inserts.
Each painted face adds eight native vertices per shell with no new material.

Both shells use the smaller stone courses from Tailor-stone-24. The main
walls use about 4.34 atlas pixels per unit horizontally and 4.11 vertically.
At local X −59 the west wall meets the gable at Z 34. Above Z 36 the gable
uses another upright section of the painting. A faint edge remains close up.
Check the west elevation with culling on. Pair-19/verify.py checks ten joins
and the orientation of the upper courses against the native readback.

The stone seams add 84 vertices per shell. The native audit flags nine
triangles below half an AO texel on each shell. They subdivide four existing
triangles. Comparing every new face to its original triangle showed less
than 0.001 texel of UV2 drift. Keep the existing AO bake. See
`Review/Tailor-stone-lantern-25/ao-proof.json` under the Tailors art folder.

The standing house costs 2,025 vertices. With fitting, cutting cloth,
kiosk and paving, Standard costs 2,463 and Sacristan costs 2,647 including
the 184-vertex cart. Preserve the independent kiosk and cart terrain pivots.
Construction costs 2,296 and Pillaged costs 1,766. The advisory limit is
2,200. Shared props, including the door lantern, are separate.

The lantern mounts on the beam above the front door. `DLBONE_CSC_Tailor_Sales`
carries the 128-vertex, 64-triangle `CSC_TAILORS_Wall_Lantern` and the night
point light at intensity 2.00 and radius 7.00. Its centre is
(−6.5, −22.3, 29.165) in local coordinates. The plate sits at Z 37 on the
beam at Y −19.9. The unlit kiosk remains a separate 254-vertex prop.

The plum sample hangs from the fixed brass pin at local (33, −21.18).
Its sleeve line runs at +20° from local X, a 30° turn toward the counter
from the original −10°. Both versions share this mesh. The counter
sightline in the hero profile follows the same spot on the turned sleeve.

Rebuild from a copy of Pair-19 using Blender on masters.py with
`-- OUT OUT/export rebuild`, then host Python on `native.py OUT/export`.
Keep site.json in OUT. Use a fresh export folder. Run the accompanying
verify.py from the repository root to check all seven painted faces,
the alternate shutter UVs, the dark reserve, wall spill and atlas samples.
The house and CON+PIL are the changed native models. Keep the current
apron, assembly, other FGXs and painted atlases when updating them.
See `Desktop/Working Files/3D Art/TAILORS/Review/Tailor19` for the matched game captures.
Pair-19 includes the original paintings and Apron layout. The current
Tailor apron and Fashion House path use the shared geometry from
`3D Art/Quarters/CSC_ALL_Decals-02` with the latest shared atlas.

The fitting stand keeps its original UV2 allocation. Pair-19 uses an
isolated bake for its armless torso and tripod. To reproduce it from
the project root, run the saved bake_check.py with host Python, run
Blender on ../alchemist/bake.py with `-- OUT/bake`, then run
`bake_check.py verify`. The saved patch_ao.py documents the five
rectangles and padding for that revision. It writes the production AO
sheet and guards against intervening atlas edits. For new revisions,
stage the change against the latest donor and verify all neighbouring
cells at every addressable mip before replacing the DDS.

## Earlier Tailor 16 with apron 17

The active court uses [CSC_ALL_Decals](../aprons/README.md) slot 3.
The historical recipe below supplies the fan layout. Run the shared apron
builder last to restore atlas UVs and the material binding. Preserve current
Asset Editor placements when merging the result.

Henno selected 14D and requested a richer finish at approximately ten percent
above the first lean export. The saved house faces 15° at (−160, −37, 0).
Keep the left dormer, lit front oriel, plain turned wood finials, gable hex,
short awning, broad chimney and the cut of each wing. The lit bay has two
45° returns and a violet flower box with a gold lip. The double-sided hex
hangs from a bracket turned 45° toward the kiosk. Keep the gable badge.
Both kiosks share one mesh with a turned wooden finial. Standard sells folded
cloth under violet tiles. Sacristan uses the alternate vestment painting
and adds the loaded cart. Keep the two kiosk ASTs on the same AE pivot.
The kiosk occupies the wedge beside the shop at (−73.1632, −94.4837, 0),
yaw −17°. The parked cart remains at (−100, −72, 0), yaw 42°.
The smoke socket sits inside the mouth at 92.15 with the small effect at 0.56.

The wing-finial revision seats one plain turned wooden ornament at each
exposed extension peak, at 70% of the front finial size. Their positions
follow the actual outer tile rows. Both appearances use the same standing
mesh. The interrupted roof in Construction and Pillaged omits the finials.

The main ridge uses a smooth eight-segment half-round section and short skirts.
Four UV runs give 16 painted tile joints. Keep the low sweep along the ridge.
The normal map takes its relief from the painted collars. The same source
repeats across the wing and dormer caps. Keep the timber rakes above the last
row of tiles. The broken roof exposes three-unit wall returns, a lined window,
a plate beneath the east slope and solid ends on the cut trim. Check the
diagonal view through the west roof toward the east wall for daylight leaks.

The custom counts including paving are 2,285 Standard, 2,469 Sacristan,
2,156 Construction and 1,626 Pillaged. Reusable attachments are counted
separately. Both share the 1,885-vertex house and 254-vertex kiosk. The
Service adds a 184-vertex cart. Both exceed the 2,200 review threshold.
Apron 17 keeps a complete circle outside each of the store, entrance and
counter. Five underlying copies follow the road. Four close the gaps against
the walls and turn the corners. The single decal uses 48 vertices. Keep the
original alpha, height range and draw order. Check the narrow grass verge
in game, especially at the cart and on slopes.

## Historical rebuild before Pair 19

These iterations have been retired. Use the Pair 19 rebuild above.

Work in a copy of Working Files/3D Art/TAILORS/Tailor/Pair-16.
For the current apron, overlay site.json and court.json from the sibling
Apron-17 directory before exporting. Use its packed district scenes for review.
Pair-16 on its own retains the five-circle layout.
Pair-15-Wing-Finials preserves the square bay and the cloth over the sill.
Pair-15 preserves the version seen in the earlier game captures. Preserve the
current AE assets, their placements and the independent _old files. Use
the saved Masters for further Blender edits. The packed scenes are for
inspection. Keep maps next to Masters and use an empty export folder.

1. For a fresh mesh build only, keep the eight original ImageGen
   paintings, maps including B_source and B_2, Service, Materials, Textures,
   site controls and scaffolds. The foliage uses the painted flower strip
   from Foliage_Generated.png in the unused beam cell. Both variants reuse
   the original cobble painting and its 90–99 height range.
   Run host Python on pair15.py OUT --paint --fan-apron to rebuild the pair and court.json,
   Blender on ../alchemist/bake.py -- OUT/bake, host Python on finish.py OUT,
   then Blender on review.py -- OUT save and masters.py -- OUT create.
   This step recreates the masters and would overwrite manual mesh edits.
2. Run Blender on masters.py -- OUT OUT/export rebuild. Copy court.json to
   OUT/export. Run host Python on native.py OUT/export and copy native.json
   and scaffold.json back to OUT. Keep site.json for the revised probes.
3. Run check_standard.py OUT then pair.py OUT. Compare the staged results
   with the project, retaining the current AE attachments. Register the
   Kiosk and Kiosk_2 assets in Tilebases and ModBuddy. Reopen the Service
   scene with review.py -- OUT save-service. Rerun both native audits after
   cooking. Use the actual saved ASTs for later 2D assets.
4. Use preview.py BLP NEW_OUTPUT --workshop for a forced comparison as
   documented below. Confirm the loaded BLP hash and check restoration.

## Earlier Tailor 13 • Standard and Sacristan

The project uses the approved 12B house with curved wings, a plaster shop,
the smaller tool panel and five overlapping cobble circles. Its district
pivot is (−160, −37, 0), yaw 15°. The Workshop turns to 68°. Keep both
independently pivoted carts on the road. The Tailor cart is at (−100, −72, 0).
The small tree at attachment 21 has moved by (12, 4, 0) on layouts 03–06
and their delivery-free versions.

Work in a copy of Working Files/3D Art/TAILORS/Tailor/Pair-13. Preserve
the current AE assemblies when updating assets. For a geometry rebuild,
run Blender with `masters.py -- OUT OUT/export rebuild`, run
`court13.py OUT` in host Python and copy court.json to OUT/export.
Run `native.py OUT/export`. Copy native.json and scaffold.json back to OUT,
then run `check_standard.py OUT`. Keep site.json with these files. It selects
the revised probes, scaffold bearings and staging transforms. The paired
staging recipe is `pair.py OUT`. Compare placements to AE before using it.
Do not run the original archive migration again.

To reproduce the modelling pass from the seven ImageGen paintings, run
`pair13.py OUT --paint`, `pair13.py OUT`, `court13.py OUT`, the shared
Alchemist bake with `-- OUT/bake` in Blender and `finish.py OUT`. Use the
same registered palette for the two appearances. Each pitch is unrolled
at 158 model units per UV within the hero cell. The native custom counts
including the court are 1,926 Standard, 2,170 Sacristan, 2,196 Construction
and 1,666 Pillaged. Shared attachments are counted separately.

The five projection cards reuse one painting and one height map. Check
linear height over opaque pixels. The first 42–205 range caused heavy black
joints at game zoom. The revised 90–99 matches the Apothecary and Alchemist.
Check the opacity masks at all eleven levels. The approved output for the
game comes from the working project, including its material and stream files.

`preview.py BLP NEW_OUTPUT --workshop` uses temporary installed ArtDef
selectors for the same-plot comparison. The first pair keeps the same
Workshop. The two bonus shots use the Modern era selector to force the
Dockmaster and Sacristan together. These views cannot verify real Temple
or Harbour eligibility. Review the restoration records after each session.

## Earlier Tailor 08 • Standard and Sacristan

The Standard is the approved 07 silhouette and 12-step stair with a 28-unit
run. The Service retains the work yard, shifts the roof tiles to pale violet
and the trim to dark plum, and dresses the shop garment in gold embroidery.
A short handcart at (−120, −92, 0), yaw 42°, carries the matching folded
vestment and tied linen on the road. Both packages and the wheels share its
terrain pivot. The shirt, parcel tops and gold trim use Sacristan.png, painted
in ImageGen against the Standard garment source. The garment keeps the same
shape in both versions. A new light source or a different building is unnecessary.

## Editable sources

The packed Tailor-08 and Tailor-08-Service scenes are for inspection. Edit the
seven files in Masters for geometry. Keep maps at the same relative location.
Source/Standard.ora and Service/Source/Standard.ora are the layered paintings for
the two cells. The first is Standard and the second is Sacristan. The only
different map at runtime is B. AO2, N, G, M and the shared window E are common.
The raw painted PNGs and SVG retint regions live alongside the layered files.
The paired ASTs in publish preserve the original cobble mesh. Trust the AE
assemblies in the project for any subsequent placement changes.

Use project/tools/art/tailor from the solution root with an external output
directory. To re-export edited weighted sources, run Blender 5.1 in background
with masters.py followed by -- OUT OUT/export rebuild and run host Python
native.py OUT/export. These steps do not need the loose reference scene.
Copy native.json and scaffold.json back from export. Run check_standard.py OUT
to stage the technical maps and audit the decoded geometry. Run pair.py OUT
to stage both ASTs, materials, XLP and geometry. Review any newer AE edits
before transferring selected changes. The first swap used promote.py once.
It deliberately refuses to replace an archive. Do not reapply it on rebuild.

To regenerate the meshes from the original paintings and model recipe, run paint.py OUT, sacristan.py OUT and model.py OUT
--paired. Run ../alchemist/bake.py in Blender with -- OUT/bake and finish.py
OUT in host Python. Follow production.md for rebuilding the inspection
inputs. Use prepare.py --paired to refresh neighbours. To reproduce the site
renders point review.py at an assembled subdirectory containing bases.json,
hex.json and sampled delivery poses for 03, 05 and 06. Use the corresponding
two-digit layout as the last argument. The base kit files were preserved
with _old suffixes. The before directory contains byte-for-byte copies of
the replaced active files, including the original atlas cells.

## Verification scope

The production cook used the Windows SDK on main at feeebcf7 with workspace
changes. Both exported variants passed audit_hero.py and the strict Tailors
audit against the cooked Tilebases BLP. The custom vertex budgets are 1952
and 2196 for Worked, 2088 under Construction, and 1540 for Pillaged.
The cart contributes 244. The complete Worked totals including shared assets
are 2643 and 2887. The package controls and saved master checks are in Review.

The visualizer script supplies the alternate through a temporary installed
Fashion House slot, leaving the same Workshop, road and delivery in place.
It restores the installed files when finished. Do not use this visual
comparison as evidence of Temple-driven switching. The actual art definition
uses CSC_TAILORS_STAGE_3_EFFECT_FAITH_ACTIVE. A real city gaining, losing and
regaining eligibility, repair gameplay, slope and river testing remain separate.

## Earlier Standard 06 allocation and staging notes

Carry the silhouette and site of 05 forward. At play scale read the cutting
yard, fitting stand and shop as one tailor's business. The sign is a
point-up hexagon. Preserve the stair's daylight gaps and the oriel's depth.

## Allocation before painting

Use the upper-right 512 square in the Tailors 1024 atlas. Allow four
pixels of replicated gutter on every side of each island. Aim for 3 to 5
pixels per district unit on elevations, more on small illustrative details.
Reuse stone and tile panels across elevations at consistent density. Keep
the original violet tile painting and painted wood, limewash and rubble.

| Area | Model | Painted detail | Provisional split vertices |
|---|---|---|---:|
| Ground and shop | deep perimeter, sewing opening, sill, inside faces, L counter and corner posts | door leaves and straps, shutters, counter panels, stock | 410 |
| Loft | floor, oriel, gable, projecting sills, flue | casements, mullions, infill, flush timber | 350 |
| Roofs | three split pitches, ridges and lined eaves | courses, grain, trim | 240 |
| Stair | separate treads, stringers, top rails and landing | board edges, joints and wear | 390 |
| Shop and yard | hex prism, garment profiles, fitting stand, cloth over table edge | shears, braid, fasteners, hems, pin cushion | 510 |

Keep the cobbles and saved base props in AE. Keep the wide table, barrel,
crate and cotton basket as shared attachments. Bake the cutting cloth into
its own local mesh at the table pivot. The dress stand has its own ground
pivot. The sign, stock and hung clothes travel with the house. Recheck
contacts on terrain. Leave Service and paired registration for the paired
review. Preserve the kit under _old at the eventual swap.

## Standard 07 • steeper stair

The landing stays at 37. The foot moves from local Y −62 to −54 with
12 rises over a 28-unit run. Pitch is 52.6 degrees using the first step
datum. The point-up hex is a prism with painted gold shears on both faces.
Its iron arm projects past the eave. The fitting stand and the cutting cloth
have independent origins. Keep the table and cutting cloth at the same
pivot when assembling in AE. See placements.json for the native positions.

The standing building is 1,814 split vertices. Add 92 for the fitting
stand and 46 for the cutting cloth. Shared attachments are additional.
The shell is 1,426. Construction adds 588 scaffold and 74 supply vertices.
Pillaged adds 114 for fallen wood and tile. Burn, rubble decals, wear and
smoke still require assembly and game review.

### Rebuild

Use the repository root as the current directory and a fresh output folder.
The recipe reads the five original paintings from Source. Keep those, the
layered Standard.ora and the retint paths. Rebuilds of the editable masters
use the relative maps directory. The assembly and site previews also need the
05 reference job described in README.md, its hex and pose samples, and a
lossless PNG decode of the Pantry Pillage_Construction_01_B DDS as scaffolds.png.
The packed Tailor-07.blend can be opened independently.
Use host Python unless Blender is specified. Give Blender the indicated
arguments after its double dash.

1. Run paint.py OUT and model.py OUT. Run review.py OUT paint in Blender to check B.
2. Run ../alchemist/bake.py OUT/bake in Blender, then finish.py OUT.
3. Run native.py OUT to fit scaffold frames. Run review.py OUT save followed by
   masters.py OUT create in Blender. This creates new files. Do not run create
   over edited masters.
4. To reproduce the native geometry directly from the saved masters run
   masters.py OUT OUT/export rebuild in Blender, then native.py OUT/export.
   Copy export/native.json and export/scaffold.json into OUT. Keep the actual
   FGX and GEO files in export/Geometries. Run check_standard.py OUT against
   the readback. This stages only Standard DDS and TEX. It checks roof scale,
   grain, retained surfaces, openings, inside faces, building AO, window spill,
   Firaxis calibration and named paint regions. The shared mip tail is averaged
   only where the individual cells no longer fit.
5. For native previews run review.py OUT with each of states, corners, 03, 05
   and relief in Blender. The model comes from FGX readback. Materials use
   uncompressed cell previews. The cobbles are the saved Stage 3 mesh.
   The studio and Pantry Hex stay outside exports.

The staged Standard used profile.json. For the production pair use
[the registered profile](../heroes/CSC_TAILORS_Tailor.json), including the
Service and debris checks.

