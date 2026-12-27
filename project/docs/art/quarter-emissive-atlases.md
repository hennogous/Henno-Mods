# Quarter emissive atlases and reusable interiors

## Worked night lighting, 27 December 2026

The full historical Bakers have six positive point lights. Tailors and
Apothecaries each have five. The two storage points illuminate the loft and the ground-floor
arch. Keep the second point downstairs when editing the crane. The loading
bay light stays fixed while the donkey moves. Each building's WORKED_A
timeline owns its own points, including on Service variants. Leave the
existing smoke, sails, delivery animations and Pillaged effects intact.

| Asset | In-game placement | Radius | Intensity |
|---|---|---:|---:|
| DL_CSC_Bakers_Loft | All three L storage lofts | 3.20 | 2.20 |
| DL_CSC_Storage_Entry | All three L storage arches | 3.05 | 2.70 |
| DL_CSC_Delivery | Inside the Wind Mill, Textile Workshop and Herbalist loading bays | 3.05 | 3.05 |
| DL_CSC_Bakery_Awning | Bread display at the road edge of the awning | 3.55 | 1.85 |
| DL_CSC_Cafe_Pergola | Extension booths | 3.72 | 4.10 |
| DL_CSC_Cafe_Coffee | Coffee can under the right shelter | 2.65 | 1.95 |
| DL_CSC_Tailor_Sales | Right outdoor counter | 3.05 | 2.40 |
| DL_CSC_Fashion_Sales | Front left outdoor counter | 2.85 | 2.25 |
| DL_CSC_Dispensary | Apothecary counter | 3.10 | 2.35 |
| DL_CSC_Herbalist_Awning | Baskets under the striped canopy | 3.875 | 2.9375 |

Use the AE radius values above with Night, light map weighting, attenuation
2.5 and RGB (255, 161, 67). These lights shine through walls. Check the
road, opposite walls and roof after any placement change. The ASTs hold
the exact attachment offsets. Cook both CSC_Lights and CSC_Tilebases.
Include the shared texture payload when the atlas changes.

The Bakery roof chimney and the Café's right chimney use the small chimney
smoke effect on WORKED_A, with attachment scale 0.68. Keep the Bakery's
outdoor oven smoke separate. The loading points sit 0.66 AE units deeper
than the first permanent setup along each doorway's inward direction.

Keep the Bakery's ground-floor glazing and the eight double-sided Café
extension panes on black UV3 at (0.0625, 0.9375) when re-exporting.
Preserve the painted upper windows, oven and Café street arches. The
Alchemist's two large receivers use the [liquid gradients](../../tools/art/alchemist/README.md)
on UV3. A point inside the glass mostly lit the stand and wall.

## Shared building windows, 26 December 2026

Both roof colours and both eras of the Bakers' buildings use the 512²
`CSC_ALL_E` sheet. The live bindings are `CSC_BAKERS_E` and
`CSC_BAKERS_E_2`. The parked Modern materials `CSC_BAKERS_Modern` and
`CSC_BAKERS_Modern_2` retain the same sheet.
Keep E on UV3. On 27 December the historical Bakery oven moved to the same
sheet. Its old 256 by 256 light occupies the lower right of the shared sheet.
The migration applied `(0.5 + 0.5*u, 0.5 + 0.5*v)` once to the oven UV3 in
the FGX and the revision 17 Blender and CN6 masters. All 2,465 sampled texels
including padding matched. Leave the other UV channels and AE placements intact.

Enable emission on `CSC_ALL_Props_01` only for `CSC_Fixed_BAKERS_Oven_v2_01_0`
in Worked on both Bakery variants. Other props have UV3 coordinates that can
sample lit windows. Leave their emission off, including on the damaged well.
The transparent prop material has no E binding.

Use the current mod DDS as the starting point for any new allocation. Other
Quarters update the same sheet. The registered painting and exact DDS for
this revision live under `Working Files/3D Art/Textures/CSC_Buildings_Emissive`,
release `2026-12-27_Emissive_r004`. The current paint file is
`Current/textures/CSC_Quarter_Windows_E.png`. The two r001 maps remain
source and calibration references only. The older installation recipes below
would restore obsolete bindings.

Use top-left pixel coordinates with exclusive right and bottom edges.
The 64² cell numbers below are zero-based across the full eight-column sheet.

| Area | Contents |
|---|---|
| y 0–255 | Apothecaries and Tailors allocations, including the receivers below |
| x 384–511, y 0–127 | Alchemist amber and aqua liquid gradients |
| x 256–511, y 256–511 | Historical Bakers at original resolution |
| x 448–511, y 336–431 | Café street-level arch within historical Bakers |
| Cells 32 and 33 | Modern mill and Bakery windows, formerly 11 and 13 |
| Cells 40, 41 and 42 | Keep black. Modern Bakery room meshes still sample the former rear, side and floor cells. |
| Cell 56 | Keep black for unlit UV3 islands |

