# Quarter building art plan

## Architectural progression for new Quarter buildings

**Function comes first at gameplay zoom.** Within the range of historically
plausible materials and construction, choose the shape a player is most likely
to recognise. In the brief, name the first read and the large forms that
produce it. Firaxis's Library uses a columned entrance, symmetrical wings and
a central dome to suggest a civic institution at a glance. Borrow that use of
familiar shapes. Choose forms that suit the particular trade and its era.

At blockout, look at the unlabelled building among its neighbours at play
size. What would a player guess from the roofline, openings, yard and largest
piece of equipment? Let smaller cues confirm the precise trade. The Herbalist's
open drying bay and covered work area suggest processing. The hanging bunches
and oversized mortar tell us what is being processed. If only colour or tiny
props explain the occupation, revisit the large forms before adding detail.

Design the three heroes as related places with different work and customers.
Refinement should be visible in how people handle the goods, how the building
is put together and how it receives visitors. A well-built drying house can
be as carefully finished as a specialist workshop. A specialist may still need
a heavy furnace, strong walls and an open loading yard.

| Stage | What the player should recognise | Possible architectural cues |
|---|---|---|
| 2 · Processing | Raw materials become inputs. Even drying herbs counts. | A shaded working yard, space to unload, drying bays or racks, durable work surfaces and a sheltered store. |
| 3 · Consumer goods | Finished goods are made and available to ordinary customers. | Visible benches, repeated stock, an open frontage or a counter facing a well-used approach. |
| 4 · Specialty goods | A specialist makes or presents something for a narrower clientele. | A controlled workroom, a more deliberate threshold, precise joinery or a few carefully presented pieces. |

These are separate buildings. Stage 4 can appear beside Stage 2 without Stage 3.
Check both pairings and the complete Quarter from the game camera. Explain the
difference in a view where individual goods and fine ornament are hard to see.
Height, expense, delicacy and prop count are unreliable measures of refinement.

Check each building's actual unlock and research plausible structures for the
work. The original stone and timber, exposed framing and stucco sequence is
one solution. Materials can recur across stages and vary across Quarters.
Use period-appropriate ways of spanning, joining, enclosing and finishing
the spaces to convey change. Keep the shared Quarter palette and Service cues.

Aim for **culturally ambiguous default buildings** that could sit comfortably
in many civilizations. Look beyond European precedents for how craftspeople
solve the same practical problems. Choose a coherent construction system and
let the craft give the place character. Reserve unmistakably regional symbols
and signature forms for intentional cultural variants.

### Current model decisions

