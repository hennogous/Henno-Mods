# Quarter emissive atlases and reusable interiors

## Worked lanterns

**Night-only lighting, 31 December 2026.** All three historical Quarters
use the game's night threshold. Keep the following element under
`m_CookParams/m_Values` in both `FX_CSC_Lamp.ast` and `FX_CSC_Mill.ast`.
Firaxis uses this setting on the VFX assets `FX_Light_Airport_Tower.ast`
and `FXm_GodRays_Night.ast` in the Pantry. Cook `CSC_VFX` for this change.
The particle binaries and staggered building timelines stay unchanged.

```xml
<Element class="AssetObjects..StringValue">
    <m_Value text="Night"/>
    <m_ParamName text="TimeOfDay"/>
</Element>
```

In the Bakers DX11 test, the noon and 15:00 readings matched the control
within one luma unit on the Café wall, Bakery plaster and flour sacks.
Keeping the same buildings on screen through midnight and back to noon
showed the light switching on and off. Across seven midnight frames the
sacks ranged from 164 to 184 and the Café wall from 190 to 200. A patch
of distant grass varied by less than one unit. The game controls the
transition. The test did not determine the exact switching minute.

**Original daylight check, 31 December 2026.** Without that setting both
particle presets cast warm light at noon and 15:00. The Worked timeline
starts the effect.
The night settings on the analytical presets do not apply to these effects.
Check the surfaces beside the lantern separately from the tiny emissive wick.

On DX11 at maximum vanilla zoom, a temporary build used the same standard
Bakers meshes, materials and smoke in both variants. The control omitted
only the four lantern effects on the Wind Mill, Bakery and Café. At noon,
mean screenshot luma on the Café wall rose from 91 to 121 with the effect
enabled, and the flour sacks rose from 104 to 119 (three frames per state,
0–255 scale). The same Café patch rose from 76 to 194 at midnight.
These measurements describe the rendered image, not GPU cost.

The historical art uses six oil lanterns for a complete Bakers' Quarter
and five each for Tailors and Apothecaries. These counts describe the
fixtures. We haven't measured the GPU light count. Each Quarter
has one unloading lantern and one lamppost attached to its sculpture.
The other four Bakers lights are on the Bakery, both sides of the Café
and **one** mill. The Wind and Water Mills are mutually exclusive in
`CSC_Q_BAKERS.sql`. The Herbalist has only the awning light.
All mounts stay fixed during deliveries. Preserve the existing smoke,
sails, delivery animations and Pillaged effects.

Each lantern uses a single looping `ASSET_FX` event on `WORKED_A`.
Use `FX_CSC_Mill` for the two mills and `FX_CSC_Lamp` everywhere else,
including all three sculpture posts. The DLBONE carries the mesh. Keep
its companion FXBONE at the wick, with scale 0.46 and no attached asset.
Do not add a simultaneous `LIGHT` event. The older analytical presets
remain in CSC_Lights for reference. Their radius and intensity values
do not control the particle effects.

Keep the start delays in seconds identical across Standard and Service.
Duration −1 loops the effect. Each start falls within its timeline.

| Quarter | Fixtures in order of start | Start times (s) |
|---|---|---|
| Bakers | Either mill, Café pergola, storage, Bakery, sculpture, Café coffee stall | 0.023, 0.187, 0.348, 0.491, 0.659, 0.847 |
| Tailors | Tailor, Textile Workshop, sculpture, Fashion House, storage | 0.059, 0.256, 0.453, 0.632, 0.813 |
| Apothecaries | Herbalist, sculpture, Alchemist, storage, Apothecary | 0.103, 0.292, 0.512, 0.717, 0.901 |

These are fixed delays. A second city uses the same offsets. The zero-delay
version passed a DX11 visual check. The staggered timings survived both
platform cooks. Check for sustained variation between the Café lanterns,
especially after the district comes back into view.

