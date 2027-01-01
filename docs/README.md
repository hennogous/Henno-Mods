# Player site

Edit the [root design folder](../design/README.md) for player-facing content. The Astro project lives in [site](site/). Its Markdown allowlist also preserves existing URLs independently of source paths. The archive is historical.

## Preview

Use Node 24. From this folder, run the following commands.

```sh
cd site
npm ci
npm run build
npm run preview
```

The build reads the repository directly. It renders static HTML, generates shared lossless WebP icons, writes redirects, search and feeds, then verifies the output. GitHub Pages serves only the generated site directory. It needs no database at runtime.

## Reviewing design changes

1. Edit the design Markdown. Use [Tailors](../design/quarters/tailors.md) as the example. Astro decorates text nodes and derives the combined materials catalogue from Quarter tables.
2. Compare the changes with [the contracts](../project/specs). Tailors and Apothecaries have full design contracts. Bakers has a materials contract and a scoped presentation transcription for its district, Mill alternatives and building facts. This does not confer phase approval.
3. Reconcile the corresponding gameplay, localization and UI as appropriate. The existing [localization workflow](../project/docs/workflows/localization-markdown-workflow.md) still produces the game's text SQL. The site uses this SQL for Civilopedia entries. Public articles use plain words and keep their own prose.
4. Review the mechanical source fingerprint using the function in [source.py](../project/tools/quarter_contracts/quarter_checks/source.py). Update the canonical source digest and its matching control entry only after reconciling changes. Phase approvals hash individual design subtrees separately. Never advance them to clear a failing check.
5. Run the checks in [the deployment workflow](../.github/workflows/deploy.yml), then rebuild. A mismatch prevents publication. For the complete regression suite use Python 3.12 with PyYAML, jsonschema and Lupa and run the following from the repository root.

```sh
python -m unittest discover -s project/tools/quarter_contracts/tests
```

Shared rendering lives in [site/src/quarters](site/src/quarters/). The Markdown supplies the exact wording. The YAML transcriptions provide structured fields such as costs, specialist yields, Service bonuses and population intervals. Drawing coordinates and the artwork chosen for each district are presentation decisions. New gameplay shapes need a layout review. Retired interactive tools are kept in source.

## Icon artwork

The Quarter settings read the Grand Eras unlock table in [Gameplay Integrations](../design/gameplay-integrations.md#grand-eras). Each subject uses its own row or shares one with other subjects separated by commas and “and”. Only the Alchemist changes research type, from a Civic to a Technology.

The [Grand Eras icons](site/assets/images/grand-eras/) follow JNR’s `Project6T/Eras/Icons/6T_Icons.sql`. Export the 160 px slots as lossless WebP, with spaces in the research name replaced by hyphens. Each atlas has eight columns and uses zero-based indices.

| Atlas | Slots |
|---|---|
| JNR `6T_Tech_Civics160` | 1 Calendar, 7 Alchemy, 20 Consecration |
| Civ VI `Civics160` | 13 Monasticism, 34 Conservation |
| Civ VI `Tech160` | 33 Metal Casting |
| Gathering Storm `XP2_Civics160` | 1 Merchant Leagues, 4 Estates, 10 Patronage |
| Gathering Storm `XP2_Tech160` | 1 Medicine |

The [five gameplay designs](../design/gameplay/) supply Gameplay Integrations. Edit setup, game modes and mod support in gameplay-integrations.md and UI mod support in user-interface.md. Astro inserts the standard rules and Grand Eras objectives at the two Markdown comment markers in gameplay-integrations.md and the Supply Chains notes from great-people.md in the cards. The cards use the mod’s [English Civilopedia localization](../project/localization/CSC_GreatPeople_TEXT.md) for biographies, Pioneer ability names and artwork titles. See [gameplay validation](../project/tools/gameplay_contracts/README.md).

The Gameplay Integrations page uses lossless WebP exports of the mod's Pantheon, Real Great People and Historic Moment textures. To refresh them, run `node export-integration-art.mjs "<pantheons>" "<great-people>" "<moments>"` in `docs/site` with FFmpeg on the path. Each argument points at the relevant checkout’s `Civ Supply Chains` folder. Use the same folder three times once all the textures are together. Check the atlas slot order against the icon SQL before exporting. Commit the WebP files in `assets/images/integrations/` so Pages can build independently of the mod worktrees.

Keep the original PNGs in each Quarter’s folder under `site/assets/images/`. The build gives each `quarter.png` its own URL and shares other icons by filename across diagrams, cards and articles. If two files with the same name differ, give the distinct artwork its own name and update its references. The build checks for conflicts. The original PNG URLs remain available for older links.
