# Civ Supply Chains design

These Markdown files are the authoritative design. Edit them first. The YAML contracts record a reviewed interpretation for the mod, localization and player site.

| To edit | Open |
| --- | --- |
| Overview | [index.md](index.md) |
| Goals and tenets | [goals.md](goals.md) |
| Framework, transactions and Stages 1–5 | [supply-chain-framework.md](supply-chain-framework.md) |
| Social Classes | [social-classes.md](social-classes.md) |
| Materials introduction and mod credits | [materials.md](materials.md) |
| Gameplay Integrations | [Pantheons](gameplay/pantheons.md) · [Boosts including Grand Eras](gameplay/boosts.md) · [Policies](gameplay/policies.md) · [Great People and their card notes](gameplay/great-people.md) · [Historic Moments](gameplay/historic-moments.md) |
| Materials, district rules, buildings and Services | [Bakers](quarters/bakers.md) · [Tailors](quarters/tailors.md) · [Apothecaries](quarters/apothecaries.md) |
| Extras | [Glossary](extras/glossary.md) · [Compatibility](extras/compatibility.md) |

Write ordinary gameplay terms such as **+1 Production**, **+0.1 Food per Citizen** and **Base Materials**. Astro supplies the icons and diagrams. Keep numeric effects and their conditions in the bullets. Give both sides of each transaction, the recipient and the city whose population matters. Keep exceptions indented below the rule they modify.

The five [gameplay designs](gameplay/) supply the Gameplay Integrations page, the Grand Eras objectives in Compatibility and the Great People cards. Keep the section headings in place. Follow the [gameplay contract workflow](../project/tools/gameplay_contracts/README.md) when changing a rule.

Each Quarter owns its materials table. Italics mark resources that require **Include animal resources**. Use a slash between mod codes for a material with several providers. The combined Materials page uses those same rows.

For an inline illustration, put the image in [images](images/) and give it a paragraph of its own just before the text that should wrap around it. Use ordinary Markdown with a relative path, such as `![Tailors’ Quarter](images/tailors-plaza.webp)` on the Overview page or `![Tailors’ Quarter](../images/tailors-plaza.webp)` in a Quarter article. The framed image fills the text column in mobile portrait view. In landscape and on desktop it occupies the right third of the column.

A Quarter's introduction goes above the table. The table, section headings and everything below it are reviewed together because a sentence can change a placement rule. Keep the four numbered stages in order. When changing a rule, ask for a contract and implementation review. Changes to ordinary introductory prose can ship independently.

The remaining five Quarter designs and the parked Extras stay unpublished. Only documents explicitly listed in [the site configuration](../docs/site/src/content.mjs) can become pages. [Build and validation instructions](../docs/README.md).

The [original schematic images](archive/) are kept for reference. The site does not publish this archive. Use the current Markdown for gameplay rules.
