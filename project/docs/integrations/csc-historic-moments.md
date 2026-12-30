# Splendid Quarter Historic Moments

Each major civilization earns 2 Era Score for its first Bakers', Tailors' and Apothecaries' Quarter completed with at least +4 Production and Gold adjacency combined. The three awards are independent, for 6 points in total. A site that falls short at completion leaves the award available elsewhere.

| Quarter | Neighbouring materials in the illustration | Neighbouring customers | Production from river edges at completion |
|---|---|---|---|
| Bakers' | Two Wheat tiles | City Center and Commercial Hub | None. The Water Mill comes later. |
| Tailors' | Cotton and Silk | Theater Square and Harbor | +1 per complete pair |
| Apothecaries' | Copper and Tea | Holy Site and Campus | +1 per complete pair |

With the adjacent tiles owned and materials visible, each illustration shows a possible +2 Production and +2 Gold. Yields returned to neighbouring districts and projected building bonuses are excluded. The same illustration serves all completions of that type.

## Gameplay and display

- Each Quarter's `Data/CSC_Q_<QUARTER>.sql` defines the Moment and its notification. The `Moments` row supplies the score and illustration. Author English text in `project/localization/CSC_<QUARTER>_TEXT.md`.
- `Lua_UI/HistoricMoments/CSC_SplendidTypes.lua` lists the participating Quarters in display order. Gameplay, the notification panel and the timeline share this list.
- `CSC_SplendidQuarters.lua` listens for construction and district purchases. It uses the shared adjacency evaluator directly so the order of the adjacency publisher and construction callback cannot change the result. The district property `CSC_<QUARTER>_STARTING_ADJACENCY` records hits and misses. There is no map scan on load or retroactive award.
- The player property `MOMENT_CSC_SPLENDID_<QUARTER>` preserves the original city name, turn, game era and award. Only gameplay calls `ChangePlayerEraScore`. AI majors receive the same award. Humans also get a clickable notification independent of Service alerts.
- `NotificationPanel_CSC_Moments.lua` uses the stock panel's wildcard include. `CSC_HistoricMoments.lua` includes the Gathering Storm script and merges saved records during the local player's timeline read. It restores the context's Game binding before rendering or on error. Keep negative selection IDs local to the screen. Native Moments precede CSC cards on the same turn in the same era. CSC ties follow the shared list.
- The illustrations are loose 456 × 332 RGBA DDS files imported with shared modules. The stock screen supplies frame, caption, year and score.

This implementation needs no Community Extension. A direct score change creates no native history record. History exports, other trackers and effects triggered by a native Moment may omit it. No extra Taj Mahal point is added by CSC. A competing `ReplaceUIScript` for `HistoricMoments` can displace the timeline integration while gameplay still awards the score.

## Illustration workflow

The stock Commercial Hub illustration uses the Bank as a landmark. Give each Quarter a recognizable silhouette by including its standard Stage 2 building. The player still earns the Moment at district completion. No building or active Service is required.

In Blender, assemble the two Worked assets at their shared tile origin. Preserve the Asset Editor positions of all buildings, the well and props. Use the Wind Mill for the dry Wheat site. The same card also covers riverside completions.

| Quarter | Base AST | Standard building AST | Road meshes |
|---|---|---|---|
| Bakers' | `CSC_BAKERS_Ancient_Base_02` | `CSC_BAKERS_Wind_Mill` | 28 Ancient |
| Tailors' | `CSC_TAILORS_Classical_Base_02` | `CSC_TAILORS_Textile_Workshop` | 28 Ancient and 13 Classical |
| Apothecaries' | `CSC_APOTHECARIES_Ancient_Base_02` | `CSC_APOTHECARIES_Herbalist` | 28 Ancient |

The normal building render omits terrain decals. Load `CSC_ALL_Ancient_Base_Road_Decals` for the Ancient bases or `CSC_ALL_Classical_Base_02_Road_Decals` for Tailors. Use each mesh's saved UVs and the alpha of the atlas specified by its Worked material. The Classical set uses both `Decals_Parts_Ancient_01_B` and `Decals_Parts_Classical_01_B`. Project the decals onto the ground and hide the Pantry Hex guides from the camera.

Place the two material tiles on the flanks and the two customers behind the Quarter. Keep the foreground open so the road layout reads clearly. The neighbouring buildings use SDK models placed for the composition. Small supporting details like the boat, silk rack and mining tools were modelled for this view.

Render at 1824 × 1328. The perspective camera approximates the six visible corners of `Moment_DistrictBuilt_Commercial.dds`. At 456 × 332 the central hex spans 230 × 163 pixels, with a front width of 230 pixels and a rear width of 201. This taper comes from the camera. The district geometry keeps its original proportions.

The Blender camera uses a 36 mm horizontal sensor, 55.72 mm lens, 40.45° elevation, −4.4° azimuth from south and 0.73° camera roll. Start 2110 units from the origin along the view axis. Offset the camera 200 units along its local X axis and set lens shifts to (−70.9/456, 30/456). The origin projects to (232, 196) in the final image, measured from the top left.

Encode shading, object groups and height in separate channels. Trace silhouettes, roof folds and street margins from those passes. Keep hatching and light rays outside the projected central hex and ink the main buildings more strongly. Apply the result through the supplied HistoricMomentCheatTemplate PSD art mask. Warm both the brown ink and the illuminated parchment. Compare the DDS with the stock illustration on a shared parchment backing at 456 × 332. Keep the original template, Blender working file and editable illustration outside the mod.

## Editable artwork

The [illustration workflow](../art/splendid-quarter-illustrations.md) covers the editable files, exact conversion commands and a new Quarter walkthrough. The approved Stage 2 sources live under `Desktop/Working Files/2D Art/Quarters/<Name>/Historic Moments/Splendid`. The previous Bakers' version remains one level above. Reopening the scenes verified 88, 110 and 99 saved mesh placements respectively, plus road coordinates, UVs, atlas assignments and hidden guides. The saved render inputs reproduced all three layered PSDs and game textures byte for byte.

## Verification

Run the following with Python and Lupa installed, using a Gathering Storm debug database from a CSC game. The check reads schemas and actual adjacency rules, runs SQLite changes in memory and drives the installed timeline Lua with simulated controls and events.

```powershell
python project/tools/historic_moments/check_splendid_quarters.py "<cache>/DebugGameplay.sqlite" "<game>/DLC/Expansion2/UI/Additions/HistoricMoments.lua"
python project/tools/modbuddy/civ6proj_actions.py check
```

Offline tests passed on 30 December 2026. A separate SDK build produced all 11 ArtDefs and 15 platform BLPs. The packaged scripts, SQL and DDS matched the source. Live verification remains open.

1. With the Community Extension disabled, finish a +3 site, improve it to +4 and repair it. Expect zero score changes. Capture a completed site and check again.
2. Complete a fresh +4 site. Check a single +2 change, the correct city and turn, a visible notification icon and no forced popup. Click and inspect the card, illustration and score. Reopen the timeline from the toolbar with native entries before and after the card.
3. Save, reload, rename the city and complete a +5 site. Expect one original card and no second payment. On a fresh player check a district purchase as the first qualifying completion.
4. Complete all three types for the same player, including two in one turn. Check the three notifications select their respective cards and the combined award is +6. For Tailors and Apothecaries compare +3 beside one river edge with +3 beside two. Only the second qualifies.
5. Check an AI major independently, then check Taj Mahal, the era breakdown, the end-game viewer and compatibility with other timeline mods. Check synchronized score and local-only display on two clients before claiming multiplayer coverage.
