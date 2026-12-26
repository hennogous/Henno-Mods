# Firaxis reference browser

Open `shelf/index.html` locally. The initial Shadow shelf is in
`Desktop/Codex/CSC-Reference-Browser-20261219`. To link a comparison,
generate a fresh [two-building study](../README.md) and use its output below.
The HTML reads an embedded catalogue. It needs no server, add-on or live Blender session.

## Use during modelling

1. Choose **Compare with Firaxis** from a full procedural review. The right-hand
   subject follows the standard or expanded Blender file by SHA-256. A changed
   or absent file needs a fresh study before it can be matched.
2. Search by gameplay ID, AST stem, era or culture. Searching includes unrendered
   entries. **Previewed only** limits results to the rendered set. For the
   Stonecutter, start with `BUILDING_WORKSHOP`, `DIS_PRD_FillerShop` and
   `IMPROVEMENT_QUARRY`. Choose a particular era and check **ArtDef variants**.
   Several bindings can share the same model.
3. Start in **Same scale**. Check height against the filler buildings, then
   compare the area of each roof, wall and opening in **Clay**. Switch to
   **Paint** to see whether additional contrast comes from the textures.
   Use **Fit each** for close inspection. **Ground plan** includes projected
   decals on a flat plane. Follow the route from the door to the yard.
4. Open **Measurements** for per-mesh counts, materials and texture sizes or
   **Blender study** for the packed inspection scene. Keep these local, separate
   from the mod and its export sources. Verify actual placement, wear and the
   occupational scene in the Quarter at vanilla maximum zoom.

Both sources use the same stage light, world and camera angles. Orthographic
span and offset are recorded so the page can align the ground at the footprint
centre without resizing geometry. Height is maximum Z above zero. Bounds and
counts include buried foundations. Counts exclude projected cards. Native
vertices are referenced FGX indices per visible material group and instance.
CSC uses its UV-split study counts. Seams and shared vertices can differ between
the two measures. Use triangles alongside vertices. Neither measures GPU time.

## Extend the existing shelf

Run PowerShell from the Henno Mods root. Use a trusted local shelf and cache.
The first FGX extraction builds the project's Windows `ExtractPropFgx` helper.
The worker uses background Blender 5.1 and the same packed stage as the
[procedural toolkit](../README.md).

```powershell
$lib = 'project\tools\blender\csc_model'
$browser = "$lib\references\browse.py"
$desk = "$HOME\Desktop\Codex"
$base = "$desk\CSC-Reference-Browser-20261219"
$pantry = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization VI SDK Assets\Civ6\pantry"
$shelf = "$base\shelf"
$render = @('--stage', "$desk\CSC-Model-20261219\stage.blend", '--blender', 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe')
$existing = @('--extend', '--pantry', $pantry, '--output', $shelf)
python -B $browser @existing --find Granary
python -B $browser @existing @render --select BUILDING_GRANARY
```

`--find` is a substring search. `--select` accepts exact AST stems or gameplay
IDs and renders every distinct matching model. The catalogue also prints a
PowerShell command for each unrendered native entry once a stage has been used.
Refresh the page after rendering. The default state preference is Worked,
Default, then Unworked. Use `--state` to select an advertised state. Quarry
defaults to stone. To inspect another resource, use for example
`--select IMP_QuarryREDO_ANC --resource RESOURCE_MARBLE`.
Each AST has one active preview. New runs keep older files under `renders/`.
Check warnings and the run's `blender.log` after failures.

## Rebuild or link a review

Use a fresh output directory for a new SDK or changed stage. This example
recreates the initial selection on Shadow using the variables above.
Set `$work` to the new study directory containing `stone` and `herbs`.
For inventory alone omit the rendering arguments and selections. To refresh
only the CSC models use `@existing @render --study` with each new build folder.

```powershell
$work = $run  # From the two-building study in the toolkit README
$shelf = Join-Path $base ('shelf-' + (Get-Date -Format yyyyMMdd-HHmmss))
$extras = @('DIS_CMP_Madrasa', 'DIS_CMP_University', 'DIS_CTY_Granary_CLA',
    'DIS_CTY_Granary_MD', 'DIS_CTY_Granary_RE', 'DIS_ENC_Armory',
    'DIS_HBR_Classical_Shipyard', 'DIS_PRD_Factory', 'DIS_PRD_FillerShopC',
    'DIS_PRD_HansaFillerShopA', 'DIS_PRD_Powerplant', 'DIS_REL_MeetingHouse',
    'DIS_REL_StaveChurch', 'IMP_QuarryREDO_ANC_BuildingA',
    'IMP_QuarryREDO_ANC_BuildingB', 'IMP_QuarryREDO_Cart', 'IMP_QuarryREDO_IND')
python -B $browser --archive "$base\source\1-civ_asset_tool.zip" --pantry $pantry --output $shelf @render --workshops --select @extras --study "$work\stone" --study "$work\herbs"
python -B "$lib\review.py" $work herbs stone --references $shelf --page with-references.html
python -B $browser --extend --pantry $pantry --output $shelf --review "$work\with-references.html"
```

The optional page and back link use absolute local paths. Regenerate both
after moving the folders. Each study requires its original manifest, validation
report and matching Blend files. The renderer verifies both geometry totals.
The normal build, review, AE assembly and export workflows remain independent.

## Scope and dependencies

The supplied Civ Asset Tool by the Civ Asset Tool contributors (GPL-3.0-or-later)
provides the map resolver. A fresh index checks the original ZIP against the
SHA-256 in `catalog.py`, loads only the three named Python modules in a temporary
directory in a separate Python process, and receives JSON. Review changes before
updating that pin. The repository bundles no add-on files. No extension
registration, server or executables from the archive are needed. Extending an
existing shelf does not require the ZIP.

The index covers base-game Pantry ASTs. Map lookups cover the resolver's
ArtDef entries and preserve explicit variant tags. Missing bindings can
coexist with resolved variants. Geometry comes from CSC's direct FGX reader
and saved-AST assembly logic. In the Workshop trial, the supplied CN6 importer
produced 1,002 vertices and zero faces with our converter's empty material
list. Restoring the GEO material group recovered all 519 triangles.

The renderer targets static map assets. Placement skeletons and repeated
attachments are supported. Resource tags filter conditional props. Terrain
projection, runtime selection rules, animated poses and effects can differ in
game. Units and leaders are inventory entries only for this workflow.

Run `python -B "$lib\references\test_references.py"` for the host-only checks.
