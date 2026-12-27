# CSC custom hero workflow

Use this list for new and revised Quarter heroes, including partial tasks. The agent owns the record and the checks. Henno owns design choices and approvals. Respect his current scope, pauses and saved edits. Check the existing brief, record and latest images before acting. Reuse earlier decisions. If asked for a preview, deliver the preview and leave later work open.

Run from the repo root, substituting the standard AST stem. Use `--init` once for a new hero. The command reads the checklist below and the building's record in `memory/hero_reviews`. New checks start open even on an existing hero.

```powershell
$hero = 'CSC_APOTHECARIES_Apothecary'
python project/tools/art/hero_progress.py $hero
```

Work in any order. The middle column lists which changed inputs can make prior evidence stale. It does not impose a sequence. Before an edit run `--change <id> --note "what changed"` for the affected inputs. After a check run `--record <id> checked --note "what I saw and where"`. Add repeatable `--watch <file>` arguments to fingerprint key files such as a saved XCF, exported geometry or an approval capture. A changed or missing watched file reopens dependent checks on the next read. Use `partial`, `waiting` or `na` with reasons. Reserve `na` for genuinely inapplicable work. Record approvals in the user's own terms, with the scope they approved.

Before a handoff, interruption, or a switch to another asset, update the record with `--next "current source, next action and holds"`. On return, use `--details`, inspect the files and account for untracked changes too. Report material findings and outstanding work briefly. Use `--ready` before claiming the whole building is complete. It checks recorded coverage, watched files and presence of the native profile. Run the actual validators and look at the results separately.

For example, log a roof retint with `--change paint --note "Henno retinted the roof"`. Compare both paints and repeat the affected reviews. Reuse unchanged work once verified. Record refreshed evidence with its watches again. One changed input can reopen several checks, even across a gap in earlier work. A changed requirement reopens its row too. Keep explicit holds in `--next` until Henno lifts them.

## Painted textures only

Use **painted texture artwork only** for every custom Quarter hero. This covers Standard and Service, every visible state, repairs, equipment, bespoke props, decals and new shared surfaces made for the hero. This hero rule takes precedence over general prop guidance that permits procedural artwork. Keep existing approved Pantry and shared assets on their original materials.

Start with an existing painted source or paint to the approved geometry and UVs by hand or with an image model. Keep the full-resolution painting and its editable source. Flat colours, clay and UV grids are for geometry checks only. **Do not generate surface artwork with code, noise, pattern generators or procedural shaders**, even as an interim paint pass. That includes tile courses, masonry, grain, fabric patterns, wear and ornament. Retinting or exporting a procedural texture does not qualify it as painted.

Inspect the mapped base colour on its own at gameplay scale beside Firaxis references before deriving relief or packing the atlas. Scripts may register, mask, retint, pad and pack painted art, bake geometry AO, and derive aligned technical maps from authored features. Preserve the painting as the source of visible detail. Numeric texture checks measure the result and cannot establish how the art was made.

For `--record paint checked`, identify the painting method, source and covered regions in `--note`. Supply each original painting with `--painted-source <file>` (repeatable). This declares that you inspected the source and confirmed painted authorship. The tracker fingerprints the files. A script, procedural output, rendered preview or test report cannot substitute for a painting. If the source or its authorship is unresolved, record `partial` or `waiting`. Keep paint-dependent checks open until the painted material has been reviewed.

### Keep companion maps aligned

After repainting either palette, inspect the current normal relief and regenerate
gloss from the registered surfaces. Compare metalness with the painted hardware,
glass, glazed pottery and neighbouring wood. Inspect the masks and their edges.
An all-black metalness cell is valid for a building with no exposed metal.
For a pure retint verify the companions still align before retaining them.
In the hero profile, declare `metalness.metal` for full metal swatches and
`metalness.fittings` for small metal details on another material. Use names
from the texture profile. Remaining regions are checked as nonmetallic.
Use `"metalness": {}` for an entirely nonmetallic building. For different
coverage or material response, calibrate the checks against the actual art.

After reviewing the maps, run `python project/tools/art/companion_maps.py <hero> --record-reviewed`.
Keep the resulting per-building file in `project/tools/art/companions` with the art.
The hero and changed-texture validators check both palettes, N, G and M including
cell mips. A changed record requires review. Never refresh it just to clear a failure.
Use `roof_gloss_min` in the profile for a calibrated roof with dull joints and
brighter tile faces. Painted-06 scores around 0.8 with a 0.4 floor. For Apothecaries
run `python project/tools/art/apothecaries_gloss.py <scratch-folder>` to stage G/M
from current standard paint and relief, preserving the shared storage quadrant.

