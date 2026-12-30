# From the Firaxis Pantry to a kit-free Stonecutter

19 December 2026 · Local SDK study and Blender experiment · Concept review

## Repeating the comparison

The [reference browser](../../../tools/blender/csc_model/references/README.md)
puts the standard and expanded workshop studies beside individual Pantry
models. The first collection covers 43 native models. All 21 overlapping
references agree with the earlier CSV on vertex and triangle counts and
on top Z within 0.1 unit. The Workshop reaches 73.47 and the Water Mill
103.2 above ground. Both CSC studies reach 110. Use a range of native
examples before attributing a crowded upper floor to overall height.
Compare the clay silhouette with the painted view to isolate texture density.

## Decision for the next prototype

Try a distinct working silhouette for each occupation and share construction methods, paint and scale across Quarters. Keep the existing kit and the first Stonecutter as controls. The experiment is evidence that an original building can fit the vertex goal. Whether it fits the game visually still needs a vanilla max-zoom check and Henno's review.

The useful unit of reuse here is a wall panel, an opening, a roof course or a material patch. Let the occupation determine how these pieces fit together. A mason needs clearance to pass a block through an arch, room to swing it and a place to split it. Those needs determined the new yard. Designing a different facade for every building before testing more occupations would be premature.

## Evidence

I read the [two](building-geometry-catalogue.md) [catalogues](geometry-catalogue.md), the [pattern summaries](building-geometry-patterns.md), [measurement audit](art-performance-evidence-review.md) and later [Market](firaxis-market-study.md), [Library](firaxis-library-study.md) and [guidance](firaxis-guidance-review.md) studies as one body of prior work. This pass used a fresh extraction of 30 deliberately chosen base-game examples from the installed SDK's Civ6/pantry. The sample favours production buildings, early district buildings, quarry equipment and nearby clutter. It cannot establish an all-game average or a GPU cost.

The table reports visible non-decal groups in the Worked state, including all their source positions without clipping foundations. Positions and positional components group coordinates rounded to 0.001 source units within each mesh. Components use shared indices or grouped positions respectively. Both are diagnostics. They do not reconstruct an artist's construction history.

| Pantry asset | Vertices | Triangles | Positions | Indexed / positional components |
|---|---:|---:|---:|---:|
| DIS_PRD_Workshop | 1,002 | 519 | 419 | 242 / 36 |
| DIS_COM_Market | 480 | 294 | 223 | 94 / 17 |
| DIS_CMP_Library | 999 | 537 | 417 | 231 / 30 |
| DIS_ENC_Stable | 1,322 | 663 | 488 | 328 / 42 |
| DIS_PRD_BlacksmithA | 180 | 102 | 84 | 39 / 3 |
| IMP_Quarry_AN_Bldg | 162 | 102 | 60 | 33 / 2 |
| IMP_Quarry_AN_Leanto | 254 | 148 | 116 | 56 / 11 |
| DIS_PRD_HandCrane | 408 | 240 | 154 | 84 / 12 |
| DIS_PRD_HandCraneA | 354 | 240 | 154 | 60 / 12 |
| DIS_PRD_StoneBlockB | 20 | 10 | 8 | 5 / 1 |
| IMP_Quarry_AN_Block_A | 64 | 30 | 20 | 17 / 1 |
| IMP_Quarry_AN_Sled_A | 278 | 146 | 102 | 65 / 5 |

### Which shapes earned geometry?

