# Thriving Quarter artwork

Open `Desktop/Working Files/2D Art/Quarters/<Name>/Historic Moments/Thriving/`. The composition comes from `dd93a095`. The current master uses the [cooler ink and deeper shadows](historic-moment-ink.md) approved for Splendid Bakers’. Each folder contains 18 files, including the editable `<Name>-Thriving.blend`, layered `Thriving <Name>.psd`, template, proofs and inputs. Keep the approved originals intact. Work from a copy in a fresh trial directory.

## How this view differs from Splendid

Show the three expanded buildings around the fountain. The occupied streets and active workshops tell the story. Omit adjacent tiles and the wider site's junction lines. Keep the seven Pantry guides hidden. The closer view uses the same parchment, ink treatment and exposure as [Splendid](splendid-quarter-illustrations.md). See the [camera settings](../integrations/csc-historic-moments.md#thriving-illustration-workflow).

The base and all three building ASTs use the Worked state and the same tile origin. Prefix the following stems with `CSC_<QUARTER>_`. Supply them in the order shown.

| Quarter | Active base | Stage 2 | Stage 3 | Stage 4 | Mesh placements |
|---|---|---|---|---|---:|
| Bakers | Classical_Base_10 | Wind_Mill_2 | Bakery_2 | Cafe_2 | 164 |
| Tailors | Classical_Base_06 | Textile_Workshop_2 | Tailor_2 | Fashion_House_2 | 156 |
| Apothecaries | Classical_Base_06 | Herbalist_2 | Apothecary_2 | Alchemist_2 | 118 |

## Verify or reprocess an existing master

Run this from the review checkout in PowerShell with Blender 5.1, Node and FFmpeg. Each approved scene uses the same 52 road and dirt decals. The audit checks the placement report, all three building stages, packed images, road coordinates and UVs, per-mesh atlas selection, camera and hidden guides. The hash checks test the saved data render, template and conversion scripts independently of Blender sampling.

```powershell
$ErrorActionPreference = 'Stop'
$name = 'Tailors'
$source = "$HOME/Desktop/Working Files/2D Art/Quarters/$name/Historic Moments/Thriving"
$blender = 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe'
$trial = "$HOME/Desktop/Codex/Thriving-$name-$(Get-Date -Format yyyyMMdd-HHmmss)"
New-Item -ItemType Directory -Path $trial | Out-Null
$dds = "Moment_CSC_Thriving$name.dds"
$texture = (Resolve-Path "Civ Supply Chains/Textures/$dds").Path
& $blender -b "$source/$name-Thriving.blend" --factory-startup -t 2 --python-exit-code 1 --python "$source/audit.py" -- "$source/render-report.json"
if ($LASTEXITCODE) { throw 'Scene audit failed' }
Push-Location $trial
try {
    Copy-Item "$source/scene.layout" .
    ffmpeg -loglevel error -i "$source/scene.png" -f rawvideo -pix_fmt rgb24 scene.rgb
    node "$source/ink.cjs"
    node "$source/pack.cjs" "$source/HistoricMomentCheatTemplate.psd" 1
    ffmpeg -loglevel error -i $dds "$name.png"
    foreach ($original in $texture, "$source/Thriving $name.psd") {
        if ((Get-FileHash $original).Hash -ne (Get-FileHash (Split-Path $original -Leaf)).Hash) { throw "Mismatch in $original" }
    }
} finally { Pop-Location }
```

The three promoted folders passed this audit and reproduced the PSD and DDS files byte for byte on 30 December 2026. A painted revision can be made on the PSD's `--ART--` mask. Preserve that file separately because the procedural conversion always starts from the original template.

## Build the next Quarter

1. Inspect `CSC_Landmarks.artdef` for the fully active base and all three expanded alternatives. Check the stage assignments against the Quarter SQL. Keep the AE attachments, origins and rotations. Never export the illustration back into the game as a 3D assembly.
2. Copy the nearest complete Thriving folder to a trial. In the copy, update names and file stems in `seven.py`, `audit.py` and `pack.cjs`. Check the base AST's road geometry. If it differs, extract the corresponding FGX using the [Splendid extractor procedure](splendid-quarter-illustrations.md#adapt-a-scene-for-another-quarter). Update the road name in the recipe and audit. Preserve each Worked mesh's material assignment.
3. Use a fresh job cache and the four correct stems. This example continues the Tailors verification above.

```powershell
$scene = "$trial/scene"
Copy-Item -LiteralPath $source -Destination $scene -Recurse
$mod = (Resolve-Path 'Civ Supply Chains').Path
$pantry = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization VI SDK Assets/Civ6/pantry"
$stems = 'CSC_TAILORS_Classical_Base_06','CSC_TAILORS_Textile_Workshop_2','CSC_TAILORS_Tailor_2','CSC_TAILORS_Fashion_House_2'
$jobs = foreach ($stem in $stems) {
    python project/tools/blender/render_ae_asset.py "$mod/Assets/$stem.ast" --mod-root $mod --output "$trial/jobs" --image-output-dir $scene --auto-frame --mode sv --resolution 640 --samples 2 --building-texture runtime --blender $blender --prepare-only | Out-Host
    if ($LASTEXITCODE) { throw "Cannot prepare $stem" }
    (Get-ChildItem "$trial/jobs/$stem" -Recurse -Filter job.json -File).FullName
}
if ($jobs.Count -ne 4) { throw 'Expected four Worked jobs' }
& $blender -b --factory-startup -t 3 --python-exit-code 1 --python "$scene/assemble.py" -- $scene $scene "$mod/Assets" $jobs[0] $jobs[1] $jobs[2] $jobs[3] "$pantry/Textures"
if ($LASTEXITCODE) { throw 'Assembly failed' }
```

4. The assembler loads the four jobs, writes `roads.json` and `render-report.json`, then calls `seven.py`. Inspect the red channel with `ffmpeg -i scene.png -vf extractplanes=r wash.png`. Green identifies material groups and blue carries height. Regenerate `scene.layout` whenever the camera moves.
5. Reopen the new scene and run its audit. Convert the new render in an empty directory and compare the 456 × 332 result with the approved series. For new art, check the scene visually and compare the decoded DDS with its own proof. Check the timeline texture registration and isolated build. Ship only the DDS. Promote the editable sources after approval and repeat the verification from Working Files.
