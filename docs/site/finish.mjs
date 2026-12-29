import fs from "node:fs"
import path from "node:path"
import { pages, images, framework } from "./src/content.mjs"
import { base, site } from "./settings.mjs"

function emit(file, data) {
  const dest = path.join("dist", file)
  fs.mkdirSync(path.dirname(dest), { recursive: true })
  fs.writeFileSync(dest, data)
}
// Standalone Framework figures use the same local fonts as Astro.
for (const font of ["source-sans-3", "source-serif-4"]) {
  const name = font + "-latin-wght-normal.woff2"
  emit(
    "static/schematics/" + name,
    fs.readFileSync("node_modules/@fontsource-variable/" + font + "/files/" + name),
  )
}
for (const [file, data] of images) emit("images/" + file, data)
emit(
  "search.json",
  JSON.stringify(
    pages.map(({ url, title, text, icon }) => ({ url, title, text, hasFullText: !!icon })),
  ),
)
const xml = (s) => s.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;")
const header = '<?xml version="1.0" encoding="UTF-8"?>'
emit(
  "sitemap.xml",
  header +
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
    pages.map((p) => "<url><loc>" + site + p.url + "</loc></url>").join("") +
    "</urlset>",
)
emit(
  "index.xml",
  header +
    '<rss version="2.0"><channel><title>Civ Supply Chains</title><link>' +
    site +
    base +
    "</link><description>Civilization VI design docs</description>" +
    pages
      .map(
        (p) =>
          "<item><title>" +
          xml(p.title) +
          "</title><link>" +
          site +
          p.url +
          "</link><guid>" +
          site +
          p.url +
          "</guid><description>" +
          xml(p.text) +
          "</description></item>",
      )
      .join("") +
    "</channel></rss>",
)

// Keep Quartz .html bookmarks, query strings and heading fragments on Pages.
function redirect(file, url) {
  emit(
    file,
    `<!doctype html><html lang="en"><meta charset="utf-8"><title>Civ Supply Chains</title>
<link rel="canonical" href="${site + url}">
<script>location.replace(${JSON.stringify(url)}+location.search+location.hash)</script>
<meta http-equiv="refresh" content="0;url=${url}"><a href="${url}">Continue to the design docs</a></html>`,
  )
}
for (const p of pages) {
  if (p.id && p.id !== "design") redirect(p.id + ".html", p.url)
  if (p.group === "Extras") {
    redirect("reference/" + p.key + "/index.html", p.url)
    redirect("reference/" + p.key + ".html", p.url)
  }
}
for (const suffix of [".html", "/index.html"])
  redirect(framework + "/gameplay-design" + suffix, base + framework + "/transactions/")
for (const key of ["transactions", "social-classes"]) {
  for (const suffix of [".html", "/index.html"])
    redirect("design/" + key + suffix, base + framework + "/" + key + "/")
}
for (const suffix of [".html", "/index.html"])
  redirect("design/glossary" + suffix, base + "Extras/glossary/")
redirect("reference/index.html", base + "Extras/")
// Materials now includes the retired Quarter overview's introduction.
for (const old of ["quarters", "Extras/materials", "reference/materials"]) {
  for (const suffix of [".html", "/index.html"]) redirect(old + suffix, base + "design/materials/")
}
for (const view of ["schematic", "civilopedia", "design", "atlas", "ledger", "cards"]) {
  for (const folder of ["Extras", "reference"]) {
    const path = folder + "/tailors-" + view
    redirect(path + "/index.html", base + "quarters/tailors/")
    redirect(path + ".html", base + "quarters/tailors/")
  }
}
