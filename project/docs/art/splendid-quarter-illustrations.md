# Splendid Quarter illustrations

Each illustration shows why the site could earn +4. The central Quarter has a recognizable Stage 2 building, two neighbouring materials and two neighbouring customers. The building is an artistic choice. The award still checks the district at completion.

Apply the [approved ink and shadow treatment](historic-moment-ink.md) to all new plates. Preserve the centre light when adjusting the buildings.

## Editable originals

Use `Desktop/Working Files/2D Art/Quarters/<Name>/Historic Moments/Splendid/` with Bakers, Tailors or Apothecaries. The earlier Bakers files one directory above are the version without the Wind Mill. Keep the approved folders intact and work in fresh copies. Only the DDS belongs in the mod.

| File | Purpose |
|---|---|
| `<Name>-Seven.blend` | Packed Blender 5.1 scene. Edit this for composition changes. The hidden Pantry guides cover seven tiles. Never export this scene back into AE. |
| `Splendid <Name>.psd` | Finished layered artwork. Edit the mask of `--ART--` for manual ink corrections. Keep the parchment and ragged alpha edge. |
| `<Name>.png`, `Card.png` | Transparent DDS proof and a parchment-backed proof respectively. |
| `scene.png`, `scene.layout` | Four-times-resolution data render and camera projection. Red contains lighting, green contains material classes and blue contains elevation. |
| `ink.cjs`, `pack.cjs`, `HistoricMomentCheatTemplate.psd` | Deterministic ink, rays, paper and original layered template. Running these recreates the procedural version and overwrites any later hand edits in the output folder. |
| `assemble.py`, `render_base.py`, `seven.py`, JSON files | Worked AST assembly, scene construction, placement records, roads, guides and neighbouring geometry. `audit.py` checks the saved blend. |

## Reproduce an approved plate

Run from the repo root in PowerShell with Blender 5.1, FFmpeg and Node on the host. This reads the approved sources and writes into a fresh trial directory. A matching SHA-256 for each output checks the complete conversion including transparency and layer data.

```powershell
$ErrorActionPreference = 'Stop'
$name = 'Tailors'
$source = "$HOME/Desktop/Working Files/2D Art/Quarters/$name/Historic Moments/Splendid"
$trial = "$HOME/Desktop/Codex/Splendid-$name-$(Get-Date -Format yyyyMMdd-HHmmss)"
$blender = 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe'
$dds = "Moment_CSC_Splendid$name.dds"
$texture = (Resolve-Path "Civ Supply Chains/Textures/$dds").Path
New-Item -ItemType Directory -Path $trial | Out-Null
& $blender -b "$source/$name-Seven.blend" --factory-startup -t 2 --python-exit-code 1 --python "$source/audit.py" -- "$source/render-report.json"
if ($LASTEXITCODE) { throw 'Scene audit failed' }
Push-Location $trial
try {
    Copy-Item "$source/scene.layout" .
    ffmpeg -loglevel error -i "$source/scene.png" -f rawvideo -pix_fmt rgb24 scene.rgb
    node "$source/ink.cjs"
    node "$source/pack.cjs" "$source/HistoricMomentCheatTemplate.psd" 1
    ffmpeg -loglevel error -i $dds "$name.png"
    foreach ($original in $texture, "$source/Splendid $name.psd") {
        if ((Get-FileHash $original).Hash -ne (Get-FileHash (Split-Path $original -Leaf)).Hash) { throw "Mismatch in $original" }
    }
} finally { Pop-Location }
```

For a geometry edit, render the edited scene at 1824 × 1328 using the saved Raw colour transform and replace the trial's scene input. Recalculate `scene.layout` with the projection routine at the end of `seven.py` if the camera changes. For a painted edit, preserve the PSD separately and check the flattened RGBA export against the painted result instead of running the procedural step again.

## Adapt a scene for another Quarter

