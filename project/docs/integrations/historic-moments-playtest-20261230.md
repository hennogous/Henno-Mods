# Historic Moments playtest, 30 December 2026

**Seven awards, +17 Era Score, all seven notifications opened the intended card.** Two customer repairs paid late. Loading a second game in the same process exposed a separate AI Lite startup error.

## Session

Tested game inputs at `14831b7a` on `codex/splendid-bakers-moment` using DX11, Gathering Storm, Online speed and Trajan. Only CSC was enabled among unofficial mods. The loaded core was Firaxis's `DLC/Expansion2/Binaries/Win64/GameCore_XP2_FinalRelease.dll`. The Community Extension was absent.

The map was Continents (small map size), with game seed 2874001 and map seed 2874002. FireTuner created four cities, changed terrain and improvements, granted research and used native build queues on turn 1. This exercised real district construction events and SQL Service properties. The test did not set award properties or grant Era Score directly. All four cities had 13 population.

| Card | Producer | Trigger observed | Score |
|---|---|---|---:|
| Splendid Bakers’ | Ostia | +5 at completion | +2 |
| Splendid Tailors’ | Rome | +5 at completion | +2 |
| Splendid Apothecaries’ | Aquileia | +5 at completion | +2 |
| First Service | Ostia | Wind Mill supplying the Granary, only Stage 2 active | +2 |
| Thriving Bakers’ | Ostia | Granary restored while the Market and Zoo were served, paid at the following refresh | +3 |
| Thriving Tailors’ | Rome | Textile Workshop, Tailor and Fashion House serving Lighthouse, Temple and Amphitheater | +3 |
| Thriving Apothecaries’ | Aquileia | Chemistry brought Stage 4 online with Stages 2 and 3 already active | +3 |

The UI reported 29 Era Score. Six native history records accounted for 12. The seven CSC records accounted for the other 17. Check the current score separately from native history because CSC merges its cards in the timeline UI.

## Controls and reloads

- Arretium completed at +3. Three later Wheat deposits left the initial value at 3 and the award open for Ostia. An AI major independently earned +2 at exactly +4 in Aduatuca.
- All seven city names, turns, scores and original adjacency values persisted after loading the completed save. Repeated interruption and repair gave no duplicate. The toolbar showed all seven cards in order after the six native cards.
- The panel's native activation path opened the correct city and selected card for all seven across the two reloads. First Service was present immediately after activation but marked dismissed later in the first run. Its dismissal was not traced to a specific cause. On the second replay it remained selectable alongside Thriving. Both opened independently.
- From the pre-Service checkpoint, remove the Wheat farm at plot 534. Complete all three Bakers’ buildings at 533. The three source values stayed at zero and the CSC subtotal stayed at 6. Restore the farm and all three went to one. The subtotal jumped to 11, with First Service before Thriving Bakers’.
- No Historic Moments Lua or gameplay database error was observed. Normal-paced production, district purchases, multiplayer, end-game display, other timeline mods and manual visual inspection of final screen pixels remain outside this run.

## Follow-up

1. **Repair timing.** Damage a Granary or Lighthouse, start the other two Services, then repair it with `SetPillaged(index, false)`. The repair event fired. Afterward the three source properties were positive, but the award was still absent. Another building completion triggered the payment. In Rome, completing Walls raised the CSC subtotal from 11 to 14. Check source values inside the damage callback and at the next synchronized event before changing refresh order. An activation that ends before the next refresh could be missed.
2. **AI Lite startup on same-process reload.** On each return through the main menu and load, `CSC_AI_Lite.lua:5004` called `CSC_AdjacencyUI.lua:11` via `IsSinglePlayer` and hit a nil value accessing the UI configuration. The log reported an error loading AI Lite. The original new game had no such error. These two files are unchanged between the review build and main. Reproduce independently before attributing the cause. The awards and timeline continued to work.

## Restoration

The session exited normally. All 144 installed mod entries and the original auto-start value matched the pre-test snapshot. The restored package matched its original 907 files and all 22 pre-test autosave files matched their recorded hashes. The two test saves were moved out of the game directory.

## Artwork in the live timeline

The screen requested all 13 textures. FireTuner reported the same `Historian_NodeLarge` frame and full opacity for both groups. The UI XML uses a 456 × 332 illustration over `Historian_BGParchment`. No screenshot was captured. The following comparison estimates appearance from the exact CSC DDS files and matching SDK source textures.

Use a 456 × 332 RGBA decode. Composite against the mean RGB of parchment rows 180–511 (217.17, 201.52, 111.21). Weight display RGB by 0.2126, 0.7152 and 0.0722. Average each card equally. The centre excludes 90 pixels at left and right and 70 pixels at top and bottom. Dark pixels have a weighted value below 100.

| Group | Whole image | Centre | Dark centre pixels | Centre opacity |
|---|---:|---:|---:|---:|
| Seven CSC illustrations | 157.4 | 152.8 | 13.6% | 98.5% |
| Six Firaxis illustrations in this save | 152.8 | 133.0 | 24.5% | 90.9% |

The stock set covers population 10, settling another continent, Medieval and Industrial civics, and Renaissance and Modern technologies. CSC centres lean slightly more amber. The larger difference is the smaller share of deep shadows. The matched Commercial Hub district reference, outside this save, measures 157.1 in the centre against 157.5 for Splendid Bakers’. Preserve the district glow. Compare selective deeper shadows on roofs, under eaves and beneath props before applying any global tint. No artwork was changed.
