# Textile Workshop

## Shelter lantern

Both Workshop variants mount `CSC_TAILORS_Wall_Lantern` on the outward
face of the right front post beside the loom. The glass centre is
(−5.88, −76, 27.6) in Gallery 31 local coordinates. The plate sits on
the post at X −3.2. Keep the lantern and `DL_CSC_Tailor_Sales` together
on `DLBONE_CSC_Delivery` at AE yaw +22°. This replaces the passage light
and leaves the moving donkey and sled independent of the lantern.

## Service cart load, 27 December 2026

Keep the outer AE cart placement. The cart AST now has two Worked models.
`CSC_TAILORS_SailRollStack_Cart` carries the original prop material, UVs and
the cart-local pose. The two bottom rolls meet the boards at Z 8.9.
When rebuilding from the original loose stack, scale by 0.66 and translate
by (-2.305, 0.24, 8.3451182) in FGX units. Apply once. Never add a separate
canvas attachment. The parent and load share the cart terrain pivot.

## Gallery 31 • Loom and flax

The 27 December masters retain three dark ground-floor casements in both
states. The long wall at local X 38 carries two at Y ±14. The rear casement
is centred on the remaining wall beside the stair at X 15.5 and Y 30.
All three use the existing upper window painting with the plaster margin
trimmed to atlas pixels (410,161)–(486,223). Rebuild from the saved masters.

The two rear loft windows sit at local X 9 and 27.5, Y 29.18 and Z 49.
They share the six-pane surface painting. On `CSC_ALL_E` r004,
the rear bay at X 9 and the terrace use (5,132)–(123,188) in 512² pixels.
The dimmer bay beside the chimney at X 27.5 uses (5,196)–(123,252), with
its brighter panes on the opposite side. In Construction
and Pillaged both rear bays retain their timber surrounds with no glass or
light. Keep the three ground-floor windows unlit.

Henno angled the loom in AE. The three sheaves now have their own
`CSC_TAILORS_Textile_Workshop_Flax` attachment behind it. Two lean
against the plaster and one rests on the projecting post. Keep the two
saved AE layouts, including the Dockmaster cart and sail rack.

Use `Desktop/Working Files/3D Art/TAILORS/Textile Workshop/Gallery-31`.
All eight masters and models.json include the separate Loom (220 vertices)
and Flax (60). Rebuild with masters.py and copy placement.json into the
output before running native.py. Keep the current hero profile and AE edits.
Both original paintings and the retimed route are in this folder.
The one-time migration scripts split_flax.py and flax_asset.py expect
the original combined mesh and pre-split assemblies.

## Gallery 30 • Rotated Workshop

The active Workshop keeps the Gallery 29 design and the (17, −169, 0)
pivot. The local negative-X entrance now faces the road at a house yaw
of 68°. Both ASTs turn by +20° with their attached props, wear, chimney
and debris. The Dockmaster cart stays at (34, −252, 0). The Tailor 13
review uses the same road, crane and load transfer.

Use the weighted masters in Gallery-31. Keep placement.json next to models.json when
running native.py on a masters.py rebuild. It selects 68° for the shell
scaffolds and local probes. Use the existing AE files for placements and
the Gallery-31 maps for paint sources. The archived 48° recipes below
describe earlier work. The one-time turn_workshop.py migration expects
the pre-turn Gallery 29 export, an output directory and the saved before
folder containing the original profile and ASTs. turn_masters.py makes
the equivalent edit to four district-space meshes in Blender.

For the delivery run Blender with `route.py -- OUTPUT NEXUS_DIR`.
The active hero profile supplies the origin and the 20° change in yaw.
The optional legacy angle now checks that change. The sled and bale turn
together and ease back onto the shared lane before the storage transfer.
The exporter checks the pace of the decoded path in both directions.
Re-extract the native clip and use sample_route.py with the shared gait,
resolved base context and 2,041 samples per layout before checking contacts.

## Gallery 29 • Option 05 • 25 December 2026

The following older folders and trials were retired after consolidation into Gallery-31. The visible budgets are 1,981 Standard, 2,197 Service including the cart, 2,191 Construction including both Market scaffold bays and 1,713 Pillaged. Keep the saved shared barrel and both roof palettes. The icon and Strategic View inputs use Standard with the light roof.

