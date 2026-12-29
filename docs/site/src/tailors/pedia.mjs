import { readFileSync } from "node:fs"
import { DatabaseSync } from "node:sqlite"
import { tailorsDesign } from "../content.mjs"
import { art, list, inline, makers, buyers } from "./overview.mjs"

// Build only. Let the mod's localization SQL assemble the same customer
// chapters it creates in game, including the shared Market and wonder pages.
function englishText() {
  const db = new DatabaseSync(":memory:")
  try {
    db.exec(
      "CREATE TABLE LocalizedText(Language TEXT, Tag TEXT, Text TEXT, PRIMARY KEY(Language, Tag))",
    )
    for (const name of ["QUARTERS", "BAKERS", "TAILORS"]) {
      db.exec(readFileSync("../../Civ Supply Chains/Text/CSC_" + name + "_TEXT.sql", "utf8"))
    }
    const rows = db.prepare("SELECT Tag, Text FROM LocalizedText WHERE Language = 'en_US'").all()
    return new Map(rows.map((r) => [r.Tag, r.Text]))
  } finally {
    db.close()
  }
}
const english = englishText()
const tokens = {
  CSC_SPEC: "spec",
  CSC_BASE: "base",
  GreatArtist: "artist",
  GreatProphet: "prophet",
  GreatAdmiral: "admiral",
  Amenities: "amenity",
}

function resolve(tag) {
  const text = english.get(tag)
  if (!text) throw Error("Missing Civilopedia text for " + tag)
  return text
    .replace(/\{(LOC_\w+)\}/g, (_, key) => resolve(key))
    .replace(/\[ICON_(\w+)\]/g, (_, key) => "{{" + (tokens[key] || key.toLowerCase()) + "}}")
}

const pageIDs = {
  workshop: "CSC_TAILORS_TEXTILE_WORKSHOP",
  tailor: "CSC_TAILORS_TAILOR",
  fashion: "CSC_TAILORS_FASHION_HOUSE",
  lighthouse: "LIGHTHOUSE",
  market: "MARKET",
  temple: "TEMPLE",
  amphitheater: "AMPHITHEATER",
  bolshoi: "BOLSHOI_THEATRE",
  broadway: "BROADWAY",
  sydney: "SYDNEY_OPERA_HOUSE",
}

// The Pedia lists these separately in Traits and Requirements. Match only
// standalone facts, never Citizen slots or Amenities earned by an exchange.
function inSidebar(rule) {
  return (
    typeof rule === "string" &&
    /^(Unlocks at |Requires |Costs |Maintenance cost: |\+1 \{\{(?:citizen|amenity)\}\} )/.test(rule)
  )
}

const buildings = [...makers, ...buyers]
const customerEffects = {
  lighthouse: "2",
  market: "3_MARKET",
  temple: "3_TEMPLE",
  amphitheater: "4_AMPHITHEATER",
  bolshoi: "4_BOLSHOI",
  broadway: "4_BROADWAY",
  sydney: "4_SYDNEY",
}

