# Apothecary · Stage 3 dispensing hall

## Production and native checks

Use the [native profile](CSC_APOTHECARIES_Apothecary.json) for both
appearances of `BUILDING_CSC_APOTHECARIES_APOTHECARY`. The two saved ASTs
in `Civ Supply Chains/Assets` own placements. The production hall in
`d819fca2` uses 75% of the study scale, rotates 36° and sits at
(−148.93011, −18.28431). The floor break is 38.25, the wall head 62.25.
Keep the terrace and hall footings at −30. The apron has its own baked
(−19, +6) setback and the right return extends 17.8 units beyond the shop.
Treat the dimensions and coordinates in the earlier studies below as history.

The FGX separates Standing and Furnishings. Both are present in Worked.
TerraceBreakage appears only in Pillaged. The lower bench uses a separate
terrain pivot. Both appearances use the standard bench, including its
paint and pillage debris. The Surgeon keeps the alternate hall paint
and loaded handcart. The terrace barrel is a Pantry
attachment. Check its inherited Unbuilt visibility in a real city.

The profile checks the recess from the inside with backface culling, the
surviving window frame and the missing pane, the arch and terrace, shelter
timbers, deep footings, the upper-right atlas cell and the second 128 px
window cell. The 132 model units per cell UV used for slate come from the
lean-to, whose principal spans are 132.1 and 131.4. Compare the hall roof
against that reference in both structural states.

The r004 dormer light follows the gaps in the painted slats. In 512²
top-left pixels, the side wall UV3 spans x 130–220 and y 74–118. Its
right edge meets the dormer allocation at x 220. The inclusive dormer
probe begins at x 221 so it excludes those side wall vertices. Check
the roof face independently of the ordinary upper-storey height limits.

### Slate and state AO follow-up

The intact and damaged roofs now use matching seams along the change of
pitch and at the bent verges. The main slope repeats four slate courses
across the seam. The lean-to and both paints are unchanged. Native principal
spans across 116 Worked and 47 damaged roof triangles are 131.43–132.33
against the 132 target. Splits added 26 vertices to Standing and 13 to the
shell with the same triangles, window coordinates and placement. Worked
now counts 2,219 bespoke vertices or 2,675 with the Surgeon. Construction
counts 2,210 and Pillaged 1,896. Retain the approved budget exception.

