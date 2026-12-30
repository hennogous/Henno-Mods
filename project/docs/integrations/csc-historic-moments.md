# Quarter Historic Moments

The seven Moments offer each major civilization up to 17 Era Score. First Service pays 2 once across the empire. Splendid pays 2 per Quarter type and Thriving pays 3 per type. Extending both sets to all eight Quarters would offer 42 in total.

## First Service

A major civilization earns 2 Era Score for its first active CSC Service at any of Stages 2, 3 or 4 in any supported Quarter. One active source is sufficient. Building completion, spare capacity, stored art flags and a customer without an operating producer do not qualify. The story records the producer city. Changing stage, Quarter, customer, city or owner never resets a player's record.

First Service and Thriving share the synchronized snapshot and district validation described below. An initial snapshot with all three stages pays both awards (+5). The timeline lists First Service before Thriving for the same turn and era. Splendid remains independent. On older saves with no record, the first observed qualifying state counts. The script cannot recover past activations that ended before installation.

## Splendid Quarters

Each major civilization earns 2 Era Score for its first Bakers', Tailors' and Apothecaries' Quarter completed with at least +4 Production and Gold adjacency combined. The three awards are independent, for 6 points in total. A site that falls short at completion leaves the award available elsewhere.

| Quarter | Neighbouring materials in the illustration | Neighbouring customers | Production from river edges at completion |
|---|---|---|---|
| Bakers' | Two Wheat tiles | City Center and Commercial Hub | None. The Water Mill comes later. |
| Tailors' | Cotton and Silk | Theater Square and Harbor | +1 per complete pair |
| Apothecaries' | Copper and Tea | Holy Site and Campus | +1 per complete pair |

With the adjacent tiles owned and materials visible, each illustration shows a possible +2 Production and +2 Gold. Yields returned to neighbouring districts and projected building bonuses are excluded. The same illustration serves all completions of that type.

## Thriving Quarters

Each major civilization earns 3 Era Score the first time a single Quarter has an active Service at each of Stages 2, 3 and 4. Each type pays once, for 9 points across the three Quarters. Completion, material supply alone, three customers of one stage or activity spread across different cities do not qualify. There is no adjacency threshold for this award.

| Quarter | Stage 2 | Stage 3 | Stage 4 examples |
|---|---|---|---|
| Bakers' | Storekeeper | Innkeeper | Groundskeeper or Ride Technician |
| Tailors' | Dockmaster | Sacristan | Stage Manager or a Wonder performance Service |
| Apothecaries' | Incense Bearer | Surgeon | Pharmacologist |

The trigger uses a snapshot of the three positive SQL source properties for that producer city. Each city has at most one district of each Quarter type. Customers can be in other cities. Use the existing Service requirement sets for alternative and modded customers. Keep eligibility changes in SQL. The art flags and the permanent record of a Wonder Service having existed cannot establish activity.

The first synchronized refresh observing a qualifying district pays its current owner, including after a transfer or on an existing save with no award record. A subsequent loss, repair, rename or reload cannot pay that player again. If native modifiers settle after an event, the next refresh can record the award later. A Service present only between two refreshes may be missed. Do not write from local loading callbacks.

## Gameplay and display

