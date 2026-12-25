# Apothecaries Classical 03 delivery prototype

Start with the four saved ASTs under `Civ Supply Chains/Assets`. The prototype
has the same sibling arrangement as Bakers and Tailors. The base owns
`CSC_APOTHECARIES_Storage_L` and `CSC_APOTHECARIES_Delivery`. Both use the
saved large store pivot (−32.07260, 166.31338) and orientation. The delivery owns a herb box on
`Cargo` and the existing `CSC_ALL_Delivery_Donkey` on `DonkeyPath`. The
68-second parent keeps the working crane timing, adjusts the straight section
near the Herbalist and animates the two leaves on the same clock. Only this
Quarter uses the new parent geometry and clip. Preserve the no-random-offset
behavior, shared child and independent parked Service cart.

The district's Worked state guards storage. The Herbalist's independent
damage flag switches to the corresponding layout without a delivery.
After saving changes to Classical 03, 04 or 05 in AE, run
`python project/tools/art/stopped_deliveries.py --quarter APOTHECARIES --write` from
the repo root and audit the Quarter before cooking. Leave the derived
`_No_Delivery` files alone in AE. The damage variant for 05 also covers
the loss of the Herbalist while all three Services were active on 06.

Keep the shared donkey, its head dip, the sled and the hinges at native size.
The 78% Herbalist has its own lined bay with the hinges at local X = −45.
The opening is 26 wide and flares to 34 inside to clear the angled sled.
Check the full native sweep after any change to the bay or route, then inspect
the inside with backface culling enabled. The hero audit probes both exports.

The doors are centered on the west wall under the loft window. Both oak
corner posts survive. The Herbalist faces 11° about (18, −179.96036). The short
turns use the harness centre in that local frame. Keep the rear runner clear
on departure and open the leaves before the muzzle arrives. The moving box reuses the
Service cart's wicker sides, leafy top and material at 66% scale. Its bottom
sits on the deck. The hook lowers with the box at pickup and the hidden
slide ends short of the storage wall.

The empty western yard is reserved for the Apothecary. The 03 road and well
stay, with the turn beside the well left clear. Stock frames the receiving
lane on both sides. The large store and delivery are permanent. Other base
props retain normal culling.

## Review boundary

The inspection pantry registers the four entries and substitutes 03 on the
Herbalist-only Classical selector for playtesting. The production selector
still uses Classical 02. Both 02 bases carry the matching closed leaves.
Only the delivery supplies leaves on 03. Keep the temporary selector out
of production. Before enabling permanent Stage 3 selection check construction,
pillage, both roof variants, slopes, river culling and the future occupant.

## Load and unload regression

On Shadow, the Windows cooker accepted a skinned model with incorrect native
material bindings. Civ VI repeatedly stopped at `CONFIGURE_CONTENT` or hung
after acknowledging quit. The suspect model with the shared clip still
hung. The shared model with the new clip exited cleanly. Renaming the crane
meshes and converting again initially succeeded, but the same names later
failed. The names alone did not explain the difference.

Two conversions of byte-identical centered-door CN6 produced different FGX
files. Their decoded mesh data and skeletons matched except for the material
names. The failing export used `CSC_APOTHECARIES_Herbalist_Paint` on all ten
meshes. The working export used `CSC_APOTHECARIES_NE` on the nine crane meshes
and Herbalist paint only on the double doors. Swapping just the model back,
keeping the new herb box and clip and recooking, cleared content configuration.
The exact internal engine failure is unknown. A separate earlier pause in
localization did not recur on the same package.

Keep the accepted native file for animation-only changes. The model builder
checks the actual saved FGX and retries a rejected conversion in a fresh
process before staging it. The resolver also rejects an incorrect binding.
The normal skin report and a correct Blender render using AST overrides both
miss this failure. Verify map load, the moving assembly and clean unload.

## Reproduce the review

Use a fresh scratch directory outside the mod, Blender 5.1 with the local
Civ VI animation and CN6 add-ons, CivNexus6, and the project's CN6ToFGX.
Run from the solution root in PowerShell. Stop on any nonzero exit.
The first block uses the saved clip and model. The Worked and damaged masters
share a real framed opening. Run the hero probes after geometry changes.
For a placement change update `herbalist_site.py`, placements and hero profile,
regenerate the fixed and moving geometry together and rerun `motion.py`.
Use `resolve.py --neighbour PATH_TO_STAGE` to include the adjacent hero and cart.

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
box's hidden descent through the store floor. It also checks enclosure
during spawn and reset. Crane movement and the lift are visual checks.

To regenerate the parent instead, run these two commands in place of
`models.py --saved`. Use `assemble.py --regenerate` only to replay the original
proposal from Henno's 02 at b8073c9f. That option ignores subsequent AE edits
to the four new ASTs. All outputs stay in the inspection directory.

```powershell
& $blender -b --factory-startup --python-exit-code 1 -P "$tool/motion.py" -- "$dir" "$nexus"
python "$tool/models.py" "$dir"
```
