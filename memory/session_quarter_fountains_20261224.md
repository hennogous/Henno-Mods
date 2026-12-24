# Quarter fountains, 24 December 2026

The three Classical 05 bases use one projected court on the base and one
optional fountain attachment at the original AE point. The wrapper pairs the
shared CSC_ALL_Fountain basin and the quarter emblem so both cull together. When
moving the point remember that the paving is part of the base geometry.

Henno chose one shared 256 px stone set for the mill, threaded needle,
caduceus and basin. Use CSC_ALL_Fountain with its B, N and G maps. The
old Bakers atlas swatch at (880, 864) and AO sample are no longer required.
The custom 16-sided basin has 276 export vertices and 238 triangles. Keep
WaterTemp on the Firaxis WaterMaterial_Tiling material. Preserve the stepped
foot, inward faces, lowered foundation and muted warm grey finish.
Give the sculptures a little contrast against the basin. The stone.js
generator lifts the upper-left 128 px sculpture swatches by up to 48 RGB
levels, tapering the adjustment in dark incisions. Keep the basin, normals
and gloss unchanged when adjusting that finish.

Keep the caduceus upright and centred on the plinth. The old mesh had a
21-degree backward tilt and an offset at the foot. The current shaft rings
share the vertical axis through the plinth. Preserve the AE facing.

All three court planes use CSC_ALL_Court and one matching 1024 px B and H
atlas pair. The 3 by 3 grid starts at 12, 352 and 692 px along each axis.
Use 320 px of artwork per slot. The top row holds Bakers, Apothecaries and
Tailors from left to right. Reserve the next six slots. Keep both masks
aligned. Use subtle darker stones for the trade motif and a shallow height
range of 90 to 99. The first 22 to 217 pass cut deep black seams in game.
The shared sources are under Working Files/3D Art/Props/Quarter Fountain.
Use Paving/pack.js and Paving/court.py for the atlas and UVs. Keep each
quarter's full-resolution design editable. Its packed court and sculpture
are in the quarter's Props folder.

For a game preview, compare **all** the files produced by the TileBase cook
with Platforms/Windows/BLPs. Check every relative path in the installed
modinfo Files list, including SHARED_DATA and generated DiffuseTint maps.
Installing just CSC_Tilebases.blp produced noisy rectangular courts and grey
sculptures even though the cooker and FGX checks passed. Verify the cooked
file hashes and manifest entries before starting the game.
