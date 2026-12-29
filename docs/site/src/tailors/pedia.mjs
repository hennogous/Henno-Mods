import { readFileSync } from "node:fs"
import { DatabaseSync } from "node:sqlite"
import { art, list, inline } from "./overview.mjs"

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

export function chapters(key, host, producer, services) {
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
  // The shared Market chapter covers other Quarters too. Keep it intact.
  // Other buyers have the exact gameplay bullets appended to the chapter.
  const rules = producer
    ? producer.rules.filter((rule) => !inSidebar(rule))
    : key === "market"
      ? [resolve("LOC_CSC_TAILORS_STAGE_3_MARKET_EFFECT")]
      : supply.paragraphs.splice(1)
  if (!rules.length) throw Error("Missing gameplay description for " + key)
  // Keep the number with its icon when the line wraps.
  let description = list(rules).replace(
    /(\+?\d+(?:\.\d+)?%?) (<img [^>]+>)/g,
    '<span class="amount-icon">$1 $2</span>',
  )
  for (const {
    job: [key, name],
  } of services) {
    description = description.replace(
      name,
      () => '<strong class="concept">' + art(key, "y-icon") + " " + name + "</strong>",
    )
  }
  return [
    { heading: "Description", body: description },
    ...[supply, history].filter(Boolean).map(({ heading, paragraphs }) => ({
      heading,
      body: paragraphs.map((p) => "<p>" + inline(p) + "</p>").join(""),
    })),
  ]
}
