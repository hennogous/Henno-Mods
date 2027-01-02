# Civ Supply Chains design

These Markdown files are the authoritative design. Edit them first. The YAML contracts record a reviewed interpretation for the mod, localization and player site.

| To edit | Open |
| --- | --- |
| Overview | [index.md](index.md) |
| Goals and tenets | [goals.md](goals.md) |
| Framework, transactions and Stages 1–5 | [supply-chain-framework.md](supply-chain-framework.md) |
| Social Classes | [social-classes.md](social-classes.md) |
| Materials introduction and mod credits | [materials.md](materials.md) |
| [Gameplay Integrations](gameplay-integrations.md) | [Pantheons](gameplay/pantheons.md) · [Boosts including Grand Eras](gameplay/boosts.md) · [Policies](gameplay/policies.md) · [Great People and their card notes](gameplay/great-people.md) · [Historic Moments](gameplay/historic-moments.md) |
| Materials, district rules, buildings and Services | [Bakers](quarters/bakers.md) · [Tailors](quarters/tailors.md) · [Apothecaries](quarters/apothecaries.md) |
| Lenses and city panels | [User Interface](user-interface.md) |
| Extras | [Glossary](extras/glossary.md) |

Write ordinary gameplay terms such as **+1 Production**, **+0.1 Food per Citizen** and **Base Materials**. Astro supplies the icons and diagrams. Keep numeric effects and their conditions in the bullets. Give both sides of each transaction, the recipient and the city whose population matters. Keep exceptions indented below the rule they modify.

## Framework schematics

To move a diagram, cut and paste its marker (for example, `<!-- schematic: framework -->`) in [supply-chain-framework.md](supply-chain-framework.md). You can move it within a chapter or to another chapter. Give it its own unindented line with a blank line on either side. Keep one marker each for `framework`, `extraction`, `intermediary`, `consumer`, `specialty` and `services`. Gallery markers with the same names control screenshots independently.

## In-game screenshots

Place `<!-- gallery: extraction -->` on a line of its own between paragraphs to show a group of images. Use the group names in [screenshots.json](images/screenshots.json). The Quarter and building groups appear automatically in the full text and on their cards.

Keep one full-size WebP per photo in `images/`. Its filename without the extension is its key. Edit the thumbnail label, alt text and expanded caption in the same JSON file. An optional `crop` gives the thumbnail’s left, top, width and height in pixels of the full image. The build makes 640 × 360 thumbnails. To reuse a photo with a different label or caption, use an object with `id`, `label` and `caption` in the group, as in `classes`.

Under `galleries`, add, remove or reorder photos in any Quarter or building group. For example, `"tailors/quarter": ["tailors-night", "tailors-day"]` shows two images in that order on the Quarter card and at the top of Full text. Three images give the first one a larger frame. Set an automatic group to `[]` or remove its entry to hide it. Groups referenced explicitly in Markdown need at least one photo.

The Mill cards use `bakers/water` and `bakers/wind` separately. Edit `bakers/mills` for their shared Full text section. Other producer buildings share one group between their card and Full text. Customer buildings show their group on the card only.

## Headings and publishing

Use `### Adjacencies` for a section on the current page and `#### Examples` for a smaller heading inside it. In the Framework, only the seven registered `##` chapter titles start pages. Stages 2–4 still appear under Quarters in the sidebar. A new heading does not create a new URL unless you also register a route in [the site configuration](../docs/site/src/content.mjs). Leave a blank line on each side of a heading and keep related bullets together.

Push edits to `main` to build and publish. [GitHub Actions](https://github.com/hennogous/civsupplychains/actions/workflows/deploy.yml) shows the results. A failed check leaves the previous site live.

You can change introductory prose, captions, tips, optional subheadings and glossary length. You can also move or replace the front-page image. Keep local links and image paths valid, and include alt text for illustrations.

The site checks policy and promotion names against the Markdown tables and checks their sizes against the gameplay contracts. You can change the emphasis and spacing in the tables. Adding a policy or promotion requires updating the gameplay contract and the mod.

The five [gameplay designs](gameplay/) supply the Gameplay Integrations page, including the Grand Eras objectives and the Great People cards. Keep the named sections, table columns, roster entries and Great Person note headings in place. You can edit the surrounding prose without updating a checksum. Follow the [gameplay contract workflow](../project/tools/gameplay_contracts/README.md) when changing a rule.

Each Quarter owns its materials table. Italics mark resources that require **Include animal resources**. Use a slash between mod codes for a material with several providers. The combined Materials page uses those same rows.

For an inline illustration, put the image in [images](images/) and give it a paragraph of its own just before the text that should wrap around it. Use ordinary Markdown with a relative path, such as `![Tailors’ Quarter](images/tailors-plaza.webp)` on the Overview page or `![Tailors’ Quarter](../images/tailors-plaza.webp)` in a Quarter article. The framed image fills the text column in mobile portrait view. In landscape and on desktop it occupies the right third of the column.

A Quarter's introduction goes above the table. Keep the four numbered sections in order and the facts through maintenance together. Use `*`, `-` or `+` consistently for a list. A blank line separates a paragraph or subheading from the surrounding rules. The materials table, rule bullets, nested exceptions and the Mills’ placement paragraph are checked against the reviewed design. Keep the wording of exchanges shared with the Civilopedia in sync. Framework exchanges can appear in any order within their stage.

The remaining five Quarter designs and the parked Extras stay unpublished. Only documents explicitly listed in [the site configuration](../docs/site/src/content.mjs) can become pages. [Build and validation instructions](../docs/README.md).

The [original schematic images](archive/) are kept for reference. The site does not publish this archive. Use the current Markdown for gameplay rules.