The 27 December r004 pass reduces the light across the six Tailors and
Apothecaries heroes. The Workshop now uses distinct upper and lower strips
in its existing 128² cell. The Apothecary side walls moved 17 texels left
on UV3 to leave room for the dormer at x 220–255, y 64–127. The gaps
between the painted slats determine where light shows. Install the two
standing FGX files with the matching sheet. The dark shells keep their UVs.

To reproduce r004, copy `Current/sources/WindowLight` to scratch and run
`python pack.py` with Pillow, NumPy and SciPy. It uses the r003 sheet,
the original glass masks, the painted studies and the Apothecary dormer
paint. Modern exterior windows, historical Bakers, fire and liquids retain
their r003 texels throughout the mip chain. Do not reuse the cleared room
cells until `CSC_Level_2_Modern` receives replacement UVs.

The earlier r003 window pass registered the painted studies in
`Current/sources/WindowLight/WindowLight.png` across the existing glazing
of the Apothecaries, Tailors and modern Bakers. Check that the glow
fades into the wall before the UV3 boundary. Compare the bright and shaded
panes with Henno's original historical Bakers windows in the lower right
and the SDK Commercial and Campus lights.

To reproduce r003, copy the `WindowLight` folder into scratch and run
`python register.py` there with Pillow, NumPy and SciPy. It registers the
paint through the existing glass masks and filters the spill. The original
DDS in that folder includes the Alchemist liquids and the centred Fashion
House rear window. All ten mip levels retain the historical Bakers quadrant,
room interiors, fire, liquids and reserve. Mixed footprints retain their
original values. Use the latest live DDS for subsequent edits.

In the preceding r002 Bakers pass only the arched glazing changed.
Its five columns retain the warm centres
and painted variation, with less emission across the existing bars and at
the rim. Retain the original mip data outside the edited area when packing.
The other historical windows, five modern cells and existing upper sheet
matched the original cooked blocks at full resolution on both platforms.

The editable Bakers masters and the seven live FGX files already carry
the new UV3 coordinates. For a legacy export only, the historical building
mesh uses `((u+1)/2, (v+1)/2)` in native coordinates, or `((u+1)/2, v/2)`
in Blender. Apply this to the main mesh of the two mills, Bakery and Café.
Leave the mill tower and attached props alone. For modern exports translate
only the five cells above, retaining their original insets and leaving dark
islands at Blender (0.02, 0.02). The affected modern meshes are in
`CSC_Level_1_S_Modern`, `CSC_BAKERS_Water_Mill_Modern` and `CSC_Level_2_Modern`.
Never apply the migration twice.

The matched Blender comparison, native checks and installation manifest
are in `Desktop/Codex/Bakers-palette-review-1226/Cafe-window-light`.
In-game exposure remains a playtest check.

## Archived October 2026 layout and original implementation

The following records the original r001 build and its source locations.
Use the shared layout above for new work.

Under `Working Files/3D Art/Textures/CSC_Buildings_Emissive`, edit the PNGs in
`Current/textures`; `CURRENT.json` identifies the immutable release. Initial
release is `2026-10-28_Emissive_r001`. Keep the layout in
`Current/atlas-plan.json` and source copies under `sources/published-registered`.
The rebuild script restores those registered copies; update them when publishing
approved painted edits. Never edit an old immutable release.

| Family | Paintable PNG / runtime texture stem | Size | Materials |
|---|---|---|---|
| Historical Bakers | `CSC_Atlas_E_BAKERS` | 256² | `CSC_BAKERS_E`, `CSC_BAKERS_E_2` |
| Modern Bakers | `CSC_Atlas_Modern_E_BAKERS` | 512² | `CSC_BAKERS_Modern`, `CSC_BAKERS_Modern_2` |

These are two era families per Quarter, not per building. Additional Quarters get
their own painted E maps when their buildings are implemented. They reuse the
applicable era's geometry/UV3 layout. Historical and modern layouts need not be
identical. Historical Bakers starts as an exact copy of its effective installed
DDS; its mesh coordinates and lighting are unchanged. The source historical DDS
on Desktop differed from the installed DDS, so it was not used for migration.
At that stage the shared light maps were retained for older consumers.
The December migration retired `CSC_Atlas_E`. Keep `CSC_ALL_Modern_E` and
`CSC_BAKERS_Modern_E` with the parked Modern kit.

The `_2` material suffix is a colour variant here, not a Service lighting variant.
Its light-roof B texture was left untouched. No new active/inactive E pair exists.

### Original modern UV3 allocation

The modern 512² E map has four 256² quadrants: Stage 2 top left, Stage 3 top right,
Stage 4 bottom left, storage bottom right. Each quadrant contains a 4×4 grid of
64² cells, numbered row-major from zero with top-left image origin. Room UVs use
a two-pixel inset and 60×60 content. This is independent of the 1024² B atlas.

| Local cells | Purpose |
|---|---|
| 0–7 | Existing façade/window locations; Stage 2 upstairs uses 7, Stage 3 upstairs uses 5 |
| 8 | Room A rear scene |
| 9 | Room A side walls / ceiling |
| 10 | Room A floor |
| 11 | Reserved room A detail |
| 12 | Black sentinel — never paint |
| 13–15 | Reserved room B rear, sides and floor |

