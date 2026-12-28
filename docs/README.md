# Civ Supply Chains player documentation

The [public site](https://hennogous.github.io/Henno-Mods/) uses Astro.
Edit Markdown in `content/` and diagrams in `site/assets/static/schematics/`.
The retired Quartz sources below are outside the Pages build.

## Local preview

Use Node 24. From this `docs/` directory, run the following commands.

```sh
npm --prefix site ci
npm run docs
```

Open [the local site](http://127.0.0.1:4381/Henno-Mods/). The preview serves
the static build. Rebuild after edits with `npm --prefix site run build`.
This also checks the generated pages, navigation, images, search index,
feed, sitemap, draft exclusions and schematic links.

## Publishing

The page list in `site/src/content.mjs` defines publication and navigation
order. Only add finished pages. The build rejects listed drafts. Keep the
diagram rule data in sync with the Markdown when changing design rules.
The three Quarter HTML files contain their own data. The six Framework
diagrams share `framework-data.js`.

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
