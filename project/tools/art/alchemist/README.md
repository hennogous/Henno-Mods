# Alchemist source

The [brief](../heroes/CSC_APOTHECARIES_Alchemist.md) describes the two appearances. The production mesh uses the compact study's scale and local frame. The standalone chart builder generates CN6 streams with sharp seams and independent lightmap islands. The editable Blender files are in Working Files under 3D Art/APOTHECARIES/Alchemist/_FINAL alongside their CN6 exports. Both paints use the standing mesh. The bench and cart are independent assets. The game places them from the saved ASTs.

## Reproduce the streams

From the repository root in PowerShell, with Blender 5.1, Python, NumPy, Pillow and SciPy installed, use a fresh output directory outside the source project.

```powershell
$src = 'project/tools/art/alchemist'
$out = "$HOME/Desktop/Codex/Alchemist-repro"
New-Item -ItemType Directory -Force $out
python "$src/prepare.py" $out
& 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe' -b --factory-startup --python-exit-code 1 -P "$src/bake.py" -- $out
python "$src/paving.py" "$out/maps"
python "$src/native.py" $out
```

The default build writes the CN6, bake and paving maps to the output directory. Compare with the permanent CN6 and Source files. When the UV layout changes, review the profile in csc_model/textures, the hero audit probes and the XCF paths together. All positions are in Blender tile units. UV1 and UV2 occupy the lower left cell. UV3 lights the upper windows and the firebox below the still in Worked. The damaged shell stays dark. The Alchemist has a fitted cobble material. The paving generator samples complete courses from the Apothecary B and H maps, then builds square end stones with both bevels intact. Its two 1024-square maps share the same opacity at every mip. Compare the generated DDS, TEX and MTL files with Textures and Materials in the project. Both the standard and Service assemblies keep it visible in Worked, Unworked, Construction, Pillaged and Unbuilt.

Append `--convert` to the native command to update project FGX/GEO through the Windows converter. The old `paint.py` can still reconstruct the original UV study and profile in a scratch directory. Running it with `--apply` would replace the finished painting.

Use the painted masters in Working Files under `3D Art/APOTHECARIES`. The two Painted groups in `Atlas/CSC_Atlas_B_APOTHECARIES_2k.xcf` hold the standard and Service colours. Pair each with the matching storage layer. The registered full-resolution Alchemist maps live in `Alchemist/Source`. The original paintings and packing instructions for all three heroes live in `Atlas/Painted-06`. Check the current XCF for later edits before rebuilding. Review both diffuse maps and the shared normal at 1024 square and in game.

Keep the glow on the surrounding wall. The `ROOMS` entries in `surfaces.py` register the window openings and full wall projections to cell 2 of `CSC_ALL_E`. When moving an opening, update its room, inspect the UV3 projection across the reveal and check the gable and tower samples in the hero profile. Compare the soft falloff with Bakers and Firaxis in the [lighting checklist](../heroes/README.md#emissive-style).

Both paint materials use `CSC_APOTHECARIES_O`, a linear R8 opacity map. Read the red channel when extracting a PNG from the DDS. The two large receivers share the fill heights in `building.FILL` with the paint generator. Each has a flat liquid surface beneath a translucent shoulder. Keep the small bottles on the opaque part of each swatch and the other atlas cells white.

The amber and aqua receivers own the 128-square cell at (384, 0) in
`CSC_ALL_E`. Both sides of the waterline use the same height
projection. The glass and the flat liquid disk sample columns 416 and 480
respectively for amber and aqua. The recipe in `paint.patch_receivers`
uses one quarter of the linear emission of the first in-game study. To refresh just
these strips, pass the current DDS as a bytearray to that function and
save the result. Keep the rest of the painted sheet intact. Check the
two peak channels and receiver UV3 coverage with `audit_hero.py`, then
compare midnight and daylight at vanilla maximum zoom in DX11.

The standard scene uses 2,279 bespoke vertices, including eight for the apron. The cart adds 219, bringing the Service version to 2,498 of the approved 2,500. Preserve the continuous UV strips around narrow frame members and the inside returns visible in the damaged shell. Inspect both scenes with backface culling on across the [checklist camera range](../heroes/workflow.md#what-to-verify). Keep the rear plaster facing out and the interior surfaces visible through broken openings. The hero sightlines check the rear wall, post returns, broken deck, tower belt and open boiler.

The terrace joins the receivers to the hearth under the still. Keep the firebox on the long diagonal. The eight-vertex apron follows the bend of roads 04 and 05 into the feathered verge, keeping the dirt track clear. The paving wraps around the amber receiver and continues past the diagonal tower steps. Adjust the half-stone intervals in `paving.py` to change this edge. The eight mesh vertices only bound the projection. The generator checks the transparent border. The current export has at least 10 texels of clear space, and the 311 stones reach a maximum road alpha of 88/255 at a sampling interval of 0.14 tile units on both layouts. When adjusting it, check the stone footprints against the alpha of the Ancient and Classical road strips on both bases. The round chimney behind the still shares the hearth masonry. Align the Worked smoke point in both ASTs to the cap and the native shaft probe to the surviving stack. The copper arm feeds both receivers. Keep the lower boiler and brass band over the hearth wherever the building or its shell is shown. Construction and Pillaged share an open rim with an inward-facing copper lining and recessed floor. The head, pipes, receivers, bellows and shelf appear only with the complete still. The shared shell uses 1,903 vertices. The tower opening cuts through both ceiling layers, exposing a lined curb, surviving joist, broken ends and the upper room. The damage smoke starts inside this room at local height 97. Check the smoke sightline and the vertical opening in both appearances after edits.

Both ASTs attach two Firaxis `PROP_Scaffold_A` frames on grade, scaled to 0.76 at the wing and 0.78 at the tower to match the Herbalist and Apothecary timbers. The Pantry supplies the geometry, material and Construction-only visibility. Each adds 302 shared vertices. Inspect them in the assembled game view. The isolated shell master omits both attachments.

The Construction mesh fits both bays of `Object19929` from the Firaxis Pantry `DIS_COM_Market_CON.fgx` through `../market_scaffold.py`. The terrace frame rests on the raised end where the amber receiver normally sits. The narrower top frame bears on both planks of the tower scaffold. After the native step, run [platform stock](../../blender/csc_model/README.md#raised-construction-stock-and-pillage-debris) before converting the final CN6. It merges unused scaffold seams (588 to 440 vertices) and adds 128 vertices of firebrick, coping and planks. The shell, staging, supplies and permanent apron total 2,479 vertices. The two shared frames bring Construction to 3,083. After moving a support or changing the donor, check the foot positions against the actual terrace and plank surfaces, including the gap beside the ladder.

Pillaged uses `StillBreakage` on both platform heights. The broken copper line replaces the section that connects the receivers to the still. Keep the two frames and `HearthStock` hidden. Apply `DefaultBurnMaterial` to the shell and broken pieces only in Pillaged. Preserve the existing debris attachments at ground level.

The leather, leaves and mineral samples occupy the two previously unused tile and slate swatches.

The optional `--seed` flag is for initial assembly in an empty staging copy only. It refuses to overwrite an existing AST. Preserve later Asset Editor changes to placements, rotations, duplicates, debris and the two base layouts. Base 04 starts from 02 and borrows 03's large store and moving delivery. Base 05 starts from 03. Both use a unique fountain attachment and remove the well bench. The full combined Service base is a separate stage.

Run the hero, Quarter and texture-change audits in the [workflow](../heroes/workflow.md), cook CSC_Tilebases and repeat the live comparison before publishing a revision.
