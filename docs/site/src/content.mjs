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
  "design/materials",
  "quarters/bakers",
  "quarters/tailors",
  "quarters/apothecaries",
  "Extras/compatibility",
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
export const designs = {}
export let tailorsDesign
export const images = new Map()
for (const key of ["bakers", "tailors", "apothecaries"]) {
  const doc = load(fs.readFileSync("assets/static/schematics/" + key + "/index.html", "utf8"))
  const design = JSON.parse(doc("#design").text())
  const { icons } = design
  designs[key] = {
    key,
    quarterName: design.quarterName,
    rules: design.rules,
    materials: design.materials,
  }
  if (key === "tailors") tailorsDesign = designs[key]
  for (const [name, uri] of Object.entries(icons)) {
    image(key + "/" + (name === "GOLD" ? "resource-gold" : name.toLowerCase()), uri)
  }
  badges.set(key, icons.quarter)
  for (const [name, uri] of Object.entries(icons)) if (!yields.has(name)) yields.set(name, uri)
}
export const textIcons = Object.fromEntries(
  Object.entries({ base: "base", spec: "specialty", sales: "sales", goods: "goods" }).map(
    ([key, file]) => [key, base + "images/materials/" + file + ".svg"],
  ),
)
for (const [key, url] of Object.entries(textIcons)) yields.set(key, url)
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

// The leading facts end at maintenance. Quarter adjacency rules follow
// a divider, while building rules continue in the same Markdown list.
function layoutTraits($) {
  $("li.maintenance").each((_, end) => {
    const list = $(end).parent()
    const facts = $(end).prevAll("li").toArray().reverse().concat(end)
    const panel = $('<div class="stat-box"><h3>Traits</h3><dl></dl></div>')
    for (const fact of facts) {
      const row = $(fact)
      const html = (row.children("p").first().html() ?? row.html()).trim()
      const match = html.match(
        /^(Main yield focus:|Base cost:|Maintenance cost:|Costs|Requires|(?:Water Mill |Wind Mill )?Unlocks at)\s+(.+)$/i,
      )
      if (!match) throw Error("Unknown Quarter trait: " + row.text())
      const [, label, value] = match
      const term = label === "Costs" ? "Cost" : label.replace(/:$/, "")
      panel.find("dl").append(`<div><dt>${term}</dt><dd>${value}</dd></div>`)
      row.remove()
    }

    const layout = $('<div class="rule-section"><div class="rule-text"></div></div>')
    layout.prepend(panel)
    const rules = layout.find(".rule-text")
    const first = list.prev().is("p") && list.prev().prev().is("h2") ? list.prev() : list
    first.before(layout)
    if (!first.is("ul")) rules.append(first)
    if (list.children("li").length) {
      rules.append(list)
    } else {
      const divider = list.next("hr")
      rules.append(divider.next("ul"))
      divider.remove()
      list.remove()
    }
  })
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
  if (key === "materials") {
    const rows = $("tbody tr")
      .toArray()
      .map((row) => $(row).find("td").first().text().replaceAll("'", "’"))
    sections[0].label = "Mod sources"
    sections.unshift(...rows.map((label) => ({ label, anchor: label.slice(0, -1).toLowerCase() })))
  }
  $("table").wrap('<div class="table"></div>')
  $("li")
    .filter((_, el) => $(el).text().trimStart().startsWith("Maintenance cost:"))
    .addClass("maintenance")
  if (badges.has(key)) $(".quarter-schematic").remove()
  const text = $.root()
    .text()
    .replace(/\s+/g, " ")
    .replace("Italicized materials require", "Materials marked with * require")
    .trim()
  // Keep the plain Markdown rows searchable. Materials.astro renders the
  // same four groups with illustrations in place of the old text table.
  if (badges.has(key)) {
    const table = $(".table").first()
    table
      .next("p")
      .filter((_, el) => $(el).text().startsWith("Italicized materials"))
      .remove()
    table.remove()
    layoutTraits($)
  }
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
