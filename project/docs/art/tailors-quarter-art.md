# Tailors’ Quarter

## Tailor and Sacristan

Pair 16 develops Henno’s 14D choice into a finished cloth merchant’s house.
The steep, curved gable, gilded scissors and paired fabrics above the door
distinguish it from the open working terrace of the Textile Workshop.
Keep the timber finials plain. The left dormer and front oriel light up at
night. A violet flower box with a gold rim sits below the bay’s angled panes.
The projecting hex sign points 45° toward the kiosk beside the shop. Its
roof matches the house in both appearances. Standard displays folded cloth.
The Sacristan stocks vestments with a matching consignment on the road cart.
Three cobble circles mark the storeroom, entrance and sales counter. Fans
of stone beneath them follow the road and wrap around both front corners.
See the [production recipe](../../tools/art/tailor/production.md) for the
saved assemblies, vertex counts, damaged walls and review procedure.

## Textile Workshop

**Gallery 29, 25 December 2026.** Henno chose option 05. The two public
Workshop assemblies use pitched roofs, inset stairs and a drying terrace.
Standard hangs five violet lengths. Service hangs five plain canvas sails
using the sailrack's CSC_ALL_Props_01 material. The upper room has three lit windows,
two facing the rear and one facing the terrace.
The downstairs opening stays clear. A narrow, patterned hanging folds
over the terrace rail to the left of the entrance.

The distance from the entrance to the road edge fell from 44.89 to 25.92
model units, with 13.71 left at the stair corner. Both appearances use
a small chimney wisp at 80% scale. The cart stays on the road. The Tailors
delivery clip follows the moved entrance and rejoins the old route before
the crane transfer. A barrel touches the wall on the left
as workers enter. Two new patches trace movement at the stair foot and
between the loom and loading spot. The shared post takes Rugs in the
standard yard and drying sailcloth in the Harbor alternate. The alternate
retains the reversed roof palette and adds a long open cart with three rolls.

The hall, active terrace cloth, loom and dye rack use 1,981 vertices.
The FGX holds 80 more for the hidden fabric option. The cart adds 216
for a Service total of 2,197. The 1,547-vertex shell takes another 56
for the stock and 588 for both Bakery scaffold sections in Construction
(2,191 total), or 166 for fallen rafters and tiles when Pillaged (1,713).
These figures exclude shared props. Both states retain the window frames.
The 68-second delivery still brushes existing roadside foliage farther
along the route. See the [review record](../../../memory/hero_reviews/CSC_TAILORS_Textile_Workshop.json)
and [export recipe](../../tools/art/textile/README.md).

The archived ASTs and their two geometry pairs are suffixed with `_old`.
The original four kit materials point to the two archived B sheets. The
new pair uses the two public B names and a common normal, gloss, metalness,
AO2 and window layout. Only the reserved E cell changed. The Stage 2
property, priority and Landmark entries keep their existing public IDs.

## What should the player see?

At vanilla maximum zoom, the player should spot **a loom turning threads into
a broad sheet of cloth**, then see where the finished cloth goes. In the
current Quarter even the small cottages have wheels, fibre baskets and cloth
on poles. The strongest distinction is the striped panel on the Workshop's
tilted frame. Preserve its visibility and make the shape of the building
explain why the loom is there.

### Approved Standard composition

The courtyard-house reference established the stone receiving room and
the two violet hips. The later terrace comparison established the open
front half, inset stairs and timber banister. The shelter frames the
inclined loom. The two cotton baskets sit by the loom and under cover.
Use (17, −169, 0) at 48° for the building and leave the cart on the road.

### Why this room fits Construction

