# Tailors’ Quarter • Tailor

Research and brief, 25 December 2026. **Pair 08 in game for review.**
The [Textile Workshop](tailors-quarter-art.md) makes lengths of cloth.
Here the player should see **a tailor cutting and fitting everyday clothes
at an open shopfront**. Reserve private fittings and individual luxury
pieces for the Fashion House. At play scale the test is whether the sleeve
and shoulder shapes still read when the shears and stitching disappear.

## What the city needs

The [Quarter SQL](../../../Civ%20Supply%20Chains/Data/CSC_Q_TAILORS.sql)
gives the Tailor a Guilds unlock and a Textile Workshop prerequisite. The
base materials are cotton, sheep and flax. Show cloth arriving from the
Workshop, then the cut piece, the fitting and a finished garment awaiting
collection. Leave the loom, dye bath, loose fibre and drying lines at Stage 2.
The [Civilopedia](../../localization/CSC_TAILORS_TEXT.md) names two ordinary
customers, Markets and Temples. Only the Temple provides the Sacristan
Service. It needs Divine Right, improved adjacent base material and an
adjacent eligible Holy Site with a Temple. The Service adds a Holy Site slot,
10% Faith and one Great Prophet point per adjacent supplied Tailor.

The building's own `CSC_TAILORS_STAGE_3_EFFECT_FAITH_ACTIVE` switch selects
`CSC_TAILORS_Tailor_2`. A Temple order can appear on Base 03. Base 06 needs
all three Services. Do not bind the new equipment to Base 06.

## The historical evidence

