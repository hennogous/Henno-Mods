import assert from "node:assert/strict"
import fs from "node:fs"
import { load } from "cheerio"
import { base, site, iconUrl } from "./settings.mjs"
import { pages, designs, tailorsDesign, framework, frameworkPages, textIcons } from "./src/content.mjs"
import { model } from "./src/quarters/quarters.mjs"
import { galleries } from "./src/screenshots.mjs"
import { annotate, decorate } from "./src/icons.mjs"
import { evaluate } from "./src/quarters/map.js"
import { sale } from "./src/quarters/shared.js"
import { connections as related } from "./src/quarters/schematic-hover.js"

// These are independent checks of the public wording against the
// transcription. Never infer a new spec value by parsing the article.
function checkQuarter(q, markdown) {
  const has = (part, fact) =>
    assert(part.includes(fact), q.id + " design differs from contract: " + fact)
  const [district, , ...stages] = markdown.split(/^## [1-4]\. /m)
  const label = (name) => name[0].toUpperCase() + name.slice(1)
  has(district, "Main yield focus: " + label(q.focus))
  has(district, "Unlocks at " + q.district.unlock)
  has(district, "Base cost: " + q.district.cost + " Production")
  has(district, "Maintenance cost: " + q.district.maintenance_gold + " Gold")
  for (const m of q.makers) {
    const part = stages[m.i]
    assert.equal(part.split("\n")[0], m.title)
    has(part, "Costs " + m.cost + " Production")
    has(part, "Maintenance cost: " + m.maintenance + " Gold")
    has(part, "At " + m.civic)
    if (m.unlock) has(part, "Unlocks at " + m.unlock)
    else for (const mill of q.first) has(part, mill.title + " unlocks at " + mill.unlock)
    const transaction = part
      .split("\n")
      .find(
        (text) =>
          /from (?:each|an) adjacent/.test(text) &&
          q.buyers.some((b) => b.i === m.i && text.includes(b.title)),
      )
    assert(transaction, q.id + " missing customer exchange for " + m.title)
    has(transaction, "+" + m.rate + " Production and +" + m.rate + " Gold")
    has(transaction, "+" + m.rate + " " + label(m.to))
    if (m.interval) has(transaction, "every " + m.interval + " Citizens")
    if (m.slots) {
      has(
        part,
        "+" +
          m.slots +
          " Citizen slot, and " +
          m.specialists.map(([n, key]) => "+" + n + " " + label(key)).join(" and "),
      )
      has(
        part,
        "+" +
          m.amenities +
          " Amenity in " +
          (m.radius ? "all cities within " + m.radius + " tiles" : "the city"),
      )
    }
    for (const b of q.buyers.filter((b) => b.i === m.i)) {
      has(transaction, b.title)
      if (!b.job) continue
      const line = part.split("\n").find((s) => s.includes(b.job[1] + " service"))
      assert(line, "Missing " + b.job[1])
      const { value, icon, points, person, slots } = b.benefit
      has(line, "+" + value + (icon ? " " + label(icon) : ""))
      has(line, "+" + points + " Great " + label(person) + " point")
      if (slots) has(line, "+" + slots + " Citizen slot")
      else assert(!line.includes("Citizen slot"))
    }
  }
}

assert.equal(annotate("+1 Gold"), "+1 {{gold}} Gold")
assert.equal(annotate("Gold (R2/SR)"), "Gold (R2/SR)")
assert.equal(annotate("Gold earns +1 Gold", "resources"), "Gold earns +1 {{gold}} Gold")
assert.equal(annotate("{{faith}} Faith and Tourism"), "{{faith}} Faith and {{tourism}} Tourism")
const iconSample = load(`<h3>Resources</h3><p>Gold is a Specialty Material.</p>
  <h2>UI</h2><table><tr><th>Gold</th><td>Production and <strong>Gold</strong></td></tr></table>`)
decorate(iconSample, "gameplay-integrations", key => `<img alt="" src="${key}">`)
assert.equal(iconSample('p img[src="gold"], th img').length, 0)
assert.deepEqual(iconSample("td img").toArray().map(img => img.attribs.src), ["production", "gold"])
assert.equal(annotate("Base cost"), "Base cost")
assert.equal(annotate("service in the City Center"), "service in the City Center")
assert.equal(
  annotate("from each adjacent City Center and Commercial Hub"),
  "from each adjacent {{sales}} City Center and Commercial Hub",
)
assert.equal(annotate("+0.1 Food per Citizen"), "+0.1 {{food}} Food per {{citizen}} Citizen")

const read = (file) => fs.readFileSync("dist/" + file, "utf8")
const urlFor = (path) => site + base + path
const index = JSON.parse(read("search.json"))
assert.deepEqual(
  index.map((p) => p.url),
  pages.map((p) => p.url),
)
const sitemap = load(read("sitemap.xml"), { xml: true })
const rss = load(read("index.xml"), { xml: true })
assert.deepEqual(
  sitemap("loc")
    .toArray()
    .map((el) => sitemap(el).text()),
  pages.map((p) => site + p.url),
)
assert.deepEqual(
  rss("item link")
    .toArray()
    .map((el) => rss(el).text()),
  pages.map((p) => site + p.url),
)

function checkLinks($, file) {
  for (const el of $("[src],[href]").toArray()) {
    const link = $(el).attr("src") ?? $(el).attr("href")
    const url = new URL(link, urlFor(file))
    if (url.origin !== site) continue
    assert(url.pathname.startsWith(base), file + " escapes the project path: " + link)
    const path = decodeURIComponent(url.pathname.slice(base.length))
    const dest = url.pathname.endsWith("/") ? path + "index.html" : path
    assert(fs.statSync("dist/" + dest).isFile(), file + " has a missing link: " + link)
    if (link.startsWith("#"))
      assert(
        $("[id]")
          .toArray()
          .some((node) => node.attribs.id === decodeURIComponent(link.slice(1))),
        file + " has a missing heading: " + link,
      )
  }
}
assert.deepEqual(
  pages.filter((p) => p.group === "extras").map((p) => p.key),
  ["glossary"],
)
assert.equal(
  pages.findIndex((p) => p.id === "design/materials"),
  pages.findIndex((p) => p.id === framework + "/social-classes") + 1,
)
assert.equal(pages.find((p) => p.id === "design/materials").title, "Materials")
const integrations = pages[pages.findIndex((p) => p.id === "design/materials") + 1]
assert.equal(integrations.id, "design/gameplay-integrations")
assert.equal(integrations.parent, undefined)
const gameplay = load(read("design/gameplay-integrations/index.html"))
const ui = load(read("design/user-interface/index.html"))
for (const [article, standard, mods] of [
  [gameplay, ["setup--multiplayer", "ai", "pantheons", "eurekas-and-inspirations", "economic-policies",
    "governor-promotions", "great-people", "historic-moments", "monopolies--corporations"],
    ["resources", "grand-eras", "extended-eras", "better-balanced-game", "city-lights", "garden-district", "ai-mods"]],
  [ui, ["supply-chains-lenses", "reading-the-map", "services-in-the-city", "trade-routes"], []],
]) {
  for (const [section, ids] of [["standard-game", standard], ["mods", mods]]) {
    const topics = article("#" + section).nextUntil("h2", "h3")
    for (const id of ids) assert.equal(topics.filter("#" + id).length, 1, id)
  }
}
assert.match(ui("#mods").nextUntil("h2").text(), /More Lenses[\s\S]*Real Great People[\s\S]*Better Trade Screen/)
assert.equal(gameplay(".reference a[href$='id=900089445']").length, 0)
const cards = gameplay("#economic-policies").nextAll(".table").first().find("tbody tr")
const promotions = gameplay("#governor-promotions").nextAll(".table").first().find("tbody tr")
assert.equal(cards.length, 7)
assert.doesNotMatch(cards.text(), /Great Exhibitions/)
assert.equal(promotions.length, 4)
// Check the published effects without fixing their sentence structure or order.
for (const row of cards.add(promotions).toArray()) {
  const effect = gameplay(row).children("td").last()
  const expected = [...annotate(effect.text()).matchAll(/\{\{(\w+)\}\}/g)].map(match => match[1])
  const actual = effect.find("img.yield").toArray().map(img => img.attribs.src)
  assert.deepEqual(actual, expected.map(key => textIcons[key] ?? iconUrl(key)), effect.text())
}
for (const name of ["Putting-Out System", "Wholesale Trade", "Regional Markets", "Great Exhibitions"])
  assert(promotions.text().includes(name), "Missing Governor promotion " + name)
const regionalMarkets = promotions.filter((_, row) => gameplay(row).text().includes("Regional Markets")).text()
assert.match(regionalMarkets, /2 tiles/)
assert.match(regionalMarkets, /Services.*adjacent/i)
assert.doesNotMatch(regionalMarkets, /Temples|Armories/)
assert.match(read("design/supply-chain-framework/stage-3/index.html"), /Regional Markets/)
assert.doesNotMatch(read("design/supply-chain-framework/stage-4/index.html"), /Regional Markets/)
const oldExtras = ["reference"]
if (!fs.existsSync("dist/INDEX.HTML")) oldExtras.push("Extras")
for (const folder of oldExtras) {
  for (const key of ["", "glossary/"]) {
    const redirect = load(read(folder + "/" + key + "index.html"))
    const target = "extras/" + key
    assert.equal(redirect("link[rel=canonical]").attr("href"), urlFor(target))
    assert.equal(redirect("a").attr("href"), base + target)
    assert(redirect("script").text().includes("+location.search+location.hash"))
  }
}
for (const folder of ["extras", ...oldExtras]) {
  for (const suffix of [".html", "/index.html"]) {
    const redirect = load(read(folder + "/compatibility" + suffix))
    assert.equal(redirect("link[rel=canonical]").attr("href"), urlFor("design/gameplay-integrations/"))
    assert(redirect("script").text().includes('"#ui":["' + base + 'design/user-interface/","#mods"]'))
  }
}
// Check the full markup, including gallery captions and alternate text.
for (const path of ["design/user-interface", "design/gameplay-integrations"]) {
  assert.doesNotMatch(read(path + "/index.html"), /Assize of Bread|Cloth Halls|Pharmacopoeias|Export Bounties|Army Commissariat/i)
}
assert.match(read("design/supply-chain-framework/stage-4/index.html"), /National Market/)
const grandEras = gameplay("#grand-eras").nextUntil("h3").text()
for (const name of ["Alchemy", "Spinning Wheel", "Refrigeration", "Consumerism", "Market Rights", "Li Shizhen"])
  assert(grandEras.includes(name), "Missing Grand Eras rule for " + name)
assert(!fs.existsSync("dist/archive") && !fs.existsSync("dist/design/archive"))
for (const name of fs.readdirSync("../../design/archive")) {
  assert(!fs.existsSync("dist/illustrations/" + name), "Archived illustration published: " + name)
}
assert.deepEqual(
  pages.filter((p) => p.group === "quarters").map((p) => p.key),
  Object.keys(designs),
)
for (const old of ["quarters", "extras/materials", "reference/materials"]) {
  for (const suffix of [".html", "/index.html"]) {
    const redirect = load(read(old + suffix))
    assert.equal(redirect("link[rel=canonical]").attr("href"), urlFor("design/materials/"))
  }
}
for (const suffix of [".html", "/index.html"]) {
  const page = load(read("design/glossary" + suffix))
  assert.equal(page("link[rel=canonical]").attr("href"), urlFor("extras/glossary/"))
}
const catalogue = load(read("design/materials/index.html"))
for (const view of ["schematic", "civilopedia", "design", "atlas", "ledger", "cards"]) {
  for (const folder of ["extras", "reference"]) {
    for (const suffix of [".html", "/index.html"]) {
      const redirect = load(read(folder + "/tailors-" + view + suffix))
      assert.equal(redirect("link[rel=canonical]").attr("href"), urlFor("quarters/tailors/"))
      assert.equal(redirect("a").attr("href"), base + "quarters/tailors/")
    }
  }
}
// Authors can add subheadings on both normal and nested Framework pages.
const sample = frameworkPages({
  file: framework,
  markdown: "## Adjacencies & Transactions\n\n### Adjacencies\n\nText.\n\n### Transactions\n\nMore.\n\n" +
    "## Stage 2-4: Quarters\n\n## Stage 2 – Intermediary goods building\n\n### Inputs\n\n#### Costs\n",
})
assert.deepEqual(sample.map(p => p.file), [framework, framework + "/transactions", framework + "/quarters", framework + "/stage-2"])
assert.match(sample[1].markdown, /### Adjacencies[\s\S]*### Transactions/)
assert.equal(sample[3].parent, framework + "/quarters")
assert.match(sample[3].markdown, /### Inputs\n\n#### Costs/)
const children = pages.filter((p) => p.id.startsWith(framework + "/"))
assert.deepEqual(
  children.map((p) => p.key),
  [
    "transactions",
    "materials-extraction",
    "quarters",
    "stage-2",
    "stage-3",
    "stage-4",
    "services",
    "social-classes",
  ],
)
for (const key of ["transactions", "social-classes"]) {
  for (const suffix of [".html", "/index.html"])
    assert.equal(
      load(read("design/" + key + suffix))("a").attr("href"),
      base + framework + "/" + key + "/",
    )
}
for (const suffix of [".html", "/index.html"]) {
  const page = load(read(framework + "/gameplay-design" + suffix))
  assert.equal(page("link[rel=canonical]").attr("href"), urlFor(framework + "/transactions/"))
}
assert.deepEqual(
  children.filter((p) => p.parent === framework + "/quarters").map((p) => p.key),
  ["stage-2", "stage-3", "stage-4"],
)
for (const [key, title] of Object.entries({
  transactions: "Adjacencies & Transactions",
  "materials-extraction": "Stage 1: Materials extraction",
  quarters: "Stages 2–4: Quarters",
  services: "Stage 5: Services",
})) {
  const page = children.find((p) => p.key === key)
  assert.equal(page.title, title)
  assert.equal(page.navTitle ?? page.title, title)
}
const transactionText = children.find((p) => p.key === "transactions").text
for (const term of ["Seller", "Buyer", "Customer", "Supply", "Demand", "Payment"])
  assert(transactionText.includes(term))
assert(!transactionText.includes("[!TIP]"))
const transactions = load(read(framework + "/transactions/index.html"))
const ruivo = transactions('.good-to-know a[href*="3429735059"]')
assert.equal(ruivo.attr("target"), "_blank")
assert(ruivo.attr("rel").includes("noopener"))
const paymentNote = transactions('.reference .good-to-know.stat-box[role="note"]').filter((_, el) =>
  transactions(el).text().includes("Taxes & Politics"),
)
assert.equal(paymentNote.length, 1)
assert(paymentNote.find("p").length)
const icons = load(read("404.html"))("link[rel=icon]")
const tabIcons = icons.toArray().map((el) => el.attribs.href)
assert.equal(icons.filter('[type="image/png"][sizes="32x32"]').length, 1)
assert.equal(icons.filter('[type="image/svg+xml"][sizes="any"]').length, 1)
for (const file of fs.readdirSync("dist", { recursive: true })) {
  if (!file.endsWith(".html")) continue
  const head = load(read(file).slice(0, 2048))
  assert.deepEqual(
    head("link[rel=icon]")
      .toArray()
      .map((el) => el.attribs.href),
    tabIcons,
    file,
  )
}
const diagrams = new Set()
for (const path of [...pages.map((p) => p.url.slice(base.length)), "extras/"]) {
  const file = path + "index.html"
  const $ = load(read(file))
  assert.equal($('a[href^="' + base + 'Extras/"]').length, 0, file)
  assert.equal($("h1").length, 1, file)
  assert.equal($(".brand img").attr("src"), base + "images/supply-chains.svg")
  assert.deepEqual(
    $("link[rel=icon]")
      .toArray()
      .map((el) => el.attribs.href),
    tabIcons,
  )
  assert(!tabIcons.includes($(".brand img").attr("src")))
  assert.equal($("#theme .sun,#theme .moon").length, 2)
  assert.equal($(".page-heading h1").length, 1, file)
  assert.equal($('.tabs:not(.quarter-views) a[href="#top"]').length, 0, file)
  const sectionBar = $(".page-heading nav.tabs")
  if (sectionBar.length) assert(sectionBar.find("a").length > 1, file)
  if (path.startsWith("quarters/")) {
    const id = path.split("/")[1]
    const jobs = $(".schematic .job-name")
    assert.equal(jobs.length, { bakers: 5, tailors: 6, apothecaries: 3 }[id], file)
    assert.equal($("dialog[data-service]").length, jobs.length, file)
    for (const job of jobs.toArray()) {
      const images = $(job).find(".service-pair image")
      assert.equal(images.length, 2, file)
      assert.match(images.first().attr("href"), /CSC_ServiceMedallion.*\.webp$/)
      const icon = images.last().attr("href")
      const key = $(job).find(".service-pair").attr("data-service")
      const card = $(`dialog#card-service-${key}[data-service="${key}"]`)
      assert.equal(card.length, 1, icon)
      assert.equal(card.find("h2").text(), $(job).text())
      assert.equal(card.find(".portrait .job-icon").attr("src"), icon)
      const unlock = card.find(".stat-group").first().find(".item")
      const research = unlock.find("img")
      assert.equal(research.length, 1, key)
      const ticket = $('.schematic figure image[href="' + research.attr("src") + '"]').parent()
      assert.equal(ticket.length, 1, key)
      assert.equal(ticket.find(".civic-name").toArray().map(el => $(el).text()).join(" "), unlock.text().trim(), key)
      assert.equal(research.attr("data-grand-eras"), ticket.find("image").attr("data-grand-eras"), key)
      assert($(`.service-list a[href="#card-service-${key}"] img[src="${icon}"]`).length, icon)
      assert.deepEqual(
        card
          .find(".chapter h3")
          .toArray()
          .map((h) => $(h).text()),
        ["Description", "Supply Chains", "Historical Context"],
      )
      assert(card.find(".chapter").first().text().includes($(job).text()))
      assert(card.find(".chapter").eq(1).find("p").length >= 2)
      assert(card.find(".chapter").last().find("p").text().length > 0)
      assert(card.find(".facts a.item").length >= 2)
      assert.equal(card.find(".transactions").length, 0)
    }
    for (const [resource, label] of [
      ["SHEEP", "Wool (Sheep)"],
      ["CATTLE", "Dairy (Cattle)"],
      ["WINE", "Grapes (Wine)"],
    ]) {
      const item = $(`.schematic [data-resource="${resource}"]`)
      if (!item.length) continue
      assert(item.attr("aria-label").startsWith(label), label)
      assert($("#card-quarter .facts").text().includes(label), label)
      assert($(".quarter-materials").text().includes(label), label)
    }
  }
  if (path === "") {
    const photo = $(".reference figure.inline-image > a > img").first()
    assert.equal(photo.attr("src"), base + "illustrations/tailors-plaza.webp")
    assert(photo.attr("alt").trim() && +photo.attr("width") > 0 && +photo.attr("height") > 0)
    assert(!fs.existsSync("dist/proposals"), "Retired proposals in the published site")
    for (const [industry, id] of Object.entries({
      Baking: "bakers",
      Textiles: "tailors",
      Medicine: "apothecaries",
    })) {
      assert.equal(
        $(".reference li a")
          .filter((_, el) => $(el).text() === industry)
          .attr("href"),
        base + "quarters/" + id + "/",
      )
    }
  }
  if (path === "design/user-interface/" || path === "design/gameplay-integrations/") {
    assert.deepEqual(
      $(".tabs a")
        .toArray()
        .map((el) => $(el).text().trim()),
      ["Standard game", "Mods"],
    )
  }
  if (path === "design/gameplay-integrations/") {
    const art = $(".reference img[src*='/images/integrations/']")
    assert.equal(new Set(art.toArray().map((el) => el.attribs.src)).size, 22)
    assert.equal($(".pantheons > li > img").length, 3)
    for (const { key, quarterName } of Object.values(designs)) {
      const card = $('.pantheons img[src$="/pantheon-' + key + '.webp"]').parent()
      assert.equal(card.find("a").text(), quarterName + " materials")
      assert.equal(card.find("a").attr("href"), base + "design/materials/#" + key)
      assert.equal(catalogue(".quarter-materials h2#" + key).length, 1)
    }
    assert.equal($(".great-people > li > img").length, 12)
    assert.equal($(".great-people .read-person").length, 12)
    assert.equal($("dialog[data-person]").length, 12)
    for (const button of $(".read-person").toArray()) {
      const card = $("#" + button.attribs["aria-controls"])
      const row = $(button).closest("li")
      assert.equal(card.find(".card-title h2").text(), row.find("strong").first().text())
      assert.equal(card.find(".portrait img").attr("src"), row.children("img").attr("src"))
      const district = row.find("strong").eq(1).text()
      const destination = card.find(".facts .stat-group")
      assert.equal(destination.length, district ? 1 : 0)
      if (district) {
        assert.equal(destination.find("h4").text(), "Destination")
        assert(destination.find(".item").text().trim().startsWith(district))
        assert.equal(destination.find("img").length, 1)
        assert.doesNotMatch(card.find(".chapters").text(), /(?:Activate|Retire) in an? /)
      }
      assert.equal(card.find(".chapter").last().find("p").length, 2)
      assert(card.find(".chapter h3").toArray().some(el => $(el).text() === "Supply Chains"))
    }
    assert.equal($("dialog[data-person] .facts h4").length, 8)
    const condition = $("#card-kilic-ali .facts .item small").text().trim()
    assert(condition && $('.great-people [aria-controls="card-kilic-ali"]').closest("li").text().includes(condition))
    assert.match($("#card-kilic-ali .chapter").first().text(), /\bCaravel\b/)
    assert.match($("#card-sforza .chapter").first().text(), /\bMedic\b/)
    assert.equal($("dialog[data-person] .works a[aria-controls=image-viewer]").length, 6)
    assert.equal($(".moment > a > img[alt]").length, 7)
  }
  if (path === "design/materials/") {
    const counts = Object.values(designs).flatMap(({ cells }) => cells.map((items) => items.length))
    const quarters = Object.keys(designs)
    assert.deepEqual(
      $(".quarter-materials h2")
        .toArray()
        .map((el) => el.attribs.id),
      quarters,
    )
    assert.equal($(".quarter-materials .family").length, quarters.length * 2)
    assert.deepEqual(
      $(".selection")
        .toArray()
        .map((el) => $(el).find(".artwork:has(img)").length),
      counts,
    )
    const linked = $(".materials-book small a")
      .toArray()
      .map((el) => $(el).text())
    assert.deepEqual(
      new Set(
        $(".materials-book dl dt")
          .toArray()
          .map((el) => $(el).text()),
      ),
      new Set(linked),
    )
  }
  assert.equal($('img[src*="CSC_TextIcons_"]').length, 0)
  assert.equal($("link[rel=canonical]").attr("href"), urlFor(path))
  assert(!/\{\{\w+\}\}|\[\[/.test($("article").text()), file + " has unresolved Markdown")
  const illustrations = $(".reference figure.inline-image, .building-card .game-shots figure")
  assert.equal($("#image-viewer").length, illustrations.length || $("#schematic").length ? 1 : 0, file)
  for (const figure of illustrations.toArray()) {
    const link = $(figure).children('a[aria-controls="image-viewer"][aria-haspopup="dialog"]')
    assert.equal(link.length, 1, file)
    if (link.attr("data-caption")) {
      assert.match(link.attr("href"), /screenshots\/[a-z0-9-]+\.webp$/)
      assert.equal(link.children("img").attr("loading"), "lazy")
      assert.notEqual(link.attr("href"), link.children("img").attr("src"))
    } else assert.equal(link.attr("href"), link.children("img").attr("src"), file)
  }
  checkLinks($, file)
  assert.equal($("aside nav > details[open] > summary").length, 3)
  const extras = $("aside nav[aria-label=Extras] a")
  assert.deepEqual(
    extras.toArray().map((el) => el.attribs.href),
    [base + "extras/glossary/"],
  )
  const links = JSON.parse($(".schematic figure svg").attr("data-graph") || "null")
  const connections = (id, opts) => related(links, id, opts)
  if (path === "quarters/tailors/") {
    const buildings = [
      "workshop",
      "tailor",
      "fashion",
      "lighthouse",
      "temple",
      "market",
      "amphitheater",
      "bolshoi",
      "broadway",
      "sydney",
    ]
    assert.equal($("dialog[data-building]").length, buildings.length + 1)
    assert.deepEqual(
      $(".layers input:checked")
        .toArray()
        .map((el) => el.attribs.name),
      ["transactions", "adjacencies", "yields"],
    )
    for (const [selector, layer] of [
      [".value", ".yield-layer"],
      [".band", ".adjacency-layer"],
      [".line.sale, .line.trade, .line.mode", ".transaction-layer"],
    ]) {
      for (const el of $(".schematic figure").find(selector).toArray())
        assert($(el).closest(layer).length)
    }
    assert.equal($(".adjacency-layer .sale, .yield-layer .band").length, 0)
    assert(!connections("quarter", { adjacencies: false }).has("hub"))
    assert(!connections("tailor", { yields: false }).has("specialists"))
    assert(connections("tailor", { adjacencies: false, yields: false }).has("market"))
    const noSales = { transactions: false }
    assert(!connections("tailor", noSales).has("market"))
    assert(!connections("fashion", noSales).has("fashionSale"))
    assert(connections("fashion", noSales).has("stage"))
    assert(connections("quarter", noSales).has("hub"))
    assert.equal($(".transaction-layer .line.service, .transaction-layer .band").length, 0)
    assert.equal(
      $("dialog[data-building] .card-title + .card-scroll > .card-page").length,
      buildings.length + 1,
    )
    const quarter = $("#card-quarter")
    assert.deepEqual(
      quarter
        .find(".chapter h3")
        .toArray()
        .map((el) => $(el).text()),
      ["Description", "Hints", "Historical Context"],
    )
    const description = quarter.find(".chapter").first()
    assert.equal(description.find("li").length, 7)
    assert.match(description.text(), /City Lights/)
    assert.match(quarter.find(".chapter").eq(1).text(), /district slot/)
    assert.match(quarter.text(), /Craftsmanship/)
    assert(!/\[ICON_|\[NEWLINE\]|\{LOC_|\{\{|undefined/.test(quarter.text()))
    for (const img of quarter.find("img").toArray()) {
      const src = $(img).attr("src")
      assert(fs.existsSync("dist/" + src.slice(base.length)), src)
    }
    for (const maker of ["workshop", "tailor", "fashion"]) {
      assert(quarter.find('a[href="#card-' + maker + '"]').length)
      assert($("#card-" + maker).find('a[href="#card-quarter"] img').length)
    }
    for (const id of buildings) {
      assert.equal($(`.schematic [data-part="${id}"]`).length, 1)
      assert.equal($(`#card-${id}[data-building="${id}"] #name-${id}`).length, 1)
      const card = $("#card-" + id)
      assert(card.find(".exchange[data-partner]").length)
      assert.equal(card.find(".transactions h3").text(), "Transaction Ledger")
      assert(card.find(".card-page").children().not(".game-shots").last().is(".transactions"))
      assert.equal(
        card.find(".facts .portrait img").attr("src"),
        base + "images/tailors/portraits/" + id + ".webp",
      )
      assert.equal(card.find(".card-page + .compass").length, 1)
      assert(card.find(".transactions a img").length)
      const heads = card
        .find(".chapter h3")
        .toArray()
        .map((el) => $(el).text())
      const producer = ["workshop", "tailor", "fashion"].includes(id)
      assert.deepEqual(heads, [
        "Description",
        ...(id === "market" ? [] : ["Services"]),
        "Supply Chains",
        ...(producer ? ["Historical Context"] : []),
      ])
      if (id !== "market") {
        const chapter = card.find(".chapter").eq(1)
        assert(/^At .+:$/.test(chapter.find("p").text()))
        assert.equal(chapter.find("li").length, id === "fashion" ? 4 : 1)
        assert.equal(chapter.find("li .job-icon").length, chapter.find("li").length)
        assert(!card.find(".chapter").first().text().includes(" service"))
      }
      assert(card.find(".chapter li").length > 0 && card.find(".chapter p").length > 0)
      assert(!/\[ICON_|\[NEWLINE\]|\{LOC_|\{\{|undefined/.test(card.text()))
      for (const img of card.find("img").toArray()) {
        const src = $(img).attr("src")
        assert(fs.existsSync("dist/" + src.slice(base.length)), src)
      }
    }
    assert.equal($("aside nav > details[open] > summary").length, 3)
    for (const [id, rules] of [
      ["workshop", "first"],
      ["tailor", "second"],
      ["fashion", "third"],
    ]) {
      const count = tailorsDesign.rules[rules].reduce(
        (n, r) => n + 1 + (r.children?.length ?? 0),
        0,
      )
      const card = $("#card-" + id)
      const workshop = id === "workshop"
      assert.equal(
        card.find(".chapter li").length,
        count - (workshop ? 3 : 6) - (id === "fashion" ? 1 : 0),
      )
      assert(
        !/Unlocks at |Requires a Textile Workshop|Maintenance cost|Costs \d+|Citizen slot, and |Amenity in (the city|all cities)/.test(
          card.find(".chapter").first().text(),
        ),
      )
      assert.deepEqual(
        card
          .find(".facts h3")
          .toArray()
          .map((el) => $(el).text()),
        [...(workshop ? [] : ["Traits"]), "Requirements", "Local Supply"],
      )
      assert.equal(card.find(".facts li").length, workshop ? 0 : 2)
      assert.equal(card.find(".prereqs .item").length, workshop ? 2 : 3)
      assert.equal(card.find(".costs h4").length, 3)
      const values = card
        .find(".costs .yield-token")
        .toArray()
        .map((el) => Number($(el).text()))
      assert.deepEqual(
        values,
        { workshop: [80, 320, 2], tailor: [160, 640, 2], fashion: [250, 1000, 3] }[id],
      )
      assert.equal(
        card.find(".prereqs .item").eq(1).text().trim(),
        { workshop: "Construction", tailor: "Guilds", fashion: "Humanism" }[id],
      )
    }
    assert.equal($(".schematic .job-name").length, 6)
    const shared = $(".schematic [data-part=wonderUnlock]")
    assert.equal(shared.find(".yield-bridge").length, 1)
    assert.deepEqual(
      shared
        .find(".value")
        .toArray()
        .map((el) => $(el).text()),
      ["+2", "+1"],
    )
    assert.equal(shared.find('image[href$="/tourism.webp"], image[href$="/artist.webp"]').length, 2)
    for (const id of ["bolshoi", "broadway", "sydney"]) {
      const wonder = $('.schematic [data-part="' + id + '"]')
      const service = wonder.find(".job-name")
      assert.equal(service.length, 1)
      assert.equal(wonder.find(".yield-layer").length, 0)
      assert(connections(id).has("wonderUnlock"))
      assert(connections("wonderUnlock").has(id))
    }
    assert.equal($(".schematic .civic-name").length, 5)
    assert.equal($("#card-fashion .job-icon").length, 4)
    assert.equal($("#card-fashion [data-partner~=amphitheater][data-partner~=sydney]").length, 1)
    assert.equal($("#card-market .job-icon").length, 0)
    assert.equal(
      $(
        ".schematic [data-part=quarter] .quarter-fill, .schematic [data-part=quarter] .quarter-edge",
      ).length,
      2,
    )
    const parts = new Set(
      $(".schematic [data-part]")
        .toArray()
        .map((el) => el.attribs["data-part"]),
    )
    for (const id of parts) {
      const linked = connections(id)
      assert(linked.has(id), "No hover relationship for " + id)
      for (const target of linked) assert(parts.has(target), id + " points at missing " + target)
    }
    assert.equal(
      $(".schematic figure .value, .schematic figure .line, .schematic figure .band").filter(
        (_, el) => !$(el).closest("[data-part]").length,
      ).length,
      0,
    )
    for (const [source, include, exclude] of [
      ["hub", "quarter", "market"],
      ["market", "marketSale", "quarter"],
      ["tailor", "tailorWorkers", "fashionWorkers"],
      ["fashion", "fashionTrade", "tailorTrade"],
      ["market", "marketSale", "hubBonus"],
      ["hub", "hubBonus", "marketSale"],
      ["opera", "stage", "sacristan"],
      ["sydney", "fashionSale", "bolshoiSale"],
      ["broadway", "lowerStem", "stage"],
      ["workshop", "dock", "templeSale"],
    ]) {
      assert(connections(source).has(include), source + " should highlight " + include)
      assert(!connections(source).has(exclude), source + " should dim " + exclude)
    }
    assert.equal($(".folio-heading svg,.schematic .outer").length, 0)
    assert.equal($('.schematic [data-part=river] image[href$="/river.webp"]').length, 1)
    assert(fs.existsSync("dist/images/icons/river.webp"))
    for (const [part, group] of [
      ["base", "base"],
      ["special", "specialty"],
    ]) {
      const panel = $('.schematic [data-part="' + part + '"]')
      const materials = tailorsDesign.materials[group]
      assert.equal(panel.find("[data-resource]").length, materials.length)
      for (const [id, name, mod, animal] of materials) {
        const resource = panel.find('[data-resource="' + id + '"]')
        assert(resource.attr("aria-label").startsWith(name))
        assert.equal(resource.find("text").text(), animal ? "*" : "")
        const file = resource.find("image").attr("href")
        const key = id === "GOLD" ? "resource-gold" : id.toLowerCase()
        assert.equal(file, base + "images/icons/" + key + ".webp")
        assert(fs.existsSync("dist/" + file.slice(base.length)))
      }
    }
    assert.equal($(".schematic .panel.policy").length, 3)
    for (const k of [
      "workshop",
      "tailor",
      "fashion",
      "lighthouse",
      "market",
      "temple",
      "amphitheater",
      "bolshoi",
      "broadway",
      "sydney",
      "naval",
      "divine",
      "opera",
      "trader",
    ]) {
      assert($(`.schematic image[href$="/${k}.webp"]`).length, "Missing schematic art for " + k)
    }
  }
  const id = path.split("/")[1]
  if (designs[id]) {
    for (const img of $('img[src*="/portraits/"]').toArray()) {
      assert.equal($(img).attr("loading"), "lazy", $(img).attr("src"))
    }
    const design = designs[id]
    const bullets = (r) =>
      typeof r === "string" ? [r] : r.paragraph ? [] : [r.text, ...r.children.flatMap(bullets)]
    const source = fs.readFileSync("../../design/quarters/" + id + ".md", "utf8").replace(/\r/g, "")
    checkQuarter(model(id), source)
    if (id === "tailors") {
      const altered = source.replace(/every \d+ Citizens/, "every 99999 Citizens")
      assert.throws(() => checkQuarter(model(id), altered), /differs from contract/)
    }
    const rules = [...source.matchAll(/^\s*\* (.+)$/gm)].map((m) => m[1].trim())
    assert.deepEqual(
      Object.values(design.rules)
        .flat()
        .flatMap(bullets)
        .map((s) => s.replace(/\{\{\w+\}\} /g, "")),
      rules,
    )
    const sections = $(".reference > .rule-section")
    assert.equal(sections.length, 4)
    for (const [i, section] of sections.toArray().entries()) {
      const panel = $(section).find(".rule-facts > .stat-box")
      const portraits = panel.prev(".portraits").find(".portrait img")
      assert.equal(portraits.length, id === "bakers" && i === 1 ? 2 : 1)
      for (const img of portraits.toArray()) {
        const src = $(img).attr("src")
        const key = src.split("/").pop().split(".")[0]
        assert.equal($("#card-" + key + " .portrait img").attr("src"), src)
      }
      assert.equal(panel.find("h3").text(), "Traits")
      assert.equal(panel.find("dt").length, i === 1 && id !== "bakers" ? 3 : 4)
      assert.equal(panel.find("dt").last().text(), "Maintenance cost")
      if (i >= 2) {
        assert.equal(panel.find(".prerequisite dt").text(), "Required building")
        const required = {
          bakers: ["Water Mill", "Wind Mill"],
          tailors: ["Textile Workshop"],
          apothecaries: ["Herbalist"],
        }[id]
        assert.deepEqual(
          panel
            .find(".prerequisite dd span")
            .toArray()
            .map((el) => $(el).text()),
          required,
        )
        assert.equal(panel.find(".prerequisite img").length, required.length)
      }
      const normal = $(section).find(".rule-text > ul > li")
      assert(normal.length > 0)
      if (i === 0) {
        const costNote = $("#card-quarter .costs small")
        const construction = costNote.text().trim().replace(/\s+/g, " ")
        assert.match(construction, /technologies and civics.*60 to 150 Production on Standard speed.*Gold and Faith/)
        assert.equal(panel.children("small").text().trim().replace(/\s+/g, " "), construction)
        for (const note of [costNote, panel.children("small")])
          assert.equal(note.find('img[src$="/icons/production.webp"]').length, 1)
        continue
      }
      const services = $(section).find(".rule-services")
      assert.equal(services.length, 1)
      assert.match(services.children("p").text(), /^At .+:$/)
      assert(!normal.toArray().some((el) => $(el).text().trimStart().startsWith("At ")))
      assert.match(normal.last().text(), /incoming trade route/)
      if (i === 1) assert.match(normal.last().text(), /Wholesale Trade/)
      const list = services.find(".service-list")
      const card = $(".building-card .service-list").filter((_, el) => $(el).text() === list.text())
      assert(card.length > 0, "Missing matching card for " + id + " stage " + (i + 1))
      assert.equal(list.find("li").length, list.find("img.job-icon").length)
      assert.deepEqual(
        list
          .find("img")
          .toArray()
          .map((el) => el.attribs.src),
        card
          .first()
          .find("img")
          .toArray()
          .map((el) => el.attribs.src),
      )
    }
    assert.equal(
      $(".reference > ul li,.rule-section li,.rule-section dt,.rule-services:has(li + li) > p")
        .length,
      rules.length,
    )
    const group = catalogue("#" + id).closest(".quarter-materials")
    assert.equal($(".quarter-materials").length, 1)
    assert.equal($(".reference table,.resource-key").length, 0)
    assert.equal($(".quarter-materials .selection").length, 4)
    assert.equal($(".quarter-materials .groups").text(), group.find(".groups").text())
    assert.deepEqual(
      $(".quarter-materials img")
        .toArray()
        .map((el) => el.attribs.src),
      group
        .find(".groups img")
        .toArray()
        .map((el) => el.attribs.src),
    )
    for (const a of $(".quarter-materials small a").toArray()) {
      assert.equal(a.attribs.href, base + "design/materials/#source-" + $(a).text())
      assert.equal(catalogue("#source-" + $(a).text()).length, 1)
    }
    assert.equal($(".schematic figure svg").attr("viewBox"), "0 0 2318 1725")
    assert.equal(
      $(".schematic [data-resource]").length,
      Object.values(design.materials).flat().length,
    )
    // Even the three-row Apothecaries' panel has room for 50-unit icons.
    for (const resource of $(".schematic [data-resource]").toArray()) {
      assert(
        Number($(resource).find("image").attr("width")) >= 50,
        $(resource).attr("data-resource"),
      )
    }
    assert.equal(
      $("dialog[data-building]").length,
      { tailors: 11, apothecaries: 8, bakers: 10 }[id],
    )
    assert.equal(
      $(".schematic figcaption .schematic-hint").text().trim(),
      "Hover to focus. Click for more details.",
    )
    assert.equal($(".schematic button").length, 0)
    assert.equal(
      $(".building-card .card-page > .facts:first-child + .chapters").length,
      $(".building-card").length,
    )
    const views = $(".quarter-views [role=tab]")
    assert.deepEqual(
      views.toArray().map((el) => $(el).text().trim()),
      ["Full text", "Schematic"],
    )
    assert.equal(views.first().attr("href"), "#full-text")
    assert.equal(views.first().attr("aria-selected"), "true")
    assert.equal(views.last().attr("href"), "#schematic")
    assert.equal(views.last().attr("aria-selected"), "false")
    for (const view of views.toArray())
      assert.equal($($(view).attr("href")).attr("aria-labelledby"), $(view).attr("id"))
    const book = $("#full-text > .materials-book")
    assert.equal(book.prev().attr("id"), "1-materials")
    assert(book.prev().prev().is(".rule-section"))
    assert.equal(book.find(".family > h3").length, 2)
    const exchanges = book.next("ul").children("li")
    assert.equal(exchanges.length, 2)
    assert.match(exchanges.first().text(), /Base Materials improvements/)
    assert.match(exchanges.last().text(), /Specialty Materials improvements/)
    assert.equal($(".page-heading .layers").length, 0)
    assert.equal($("#schematic figcaption .layers input:checked").length, 3)
    assert.equal($('#schematic .layers input[name="grand-eras"]:not(:checked)').length, 1)
    // Test the published markup independently of the compatibility table parser.
    // These are the changed building and Service unlocks in ModSupport_6T.sql.
    const [buildings, jobs] = {
      bakers: [{ bakery: "Merchant Leagues" }, { Conservation: ["grounds", "ride", "hort"] }],
      tailors: [{ tailor: "Estates" }, { Patronage: ["sacristan"] }],
      apothecaries: [
        { herbalist: "Calendar", apothecary: "Monasticism", alchemist: "Alchemy" },
        { Consecration: ["bearer"], "Metal Casting": ["surgeon"], Medicine: ["pharmacologist"] },
      ],
    }[id]
    for (const [building, name] of Object.entries(buildings)) {
      const req = $("#card-" + building + " .prereqs")
      assert.equal(req.find("span[data-grand-eras]").attr("data-grand-eras"), name)
      assert.equal($("#full-text dd[data-grand-eras='" + name + "']").length, 1)
      if (building === "alchemist")
        assert.equal(req.find("h4[data-grand-eras]").attr("data-grand-eras"), "Technology")
    }
    for (const [name, badges] of Object.entries(jobs)) {
      const selector = '[data-grand-eras="' + name + '"]'
      assert.equal($(".schematic .civic-name" + selector).length, 1)
      assert.equal($("#full-text .rule-services " + selector).length, 1)
      assert.equal($("dialog[data-building] .chapter " + selector).length, badges.length + 1)
      for (const badge of badges) {
        const card = $("#card-service-" + badge)
        assert.equal(card.find(".facts " + selector).length, 1)
        assert.equal(card.find(".chapter " + selector).length, 1)
      }
    }
    for (const name of [...Object.values(buildings), ...Object.keys(jobs)]) {
      const art = base + "images/grand-eras/" + name.replaceAll(" ", "-") + ".webp"
      const tag = name in jobs ? ".schematic image" : ".prereqs img"
      assert.equal($(tag + '[data-grand-eras="' + art + '"]').length, 1)
      assert(fs.existsSync("dist/" + art.slice(base.length)), art)
    }
    assert.equal($(".schematic :is(.producer-name, .building-row) circle").length, 0)
    assert.equal(
      $(".schematic .producer-name image, .mill-panel .building-row image").length,
      id === "bakers" ? 4 : 3,
    )
    assert.equal(
      $(".schematic .building-row").length,
      { tailors: 7, bakers: 7, apothecaries: 4 }[id],
    )
    assert(!$(".schematic [data-resource] text").text().replaceAll("*", ""))
    for (const [selector, layer] of [
      [".value", ".yield-layer"],
      [".band", ".adjacency-layer"],
      [".line.sale, .line.trade, .line.mode", ".transaction-layer"],
    ]) {
      for (const el of $(".schematic figure").find(selector).toArray()) {
        assert($(el).closest(layer).length)
        assert($(el).closest("[data-part]").length)
      }
    }
    const parts = new Set(
      $(".schematic [data-part]")
        .toArray()
        .map((el) => el.attribs["data-part"]),
    )
    for (const key of parts) {
      const keep = connections(key)
      assert(keep.has(key), "Missing hover relationship for " + key)
      for (const other of keep) assert(parts.has(other), key + " points at missing " + other)
    }
    const materialRows = $('.exchange[data-partner="base"], .exchange[data-partner="special"]')
    assert.equal(materialRows.length, id === "bakers" ? 3 : 2)
    assert.equal($(".multiplier").length, materialRows.length)
    for (const row of materialRows.toArray()) {
      const note = $(row).children(".multiplier")
      assert.match(note.text(), /Industry ×2.*Corporation ×3/s)
      assert.equal(note.find("img").length, 2)
    }
    // Verify placement and the editor's chosen order, including the independent
    // combined Mills article and the two individual Mill cards.
    function checkGallery(group, key) {
      const name = id + "/" + key
      const items = galleries[name] ?? []
      assert.equal(group.length, items.length ? 1 : 0, name)
      if (!items.length) return
      assert.equal(group.attr("data-gallery"), name)
      const expected = items.map(item => {
        const photo = typeof item === "string" ? item : item.id
        return base + "screenshots/" + photo + ".webp"
      })
      assert.deepEqual(group.find("a").toArray().map(a => $(a).attr("href")), expected, name)
    }
    const automatic = '.game-shots[data-gallery*="/"]'
    checkGallery($("#full-text").children().first().filter(automatic), "quarter")
    const stages = $("#full-text > .rule-section").slice(1)
    for (const { key, i } of model(id).makers)
      checkGallery(stages.eq(i).next(automatic), key)
    for (const el of $(".building-card").toArray()) {
      const building = $(el).attr("data-building")
      const key = $(el).attr("id")
      checkGallery($(el).find(".card-page > .game-shots"), key.slice("card-".length))
      if (building) assert(parts.has(building), building)
      assert(!/\[ICON_|\[NEWLINE\]|\{LOC_|\{\{|undefined|NaN/.test($(el).text()), key)
      if (building && building !== "quarter")
        assert($(el).find(".transactions .exchange[data-partner]").length, key)
      for (const a of $(el).find("a").toArray()) {
        if ($(a).closest(".game-shots").length) continue // Validated with the article photos.
        const href = $(a).attr("href")
        assert(
          href.startsWith("#card-") && href !== "#" + key && $(href).is("dialog.building-card"),
          href,
        )
      }
    }
    const wholesale = $(".schematic [data-part=wholesaleTrade]")
    assert.equal(wholesale.find(".line.trade").length, 1)
    assert.equal(wholesale.find(".value").length, 3)
    assert(connections("routes").has("wholesaleTrade"))
    if (id === "bakers") {
      assert(connections("water").has("river") && !connections("wind").has("river"))
      for (const key of ["water", "wind"]) assert(connections(key).has("wholesaleTrade"))
      assert(!connections("store").has("wholesaleTrade"))
      assert(!connections("bakery").has("wholesaleTrade"))
      for (const key of ["zoo", "wheel", "conservatory"]) {
        const branch = connections(key)
        assert(branch.has("urban") && branch.has("cafeSale"))
        assert.equal(branch.has("hort"), key === "conservatory")
        assert.equal(branch.has("leisureUnlock"), key !== "conservatory")
      }
      const shared = $(".schematic [data-part=leisureUnlock]")
      assert.equal(shared.find(".yield-bridge").length, 1)
      assert.deepEqual(
        shared
          .find(".value")
          .toArray()
          .map((el) => $(el).text()),
        ["+2", "+1", "+1"],
      )
      for (const key of ["tourism", "engineer", "citizen"])
        assert.equal(shared.find(`image[href$="/${key}.webp"]`).length, 1)
      for (const service of ["grounds", "ride"]) {
        const job = $('.schematic [data-part="' + service + '"]')
        assert.equal(job.find(".rule + .job-name").length, 1)
        assert.equal(job.find(".yield-layer").length, 0)
        assert(connections(service).has("leisureUnlock"))
        assert(connections("leisureUnlock").has(service))
      }
      const hort = $(".schematic [data-part=hort]")
      assert.match(hort.find("path.service").last().attr("d"), /^M2121 \d+V\d+Q.+H\d+$/)
      assert.match(hort.find(".job-name > g").attr("transform"), /^translate\(2121 /)
      assert.equal(hort.find('image[href$="/artist.webp"]').length, 1)
      assert.equal(
        $(".schematic [data-part=conservatorySale] .line.sale").attr("d"),
        "M1717 915V1515",
      )
      assert.equal(hort.find(".job-name").text(), "Horticulturist")
      assert.equal(hort.find(".value").length, 3)
      assert.equal($("#card-cafe .job-icon").length, 3)
      assert.equal($("#card-bakery .facts li").length, 1)
      assert.equal($("#card-bakery [data-partner='water wind']").length, 1)
      assert.equal($("#card-market .job-icon").length, 1)
    }
    if (id === "apothecaries") {
      const sale = $(".schematic [data-part=universitySale] .line.sale")
      assert.match(sale.attr("d"), /^M\d+ 681H\d+$/)
      const university = $(".schematic [data-part=university] image")
      assert.equal(Number(university.attr("y")) + Number(university.attr("height")) / 2, 681)
      assert.equal($("#card-shrine .transactions img[src$='/faith.webp']").length, 1)
      assert.equal($("#card-market .transactions img[src$='/science.webp']").length, 1)
      assert.equal($("#card-market .job-icon").length, 0)
    }
  }
  assert.deepEqual(
    $(".framework-nav li a")
      .toArray()
      .map((el) => el.attribs.href),
    children.map((p) => p.url),
  )
  assert.deepEqual(
    $(".framework-nav li > ul > li > a")
      .toArray()
      .map((el) => el.attribs.href),
    children.filter((p) => p.parent === framework + "/quarters").map((p) => p.url),
  )
  if (path.startsWith(framework + "/"))
    assert.equal(
      $(".framework-nav details[open] a[aria-current],.framework-nav > a[aria-current]").attr(
        "href",
      ),
      base + path,
    )
  if (path === "extras/glossary/") assert($("article p > strong").length >= 25)
  $("iframe").each((_, el) => {
    assert(path.startsWith(framework + "/"), "Unexpected diagram in " + file)
    const src = $(el).attr("src")
    assert.equal($(el).siblings("a,button,.controls").length, 0)
    const frame = src.slice(base.length) + "index.html"
    const diagram = load(read(frame))
    assert.equal(diagram("link[rel=stylesheet]").attr("href"), "../framework.css")
    assert.equal(diagram("dialog").length, 0)
    checkLinks(diagram, frame)
    assert(!diagrams.has(frame), "Duplicate schematic in " + file + ": " + src)
    diagrams.add(frame)
  })
}
for (const name of ["base", "specialty", "sales", "goods"])
  assert(fs.existsSync("dist/images/materials/" + name + ".webp"))
for (const draft of [
  "ai",
  "extras/ideas",
  "reference/ideas",
  ...["story", "map", "sales"].flatMap((view) => [
    "extras/tailors-" + view,
    "reference/tailors-" + view,
  ]),
  "quarters/blacksmiths",
  "quarters/stonemasons",
  "quarters/brewers",
  "quarters/goldsmiths",
  "quarters/carpenters",
]) {
  for (const file of [draft + "/index.html", draft + ".html"])
    assert(!fs.existsSync("dist/" + file), "Draft in build: " + file)
}
// The six diagrams can move independently between Framework chapters.
for (const suffix of ["", "-materials", "-intermediary", "-consumer", "-specialty", "-details"]) {
  const frame = "static/schematics/framework" + suffix + "/index.html"
  assert(diagrams.has(frame), "Missing Framework schematic: " + frame)
}
// Every neighboring resource gives adjacency, even before improvement.
// Losing just Silk must leave the Workshop and Tailor supplied.
const full = [2, 2, 2, 2, 2, 2]
const bareSilk = evaluate([2, 1, 2, 2, 2, 2])
assert.deepEqual(evaluate(full).services, [true, true, true])
assert.deepEqual(bareSilk.services, [true, true, false])
assert.deepEqual(evaluate([1, 2, 2, 2, 2, 2]).services, [false, false, false])
assert.equal(bareSilk.production, 2)
assert.equal(bareSilk.gold, 4)
assert.deepEqual(evaluate([2, 2, 1, 1, 1, 1]).services, [false, false, false])
for (const [citizens, consumer, specialty] of [
  [4, 0.4, 0],
  [5, 0.5, 1],
  [9, 0.9, 1],
  [10, 1, 2],
  [12, 1.2, 2],
]) {
  assert.equal(sale(citizens, false), consumer)
  assert.equal(sale(citizens, true), specialty)
}
console.log(
  "Verified",
  pages.length,
  "articles, Extras, search, RSS, sitemap, local links and",
  diagrams.size,
  "Framework diagrams plus 3 Quarter schematics.",
)