- [The Hellenic Centre for Research and Conservation of Archaeological
  Textiles](https://artextiles.org/en/node/189) describes upright looms with
  a cloth beam above, a dividing rod and weights tensioning the warp below.
  That gives us a large, legible tool available in antiquity. Use hand
  spindles for any close spinning detail. The existing district wheels can
  stay where they are.
- [Dorina Moullou's study of Olynthus, pp. 18–23](https://artextiles.org/sites/default/files/Arachne%20Volume%204.pdf#page=18)
  finds most probable weaving locations inside rooms, often lit from a
  neighbouring court or portico. A few were in sheltered open areas. Keep
  the room behind the frame and make its opening wide enough to light the work.
  The cut-back eave and oversized loom are concessions to the game camera.
- [UCL's discussion of Egyptian workshop scenes](https://www.ucl.ac.uk/museums-static/digitalegypt/textil/tools.html)
  places yarn preparation and weaving together and discusses thread on wall
  pegs. Give the return wall one row of looped yarn. The purpose of those
  ancient loops is debated. [Kenoyer's Indus evidence](https://www.harappa.com/sites/default/files/pdf/Kenoyer2004%20IndusTextilesfinal.pdf#page=3)
  also supports spinning and varied thread production. These are comparisons
  across regions, with different looms and dates. The proposed building is
  an original synthesis for a shared district.
- [The Berenike sail study](https://doi.org/10.1111/j.1095-9270.2001.tb01368.x)
  interprets reinforced first-century CE cotton fragments as sail remains.
  Borrow a couple of broad crossing reinforcement strips for the exposed
  end of the Dockmaster's load. The cart and its load arrangement are invented.

## One building, two appearances

The [gameplay definition](../../../Civ%20Supply%20Chains/Data/CSC_Q_TAILORS.sql)
unlocks the Workshop at **Construction** in the Classical era. Craftsmanship
unlocks the Quarter itself. Cotton, flax and sheep are the three core Base
resources. Silk, dyes and silver belong to the specialty list. Use a single
neutral fibre basket to stand for whichever supply is available. Keep a
small finishing vat subordinate to the loom. Avoid suggesting dye supply
is required. The [Civilopedia](../../localization/CSC_TAILORS_TEXT.md)
describes the local and maritime customers.

1. **Receive and prepare.** Keep the left approach and a deep, screened
   loading passage clear. Put bulk bales under cover at the back. A worker
   can carry prepared yarn along the inner wall to the loom without crossing
   the sled route. Run a worn path from the road to the door with a short
   branch to the working position. Leave grass and open ground around it.
2. **Weave and dispatch.** Keep room for a standing weaver in front of the
   frame. Show one folded length or bolt at the side. The Tailor turns
   bolts into everyday garments at a public counter. The Fashion House
   selects finer lengths for fittings. Reserve dress forms, shop displays
   and garden appointments for those later buildings.
3. **Supply the Harbor.** Keep the ordinary loom and work visible. Add a low
   loaded cart on the front road with stout, pale rolled canvas and a
   reinforced fold showing. Keep it clear of the loom and the internal
   donkey route. Test the existing quarry cart and sail stack first. No
   full sail across the façade. The earlier kit brief called for a wholesale
   sailmaking change. This proposal follows the current additive Service rule
   while keeping the old canvas cue.

The Dockmaster needs Naval Tradition, adjacent improved Base supply and the
qualifying adjacent Lighthouse in a Harbor. The Stage 2 requirement set feeds
`CSC_TAILORS_STAGE_2_EFFECT_PRODUCTION`. The Lua mirror writes its `_ART`
property. The `_ACTIVE` range selects the priority 1 Workshop `_2` entry over
priority 0. The whole district's 06 condition is separate.

**Structure and light.** Carry the gallery posts on the first-floor band
and tie the hipped roof into the plates. The loom has its own uprights.
Keep the plastered returns and soffit visible from inside. Project the amber
work light across the rear receiving-room window and wall. Keep the yarn
loft dark. In damage retain the jambs, footings and surviving roof bearings.
Expose the lined interior and fit debris to the missing bay, loom and roof.

**Roof colours locked by Henno, 24 December.** Match the existing Workshop
tiles and ridge caps in both Tailors B atlases. Standard keeps the darker
violet tiles and lighter ridge. Dockmaster keeps the pink tiles and darker
purple ridge. Sample the kit directly when painting. The concept approximates
these colours.

## Checks against the saved kit

Working tree based on `c9ffc44b`, including local AE and ArtDef edits.
Strict Tailors base audit reported zero findings. Static Worked studies
used the current ASTs, flat review-only Pantry Hex, district tint and the
same orthographic camera for every comparison. The Workshop sits at the
near edge. The door opens toward screen left, the loom faces the camera
and the service cart occupies the short road in front on the right.

| Classical base | Neighbours | Road and storage | Centre and moving delivery |
|---|---|---|---|
| 02 | Workshop alone | 02, M | Well, no sled |
| 03 | Tailor left | 03, L | Well, textile sled |
| 04 | Fashion House right | 04, L | Plain fountain, textile sled |
| 05 | Both | 05, L | Needle sculpture, lamppost, textile sled |
| 06 | Both, all Services | 05, L_2 | Needle sculpture, lamppost, textile sled |

The [lamppost](quarter-emissive-atlases.md) appears with the sculpture.
The unloading lantern is the only light on the L storage building.

The archived kit FGX has 1,155 building vertices and 414 fixed equipment
vertices. The standing building spans about 125 × 104 along the district
axes, reaching Z 82.8. The equipment reaches Z 29.8 and extends to Y −232.3.
These are raw mesh bounds, useful for comparison only. Compare the next
blockout to the Bakery and Wind Mill house by floor break and wall head.
Test the actual [68-second Tailors delivery](delivery-assets.md) at native
scale before fixing the passage, door timing or roof. Henno allows adapting
the route and doors to the new building as for the Herbalist. The images use bind
poses and approximate compound attachment rotations. They establish neither
motion clearance nor river, slope, culling or live selection behaviour.

### Reference views to reopen

On Shadow, use the [Firaxis browser](../../tools/blender/csc_model/references/README.md)
and `Desktop/Working Files/3D Art/TAILORS/Review/References/CSC-Textile-Research-20261224`. The local sheets
`pair.png` compares the original kit Standard and forced Dockmaster on 02.
`layouts.png`, `kit.png`, `play.png`, `study.png` and `surfaces.png` cover
the district, icon inputs, relative native sizes, clay and paint, and B/N
comparisons. The individual views retain the camera and plan detail.

| Worked AST | What to compare |
|---|---|
| `DIS_PRD_Workshop` | Z 73.47. Projecting timber survives in clay against a dark opening. Aim for that clarity with warp and cloth. |
| `DIS_PRD_FillerShopA` | Z 72.71 with a 44 × 40 plan. A tall roof alone barely distinguishes a trade from filler. |
| `DIS_COM_Shop_B` and `DIS_COM_Market` | The awning and rolled stock suggest retail. Keep the Workshop's vertical tension and visible working gap. Save the counter for the Tailor. |
| `DIS_PRD_Base`, `DIS_PRD_BaseA`, `DIS_COM_Base` | Use painted boards, tile courses and woven borders with aligned normal detail. Spend geometry on the open bay and the gap under the warp. |

### Preserve the originals at replacement

Keep the saved AE placements and the revision 11 editable masters. At the
Workshop swap, retain the two ASTs as `CSC_TAILORS_Textile_Workshop_old`
and `CSC_TAILORS_Textile_Workshop_2_old`. Preserve the shared-by-both main
FGX/GEO pair and the Workshop's `_PIL_Decals` pair under corresponding
`_old` stems. Keep their references resolvable, including the old atlas
appearance. Preserve internal native bindings. Leave common Level 1 shell,
decals, props, other kit consumers and strategic-view names alone.

Give the new pair the original public names. Check both TileBase XLP
entries and Landmark selections so neither old assembly is selected.
The similarly named Building entry links to Strategic View. Avoid a global
rename. Repeat the dependency check separately for the next hero.

**Concept 01 rejected.** Henno rejected both images in
`Textile-Workshop-concept-01.png` and requested a simpler prompt for other
image models. Gallery-02 supersedes that study and Courtyard-01.