- **Workshop.** Its low, broad lower roof and smaller raised roof survive in clay. So do the fanned planks and uneven timber enclosure. Classifying the detached fence by component centre X ≥ 125 in this FGX picks out 19 narrow uprights of 25 vertices each and two rails of 52 each. The fence alone accounts for 579 vertices and 299 triangles, or 58% of its vertices. The remaining 423 vertices and 220 triangles include the workshop, canopy and loose timber. A budget measured for the whole mesh is a poor proxy for the cost of the walls.
- **Quarry.** The building and lean-to have related uneven board ends and bent roof lines. The high roof component in each uses 126 vertices. The building's lower component uses 36. Planks and the red door appear in base colour. Use a few cuts to change an edge, then paint the interior divisions. The detached quarry block has broad, uneven chipped corners while the production district's StoneBlockB looks like a braced crate despite its name. Inspect the render before assigning a role from a filename.
- **Market, Stable and Blacksmith.** The Market roof sweeps into a heavy edge, while a raised awning and rolled textiles keep their depth. Its crate braces and windows largely disappear in clay. On the Stable the clay fence becomes a continuous sheet, so material masking matters. The Blacksmith uses tilted posts and an unequal roof, even at 180 vertices. The trial uses a shallow change of pitch and a dropped centre across the ridge. A single fixed gable angle would miss this family of shapes.
- **Materials and scale.** Warm timber, light wall planes, dark openings, a roof colour and isolated highlights divide the view even in unlit base colour. Repeating the same treatment everywhere would erase important distinctions. The simple quarry shelter, richly coloured Market and workmanlike Workshop have very different contrast. Preserve the deepest dark near the action and use separate references for hero buildings and fillers. Many fillers extend to Z = −40. The Workshop extends from about −21 to +74. Frame above-ground mass separately from the terrain skirt.
- **Seams and shading.** Both hand cranes give the same unordered triangle positions at three decimal places, yet their FGX counts differ by 54. At five decimal places, combining position, normal and UV1 yields 332 vs 338 distinct tuples. Adding UV2 gives 400 vs 344. This implicates UV layout in much of the difference without explaining every stored vertex. The Workshop, Market and Library have 40.91%, 36.85% and 38.55% of nondegenerate face corners more than one degree from their geometric normals. Preserve deliberate shading. Neither blanket welding nor one flat quad per apparent island follows from the data.

### Paint and UV evidence

Resolved AST and material bindings show that the Library's 843-vertex Campus group and 156-vertex foundation group use different base maps but share DIS_CMP_Base_A for AO. This is a concrete benefit of reading the AST. For each group below, coverage is a 1024² texel-centre estimate of the union of triangle interiors. Reuse is summed absolute UV area divided by sampled union. Full-square and duplicate-square checks give 1 and 2. Sampling error around thin triangles can take the ratio slightly below 1. This is neither a mip test nor proof of zero overlap.

| Group | UV1 union | UV1 reuse | UV2 union | UV2 reuse |
|---|---:|---:|---:|---:|
| Workshop | 11.745% | 3.59× | 0.960% | 0.98× |
| Market | 10.062% | 4.05× | 1.413% | 1.00× |
| Library, Campus group | 17.071% | 4.51× | 2.059% | 1.01× |
| Quarry shelter building | 2.632% | 1.98× | 2.297% | 1.00× |
| Quarry four-block pile | 0.411% | 4.96× | 1.487% | 1.00× |

The Market agrees closely with the corrected September study. Retire the early catalogue's 3% figure for coverage. Do not copy any of these percentages as atlas budgets. The Stable has 132 vertex records with UV2 outside the unit square. Its wrapped coverage diagnostic is unsuitable for an AO conclusion. The plate renders are Blender approximations with emission off and bind-pose machinery. Per-cell framing normalises size for shape inspection.

## What changed in Blender

[Panels](../../../tools/blender/csc_model/panels.py) adds gridded surfaces, a sampled arch path and roof courses with controllable pitch change, sag and ridge inset. The existing profile sweeps remain useful for continuous solids. In this experiment a common procedural colour and normal atlas paints wall joints, arch windows, tile courses, iron bands, pegs and wheel spokes. The portal, stepped arch ring, overhangs, block corners, mast, slings, wedges and wheel rim have depth. No native mesh, native texture or CSC base building went into the new subject. The grass, roads, lighting and cameras belong to the review setting. Tailors' neighbours appear only in the scale checks.

This is a low-poly-first test. A procedural height field produces aligned paint and relief. A detailed high-poly master was not baked down to the trial. A separate local AO bake uses 437 padded UV2 islands across both states, and a 0.5 multiply factor. UV3 reserves a small neutral area for this non-emissive trial. All subject parts share one test material. The 1024² maps and UV3 convention are provisional.