To reproduce the one-time reduction from the saved Gallery 28 Standard models.json, run `python -B project/tools/art/textile/scan_visibility.py <G28-folder> <empty-folder>` with NumPy and Numba. Run compact.py with the same arguments. This step relies on the original mesh order. The scan tests each part independently from the horizon to overhead. The reduction keeps the entrance lining, trims buried faces, simplifies the dye vat and wheel rims and keeps two joists and one ridge cap in the stock. Rebuild the AO and weighted masters after a geometry change.

## Gallery 28 placement • Option 05 • 25 December 2026

Use Workshop-05.blend for each assembled view and the Standard Masters for export. The pivot moved to (17, −169, 0) at 48°. The front door now clears the road by 25.92 units and the stair corner by 13.71. The cart stays at (34, −252, 0). Run clearance.py on the resolved Base 02 context to compare both placements.

Use the master rebuild commands below. The default native.py export separates the five dyed lengths from the hall and maps a second copy onto the shared sailrack canvas. The saved ASTs show TerraceDyes on Standard and TerraceSails on Service. The spare 80 vertices remain hidden. Use native.py with --single only for the intermediate review.py save step before creating new masters. Keep both appearances on the same local geometry. The audit profile checks the two unlit finishes independently.

route.py uses the profile origin for both door crossings. Rebuild only CSC_TAILORS_Delivery.fgx when moving the entrance. Preserve the shared rig, gait, storage anchor, duration and transfer. Use the Delivery folder with sample_route.py, then inspect the four sweeps with context.py. The ears and load still brush existing vegetation farther along the road.

## Historical Gallery 27 • Option 05 • 24 December 2026

Henno selected the pitched roofs and inset stone stair with a timber handrail. Use the saved Workshop ASTs for placement and the [review record](../../../../memory/hero_reviews/CSC_TAILORS_Textile_Workshop.json) for outstanding checks. The two assemblies live in the Gallery-27-Standard and Gallery-27-Service folders under Desktop/Working Files/3D Art/TAILORS/Textile Workshop. Each Workshop-05.blend is a packed reconstruction for viewing, with one collection per state. Switch both render and viewport visibility. Use the individual standard Masters for export.

The hall and its yard moved by (+11.628,+13,0) from Gallery 26 to (25.628,−142,0) at 48°. The front-left stair corner at local (−38,28.45) now clears the nearest road by 14.17 model units, twice the previous 7.09. clearance.py uses the 50% alpha edge of the Base 02 road curves and excludes separate dirt patches. Both Worked chimney triggers use the small native smoke at scale 0.80. Keep the road cart and existing delivery clip fixed. The barrel rests against the interior return at local Y = 12. The two additional S patches mark the stair landing on the ground and the route between the loom and the cart. The standard rack uses Rugs. Its Service replacement uses the existing sail rack mesh at the same four feet, with a Workshop-only state wrapper. The cart holds the three rolls on a 28 × 19 bed at 1.24 scale. The dedicated copy of the old stack repairs the top roll’s normals. Preserve both donors.

### Rebuild

From the repository root, set $work to the permanent Standard folder, $round to an empty scratch location, $src to project/tools/art/textile and $blender to Blender 5.1.

```powershell
& $blender -b --factory-startup --python-exit-code 1 -P "$src/masters.py" -- "$work" "$round" rebuild
python -B "$src/native.py" "$round"
```

The seven weighted masters include two state meshes. native.py combines them with the shell and fits both scaffold bays from the Firaxis Pantry Market through `../market_scaffold.py`. The shell switches between WorkshopStock and WorkshopBreakage. The latter uses DefaultBurnMaterial. Only the occupied building lights up. Run canvas.py against a Service export folder with a Geometries subfolder to regenerate the corrected roll stack.

The design generator is inset.py. Register the original Workshop.png painting with register_paint.py, adding --service for the second roof palette. Bake the shared AO from bake/models.json using alchemist/bake.py and run companions.py. Keep the saved placements. reposition.py translates the saved AE placements in scratch using the chimney as a reference. stage_inset.py was the Gallery 26 migration only. stage.py and service.py are historical seeding tools. Do not replay them over AE work.

