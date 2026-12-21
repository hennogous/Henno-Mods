# Apothecaries Classical 03 delivery prototype

Start with the three saved ASTs under `Civ Supply Chains/Assets`. The prototype
has the same sibling arrangement as Bakers and Tailors. The base owns
`CSC_APOTHECARIES_Storage_L` and `CSC_APOTHECARIES_Delivery`. Both use the
Bakers receiving position and orientation. The delivery owns a basket on
`Cargo` and the existing `CSC_ALL_Delivery_Donkey` on `DonkeyPath`. The
68-second parent keeps the working crane timing, adjusts the straight section
near the Herbalist and animates the two leaves on the same clock. Only this
Quarter uses the new parent geometry and clip. Preserve the no-random-offset
behavior, shared child and independent parked Service cart.

The empty western yard is reserved for the Apothecary. The 03 road and well
stay, with the turn beside the well left clear. Stock frames the receiving
lane on both sides. The large store and delivery are permanent. Other base
props retain normal culling.

## Review boundary

The prototype has no live XLP or ArtDef registration. Keep the 02 Herbalist
intact. The inspection pantry replaces its planter with a real opening and
substitutes 03 on the Herbalist-only selector for testing. Never publish that
selector or ship the open wall without its doors. Before enabling 03, resolve
the runtime load failure and plan the early closed doorway, later matching
Worked building, construction and pillage states. Test both roof variants,
slopes, river culling, the future Stage 3 occupant and the gameplay selector.

The Windows cooker succeeded. Two isolated game launches stalled at
`CONFIGURE_CONTENT` and a menu-only session acknowledged quit but failed to
exit. No map render was verified. The cause is unknown. Use a known-good
control and isolate the new resources before a further gameplay trial.
The original mod preferences and autosave set were verified after testing.

## Reproduce the review

Use a fresh scratch directory outside the mod, Blender 5.1 with the local
Civ VI animation and CN6 add-ons, CivNexus6, and the project's CN6ToFGX.
Run from the solution root in PowerShell. Stop on any nonzero exit.
The first block uses the saved clip and model. The cut is guarded against
changes to the 1,492-vertex Worked mesh.

```powershell
$dir = "$HOME/Desktop/Codex/CSC-03-review"
$tool = "project/tools/art/apothecaries_delivery"
$blender = "C:/Program Files/Blender Foundation/Blender 5.1/blender.exe"
$nexus = "C:/Program Files (x86)/CivNexus6_Release-1.3.3/CivNexus6"
python "$tool/assemble.py" "$dir"
python "$tool/models.py" "$dir" --saved
python "$tool/resolve.py" "$dir"
& $blender -b --factory-startup --python-exit-code 1 -P "$tool/clearance.py" -- "$dir" "$nexus"
& $blender -b --factory-startup --python-exit-code 1 -P project/tools/blender/review_quarter_base.py -- "$dir" CSC_APOTHECARIES_Classical_Base_03 --hero CSC_APOTHECARIES_Herbalist_2 --save
$scene = "$dir/blue-CSC_APOTHECARIES_Classical_Base_03-CSC_APOTHECARIES_Herbalist_2.blend"
& $blender -b --factory-startup "$scene" --disable-autoexec --python-exit-code 1 -P "$tool/preview.py" -- "$dir" "$nexus"
```

Open `Classical_03.blend` and scrub the labelled timeline. The Pantry Hex and
draped decals belong to this inspection scene only. Blue tint and level ground
are approximations. The loop test reads the exported FGXs back, samples 2,041
poses at 30 fps and checks the moving load, donkey, sled and gates against
the assembled scene. It allows deck contact, door frame contact and the
basket's hidden descent through the store floor. It also checks enclosure
during spawn and reset. Crane movement and the lift are visual checks.

To regenerate the parent instead, run these two commands in place of
`models.py --saved`. Use `assemble.py --regenerate` only to replay the original
proposal from Henno's 02 at b8073c9f. That option ignores subsequent AE edits
to the three new ASTs. All outputs stay in the inspection directory.

```powershell
& $blender -b --factory-startup --python-exit-code 1 -P "$tool/motion.py" -- "$dir" "$nexus"
python "$tool/models.py" "$dir"
```
