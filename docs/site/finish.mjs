import fs from "node:fs"
import path from "node:path"
import { load } from "cheerio"
import sharp from "sharp"
import { pages, designs, framework, illustrations, textIcons } from "./src/content.mjs"
import { screenshots } from "./src/screenshots.mjs"
import { base, iconUrl, site } from "./settings.mjs"

function emit(file, data) {
  const dest = path.join("dist", file)
  fs.mkdirSync(path.dirname(dest), { recursive: true })
  fs.writeFileSync(dest, data)
}
for (const source of illustrations)
  emit("illustrations/" + path.basename(source), fs.readFileSync("../../design/" + source))

// Keep only the compressed master. A UI close-up can show a specific panel
// in the thumbnail and still open the surrounding map at full resolution.
for (const [id, { crop }] of Object.entries(screenshots)) {
  const file = "screenshots/" + id
  const source = fs.readFileSync("../../design/images/" + id + ".webp")
  emit(file + ".webp", source)
  const thumb = sharp(source)
  if (crop) {
    const [left, top, width, height] = crop
    const size = await thumb.metadata()
    if (left < 0 || top < 0 || left + width > size.width || top + height > size.height)
      throw Error("Thumbnail crop outside " + id)
    thumb.extract({ left, top, width, height })
  }
  emit(file + "-thumb.webp", await thumb.resize(640, 360).webp({ quality: 85 }).toBuffer())
}

// Use Astro's exact font URLs so embedded diagrams share the page's font cache.
const sheet = "static/schematics/framework.css"
let css = fs.readFileSync("assets/" + sheet, "utf8")
const bundles = fs.readdirSync("dist/_astro")
for (const font of ["source-sans-3", "source-serif-4"]) {
  const stem = font + "-latin-wght-normal."
  const bundled = bundles.find((name) => name.startsWith(stem) && name.endsWith(".woff2"))
  if (!bundled || !css.includes("./" + stem + "woff2")) throw Error("Missing font for " + font)
  css = css.replace("./" + stem + "woff2", base + "_astro/" + bundled)
}
emit(sheet, css)

// Match the 16px square and baseline of Housing, Amenities and Citizen in
// FontIcons.dds. Downsample the 72px drawing without its 8px SVG margins.
for (const url of Object.values(textIcons)) {
  const file = url.slice(base.length)
  const icon = await sharp("assets/" + file.replace(/\.webp$/, ".svg"))
    .extract({ left: 8, top: 8, width: 72, height: 72 })
    .resize(16, 16, { kernel: sharp.kernel.mitchell })
    .extend({ top: 4, bottom: 2, left: 3, right: 3, background: "transparent" })
    // Soften the flat vector highlights and dark fill, preserving alpha.
    .linear([0.85, 0.85, 0.85, 1], [16, 16, 16, 0])
    .webp({ lossless: true })
    .toBuffer()
  emit(file, icon)
}

// Identical art across Quarters gets one cacheable URL. Catch accidental
// reuse of an icon name before publishing a different Quarter's artwork.
const icons = new Map()
for (const id of Object.keys(designs)) {
  const dir = "assets/images/" + id + "/"
  for (const file of fs.readdirSync(dir)) {
    if (!file.endsWith(".png")) continue
    const key = file === "quarter.png" ? id : file.slice(0, -4)
    const data = fs.readFileSync(dir + file)
    if (icons.has(key) && !icons.get(key).equals(data)) throw Error("Conflicting icon " + dir + file)
    icons.set(key, data)
  }
}
await Promise.all(
  Array.from(icons, async ([key, data]) => {
    const webp = await sharp(data).webp({ lossless: true, effort: 5 }).toBuffer()
    emit(iconUrl(key).slice(base.length), webp)
  }),
)