Run uv_audit.py, inspect_stage.py and check_stage.py for the staged pair. Run audit_hero.py and the strict Tailors Quarter check with the fresh CSC_Tilebases.blp. game.py with --stage2 uses the Wind Mill, Herbalist and Textile Workshop on the same plot with the standard ArtDefs. Its default mode uses an isolated visualizer override for the Service appearance and restores the installed files. That comparison cannot establish automatic Harbor activation.

## Historical Gallery 12, 24 December 2026

Henno approved the Gallery 02 composition from his first courtyard-house reference, then requested rear living quarters, both versions, a larger cart and in-game review. The previous Standard-only and game holds are lifted. [Brief](../../../docs/art/tailors-quarter-art.md) · [review record](../../../../memory/hero_reviews/CSC_TAILORS_Textile_Workshop.json)

The two public ASTs now resolve to the custom Workshop. Use the saved assemblies as placement authority. The four individually weighted masters under `Desktop/Working Files/3D Art/TAILORS/Textile Workshop/Gallery-12-Standard/Masters` are shared. The Service directory contains the second paint, cart, canvas and assembled model. Keep the separately pivoted loom and dye rack on Standard paint. The shared kit retained its original materials, with B redirected to the preserved `_old` sheets. The shared window sheet gains the reserved cell at (0,128)–(128,256).

### Reproduce a native export

From the repository root, set `$src` to `project/tools/art/textile`, `$work` to the permanent Standard directory and `$round` to a new export directory. Use Blender 5.1 with the local Civ tools.

```powershell
& $blender -b --factory-startup --python-exit-code 1 -P "$src/masters.py" -- "$work" "$round" rebuild
python -B "$src/native.py" "$round"
```

This reopens the four saved masters and verifies weights, split counts, triangle corners and three UV layers. Use the Blender-decoded tangents in the rebuilt CN6 and FGX. Earlier direct-generator exports had incorrect parity on some mirrored islands. Use the saved ASTs for assembly. `stage.py` and `service.py` are one-time seeding tools. Never replay them over AE edits. To reproduce the painted B map, copy the corresponding Source folder to a new directory and run `register_paint.py <directory>`, adding `--service` only for the alternate. Both use the same ImageGen painting. The registered panels sample the two archived kit palettes.

For the 68-second delivery run Blender in background with `-P "$src/route.py" -- <new-output> <CivNexus6-directory>`. The original common delivery is the rig and motion donor. Only the Tailors AST uses the new clip. Check extracted Cargo and DonkeyPath transforms before resampling the stock body and load in context. The first and last bends are specific to the entrance. The base anchors differ by up to 0.39 model units. Run `sample_route.py <Delivery> <resolved-context/bases.json> <out>` before context.py for the four layout sweeps. The preserved motion.npz is the shared donkey mesh and gait at 30 Hz.

Run `audit_quarter_bases.py --quarter TAILORS --strict --pantry <Civ6/pantry> --blp <package>` and `audit_hero.py CSC_TAILORS_Textile_Workshop --out <new-directory> --blp <package>`. See the Gallery-12 evidence directory in Desktop/Codex/CSC-Textile-Research-20261224. The optional game.py capture uses the native visualizer in its own session. Use a fresh output folder and the BLP under Landmarks alongside the same cook’s SHARED_DATA directory. Verify both together. It temporarily assigns a Tailor-only preview set to the Service appearance and restores the installed files. It cannot certify Service activation.

## Historical studies

