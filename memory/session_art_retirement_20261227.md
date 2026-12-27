# CSC art retirement, 27 December 2026

The XLPs now contain 185 reachable ASTs. Eight additional ASTs stay in the local pantry for the Modern Wind and Water Mills and their props. The four Modern mill rows in Landmarks use the corresponding standard and Service assets until the Modern kit returns. Retain the six combined Modern road receivers and their Industrial and Modern materials. Bakers' Classical Base 09 uses CSC_ALL_is_Well at its original transform.

The shared decal atlas and Alchemist tools read original paving inputs from Desktop/Working Files/3D Art/Decals/CSC_ALL_Decals/Sources. The window calibration and sail stack authoring inputs live in project/tools/art/inputs. The two Tailors base colour sheets ending in _old still have live consumers.

Tailor, Textile Workshop and Alchemist export scaffolding through market_scaffold.py from the Firaxis Pantry DIS_COM_Market_CON.fgx mesh Object19929. The retired CSC_Level_2_CON+PIL export was an intermediate copy. Keep the existing fitted placements. The 272 triangles match and the largest coordinate change was under 0.000024 model units.

Desktop/Codex/CSC-art-retire-20261227 contains the backups, removed.csv, post inventory, isolated cooks and checks. The Windows and MacOS Quarter checks, six native hero audits and 72 tests passed. No deployment or game inspection. Check the Modern mill variants and Base 09 in the next playtest.

## Quarter texture names

Henno chose `CSC_<QUARTER>_<map>` and `CSC_ALL_<map>` for new runtime sheets. See [texture naming](../project/docs/art/textures-and-uvs.md). Migrated the Bakers' AO and N and the shared building E. Keep absolute Working Files paint paths. The original 256² prop E still lights the Bakery oven. The 512² shared building light has a different layout. Both Tailors storage sheets still supply visible meshes.

Desktop/Codex/CSC-textures-20261227 contains bindings.csv, prop-ao.csv, backups and verification. The three DDS files and both platforms' four cooked texture payloads are byte-identical across the rename. Updated the seven affected hero watch lists for the same DDS and strictly name-only material changes. No change to review states or holds. Both platform audits, six native hero checks, the texture audit and 73 tests passed. No deployment.

## Final Quarter migration and lens cleanup

This supersedes the earlier compatibility notes. Migrated the other 27 Quarter sheets, using Alt for the second palette and Modern before the palette. The Tailors' storage and crane meshes matched on all six replacement maps, including two texels of padding. Removed both old Tailors sheets. Moved the historical Bakery oven UV3 to CSC_ALL_E in the FGX, CN6 and revision 17 Blender master. Removed the old E and disabled unintended light on other shared props, including the pillaged well. Retain the parked Modern maps. Keep the seven CSC_Props_Shared_01 maps. See the [space estimate](../project/docs/art/textures-and-uvs.md) and Desktop/Codex/CSC-quarter-maps-20261227/prop-usage.csv.

The lenses use native tint, three outlines and one conveyor wave. Removed the fallback textures, layers and trial UI. Tests passed with and without More Lenses. Both isolated platform builds, six native hero audits, dependency and ModBuddy action checks and 75 art tests passed. Each platform's 27 cooked payloads from the active renames matched the previous build. The whole-sheet normal filter flagged Tailors, Apothecaries and shared Modern. All three DDS files match the originals and the individual hero checks passed. No live deployment. Check oven coals, the damaged well and lens readability in the next playtest. Backups and logs are under Desktop/Codex/CSC-quarter-maps-20261227.

## Registration opportunities

Read-only review of the 185 active assets in Desktop/Codex/CSC-combine-20261227/review.md. Candidates for five fewer registrations include the Textile Workshop cart canvas, two Bakers large-storage variants that differ only by ground wear, and the Modern Bakery sign and window box. Preserve the nine stopped district variants and the Gallery 31 separation of flax and loom. The report includes a source transform dry run. No merges or live slope checks.

## Five consolidations and Modern parking

Implemented the three fixed props and two storage merges. See the Textile Workshop README, modern-bakery-first-version.md and expanded-building-art.md. The previous registration review is historical. Keep 15 Modern ASTs in the source pantry and out of packages. Preserve the road decal. All six Modern-era Bakery and mill selections use historical models with the same Service conditions. Do not remove the nine stopped district variants.

Desktop/Codex/CSC-consolidate-20261227 contains the source and AssetCloud backups, bind transforms, isolated release and separate Modern test cooks, renders and savings.json. Both platforms and six native hero audits passed, along with 77 tests. The cart and Modern Bakery Service renders retain identical silhouettes. Live slope and damage testing is pending. Active AST count 173. Removing Service hero art would save 10 assemblies and 11 exclusive attachments. The additional four district variants and three stores are separate. No Service art retired.

## Shared Apothecary bench

Both Apothecary appearances now use the standard bench. Retired the alternate bench AST and its registration. Preserve each saved terrain pivot, the cart and alternate hall paint. The other ten Service-only props remain. Current count 172. Both isolated platform builds, Quarter and native Apothecary checks, 77 art tests and post-change dependency checks passed. Native scene counts unchanged. No deployment. Evidence and backups in Desktop/Codex/CSC-bench-20261227.
