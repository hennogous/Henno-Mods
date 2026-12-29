# Civ Supply Chains player documentation

The [public site](https://hennogous.github.io/civsupplychains/) uses Astro.
Edit Markdown in `content/`. The shared Civilopedia layout lives in `site/src/`.
The retired Quartz sources below are outside the Pages build.

## Local preview

Use Node 24. From this `docs/` directory, run the following commands.

```sh
npm --prefix site ci
npm run docs
```

Open [the local site](http://127.0.0.1:4381/civsupplychains/). The preview serves
the static build. Rebuild after edits with `npm --prefix site run build`.
This also checks the generated pages, navigation, images, search index,
feed, sitemap, draft exclusions and schematic links.

## Publishing

The page list in `site/src/content.mjs` defines publication and navigation
order. Only add finished pages. The build rejects listed drafts. Keep the
diagram rule data in sync with the Markdown when changing design rules.
The three original Quarter files in `site/assets/static/schematics/` supply
art and structured rules. The build compares those rules against the published
Markdown. `site/src/tailors/quarters.mjs` maps each Quarter’s producers,
customers and unlocks to the shared schematic, hover paths and cards.
`pedia.mjs` reads the English chapters from the mod’s localization SQL at
build time. The six Framework diagrams share `framework-data.js` and support hover and keyboard highlighting.

The Framework chapter pages come from the level 2 and 3 headings in
`content/design/supply-chain-framework.md`. Keep that source together for
the gameplay tests. Level 3 pages appear under the preceding level 2 page
in the sidebar. Chapter routes and abbreviated sidebar labels live in
`site/src/content.mjs`. Update the route key when renaming a heading.
Social Classes has its own Markdown source and
appears last in the group. The landing page forwards old chapter bookmarks.

`content/design/materials.md` supplies the illustrated lists on Materials and
all three Quarter pages. Keep the equivalent Markdown rows in each Quarter
in sync for search and plain-text readers. Use `site/assets/images/materials/`
for the scalable text icons. The eight-Quarter backups in `archive/` are
outside the site build.

The [Pages workflow](../.github/workflows/deploy.yml) builds `site/` on
changes under `docs/` on main and publishes only `site/dist/`. The URL
prefix lives in `site/settings.mjs`. Preserve old heading IDs and the
case of `Extras` when changing routes.

## Legacy Quartz v4

> “[One] who works with the door open gets all kinds of interruptions, but [they] also occasionally gets clues as to what the world is and what might be important.” — Richard Hamming

Quartz is a set of tools that helps you publish your [digital garden](https://jzhao.xyz/posts/networked-thought) and notes as a website for free.

🔗 Read the documentation and get started: https://quartz.jzhao.xyz/

[Join the Discord Community](https://discord.gg/cRFFHYye7t)

## Sponsors

<p align="center">
  <a href="https://github.com/sponsors/jackyzha0">
    <img src="https://cdn.jsdelivr.net/gh/jackyzha0/jackyzha0/sponsorkit/sponsors.svg" />
  </a>
</p>
