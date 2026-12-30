# Historic Moment ink and shadows

The seven illustrations share the cooler brown ink and local shadows approved on Splendid Bakers’ Quarter. The [DX11 playtest](../integrations/historic-moments-playtest-20261230.md) used the earlier finish. The Commercial Hub already matched the light in the centre of the Bakers’ tile closely. The change concentrates on shaded walls, eaves, contact shadows and the counter. Keep the spokes of light and the open ground clear.

## Source and input

Under `Desktop/Working Files/2D Art/Quarters`, use the current layered PSD, saved Blender pass and scripts in the following folders. Run conversions in an empty trial. Save manual painting separately before rebuilding.

- [Splendid](splendid-quarter-illustrations.md) uses `<Name>/Historic Moments/Splendid`.
- [Thriving](thriving-quarter-illustrations.md) uses `<Name>/Historic Moments/Thriving`.
- [First Service](first-service-illustration.md) uses `Historic Moments/First Service`.

The six Quarter plates use the same material tests. Keep each plate's own mesh corrections, camera projection, hatching and seed. First Service uses the same colour offsets and curves on its own material groups. Its blue channel holds camera depth. The Blender scenes, original layered templates and light masks are unchanged.

## Procedure for the next Quarter

1. Start from the appropriate updated Quarter recipe. Render lighting in red, material ID in green and height in blue. In `ink.cjs`, let `r` be the original filtered light on [0, 1], `g` the material byte and `z` the height byte. Define `smooth(t)` as `u²(3 − 2u)`, with `u` clamped to [0, 1].
2. Before final line work, for ground with `g < 39` and `r < 0.72`, add `0.265 × smooth((0.72 − r) / 0.48)` to the wash. Retain the adjustments for the Wind Mill, roofs and other materials.
3. For forms with `g ≥ 94` and `z ≥ 1.5`, use the following after those adjustments and before outlines. This affects the remaining light so the deepest ink retains detail.

```js
const shadow = smooth((0.87 - r) / 0.58);
const mid = smooth((wash - 0.13) / 0.30);
const deepen = 0.047 * mid + 0.30 * shadow;
wash = 1 - (1 - wash) * (1 - deepen);
```

4. In `pack.cjs`, change the template ink RGB offset from [4, 0, −5] to [−4, −3, −3]. Change the paper offset from [15, 5, 3] to [14, 5, 4]. Keep the separate [20, 23, 20] light multiplier, mask exponent 1, PSD layers and ragged edge. Only the finished 456 × 332 RGBA DDS ships.
5. For the `Card.png` proof use the centre of the SDK's `Historian_BGParchment.dds`. Reuse the same backing on every plate. From the trial folder, with `$dds` set to the finished filename and `$pantry` pointing to `Civ6/DLC/Shared/pantry/Textures`, run the following.

```powershell
ffmpeg -loglevel error -i "$pantry/Historian_BGParchment.dds" -vf "crop=448:332:0:180,pad=456:332:0:0,fillborders=right=8:mode=wrap" Paper.png
ffmpeg -loglevel error -i Paper.png -i $dds -filter_complex "[0:v][1:v]overlay=format=rgb,format=rgb24" Card.png
```

## Verification against the prior finish

Rebuild the previous plates from Git revision `993e069b` by taking the DDS files from that revision and applying the same proof backing. Compare at native size. Sample the centre rectangle, x = 90–365 and y = 70–261 inclusive. Weight RGB by 0.2126, 0.7152 and 0.0722. Select shadows below 100 and highlights at or above 177 **on the earlier proof**. Average the same pixel locations on the revised proof. Values are on a 0–255 scale.

| Card | Shadows, earlier → current | Highlights, earlier → current |
|---|---:|---:|
| Splendid Bakers’ | 77.7 → 70.8 | 192.5 → 192.1 |
| Splendid Tailors’ | 77.1 → 70.9 | 192.3 → 191.8 |
| Splendid Apothecaries’ | 77.7 → 70.6 | 192.7 → 192.4 |
| Thriving Bakers’ | 74.0 → 68.1 | 189.3 → 188.2 |
| Thriving Tailors’ | 74.1 → 68.1 | 189.4 → 188.3 |
| Thriving Apothecaries’ | 74.9 → 68.5 | 190.8 → 189.9 |
| First Service | 77.6 → 67.0 | 190.0 → 189.7 |

The approved Bakers’ trial and final DDS matched byte for byte. All seven saved light masks matched their earlier versions. Reprocessing the Working Files masters reproduced the PSDs, the transparent proof pixels and the shipped DDS inputs. An isolated SDK build imported all seven unchanged. These measurements use the source textures on parchment. The updated finish still needs live visual review.