Keep the existing global dark coordinate `(0.02, 0.02)` black. It falls in the
bottom-left quadrant's cell 12. Do not fill unused cells casually: other geometry
may deliberately sample black there. Before allocating further cells, audit
the consumers' UV3 and preserve occupied window pixels.

The Bakery's three recessed room boxes share Stage 3 cells 8, 9 and 10. Their
B cells remain 11, 12 and 15. Glass and frames retain black UV3; room surfaces
emit behind them. Changing the Quarter's room artwork should not require moving
UV3. Additional rooms can use the reserved second room set.

### Daytime and nighttime treatment

Day readability comes from lighter painted B: cream plaster, pale honey shelves,
light sage tile and pale oak flooring. ImageGen repainted only three interior
cells. All exterior pixels, including Henno's edits, were preserved exactly.
This is building library release `2026-10-28_Modern_r013`; props remain r007.

E preserves the room's painted colours and shapes at lower resolution. Initial
linear radiance scales are 0.12 for walls and 0.055 for floor, with a slight
0.35-pixel softening before padding. These are authored starting values, not
calibrated native-engine brightness. Existing upstairs window values are retained.
The shader's `Emissive_Minimum_Weight` remains unchanged; no always-on day emission
was introduced. Judge daytime B with E disabled. Normal historical/modern
comparison renders still exclude emissive unless explicitly requested.

### October masters and verification

Source paths remain:

- `Level 2/modern/revision-06-ae/CSC_Level_2_Modern.blend`
- `BAKERS/Bakery/modern/revision-04-ae/CSC_BAKERS_Bakery_Modern_Review.blend`
- `BAKERS/Bakery/modern/revision-04-ae/CSC_BAKERS_Bakery_Modern_2_Review.blend`

These are already registered to historical district coordinates. Do not reapply
the registration transform. Only 60 native vertex UV3 values changed. Native
positions, normals, tangents, UV1, UV2, topology and weights match the previous
export; AO was not rebaked because geometry and UV2 did not change. Saved-file
validation passed for all three updated Blender files.

The runtime update changes one FGX, B DDS, two E DDS/TEX pairs and four material
E references. Existing GEO, AST, ArtDefs and XLPs are preserved. Four new texture
content entries were added to ModBuddy. Asset Editor was closed, so its dependency
cache was updated with a backup; opening the browser should find the new maps.

Isolated SDK cook passed without error entities. Saved-AST daytime and explicit
night previews were visually reviewed. Native viewport/night intensity and
in-game results remain a human review; nothing was deployed to the game.

Evidence, backups and attached review images:
`Desktop/Codex/modern-interior-lighting-20261028`.
Maintained scripts: `project/tools/art/modern_bakery/interior_lighting_*.py`.

## Modern props: oven lighting

The modern props library now publishes `2026-10-28_Modern_r008`. Its existing
`CSC_Props_Modern_01_E` binding has expanded from a black16² placeholder to256²,
using the same normalized8×8 grid as B. Cell26 contains only the two warm oven
cavities, derived from the approved painted oven-front artwork with registered
masks; handles, controls and metal remain black. All other cells stay black.
Reserve cell56 around dark UV `(0.02,0.02)`; future prop lighting must audit UV3
consumers before allocating additional cells. This shared props atlas is separate
from the two building-era families above.

Only the oven front's four exported UV3 vertices changed. Its editable master and
both optional Bakery review blends were updated; AO, geometry, other maps and AE
placements were preserved. Seventeen other shared-material geometry consumers
were checked clear of cell26. Saved-file/native checks and isolated cook passed;
day/night previews were reviewed. Engine brightness remains uncalibrated.
Evidence: `Desktop/Codex/modern-oven-emissive-20261028`; maintained recipe:
`project/tools/art/modern_bakery/oven_emissive.py`.

Oven glass correction: props release `2026-10-28_Modern_r009` supersedes r008.
Both complete panes now receive a warm radiance floor, with lighter bread detail
on top; emission no longer follows mainly the bright bread pixels. Frames and
handles remain dark. Cell26 alone changed; geometry, UVs and placements are
unchanged. Recipe: `oven_glass_emissive.py`; evidence:
`Desktop/Codex/modern-oven-glass-emissive-20261028`.

## Dedicated interior family — candidate, 29 October

The Garden Café first version separates room paintings from exterior materials:
`CSC_Interiors_Modern_B_BAKERS` and `CSC_Interiors_Modern_N` at 1024², plus
`CSC_Interiors_Modern_E_BAKERS` at 512². Same normalized 4×4 cells in UV1/UV3:
Bakery rear/side/floor 0/1/2; Café rear/side/floor 4/5/6. Exterior upper-window
E and the props oven E remain as documented above. No Service changes.

This is a candidate library and migrated source copies, not a runtime release;
do not remove the old room cells until installing all affected consumers.
Sources and verification: [Modern Café first version](modern-cafe-first-version.md).