// Keep the existing public icon URLs, with one authored copy per Quarter.
for (const id of Object.keys(designs)) {
  emit("images/" + id + ".png", fs.readFileSync("assets/images/" + id + "/quarter.png"))
}
for (const name of [
  "admiral",
  "amenity",
  "artist",
  "citizen",
  "culture",
  "engineer",
  "faith",
  "food",
  "general",
  "gold",
  "housing",
  "merchant",
  "production",
  "prophet",
  "science",
  "scientist",
  "tourism",
]) {
  const file = name + ".png"
  const source = Object.keys(designs)
    .map((id) => "assets/images/" + id + "/" + file)
    .find((path) => fs.existsSync(path))
  emit("images/" + file, fs.readFileSync(source))
}
emit(
  "search.json",
  JSON.stringify(pages.map(({ url, title, text }) => ({ url, title, text }))),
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

// Redirects and standalone diagrams bypass Astro's layout. Reuse its
// generated icon URLs, including the project base and both format fallbacks.
const home = load(fs.readFileSync("dist/index.html", "utf8"))
const tabIcons = home("link[rel=icon]").toString()
for (const dir of fs.readdirSync("dist/static/schematics", { withFileTypes: true })) {
  if (!dir.isDirectory()) continue
  const file = "static/schematics/" + dir.name + "/index.html"
  const html = fs.readFileSync("dist/" + file, "utf8")
  if (!html.includes(tabIcons)) emit(file, html.replace("</title>", "</title>" + tabIcons))
}

// Keep historical .html bookmarks, query strings and heading fragments on Pages.
function redirect(file, url, fragments) {
  const destination = fragments
    ? `const [page,hash]=${JSON.stringify(fragments)}[location.hash]||[${JSON.stringify(url)},location.hash];location.replace(page+location.search+hash)`
    : `location.replace(${JSON.stringify(url)}+location.search+location.hash)`
  emit(
    file,
    `<!doctype html><html lang="en"><meta charset="utf-8"><title>Civ Supply Chains</title>
${tabIcons}
<link rel="canonical" href="${site + url}">
<script>${destination}</script>
<meta http-equiv="refresh" content="0;url=${url}"><a href="${url}">Continue to the design docs</a></html>`,
  )
}
// Pages can serve both spellings. On a case-insensitive disk an Extras/
// redirect would overwrite the real extras/ page and redirect to itself.
const legacyFolders = ["reference"]
if (!fs.existsSync("dist/INDEX.HTML")) legacyFolders.push("Extras")
for (const folder of legacyFolders) redirect(folder + "/index.html", base + "extras/")
for (const p of pages) {
  if (p.id && p.id !== "design") redirect(p.id + ".html", p.url)
  if (p.group === "extras") {
    for (const folder of legacyFolders) {
      redirect(folder + "/" + p.key + "/index.html", p.url)
      redirect(folder + "/" + p.key + ".html", p.url)
    }
  }
}
for (const suffix of [".html", "/index.html"])
  redirect(framework + "/gameplay-design" + suffix, base + framework + "/transactions/")
for (const key of ["transactions", "social-classes"]) {
  for (const suffix of [".html", "/index.html"])
    redirect("design/" + key + suffix, base + framework + "/" + key + "/")
}
for (const suffix of [".html", "/index.html"])
  redirect("design/glossary" + suffix, base + "extras/glossary/")
// Materials now includes the retired Quarter overview's introduction.
const extrasFolders = ["extras", ...legacyFolders]
// Pages never receives the fragment, so dispatch the old UI bookmark in the browser.
const gameplay = base + "design/gameplay-integrations/"
for (const folder of extrasFolders) {
  for (const suffix of [".html", "/index.html"]) {
    redirect(folder + "/compatibility" + suffix, gameplay, {
      "#ui": [base + "design/user-interface/", "#mods"],
      "#gameplay": [gameplay, "#mods"],
    })
  }
}
for (const old of ["quarters", ...extrasFolders.map((folder) => folder + "/materials")]) {
  for (const suffix of [".html", "/index.html"]) redirect(old + suffix, base + "design/materials/")
}
for (const view of ["schematic", "civilopedia", "design", "atlas", "ledger", "cards"]) {
  for (const folder of extrasFolders) {
    const path = folder + "/tailors-" + view
    redirect(path + "/index.html", base + "quarters/tailors/")
    redirect(path + ".html", base + "quarters/tailors/")
  }
}

for (const id of Object.keys(designs))
  redirect("static/schematics/" + id + "/index.html", base + "quarters/" + id + "/")