| Reference | What to take into the design |
|---|---|
| [Tacuinum Sanitatis, Vienna, c. 1398](https://www.wga.hu/html_m/zgothic/miniatur/1351-400/2italia/09herbal.html) | The tailor measures a customer while assistants cut wool. Give the fitting and cutting space a common working edge. |
| [Horsham shop, Weald & Downland Living Museum](https://www.wealddown.co.uk/buildings/medieval-shop-from-horsham/) | A late medieval shop could combine a broad opening, counter, shutters and accommodation above. The museum explains that the original ground-floor frontage was lost. Treat its reconstruction as a comparison. |
| [Gotō Osamu, Shop Architecture in the Medieval Japanese City, pp. 165–166](https://rekihaku.repo.nii.ac.jp/record/1251/files/kenkyuhokoku_113_09.pdf#page=18) | Street-facing shops acquired built-in counters. Later Kyoto screens show movable displays projecting toward customers. Bring the work out to the customer and leave a path alongside it. |
| [Jost Amman, Der Schneider, 1568, Wellcome Collection](https://wellcomecollection.org/works/dcsdfcbb) | Cutting with shears, seated sewing and a wooden fitting figure. This is a later reference for the work. A simple shoulder form is a useful game-scale shorthand. |
| [Fifteenth-century vestment front, The Met](https://www.metmuseum.org/art/collection/search/461400) | A wide ornamental band and gilt thread give the Temple order a clear material difference. Borrow the contrast and avoid religious insignia. |

## One building, two appearances

**Orientation and identity.** Henno likes the turn away from the road in
`Henno-Tailor-01.jpeg` and wants a unique main house. Keep the house on the
left with its entrance facing the cobbled cutting yard, the open counter on
the right accessible from the road, and the table and dress form in front-left
daylight. Compare the Bakery's road-facing gable and door. Avoid reproducing
the tall rectangular Level 2 house with a rotated ridge or changed dormers.
The supplied illustration establishes orientation. The stair, chimneys, roof forms
and exact door position remain open.

**Blockout 01.** Henno selected the stepped massing and materials of
`Henno-Tailor-02.jpeg` with the open corner shop from `Tailor-Standard-03.png`.
The high plaster room occupies the left part of the stone house. Its outer
stair leads to a landing and a separate upper door. The central roof falls
over the shuttered sewing window. The lower shop has a timber truss over
the open gable, a returning counter and a hanging rail at the street edge.
The three ridges run in two directions. Preserve the bare plaster and the
contrast with honey timber and irregular fieldstone.

**Blockout 02.** Henno asked to follow the supplied image as closely as
possible, steepen the stair, hang a garment from the banister and make
the fieldstone smaller. All three ridges now run parallel. The top door
opens off a wider gallery, with a saffron tunic on its front rail. The
street side has a solid plaster return to carry the clothes. The yard
side has a recessed hatch, tiled hood and a shelf under the counter.

**Blockout 03.** Henno asked for the original open timber and plaster
shop on the right. Keep the house, stairs, paving and work yard from 02.
The low shop now opens toward both the yard and street. The L-shaped
counter leaves staff access beside the sewing window. Ivory plaster fills
the timber gable above the street rail and backs the shelves at the rear.
The 03 review folder compares the two shopfronts from the same camera.

**Blockout 04.** Henno asked to expose more of the stone wall again, flatten
the tiles and bring the roof back into the Quarter palette. The open shop
occupies the footprint of 02. Its front edge moves back 16 units from 03,
leaving 13 units of the sewing room's side wall in view. The plaster gable,
timber posts and two counter fronts remain. The tile painting uses flat,
staggered courses. The slopes retain their pitches from 03. Compare 03 and
04 in the 04 review folder.

**Blockout 05.** Henno asked whether 04 looked too modest beside its Stage 3
peers. In the matched view the narrow plaster room and low ridge made the
upper floor appear small. This study widens it from 36 to 44 units and adds
exposed framing, a projecting three-light window, a rear chimney and a
double-sided shears sign. The matching shears lie open on the cutting board.
Keep the stair, exposed stone corner, flat tiles and open shop from 04.
The Workshop delivery and the saved yard placements stay unchanged.

The highest points above ground in `Scale.png` are 78.5 for 04, 96.3 for
05 including its chimney, 102.8 for the Apothecary and 109 for the Bakery.
Compare the two studies in `Comparison.png` and check the new silhouette
with its neighbours in `Context.png`. The shears and their detail are
review geometry. Plan a painted sign face and simpler edges for production.

The [Blender study](../../tools/art/tailor/README.md) sits at (−160, −37, 0)
and −35°. It retains the placement of 02.
The original Stage 3 cobbles stay in their saved district position. The
door begins at 2.4, the upper floor at 37 and the upper wall ends at 66.
Ridge heights before tile caps are 86, 52 and 44.
The rear is a quiet sleeping space. In production give the upper window
warm light, check the shutter opening with culling and plan an exposed
rafter bay for damage.

**Standard.** Keep dark violet tiles, lighter violet caps and honey timber. Separate the ivory
dress form from the cutting board. One turquoise length drops over the
near edge. Hang the plum and teal tunics on the street rail and place
folded orders on the yard counter. Let the road lead to the counter and
door. Test wear where the worker steps between the board and fitting post.
Check the inherited cobble edges first. Keep the bench top and path clear.

**Sacristan.** Retain that work and invert the roof values as in the
current Service. Keep one long ceremonial garment on the shop side with
a wide pale gold band. Put a matching folded order and tied linen bundle
on a small open handcart at the road edge, visible from above. Its short
bed and cargo should distinguish it from the long sail cart. The present
extra rack and dark form stand on the far grass beside a hedge. Preserve
their sources and test integrating their work back into the shop. The
screen diagram is a proposal. Equipment moves require review at blockout.

## Site, reference and production evidence before the swap

Shadow review folder • `Desktop/Working Files/3D Art/TAILORS/Review/References/CSC-Tailor-Research-20261225`.
Start with `Tailor-context.png`, then `Tailor-current.png`, `Tailor-plan.png`
and `Tailor-materials.png`. The current kit views are background Blender
reconstructions of saved Worked ASTs with Gallery 29 Workshop geometry.
Base 03 uses the same camera and Standard Workshop for the comparison.
These are forced selections, approximate lighting and bind poses. The
Service form has a small compound rotation awaiting AE calibration.
The diagram uses the road's half-alpha contour and illustrative work zones.
The extra Firaxis play and B/N sheets are from the earlier Workshop study.

| Layout | Relationship to preserve |
|---|---|
| 03 | Tailor left of the Workshop on Road 03, well, L storage and textile delivery. Check each hero independently with the other's Service. |
| 05 | Both neighbours, Road 05, needle fountain, L storage and delivery. Keep the diagonal approach open. |
| 06 | Road 05, needle fountain, L_2 storage, delivery and all Services. Check sightlines to the sail cart and Fashion House vehicles. |
| 02 and 04 | Tailor absent. Keep these controls for shared atlas and base changes. |

The strict Tailors base audit reported zero findings on the current kit.
In `street.json`, a **28 × 16** test rectangle at **(−120, −92), 42°** covers
the bend beside the shop. Both wheel samples land on the road and 98.9% of
the rectangle is on its painted surface across 03, 05 and 06. The closest
above-ground sampled vertex of the donkey and sled is about 74.5 units
from the rectangle centre in plan. This uses the Gallery 29 delivery
samples, 2,041 per layout, transformed back to the district frame. Recheck
the final cart including shafts, approach, other vehicles, wear, slopes,
river margins and moving delivery. No new cart or collision pass exists yet.

The [Firaxis browser](../../tools/blender/csc_model/references/README.md)
provides these Worked controls. Use the same named views at blockout.

| Asset | Top Z | Comparison |
|---|---:|---|
| DIS_COM_Market | 82.60 | A small upper volume over an open selling edge. Keep the broad counter and avoid the general goods stall. |
| DIS_COM_Shop_B | 48.14 | The awning alone communicates retail. Shorten its depth so it cannot hide the garments. |
| DIS_PRD_FillerShopA | 72.71 | A compact closed neighbour. The Tailor needs a stronger opening and silhouette. |
| DIS_PRD_Workshop | — | The working surface projects into daylight. Substitute a cut garment for generic stock. |

The existing house reaches Z 109.04, compared with Workshop 92 and
Fashion House 112.95. Both current Tailor appearances share 1,019
house vertices and 571 fixed equipment vertices. Referenced geometry in
the resolved Worked groups adds 298 for the shelter, 48 for stock, 128
for table contents and 146 for the form, totalling 2,210. Service adds
175 for the ceremonial form and 312 for the rack, totalling 2,697.
These figures exclude shared benches, crates, vegetation and decals.
Use current exports when budgeting. Earlier Blender counts predate these
assemblies. Reserve roughly 300 vertices for the delivery and Service
garment by targeting 1,900 for Standard. Recount each native state.

Preserve the current public placements, shared props and Service-specific
table offset for review. The old kit reads `CSC_Atlas_B_TAILORS_old` and
`CSC_Atlas_B_TAILORS_2_old`, common kit N and shared prop sheets.
Only release the public hero IDs at an approved swap. Preserve both
old ASTs and their standing, shell and pillage geometry under `_old` with
valid internal references. Keep common materials and donors for other
consumers. Use painted art in the top-right Stage 3 cell of the new
Quarter sheets. Protect the Workshop, Fashion House, storage and E cells.

## Pair 08 • 25 December 2026

Henno approved the Standard 07 stair and hex sign. The 12 rises occupy
28 units of ground. The Sacristan changes the violet roof and ridge values,
the displayed vestment and the folded orders. The two-wheeled cart shares
a pivot with its load at (−120, −92, 0), yaw 42°. A pale gold Y on the
shop garment matches the tied order. The garment keeps the shared silhouette.
Both versions use the saved Stage 3 paving. The old assemblies, standing
geometry, shell and pillage decals have `_old` names outside the active XLP.

| Native state | Custom vertices | Including shared geometry |
|---|---:|---:|
| Standard Worked | 1,952 | 2,643 |
| Sacristan Worked | 2,196 | 2,887 |
| Construction | 2,088 | 2,274 |
| Pillaged | 1,540 | 1,750 |

The [paired profile](../../tools/art/heroes/CSC_TAILORS_Tailor.json)
and strict Quarter audit passed against the Windows Tilebases cook.
The saved assembly cleared its neighbours and 2,041 body and load samples
on each of layouts 03, 05 and 06. The in-game visualizer used a temporary
Fashion House selection for Sacristan on layout 03. Both appearances were
captured at the same camera at 13:00 and midnight, under construction,
pillaged, unbuilt and returned to Worked. The walk marks are subtle on
the cobbles. A real city gaining and losing the Temple Service, repair
gameplay and slope and river testing remain separate checks.

The editable scenes, seven weighted masters, original paintings, layered
atlases, archived inputs and review material are in
`Working Files/3D Art/TAILORS/Tailor/Pair-08`. Rebuild from its HANDOFF.md
and the [Tailor tools](../../tools/art/tailor/).
See the [hero record](../../../memory/hero_reviews/CSC_TAILORS_Tailor.json).
