import fs from "node:fs"
import { load } from "cheerio"
import GithubSlugger from "github-slugger"
import { marked } from "marked"
import { parse } from "yaml"
import { base } from "../settings.mjs"

// Explicit navigation order doubles as a publication allowlist. Never glob private notes.
const files = [
  "index",
  "design/index",
  "design/supply-chain-framework",
  "design/transactions",
  "design/social-classes",
  "quarters/index",
  "quarters/bakers",
  "quarters/tailors",
  "quarters/apothecaries",
  "Extras/materials",
  "Extras/compatibility",
  "Extras/tailors-schematic",
  "Extras/tailors-civilopedia",
  "Extras/tailors-design",
  "Extras/tailors-atlas",
  "Extras/tailors-ledger",
  "Extras/tailors-cards",
  "Extras/tailors-story",
  "Extras/tailors-map",
  "Extras/tailors-sales",
]
const slug = (file) => file.replace(/(^|\/)index$/, "")
const link = (file) => base + (slug(file) ? slug(file) + "/" : "")
const documents = files.map((file) => {
  const source = fs.readFileSync("../content/" + file + ".md", "utf8").replace(/\r/g, "")
  const match = source.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/)
  if (!match) throw Error("Missing frontmatter in " + file)
  const { title, draft } = parse(match[1])
  if (!title || draft) throw Error("Remove draft or untitled page from navigation: " + file)
  return { file, title: title.replaceAll("'", "’"), markdown: match[2] }
})

// Use the same embedded game art as the schematics. Only export images the pages use.
const badges = new Map(),
  yields = new Map()
export let tailorsDesign
export const images = new Map()
for (const key of ["bakers", "tailors", "apothecaries"]) {
  const doc = load(fs.readFileSync("assets/static/schematics/" + key + "/index.html", "utf8"))
  const design = JSON.parse(doc("#design").text())
  const { icons } = design
  // Share the original artwork with all Tailors’ views. A separate
  // directory avoids collisions with the inline yield icons and mod resources.
  if (key === "tailors") {
    tailorsDesign = { rules: design.rules, materials: design.materials }
    for (const [name, uri] of Object.entries(icons)) {
      // Resource Gold and the Gold yield have different artwork.
      image("tailors/" + (name === "GOLD" ? "resource-gold" : name.toLowerCase()), uri)
    }
  }
  badges.set(key, icons.quarter)
  for (const [name, uri] of Object.entries(icons)) if (!yields.has(name)) yields.set(name, uri)
}
for (const key of ["Base", "Spec", "Sales", "Goods"]) {
  const name = "CSC_TextIcons_" + key + ".png"
  images.set(name, fs.readFileSync("../content/images/" + name))
  yields.set(key.toLowerCase(), base + "images/" + name)
}
function image(key, uri) {
  if (!uri) throw Error("Unknown icon " + key)
  if (uri.startsWith(base)) return uri
  const [, ext, data] = uri.match(/^data:image\/(png|webp|jpeg);base64,(.+)$/)
  const name = key + "." + ext
  images.set(name, Buffer.from(data, "base64"))
  return base + "images/" + name
}
function wikiLink(_, key, label) {
  const matches = files.includes(key) ? [key] : files.filter((f) => f.endsWith("/" + key))
  if (matches.length !== 1) throw Error("Missing or ambiguous wiki link " + key)
  return "[" + (label || key) + "](" + link(matches[0]) + ")"
}
const tabNames = {
  "high-level-gameplay-design": "Design",
  "stage-1-materials-extraction": "Materials",
  "stage-2-4-quarters": "Quarters",
  "stage-2--intermediary-goods-building": "Stage 2",
  "stage-3--consumer-goods-building": "Stage 3",
  "stage-4---specialty-goods-building": "Stage 4",
}

export const pages = documents.map(({ file, title, markdown }) => {
  const id = slug(file),
    key = file.split("/").pop(),
    sections = []
  const body = markdown
    .replace(/\[\[([^|\]]+)(?:\|([^\]]+))?\]\]/g, wikiLink)
    .replace(
      /\{\{(\w+)\}\}/g,
      (_, k) => '<img class="yield" src="' + image(k, yields.get(k)) + '" alt="">',
    )
  const $ = load(marked.parse(body), null, false)
  // The layout owns the title. Keep old Quartz fragment links for duplicate H1s.
  const slugger = new GithubSlugger()
  const titleAnchor = $("h1").length ? slugger.slug($("h1").first().text()) : undefined
  $("h1").first().remove()
  $("h2,h3").each((_, el) => {
    const text = $(el).text(),
      anchor = slugger.slug(text)
    $(el).attr("id", anchor)
    sections.push({ anchor, label: tabNames[anchor] || text.replace(/^\d+\. /, "") })
  })
  $("table").wrap('<div class="table"></div>')
  $("li")
    .filter((_, el) => $(el).text().trimStart().startsWith("Maintenance cost:"))
    .addClass("maintenance")
  const text = $.root().text().replace(/\s+/g, " ").trim()
  $(".quarter-schematic").each((_, el) => {
    const frame = $(el).find("iframe"),
      src = frame.attr("src")
    if (!/^static\/schematics\/[\w-]+\/$/.test(src)) throw Error("Unexpected schematic in " + file)
    frame.attr("src", base + src)
    $(el)
      .find("a")
      .replaceWith(
        '<div class="controls"><button type="button" class="expand">Expand diagram</button><a href="' +
          base +
          src +
          '" target="_blank" rel="noopener">New tab ↗</a></div>',
      )
  })
  return {
    id,
    key,
    title,
    titleAnchor,
    sections,
    url: link(file),
    html: $.html(),
    text,
    icon: badges.has(key) ? image(key, badges.get(key)) : null,
    group: file.includes("/") ? file.split("/")[0] : "design",
  }
})
