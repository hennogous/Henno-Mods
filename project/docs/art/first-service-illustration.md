# First Service artwork

The approved master lives in `Desktop/Working Files/2D Art/Quarters/Historic Moments/First Service`. This single illustration covers every Quarter. The service bell and open order book mark the first customer. Bread, cloth and herbs connect the scene to the three original industries.

## Edit the master

| File | Use |
|---|---|
| `First Service.blend` | Self-contained Blender 5.1 scene. Edit a copy for changes to the composition. |
| `First Service.psd` | Layered artwork. Paint on the `--ART--` mask for manual ink corrections. Save those separately before converting again. |
| `HistoricMomentCheatTemplate.psd` | Original layered template, including the paper and edge mask. |
| `scene.png` | Full-resolution data pass for exact processing without Blender. View the red channel to inspect shading. |
| `counter.py` and `audit.py` | Original scene construction and saved-scene checks. The constructor writes a new scene beside itself. Run it only in a fresh trial. |
| `ink.cjs` and `pack.cjs` | Generate the ink and light masks, then write the layered PSD, raw RGBA buffer and game DDS. |
| `Before.png`, `Card.png`, `Firaxis.png` | Original, current and local trading-post reference proofs. For exact comparisons use the same backing on all three transparent sources. Inspect at 456 × 332. |
| `FirstService.png` and `FirstService.rgba` | Transparent proof and approved pixels. The two raw references under `Grain` support `measure.cjs`. |

Only `Civ Supply Chains/Textures/Moment_CSC_FirstService.dds` ships. Git preserves the original at `a4b864ba` and the grain-only finish at `14831b7a`. The current master adds cooler browns and deeper shadows.

## Rebuild all three finishes

Use PowerShell with Node and FFmpeg on the path. Run the following in the master folder. The first command uses the saved pass. The second audits and re-renders the Blender file with Blender 5.1. Each creates a new trial under `Desktop/Codex`. The output contains separate `Original`, `Grit` and `Approved` folders.

```powershell
./rebuild_first_service.ps1
./rebuild_first_service.ps1 -Render
```

The same script is versioned at `project/tools/historic_moments/rebuild_first_service.ps1`. Use `-Source` to select a copy of the masters, `-Output` to name a new trial folder and `-Blender` to override the executable. It checks all three DDS hashes, the original and current RGBA buffers against the saved artwork and the approved layered PSD against the master. A deliberate edit should change the hashes. Review it visually before updating the references.

The orthographic camera spans 456 scene units. Render 1824 × 1328 using Cycles CPU, six samples, Raw colour and no denoising. Red holds illumination, green identifies materials and blue records camera depth. The ink pass traces edges from depth and material changes, then samples each 4 × 4 block to produce one final pixel. The bell reflection and ringing arcs use image coordinates. Realign them if the bell moves.

## Cooler browns and deeper shadows

The approved render retains the earlier grain settings. Apply the shadow adjustment after the brass reflection and before the outlines and dry-brush strokes. The red channel gives light intensity. Green values 14–34 identify the counter and 35 or higher identify objects. Leave the sky alone. Keep the depth channel for edge detection.

Use the same shadow curves as Splendid Bakers’. In `ink.cjs`, add up to 0.265 ink to dark counter areas, clamped to 1. On objects deepen the wash by a fraction of the remaining light using the 0.047 midtone and 0.30 shadow weights. In `pack.cjs` use RGB offsets [−4, −3, −3] for the ink and [14, 5, 4] for the parchment. Preserve the light mask and [20, 23, 20] glow multiplier.

For a historical rebuild pass `--legacy` to **both** scripts. Use `node ink.cjs 0 --legacy` for Original or `node ink.cjs 0.906 --legacy` for Grit, followed by `node pack.cjs "./HistoricMomentCheatTemplate.psd" 1 --legacy` when the template is in the trial folder. Without the flag both scripts use the current finish.

## How the extra grit works

The Firaxis trading-post illustration suggested broken pen strokes and uneven ink coverage. Keep the original framing, lighting, parchment and brown ink. Make the change in `ink.cjs` before applying the template.

1. Keep the seed at `30562` so every pass uses the same grain and ray positions. Use `0` to disable grain and the default `0.906` to enable it. This is a blend strength. The perceived change depends on the drawing.
2. Vary where the ink pass samples each block. The offset multiplier is `1 + 0.2 × strength`. This gives the line a slightly irregular edge.
3. Combine fine speckles, paper fibres and broader uneven patches. Vary the coverage with tone, giving the midtones more texture and allowing small breaks in dark lines. Preserve the bright reflection on the dome.
4. Break up the hatching by material. Curve the strokes around the bell, use shorter marks on cloth and pottery, and follow the plank grain in the shadows under the book and rolls. The light mask stays the same.
5. Apply the result through the original PSD mask with the packer's exponent set to `1`. Keep the alpha edge and compare the decoded DDS with the proof.

To tune another pass, work inside a fresh copy of the trial's `Approved` folder. This contains the RGB pass and the two measurement references. The commands below reproduce the approved setting.

```powershell
$source = "$HOME/Desktop/Working Files/2D Art/Quarters/Historic Moments/First Service"
node "$source/ink.cjs" 0.906
node "$source/pack.cjs" "$source/HistoricMomentCheatTemplate.psd" 1
node "$source/measure.cjs"
ffmpeg -loglevel error -i Moment_CSC_FirstService.dds Trial.png
```

## What 20% means here

Use the mean absolute difference between each pixel's luminance and a 3 × 3 binomial blur as a repeatable measure of fine detail. `measure.cjs` reads uncompressed RGBA, weights RGB by 0.2126, 0.7152 and 0.0722 and composites alpha over grey level 181. It excludes 24 pixels on each side so the distressed border carries less weight. The blur kernel is the outer product of [1, 2, 1] with itself divided by 16.

| Finish | Mean fine-detail contrast | Mean luminance |
|---|---:|---:|
| Original | 4.47493 | 136.30 |
| Grit only | 5.36896 | 136.65 |
| Current, with deeper shadows | 5.47642 | 131.21 |

The grain-only increase was **19.98%** using `100 × (grit / original − 1)`. With the new ink and shadows the combined difference is **22.38%**. The grain strength stays at 0.906. The comparison is meaningful between two finishes of this same composition. Use the Firaxis image as a visual reference. Different silhouettes, props and amounts of blank paper affect the measurement. Check the lettering strokes, bell highlight and cloth folds at native size before accepting a new setting.