## What to verify

**Camera range for structure and shell.** Start with the camera roughly level with the top of the building. Orbit a full 360° and repeat at higher viewpoints through gameplay angles to overhead. Include rear elevations, corners and oblique views into openings. Check the exported geometry with backface culling on in both appearances, all visible states and moving poses.

Fix gaps, reversed faces and missing interior surfaces visible in that range. Views from underneath are optional diagnostics. Skip geometry visible only from below, and keep the foundations needed on slopes and riverbanks.

| Check | Recheck after | Evidence needed |
|---|---|---|
| brief | - | Occupation, unlock and historical plausibility, inputs, work, customers, delivery, construction and load paths, upper room and light, gameplay exaggeration and progression. Agree what the player should recognise. Record approvals, constraints and open decisions. |
| references | brief | Use the Firaxis browser for named shape, material and occupation comparisons. Inspect geometry, B and N, nearby CSC buildings, Quarter icon and available props. Keep reference views for later comparisons. |
| concept | brief, references | Explore Standard and Service together. Distinguish inspiration, approved design and locked placements. Reject unhelpful image details. Preserve the accepted brief and later blockout decisions. |
| site | brief | Verify the actual era and base, stage combinations, storage, roads, neighbours, moving delivery and river margin. Use the Pantry Hex only as a guide. Start the scene front-right, front-left, front-right for stages 2, 3, 4 respectively. |
| blockout | concept, site | Compare storeys to Wind Mill house and Bakery at game scale. Record threshold, floor break, wall head and roof separately. Aim for 35–39 to the break and 20–30 above, explaining exceptions. Review plan and low corner. Check headroom, visibility, support and damage. Scale the whole building first. Keep shared deliveries at native size, testing the head dip and full parked sled. |
| allocation | blockout | Before detailing, list geometry versus painted surfaces, texture space per elevation, UV density and gutters, reused props, bundled work, independent pivots and provisional vertex cost. Protect silhouette, real openings and projecting features. Paint flush joinery and surface courses. |
| structure | allocation | Check the approved massing, doors, windows, deep foundations, footings, corner posts, grain direction and beam bearings. Whenever an interior is exposed, model inward-facing walls, returns, soffits and visible rear faces. Inspect the exported mesh with backface culling on through each opening, including moving doors. Keep shared geometry editable. Preserve AE placements. |
| yard | structure, site | Show one connected work sequence. Check the Pantry and shared library first. Keep native props as attachments. Bundle close bespoke details, give distant hero props independent permanent terrain pivots. Check contact from the side, materials and culling. Compare wear on/off overhead and at play scale. Keep paths intentional, avoid hard edges and clear the road. |
| service | yard | Preserve ordinary activity. Add recognisable loaded delivery on the road for the adjacent Service. Check the recipient, sightlines and clearance with the animated route, storage and other carts. Verify Stage 2 exit, concealment and door timing where applicable. |
| paint | allocation, references | [Painted textures only](#painted-textures-only). Verify and fingerprint the original paintings for every new surface, including props. Reject procedural artwork. Compare Standard and Service B alone with Firaxis at gameplay scale. Check recess shadows, grain, edge light, readability, upper-floor proportions, roof texels, stretching, prop samples, Quarter colours and the dark/light roof and trim reversal. |
| relief | structure, paint | Inspect mapped B with normals off/on under two oblique lights. Check all materials, channel direction, shape alignment, seams, gutters, gloss and metal. Run named-region texture checks on both source paints, N and linear G. Define expected glossy/matte material pairs and verify them again on the bound DDS cell. For height-mapped decals, record the donor and actual linear height ranges on opaque texels. Start comparable paving at 90–99 on the 8-bit scale (Apothecary). Preserve B/H coverage and mip alignment. Inspect cooked daylight and midnight at vanilla max zoom for black joints, striping or exaggerated relief, including overlaps and exposed edges. |
| shell | structure, yard | Match retained elevations, supports, window frames, floors, roof and buried perimeter to Worked. Repeat the inward-face check through missing roofs and all newly exposed interiors in Construction and Pillaged. Inspect exposed timber ends and surviving tile support from both sides. Fit scaffolding to the work. |
| effects | shell, service | **Custom construction materials and pillage debris are required on both variants.** Stage a supply of the building's own materials beside the unfinished work, such as stacked beams, spare tiles or brick courses. Fit the scaffold separately and keep access open. Register distinct shell groups in `construction_supplies` (Construction only, no burn) and `breakage` (Pillaged only). Set `DefaultBurnMaterial` on the visible pillaged shell and every broken group. Seat fallen pieces on the actual yard, terrace or platform beneath the loss. Check the contacts and legibility at vanilla zoom. Retain fitted ground decals, independent prop debris and screened smoke. Verify Worked props and chimney, hidden attachments, Unbuilt and repair. Treat Unworked as informational. |
| lighting | shell, paint | Run the [Firaxis E calibration](README.md#emissive-style) and record the per-hero report alongside the Bakers controls. Show soft amber glow **outside the window frame** on mapped wall surfaces, fading to darkness at game zoom. Check the pane, frame and wall before and after filtering. Save reference masks and matched cooked 13:00 and midnight views of both appearances at vanilla maximum zoom. Check dark dividers, local embers, unlit props, dark reserve and unchanged adjacent cells. Confirm room and equipment light switch off in Construction and Pillaged. |
| ao | shell, service | Bake isolated UV2 for intact and damaged structure including buried walls and affected props. Verify padding, AO strength, topology and shared islands across appearances. Recheck after UV or geometry edits. |
| atlas | relief, lighting, ao | Keep full-size editable paint and retint paths. Verify 1024² Quarter B/B_2, N, M, G, AO, shell AO where used and separate shared 512² E. Check 512² cells for heroes and storage, bespoke and shared prop ownership, colour space, gutters, mips and unchanged neighbours after conversion. No stray pilot references. |
| assembly | atlas, effects | Check actual saved masters and export validation, weights, pivots, native FGX/GEO, AST groups, attachments, preservation of AE edits and materials for each appearance. Compare native split counts per visible state to the advisory 2,000 ±10% vertex target. Separate bespoke costs from reuse. Explain overruns. |
| wiring | assembly | Verify XLP, ModBuddy, base and building ArtDefs, real Service requirements, SQL, Lua mirror, ranges and priority. Remove preview aliases from production. Validate correct active and inactive pairings. |
| audits | wiring | Maintain the [individual JSON profile and audit tests](README.md) for the actual structure. Run both native hero and Quarter checks. Read findings even on exit zero. Classify unrelated unfinished stages. Check changed texture coverage. |
| cook | audits | Build the actual production source against current main. Record the revision, package identity and logs, repeat package checks with the BLP and confirm which package loaded. A disposable alias cook remains preview evidence. |
| preview | blockout, service, paint, relief, effects, lighting, ao | Keep same-camera previews at the requested milestone. Identify the revision, camera, neighbours, forced selections and any substitutions. Track unfinished variants. Preview evidence can be collected early. |
| game | cook | On Shadow use FireTuner without desktop automation. Compare both appearances at vanilla max zoom on the same plot. Inspect Worked, Construction, Pillaged, repair, night, actual Service off/on/off, sloped and riverside contact, delivery and culling. Check shared consumers. Record load times and restoration. |
| handoff | game | Reopen [permanent editable masters](../../blender/csc_model/README.md#finish-a-3d-asset-on-shadow) in Working Files. Reproduce exports without scratch inputs. Save source maps, review evidence, recipe, per-model masters, final exports and HANDOFF.md. Record the saved AST for later icon/SV work. |
| acceptance | handoff | Record the user's actual final decision, known compromises and delivery scope. Respect separate authorization for commit, push or installation. Check the diff and leave unrelated edits alone. |

## How to apply the list

Use CSC's art production conventions and project art plan for local choices, civ6-art for engine details and visual-development for judging the result. The choices in the approved brief govern this hero. Keep manual AE edits. Legacy kit shell naming and manual debris workflows apply to their existing assets. For a unique hero fit its own shell and debris. A Service appearance can share the same standing mesh. Keep its paint, delivery and selection checks. A forced image cannot prove live selection.

Compare matched before and after views for fixes. Use independent visual and technical reviews for consequential choices within current permissions. Label self-checks. Run the relevant checks when useful, then repeat against the saved revision at delivery. See [hero audit commands](README.md#run-on-shadow) and [paint and normal checks](../../blender/csc_model/README.md#generated-texture-checks). Include the saved Blender validation for applicable masters. Record exact limitations when a checker lacks coverage. Never turn a visual judgment, human approval or future stage into a pass because a script finished.
