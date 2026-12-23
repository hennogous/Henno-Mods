# Quarter hero review

Whenever a player can see inside a building, model the visible inner surfaces.
Inspect openings and damaged states with backface culling enabled. For a service
bay, add `service_portal.lining` probes to the profile. Each named probe gives
an interior point, a unit sightline in building-local coordinates and the
expected distance to the first inward-facing triangle. Test the side walls,
underside and back stop on both native exports. The clearance test separately
checks the animated approach and the door swing.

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
and paint. Extend the checks for new group layouts, extra eras or genuinely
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
- **Paint and relief.** Set `texture_profile` for every custom hero. Follow
  the [generated texture checks](../../blender/csc_model/README.md#generated-texture-checks)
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
  attachments in `props`. Keep bespoke nearby details with the house where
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
