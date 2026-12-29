import assert from "node:assert/strict"
import fs from "node:fs"
import { load } from "cheerio"
import { base, site } from "./settings.mjs"
import { pages, tailorsDesign } from "./src/content.mjs"
import { evaluate } from "./src/tailors/map.js"
import { sale } from "./src/tailors/shared.js"
import { connections } from "./src/tailors/schematic-hover.js"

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
const diagrams = new Set()
for (const path of [...pages.map((p) => p.url.slice(base.length)), "Extras/"]) {
  const file = path + "index.html"
  const $ = load(read(file))
  assert.equal($("h1").length, 1, file)
  assert.equal($("link[rel=canonical]").attr("href"), urlFor(path))
  assert(!/\{\{\w+\}\}|\[\[/.test($("article").text()), file + " has unresolved Markdown")
  checkLinks($, file)
  if (/^Extras\/tailors-(atlas|ledger|cards)\/$/.test(path)) {
    // The full cast must be visible in the overview itself, outside the detail dialogs.
    for (const id of [
      "workshop",
      "tailor",
      "fashion",
      "routes",
      "base",
      "special",
      "lighthouse",
      "market",
      "temple",
      "amphitheater",
      "bolshoi",
      "broadway",
      "sydney",
      "dock",
      "sacristan",
      "manager",
      "dancer",
      "actor",
      "singer",
    ]) {
      assert($(`.board [data-topic="${id}"]`).length, file + " missing " + id)
      assert.equal($("#rule-" + id).length, 1, file + " missing rules for " + id)
    }
    assert.equal($(".view-head nav a").length, 3)
    assert.equal($(".deep a").length, 3)
  }
  if (path === "Extras/tailors-schematic/" || path === "Extras/tailors-civilopedia/") {
    assert.equal($("aside a[aria-current]").length, 1)
    assert.equal($(".schematic figure svg").attr("viewBox"), "0 0 2318 1725")
    assert.equal(
      $(
        ".schematic a,.schematic button,.schematic [tabindex],.schematic [role=button],.schematic script",
      ).length,
      0,
    )
    if (path === "Extras/tailors-civilopedia/") {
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
      assert.equal($("dialog.building-card").length, buildings.length + 1)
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
        $(".building-card .card-title + .card-scroll > .card-page").length,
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
      for (const link of $(".building-card a").toArray()) {
        const href = $(link).attr("href")
        assert(
          href.startsWith("#card-") &&
            $(href).is("dialog.building-card") &&
            !$(link).closest(href).length,
        )
      }
      for (const id of buildings) {
        assert.equal($(`.schematic [data-part="${id}"]`).length, 1)
        assert.equal($(`#card-${id}[data-building="${id}"] #name-${id}`).length, 1)
        const card = $("#card-" + id)
        assert(card.find(".exchange[data-partner]").length)
        assert.equal(card.find(".transactions h3").text(), "Transaction Ledger")
        assert.equal(card.find(".card-page > .transactions:last-child").length, 1)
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
      assert.equal($("aside nav details[open] > summary").length, 3)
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
      for (const id of ["bolshoi", "broadway", "sydney"]) {
        const wonder = $('.schematic [data-part="' + id + '"]')
        const service = wonder.find(".job-name")
        assert.equal(service.length, 1)
        assert.equal(service.nextAll(".yield-layer").length, 2)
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
      assert.equal($('.schematic [data-part=river] image[href$="/river.png"]').length, 1)
      assert(fs.existsSync("dist/images/tailors/river.png"))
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
          assert.equal(resource.find("text").text(), mod + (animal ? "*" : ""))
          const file = resource.find("image").attr("href")
          const key = id === "GOLD" ? "resource-gold" : id.toLowerCase()
          assert.equal(file, base + "images/tailors/" + key + ".png")
          assert(fs.existsSync("dist/" + file.slice(base.length)))
        }
      }
      assert.equal(
        $(".resource-key img").length,
        Object.values(tailorsDesign.materials).flat().length,
      )
      const original = load(read("Extras/tailors-schematic/index.html"))
      const marks = (doc) =>
        doc(
          ".schematic figure text, .schematic figure image, .schematic figure .line, .schematic figure .band",
        )
          .toArray()
          .filter(
            (el) =>
              !doc(el).closest("[data-part=base],[data-part=special]").length &&
              !doc(el).is("[data-part=river] > image"),
          )
          .map((el) => doc.html(el))
      assert.deepEqual(
        marks($),
        marks(original),
        "Civilopedia and schematic must share all exchanges and non-material labels and icons",
      )
    }
    if (path === "Extras/tailors-schematic/") assert.equal($(".building-card").length, 0)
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
      assert($(`.schematic image[href$="/${k}.png"]`).length, "Missing schematic art for " + k)
    }
  }
  if (path === "Extras/tailors-design/") {
    const panels = $("[data-panel]")
      .toArray()
      .map((el) => el.attribs["data-panel"])
    const aliases = {
      routes: "story-routes",
      base: "story-cultivate",
      special: "story-silk",
      workers: "quarter",
    }
    for (const el of $("[data-go]").toArray()) {
      const k = el.attribs["data-go"]
      assert(panels.includes(aliases[k] || k), "Missing guide view for " + k)
      const section = el.attribs["data-section"]
      if (section) assert.equal($("#" + section).length, 1)
    }
    assert.equal($("[data-panel=ledger] .deal").length, 13)
    assert.equal($("[data-panel=stories] .destination").length, 6)
    for (const key of ["lighthouse", "temple", "amphitheater", "bolshoi", "broadway", "sydney"]) {
      const story = $("[data-panel=story-" + key + "]")
      assert.equal(story.find("[data-scene=base]").length, tailorsDesign.materials.base.length)
      assert.equal(
        story.find("[data-scene=specialty]").length,
        ["lighthouse", "temple"].includes(key) ? 0 : tailorsDesign.materials.specialty.length,
      )
      assert.equal(
        story.find(".benefits [title='Citizen slot']").length,
        ["lighthouse", "temple", "amphitheater"].includes(key) ? 1 : 0,
      )
      assert(!story.text().includes("undefined"))
    }
    // The original schematic supplies the structured rules and game art. Detect
    // any drift between its rule set, the published Markdown and the reference tab.
    const bullets = (x) => (typeof x === "string" ? [x] : [x.text, ...x.children.flatMap(bullets)])
    const source = fs.readFileSync("../content/quarters/tailors.md", "utf8")
    const rules = [...source.matchAll(/^\s*\* (.+)$/gm)].map((m) => m[1].trim())
    assert.deepEqual(Object.values(tailorsDesign.rules).flat().flatMap(bullets), rules)
    assert.equal($("article li").length, rules.length)
  }
  const expected =
    path === "design/supply-chain-framework/" ? 6 : /^quarters\/.+\/$/.test(path) ? 1 : 0
  assert.equal($("iframe").length, expected, file)
  $("iframe").each((_, el) => {
    const src = $(el).attr("src")
    assert.equal($(el).siblings(".controls").find("a").attr("href"), src)
    const frame = src.slice(base.length) + "index.html"
    checkLinks(load(read(frame)), frame)
    diagrams.add(frame)
  })
}
for (const name of ["Base", "Spec", "Sales", "Goods"])
  assert(fs.existsSync("dist/images/CSC_TextIcons_" + name + ".png"))
for (const draft of [
  "ai",
  "Extras/ideas",
  "reference/ideas",
  "quarters/blacksmiths",
  "quarters/stonemasons",
  "quarters/brewers",
  "quarters/goldsmiths",
  "quarters/carpenters",
]) {
  for (const file of [draft + "/index.html", draft + ".html"])
    assert(!fs.existsSync("dist/" + file), "Draft in build: " + file)
}
assert.equal(diagrams.size, 9)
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
  "diagrams.",
)
