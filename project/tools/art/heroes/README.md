# Quarter hero review

Use the [checklist camera range](workflow.md#what-to-verify) for every hero.
Orbit at roughly building height and above with backface culling enabled.
Model the inner surfaces visible through openings and damage. For a service
bay, add `service_portal.lining` probes to the profile. Each named probe gives
an interior point, a unit sightline in building-local coordinates and the
expected distance to the first inward-facing triangle. Test visible side walls,
returns and back stops on both native exports. The clearance test separately
checks the animated approach and the door swing.

For a wall or soffit exposed in only one state, put the same point, unit
direction and first-hit distance in `sightlines` under `Worked` or `CON+PIL`.
Aim from the viewer's side. Only require surfaces visible within the camera
range. The Alchemist profile checks the rear wing, broken deck, tower belt
and open boiler. Keep underside-only probes for optional troubleshooting.

Use this check for each new custom hero, including revisions to a shared
Construction and Pillaged (CON+PIL) model. Start with a short architectural
brief. Agree what the building does, why its rooms and yard are arranged
that way, what is historical or invented, and how the silhouette, materials
and circulation support the occupation at gameplay scale. Pick Firaxis
comparisons. Record the approved composition and default and Service palettes.
A second storey needs a purpose. Height alone is not a requirement.

Check the unfinished frame from a low corner view as well as gameplay zoom.
Follow the retained tiles down through rafters and plates to the posts. Leave
unfinished bays open and give the surviving timber a plausible bearing. For
vulnerable joints, add `shell_timber_contacts` in house-local units at a cut
end or beneath a roof face. The native audit checks for timber within 0.2 units
of each point. Inspect both sides of the joint visually as well.

## Run on Shadow

From the repository root, using host Python with NumPy and Pillow, the
Pantry and the same Windows FGX reader as the AE renderer, run

```powershell
$out = "$HOME/Desktop/Codex/CSC-hero-audit"
python project/tools/art/audit_hero.py CSC_APOTHECARIES_Herbalist --out $out
python project/tools/art/audit_quarter_bases.py --quarter APOTHECARIES --pantry "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization VI SDK Assets/Civ6/pantry"
python -m unittest discover -s project/tools/art -p "test_audit*.py"
```

Pass `--blp <path-to-CSC_Tilebases.blp>` after cooking. The focused command
fails on findings. It reads current FGX files through the renderer's
content-addressed extraction cache. It does not open the game. The optional
BLP check looks for registered names and the reference hex. Verify the loaded
package in the game log separately. The Quarter command checks state and
Landmark wiring, including missing profiles, without native extraction. It
also reports unfinished stages. Use `--strict` for complete Quarters.

## Configure each building

Copy [the Herbalist profile](CSC_APOTHECARIES_Herbalist.json) to the exact
standard AST stem plus `.json`. Set the building ID, Quarter, Service
interval and real brief. Use that hero's own dimensions and reviewed
placements. The current convention uses one shared intact FGX, a second
`_CON+PIL` FGX with `_Shell` and `Scaffolding`, and `_2` for the Service AST
and paint. For a hero using additional Firaxis scaffold attachments,
list their AST names and counts in `native_scaffolds`.
The audit checks the child assets for Construction-only visibility and
counts their vertices as shared. See the Alchemist profile for an example.
Extend the checks for new group layouts, extra eras or genuinely
different structures before adopting them. Legacy Bakers and Tailors
scenes keep their existing checks.

- **Architecture.** Share the plinth, openings, floor band, supports and
  roof course dimensions in the recipe. For each retained door, window,
  wall, floor transition and roof edge, add named `surfaces` samples.
  Each entry contains an XYZ point and optionally the expected UV1.
  Use multiple points across jambs and sills to catch stretched textures.
  Set `origin` and `yaw` to the placement baked into the FGX, in Blender
  units and degrees. Sample points are house-local. UVs are relative to
  `atlas_rect` in the extracted FGX convention, V increasing downwards.
  Tolerances are 0.5 model units and 0.006 of the allocated sheet.
- **Foundations.** Compare the building mesh with nearby Firaxis examples.
  Add `surfaces` probes along the buried perimeter, at changes of course,
  under the doorstep and on the feet of retained supports. Inspect both
  states with the ground hidden. A low scaffold can mask a shallow wall
  in the overall bounds. Check terrain contact on a slope and a riverbank.
- **Production atlas.** Finish the [Working Files handoff](../../blender/csc_model/README.md#finish-a-3d-asset-on-shadow).
  Set `quarter_atlas` to true for finished custom buildings. Use the actual
  512² cell for `atlas_rect`. The Quarter audit checks both paint bindings,
  the shared N/M/G/AO maps, 1024² DDS dimensions and matching TEX files.
  For a separate Quarter state atlas, set `state_ao` to its texture stem.
  The native audit checks the red channel at UV2 triangle centres in the
  allocated cell for the building and footings in both states. Compare the
  bake's island layout and gutter widths separately before publishing.
- **Paint and relief.** Follow [painted textures only](workflow.md#painted-textures-only)
  for the building and its props. Record the original paintings before signing
  off on paint. Set `texture_profile` for every custom hero. Run the
  [technical map checks](../../blender/csc_model/README.md#generated-texture-checks)
  for all maps, including attached props. For tiled slopes set `roof_uv.rect`
  to the whole swatch, `span` to model units per unit UV within the allocation,
  and `triangles` to the intact and CON+PIL counts. Both principal scales
  must stay within one percent of that span on each exported triangle.
- **Broken openings.** Record the intact painted frame with `frames` probes.
  Require actual surviving wood within 2.3 units in `timber_rect` and an
  unobstructed ray through each broken `openings` entry (point, inward normal).
  Leave the opening empty. Never clip a dark window or hanging goods across
  a break. Complete openings on retained walls still need their intact paint.
  A deliberately lost wall needs a documented reason. Do not copy a blank
  wall over an existing opening. For `grain`, give two points along each
  representative board with the grain along U. Inspect every other beam,
  post, door, upright, plank, shelf and prop by eye.
- **Ground and props.** Declare the wear model and exact counts of regular
  attachments in `props`. For permanent paving, list the exact visible states
  in `wear_states`. Ordinary wear defaults to Worked with optional Unworked.
  Keep bespoke nearby details with the house where
  they can follow its terrain. Verify separate props have independent pivots,
  permanent culling and safe state inheritance. Inspect embedded props too.
  Verify landings and shelf contact from the side. Check on slopes, since
  two independent terrain samples can move relative to one another.
- **Service.** Keep placements and switch paint. Describe the approved road
  delivery asset and `road_position` in tile model units. Provide roof and
  trim rectangles inside the building's atlas region. The luminance check
  catches a missed inversion. Compare hues against the Quarter icon, check
  the cart reaches the road, and inspect clearance for the Stage 2 donkey.
- **Damage.** Use the actual Pillaged smoke trigger and owner. Check the
  source behind the wall and a visible exit for the moving plume. The ray
  test approximates the default camera. Store `debris` and `prop_debris`
  by attachment label without `Debris_`. Each value is X, Y, scale and yaw
  in degrees relative to the named owner. Use labels ending in `Roof` for
  major roof losses. The Wind Mill and Textile Workshop reference planes
  span 135–150 units. The 100.4-unit reusable card allows scales 1.30–1.55.
  Fit smaller debris to the collapsed object, with its own pivot when
  detached. Placement tolerances are 5 units, 10 degrees and 10% scale.
  Recalibrate changed assets from geometry, never just the AST slider.
- **Light and budget.** Reserve a region on the shared 512² emissive sheet
  and record its UV3 rectangle and occupied floor height range. Check
  the unlit UVs of bespoke props, the night mask, shared normal/AO maps
  and separate paint. Review the 2,000 ±10% vertex target for each state
  independently. The report assumes prefixed bespoke props and shared
  library assets. Confirm those reuse decisions. It counts direct meshes,
  immediate placements and their debris, excluding base scenery and FX.

## Emissive style

Run the window calibration for each hero, including after a shared atlas
repack. From the repository root on Shadow use

```powershell
python project/tools/art/audit_texture_changes.py --emissive-only --out "$HOME/Desktop/Codex/window-check/lighting.json"
```

The hero and full Quarter audits use the same comparison. The normal changed
texture audit checks every profiled consumer of a modified E sheet. Supply
`--pantry` when the SDK is installed elsewhere. Inspect each
`*-window-calibration.json` beside the output. Missing reference data is a
finding. Check the actual profile list, especially when adding a new hero.

Use the 512² sheet's normalized top-left `light_rect` and exclude any
`equipment_light_rect` before filtering. The validator reads four ordinary
shop rows from the Pantry's `DIS_COM_Base_E` and two Bakers controls. It
measures linear sRGB luminance in the brightest tenth of amber pixels by
red channel and the 95th percentile over amber pixels after a 1.5 texel
Gaussian blur. Dark frames contribute to the blur. Compare both measures.

The shop medians on Shadow were 0.205 and 0.149 respectively. Flag cores
outside 60–115% of the measured median and filtered values outside 60–130%.
These are CSC review bands. They allow for different pane widths and flag
the overly bright earlier loft and dispensary. Avoid copying a fixed gain
between buildings. If a deliberately unusual opening falls outside the
bands, document a comparable Firaxis opening and obtain visual approval.
Preserve the faint light on the wall as you lower the bright glass.

Always inspect each kind of opening in the cooked building at vanilla
maximum zoom with the same neighbours at 13:00 and midnight. The old
Alchemist passed the numerical check but still looked too bright. Keep
the matching captures, calibration report and visual decision under
`lighting`. Repeat for Service paint and check the damaged states.

Compare the effective Bakers `CSC_Atlas_E_BAKERS` and Firaxis
`DIS_COM_Base_E` maps with the new mask at native size and filtered to play
scale. Select an opening of similar size and use. Record the references and
the result under **lighting** in the hero record.

- Shape a warm amber core to the visible glass. Vary its brightness across
  the room and let a softer fringe fade into darkness. Keep mullions, frames,
  shutters and foreground objects legible. Reject solid yellow rectangles,
  white clipping and a bright outline around the whole window panel.
- **Check beyond the frame.** Trace UV3 from glass across the reveal onto
  neighbouring plaster, stone or timber. Leave room in the atlas for the glow
  to fade. A blurred glass panel fails if the adjoining wall samples black.
  Sample a bright pane, a dimmer point just outside the opening and a still
  darker point farther out. Check that the falloff survives filtering and
  remains visible in the cooked night view without lighting the entire wall.
  For separate pane meshes, record `spill_probes` as three pixel coordinates
  per opening type in the 512² sheet, measured from the top left. Set
  `window_paint_rects` in cell-local UV1 and `spill_heights` in model units.
  The native audit checks the two outer samples land on actual frame or wall
  geometry. Keep the visual comparison even when the numeric test passes.
- For a firebox, break up the coal bed with small red-orange fissures and a
  few hotter accents. Keep solid fuel and surrounding brick dark. Check the
  UV3 mask against the painted opening. Give equipment inside the light cell
  its own `equipment_light_rect` and `equipment_heights` in the profile so
  the occupied floor check remains independent.
- Inspect the cooked standard and Service appearances from the same camera
  by day and night with neighbours at vanilla maximum zoom. Check the light
  stays local after filtering and damage extinguishes it. Keep pillage FX
  separate. Verify all other consumers retain their cells and dark UVs.

## Visual acceptance

Save matched views from the actual game at vanilla maximum zoom, default
rotation, same ArtEra, neighbours, time of day and plot. Compare Worked
against Construction and Pillaged directly. Inspect the other sides as
well. Check floors and supports through openings, unobstructed roads,
terrain contact, contribution of ground wear, debris spread, multiple
moments of smoke and clean scaffolds. Check standard and Service, day and
night, construction, pillage and actual repair. The upstairs glow should
be warm and soft with dark mullions, merchandise and equipment. Test the
Service transition and restoration after repair in a real city. Record
what was actually tested, outstanding checks and the evidence path.
The numeric tests cannot approve these visual decisions.