The two Fork particle binaries in `ParticleEffects` derive from the SDK's
`FX_Light_Flicker.psb`. Cook CSC_VFX for particle changes and
Landmarks/CSC_Tilebases for attachment, mesh or timing changes.
Include the shared texture payload when the atlas changes. Light can reach
through walls. Check the road, opposite walls and roof after moving a wick.

Both Tailor variants mount `CSC_TAILORS_Wall_Lantern` above the door.
The kiosk stays unlit. The mesh origin lies at the wick. Move the lantern
and its light together in AE. Only the small flame samples the amber window
on `CSC_ALL_E` through UV3. The bronze reservoir, loop and bracket sample
black. Only Worked enables emission and the flicker effect.

On both Fashion House variants the existing `DLBONE_CSC_Fashion_Sales`
attachment carries `CSC_TAILORS_Lantern` beneath the front balcony.
Both oil lanterns reuse the existing painted atlas. The hanging mesh has
44 triangles and the wall-mounted mesh has 64 including the bracket.
Their Blender and CN6 sources live in `3D Art/TAILORS/Props/Oil Lanterns`
under Working Files. Face the flat side of the reservoir toward the wall
so it clears the storage timber.

On both L storage variants in all three Quarters, `DLBONE_CSC_Storage_Entry` carries
the wall lantern. The plate sits on
the upper timber post above the unloading platform on the left wall.
The wick is at (−38.55, −29.40, 35.80) in storage model coordinates,
with AE yaw +90°.

L storage uses only its exterior unloading lantern. Well and plain fountain
layouts have no plaza light, including the no-delivery variants.

The Mill, Caduceus and Needle fountain assets each own a single oil lantern
hanging from a timber post. The shared `CSC_TAILORS_Lamppost` mesh has 88
triangles including the lantern. Its origin is the wick, at (25, −13, 30.5)
in district model coordinates. The stone foot is centred near (35.43, −14.88)
so the lantern hangs toward the sculpture. The sculpture, lamp and
light travel together on 05 and 05 without deliveries. They also appear on
06 for Tailors and Apothecaries, and 08, 10 and 11 for Bakers. Keep the
shared plain fountain unchanged. Editable source lives in
`3D Art/TAILORS/Props/Oil Lanterns/CSC_TAILORS_Lamppost` under Working Files.

Both Textile Workshop variants use the original `DLBONE_CSC_Delivery`
attachment for the wall lantern on the right front shelter
post. The donkey passage has no separate point light.

The Bakery roof chimney and the Café's right chimney use the small chimney
smoke effect on WORKED_A, with attachment scale 0.68. Keep the Bakery's
outdoor oven smoke separate. Mount the Bakery lantern on the timber where
the striped awning meets the building corner. The Café wall lantern sits
between the front door and the coffee stall. The pergola keeps the hanging
lantern on a roof beam.

Both mills mount the wall lantern beside the arch, facing the flour sacks.
The Wind Mill uses the delivery attachment at (2.26, −203.36, 43.18)
in model units, yaw 42°. The mill particle preset gives the flour sacks
a wider pool of light. The Water Mill mounts
`CSC_BAKERS_Water_Mill_Lantern` at (−67, −4.25, 46.95) on its raised
riverfront shell. Both appearances use the same mount and the light stays
at the wick.
The Worked and both river flow slots use the same timeline
in `Landmark_WaterMill`. Keep the separate wheel animations intact.
Check on a river. Forcing this building onto dry land can put it over
the sculpture instead of at the edge of the district.

During the earlier analytical light tests, the 28 December DX11
riverbank check on plot 1437 showed the glowing
lantern but dark sacks with the shared light and Standard_Landmark.
The dedicated light, Water Mill bindings and timeline timing were tested
together. The sacks lit up in Standard and Service, went dark on pillage
and lit again after repair. The check did not isolate which setting mattered.

The Herbalist's front awning post lights the mortar and shelter storage.
The Apothecary lantern covers the dispensary and side table. The Alchemist
lantern sits next to the tower door above the bellows and workbench area.
Keep the bench placement from the saved AE assets in both variants.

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
