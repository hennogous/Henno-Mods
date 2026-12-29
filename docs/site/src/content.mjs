import fs from "node:fs"
import { load } from "cheerio"
import GithubSlugger from "github-slugger"
import { marked } from "marked"
import { parse } from "yaml"
import { base } from "../settings.mjs"

// Explicit navigation order doubles as a publication allowlist. Never glob private notes.
const sources = [
  "index",
  "design/index",
  "design/supply-chain-framework",
  "design/social-classes",
  "design/materials",
  "quarters/bakers",
  "quarters/tailors",
  "quarters/apothecaries",
  "Extras/glossary",
  "Extras/compatibility",
  // Keep the Tailors story, map and sales tools in source for later.
]
const slug = (file) => file.replace(/(^|\/)index$/, "")
const link = (file) => base + (slug(file) ? slug(file) + "/" : "")
// Keep one Markdown source for the Framework and its gameplay contract tests.
// Each heading has a stable route, even when its display title changes.
export const framework = "design/supply-chain-framework"
const chapters = {
  "adjacencies--transactions": ["transactions"],
  "stage-1-materials-extraction": ["materials-extraction"],
  "stage-2-4-quarters": ["quarters"],
  "stage-2--intermediary-goods-building": ["stage-2", "Stage 2 · Intermediary goods"],
  "stage-3--consumer-goods-building": ["stage-3", "Stage 3 · Consumer goods"],
  "stage-4---specialty-goods-building": ["stage-4", "Stage 4 · Specialty goods"],
  "stage-5-services": ["services"],
}
const documents = sources.flatMap((file) => {
  const source = fs.readFileSync("../content/" + file + ".md", "utf8").replace(/\r/g, "")
  const match = source.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/)
  if (!match) throw Error("Missing frontmatter in " + file)
  const { title, draft } = parse(match[1])
  if (!title || draft) throw Error("Remove draft or untitled page from navigation: " + file)
  const doc = { file, title: title.replaceAll("'", "’"), markdown: match[2] }
  if (file === "design/social-classes")
    return { ...doc, file: framework + "/social-classes", parent: framework }
  if (file !== framework) return doc
  const [intro, ...parts] = doc.markdown.split(/^(#{2,3}) (.+)$/m)
  const result = [{ ...doc, markdown: intro }]
  const slugger = new GithubSlugger()
  // Nest ### pages under the preceding ## page without changing their public URLs.
  let section
  for (let i = 0; i < parts.length; i += 3) {
    const nested = parts[i] === "###"
    const heading = parts[i + 1]
    const anchor = slugger.slug(heading)
    if (!chapters[anchor]) throw Error("Missing Framework route for " + heading)
    if (nested && !section) throw Error("Missing Framework parent for " + heading)
    const [path, navTitle] = chapters[anchor]
    const chapter = framework + "/" + path
    if (!nested) section = chapter
    result.push({
      file: chapter,
      title: heading.replace("Stage 2-4:", "Stages 2–4:").replace("4 - ", "4 – "),
      navTitle,
      anchor,
      parent: nested ? section : framework,
      markdown: parts[i + 2],
    })
  }
  return result
})
const files = documents.map((doc) => doc.file)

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
export const pages = documents.map(({ file, title, markdown, navTitle, anchor, parent }) => {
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
  // A Markdown tip is a side note, so it stays out of the heading navigation.
  $("blockquote").each((_, el) => {
    const quote = $(el)
    const first = quote.children().first()
    const marker = /^\[!TIP\][ \t]*(?:\r?\n|$)/
    if (!first.is("p") || !marker.test(first.html())) return
    first.html(first.html().replace(marker, ""))
    if (!first.html().trim()) first.remove()
    const note = $(
      '<div class="stat-box good-to-know" role="note"><div><strong>Good to know</strong> </div></div>',
    )
    note.children().append(quote.contents())
    quote.replaceWith(note)
  })
  // The layout owns the title. Keep old Quartz fragment links for duplicate H1s.
  const slugger = new GithubSlugger()
  const titleAnchor = anchor ?? ($("h1").length ? slugger.slug($("h1").first().text()) : undefined)
  $("h1").first().remove()
  $("h2,h3").each((_, el) => {
    const text = $(el).text(),
      anchor = slugger.slug(text)
    $(el).attr("id", anchor)
    // Compatibility has many individual mods. Keep the chapter bar at the
    // four main sections while preserving direct links to the subheadings.
    if (key === "compatibility" && el.tagName === "h3") return
    sections.push({ anchor, label: text.replace(/^\d+\. /, "") })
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
  $(".quarter-schematic a").remove()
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
  }
  $(".quarter-schematic").each((_, el) => {
    const frame = $(el).find("iframe"),
      src = frame.attr("src")
    if (!/^static\/schematics\/[\w-]+\/$/.test(src)) throw Error("Unexpected schematic in " + file)
    frame.attr("src", base + src)
  })
  return {
    id,
    key,
    title,
    titleAnchor,
    navTitle,
    parent,
    sections,
    url: link(file),
    html: $.html(),
    text,
    icon: badges.has(key) ? image(key, badges.get(key)) : null,
    group: file.includes("/") ? file.split("/")[0] : "design",
  }
})