The [independent state bake](../../blender/csc_model/README.md#apothecary-state-ao)
replaces the shared samples and placeholder patch described below. The
smallest painted triangle covers 0.533 AO texels. The isolated cook retained
shading on both buried foundations. See `Apothecary/Review/Roof-AO` in
Working Files for geometry comparisons and audit logs. Recheck the four
paint flags and inherited barrel visibility in the joint game session.

### Earlier findings on main at `2a95ccfa`

- Slate is visibly stretched on parts of the main roof. The worst triangle
  has a 2.36 ratio between principal scales. About 13% of the intact main
  roof area and 19% of the surviving roof area exceed 1.5. Preserve the
  lean-to and the approved colour reversal when reworking the UVs.
- In the damaged shell, 468 of 947 triangles sample less than half an AO
  texel each, all near (711, 199) on the 1K sheet. They cover about 23%
  of shell surface area. The other warning concerns 475 sample centres
  shared with the intact model on matching faces. Bake the damaged shell
  independently and verify the upper-right cell and surrounding gutters.
- The [named texture checks](../../blender/csc_model/textures/apothecary.json)
  flag standard slate, alternate ridge and both drawer fronts. The drawers
  retain strong edges (17.8 against 10) and narrowly miss the luminance
  span (53.1 against 55). In the saved vanilla-zoom views, the slate courses
  remain readable and the dark ridge separates from the Service roof.
  Preserve the retint and reassess after the UV work. Use the Road/Inland
  and Placement/Service captures in Working Files. The latter predates the
  final paving and used forced appearances.

## Dispensing hall

The Herbalist dries raw herbs. The Apothecary measures doses and dispenses
prepared remedies to the public. Give the Alchemist first claim on copper
distilling equipment. The earlier octagonal study is a possible starting
point for that later brief. A tower would need a reason in the work.

On Classical 03, face the shop towards the road and put the raised work
terrace in front and to screen left. Steps rise to the workbench and the
staff door. The lean-to over the medicine drawers slopes towards the back.
Seat its sloping ledger against the masonry below the window sill and
carry the outer edge on braced posts. Let the rear eave clear the parapet.
Reuse the revision 11 drawer front, blue and white ceramics and scales.
Use `CSC_ALL_Workbench_Wide` at 1.24 scale. The painted study turns the bench
90° clockwise along the outer wall. In the hall's local frame its centre
is (-84, -31), yaw -98°. The feet sit at Z 13 and the work surface at Z 30.36.
Keep the jar at the cabinet end and the scale beam visible across the bench.

From the road, the deep stone arch should read first. Run the counter and
shelves into the far (screen-right) pier. Leave the near side by the steps
open for customers. Show two ranks of porcelain jars
inside, with a packet and a tincture ready to collect. The masonry piers
support a timber-framed dwelling with shuttered windows above the shop.
A little gable shelters a louvred attic opening above the shop arch.
The broad opening and large vessels are game-scale exaggerations. Check
that the eaves still reveal the shelves. A pair of receiving doors and a
small stockroom window are painted on the rear wall. The animated delivery
still runs to storage.
The Surgeon version keeps that arrangement and adds a loaded handcart at
the road with the light roof and dark trim.

## Painted hall study

Plan the wall panels first, from the dimensions of each elevation and how
often it faces the player. Paint the timber frame, shutters, glazing, flush
doors, stone courses and louvres on those panels. Include recess shadows,
contact darkening and edge light directly in B. Check B alone with an unlit
shader before judging the aligned relief under light from both directions.
Retain the real dispensing recess, projecting stone arch with its soffit and
keystone, sill, canopy, steps and changing roof pitch. Paint the radial
joints on the arch. Use continuous slopes for the slate courses.

The two versions share a 512² layout. The upper front and back use a 280×92
panel, the upper returns use 232×92, the arcade and receiving wall each
use 256×144 and the staff entry uses 192×140. These sizes include gutters.
Each tincture uses 20×36. The drawer bank, jar niche and porcelain wrap have
their own regions on this sheet. Preserve three pixels of edge padding
per region at 512². Remap every solid prop, including reused geometry,
to the hall's one material per variant. Check the actual sampled images
after reopening the file.

Bundle the standard props into one Worked mesh at the building pivot.
This includes the wide workbench, weighing equipment, chest, jars, counter,
shelves, packets and medicine drawers. Keep the standing shell separate
for state visibility. The Surgeon handcart and cargo share a separate
terrain pivot. Keep the ground decals independent.

Use the [Apothecary regions](../../blender/csc_model/textures/apothecary.json)
with `texture_check.py` on both colours and the shared normal sheet at 2048²
and 512². Keep the Market's masonry shadows and Library's painted edges as
references. Compare the scale of the slate courses with the Herbalist.
Turn the grain along posts and braces. Preserve the blue and gold counter
inlay in both variants. Only the slate and glazed ridge cells change colour.
The Blender review uses 512² maps, a local colour wash and shader occlusion.
Preserve the visible shading when baking for the game. Check independent AO
and emissive UVs before packing the Stage 3 quadrant.

### Apothecary forecourt

Both variants use the same bespoke paving on Classical 03. Preserve the
shared Stage 3 master for other buildings. Align the running bond with the
hall's 36° frontage. Use the existing rectangular stone finish, square
end stones at the curve and a narrow transition into the dirt road.
Continue the outer course across the full width of the stairs. In the
hall frame this course runs from X −80.10 to 8.85 at outer Y −78.52.
Keep the three extra stones on the terrace side of the steps. Retain the
two rear wear patches and omit the three front patches over the paving.

Check matched B/H alpha and the full stair, threshold and counter contact
in plan. The stair end touches the road fade by design. In the study, 0.18%
of the paved area overlaps the road's 35% opacity contour, all below 49%
road opacity. Elsewhere the stones clear that contour by over one unit.
Recheck the road after final placement and terrain projection. Keep the
preview at ground level and prepare a separate raised projection for the
game with normal paving visibility.

Use the Stage 3 rectangular decal's BaseColor and Heightmap bindings.
For the Apothecary only, keep the faces at 99 and raise the joints from
86 to 90. Smooth the source height channel with a 0.72 texel Gaussian
at 2048 × 1024, then scale its depth below 99 by 9/13 and round once.
Keep the original alpha on both maps. Check the relief range again after
cooking. The Blender normal map is for review only. The native decal uses
the height map and a projection plane at local Z 24.15.

The 22 December 2026 DX11 preview showed continuous paving across the
stairs and counter at vanilla maximum zoom on level ground. Both variants
used copies of Classical 03 with the hall attached for preview. The Surgeon
cart sat on the road shoulder. The small foreground house hid the extreme
left edge of the steps. Verify that corner again on a slope. This trial
omitted the rear wear patches and used preview shading. Check the Service
switch separately once the real building is wired.

The Blender study measures 1,013 architecture and 891 Worked prop vertices
after UV1 splits. Add 18 for rear wear, 12 for the custom forecourt and 504
for the Surgeon cart with its load. The resulting 1,934 and 2,438 budget
counts are provisional.
The Surgeon version exceeds the 2,200 planning band. Review the cart,
balance and hidden faces before final AO and recount all exported UV splits.

## Earlier gabled study

At gameplay zoom, read a public dispensing shop beside the Herbalist's
drying house. The gable frames a recessed counter, with cream and cobalt
storage jars visible even in shade. A balance gives a closer clue to the
trade. A copper pot and flue put the heat in the lower side bay. The other
wing has a private door below the loft. This is an invented medieval
workshop using plausible timber spans, plaster infill and masonry around
the fire. The oversized hanging jar and roof colours are identification
devices. Check whether the sign competes with the door.

## Worked comparisons

Inspect the following pre-modern Pantry entries in the Firaxis browser
at a shared ground level and scale. Heights measure maximum Z above zero.

| Asset | Height | Triangles | What to keep |
|---|---:|---:|---|
| DIS_COM_Shop_B | 48 | 134 | Simple projecting canopy and open space beneath it |
| DIS_COM_Market | 83 | 294 | Broad quiet walls with painted joinery and a concentrated display |
| DIS_PRD_Workshop | 73 | 519 | Actual depth at the working opening and an activity that extends through it |
| DIS_ENC_Armory | 129 | 146 | A lower attached wing with a clear change in roof height |

The earlier gabled study reaches 117 against the Herbalist's 110. In clay
the display is considerably denser than these references. The shop uses 2,812
triangles, including 1,248 for the counter, shelves and wares. The separate
cart uses 752. Before paint, simplify hidden faces, trial a painted rear
rank of jars, and keep the open recess, counter edge and hanging sign in
silhouette. Compare the shop at the same camera before accepting a reduction.

## Placement and review

The [Blender recipe](../../blender/csc_model/recipes/apothecary_study.py)
reproduces the earlier gabled study. Review the dispensing hall separately
on the saved Apothecaries Classical 03 base with the standard Herbalist.
Keep the shared road, well, Herbalist doors and animated delivery.

The third study keeps the clipped gables and flared eaves of the second.
Its ridge reaches 124.1 against the Herbalist's 110. In the Classical 03
study frame, the hall and terrace turn another 10° counterclockwise from
26° to 36° around Z. The hall origin stays at (-157, -3, 0).
Keep the cart with its dressings and tinctures aligned to the road. Adjust
the cobbles and wear to connect the rotated steps and shop to that road.
These are Blender review coordinates. Confirm placement in AE.

On level ground, the donkey and cargo cleared both versions of the hall
in all 2,041 poses of the 68-second delivery. The closest approach in plan
was beside the eave. Repeat this check with the final terrain-following cart.
Repeat the sweep after changing the footprint or attachments. Compare ground
wear on and off, confirm final placements in AE, and check river edges,
slopes, night lighting, construction and damage in the production review.
Keep the Pantry Hex in the inspection scene only.