// Match complete proper names in text only. Never link to the current page,
// or mistake "Tailors' Quarter" for the Tailor building.
function references(html, current) {
  for (const { key, title } of buildings) {
    if (key === current) continue
    const name = new RegExp("\\b" + title + "s?\\b(?!['’]\\s+Quarter)", "g")
    html = html.replace(name, (match) => '<a href="#card-' + key + '">' + match + "</a>")
  }
  return current === "quarter"
    ? html
    : html.replace(/\bTailors['’] Quarter\b/g, '<a href="#card-quarter">$&</a>')
}

function keepAmounts(html) {
  return html.replace(
    /(\+?\d+(?:\.\d+)?%?) (<img [^>]+>)/g,
    '<span class="amount-icon">$1 $2</span>',
  )
}

const [focus, unlock, cost, maintenance, ...adjacencies] = tailorsDesign.rules.quarter
export const quarterFacts = {
  focus: inline(focus.replace("Main yield focus: ", "")),
  civic: unlock.replace("Unlocks at ", ""),
  cost: keepAmounts(inline(cost.replace("Base cost: ", ""))),
  maintenance: keepAmounts(inline(maintenance.replace("Maintenance cost: ", ""))),
}

function quarterChapters() {
  const history = "LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_TAILORS_QUARTER_CHAPTER_HISTORY"
  const description = resolve("LOC_DISTRICT_CSC_TAILORS_QUARTER_DESCRIPTION").split("[NEWLINE]")[0]
  return [
    { heading: "Description", body: "<p>" + inline(description) + "</p>" },
    {
      heading: "Placement",
      body: references(
        list([
          "Each city can build one Tailors’ Quarter. It uses a district slot.",
          "Both improved and unimproved materials count for adjacency. For local supply, the Textile Workshop and Tailor need an adjacent improved Base Material. The Fashion House also needs an adjacent improved Specialty Material.",
          "Place the Quarter next to customers to trade with their buildings. These sales work even without local supply.",
        ]),
        "quarter",
      ),
    },
    {
      heading: "Adjacency Bonuses",
      body:
        keepAmounts(list(adjacencies)) +
        "<p>Unique districts count as the districts they replace.</p>",
    },
    {
      heading: resolve(history + "_TITLE"),
      body: [1, 2].map((n) => "<p>" + inline(resolve(history + "_PARA_" + n)) + "</p>").join(""),
    },
  ]
}

export function chapters(key, host, producer, services) {
  if (key === "quarter") return quarterChapters()
  const section = host === "Wonder" ? "WONDERS" : "BUILDINGS"
  const prefix = "LOC_PEDIA_" + section + "_PAGE_BUILDING_" + pageIDs[key] + "_CHAPTER_"
  function chapter(id) {
    const paragraphs = []
    const stem = prefix + id + "_PARA_"
    for (let i = 1; english.has(stem + i); i++) {
      paragraphs.push(...resolve(stem + i).split(/(?:\[NEWLINE\])+/))
    }
    if (!paragraphs.length) throw Error("Missing chapter " + stem)
    return { heading: resolve(prefix + id + "_TITLE"), paragraphs }
  }
  const supply = chapter("CSCHAIN")
  const history = producer ? chapter("HISTORY") : null
  // Customer effects also appear in older Supply Chains paragraphs. Resolve
  // the actual exchange separately so each release shows it exactly once.
  if (!producer && key !== "market") supply.paragraphs = supply.paragraphs.slice(0, 1)
  const rules = producer
    ? producer.rules.filter((rule) => !inSidebar(rule))
    : resolve("LOC_CSC_TAILORS_STAGE_" + customerEffects[key] + "_EFFECT").split(/(?:\[NEWLINE\])+/)
  const ordinary = rules.filter((rule) => !/^At /.test(rule.text ?? rule))
  const result = [{ heading: "Description", body: keepAmounts(list(ordinary)) }]
  if (services.length) {
    const rule = rules.find((r) => /^At /.test(r.text ?? r))
    if (!rule) throw Error("Missing Service rule for " + key)
    const civic = makers[services[0].i].civic
    const bullets = rule.children ?? [rule.slice(("At " + civic + ", ").length)]
    if (bullets.length !== services.length || !(rule.text ?? rule).startsWith("At " + civic))
      throw Error("Unexpected Service rules for " + key)
    const rows = bullets.map((text) => {
      const service = services.find((b) => text.includes(b.job[1]))
      if (!service) throw Error("Missing Service icon for " + text)
      const [icon, name] = service.job
      const line = inline(text[0].toUpperCase() + text.slice(1)).replace(
        name,
        '<strong class="concept">' + name + "</strong>",
      )
      return "<li>" + art(icon, "medallion") + "<span>" + keepAmounts(line) + "</span></li>"
    })
    const body =
      "<p>At " + inline(civic) + ':</p><ul class="service-list">' + rows.join("") + "</ul>"
    result.push({ heading: "Services", body })
  }
  for (const { heading, paragraphs } of [supply, history].filter(Boolean)) {
    result.push({ heading, body: paragraphs.map((p) => "<p>" + inline(p) + "</p>").join("") })
  }
  return result.map(({ heading, body }) => ({ heading, body: references(body, key) }))
}