- `Data/CSC_FirstService.sql` registers one shared Moment and notification in `CSC_Q_ALL_Definitions`. The English source is `project/localization/CSC_ALL_TEXT.md`. The single saved player property is `MOMENT_CSC_FIRST_SERVICE`.
- Each Quarter's `Data/CSC_Q_<QUARTER>.sql` defines both Moments and their notifications. The `Moments` row supplies the score and illustration. Author English text in `project/localization/CSC_<QUARTER>_TEXT.md`.
- `Lua_UI/HistoricMoments/CSC_MomentTypes.lua` lists the participating Quarters in display order. Gameplay, the notification panel and the timeline share this list.
- `CSC_SplendidQuarters.lua` listens for construction and district purchases. It uses the shared adjacency evaluator directly so the order of the adjacency publisher and construction callback cannot change the result. The district property `CSC_<QUARTER>_STARTING_ADJACENCY` records hits and misses. There is no map scan on load or retroactive award.
- `Lua_UI/ArtProperties/CSC_ArtProperties.lua` checks the same three source values it mirrors, once per Quarter in each live city refresh. It registers at 505 after Wonder placement at 504. Research completion covers Apothecaries' technology gates. Wonder completion refreshes all players. Damage and repair refresh the owner’s cities in ID order so a cross-city customer can restore a Service. Both turn checks cover delayed changes.
- `CSC_MomentAwards.lua` checks the producer tile, district and owner for both Service awards and handles the shared award. Each record, including the per-type properties `MOMENT_CSC_SPLENDID_<QUARTER>` and `MOMENT_CSC_THRIVING_<QUARTER>`, preserves the original city name, turn, game era and award. Only gameplay calls `ChangePlayerEraScore`. AI majors receive the same award. Humans also get a clickable notification independent of Service alerts.
- `NotificationPanel_CSC_Moments.lua` uses the stock panel's wildcard include. `CSC_HistoricMoments.lua` includes the Gathering Storm script and merges saved records during the local player's timeline read. It restores the context's Game binding before rendering or on error. Keep negative selection IDs local to the screen. Native Moments precede CSC cards on the same turn in the same era. CSC ties follow the shared list.
- The illustrations are loose 456 × 332 RGBA DDS files imported with shared modules. The stock screen supplies frame, caption, year and score.

This implementation needs no Community Extension. A direct score change creates no native history record. History exports, other trackers and effects triggered by a native Moment may omit it. No extra Taj Mahal point is added by CSC. A competing `ReplaceUIScript` for `HistoricMoments` can displace the timeline integration while gameplay still awards the score.

## Splendid illustration workflow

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

Encode shading, object groups and height in separate channels. Trace silhouettes, roof folds and street margins from those passes. Keep hatching and light rays outside the projected central hex and ink the main buildings more strongly. Apply the result through the supplied HistoricMomentCheatTemplate PSD art mask. Apply the [shared cooler ink and local shadows](../art/historic-moment-ink.md) while preserving the original light mask. Compare the DDS with the stock illustration on a shared parchment backing at 456 × 332. Keep the original template, Blender working file and editable illustration outside the mod.

## Editable artwork

The [illustration workflow](../art/splendid-quarter-illustrations.md) covers the editable files, exact conversion commands and a new Quarter walkthrough. The approved Stage 2 sources live under `Desktop/Working Files/2D Art/Quarters/<Name>/Historic Moments/Splendid`. The previous Bakers' version remains one level above. Reopening the scenes verified 88, 110 and 99 saved mesh placements respectively, plus road coordinates, UVs, atlas assignments and hidden guides. The saved render inputs reproduced all three layered PSDs and game textures byte for byte.

## Thriving illustration workflow

The [Thriving artwork guide](../art/thriving-quarter-illustrations.md) identifies the approved Working Files masters, the four AST inputs for each illustration, and the verification and conversion commands.

Use the active Worked layout in `CSC_Landmarks.artdef` with all three expanded buildings at their saved origin. Bakers uses Classical Base 10 with Wind Mill, Bakery and Cafe. Tailors uses Classical Base 06 with Textile Workshop, Tailor and Fashion House. Apothecaries uses Classical Base 06 with Herbalist, Apothecary and Alchemist. Select the `_2` variant of each building. Preserve the fountain and the 52 Worked decals in `CSC_ALL_Classical_Base_05_Road_Decals`.

Use the same data render and PSD conversion as Splendid. Move closer to the three buildings and omit neighbouring districts. Use scale 0.544, a 90.619 mm lens, 34.5° elevation, −8° azimuth and lens shifts of (−112.8/456, 9/456). Keep the original camera distance, lateral offset and roll. The centre projects to (232, 175). Check all six ground corners separately from the slightly offset Pantry mesh hub. Match the surrounding wash and taper the rays into the paper.

## First Service illustration

See the [First Service masters, rebuild instructions and texture measurements](../art/first-service-illustration.md). The bell and order book belong to a single shared illustration. The Blender pass stores camera depth in the blue channel where the Quarter renders use world height. Keep the two ink recipes separate.

## Verification

Run the following with Python and Lupa installed, using a Gathering Storm debug database from a CSC game. The check reads schemas and actual adjacency rules, runs SQLite changes in memory and drives the installed timeline Lua with simulated controls and events.

