import fs from "node:fs"
import path from "node:path"
import sharp from "sharp"
import { load } from "cheerio"
import GithubSlugger from "github-slugger"
import { gallery } from "./screenshots.mjs"
import { decorate } from "./icons.mjs"
import { illustrateIntegrations } from "./integration-art.mjs"
import { quarterDesign } from "./quarters/design.mjs"
import { marked } from "marked"
import { parse } from "yaml"
import { base, iconUrl } from "../settings.mjs"

// Explicit navigation order doubles as a publication allowlist. Never glob private notes.
const sources = [
  "index",
  "design/index",
  "design/supply-chain-framework",
  "design/social-classes",
  "design/materials",
  "design/gameplay-integrations",
  "design/user-interface",
  "quarters/bakers",
  "quarters/tailors",
  "quarters/apothecaries",
  "extras/glossary",
  "extras/compatibility",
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
// Each integration has one authoring file. Route the separately headed
// sections to their existing locations without indexing the cards twice.
function gameplay(name, ...headings) {
  const parts = fs.readFileSync("../../design/gameplay/" + name + ".md", "utf8")
    .replaceAll("\r", "").trim().split(/(?=^## )/m)
  if (parts.length !== headings.length || parts.some((s, i) => !s.startsWith("## " + headings[i] + "\n")))
    throw Error("Check section headings in design/gameplay/" + name + ".md")
  return parts
}
const [boosts, grandEras] = gameplay("boosts", "Eurekas and Inspirations", "Grand Eras")
const [roster, notes, credit] = gameplay("great-people", "Great People", "Supply Chains", "Portrait credit")
export const connections = new Map(notes.split(/^### /m).slice(1).map((part) => {
  const [name, ...lines] = part.trim().split("\n")
  return [name, lines.join("\n").trim()]
}))
const documents = sources.flatMap((file) => {
  const name = file === "design/index" ? "goals" : file.replace(/^design\//, "")
  const source = fs.readFileSync("../../design/" + name + ".md", "utf8").replace(/\r/g, "")
  const match = source.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/)
  if (!match) throw Error("Missing frontmatter in " + file)
  const { title, draft } = parse(match[1])
  if (!title || draft) throw Error("Remove draft or untitled page from navigation: " + file)
  const doc = { file, name, title: title.replaceAll("'", "’"), markdown: match[2] }
  if (file === "design/gameplay-integrations") {
    doc.markdown = [
      doc.markdown,
      ...gameplay("pantheons", "Pantheons"), boosts,
      ...gameplay("policies", "Economic policies", "Military policies"), roster,
      ...gameplay("historic-moments", "Historic Moments"), "---", credit.slice(credit.indexOf("\n")),
    ].map((text) => text.trim()).filter(Boolean).join("\n\n")
  }
  if (file === "extras/compatibility") {
    doc.markdown = doc.markdown.replace("<!-- Grand Eras objectives from gameplay/boosts.md -->",
      grandEras.slice(grandEras.indexOf("\n")).trim())
  }
  if (file === "design/social-classes")
    return { ...doc, file: framework + "/social-classes", parent: framework }
  return file === framework ? frameworkPages(doc) : doc
})

export function frameworkPages(doc) {
  // Only the registered H2s start pages. Sidebar nesting is independent
  // of Markdown depth, so authors can use H3s anywhere within a page.
  const [intro, ...parts] = doc.markdown.split(/^## (.+)$/m)
  const result = [{ ...doc, markdown: intro }]
  for (let i = 0; i < parts.length; i += 2) {
    const heading = parts[i]
    const anchor = new GithubSlugger().slug(heading)
    if (!Object.hasOwn(chapters, anchor)) {
      result.at(-1).markdown += "## " + heading + parts[i + 1]
      continue
    }
    const [path, navTitle] = chapters[anchor]
    const chapter = framework + "/" + path
    result.push({
      file: chapter,
      name: doc.name,
      title: heading.replace("Stage 2-4:", "Stages 2–4:").replace("4 - ", "4 – "),
      navTitle,
      anchor,
      parent: path.startsWith("stage-") ? framework + "/quarters" : framework,
      markdown: parts[i + 1],
    })
  }
  return result
}
const files = documents.map((doc) => doc.file)

// Guilds has three different replacements. Index the published compatibility
// table by what it unlocks, never by the standard research name alone.
const compatibility = documents.find((doc) => doc.file === "extras/compatibility")
const research = marked.lexer(compatibility.markdown).find(
  (token) => token.type === "table" && token.header[2]?.text === "Grand Eras unlock",
)
if (!research) throw Error("Missing Grand Eras unlock table in design/extras/compatibility.md")
export const grandEraUnlocks = new Map()
for (const [subjects, standard, replacement] of research.rows) {
  if (!/^[A-Za-z ]+$/.test(replacement.text))
    throw Error("Check Grand Eras research name and artwork for " + replacement.text)
  const unlock = {
    standard: standard.text,
    name: replacement.text,
    art: base + "images/grand-eras/" + replacement.text.replaceAll(" ", "-") + ".webp",
  }
  for (const name of subjects.text.split(/, | and /)) grandEraUnlocks.set(name, unlock)
}

export const designs = Object.fromEntries(
  documents
    .filter(({ file }) => file.startsWith("quarters/"))
    .map((doc) => {
      const design = quarterDesign(doc)
      return [design.key, design]
    }),
)
export const tailorsDesign = designs.tailors
const badges = new Map(Object.keys(designs).map((id) => [id, iconUrl(id)]))
export const textIcons = Object.fromEntries(
  Object.entries({ base: "base", spec: "specialty", sales: "sales", goods: "goods" }).map(
    ([key, file]) => [key, base + "images/materials/" + file + ".svg"],
  ),
)
// Put a figure after the introduction or between the overview and
// exchange lists. Keep paths, titles and aspect ratios out of the prose.
const figures = {
  "": ["", "Supply Chain Framework", "1600 / 1160"],
  "materials-extraction": ["-materials", "Stage 1", "1460 / 860"],
  "stage-2": ["-intermediary", "Stage 2", "1520 / 980"],
  "stage-3": ["-consumer", "Stage 3", "1520 / 1000"],
  "stage-4": ["-specialty", "Stage 4", "1520 / 1000"],
  services: ["-details", "Supply Chain Framework details", "1600 / 1160"],
}
function withFigure(markdown, file) {
  const part = file === framework ? "" : file.slice(framework.length + 1)
  if (!file.startsWith(framework) || !Object.hasOwn(figures, part)) return markdown
  const [suffix, title, size] = figures[part]
  const frame =
    '<div class="quarter-schematic" style="--diagram-ratio: ' +
    size +
    '"><iframe title="Interactive ' +
    title +
    '" src="' +
    base +
    "static/schematics/framework" +
    suffix +
    '/" allowfullscreen></iframe></div>'
  if (!part.startsWith("stage-")) return markdown.trimEnd() + "\n\n" + frame
  const start = markdown.indexOf("\n\n* ", markdown.indexOf("\n* ") + 1)
  if (start < 0) throw Error("Missing exchange list on " + file)
  return markdown.slice(0, start) + "\n\n" + frame + markdown.slice(start)
}
function wikiLink(_, key, label) {
  if (/^https:\/\/[^\s<>]+$/.test(key)) return "[" + (label || key) + "](<" + key + ">)"
  const [page, anchor] = key.split("#", 2)
  const matches = files.includes(page) ? [page] : files.filter((f) => f.endsWith("/" + page))
  if (matches.length !== 1) throw Error("Missing or ambiguous wiki link " + key)
  const fragment = anchor ? "#" + encodeURIComponent(anchor) : ""
  return "[" + (label || key) + "](" + link(matches[0]) + fragment + ")"
}
// Publish only artwork referenced by public Markdown. Resolve paths from the
// source document, since one file can produce several nested site routes.
export const illustrations = new Set()
async function frameIllustrations($, name) {
  for (const el of $("p > img:only-child").toArray()) {
    const img = $(el)
    if (img.parent().text().trim()) continue
    const source = path.posix.join(path.posix.dirname(name), decodeURIComponent(img.attr("src")))
    if (!/^images\/[^/\\]+\.(?:webp|png|jpe?g)$/i.test(source)) continue
    const { width, height } = await sharp("../../design/" + source).metadata()
    illustrations.add(source)
    const src = base + "illustrations/" + encodeURIComponent(path.posix.basename(source))
    img.attr({ src, width, height })
    const paragraph = img.parent()
    paragraph.replaceWith($('<figure class="inline-image"></figure>').append(img))
  }
}

export const pages = []
for (const { file, name, title, markdown, navTitle, anchor, parent } of documents) {
  const id = slug(file),
    key = file.split("/").pop(),
    sections = []
  if (/\{\{\w+\}\}/.test(markdown)) throw Error("Use plain words for icons in " + file)
  const body = withFigure(markdown, file).replace(/\[\[([^|\]]+)(?:\|([^\]]+))?\]\]/g, wikiLink)
  const $ = load(marked.parse(body), null, false)
  await frameIllustrations($, name)
  decorate(
    $,
    key,
    (k) =>
      '<img class="yield" src="' + (textIcons[k] ?? iconUrl(k)) + '" alt="">',
  )
  // A Markdown tip is a side note, so it stays out of the heading navigation.
  $("blockquote").each((_, el) => {
    const quote = $(el)
    const first = quote.children().first()
    const marker = /^\[!TIP\][ \t]*(?:\r?\n|$)/
    if (!first.is("p") || !marker.test(first.html())) return
    first.html(first.html().replace(marker, ""))
    if (!first.html().trim()) first.remove()
    const note = $('<div class="stat-box good-to-know" role="note"><div></div></div>')
    note.children().append(quote.contents())
    note.find('a[href^="https://"]').attr({ target: "_blank", rel: "noopener noreferrer" })
    quote.replaceWith(note)
  })
  // Keep fragment links to the old overview subheading and any duplicate H1s.
  const slugger = new GithubSlugger()
  const heading = id ? $("h1").first().text() : title
  const titleAnchor = anchor ?? (heading ? slugger.slug(heading) : undefined)
  $("h1").first().remove()
  $("h2,h3,h4").each((_, el) => {
    const text = $(el).text(),
      anchor = slugger.slug(text)
    $(el).attr("id", anchor)
    // Keep individual mods and groups of Great People out of the chapter bar.
    if (el.tagName === "h4" || (["compatibility", "gameplay-integrations"].includes(key) && el.tagName === "h3")) return
    sections.push({ anchor, label: text.replace(/^\d+\. /, "") })
  })
  if (key === "materials") {
    const rows = Object.values(designs).map((d) => ({
      anchor: d.key,
      label: d.quarterName.replace(/ Quarter$/, ""),
    }))
    sections[0].label = "Mod sources"
    sections.unshift(...rows)
  }
  const people = key === "gameplay-integrations" ? illustrateIntegrations($, designs) : undefined
  // Place photos after text processing so captions and labels never become rules.
  $.root().contents().each((_, node) => {
    if (node.type !== "comment") return
    const id = node.data.trim().match(/^gallery: ([a-z0-9-]+)$/)?.[1]
    if (id) $(node).replaceWith(gallery(id, true))
  })
  // Keep the full-size image accessible in new tabs and without JavaScript.
  $("figure.inline-image > img").each((_, el) => {
    const link = $('<a aria-haspopup="dialog" aria-controls="image-viewer"></a>')
    $(el).wrap(link.attr("href", $(el).attr("src")))
  })
  $("table").wrap('<div class="table"></div>')
  $("li")
    .filter((_, el) => $(el).text().trimStart().startsWith("Maintenance cost:"))
    .addClass("maintenance")
  // Keep the combined catalogue searchable even though it has no second
  // hand-maintained copy of the resource list in materials.md.
  const catalogue = key === "materials"
    ? Object.values(designs).map((d) =>
        [d.quarterName, ...d.cells.flat().map((item) => item.name)].join(" ")).join(" ")
    : ""
  const text = ($.root().text() + " " + catalogue)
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
  if (people) $(".read-person").text("Read more")
  pages.push({
    id,
    key,
    title,
    titleAnchor,
    navTitle,
    parent,
    sections,
    people,
    url: link(file),
    html: $.html(),
    hasIllustrations: $("figure.inline-image").length > 0,
    text,
    icon: badges.get(key) ?? null,
    group: file.includes("/") ? file.split("/")[0] : "design",
  })
}