**Gallery-07 is the Standard paint candidate.** Follow [painted textures only](../heroes/workflow.md#painted-textures-only). Gallery-03 procedural artwork remains disqualified. Gallery-06 restored the separate CSC_TAILORS_Rugs attachment in the old Standard's saved pose, including its Worked visibility and original material. Preserve that placement alongside the bespoke dye rail.

The working directory is `Desktop/Working Files/3D Art/TAILORS/Textile Workshop/Gallery-11-Standard`. Review captures live in `Desktop/Codex/CSC-Textile-Research-20261224/Gallery-11`. See HANDOFF.md there. Use the four Masters files with their sibling maps directory for editing. Textile-Workshop-11.blend packs the custom meshes. The staged AST adds the reused props and ground wear.

### Gallery-11 rear and side views

Henno asked to fill the upstairs space for views from other angles. The five rails now carry 17 lengths, ten yellow and seven green. Keep the six nearest the entrance in their previous positions. The other eleven occupy the middle and far ends, with a passage across all five rails. The hems and distances from the rear posts vary. All four rear openings show cloth. The usual Quarter view still shows the original four lengths.

The new lengths reuse the painted yarn bands and add 88 split vertices. The intact model now has 1,875 vertices and totals 2,399 with the loom and dye rack. The shell still uses 1,665. Run loft_check.py against the native export to check the hang points and six sightlines. Run study.py in angles mode for the other five views. Its optional before mode expects Gallery-10 alongside the new folder. Compare angles-comparison.png and the roof-off angles-plan.png with the previous version on the left.

### Gallery-10 drying rows

Use saffron yellow like the outside cloth, varied with green as Henno requested. Four of the six lengths are yellow. The two green ones sit on either side of the chimney, one visible in each bay. Only the interior lengths use the three retinted bands of painted yarn. Keep their unpatterned weave and leave the patterned exterior lengths alone.

Henno liked the inward orientation of Gallery-09 and asked for more rows. The five parallel rails now carry six plain lengths. The original two rows remain in place. The three additions are staggered in height and distance from the outer posts. Leave the gap around the chimney. Four rows show from the Quarter angle. The loft camera also produces a review-only cutaway showing the interior arrangement. The custom building has 1,787 split vertices, or 2,311 with the loom and dye rack. The shell still uses 1,665.

### Gallery-09 interior cloth

The patterned cloth outside stays in place. Two rods run into the loft, perpendicular to the open west bays. Three lengths sample plain bands of the existing painted yarn, retinted for shadow. Leave the openings and timber frame clear. Henno wants glimpses of colour through the supports. Run loft_check.py in background Blender with `-- <out>` to check contact below the rails and sample sightlines from the Quarter camera. Use study.py in loft mode for the normal angle and an oblique detail. The most distant length is occluded from the Quarter camera. The two rails and three double-sided lengths add 44 split vertices to the intact mesh. The shell is unchanged.

### Gallery-08 model review

The saffron, red and green lengths turn over rods between the loft posts. The two CSC_TAILORS_Basket instances use the existing cotton prop and its Worked visibility beside the inbound bale. The brick chimney continues through the receiving room to a stone plinth at the same depth as the foundation. The shell keeps the same support. Run study.py in flue mode to inspect the isolated stack.

Keep both rails of the lattice on all eight faces per state. The outer and inner lengths share the same horizontal scale. The full vertical band runs from 225 to 255 in the 512 cell. The native audit checks this on both meshes. The revised Worked building has 1,689 split vertices, the loom 328, the dye rack 196 and the separate shell 1,665.

The Apothecary's [painted hall study](../heroes/CSC_APOTHECARIES_Apothecary.md#painted-hall-study) combines dedicated elevations with shared materials. The Workshop's two long walls currently reuse the top 43 pixels of the same 120-pixel plaster interior, including their inner faces. If adding location-specific wear, reserve a separate strip for the loom-facing exterior before painting. Preserve alignment on surviving walls in the shell.

### Gallery-07 paint

Henno requested a fresh painting to replace the assembled swatches. ImageGen repainted the whole Standard sheet against the previous B layout. Source/Workshop.png holds one original with 22 dedicated regions. Register each once using its measured borders. Preserve the kit purples, horizontal grain, single cap row and distinct patterns for the loom, hanging rug and cloth in the vat. Use edge padding for the parts of rectangular cells outside the mapped faces. Keep the hanging rug continuous at both hard edges over the rail. The native audit checks the four pairs of coincident UV corners. The window mask follows the new painting's six panes over the central two thirds of the panel.

### Gallery-05 UV review

Each new surface uses the same Standard B cell. The upper roof and shelter use a single horizontal row of ridge caps. Each cap wraps across both sides and the top with the seam underneath. Hip segments share an along-slope coordinate so a bend does not restart the pattern. Long beams and posts use separate registrations of the original painted wood. Ends occupy their own patches. The named timber contact over the west opening now samples the long strip. Keep the extra contact test in audit.py when promoting the paired profile.

Run `python -B project/tools/art/textile/uv_audit.py <out> <report.json>` on native.json and Source/registration.json after conversion. For every triangle the script compares the largest and smallest singular values of the physical-to-UV transform. A ratio of 1 is isotropic. Ratios above 2 flag areas to inspect. This ratio alone cannot detect an incorrect crop, reversed grain, dissimilar source scale or an intentional mirror. Check the course direction, grain, ridge wrap, per-chart folds, UV2 overlaps and active UV3 separately. Inspect the painted surfaces at multiple angles. Intentional UV1 reuse and dark UV3 reserves are separate from the packed AO islands.

The old candidate had 1,228 of 2,778 triangles above 2 on UV1. The revised 2,687 triangles include no such outliers. The largest ratio is 1.87 on the chimney rim. The long wall tie, window sill and foundation probes follow their revised paint coordinates. The building, loom and dye rack now cost 1,593, 328 and 196 split vertices. The damaged shell uses 1,629. The original estimates below predate these changes.

### Earlier isolated Standard workflow

Use the repository root, an empty external output directory and Blender 5.1 in background mode. Copy the Gallery-07 Workshop.png to its Source directory. The registration recipe checks its hash and samples the original Standard roof colours from the live kit. After any live swap use the archived kit palette as the reference.

1. Run `workshop.py`, `native.py`, then `register_paint.py` with the output directory as the sole argument. Invoke Blender with `-b --factory-startup --python-exit-code 1 -P project/tools/art/textile/review.py -- <out> paint`. Inspect the B-only render beside the Firaxis references and at Quarter scale before proceeding.
2. Run the sibling Alchemist `bake.py` in background Blender with `-- <out>/bake`. Run `companions.py <out>` for technical maps, named checks profile, layered ORA and SVG retint selections. Inspect all registered seams when the originals change.
3. Run `stage.py <out>` once in the new directory, `inspect_stage.py <out>` and `audit.py <out> --ao`. The stage is a disposable seed from donor ASTs. Never rerun it on a manually edited assembly. Check the DDS cell against the full named B/N/G profile, including glossy dye against timber and tile against stone.
4. Run Blender as above with `review.py -- <out> save`, `masters.py -- <out> masters`, then `study.py -- <out> states` and `study.py -- <out> lights`. The masters use static weights and external maps. Use `masters.py -- <out> verify` to validate reopened masters and compare triangle positions plus three UV channels to models.json. The Blender decoder recalculates tangent frames. The original CN6 stream remains authoritative for this trial.
5. The optional context camera script takes the output directory and a layout number 2 to 5. It also needs the Tailors native base fixture under context (bases.json, hex.json, the four-layout full.py review worker and its extracted geometry), plus sampled poses3 to poses5 for the motion check. Rebuild local fixtures before repeating those comparisons. Keep the donor assets outside the editable files.

The isolated `profile.json` targets the replacement geometry. Register the paired profile with the main hero auditor when both replacements are staged. The public names still select the kit.

## Allocation before modelling

Design for the first 512-square cell of a future 1024-square Quarter sheet. Coordinates below are pixels measured from the top left. Reserve four pixels inside each edge for bleed. Use separate AO charts with two pixels on each side per 512 cell and leave unrelated emissive cells untouched.

| Subject | Geometry and paint | Planned split vertices |
|---|---|---:|
| Receiving room | Buried perimeter, portal, returns, real soffit, jambs and stone threshold. Both 76-unit sides and the rear reuse 128-square plaster and 128-square coursed foundation. Paint flush details. | 280 |
| Loft and lower portico | Open bays, posts, pinned cross beams, boarded floor and visible lining. Share a 128-square longitudinal wood strip, a patterned fascia and window panels. | 480 |
| Hips | Two swept roofs, separate hips and crests, end fans, chimney stack and dark flue. Reserve 256 × 144 for the slope at about three pixels per unit, with aligned pantiles and normal relief. | 500 |
| Loom and pots | A tilted loom with separated warp, woven cloth, a red shuttle and flax. The madder bath shares the rack pivot. Group the close equipment around the loom foot. Reserve distinct ceramic, dye and woven swatches. | 590 |
| Tenter and loose items | Independent ground pivot for the dye rack, immersed cloth, bath, paddle and root box. Reuse DIS_COM_Crate, CSC_ALL_Textile_Bale and CSC_ALL_Workbench_Narrow as attachments where they fit. | 190 |

Use the same architectural recipe for the exposed shell. Keep surviving supports in place. Drop missing roof sections and their equipment, expose supported rafters, keep the portal open and extinguish room light. Count each visible state separately. The Standard study uses an open entrance for the delivery, with no animated door assumed. The selected image's rack is separate from the district rugs.