- **Apothecaries** keeps the [plastered Herbalist](apothecaries-quarter-art.md#herbalist-architecture-and-state-review).
  Its stone foot, timber corners and inhabited drying loft suit an early
  workshop. The Bakers’ blockwork and boarded loft were a comparison only.
- **Bakers** is likely to keep Henno's kit models. Preserve those assemblies.
- **Tailors** will receive unique heroes, beginning with [Textile Workshop
  research](tailors-quarter-art.md) on 24 December 2026. The [Tailor brief
  and site study](tailor-research.md) covers Stage 3 and the Sacristan. Preserve each kit
  assembly and its AE placements under `_old` when its replacement takes
  over the original names. Leave the other buildings live as work proceeds.

This direction supersedes the older assumption that all new historical heroes
start from the same kit. Keep the following production notes for existing
assemblies, the modern kit and their technical constraints.

## Earlier kit and assembly decisions

**19 December 2026** · For the unique Apothecaries’ buildings and new Quarter bases,
use the [current design and validation checklist](apothecaries-quarter-art.md).
It supersedes the earlier kit-only scope and shared building-map assumptions
for that work. Preserve the existing Bakers’ and Tailors’ assemblies.

**Workflow override, 13 October 2026:** [AE owns assembly and placement](ae-owned-assembly-workflow.md).
Alternates retain standard props and add service props. Shared base-building PIL
decals and Henno's manually attached reusable debris replace layout-wide prop PIL
deliverables. Earlier Blender-master/replacement-prop instructions below are historical.

> **Documentation audit — 2026-09-12: Current.** Records the user-agreed reusable kit, roof/beam differentiation, visible chunky occupational props, storage/crane, Industrial Era work and later cultural variants. Open choices are explicitly left open; existing concept studies do not authorize replacing the kit.
> Classification: Art planning. See the [full audit](../DOCUMENT-AUDIT.md).

**Agreed direction: 12 September 2026.** Henno's existing building kit is the foundation for CSC's Quarter buildings. Quarter-specific colour and substantial occupational props will give each building its identity. The base models are essentially finished; any architectural refinements should be minor and deliberate.

This document records the agreed production approach. Individual prop compositions, recolouring methods and later additions remain to be worked out. Earlier generated images are concept studies, not permission to replace the kit with redesigned buildings.

## Why a shared kit

The [Supply Chain Framework](../../../docs/content/design/supply-chain-framework.md) uses recurring mechanics across the eight [Quarter designs](../../../docs/content/quarters/index.md). Shared building families can make those roles recognisable without opening a tooltip:

| Kit family | Supply-chain role | What the scene should communicate |
|---|---|---|
| Level 1, including the smaller-shelter variant | Stage 2: intermediary goods | Base materials being processed into inputs for the later buildings |
| Level 2 | Stage 3: consumer goods | Everyday finished goods, their manufacture and supply to general customers |
| Level 3 | Stage 4: specialty goods | Specialist production using intermediary goods and specialty materials for selective customers |

These are mechanical roles, not three sequential upgrades to one building. Stages 3 and 4 both depend on Stage 2; Stage 4 does not require Stage 3. Preserve recognisable differences between the families across Quarters and eras. Existing function-specific buildings such as the mills can retain their distinct forms.

Architecture communicates the family, roof colour communicates the main yield, and props communicate the industry and the activity at that stage. Predictable placement on the Quarter base reinforces this. Modest rotations and storage extensions can vary the composition where they expose the work and fit the existing layout.

## Base models

**Modern kit — 27 October 2026:** the approved modern Wind Mill now supplies the
reusable `CSC_Level_1_S_Modern` house and fully supported shelter under `3D Art/Level 1`.
The silo is a mill specialisation; trolley-with-sack and pallet-stack are reusable
attachments. Modern buildings and props have separate new shared atlas families.
See [modern kit sources, reuse rules and atlas allocations](modern-building-kit.md).

Use the actual Blender sources as the basis for concepts and prop scenes:

| Source beneath `Working Files/3D Art/` | Role |
|---|---|
| `Level 1/CSC_Level_1.blend` | Level 1 with full side shelter |
| `Level 1/CSC_Level_1_S.blend` | Level 1 with smaller side shelter |
| `Level 2/CSC_Level_2.blend` | Level 2 building |
| `Level 3/CSC_Level_3.blend` | Level 3 building |

The supplied Mac source root is:

```text
/Users/henno.gous/Library/CloudStorage/GoogleDrive-henno.gous@gmail.com/Other computers/My PC/Working Files/3D Art/
```

The corresponding shared Windows workspace is `C:\Users\Shadow\Desktop\Working Files\3D Art\`. Verify the active host's paths before working. Storage building sources will be identified when that work begins.

The initial inspection opened all four files successfully. They have UV1, UV2 and UV3, and 402–558 source vertices per building; these are not exported counts or a final prop budget. Level 3's saved Blender materials produced dark patches and strong window emission in the review renders, so check those bindings before judging or changing its surface finish. Those renders did not establish in-game appearance.

Use separate editable working scenes or versioned copies for variations. Preserve the original kit files as the reference. Possible small refinements include ridge treatment, framing and opening readability; this plan does not call for a wholesale remodel or universal changes to roof pitch and proportions.

The bases are intentionally **off origin**, already positioned for their district slots and road relationships. Preserve their authored placement and orientation when appending them into a prop scene; move review cameras to frame them. Temporarily append the matching road layout from `Working Files/3D Art/Quarters/` to check entrances, prop clearance and work/loading routes. `CSC_ALL_Classical_Base_05_Road_Decals.blend` is an identified reference. The layouts share the same network, differing in how much is paved versus dirt path; keep that distinction in context checks. Exclude the temporary road geometry from building-only renders and export.

### Level 2 placement standard — 18 September 2026

Henno approved the current Tailor Worked footprint as the reusable Stage 3 standard.
The shared sources `Level 2/CSC_Level_2.blend` and `Level 2/CSC_Level_2_CON+PIL.blend`
now use that placement. The Tailor-specific shared CON+PIL source also aligns its
building and lean-to with Worked; scaffolding and the fallen sign follow the
building. Reuse the updated authored placement directly, without reapplying the
older Tailor +6 Y setback. This changes the starting points for future work; it
does not migrate previously authored Quarter buildings automatically. Source mesh
data and UVs are preserved. Windows export and runtime checks remain separate.

## Colour system

Retain painted material detail, value variation and shading when recolouring. Roof surfaces and main roof beams need separately controllable masks or material regions.

| Quarter | Roof direction | Main roof beam direction |
|---|---|---|
| Bakers' | Established Food green | Retain established treatment unless a later concept calls for a change |
| Tailors' | Culture purple-pink | To settle with the concept |
| Apothecaries' | Science blue | To settle with the concept |
| Stonemasons' | Production burnt orange | Grey |
| Carpenters' | Production burnt orange | Brown |
| Blacksmiths' | Production burnt orange | Black |
| Goldsmiths' | Gold yellow | Distinct from Brewers'; exact colour undecided |
| Brewers' | Gold yellow | Coordinate with Goldsmiths'; exact colour undecided |

Grey, brown and black beam colours are the agreed way to differentiate the three Production Quarters. They refer to the main roof beams, not necessarily every timber or structural component. Keep sufficient tonal variation for dark beams to retain their shape.

Henno referred to the Jewelers' in this discussion; the Quarter's current canonical name is Goldsmiths', with the Jeweler as its Stage 4 building.

The recolouring workflow is still open: the assistant may generate the variants, or Henno may use the existing GIMP path templates. Compare a representative result and choose the reliable method before rolling it out. Do not replace the GIMP templates merely to automate the task. Exact colour values will come from the established textures/templates and reviewed concepts.

## From concept to Blender prop scene

1. **Read the building's Quarter design.** Identify its inputs, processing activity, output goods and supply-chain stage. Use the framework for the common pattern and the Quarter document for thematic differences.
2. **Frame the actual base model.** Choose Level 1 or Level 1 S where applicable, and retain the authored proportions, footprint and attachment conventions. Use a consistent view to compare variants.
3. **Create concept images for both versions of one strong composition.** Start from Henno's supplied building image or a render of the applicable base model, then dress it with its Quarter colours and occupational scene. Iterate that composition with Henno; develop alternatives only if requested or needed after review. Provide a concept image for the standard version and another for the expanded version, with matching camera/framing for comparison. Henno reviews both before detailed prop construction; an already accepted concept remains valid.
4. **Build and place the props in Blender.** Append/import the applicable base into the working blend and create editable, named prop meshes matching the accepted concept, first checking the large forms and composition, then developing materials and selected detail. Reusable equipment and storage props can be shared where appropriate.
5. **Review the complete scene.** Send renders with the base included, checking the intended elevated game view and useful rotations, including at normal play distance. Henno may reposition props in Blender; continue from his edited scene. Adjust props and placement before deciding that the base architecture needs alteration.
6. **Prepare the asset for the existing export workflow.** Deliver base and props together as a building asset while retaining separate named meshes/groups for material assignment and state visibility. Keep each significant prop as its own editable mesh, separate from the base, and preserve independently controlled groups through export. Smaller props may be grouped where their materials and visibility match. Include separate pillaged prop decal geometry. Deliver the editable scene, export-prepared version, external textures, state review images and geometry/material report; complete export and in-game checks through the established pipeline for the production asset.
7. **Render final icon and strategic-view inputs.** After placement review and Henno's edits, render the latest scene for the existing 2D pipelines. Use the separate Wind Mill icon and SV references under `Working Files/2D Art/Quarters/Bakers/` and its `StrategicView/` subfolder. For SV, match Henno's perspective correction that makes outside walls more vertical and less inward-convergent at the bottom. Preserve the manual directional-shadow handoff: blue-ish colourization at about 70% opacity with light from the top left. Full source filenames and current command sequence live in the CSC production conventions; consult [Henno's commands](../workflows/commands-cheatsheet.md) and the live scripts before execution.

### Shared prop materials

Create a **fresh shared prop atlas library**, aiming for **fewer than five shared prop atlas materials across CSC art collectively**. Reuse common wood, stone, textile, metal and other surfaces. The legacy `Working Files/3D Art/Textures/CSC_Atlas_Props_B.png` is a coverage/style reference; preserve it for existing assets, but give the new library its own layout and remap reused props accordingly. This target does not replace the building atlases and independent AO/emissive layouts.

Plan the fresh layout around the first normal/expanded scene and likely cross-Quarter reuse. Keep new regions stable once mapped, adding missing surfaces as actual scenes require them. Do not create all four sheets in advance or migrate unrelated existing assets during this first scene.

Ovens, furnaces and other emissive equipment need an `_E` map through UV3. Prefer one shared B/N/G/M set for these props and a shared emissive sheet with lit regions and padded black for unlit faces. Reuse compatible material instances; separate meshes do not require a unique material per prop. Avoid proliferating surface/emissive combinations. AO remains geometry-dependent through UV2, with asset overrides checked during integration. The existing `CSC_ALL_Props` and `CSC_ALL_Props_E` materials demonstrate shared surface bindings; the new library still uses fresh textures.

### Expanded art

Provide normal and expanded versions where the design calls for an adjacent-service story. Use extra and/or different props while retaining the base, placement and material library. Record the service, recipient, full activation conditions and visual prop changes for each building. Each complete variant remains subject to the existing geometry budget.

**Alternate selectivity under review — 19 September 2026:** Henno raised that small prop or costume swaps can disappear at game scale and tell too little story to justify another asset. Explore an alternate only when its service suggests a strong, legible change in silhouette or activity, such as the Joinery boat; do not treat a generated pair as approval to build both. The earlier expectation to provide an expanded version for every eligible service is being reconsidered. Confirm the production choice after reviewing each candidate at gameplay scale, including its extra geometry and asset cost. The Fashion House theatrical studies are exploratory candidates, not accepted alternates.

**Fashion House direction — 24 September 2026:** Henno chose to proceed without an alternate version for now. Continue the standard luxury-atelier concept and add cobbles in the forecourt between the building and the road. This is an explicit building-specific paving request, not a new default for other buildings. Ground-flush cobbles reach the inner road edge. Henno subsequently rejected the cutting-table setup as too similar to the Tailor. The current replacement proposal, requested for visual review, is a standing cheval mirror with a third dress form carrying a half-finished brocade gown, a low stool and an open trims case; preserve the finished garment displays and sheltered stock. The fitting-scene image remains a proposal, not an accepted modelling layout. The theatrical study is parked; do not build or wire an alternate unless requested later.

**Fashion House production requirements — 24 September 2026:** Henno tentatively supports the fitting-scene direction and particularly likes the garments displayed inside the building; preserve that feature in the model plan. Final clarification: the ivory gown and claret coat displays stay close to the building as fixed scene geometry sharing building height; interior display garments are also fixed and may be very low poly. Henno’s final clarification combines the mirror and unfinished fitting gown into one Fashion House-specific asset with one ground pivot, so their terrain-height adjustment cannot diverge. No shared-library reuse or CSC_ALL publication is implied. Proceed with this combined asset and the scene blockout. This supersedes the earlier proposal for three reusable dressed-form assets. Extend the existing shared prop atlas from canonical `CSC_Props/Current`, including a very glossy mirror-surface patch; do not create an independent Fashion House atlas. Reuse existing cloth/wood regions where suitable and preserve occupied rectangles and static runtime filenames. Create a new versioned atlas release as part of delivery, including authoring patches, companion maps, AO sources/allocations, manifests, hashes and updated `Current`/`CURRENT.json`. Live pointer checked on this date: `2026-09-18_Shared_01_r007`; the next release is expected to be r008, subject to rechecking Current before promotion. Review the mirror material in the destination renderer; the concept's garment reflection is illustrative, not an established runtime feature.

**Fashion House model review and atlas release — 24 September 2026:** The first editable model is in `codex-outputs/CSC_TAILORS_Fashion_House/revision-01`: fixed frontage and low-poly window garments, one combined `CSC_TAILORS_Fashion_House_Fitting` asset with a single ground pivot, and a fitted cobbled forecourt. Blender/CN6 decoding measures2144 vertices for building+props and56 for paving (2200 total). Published canonical `2026-09-24_Shared_01_r008` adds only polished mirror surface slot49; all existing surface regions, both AO pages and emissive were preserved and hashes verified. New layout-dependent Stage4 AO/PIL and destination/game checks remain pending model review. Henno is correcting the green Level3 roof portions in the Tailors building atlas.

**Fashion House user-layout refinement — 24 September 2026:** Henno moved the fitting assembly, seat and case in revision01; those placements are authoritative. He raised this building’s limit to2500 exported vertices, requested additional library stock and geometry AO, and asked for two new cloth colours with no teal (teal belongs to the Tailor). Revision02 preserves all prior vertex positions, object/parent transforms and pivots; it adds five library-stock instances, simple form necks/stems and coat lapels. Claret and sapphire occupy Shared01 slots25/26; new fixed-display and isolated fitting-assembly AO occupy Tailors Stage4. The complete scene including cobbles is2444 exported vertices. Inward polygon winding was corrected on six pre-existing parts and one new lapel without changing vertex positions or connectivity. Canonical r009 is the corresponding atlas release; old surface regions and unrelated AO are preserved. Blender/CN6 and mapped AO were checked; PIL and destination/game checks remain. This2500 cap is Fashion House-specific.

**Fashion House window and prop-density revision — 24 September 2026:** Henno rejected the timber window display cases and asked to use his existing building-atlas opacity map with the garment forms inside the building. Revision04 removes the three cases, restores the original window polygons/UVs and binds `CSC_BAKERS_O` unchanged. It adds six library instances: two textile bales, a crate, two folded cloth pieces and a claret bolt. Existing surviving geometry and placements are preserved; total including cobbles is2480 exported vertices. The Blender cutout preview uses threshold0.8; destination coverage transparency remains to be checked. Props release r010 refreshes only fixed-display AO; all surface maps, the fitting cell and other AO stay unchanged. The Tailor world-light setup is retained in Review and Export.

**Fashion House luxury direction — 24 September 2026:** Henno judged the added stock clutter too low-budget and approved a more deliberate presentation: remove bales/crates/rolls, use a scaled wide library workbench as a low display plinth for the exterior gowns, add a claret runner with restrained gold border, and upholster the fitting seat. Revision05 retains the building, window opacity, mirror/gown and seat controller placements; only the exterior garments rise onto their platform. Ivory dominates, claret is the signature colour and sapphire is confined to the fitting gown. The runner is a ground-projected decal and the upgraded seat has its own ground-pivot master. Total including all props/paving is2434 exported vertices. Atlas r011 updates only Fashion House fixed/seat AO inside the prior fixed half-cell; surface maps and mirror/gown AO stay unchanged.

**Fashion House boutique composition — 24 September 2026:** Henno clarified that the shelter is storage; the exterior display should communicate the salon inside. He raised the complete-scene cap to3000 exported vertices for distinctive composition, not incidental detail, and requested better window garments. Revision06 starts from his latest saved revision05 placements and exact updated Tailors B texture. It uses fuller ivory/sapphire gown silhouettes, a narrow claret coat, a scissors sign and three dimensional window outfits (coat, full gown, belted dress). Two uniformly scaled library crates, two folded cloth pieces and one bolt occupy the shelter. The invalid nonuniformly scaled workbench from revision05 is removed; its replacement is separately authored fixed plinth geometry at unit scale. All surviving user object transforms and the original building/glazing geometry are verified unchanged. Counts: fixed building2269, combined fitting309, seat246, runner20, cobbles56; total2900. Canonical atlas release `2026-09-24_Shared_01_r012` rebakes the fixed-display and mirror/gown AO cells; seat AO, every unrelated AO region and all shared surface maps remain unchanged. Proper world lighting is retained. Blender/CN6 checks pass; PIL and destination/game appearance remain unverified.

**Fashion House court courtyard — 25 September 2026:** Henno approved modelling the court dressmaker concept (historical concept01). Revision07 removes the forecourt platform/runner and broad cobble apron. A shallow open ivory arbour, claret curtain, folded screen and broad court gown establish the fitting area; a narrow path leads to the door. The mirror now shares its ground pivot with the ivory gown; the blue gown joins the fixed frontage. Native garden props are one `Shrub_Long`, one `Tree_C_Sm` and three `Shrub_Round_Single_Flowered_White`, with source geometry, UVs and component transforms verified unchanged. All placement scales are uniform. Counts: fixed2151, fitting311, courtyard203, chair54, plants261, path16 = **2996** intact vertices. Separate combined base-plus-prop PIL decals have60 vertices and a full ruined-building preview. Canonical atlas release `2026-09-25_Shared_01_r013` updates only the Fashion House AO family cell; other pixels and all surface maps remain unchanged. Base building, glazing, roads, storage and current user roof texture are preserved. Blender/CN6 verification passes; FGX/Asset Editor, terrain and game appearance remain pending. Editable delivery: `codex-outputs/CSC_TAILORS_Fashion_House/revision-07-court-courtyard`.

**Fashion House garden revision — 25 September 2026:** Henno judged the initial garden too weak. Revision08 replaces the scattered shrub/specimen arrangement with a low curved clipped hedge, three smaller white-flowered bushes in a connected border, leafy planting at the arbour foot, and a shallow climbing canopy/vines integrated into the existing Courtyard master. The hedge is a new Fashion House-specific Garden_Border master using the native foliage material; the canopy is explicitly authored derivative geometry, not an edited native asset reference. Four ground plant placements remain exact native references. The full intact count is2997: fixed2151, fitting311, courtyard283, hedge35, chair54, native plants147 and path16. All placement scales are uniform. Non-garden geometry/UVs/placements and existing textures are preserved. The r013 atlas remains unchanged; garden surfaces reuse native foliage resources. Updated PIL layout and Blender/CN6 checks accompany `codex-outputs/CSC_TAILORS_Fashion_House/revision-08-garden`; destination review remains pending.




**Henno's latest direction (12 September 2026):** show expanded art when the requirements for establishing the adjacent service are satisfied, including its technology/civic unlock. His example is a boat frame at a Joinery next to a Lighthouse once Shipbuilding is researched. For the Textile Workshop, the current design specifies Naval Tradition, adjacency to an improved Base Material, and an adjacent Harbor containing a Lighthouse for the Dockmaster service. Sailmaking is the agreed visual story, consistent with the earlier textile study's natural-canvas variant.

The alternate-art fix was pulled at Henno-Mods `11595de` on 12 September 2026. Source inspection confirms that the Textile Workshop property is producer-owned and shares the full Dockmaster Service gate, including Naval Tradition, material supply and an eligible Lighthouse customer. No new gameplay implementation was needed; runtime behaviour was not retested in this session. See [dynamic art properties](dynamic-art-properties.md).

### Pillaged prop representation

Provide separate **pillaged decals geometry**: major intact props disappear during `Pillaged` and are represented by damaged/scorched prop decals at their locations. Keep intact props and replacement decals in independently controllable mesh groups. Preserve the base building's existing pillaged treatment. Include the matching existing base pillage decals with the new prop decals in the delivered decal geometry and review; retain their placement/UVs and keep base versus prop groups identifiable. Avoid duplicating the base decals during asset integration. These runtime decals are separate from SV sprites and temporary road-layout geometry.

Plan the decal representation for both normal and expanded scenes; share it only where the footprint and damaged-prop story fit. Review the full building in intact and pillaged states, checking visibility, emission, decal placement and z-fighting. Include decal/material counts, each state's visible geometry and complete delivered totals in the report; the existing budget remains unchanged. The CSC production conventions carry the export/group checks.

### First production scene

**Latest placement revision:** Move the normal Textile Workshop loom fully out from under the side roof and put stored crates/bales under that roof instead. Retain rear storage and include the existing Level 1 small-base pillage decals with the prop decals.

**Current concept revision:** Keep the road visible, dye vats, a modest group beside the door and one or two goods visibly inside, but reduce the crowded frontage from revision 02. Arrange distinct processing stations with operator space and clear walking routes from the road to the door, loom and other work areas. Empty working/circulation space is part of the composition. Move bulk storage to the rear: stacked crates and bundled goods against the back walls/corners, with those quieter views considered even where the front concept hides them. Avoid a continuous row of props between the building and road.

The expanded scene is now a **wholesale sailmaking transformation**, superseding the earlier retain-and-adapt composition. Canvas production should dominate the loom, worktable, drying/storage and goods, with conspicuous sailmaking cues. Produce revised standard and expanded concept images for review before building the scene; the generated revision is not accepted until Henno reviews it.

Henno selected the **Tailors' Textile Workshop**. Use `/Users/henno.gous/Play/codex-outputs/textile-texture-pass-02` as the earlier visual/prop reference, including its colourful standard cloth and natural-canvas sailmaking distinction. Its bespoke architecture and dedicated atlas do not replace the agreed Level 1 kit and fresh shared prop library. Inspect reusable props and adapt their placement to the actual kit and roads. The old complete export measured 1,895 vertices; that is historical evidence, not a budget measurement of the new assembly.

**Connected drying-frame concept — 30 September 2026:** An exploratory normal Textile Workshop image attaches the coloured cloth-drying rails to the shelter's outer post and beam while retaining the exposed loom, dye vats and sheltered stock. This is a concept for comparison with the current freestanding frame, not an approved Blender change.

### Prop direction

- **Chunky, visible, activity-led props do the heavy lifting.** Exaggerate identifying shapes such as the loom, mortar, vat, furnace, workbench or stockpile so the profession is readable at game distance.
- Show what the building does at its particular stage. Raw fibre and broad cloth production belong to a different scene from tailoring everyday garments or making specialty clothing.
- **Standing rule:** place defining work equipment outside the side roof, visible from above, and use the sheltered area primarily for stored inputs, finished goods, crates or bales. Keep operator space and circulation clear. Apply a task-specific exception when the activity requires cover.
- Arrange props into meaningful groups for processing, inputs, finished goods, drying or loading, with gaps that keep their silhouettes readable. Do not fill every gap with small clutter.
- Keep entrances and working routes plausible. Large props should feel used and supported, not arranged as oversized ornaments outside an unrelated house.
- Give quieter sides and rear views considered storage or service details. Avoid adding exterior paving aprons or display plinths unless the particular scene calls for them.

**Herbalist concept direction — 30 September 2026:** Keep shallow drying shelves and hanging herb bundles integrated into the main stone wall left of the small shelter, with its square wall window fully open and visible. The wide workbench with a large mortar and pestle is the primary station in the middle of the front yard, completely outside the side roof. Extend the shelter's outer right-hand timber structure into a secondary three-tier herb-drying rack, with its trays and hanging bundles visible beyond the roof edge; it should read as part of the shelter rather than a freestanding frame. Put one basket of fresh herbs just right of the bench. Leave clear routes to the door and into the shelter, with operator space around the bench; keep every prop off the roads. Sheltered baskets/jars and live plants are subordinate. The editable layout was first implemented in Blender revision 04 for review; atlas/AO, PIL and destination-game checks remain. Both integrated racks and the newly authored basket count toward the bespoke budget; an existing Tailors basket includes fibre and was unsuitable for herbs.

**Herbalist density pass — 30 September 2026:** Blender revision 05 enlarges and fills the wall trays below the open window, rotates and deepens the shelter-post trays toward the game camera, and adds five exact native tea/broadleaf plant placements. The counted export total is 2,359 vertices (159 above the advisory 2,200 ceiling); the whole visible scene is 5,057. Saved-file validation has zero errors and one budget warning; 19 attachment source checks pass. Final material/AO, PIL and game checks remain pending.

**Herbalist painted-herb revision — 30 September 2026:** Blender revision 06 replaces the separate herb meshes on all drying trays with scattered leaf artwork painted on the existing solid tray boards. A strong scene-local tangent-space normal map supplies leaf-edge, ridge and overlap relief; only the upside-down hanging sprigs retain simple leaf and stem geometry. Basket/bin herb contents are solid textured fill. Both roofs have lighter science-blue tiles and darker blue beams for contrast. The counted export total falls to 1,922 vertices (906 base + 697 integrated bespoke + 319 bespoke attachments); the whole visible scene is 4,620. Saved-file validation has zero errors and warnings, all 19 attachment source checks pass, and the original base geometry/UVs remain intact. These surface and roof colours are Blender previews, not a published shared atlas release. Bespoke prop AO is planned for unallocated cells within Apothecaries' Stage 2 region of `CSC_Props_Shared_01_AO`; no AO bake or atlas publication has yet been made. Final material/AO, PIL and destination-game checks remain pending. Delivery: `codex-outputs/CSC_APOTHECARIES_Herbalist/revision-06`.

**Herbalist prop refinement — 30 September 2026:** Blender revision 07 replaces the circular fill floating over the sheltered square bin with a fitted rectangular herb fill and swaps the naturally dark Zimbabwe pot for a compact patterned native pot. The hanging herb branches beside the wall window and right rack, plus the working sprig by the mortar, are enlarged; the right hanger extends beyond the trays and its ties meet the beam. The entrance crate moves closer to the wall and gains a second herb basket. The front basket now contains an intact native white-flowered shrub; its widened bespoke basket contains the shrub's lower volume without changing the shrub's geometry, UVs, material or ground pivot. Counted geometry is 2,092 vertices, with 4,839 visible including native/shared attachments. Saved-file validation reports zero errors or warnings, and all 21 attachment source checks pass. Road and window clearances remain. Atlas/AO, PIL and destination-game checks remain pending. Delivery: `codex-outputs/CSC_APOTHECARIES_Herbalist/revision-07`.

Follow the current [Civ VI art skill](https://github.com/hennogous/civ6-art/blob/main/SKILL.md) and [art-direction synthesis](https://github.com/hennogous/civ6-art/blob/main/references/art-direction-synthesis.md). The [CSC production conventions](https://github.com/hennogous/civ-supply-chains/blob/main/references/art-production-conventions.md) set an advisory target of 2,000 exported vertices ±10% (normally 1,800–2,200). Count building and bundled geometry, bespoke attachments and bespoke decals; exclude native pantry and agreed genuinely reusable CSC prop references from that target, while reporting every visible placement in the scene total. Measure split export vertices. Report overages as warnings rather than blocking export for the count alone. Animation requires its own checked implementation path.

Use [texture and UV guidance](textures-and-uvs.md), [shared-atlas AO guidance](shared-atlas-ao.md) and the [export pipeline](export-pipeline.md) for implementation details. Keep recolouring, new geometry and AO changes coordinated; the colour treatment alone should not erase authored construction detail.

## Storage buildings and loading crane

Create Quarter-specific prop scenes around a recognisable storage family. Stored
materials, goods, containers and loading activity should identify the Quarter.

**Agreed revision — 7 October 2026:** replace the old large storage with the new
compact T-shaped stone-and-timber building. Preserve the distinct front window
and left upper loading bay, dark Quarter-coloured roof trim, open ground entrances,
buried foundation and shallow stone thresholds. The crane is a separate static
assembly at the right loading-bay jamb; animation remains a later implementation
step. Its checked static inward swing is not proof of a working game animation.

### Shared storage texture quadrant

Use one **512×512 storage quadrant in the existing 1024×1024 district atlas** for
small, medium and large storage plus the reusable `CSC_Storage_LeanTo` shelter.
Do not enlarge the district atlas to preserve close-up detail. Judge readability
at game scale and favour reusable material patches.

Initially populate roughly **40–50%** of that quadrant for the large building,
including its reusable stone, wood, roof and hardware patches. Reserve remaining
space for genuinely distinct S/M/lean-to details. Reuse the common patches across
assets, rotating or adjusting UV mapping to respect construction and grain; do
not allocate a duplicate complete texture sheet to every building.

Next revisit S and M with geometry roughly stable and source pivots/transforms
preserved. Retain their individual window, door and wall arrangements. The agreed
hybrid approach reuses the new large building's material patches for common
surfaces and transfers useful distinctive legacy details, such as M's lattice
windows, into small reserved patches. Transfer base colour without baking scene
lighting or AO into it. Repaint only details that look weak beside the new kit at
game scale, using the existing geometry and UV guides. Keep companion maps aligned
with each patch and its UV orientation. The generic lean-to stays open and reuses
the roof/timber/stone modules where suitable. No runtime H is required.

UV1 shares B/N/G/M material areas. UV2 gives each independent building its own
geometry AO allocation; common wood does not imply common occlusion. Include
necessary state-specific areas when construction/pillaged variants are migrated.
Stage the new quadrant in local copies and preserve the other three quadrants.
Replace production maps only as a coordinated family/state/material integration,
not while remaining assets still depend on old storage pixels. Quarter palette
variants must use the same layout with compatible companion maps.

**Source publication:** Henno wants the updated blends under their current clean
filenames and the new maps in their canonical `Textures` locations so existing AE
texture definitions can reimport them. Rename previous blends with a dated backup
suffix, archive the old maps, and rebind those backup blends to the archived maps.
Do not leave the new models on a separate versioned active material. Unmigrated
state blends must retain compatible archived texture bindings until their UVs are
updated. Publishing authoring sources does not itself migrate state exports or
refresh the game's cooked assets.

**Normal-state publication — 7 October 2026:** S/M/L and the generic lean-to now
share 46.38% of the storage material quadrant. Existing S/M/lean-to visible shapes
and transforms remain; inherited zero-area faces were removed. Final exported
vertices are S 917, M 951, L 1,910 and lean-to 358. All have independent geometry
AO and validated UVs. Clean-name blends/CN6 and canonical maps were published,
with dated backups rebound to archived textures. The three B XCFs preserve their
existing layers and add a storage group with separate roof recolouring layers.
Henno accepts Tailors pink-purple on all storage roofs for now and will recolour
later. Construction/pillage UV migration and runtime conversion/cooking remain
outstanding; legacy state blends retain compatible archived texture bindings.

### Later crane animation

Use a crane structure that can be shared, with Quarter-appropriate loads where
practical. Establish pivots/rig, hoist and load movement, loading-bay clearance and
a repeatable cycle through the Civ VI export/runtime path. Keep movement readable
at game distance and check it in game as well as in Blender. The static-building
handoff does not complete this animation objective.

## Industrial Era variants

Create Industrial Era versions of all building families, including storage. The working expectation is that most changes will be textures/materials and selected props; confirm this against each model and trade.

Preserve the footprint, stage identity and recognisable massing. Update construction and equipment coherently: manufactured roofing, masonry, finished joinery or metalwork where appropriate, along with period-suitable production, storage and handling props. Small geometry changes may be necessary where the new construction or equipment affects the silhouette or openings.

Retain the Quarter roof and beam colour system. An Industrial Era appearance does not change the building's supply-chain stage. Identify whether the storage crane needs an era-specific treatment when planning those variants.

## Later cultural variants

Culturally unique versions can be added over time without delaying the shared-kit rollout. They may earn bespoke architecture where a documented craft tradition changes the equipment, working arrangement or silhouette. Retain the Quarter colour family, mechanical role and compatible placement.

The earlier shortlist is a research backlog, not a commitment to build every entry:

| Existing CSC building | Candidate tradition | Reason to explore |
|---|---|---|
| Wind Mill | Persian asbad | Vertical-axis milling produces a distinct structure |
| Smelter | Japanese tatara ironworks | Furnace, bellows and shelter form a specific working building |
| Café | Ottoman coffeehouse | Gathering and coffee preparation shape the frontage and interior |
| Winery | Georgian marani | Buried qvevri and grape processing shape the cellar arrangement |
| Textile Workshop | Indian cotton weaving | Strong textile-industry identity expressed through equipment and cloth |
| Fashion House | Inca fine textiles; Chinese silk/brocade; later Parisian couture | Different traditions of specialty garment production |
| Apothecary | Chinese medicine hall | Dispensing and preparation spaces, especially for a later-era reference |
| Distillery | Scottish whisky production | Distinctive stills and storage, especially in the Industrial Era |
| Luthier | Cremonese instrument making | Particularly close match to the building's specialty role |
| Sculptor's Studio | Greco-Roman marble workshops | Open carving activity and unfinished sculpture |
| Jeweler | Asante royal goldsmithing | Courtly specialty demand; would require a suitable cultural/civilisation scope |

Research anchors: [asbads](https://whc.unesco.org/en/tentativelists/6192/), [tatara](https://www.mlit.go.jp/tagengo-db/en/R5-00278.html), [coffeehouse culture](https://www.unesco.org/en/articles/cafes-rich-blend-cultures?hub=67076), [qvevri](https://ich.unesco.org/en/RL/ancient-georgian-traditional-%20qvevri-wine-making-method-00870), [Indian textiles](https://www.metmuseum.org/fr/essays/indian-textiles-trade-and-production), [Inca textiles](https://www.metmuseum.org/art/collection/search/751901), [Chinese silk](https://ich.unesco.org/en/RL/sericulture-and-silk-craftsmanship-of-china-00197), [Paris couture](https://www.palaisgalliera.paris.fr/en/exhibitions/worth-inventing-haute-couture), [Chinese pharmacy](https://www.ehangzhou.gov.cn/2023-04/03/c_284220.htm), [Scottish whisky](https://www.nms.ac.uk/discover-catalogue/collecting-contemporary-scottish-whisky), [Cremonese luthiery](https://ich.unesco.org/en/RL/traditional-violin-craftsmanship-in-cremona-00719), [Aphrodisias](https://aphrodisias.classics.ox.ac.uk/), and [Asante goldsmithing](https://www.metmuseum.org/art/collection/search/312427).

Select the particular region and historical period before designing a cultural asset. These references span several eras; do not treat them all as Classical Era architecture or use a cultural appearance to imply unplanned mechanical bonuses.

## Work sequence and open decisions

| Work package | Intended result | Still to decide or verify |
|---|---|---|
| Kit and colour preparation | Existing sources ready for Quarter variants | Any minor refinements; exact beam colours for Goldsmiths/Brewers; assistant recolouring versus GIMP templates |
| First production prop scene | Textile Workshop: one reviewed composition with normal/expanded art, Level 1 kit and a fresh shared prop atlas | Final equipment composition, full/small shelter selection and texture allocation |
| Quarter rollout | Concepts and finished prop scenes for the remaining building variants | Prioritisation and reusable prop sets |
| Storage scenes and crane | New large storage and existing S/M/lean-to sharing a 512² quadrant; later Quarter goods and crane animation | Complete family/state atlas migration, palette variants and runtime checks; animation pipeline proof |
| Industrial variants | Coherent era update across the building families | Texture-only cases versus cases needing new geometry or equipment |
| Cultural additions | Selective historically grounded unique models or kit adaptations | Which traditions and civilisations to prioritise |

Judge success by a complete Quarter scene at the game camera: the player should recognise the building family, distinguish the industry through its activity and colours, and see the defining equipment without searching beneath the roofs.

**Vertex-budget scope — corrected by Henno, 26 September 2026:** the normal 2,000 ±10% target covers direct building geometry, bundled props and bespoke one-off attachments. Native pantry and genuinely reusable approved CSC props are excluded; potential library candidates are not automatically exempt. Attachment hierarchy serves terrain behavior, not budget avoidance. The Fashion House Courtyard therefore counts even with its separate pivot. Report this bespoke total alongside reusable placements and whole-scene totals. Historical direct-only counts below describe the previous interpretation and do not establish compliance with this corrected scope.

**Fashion House garden revision09 — 25 September 2026:** follows Henno’s supplied court-garden target, with connected planting on both sides of the entrance, native hedges/evergreens/flower beds, a shallow authored climbing canopy and cream rose geometry. Budget scope is direct geometry only: main2151, attachments6832, entrance decal16; visible intact total8999. All placements are uniform. Native ground plant meshes/UVs remain original; the courtyard canopy is declared authored derivative geometry. The ivory skirt is 20% narrower and 55% deeper, retaining original height/bodice and its mirror-shared pivot, with the gold stripe centred on the front. Privacy-screen panels and edging have explicit reverse-wound back faces with separate vertices and opposite normals. Shared atlas r014 adds rose self-AO in unused Stage4 space and rebakes fitting AO, preserving all other AO and every surface map. Delivery: `codex-outputs/CSC_TAILORS_Fashion_House/revision-09-court-garden`; Blender/CN6 and PIL verification accompany it, destination review remains pending.

**Fashion House cap refinement — 25 September 2026:** Henno restored the normal 2,000 ±10% main/direct geometry budget (2,200 ceiling) now that separate attachments are excluded. Current direct geometry 2,151 leaves49 vertices headroom; do not add geometry merely to fill it.


**Fashion House user-layout repair — 26 September 2026:** revision10 preserves every mesh, UV and visible placement in Henno's saved revision09 edit. It aligns a dedicated Fashion House CON+PIL master (ruin and scaffolding) to the moved/rotated main building; includes Review-only duplicate roses in Export; reconciles copied native/custom attachment instances and transforms; gives the garden crate/folds one ground-supported Garden_Stock controller; and refreshes custom masters and aligned combined PIL decals. All39 attachment placements validate against their sources. Main/direct geometry is2089, attachments6726, path16, total8831; the2200 direct-geometry ceiling remains. Atlas r014/AO is unchanged. A native validation correction selects the catalogue's default-visible components, matching library import rather than requiring hidden pillaged meshes. CSC skill now explicitly excludes all reused attachments from building targets and forbids prop encroachment onto roads unless Henno explicitly requests it. Delivery: `codex-outputs/CSC_TAILORS_Fashion_House/revision-10-layout-repair`; FGX/game integration and destination paving selection remain unverified.


**Fashion House pillage scope — 26 September 2026:** Henno requested no PIL decals for plants. Revision10's combined PIL asset now contains four original building cards plus seven solid-prop cards (44 exported vertices); native plants, rose sprays and climbing foliage generate no debris cards. The arbour card is bounded by its solid structure, screen and curtain. Intact geometry and attachment placements are unchanged.


**Pantry attachment correction — 26 September 2026:** pantry assets already exist in the game's asset inventory; using them adds placements, not new CSC definitions. Henno clarified that all pantry props remain native attachments. Only CSC props may optionally be bundled into building geometry when nearby and not expected to need significantly different terrain height. Fashion House revision10 converts both shelter crates and the garden crate to exact native DIS_COM_Crate attachments; Garden_Stock now contains only CSC cloth sharing the garden crate pivot. Latest user placements are preserved exactly, and existing add-on controller selection/duplication are tested. No new CSC definitions are added. Main2041, attachments6774, path16, total8831;42 attachment placements. Solid-only PIL remains44 vertices.


**Scene validator findings — 26 September 2026:** the shared authoring validator is now available in CSC Scene Tools1.3.0 and enforced by the export decoder. The current Fashion House passes the corrected native-crate split but fails on21 pantry-derived foliage components retained within the CSC Courtyard assembly. Mechanical source/export checks previously passed because they did not enforce this provenance boundary. Those components need correction; the validator does not alter them. Read-only report: `codex-outputs/CSC-scene-validator/fashion-house.md`. Road/AO/composition/thin-surface/state reviews remain explicit requirements, not automatic passes.


**Fashion House foliage violations corrected — 26 September 2026:** all21 pantry-derived Courtyard components now reference original native assets through separate uniformly scaled attachments. Fourteen preserve old shape to floating-point precision; seven compressed leaf clumps regain native depth using fitted placements. Other geometry, UVs and positions are unchanged. The custom Courtyard master drops to1062 vertices; main2041, attachments6774, path16 and total8831 remain unchanged. There are63 placements, with no new CSC asset definitions. Final authoring validation has zero errors; all nine masters decode and63 source/support/transform checks pass. Updated intact/top/pillaged renders were reviewed, screen reverse faces and CON+PIL alignment verified. Solid-only PIL remains44 vertices. Blender/CN6 handoff complete; destination/game checks remain separate. Current files are in revision-10-layout-repair.


**Fashion House lean pass — 26 September 2026:** Henno corrected the budget scope: bespoke one-off assemblies count even as terrain-following attachments; potential library candidates are not automatic exemptions. Revision11 removes29 custom rose meshes (seven sprays plus eight arbour clusters), saving2813 vertices (31.9%) and one custom prop definition. Surviving geometry, UVs and placements are unchanged. Direct2041 + Courtyard286 + Fitting311 + chair54 + garden cloth40 =2732 budgeted solid vertices; native3270 + entrance decal16 gives6018 visible total. Conservatively all remaining custom attachments count. The original2200 limit is retained: the validator correctly reports one budget error (532 over), with an optional scope clarification pending. This is a light-cleanup review, not a zero-error final handoff. All56 source-parity checks pass; screen/CON+PIL/solid-onlyPIL and render reviews pass;74 automated tests run (67 pass,7 skip). Native/library sources and atlasr014 are unchanged. CSC Scene Tools1.3.1 now displays the corrected budget. Files: `codex-outputs/CSC_TAILORS_Fashion_House/revision-11-lean-garden`.


**Fashion House counting agreement — 26 September 2026:** Henno approved the budget definition, including bespoke entrance-decal geometry, and confirmed the chair and cloth as reusable (cloth can serve the storage building). Current revision11 budget is2041 direct +286 Courtyard +311 Fitting +16 entrance decal =2654. The separate chair54 and Garden_Stock cloth40 are exempt approved reusable references, alongside3270 native vertices. Bundled shelter cloth remains in the direct count. Whole scene stays6018; no geometry or placements changed. Metadata records the approval without renaming/publishing shared-library assets. The skill now carries the agreed rule and CSC Scene Tools1.3.2/validator includes bespoke decal geometry. One numerical budget violation remains:454 above2200; no exception has been granted.76 tests run (69 pass,7 skip). This supersedes the prior pending-classification note, not the remaining numerical overage.


**Fashion House shared library intake — 26 September 2026:** published `CSC_ALL_Chair_Upholstered_Claret` (54 vertices) and `CSC_ALL_Folded_Cloth_Claret_Ivory` (40 vertices). Henno chose to keep the folded claret/ivory pair together as one reusable asset, and explicitly kept the upright claret bolt bundled. Revision11 uses the new shared identities and archives superseded local masters. Geometry/UVs/placements and pivots are unchanged; all56 source checks pass. Library now199 records, with197 prior blends and catalogue entries preserved; compatible r014 AO update leaves every existing used allocation unchanged. Add-on1.3.3 preserves declared multi-component frames when importing. Contact sheets and shared HTML gallery refreshed. Runtime registration remains pending; the separate building budget overage remains2654/2200.

**Budget enforcement clarification — 28 September 2026:** Henno clarified that the 2,000 ±10% vertex budget is a design goal, not an export gate. Continue counting direct geometry, bespoke attachments and bespoke decals with the agreed reuse exclusions; report overages as warnings and allow export. No exception or approval is required merely to exceed the target. This supersedes earlier hard-cap/budget-error language in the dated Fashion House notes. Mechanical validity and source-parity errors remain blocking.

**Tailor vertex revision — 2 October 2026:** The verified `codex-outputs/CSC_TAILORS_Tailor/revision-10-vertex-budget` scenes count 2,156 vertices (normal) and 2,197 (alternate), including final UV2 seams and bespoke attachments. Three existing approved shared Workbenches per scene now carry complete catalogue reuse metadata. A joint UV2 pack saves 225/234 actual exported vertices; the alternate also loses four shallow cloth-roll cores and two tiny trim strips, while both variants and their lean-to master lose two zero-area faces. Their two Stage 3 AO cells have been rebaked and published as canonical Shared01 r019 with all other atlas pixels unchanged, following Henno's explicit authorization. Matching revised Tailor scene sources are published as `TAILORS/Tailor/revision-10-vertex-budget` in Working Files.

**Standing art-publication approval — 2 October 2026:** In response to the request to publish the completed Tailor scene package and shared AO release to their established Google Drive backed Working Files locations, Henno said “yes! always.” Treat this as standing authorization to publish similarly completed and verified CSC art revisions to their established Working Files scene folders and versioned shared atlas library without asking him again for the same transfer. Continue using the execution environment's filesystem approval mechanism where required; do not extend this approval to unrelated destinations or public release.

**Shared prop AO tone corrections — 5 October 2026:** Henno requires local gown/screen tone changes to be made in the canonical shared AO and released through CSC_Props, retaining the shared runtime material. A private Fashion House AO PNG and AO-only material variant are unnecessary and were removed. Release `2026-10-05_Shared_01_r021` strengthens three existing gown cells by20% and three privacy-screen cells by18%, preserving all other AO pixels, surface maps and UV allocations. Registered source cells, tonal recipe, immutable release snapshot, Current and manifests/hashes are updated together. Fashion House revision12 uses the exact local shared AO snapshot and the existing `CSC_ALL_Props_01` / `CSC_Props_Shared_01_AO` runtime identities; the shared TEX source remains canonical Current. Future tone edits follow the CSC skill's shared-atlas workflow.

**Fashion House Construction visibility — 5 October 2026:** Henno requested the bundled arbour be hidden during Construction. Structure, curtain, screens and trim now show only in Worked. The six Tree_C_Sm placements use owned `CSC_ALL_Shrug_Tall`, hidden during Construction while retaining native Pillaged foliage/decal behavior. Alongside `CSC_ALL_Leafy_Bush` and `CSC_ALL_Vine`, it replaces its pantry entry in the active shared library. Geometry, UVs, materials and placement frames are unchanged. Native source models still supply geometry; owned CSC ASTs carry only the requested state changes.

**Construction decoration rule — 5 October 2026:** Henno requires only the main building and major props with explicitly authored CON+PIL versions during Construction. Hide intact decoration, small props, plants and paths. Fashion House revision12's entrance path retains Worked/Unworked visibility and is hidden during Construction. The installed state audit confirms only the main CON+PIL shell and scaffolding remain visible; every referenced attachment is hidden. Shared cobbles default to Worked only, and authored replacement paving no longer requires Construction visibility. The source declarations and CSC skill record this rule for future exports.

**UV2-inclusive planning — 2 October 2026:** Henno clarified that the 2,000 ±10% design goal includes vertices split by the final AO UV2 layout, as well as UV1 and UV3 splits. Plan headroom before AO allocation; report the exporter-equivalent count after final UV2 unwrap and bake, not a pre-AO mesh count as the budget result. Diagnose seam growth per object and optimize UV layouts or unreadable geometry without sacrificing the approved silhouette and mapped AO. The budget remains advisory, with overages reported as warnings rather than export blocks.


## 7 October 2026 — storage family entrance/wear revision (published)

- Fixed S/M diagonal stone wedges from whole-triangle material classification by splitting only wall triangles crossing the original plinth line (S12.1/M18.4). Old vertex positions, saved rotations, native pivots/scales and silhouettes retained; interpolated UV2 keeps existing AO valid.
- Added shared rough fieldstone for S/M bases/feet and lean-to feet, leaving doorway surrounds dressed. Added restrained imagegen-painted material wear with registered existing relief.
- Added two tile-to-oak roof-return patches for the different terminal tile courses; actual ridge and gable boards remain plum. Atlas remains a512² storage quadrant in1K district maps; allocated143600px /54.78%, with all other runtime quadrants pixel-identical.
- Saved validators pass; UV2 overlaps0; geometry AO2 bytes unchanged. Actual CN6 vertices/triangles: S986/511, M981/566, L1910/1004, lean-to330/178. All runtime N/G/M available; new roughstone N uses authored block/mortar height through CSC companion generator, no runtimeH.
- Published clean normal-state blends/CN6 and official DDS/XCF locations. Prior textures archived at Textures/Archive/Storage_Atlas_Pre_Wear_2026-10-07; *_pre_wear_2026-10-07.blend backups rebind there. S/M pre-orientation normal backups also point at archived prior textures.
- Current portable bundle: codex-outputs/tailors_storage_l/shared-storage-quadrant/Storage_Family_FINAL. Previous portable release archived under wear-revision/previous-release. Current comparison: renders/three_buildings_both_entrances.png.
- Construction/pillage UV migration, FGX/AE reimport, cooking and game review remain separate unfinished integration work.


## 7 October2026 — final roof-edge / UV cleanup handoff

User requested visible S/M tile-to-wood on bargeboards, removal of L thresholds and foundation walls below doorway clear spans, then ONE facade cleanup before taking over editing. Completed: four compact vertical tile-to-oak strips; S wall/frame UV alignment; M gable patch rebuilt from current common materials in same UV footprint; L two threshold objects removed and doorway foundation gaps open to−21.6. L geometry-only AO rebaked through unchanged UV2 allocation. Atlas occupancy57.904%, still512square. Final saved validators/export checks pass. Counts:{'S': {'vertices': 895, 'triangles': 519}, 'M': {'vertices': 941, 'triangles': 590}, 'L': {'vertices': 1878, 'triangles': 988}}.

Final visual QA caught transition UVs spreading over broad roof triangles due shared mutable clipping records; restored original tiled-roof UVs before publishing. One cleanup pass is complete; further artistic UV work now belongs to Henno. Latest source files published under clean names; pre-eave backups use archived texture bindings. Current handoff in Storage_Family_FINAL/UV_HANDOFF.md and allocation_diagram.png. Prior wear release archived at eave-opening-revision/previous-release. Runtime/state integration remains outstanding.


## 7 October2026 — original-style timber wall island correction

User clarified the earlier cleanup was insufficient: whole architectural wall regions should form coherent UV islands over actual timber-board patches, and base stone should read as1–2courses. Compared archived S/M renders and source UV regions. Transferred original S horizontal boards and M vertical planks to compact new patches, strengthened joint contrast36% at seam centres, authored board-lap/recess height through CSC companion generator. Recovered wall faces misclassified as beams; continuous panel coordinates/seams replace per-face fitting. All current wood wall faces join the panels; the original-material evidence is required for recovering beam-labelled faces. Two-course base patch applies only rough base masonry, preserving dressed arch UVs. Geometry/transforms/roofUV1/UV2/AO unchanged. Atlas remains512square,67.67% allocated.

Final review corrected an over-broad stone-role selection that initially swallowed doorway arches and original-centroid selection that missed plain-wood triangles. Published only corrected result. Current portable bundle Storage_Family_FINAL; pre_wall_islands backups bind to archived texture release. Counts:{'S': {'vertices': 871, 'triangles': 519}, 'M': {'vertices': 990, 'triangles': 590}, 'L': {'vertices': 1878, 'triangles': 988}}. Full saved validation, island-continuity proof, original/render comparisons and texture alignment checks accompany handoff.


## 7 October 2026 — restored medium dark timber and darker shared stone

User requested darker posts/accents as in original M, and slightly darker stone. Added medium_dark_beam patch [768,864,1024,896] with inner [770,866,1022,894]; remapped 23 M framing faces (82 loops), leaving coherent board wall islands untouched. Darkened M gable framing and only wood in M barge-board patches; S framing and purple ridges stay as approved. Shared stone B is multiplied by 0.87. Registered relief/G/M and geometry AO preserved. Full geometry/transforms/UV2 audit exact; all four saved scenes pass validation. Runtime other quadrants pixel-identical; XCF storage composites exact. Allocation70.8% of 512square. Official sources and portable Storage_Family_FINAL updated; all four backups point to Pre_DarkTimber archived textures. CN6 counts: {'S': {'vertices': 871, 'triangles': 519}, 'M': {'vertices': 990, 'triangles': 590}, 'L': {'vertices': 1878, 'triangles': 988}, 'LeanTo': {'vertices': 330, 'triangles': 178}}.


## 7 October 2026 — medium upright corner post correction

User spotted diagonal dark posts on long walls. Four triangular corner faces (82/83/90/92) had been tagged as solid dark beam, so face boundaries became post silhouettes. Recovered them into coherent exterior long-wall islands 0 and 3. Added medium_post_wall [768,896,896,960], inner [770,898,894,958], cloning registered vertical boards with straight dark end strips. Shared physical projection across all panel faces keeps posts upright across triangles. Geometry/UV2 unchanged; saved validators and renders pass. Atlas73.9% of512square. Official files plus Storage_Family_FINAL updated; previous files linked to Pre_UprightPosts archived textures. Counts: {'S': {'vertices': 871, 'triangles': 519}, 'M': {'vertices': 984, 'triangles': 590}, 'L': {'vertices': 1878, 'triangles': 988}, 'LeanTo': {'vertices': 330, 'triangles': 178}}.


## 7 October2026 — medium shape and equal corner post width

7 October 2026. Long-wall dark posts now match the existing short-side framing: about4 units at the head and5.5 at the foot. Medium body length reduced5%; roof gains two support lines, a gently rolled slope and flared eaves. Feet flare modestly. Object scales/pivots/rotations remain native. The ridge height is retained; medium remains clearly taller than small.

The geometry-only medium AO was rebaked into its existing180-square UV2 atlas slot. Other AO pixels are exact. Wall materials and relief remain registered; other district atlas quadrants are unchanged. Storage still uses a512square quadrant,73.9% allocated. All saved scenes pass validation.

| Model | CN6 vertices | Triangles |
|---|---:|---:|
|S|871|519|
|M|1041|658|
|L|1878|988|
|LeanTo|330|178|

Height above ground: small: 60.18, medium_after: 80.00, large: 109.42.

Official clean models, exports, DDS/AO and XCF updated. *_pre_medium_shape_2026-10-07.blend backups bind to Textures/Archive/Storage_Atlas_Pre_MediumShape_2026-10-07. FGX/AE reimport, state UV migration, cooking and in-game review remain separate.


## 7 October2026 — large reuses medium timber

7 October2026. The new large building now uses medium_dark_beam for its structural frames and floor band, plus vertical_boards for upper wall infill and gables. Broad wall regions share planar mapping across openings and adjoining faces. Existing windows, shutters, crane, roof materials and stonework retain their treatment.

This is a UV1/material-reuse revision: geometry, transforms, UV2 and AO are unchanged. Existing B/N/G/M patches are reused directly; no extra atlas space or material. Storage remains within its512square quadrant,73.9% allocated. Texture files are byte-identical to the preceding release. All saved scenes pass authoring validation.

Medium retains the earlier fuller roof and corner posts, with height80 versus small60.18 and large109.42.

| Model | CN6 vertices | Triangles |
|---|---:|---:|
|S|871|519|
|M|1041|658|
|L|1878|988|
|LeanTo|330|178|

Clean official Blend and CN6 updated. Large backup *_pre_large_shared_timber_2026-10-07.blend binds to Textures/Archive/Storage_Atlas_Pre_LargeSharedTimber_2026-10-07. FGX/AE reimport, state UV migration, cooking and in-game review remain separate.


## 7 October2026 — medium projecting ridge

7 October2026. Medium now has a bevelled ridge beam 7.6 units wide, between small5.4 and large9.8. It projects about4 units beyond each prior ridge end. Its top is81.76units; body, eaves and roof slopes retain their approved dimensions. The existing plum timber patch is reused.

Only the old ridge faces were replaced. Existing non-ridge UV1/UV2/UV3 are preserved; new ridge AO faces fit inside old ridge allocations. Geometry AO rebaked into the existing180square M slot. Other atlas/AO regions remain unchanged. All saved scenes pass validation.

| Model | CN6 vertices | Triangles |
|---|---:|---:|
|S|871|519|
|M|1030|658|
|L|1878|988|
|LeanTo|330|178|

Clean official Blend and CN6 updated. Medium backup *_pre_medium_ridge_2026-10-07.blend binds to Textures/Archive/Storage_Atlas_Pre_MediumRidge_2026-10-07. FGX/AE reimport, state UV migration, cooking and in-game review remain separate.