```powershell
python project/tools/historic_moments/check_splendid_quarters.py "<cache>/DebugGameplay.sqlite" "<game>/DLC/Expansion2/UI/Additions/HistoricMoments.lua"
python project/tools/modbuddy/civ6proj_actions.py check
```

Offline tests passed on 30 December 2026. A separate SDK build produced all 11 ArtDefs and 15 platform BLPs. The packaged scripts, SQL and DDS matched the source. See the [DX11 playtest and remaining checks](historic-moments-playtest-20261230.md) for all seven awards, save persistence, repair timing and the artwork comparison.

### First in-game pass

Start a fresh Gathering Storm game with the Community Extension disabled. Record CSC awards separately from any native Era Score changes. Keep a save before the first Service so you can also try simultaneous activation.

For the second Bakers’ site, leave room next to the Quarter for a City Center with a Granary, a Commercial Hub with a Market and an Entertainment Complex with a Zoo. Supply the Mill with improved base materials and the Café with specialty materials. Check each Service is running before reading the score.

| Action | CSC change | Running total |
|---|---:|---:|
| Complete a +3 Bakers’ Quarter and improve it to +4 later | 0 | 0 |
| Complete another Bakers’ Quarter at +4 | +2 | 2 |
| Activate the Storekeeper alone | +2 | 4 |
| Restart the Storekeeper and activate the Innkeeper | 0 | 4 |
| Keep both active and add a Groundskeeper in the same Quarter | +3 | 7 |
| Earn Splendid and Thriving for Tailors and Apothecaries | +10 | 17 |

Open each notification and check the illustration, city, turn and score. Save and reload, then check that the timeline still has seven distinct CSC cards. From the earlier save, activate all three stages together for the first time. Expect +5 with First Service before Thriving.

### Additional checks

1. With the Community Extension disabled, finish a +3 site, improve it to +4 and repair it. Expect zero score changes. Capture a completed site and check again.
2. Complete a fresh +4 site. Check a single +2 change, the correct city and turn, a visible notification icon and no forced popup. Click and inspect the card, illustration and score. Reopen the timeline from the toolbar with native entries before and after the card.
3. Save, reload, rename the city and complete a +5 site. Expect one original card and no second payment. On a fresh player check a district purchase as the first qualifying completion.
4. Complete all three types for the same player, including two in one turn. Check the three notifications select their respective cards and the combined award is +6. For Tailors and Apothecaries compare +3 beside one river edge with +3 beside two. Only the second qualifies.
5. Check an AI major independently, then check Taj Mahal, the era breakdown, the end-game viewer and compatibility with other timeline mods. Check synchronized score and local-only display on two clients before claiming multiplayer coverage.
6. With all three buildings, interrupt one stage as another starts. Split the stages between two cities and try multiple Stage 4 customers. Expect no Thriving award until one producer has all three Services at once. Check +3 without a Splendid award, repair and repeat in another city. Check the original card after a save and reload.
7. Test a customer across a city boundary, both Mill types, a Fashion House beside a newly completed performance Wonder, and an Alchemist activated by Chemistry. Check the turn and city, especially when an event and the native property refresh occur at different times. Transfer a functioning Quarter to a major without that award and check its first qualifying refresh.
8. Complete both sets and First Service. Verify seven independently selectable cards and +17. The offline fixture exercises the actual timeline Lua with simulated controls and active Service properties. It cannot verify native event timing or rendered notifications.
9. Activate only one Service on a fresh major. Check +2 and exactly one First Service notification. Stop and restart it, then use a different city and Quarter. Check no second payment. Repeat with a different stage first, including a Wonder customer. On a fresh player with three stages newly active together check +5 and both cards in order.

## Isolated build

Use the review branch at the revision under test. Run the SDK ModBuddy MSBuild target on `Civ Supply Chains/CivSupplyChains.civ6proj` with `/t:Build`. Set `Civ6_UserPath` to an empty trial user directory and set `BuildDir`, `OutputDir` and `ModInfoPath` to a separate trial package and its modinfo. Use the SDK's ModBuddy extensions, Cooker executable, game and SDK Assets roots. Check that the generated modinfo imports all seven textures and registers the shared SQL file exactly once. Compare the packaged SQL, Lua, text and DDS bytes with the checkout before retiring the build. Do not deploy to an active benchmark game.
