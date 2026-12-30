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

The Great People cards take their gameplay descriptions from the roster in [Gameplay Integrations](../design/gameplay-integrations.md) and their selection notes from [Great People](../design/great-people.md). The biographies, Pioneer ability names and artwork titles use the English Civilopedia localization. Until the Great People branch lands, the site carries a copy at `site/src/CSC_GreatPeople_TEXT.md`. Once `project/localization/CSC_GreatPeople_TEXT.md` exists it takes precedence and the copy can be removed.

The Gameplay Integrations page uses lossless WebP exports of the mod's Pantheon, Real Great People and Historic Moment textures. To refresh them, run `node export-integration-art.mjs "<pantheons>" "<great-people>" "<moments>"` in `docs/site` with FFmpeg on the path. Each argument points at the relevant checkout’s `Civ Supply Chains` folder. Use the same folder three times once all the textures are together. Check the atlas slot order against the icon SQL before exporting. Commit the WebP files in `assets/images/integrations/` so Pages can build independently of the mod worktrees.

Keep the original PNGs in each Quarter’s folder under `site/assets/images/`. The build gives each `quarter.png` its own URL and shares other icons by filename across diagrams, cards and articles. If two files with the same name differ, give the distinct artwork its own name and update its references. The build checks for conflicts. The original PNG URLs remain available for older links.
