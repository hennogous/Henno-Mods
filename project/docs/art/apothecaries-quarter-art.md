# Apothecaries’ Quarter art review

23 December 2026 · Ancient and Classical 01/02 · Classical 03 with both heroes

Use **main** for the merged gameplay and art. In both eras 01 is the empty Quarter and 02 opens the Herbalist yard. Ancient 01/02 use Storage S and Classical 01/02 use M. Preserve the plaster Herbalist and its approved drying loft. The old branch and desktop inspection scenes are historical inputs.

The medium store keeps the small store’s anchor and turns half a turn because its loading deck is on the opposite side in model space. Check the arched door from the default camera. A terracotta jar should peek through it, and the raised basket should lead the eye from the other herbs to the waiting cart. The shared M mesh retains its native `CSC_TAILORS_NE` group name and binds the Apothecaries material. The deck stays permanent. Mark goods with `Stock_` and use normal culling. The base audit compares 10 placements on S with 13 on M by counting the stock separately from the deck, fence and patches. It checks for growth, allowing later edits to the exact counts.

## Classical 03 placement

The 23 December AE layout fixes the Herbalist at (18, −179.96036) and the
Apothecary at (−148.93011, −18.28431) in model units. These translations are
already in the standing and damaged geometry, the 02 doors, 03 delivery
and the cobble apron. Offset the apron an additional (−19, +6) in tile
model units to meet the full terrace corner and clear the road. This is
already baked into its mesh. At the bend, extend stone courses toward the
road fade and shorten the right return alongside the building. In the 2048 ×
1024 cobble maps the right wall projects to U pixel 1524. The last full
course ends at 1752, an overhang of about 17.8 tile model units. Keep the
same edge in paint and height, including coverage at the stair foot. Use
the saved CN6 and matching Blender file under Apothecary/_FINAL. Check
paving from overhead with and without the decal after future moves. Keep
the two parked Service carts on the road.
Attach neither hero to the base. Both rooms use the same positions across
appearances and the shop shows its cobbles in Worked.

Under the Herbalist canvas the herb basket sits on `DIS_COM_Crate` and the
rear jar on `CSC_ALL_Barrel_Classical_Worked`. The latter reuses Pantry
geometry and suppresses Unbuilt. Keep the smaller pot at ground level.
The mortar and pestle retain 80% of their previous dimensions on the same
bench. On both Apothecary paints, blend the lower roof timbers into the
surrounding tile colour. Preserve the diagonal accents.

## Apothecary review

Agree the [architectural brief](quarter-building-art-plan.md) first. Guilds unlocks a place where people can buy prepared remedies. What shape tells the player that from the default camera, even with no Service active? Show how ingredients arrive, where remedies are prepared and where a customer approaches. Compare that silhouette at vanilla maximum zoom with the Herbalist drying raw herbs. Leave room for the Alchemist to read as the specialist. The materials, roof form and number of storeys are open choices.

