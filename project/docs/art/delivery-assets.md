# Delivery assets

## Current donkey routes, 26 December 2026

The Wind Mill uses the original `CSC_ALL_Delivery` clip. The Textile
Workshop uses the same rig with `CSC_TAILORS_Delivery` and the current
[Workshop placement](../../tools/art/textile/README.md). The Herbalist
uses the [Apothecaries rig and hinged doors](../../tools/art/apothecaries_delivery/README.md).
All three use the same full-size animated child. See the historical names
below for the original two-Quarter setup.

Run `python project/tools/art/delivery_pace.py <path-to-extracted-clip.na2>`
on the 30 Hz native readback. The check measures the harness centre over
half-second windows. Loaded and empty legs have different lengths and clocks.
Compare each leg separately. Ignore the crane wait, easing and hidden reset.
The custom approaches allocate time by distance and heading change after
fitting the doorway. Retain the shared transfer, clock and gait. Recheck
mesh clearance after retiming because the head dip stays on the shared clock.
Test all delivery bases with both appearances, including parked carts.

Canonical source identities after the 24 October 2026 cleanup:

| Asset | Purpose | District consumers |
|---|---|---|
| `CSC_BAKERS_Delivery` | Crane, route, flour cargo and separate donkey | Bakers Classical 03, 04, 05, 10 |
| `CSC_TAILORS_Delivery` | Same working delivery setup with textile cargo | Tailors Classical 03, 04, 05, 06 |
| `CSC_ALL_Delivery_Donkey` | Shared independently terrain-following donkey/sled | Both delivery assets above |

The accepted `CSC_TRIAL_BAKERS_Delivery_Split` and
`CSC_TRIAL_Delivery_Donkey` supply the behavior. The user's temporary canonical
copies were removed before cleanup; those copies had `Standard_Landmark`, whereas
the accepted trial versions use `Standard_LandmarkNoRandomOffset`. The canonical
assets preserve the accepted no-random-offset behavior, child attachment phase
settings, cargo transforms, materials, state visibility and the 68-second clips.

The numbered Bakers delivery and both Tailors deliveries were semantically
identical within their Quarter. They now share one parent asset per Quarter.
No district placements were changed.

## Geometry and animation identities

The active geometry and animation resources are:

- `CSC_ALL_Delivery` — the accepted centered crane/route model and clip,
  previously named `CSC_ALL_Delivery_Pivot`.
- `CSC_ALL_Delivery_Donkey` — the accepted separate donkey model and clip,
  previously named `CSC_TRIAL_Delivery_Donkey`.

All four FGX binaries are byte-identical to the accepted inputs. Internal native
model, mesh, bone and animation-track identifiers remain unchanged, including
historical TRIAL strings inside the donkey's native binding names. These are
compatibility identifiers, not additional browser assets. GEO/AST binding fields
retain matching internal identifiers; public resource names, descriptors,
filenames and references use the canonical names above. Do not globally replace
internal strings or regenerate the animation solely to remove those labels.

Editable masters remain at the locations recorded in
[the original pivot and donkey work](storage-ground-pivot-trial.md). Historical
migration/export scripts contain the old trial names and must not be rerun as
current installers. A future export must target the canonical public identities
while preserving the matched native model/clip bindings.

## Cleanup and validation

Removed eighteen obsolete source files: the old combined Bakers delivery AST,
duplicate/renamed parent and donkey ASTs, superseded Pivot/TRIAL resource files,
and four unreferenced `CSC_TEST_TAILORS_Delivery_*` geometry files. The original
unused `CSC_ALL_Delivery` model/clip pair was replaced by the accepted centered
pair under that canonical identity. All former files are backed up.

The two Bakers' `Storage_L_No_Delivery` assets survived that cleanup. On
27 December 2026 both were retired after moving the four ground-wear decals
to the Wind Mill district layouts. See [the current route rules](expanded-building-art.md#animated-deliveries-and-damage).

Updated eight district references, the Tilebases XLP, ModBuddy Content entries
and AssetCloud records/dependencies. Checks confirm:

- duplicate equivalence and exact behavioral preservation under the rename;
- byte-for-byte parity of the four accepted FGX files;
- all three canonical assets resolve in all five states;
- Windows and MacOS isolated tilebase cooks pass and contain the canonical
  entries, without the retired parent entries;
- no retired public asset/geometry/animation references remain in the active
  graph;
- every installed game file retains its original hash.

The source cleanup is complete. **It has not been deployed over the installed
mod**, because the current human-owned game is protected by the project handoff.
The separate art cook does not deploy the pending gameplay changes in the working
tree. A later authorized normal build will install the renamed source assets.

Evidence, before snapshots, isolated platform packages and verification reports:
`C:\Users\Shadow\Desktop\Codex\CSC_Storage_L\delivery-cleanup-20261024`.
Utility: `project/tools/art/cleanup_delivery_assets.py`.