| New assembly | UV-split vertices | Triangles |
|---|---:|---:|
| Hall | 816 | 478 |
| Swing crane and load | 464 | 270 |
| Splitting bench and chips | 362 | 192 |
| Slab rack | 80 | 40 |
| **Standard** | **1,722** | **980** |
| Additional wall shipment | 240 | 128 |
| **Expanded** | **1,962** | **1,108** |

Measured with the project's decode_mesh on the reopened blend, including UV1, UV2 and UV3, with static weight checks disabled for this unrigged concept. All bespoke assemblies count. There are no exempt references on the subject and no bespoke ground decal in the count. The previous standard spatial study measured 4,106 vertices with its available UV seams, excluding preview bevels and before final AO. The designs differ, so this is not an isolated savings estimate for one technique. The standard falls below the planning band and needs no padding. The expanded scene falls inside the band.

Independent review of the first pass identified roof competition, ambiguous cargo, a rack hitting a pier and a wheel clipping its plinth. The revision reduced the tile contrast, cut the stone corners, separated the rack and raised the axle. Final self-checks found no intersections across the five assemblies or against the borrowed neighbours, and no degenerate UV triangles. The strongest road sample under projected geometry reached 0.322 alpha in a feathered margin. These checks do not certify every internal join or moving clearance. At the smaller view the crane and open arch survive most strongly. Stone splitting remains less obvious. Keep the large light slab ends and avoid filling the dark doorway.

## Local evidence and next test

The parked studies on Shadow are in `Desktop/Working Files/3D Art/STONEMASONS/Stonecutter/Studies`. Keep the three folders together. The original concept and neighbours are in `CSC-Stonecutter-20261218`. The first five exploratory revisions were retired. In `CSC-Pantry-Study-20261219`, open `review.html` for the comparisons. The source inventory and hashes are in `jobs.json` and `inputs.json`, with measurements in `assets.csv` and `groups.csv`. The scripts and checkpoint are beside them. Extracted SDK data and study renders remain local.

The original checkpoints describe the December trials. For a new run, copy the three sibling folders to a fresh directory under `Desktop/Codex` first. Some scripts write beside their inputs. See the [modelling toolkit](../../../tools/blender/csc_model/README.md#rebuild-on-shadow) for the current reference paths.

Keep this a separate study. A next trial on a different occupation should reuse the panel code and material method, changing the main outline and the working opening. Compare at vanilla max zoom before making this a new default. Production still requires agreed asset identities, final maps and pivots, state work, rigging, CN6 and FGX checks, AE assembly, cooking and game review. No existing placements or mod assets were changed.

## Follow-up · Hero height and material revision

Henno asked for a stronger distinction from the base fillers. In the matched
Blender site the largest ordinary filler reaches Z 68.8, the first kit-free
hall 73.62 and the old Level 1 Small roof 82.76. These are elevations above
the site's Z 0 ground. Buried footings are excluded. Both the fillers and
the storage building were measured after placement in the Tailors' context.

The [two-storey scale reference](civ6-3d-art-development.md#scale-reference)
measures 109.4165 from the Level 2 doorway to the roof. CSC rounds that to
110 for comparable raised or gabled two-storey buildings. This is a type
reference, not a minimum for every hero. At 83 the broad eave hid most of
the loft openings. At 110 the full storey separates the two roof planes.
The trial keeps the crane, bench, stock and ground footprint at their previous
scale. The hall now has a timber loft with painted louvres and a deeper portal.
The visual priority is a legible roof and working entrance at gameplay size.

The height comparison is in the sibling `CSC-Stonecutter-Height-20261219` folder.
Open `review.html` to switch among all three studies. The rebuilt hall
uses 904 vertices. The standard scene totals **1,810 vertices and 1,024
triangles** and the expanded scene **2,050 vertices and 1,152 triangles**.
The same Blender decoder and provisional unrigged scope apply. No cross-assembly
or neighbour collisions were found. Six roof sections confirmed that the
upper timber plate closes the eaves. Pass three of the new materials has
matched colour, relief and local occlusion checks in Blender. Game material
conversion and vanilla zoom approval remain open.