1. **Test the western yard on Classical 03.** Frame both heroes, the well and the large store together. Check the Apothecary's busiest frontage and both parked Service deliveries against the [full 68-second delivery cycle](../../tools/art/apothecaries_delivery/README.md). The moving donkey runs even with both Services off. Keep the turn at the well and the receiving lane clear.
2. **Separate occupancy from Service.** Keep 02 with fixed closed doors for the Herbalist alone and select 03 with animated doors for the pair. Check both after a reload and test package unload. The [base table](#what-selects-each-base) includes planned combinations.
3. **Test the Surgeon separately.** [Quarter SQL](../../../Civ%20Supply%20Chains/Data/CSC_Q_APOTHECARIES.sql) and the Lua mirror already supply the Stage 3 healing property. Check its active interval in `CSC_GamePropertyRanges.artdef` and both Apothecary variants in `CSC_Landmarks.artdef`. Verify the light roof and parked delivery appear with Gunpowder, an adjacent improved base resource and an adjacent Encampment with an Armory. Compare the same pair without the Armory. The Apothecary should revert while 03 and its donkey stay. Ordinary Market sales alone should never turn the Service on.
4. **Protect existing work.** Use the [top-right quadrant](#allocation-agreed-on-19-december) for Stage 3. Use the current two-building Working Files atlas and AO2. Compare untouched cells through the 2×2 mip and regenerate the shared 1×1 average. Preserve the editable retint filters and paths.
5. **Check both 2D views.** Replace the Library icon fallback in `CSC_APOTHECARIES_ICONS.sql`. The Herbalist's six [building sprites](2d/strategic-view-sprites.md) are wired and cooked. The Quarter has visible and revealed sprites for the intact, pillaged and construction states. The Apothecary still needs its own building sprites. Verify the district ground and both buildings together in game before signing off on placement.

## Start with the occupied tile

Build the **empty-of-heroes, fully dressed Quarter** first. Lay out four zones on the shared street network. Reserve the complete footprints of the Herbalist, Apothecary, Alchemist and growing storage yard, including their projections, occupied yards, alternate carts and moving delivery. Then replace only the groups displaced in each variant. Keep surviving neighbours recognisable. Check the two upper buildings independently. In `Data/CSC_Q_APOTHECARIES.sql` both require the Herbalist, so the Alchemist can stand without an Apothecary.

Make a new scene from familiar filler buildings. Bakers’ wheat plots and silo, and Tailors’ cotton buildings, dye building and flax patches, show how small resource cues carry a theme. Henno chose a **medicinal garden** for Apothecaries, with small herb beds, shaded drying and terracotta stock. Choose one or two legible references from the actual resource list (tea, spices, incense, olives, coffee, cocoa or tobacco). Avoid a tiny second Herbalist in the next yard. Review the real painted alpha of a scaled or rotated plot on the tile, especially where it meets roads or slopes. The art implies local production without promising an extra yield.

## Base review

Always load the actual Pantry `Geometries/Hex.fgx` for the six-sided boundary. Keep it outside asset and package graphs. It is an inspection guide only. Preserve the authored road model and transform. Give rivers room to cut into the tile. Check the closest solid geometry to every edge, including foliage and nested attachments. Review visible decal outlines separately. For the Ancient pair the project uses 50 Blender units as a conservative review threshold. This does not predict every in-game river. Check a river bend and a slope after cooking.

Select the centre by the buildings present. Preserve the reference pivot, heading and scale. Additional farm wells have a separate purpose.

| Buildings present | Road | Centre |
|---|---|---|
| Before Stage 4 | Through 03 | Keep the central well. |
| Stages 2 and 4 | 04 | Use the Quarter’s single `_Court` decal and the plain `CSC_ALL_Fountain` basin. |
| Stages 2, 3 and 4 | 05 | Keep the paving and use the Quarter’s sculpted fountain. The sculpture stays when Services or storage change. |

Use the corresponding Quarter artwork on both Bakers’ mill routes and on Tailors’ layouts. Bakers’ bases 04 and 07 have the plain basin, while 05, 08, 10 and 11 have the mill sculpture. Tailors’ 04 has the plain basin and 05 and 06 have the needle. Apothecaries’ 04 has the plain basin and both 05 and 06 have the caduceus. Remove the old inner and outer plaza pieces. All courts use the `CSC_ALL_Court` atlas and all fountains share the same basin geometry and stone material.

With all three heroes present, use Classical 05 by default. Classical 06 takes priority 1 only while Incense Bearer, Surgeon and Pharmacologist are all active. Its large store uses `CSC_APOTHECARIES_Storage_L_2` and `CSC_APOTHECARIES_2_NE` for the bright roof. The shell, props, delivery, roads and court retain the standard placements. Drop any Service to return to 05.

Use normal `OPTIONAL` culling for base props, planting, equipment and stock. Keep structural storage and its extension on their established permanent attachments. Hero attachments stay permanent. Author up to about three new prop models across a Quarter’s base family when they improve the story. Custom ground decals are also an option. Prefer reuse and count new meshes, state-only wrappers and placed copies separately.

### Density at the same opening

Compare the same art era, hero occupancy and Worked state. A little fuller than vanilla is fine. Use the existing CSC examples as the upper reference. Check the tile with its hero and alternate after measuring the base alone.

**Judge each yard as a place to spend time.** At the same scale as Bakers’, follow the entrance from the lane, find the place to sit or work and identify what gives it shelter. Check that the house faces its yard, a harvest has somewhere to go and the busiest ground connects those activities. Use shade, a hedge or a low boundary to frame a quiet corner. Leave room to walk. Projected coverage cannot distinguish a detached shrub from a cottage with a working garden.

For these Ancient yards, pair the well with a tree and use chunky rural stone. Combine short runs, corners and tapered pieces with their ends touching. Reserve pale curved limestone for formal settings such as the Stage 4 ring. Use curved paths between shared roads and real destinations. Check the footprint **and both ends** in plan and from the player’s angle. Tuck sharp joins into a threshold or planting. Use organic patches sparingly where people work, gather or move stock. Keep dirt patches off farm decals.

| Ancient base | Visible instances | Projected area | Area above 30 units | Tightest edge |
|---|---:|---:|---:|---:|
| Campus, Holy Site, Encampment 01 | 69–76 | 13.16–16.55% | 2.28–7.92% | 36–51 |
| Bakers’ and Tailors’ 01 | 79–81 | 15.74–15.90% | 9.06–9.50% | 28 |
| Apothecaries’ 01, first forest pass | 81 | 15.74% | 8.86% | 53.8 |
| Apothecaries’ 01, revised cottage and fire placement | 97 | 18.26% | 11.41% | 45.9 |
| Campus, Holy Site, Encampment 02 | 60–73 | 12.15–12.88% | 2.28–7.59% | 36–51 |
| Bakers’ mill openings 02 and 03 | 72–82 | 12.88–14.19% | 7.55–8.43% | 32–52 |
| Apothecaries’ 02, first forest pass | 72 | 13.68% | 7.38% | 53.8 |
| Apothecaries’ 02, revised pine and flags | 80 | 15.05% | 9.50% | 45.9 |

These are flat bind-pose measurements. One visible AST instance can have many mesh groups. The tool projects the union of non-decal triangles reaching above ground on a one-unit grid. It includes transparent foliage envelopes. The tall-mass check uses triangles reaching above 30 units. The building measure uses selected roof-bearing asset names and includes their whole projected shape. It is approximate. Base instances include nested visible stock. Hero ASTs are counted separately from the district base.

### Give the whole district an identity

At vanilla maximum zoom, first name the shared place and then trace how each yard belongs to it. The Ancient Campus faces a common court. Planting and stone frame the Holy Site clearing. The Encampment repeats ordered groups of tents. City Lights’ Farming Town groups shelter, stock and hay into small farmyards. Its Mining Colony places the mine high against rock and steps the settlement down below it. Compare the same plots in the game as well as in Blender. In particular, the game adds houses around the edge. Counting those as hand-placed base pieces would overstate the density target.

For Apothecaries keep the shaded public well open. Pair a high, narrow crown with a lower, broader one to shelter the beds. Check the garden still reads when the Herbalist replaces the nursery. In future Quarters, choose a different shared activity and a small set of repeated shapes or colours that express it.

### Landscaping reference from Henno’s Ancient 01

The 20 December AE edit is the new composition reference. The density warning above remains useful for comparing scale. The extra height is largely planting. Match the relationships below before adding more items.

- Start with a route into each yard. In this example three curved paths lead off the roads. Organic wear dropped from 24 to nine placements. Look for uninterrupted grass and a reason for each worn spot.
- Treat a filler as part of the working scene. The western striped shade lines up with a small house. Two half-scale herb beds wrap the neighbouring cottage at sill height. A basket marks its entrance. Another pot is tucked into the foreground porch. Check close contact from the default rotation and on sloping terrain. Projected overlaps alone cannot tell an intentional join from a collision.
- Give each boundary a job. A two-post [D fence](reusable-prop-library.md#rural-timber-fences) joins A at a turn. Low walls frame the planted ground. Trees mark forks and outer corners. The roped flags repeat the blue at three different heights on screen. Check visibility behind roofs. Keep the central court quiet.
- Leave an approach for stock. A cart stands by the store, a pot sits on a crate and stock can be glimpsed inside the open door. Review the occupied bay from the default camera.
- Use one or two lit campfires across the district. Inspect the moving pool of warm light at night. The example uses `VIL_Tribal_Thatch_Campfire_A_Lit`. Check inherited states separately, including the farm well and construction timber. Static renders omit the flame and flag animation.
- Recheck actual locations when opening the yard. The foreground now includes a farm well, fire, basket and a bed named `East_08`. Removing only `Nursery_` points would leave objects in the Herbalist footprint. Preserve saved AE placements and review both hero variants.

### Herbalist opening in Ancient 02

Start from the revised 01 and retain its shared roads, six road control points, central well, Storage S and surrounding yards. Follow the Bakers’ Ancient mill opening for the construction setup. Only 01 needs the district construction decals and construction model. Remove the latter’s 28 attached assets and six redundant road control points on 02. Storage and the Herbalist keep their own states.

The Herbalist occupies the foreground. Remove the two nursery houses, their props, path and wear, and the farm well. The rear cottage clears the shop on the ground but its roof merges with the striped awning from the default camera. The garden tree and corner wall crowd the rack and pots. The southernmost tree blocks the delivery cart. Keep the B tree in the southwest fork. Move the lit campfire to the sheltered side of the remaining short wall, clear of the drying rack.

In the latest AE revision the tree moves into the former tea planting behind the shop. The foreground flags move to the lane, and the western string stays in place under a new attachment name. Both Classical layouts use their numbered Classical roads. The 02 openings in both eras clear the standard and active Herbalist in plan.

Run the Ancient source audit to compare the surviving AE placements and the construction split. Run the Herbalist footprint check below for both variants. A projected overlap prompts inspection, including any elevated pieces and foliage. Inspect path edges, painted ground, the entrance and the cart at gameplay zoom as well.

### What was built

The first forest pass used one western drying shade and one eastern herb bed. Its Ancient 02 removed the front group (the `Nursery_` points). The tree placement table and in-game comparison below describe that earlier pair. Henno’s revised 01 uses four beds and a separate farm well in the front yard. Leave the conspicuous mortar, worktable and specialist shopfront to the Herbalist.

The two custom garden models share one material and reuse Herbalist paint on the Quarter’s 1024² B/N/M/G/AO set. The terracotta pot is a separate state-only wrapper. The lower-right quadrant supplies storage. Keep the two unused quadrants free. Read these UV2 bake rectangles from the top left, with the upper bounds excluded.

| Model | Exported vertices | Triangles | AO allocation |
|---|---:|---:|---|
| Drying shade | 396 | 322 | Joint 496 × 496 Herbalist bake at (0, 0) |
| Herb bed | 213 | 132 | Same bake, independent islands |

DryingShade’s rear posts, rear rail and rafters sit 1.6 Blender units lower after the 20 December correction. Preserve the hanging rail, bunches, hem and ground pivots. Check the sag at the middle of the canvas and both sides of the fold. The exported frame went from 30 intersecting triangle pairs to zero. The refreshed bake preserves the shipped UVs on both props.

The joint bake now occupies the former tree allocation. The first custom tree had bright pointed leaves that read as a palm. A darker, rounded test preceded the decision to use native forest crowns. Both custom shapes are retired.

### Trees across biomes

Keep the single broad `CSC_ALL_Forest_Decid_02` beside the public well on Ancient 01 and 02 and Classical 01 through 03. Use Firaxis district trees elsewhere. Broad `Tree_B_Lg` frames the yards and narrow `Tree_C_Lg` fits beside the eastern cottage and at the delivery turn. The original ground patches stay in place. Use the plain variants for replacements to avoid extra dirt cards. Bind both through TileBase, `tilebases.xlp`, `landmarks/tilebases` with OPTIONAL culling. Some AE point names still contain `Pine` for continuity. Check the bound asset.

The bases can appear beside rainforest, desert or tundra. Of 2,589 direct tree attachments in the reviewed Firaxis district base ASTs, 2,331 use B or C variants. The attachment data showed no automatic biome selection. The new Ancient 01 and 02 layouts retain 97 and 80 visible instances with 17.14% and 14.03% projected coverage. The older forest measurements above are historical.

### Shared forest trees

Only `CSC_ALL_Forest_Decid_02` remains registered in `CSC_Tilebases.xlp`. It binds the original Pantry geometry and material. The table preserves measurements of all six original candidates. Use the ordinary TileBase library with `Landmarks/CSC_Tilebases`, pivot height and OPTIONAL culling. Direct Clutter references can resolve in a static preview and disappear in a live district. The surviving wrapper omits the forest’s separate dirt card so the base retains its own ground wear.

| Suffix | Width × depth × height at scale 1 | Lowest Z | Original study placement and scale |
|---|---:|---:|---|
| Decid_01 | 94 × 74 × 142 | −5.5 | West cottage by the striped shade, 0.431 |
| Decid_02 | 102 × 92 × 126 | −2.1 | Broad crown at the well, 0.565 |
| Decid_03 | 91 × 79 × 132 | −5.5 | East and front gardens, 0.355–0.428 |
| Pine_01 | 74 × 83 × 112 | +2.1 | Retired |
| Pine_02 | 74 × 67 × 122 | +6.0 | Southwest road fork, 0.495, and eastern cottage, 0.48 |
| Pine_03 | 67 × 65 × 108 | +6.2 | Retired |

Measurements are Blender units, ten per AE unit. The pines begin above their pivot. Inspect terrain contact at each new scale. These landscape assets are visible in Worked, Unworked and Construction. They hide in Pillaged and Unbuilt. The Quarter audit checks the retained well tree and rejects other forest wrappers on these bases.

### Tint and construction

The Blender base reviewer reads the registered Quarter’s TintColor from the source Landmark and applies the RGB multipliers through the red tint-mask channel. For matched composition studies, `--comparison-blue` restores the previous common blue. That override masked an inherited Tailors’ purple in the first in-game pass. Confirm the colour in Civ VI, where the shader and lighting differ. The district **TintColor** in `CSC_Landmarks.artdef` controls the filler roofs and well. Apothecaries uses a mid-blue from the Quarter icon, RGB **15, 97, 178**. The store and Herbalist have their own painted surfaces. Check both kinds of colour together. The Campus pole references `FX_Flag_Campus` on its timeline. Static Blender previews cannot show this cloth, terrain deformation or live attachment culling.

The native `IMP_PLNT_ANC_Bld_B` and `C` cottages display damaged shells and black debris in Construction. The two shared `CSC_ALL_PLNT_ANC_Bld_*` TileBase entries turn off all their construction groups. They retain the Pantry meshes, materials, other state bindings and smoke timeline. The 01 construction yard uses scaffolding and timber. The cottage wrappers cost two more ASTs and XLP entries with no new geometry or texture sheets.

### In-game review

The replacement 02 and Henno’s revised 01 were checked in a temporary 150-entry Windows cook on 20 December. FireTuner staged both states at vanilla maximum zoom on the row at (17, 29) and at the river bend at (52, 28). The standard Herbalist, fire and stock were visible. Some outer planting culled at the river. Both openings exceed the matched coverage controls and the closest pine reaches 45.9 units from an edge. The active delivery was reviewed in Blender and checked in plan. Natural city progression and night lighting remain separate checks.

The garden village Windows cook resolved 150 TileBase entries. FireTuner staged a row centred at (17, 29) and a triangle with Apothecaries in front at (55, 7). The 4K screenshots use vanilla maximum zoom. Toggle the standard Herbalist and Wind Mill independently, leaving the Tailors base fixed. The Herbalist roof partly hides the foot of the well.

Also compare Construction, Worked and the standard Herbalist inland at (55, 7) and on the bend at (52, 28). The completed well and fillers share a blue tint. Open construction yards show timber and scaffolding. Some outer planting disappears by the water. Keep normal culling. The eastern bed, store, well tree and Herbalist remain visible on this bend.

These are daytime AssetPreview placements on a disposable Continents map. A city progressing naturally through the build queue, later art eras, night, pillage and repair still need separate checks.

## What selects each base

Read `ArtDefs/CSC_Landmarks.artdef` → `BuildingSets`, `BaseVariants`, art era, Service rule and priority → `XLPs/CSC_Tilebases.xlp` → saved ASTs. File numbers are local conventions. Roads are model instances. Storage and animated delivery are separate attachments to the base.

| Occupants | Apothecaries’ base | Road | Storage | Moving delivery |
|---|---|---|---|---|
| Ancient empty | Ancient 01 | Ancient | S | None |
| Ancient Herbalist | Ancient 02 | Ancient | S | None |
| Default empty | Classical 01 | 01 | M | None |
| Stage 2 alone | Classical 02 | 02 | M | None |
| 2 + 3 | Classical 03 | 03 | L | Yes |
| 2 + 4 | Classical 04 | 04 | L | Yes |
| 2 + 3 + 4, fallback | Classical 05 | 05 | L | Yes |
| Same occupants, all three Services active | Classical 06 | **05** | L_2 | Yes |

- `ARTERA_ANCIENT` and `DEFAULT` are actual selection tags. Always check the first hero’s unlock. Add Ancient 02 when that hero can arrive while the city still uses Ancient art. Irrigation puts the Herbalist in that category. Use `CSC_ALL_Ancient_Base_Road_Decals` and S storage on both Ancient bases, then follow the six Tailors’ defaults. Check the first turn it can be built, art-era change and reload. A Classical filename alone tells us nothing about the live selection.
- Bakers’ Ancient 01/02/03 support empty, Wind Mill and Water Mill respectively. The wind branch follows Classical 01–05 and 10 for full active. Water uses 09 (road **01**, M), 06 (03), 07 (04), 08 (05) and 11 (05 active). The large water branch uses `L_No_Delivery` or `L_No_Delivery_2`. Preserve the deliberate exception. Count only bound rows when scoping future eras.
- The full normal row stays selectable at priority 0. Priority 1 requires the conjunction of three distinct active city intervals, one per Service. Each hero’s own alternate responds independently. Check all eight on/off combinations, loss of a Service, repair, reload and art-era transition. Follow [expanded building art](expanded-building-art.md) from SQL source through Lua mirror to `_ART` classifier and `_ACTIVE` interval. The pilot has Faith only. Healing and Science have SQL keys and still need art bindings.
- Preserve the road shape and the authored mixture of dirt and paving. Use the actual stage decal, including 05 on the active full base. Leave ordinary work and stock off the carriageway. Review the intentionally road-using Service cart and moving donkey **together**.

## Storage, construction and damage

Use the S/M/L storage family, corresponding CON+PIL models, PIL decals and shared `CSC_ALL_Storage_*_Ext` as the starting point. Dress each size for its Quarter. Bakers’ closed flour sacks go from 3 to 8 to 10 plus three open ones at L. Tailors’ rugs gain textile stock and multiple bales. Show more productive capacity as space grows. L and L_2 already have equal direct attachment counts in each reference (26 Bakers, 22 Tailors). Compare the colour flip and stock visually. More attachments alone do not indicate success.

For every placeable era’s empty base supply construction equipment, materials, ground treatment and an icon-coloured flag. Check `CSC_ALL_District_Base_CON_Decals`, `CSC_ALL_District_Base_CON+PIL` and the separate flag. The Campus candidate `DIS_Ancient_flag_CMP` is a native TileBase with Construction-only visible groups. Verify its colour in context. Tailors keep the construction setup on all seven bases. Bakers use it on Ancient 01/03 and Classical 01/09. Check the reachable construction state before duplicating assets.

Ordinary hero and storage props, including attached and bundled pieces, are Worked-only. Hide them in Construction, Pillaged and Unbuilt. Let district fillers inherit native states and inspect them in context. Record Unworked as informational. The AST vocabulary alone does not establish that the game selects Unworked for districts. Keep the intact shell available and avoid spending an asset solely on that distinction. A unique building needs a convincing construction and ruin silhouette, matched ground damage and repair. Start with inherited damage for district fillers and verify what actually survives. Check night separately across states and Service variants. Use [the existing emissive workflow](quarter-emissive-atlases.md) for UV3 and window light. Check against neighbouring buildings and inspect dark scaffolds and ruins. Keep permanent attachment culling separate from visibility. A native child can advertise extra states even when the parent suppresses them.

## Route cost and design consequence

The [Classical 03 delivery prototype](../../tools/art/apothecaries_delivery/README.md)
uses the saved Classical 02 layout, a large store with an open receiving lane,
the shared donkey and the wicker herb box from the Service cart. A Quarter-specific
parent model and clip add centered double doors between the timber corners.
The Herbalist and damage shell have a framed opening at 11° about (18, −179.96036).
The leaves pivot at local X = −45. The 26-unit passage widens to 34 inside
the house to clear the angled sled. Both states have inward-facing sides,
ceiling and a blind end at X = 24. Inspect every visible interior with
backface culling on. Preserve the shared donkey's size and animated head dip.
Ancient and Classical 02 each supply one set of fixed closed leaves. The 03
base owns the animated pair through the delivery. Keep both heroes independent
of the base in AE. The real 03 and both heroes are registered in the TileBase
XLP. The temporary playtest selector and attached hero stay out of main.

The revised 68-second clip keeps the storage end fixed and turns at the door.
The harness reaches 35.8 units beyond the threshold on departure and 26 on
return. The exported 2,041 frames passed against the level-ground assembly
including both Service carts. Earlier game captures predate these turns.
Recheck slopes, river edges and the two heroes in game after retinting.
Check the crane and door materials inside the saved
FGX before cooking. A mismatched export stalled Civ VI on package unload.

The alternate hero’s parked delivery signals a Service reaching another tile. The **animated** donkey belongs to large-storage bases, even with no Services active. [Current delivery assets](delivery-assets.md) and [the ground-pivot trial](storage-ground-pivot-trial.md) split the crane and travelling path from the locally animated donkey and sled. The parent supplies `DonkeyPath`, the shared child supplies the gait. Cargo attaches to `Cargo` or `Cargo_TipUpright`.

| Per new Quarter with distinct cargo binding | New TileBase identities | Additional animation resources |
|---|---|---|
| Existing route, existing cargo asset | One parent AST and XLP entry | None |
| Different path, compatible skeleton and timing | Same one parent | Estimate one parent clip, ANM + animation FGX |
| Newly modelled independent cargo | Add one if needed | None for rigid cargo on an existing bone |
| Changed gait, timing or skeleton | Reassess child and rig | May require a child clip and asset or new geometry |

Six remaining Quarters with six distinct routes would therefore provisionally add six parents and six clips (12 animation files), assuming existing cargo and the two current Quarters keep sharing. Giving all eight separate paths would need seven more clips relative to the single current path. A new clip against the existing rig still needs a cook and in-game proof. A shared cargo and route can reuse a whole compatible parent.

Before changing a hero, overlay the whole 68-second cycle on the saved base. Check separate storage and delivery origins (Tailors’ 03 has a small offset), crane alignment, cargo pickup, clearances through turns, concealment at both ends, hoof contact on slopes and hidden reset. Keep `Standard_LandmarkNoRandomOffset`, no random phase and synchronized child timing. Translating the parent also moves the crane. Test the actual swept envelope of donkey, sled and load against the Herbalist and cart. Its painted door alone does not establish a traversable opening. Henno wants a real Stage 2 doorway for the donkey to appear and disappear inside. Reserve a deep enough interior and a clear threshold for both directions. Keep the Herbalist loft. First fit the doorway to the existing sweep, then retarget the parent clip if required.

## Materials and reuse

Use a **1024² Quarter set**, one 512² quadrant per hero. Standard and active base colours use matching UVs and the icon palette, with a subdued dark roof and light accents flipping to a brighter light roof and dark accents. Give the Quarter its own normal, metalness, gloss and AO. Reuse repeating material patches within UV1, pack non-overlapping AO islands on UV2 and lay out real emissives on UV3. Follow [shared AO packing](shared-atlas-ao.md) for gutters, variant reuse and separate storage islands. Inspect mip bleed and compare the result in matched game views.

The Herbalist uses the top-left cell on both B sheets and the Quarter N/M/G.
Both building materials bind `CSC_APOTHECARIES_AO`. Its top-left
512² cell contains 832 separate UV2 islands for the intact house and the
shared Construction and Pillaged shell, including both foundations and the
lined bay. The Apothecary uses the upper right for both paints, N/M/G and
AO2, including bench and Surgeon. The cobbles and scaffolding retain separate
materials. Reserve the lower left for Alchemist and lower right for storage.
All four Landmark materials use the same seven-map 1K set. Use
`CSC_APOTHECARIES_E` and `CSC_APOTHECARIES_2_E` on Worked architecture,
and `CSC_APOTHECARIES_NE` and `CSC_APOTHECARIES_2_NE` on non-emitting
surfaces, including the damaged shells. The two B sheets differ. N, M,
G, O and AO2 are shared. UV3 retains the independent 512²
`CSC_ALL_E` on E only. Native FGX material group names are
lookup keys. Keep them intact even if they end in `_Paint`. Use the AST
Material field for the actual binding. The two hero cobble decals need
independent colour and height pairs. The centre uses the shared court
and fountain sheets.

AO2 uses the lower-right cell for all three storage sizes and the crane.
Keep the small-prop allocation clear when rebaking storage. In top-left
pixels, the basket, herb box, mortar, handcart, planting beds and shade
use [518,848) to [638,1016), with four pixels of padding. The old
496×440 prop region was rotated clockwise and reduced to 120×168.
The fixed and moving doors share the white patch centred on (655,869).
The house and other heroes retain their original AO2 islands. Working
Files holds the merged atlas and updated UV2 in the eight Herbalist
prop and delivery masters. Archive the old AO outside the runtime set.
See [Herbalist state AO](../../tools/blender/csc_model/README.md#herbalist-state-ao).

### Closeout inventory and route

The TileBase XLP contains 34 Apothecaries entries. Eight authored bases, six hero
appearances, four storage appearances, one delivery and one fountain
account for 20. Three additional bases suppress the delivery during Herbalist
damage without adding geometry or materials. The remaining eleven are the two garden assets, four Herbalist
props, three dispensary props and two Alchemist props. There are 22
Quarter geometries, one animation, four Landmark materials and two
decal materials. The 43 Quarter DDS files comprise seven building maps,
four decal maps, eight icon sizes and 24 Strategic View sprites.

| Hero | Standing geometry | Worked scene | Service scene | Construction | Pillaged |
|---|---:|---:|---:|---:|---:|
| Herbalist | 1,714 | 2,412 | 2,632 | 2,668 | 2,100 |
| Apothecary | 2,003 | 2,265 | 2,721 | 2,170 | 1,916 |
| Alchemist | 2,077 | 2,279 | 2,498 | 3,083 | 2,143 |

These are exported vertices per visible instance from the native hero
audit, including hero attachments and decals in the scene columns. Exclude
the district, storage, base-mounted door and donkey. Both appearances
share the Construction and Pillaged totals. The current AE layouts place the Alchemist
bench at the same position and rotation in both variants. The earlier
Service view with the bench around the tower predates that edit.

Use the same TurnPine on Classical 03–06. The old 04 Garden_10 clipped
the sled at frames 191–212. The delivery, donkey and crate of herbs each
use Worked only. This stops the route when the district (storage) is
pillaged. The Herbalist can be damaged independently. Its city damage
flag selects the matching `_No_Delivery` layout at priority 2, above the
priority 1 three-Service appearance. With the Herbalist out of operation
the storage roof reverts to standard. A working Herbalist needs no active
Service to run the internal delivery. Damage to another hero alone does
not disable it.

After AE changes to Classical 03–05, run
`python project/tools/art/stopped_deliveries.py --quarter APOTHECARIES --write`.
Edit only the original layouts. The Quarter audit checks the copies,
classifier, priority and state visibility. The copies omit the animated
rig, including its crane and moving leaves. They keep the same roads,
storage and props. Base 06 shares the layout of 05.

Use the gameplay event `GameEvents.BuildingPillageStateChanged` for both
damage and repair. A direct FireTuner `SetPillaged` call did not raise
`Events.BuildingChanged`. Test district damage alone, Herbalist damage
alone, both together and each order of repair. Observe a moving delivery
after repair. Test Strategic View with one hit per update as well as a
batch. The three levels and all twelve district/building state references
share `CSC_APOTHECARIES_BuildingChain`. A simultaneous three-building
FireTuner update produced overlapping sprites in the earlier review,
whereas separate hits each showed one damaged sprite.

Follow the [3D completion checklist](../../tools/blender/csc_model/README.md#finish-a-3d-asset-on-shadow).
Under `Desktop/Working Files/3D Art`, use the two building folders in
`APOTHECARIES` and retint from `APOTHECARIES/Atlas/CSC_Atlas_B_APOTHECARIES_2k.xcf`.
Keep the 2K XCF editable. Reduce the complete colour sheets in sRGB to
1024² with mips. Use the original filenames in `Textures` for all seven
runtime DDS sources, including `CSC_APOTHECARIES_B.dds` and
`CSC_APOTHECARIES_Alt_B.dds`. Full-size test exports are temporary.
The old Herbalist-only repack predates the Apothecary.
Preserve existing UV2 for tint changes. Re-export both meshes after a new bake.

Use the Firaxis browser as the broad search index. Keep a small proven list with identity, package/library, era/DLC, extents, pivot, material dependencies, state behaviour, screenshot and known pitfalls. Keep editable CSC masters, custom variants and their atlas allocation history. A catalogue hit alone does not establish suitability for a TileBase. Reuse the native dependency directly when it works. If visibility fails, prefer a suitable substitute, then a state-only CSC AST referencing native geometry and materials. Count the extra entry. Never change the Pantry.

Bundle a bespoke nearby detail only if it can share the support height and retain separate state control. Give distant or reusable pieces independent attachments with useful pivots and test terrain follow. Choose culling by role as described above. A unique mesh may sample an existing atlas. Track visible triangles, exported vertices, material groups, placed copies and new asset identities separately. Keep the existing 1,800–2,200 exported-vertex target advisory for bespoke hero work. Review the full tile as well.

### Allocation agreed on 19 December

Pack Herbalist top left, Apothecary top right, Alchemist bottom left and storage S/M/L together bottom right. Pack bespoke integrated details with their building. Use the existing shared atlas for reusable CSC props. Check existing patches first. Either ImageGen or procedural artwork is acceptable for new prop textures, subject to visual approval at gameplay scale.

## Repeatable checks

From the repository root, point the audit at the **source project** under review. Supply the SDK directory containing `Assets` for native visibility checks.

```powershell
$mod = "Civ Supply Chains"
$pantry = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization VI SDK Assets\Civ6\pantry"
python -B project/tools/art/audit_quarter_bases.py --mod $mod --quarter APOTHECARIES --pantry $pantry
python -B project/tools/art/audit_quarter_bases.py --mod $mod --pantry $pantry --ancient-only --strict
python -B project/tools/art/test_audit_quarter_bases.py
python -B project/tools/art/test_quarter_density.py
$out = "$HOME\Desktop\Codex\Quarter-base-review"
python -B project/tools/art/prepare_ancient_bases.py --mod $mod --out $out
python -B project/tools/art/quarter_density.py --hex "$out\hex.json" "$out\bases.json" --check-herbalist
python -B project/tools/art/quarter_density.py --hex "$out\hex.json" "$out\bases.json" --check-ancient
$con = "$out\construction"
python -B project/tools/art/prepare_ancient_bases.py --mod $mod --out $con --state Construction
python -B project/tools/art/quarter_density.py --hex "$con\hex.json" "$con\bases.json" --check-hex
& 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe' -b --factory-startup --python-exit-code 1 --python project/tools/blender/review_quarter_base.py -- $out CSC_APOTHECARIES_Ancient_Base_02 --hero CSC_APOTHECARIES_Herbalist --plan
```

The Construction command isolates Apothecaries Ancient 01. Use the same Blender command with `$con CSC_APOTHECARIES_Ancient_Base_01 --plan` after the double dash. The hex check reports above-ground solid triangles crossing the actual guide, including temporary supplies. It excludes decals. Review the 50-unit river margin separately and allow normal culling.

The full Apothecaries check expects all eight rows, including Ancient 02. Use `--quarter BAKERS` or `TAILORS` for controls and `--strict` to fail on findings. Add `--blp <path-to-CSC_Tilebases.blp>` to check cooked entry names and scan for guide references. The byte scan supplements the XLP and AST checks. A clean result covers only the specific fields below.

| Check | Existing coverage | What still needs review |
|---|---|---|
| Base selection | [Quarter audit](../../tools/art/audit_quarter_bases.py) checks expected building sets by era, priority, three-way rule and intervals, roads, storage and delivery references, selected XLP/AST resolution, empty-base CON models and flag presence, Apothecaries tint and B/C cottage visibility | Actual art-era selection, flag colour, equipment, layout, damage, props left in openings and in-game transitions |
| Hero variants and states | Same audit checks Apothecaries’ variant counts, active rule names and interval presence, prints direct group visibility, checks known Herbalist prop sources and culling | Classify bundled groups and all other attachments, nested overrides, terrain follow and observed state. The checker cannot infer prop roles from one merged group |
| Model, roads and budgets | `blender/csc_model/validate.py` checks recipe geometry, UV layers, intersections and sampled road masks. `blender/scene_export/asset_contract.py` checks declared states | Verify saved AST after export. Check storey heights independently of the roof. The attachment helper can start OPTIONAL. Inspect effective alpha, yard readability, lane clearance and actual exported counts |
| Reuse, maps and cook | The Quarter audit lists local Worked hero material slots and source DDS sizes. `blender/verify_prop_library.py`, `art/audit_art_orphans.py` and `art/audit_legacy_emissive.py` cover specific inventories. `quarter_contracts/validate_quarter.py` covers naming and data conventions | Check atlas ownership, final channel binding, UV2 bake, UV3 glow, dependency closure, cook log and installed package. A terrain preview or AST render cannot establish night or live culling |
| Animation | `tools/art/check_delivery_road_alignment.py`, `validate_delivery_door.py`, `validate_delivery_deck.py` and `check_delivery_hidden_reset.py` cover specific previous trials | Retarget measurements to the new assembly. Inspect the entire loop on level and sloping terrain with both hero variants |
| Final approval | Reconstruct the saved assembly and compare matched views | Inspect with neighbours first at **vanilla maximum zoom**, day and night. Also check a slope, several angles, both build orders, all Service masks and the construction → worked → pillaged → repaired sequence. Extra zoom is diagnostic |

## Herbalist architecture and state review

The lane leads to a working house with an open preparation yard. Raw herbs move from baskets to the shade and drying racks, then to the mortar, jars and Shrine delivery cart. The loft is also the herbalist’s home. A single warm light behind the suspended herbs and smaller side windows signals occupancy. The broad stone foot, continuous timber corners and taper support a projecting roof. This is a fictional early workshop. The oversized mortar and blue roof carry the occupation and Quarter identity at gameplay scale.

Both intact variants share geometry. The mortar, basket and cart also allow Unworked. The pots use `CSC_ALL_Pot_Orange_Worked` and `CSC_ALL_Camp_Pot_Worked` to retain the native appearance without their inherited construction or damage states. See the [procedural recipe notes](../../tools/blender/csc_model/README.md#herbalist-and-incense-bearer).

The Herbalist foundation was revised on 22 December 2026. The original stone
plinth ended at Z = −5. The shared [footings](../../tools/blender/csc_model/recipes/herbalist.py)
continue all eight sides to −30, the doorstep to −16 and the five awning
and rack supports to −18. The threshold stays at zero. Compare floor breaks
and wall heads against the Wind Mill house (37.5 and 60) and Bakery (35 and
65). Uniform scaling preserves the arch, taper and windows. At 78% the
Herbalist reaches 37.44 and 59.28, with the roof at 85.8. The 75% Apothecary
reaches 38.25 and 62.25. Keep buried support depth and road access.
The stone repeats in two bands beneath the old edge. All 78 new triangles
in each state have baked UV2 and dark UV3. The AO pass preserves UV1 and UV3.

The Pantry Library (`DIS_CMP_Base_Library2`, mesh `Library031`) has a broad
lower ring at −31.92. The Herbalist follows the local [Wind Mill](windmill-tower.md)
depth of −30. The Workshop and Market have multiple levels of support with
minima of −21.23 and −21.96. These are local FGX measurements. Check the
buried [surface probes](../../tools/art/heroes/CSC_APOTHECARIES_Herbalist.json)
in both states and inspect the doorstep and post feet on a river bend and
slope in game. The earlier game captures predate this change.

| State | What to check in the saved assembly and in game |
|---|---|
| Construction | Exposed floorboards, partial rear roof and two scaffolds. Check for clean plaster and uncharred timber. No stall cloth, plants, stock, smoke or debris on the hero. |
| Worked | Check the loft over the widened ground floor. The door pot clears the threshold. In the Service variant the cart reaches the road. |
| Night | Compare the upstairs amber windows with nearby fillers. Herbs and mullions should remain dark. Keep the workshop and detached equipment unlit. |
| Pillaged | The shared shell loses the scaffolds. Smoke rises behind the surviving front-left loft wall. Five `CSC_ALL_Single_PIL_Decal` attachments cover the roof losses, awning and rack. The sixth follows the mortar table’s own pivot. |
| Repair | Smoke and debris clear, and current Service conditions select the roof colour and cart again. |

The Wind Mill and Textile Workshop share geometry across Construction and Pillaged but bind materials separately by state. Follow their example on both Herbalist variants. Leave `BurnMaterial` empty on the construction shell and scaffolding. Bind `DefaultBurnMaterial` only on the visible Pillaged shell. Compare the upper plaster, rafters and scaffold at the same camera angle. A clean site without smoke or debris can still have a scorched building.

Use the full Quarter audit for both Herbalist variants. It checks group visibility, burn and emissive bindings, props and debris pivots. Visual review still determines scale, alignment, light spill and whether the transition reads clearly.

For pillage calibration, measure the decal planes in the exported FGX. The Wind Mill’s five large planes and the Textile Workshop’s four `PIL_Base` planes span 135–150 × 77–85 model units. Both overlap at the building perimeter. The Workshop adds smaller, individually fitted patches for lost equipment. The reusable card spans about 100 × 50 before scaling. The Herbalist scales the original roof references by 0.78. Its west, front and east spills use 1.0452, 1.092 and 1.1232. Use 1.0062 under the awning, 0.5928 at the rack and 0.62 on the independently scaled table. Check the combined visible rubble against the road and surviving buildings.

The Herbalist smoke starts at (8.09, −193.03, 37.05) in tile model units, behind the west pier. The front sill, jambs and lintel now frame an open bay. Keep the floorboards visible through it. The side and rear vents have open frames too. The door, threshold, square ground-floor window, plaster, band and supporting walls come from the same recipe functions as Worked. Inspect the plume in motion alongside the shared construction shell.

Run the [custom hero checks](../../tools/art/heroes/README.md) on both variants. The full audit includes the separate native geometry command. Compare actual window positions, paint and frame openings against Worked before approval. The previous shell with a clipped dark panel failed the opening check even though its state bindings were correct.

The western filler carries two herb boxes in Ancient and Classical 01 and 02.
Match by asset and location because AE renamed some points. The wooden deck
is at 13.11 local units with a parent scale of 0.88. The box feet extend four
local units below the pivot, or 1.88 scene units at scale 0.47. The deck may
meet the skirt anywhere from the feet to the pivot. Check vertical contact
and the L-shaped footprint independently within 0.05 scene units. Preserve
Henno’s separate heights for East_18 and the revised Ancient 02 flag string.
Keep normal culling and inspect contact again on uneven terrain.
