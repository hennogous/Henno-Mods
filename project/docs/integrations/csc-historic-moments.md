# Splendid Bakers' Quarter

The first qualifying Bakers' Quarter earns each major civilization 2 Era Score. A city with Wheat, Sugar, a City Center and a Commercial Hub on adjacent owned tiles can reach +2 Production and +2 Gold at completion. Food or Culture returned to other districts and projected Mill bonuses don't count. An earlier low-scoring site leaves the award available elsewhere.

## Gameplay and display

- `Data/CSC_Q_BAKERS.sql` defines the Moment and its notification. The `Moments` row supplies the score and illustration. Author English text in `project/localization/CSC_BAKERS_TEXT.md`.
- `Lua_UI/HistoricMoments/CSC_SplendidBakers.lua` listens for construction and district purchase. It uses the shared adjacency evaluator directly to avoid depending on the order in which the adjacency publisher and construction callback run. The district property `CSC_BAKERS_STARTING_ADJACENCY` records hits and misses. There is no map scan on load or retroactive award.
- The player property `MOMENT_CSC_SPLENDID_BAKERS` preserves the original city name, turn, game era and award. Only gameplay calls `ChangePlayerEraScore`. AI majors receive the same award. Humans also get a clickable notification independent of Service alerts.
- `NotificationPanel_CSC_Moments.lua` uses the stock panel's wildcard include. `CSC_HistoricMoments.lua` includes the Gathering Storm script and merges the saved record during the local player's timeline read. It restores the context's Game binding before rendering or on error. Keep -2 local to card selection. Only native notifications can supply GameCore Moment IDs.
- The image is a loose 456 × 332 RGBA DDS imported with shared modules. The stock screen supplies frame, caption, year and score.

This implementation needs no Community Extension. A direct score change creates no native history record. History exports, other trackers and effects triggered by a native Moment may omit it. No extra Taj Mahal point is added by CSC. A competing `ReplaceUIScript` for `HistoricMoments` can displace the timeline integration while gameplay still awards the score.

## Illustration workflow

Start Splendid illustrations in Blender with the saved Worked Quarter at completion. Preserve the Asset Editor placement of the well, buildings and props. The normal building render omits terrain decals. Load the base's separate road meshes and UVs with their atlas as well. Project the decals onto the ground and hide the Pantry Hex guides from the camera.

The Bakers' illustration uses `CSC_BAKERS_Ancient_Base_01.ast` with `CSC_ALL_Ancient_Base_Road_Decals` and the alpha of `Decals_Parts_Ancient_01_B`. Two Wheat tiles frame the sides. The City Center and Commercial Hub sit behind the Quarter. These four neighbours illustrate a possible +4. Keep the foreground open so the road layout reads clearly. The neighbouring buildings use SDK models placed for the composition. The image is shared across completions.

Render at 1824 × 1328. The perspective camera approximates the six visible corners of `Moment_DistrictBuilt_Commercial.dds`. At 456 × 332 the Bakers' hex spans 230 × 163 pixels, with a front width of 230 pixels and a rear width of 201. This taper comes from the camera. The district geometry keeps its original proportions.

The Blender camera uses a 36 mm horizontal sensor, 55.72 mm lens, 40.45° elevation, −4.4° azimuth from south and 0.73° camera roll. Start 2110 units from the origin along the view axis. Offset the camera 200 units along its local X axis and set lens shifts to (−70.9/456, 30/456). The origin projects to (232, 196) in the final image, measured from the top left.

Encode shading, object groups and height in separate channels. Trace silhouettes, roof folds and street margins from those passes. Keep hatching and light rays outside the projected central hex and ink the main buildings more strongly. Apply the result through the supplied HistoricMomentCheatTemplate PSD art mask. Warm both the brown ink and the illuminated parchment. Compare the DDS with the stock illustration on a shared parchment backing at 456 × 332. Keep the original template, Blender working file and editable illustration outside the mod.

## Verification

Run the following with Python and Lupa installed, using a Gathering Storm debug database from a CSC game. The check reads schemas and actual adjacency rules, runs SQLite changes in memory and drives the installed timeline Lua with simulated controls and events.

```powershell
python project/tools/historic_moments/check_splendid_bakers.py "<cache>/DebugGameplay.sqlite" "<game>/DLC/Expansion2/UI/Additions/HistoricMoments.lua"
python project/tools/modbuddy/civ6proj_actions.py check
```

Offline tests passed on 30 December 2026. A separate SDK build produced all 11 ArtDefs and 15 platform BLPs. The packaged scripts, SQL and DDS matched the source. Live verification remains open.

1. With the Community Extension disabled, finish a +3 site, improve it to +4 and repair it. Expect zero score changes. Capture a completed site and check again.
2. Complete a fresh +4 site. Check a single +2 change, the correct city and turn, a visible notification icon and no forced popup. Click and inspect the card, illustration and score. Reopen the timeline from the toolbar with native entries before and after the card.
3. Save, reload, rename the city and complete a +5 site. Expect one original card and no second payment. On a fresh player check a district purchase as the first qualifying completion.
4. Check an AI major independently, then check Taj Mahal, the era breakdown, the end-game viewer and compatibility with other timeline mods. Check synchronized score and local-only display on two clients before claiming multiplayer coverage.