1. Check the Quarter SQL for two valid material tiles and two customer districts. Check eligibility at completion, resource visibility and the illustrated +4 with the adjacency evaluator. Pick a plausible unlock era. Consult `CSC_Landmarks.artdef` for the worked base with only its first building. Use the normal building AST, with no active Service. See the [placement table and camera](../integrations/csc-historic-moments.md#splendid-illustration-workflow).
2. Copy the nearest approved recipe into an empty trial. Bakers uses Ancient roads, Tailors uses mixed Classical and Ancient roads. Update the collection labels and output names in `seven.py`, `audit.py` and `pack.cjs`. Replace neighbour calls to `place()`, small props and tree choices with examples appropriate for the new site. Keep the two front tiles open. Check the actual tree names on the new base before using the random tree picker.
3. Prepare the two current ASTs with the repo renderer, base first. Use a fresh cache. For example, after defining the variables above, run the following from the repo root with a **trial copy** of the Tailors recipe in `$scene`.

```powershell
$scene = "$trial/scene"
Copy-Item -LiteralPath $source -Destination $scene -Recurse
$mod = (Resolve-Path 'Civ Supply Chains').Path
$pantry = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization VI SDK Assets/Civ6/pantry"
$stems = 'CSC_TAILORS_Classical_Base_02','CSC_TAILORS_Textile_Workshop'
$jobs = foreach ($stem in $stems) {
    python project/tools/blender/render_ae_asset.py "$mod/Assets/$stem.ast" --mod-root $mod --output "$trial/jobs" --image-output-dir $scene --auto-frame --mode sv --resolution 640 --samples 2 --building-texture runtime --blender $blender --prepare-only | Out-Host
    if ($LASTEXITCODE) { throw "Cannot prepare $stem" }
    (Get-ChildItem "$trial/jobs/$stem" -Recurse -Filter job.json -File).FullName
}
if ($jobs.Count -ne 2) { throw 'Expected two Worked jobs' }
```

4. The normal renderer omits projected roads. Find the road FGX named by the base AST. For any missing road or neighbour JSON, use the extractor prepared in the previous step. For example, set `$mesh` to `CSC_ALL_Classical_Base_02_Road_Decals` and use the following. Substitute the corresponding Pantry geometry path for SDK neighbours.

```powershell
$mesh = 'CSC_ALL_Classical_Base_02_Road_Decals'
$extractor = Get-ChildItem "$trial/jobs/_cache/extractor" -Recurse -Filter ExtractPropFgx.exe | Select-Object -First 1
Push-Location $extractor.DirectoryName
try {
    & $extractor.FullName $extractor.DirectoryName "$mod/Geometries/$mesh.fgx" "$scene/$mesh.json"
    if ($LASTEXITCODE) { throw "Cannot extract $mesh" }
} finally { Pop-Location }
& $blender -b --factory-startup -t 3 --python-exit-code 1 --python "$scene/assemble.py" -- $scene $scene "$mod/Assets" $jobs[0] $jobs[1] "$pantry/Textures"
```

5. The assembler loads both jobs at the shared origin, saves `render-report.json`, checks each Worked road group, and runs `seven.py`. Use the correct atlas per mesh. Keep the camera, material codes, fixed seed and exposure consistent. Inspect the red channel with `ffmpeg -i scene.png -vf extractplanes=r wash.png`. Reopen the packed blend with the audit. Run the conversion above using the new scene folder and an empty output folder. A new picture needs a visual comparison instead of the original hashes.
6. Review at 456 × 332 on the same parchment as the SDK Commercial Hub illustration. Check the road silhouette, building recognition, separation from neighbours, soft dark perimeter and bright central hex. Check the DDS decodes to the same RGBA pixels as the proof. Register the texture in ModBuddy content and ImportFiles, check the Moment texture key, cook to an isolated directory and compare the packaged bytes. Review the timeline in game when available.
7. Once accepted, save the packed scene, PSD, template, recipe, used geometry JSONs, reports, render, projection and proofs in the new Quarter's Working Files folder. Reopen and reproduce from that folder before retiring trials. Keep SDK reference illustrations out of the shipped mod.
