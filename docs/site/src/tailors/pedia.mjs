import { textIcons } from "../content.mjs"
import { readFileSync } from "node:fs"
import { DatabaseSync } from "node:sqlite"

// Build only. Let the mod's localization SQL assemble the same customer
// chapters it creates in game, including the shared Market and wonder pages.
function englishText() {
  const db = new DatabaseSync(":memory:")
  try {
    db.exec(
      "CREATE TABLE LocalizedText(Language TEXT, Tag TEXT, Text TEXT, PRIMARY KEY(Language, Tag))",
    )
    for (const name of ["QUARTERS", "BAKERS", "TAILORS", "APOTHECARIES"]) {
      db.exec(readFileSync("../../Civ Supply Chains/Text/CSC_" + name + "_TEXT.sql", "utf8"))
    }
    const rows = db.prepare("SELECT Tag, Text FROM LocalizedText WHERE Language = 'en_US'")
    const text = new Map(rows.all().map((r) => [r.Tag, r.Text]))
    // Include the optional Horticulturist without applying Garden overrides
    // to the vanilla Quarter, Café or civic entries.
    db.exec(readFileSync("../../Civ Supply Chains/ModSupport/ModSupport_LGD_TEXT.sql", "utf8"))
    for (const { Tag, Text } of rows.all()) {
      if (Tag.includes("_STAGE_4_SERVICE_GARDEN_")) text.set(Tag, Text)
    }
    return text
  } finally {
    db.close()
  }
}
const english = englishText()
const tokens = {
  CSC_SPEC: "spec",
  CSC_BASE: "base",
  GreatMerchant: "merchant",
  GreatEngineer: "engineer",
  GreatScientist: "scientist",
  GreatGeneral: "general",
  GreatArtist: "artist",
  GreatProphet: "prophet",
  GreatAdmiral: "admiral",
  Amenities: "amenity",
}

function resolve(tag, narrative = false) {
  const text = english.get(tag)
  if (!text) throw Error("Missing Civilopedia text for " + tag)
  return (narrative ? text.split(/\[NEWLINE\]|\{LOC_CSC_\w+_EFFECT\}/)[0].trim() : text)
    .replace(/\{(LOC_\w+)\}/g, (_, key) => resolve(key))
    .replace(/\[ICON_(\w+)\]/g, (_, key) => "{{" + (tokens[key] || key.toLowerCase()) + "}}")
}

const pageIDs = {
  water: "CSC_BAKERS_WATER_MILL",
  wind: "CSC_BAKERS_WIND_MILL",
  bakery: "CSC_BAKERS_BAKERY",
  cafe: "CSC_BAKERS_CAFE",
  granary: "GRANARY",
  zoo: "ZOO",
  wheel: "FERRIS_WHEEL",
  herbalist: "CSC_APOTHECARIES_HERBALIST",
  apothecary: "CSC_APOTHECARIES_APOTHECARY",
  alchemist: "CSC_APOTHECARIES_ALCHEMIST",
  shrine: "SHRINE",
  armory: "ARMORY",
  university: "UNIVERSITY",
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

export function pedia(q) {
  const { icon: art, makers, buyers, quarterName } = q
  const code = q.id.toUpperCase()
  const buildings = [...q.producers, ...buyers]
  const inline = (s) =>
    s
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replace(/\{\{(\w+)\}\}/g, (_, k) =>
        textIcons[k] ? `<img class="y-icon" alt="" src="${textIcons[k]}">` : art(k, "y-icon"),
      )
  function list(items) {
    return (
      "<ul>" +
      items
        .map((r) => "<li>" + inline(r.text ?? r) + (r.children ? list(r.children) : "") + "</li>")
        .join("") +
      "</ul>"
    )
  }
  const customerEffects = {
    granary: "2",
    zoo: "4_EFFECT_ENTER",
    wheel: "4_EFFECT_WATER",
    conservatory: "4_EFFECT_ENTER",
    shrine: "2",
    armory: "3_ARMORY",
    university: "4_UNIVERSITY",
    lighthouse: "2",
    market: q.mills ? "3" : "3_MARKET",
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
      const name = new RegExp("\\b" + title + "s?(?![\\p{L}]|['’]\\s+Quarter)", "gu")
      html = html.replace(name, (match) => '<a href="#card-' + key + '">' + match + "</a>")
    }
    return current === "quarter"
      ? html
      : html.replace(
          new RegExp(quarterName.replace("’", "['’]"), "g"),
          '<a href="#card-quarter">$&</a>',
        )
  }

  function keepAmounts(html) {
    return html.replace(
      /(\+?\d+(?:\.\d+)?%?) (<img [^>]+>)/g,
      '<span class="amount-icon">$1 $2</span>',
    )
  }

  const [focus, unlock, cost, maintenance, ...adjacencies] = q.rules.quarter
  const quarterFacts = {
    focus: inline(focus.replace("Main yield focus: ", "")),
    civic: unlock.replace("Unlocks at ", ""),
    cost: keepAmounts(inline(cost.replace("Base cost: ", ""))),
    construction:
      "On Standard speed, each additional Quarter in the same city takes about 30 more Production to build than the previous one. The listed cost and purchase prices stay the same.",
    maintenance: keepAmounts(inline(maintenance.replace("Maintenance cost: ", ""))),
  }

  function quarterChapters() {
    const history = "LOC_PEDIA_DISTRICTS_PAGE_DISTRICT_CSC_" + code + "_QUARTER_CHAPTER_HISTORY"
    const description = resolve("LOC_DISTRICT_CSC_" + code + "_QUARTER_DESCRIPTION").split(
      "[NEWLINE]",
    )[0]
    return [
      {
        heading: "Description",
        body: references(
          "<p>" +
            inline(description) +
            "</p>" +
            keepAmounts(list(adjacencies)) +
            "<p>Unique districts count as the districts they replace.</p>",
          "quarter",
        ),
      },
      {
        heading: "Hints",
        body: references(
          list([
            "Each city can build one " + quarterName + ". It uses a district slot.",
            ...(q.mills ? [q.rules.first[0].paragraph] : []),
            "Both improved and unimproved materials count for adjacency. For local supply, the " +
              makers[0].title +
              " and " +
              makers[1].title +
              " need an adjacent improved Base Material. The " +
              makers[2].title +
              " also needs an adjacent improved Specialty Material.",
            "Place the Quarter next to customers to trade with their buildings. These sales work even without local supply.",
          ]),
          "quarter",
        ),
      },
      {
        heading: resolve(history + "_TITLE"),
        body: references(
          [1, 2].map((n) => "<p>" + inline(resolve(history + "_PARA_" + n)) + "</p>").join(""),
          "quarter",
        ),
      },
    ]
  }

  function serviceBody(services, linkCards = false) {
    const key = makers[services[0].i].key
    const rule = makers[services[0].i].rules.find((r) => /^At /.test(r.text ?? r))
    if (!rule) throw Error("Missing Service rule for " + key)
    const civic = makers[services[0].i].civic
    const bullets = (rule.children ?? [rule.slice(("At " + civic + ", ").length)]).filter((text) =>
      services.some((b) => text.includes(b.job[1])),
    )
    if (bullets.length !== services.length || !(rule.text ?? rule).startsWith("At " + civic))
      throw Error("Unexpected Service rules for " + key)
    const rows = bullets.map((text) => {
      const service = services.find((b) => text.includes(b.job[1]))
      if (!service) throw Error("Missing Service icon for " + text)
      const [icon, name] = service.job
      const href = "#card-service-" + icon
      const linkedName = linkCards ? `<a href="${href}">${name}</a>` : name
      const line = inline(text[0].toUpperCase() + text.slice(1)).replace(
        name,
        '<strong class="concept">' + linkedName + "</strong>",
      )
      const badge = art(icon, "medallion")
      const linkedBadge = linkCards
        ? `<a href="${href}" aria-label="${name}" tabindex="-1">${badge}</a>`
        : badge
      return "<li>" + linkedBadge + "<span>" + keepAmounts(line) + "</span></li>"
    })
    return "<p>At " + inline(civic) + ':</p><ul class="service-list">' + rows.join("") + "</ul>"
  }

  function chapter(prefix, id, narrative = false) {
    const paragraphs = []
    const stem = prefix + id + "_PARA_"
    for (let i = 1; english.has(stem + i); i++) {
      paragraphs.push(...resolve(stem + i, narrative).split(/(?:\[NEWLINE\])+/))
    }
    if (!paragraphs.length) throw Error("Missing chapter " + stem)
    return { heading: resolve(prefix + id + "_TITLE"), paragraphs }
  }

  function serviceChapters(customer) {
    const suffix = {
      zoo: "_ENTER",
      wheel: "_WATER",
      conservatory: "_GARDEN",
      bolshoi: "_BOLSHOI",
      broadway: "_BROADWAY",
      sydney: "_SYDNEY",
    }[customer.key] ?? ""
    const id = `BUILDING_CSC_${code}_STAGE_${customer.i + 2}_SERVICE${suffix}`
    const prefix = "LOC_PEDIA_BUILDINGS_PAGE_" + id + "_CHAPTER_"
    if (resolve("LOC_" + id + "_NAME") !== customer.job[1]) throw Error("Service mismatch for " + id)
    return [
      {
        heading: "Description",
        paragraphs: resolve("LOC_" + id + "_DESCRIPTION").split(/(?:\[NEWLINE\])+/),
      },
      chapter(prefix, "CSCHAIN"),
      chapter(prefix, "HISTORY"),
    ].map(({ heading, paragraphs }) => ({
      heading,
      body: paragraphs.map((p) => "<p>" + references(keepAmounts(inline(p))) + "</p>").join(""),
    }))
  }

  function chapters(key, host, producer, services) {
    if (key === "quarter") return quarterChapters()
    const section = host === "Wonder" ? "WONDERS" : "BUILDINGS"
    const prefix = "LOC_PEDIA_" + section + "_PAGE_BUILDING_" + pageIDs[key] + "_CHAPTER_"
    const supply =
      key === "conservatory"
        ? {
            heading: "Supply Chains",
            paragraphs: [
              "The Conservatory completes the Garden side of the Bakers' Quarter service chain, much as the Zoo and Ferris Wheel complete the Entertainment and Water Park sides.",
            ],
          }
        : chapter(prefix, "CSCHAIN", !producer)
    const history = producer ? chapter(prefix, "HISTORY") : null
    // Customer effects also appear in older Supply Chains paragraphs. Resolve
    // the actual exchange separately so each release shows it exactly once.
    if (!producer) supply.paragraphs = supply.paragraphs.slice(0, 1)
    const effect = customerEffects[key]
    const ordinary = producer
      ? producer.rules.filter((r) => !inSidebar(r) && !/^At /.test(r.text ?? r))
      : [
          resolve(
            "LOC_CSC_" + code + "_STAGE_" + effect + (effect.includes("_EFFECT") ? "" : "_EFFECT"),
          )
            .split(/(?:\[NEWLINE\])+/)
            .find(Boolean),
        ]
    const result = [{ heading: "Description", body: keepAmounts(list(ordinary)) }]
    if (services.length) {
      const body = serviceBody(services, true)
      result.push({ heading: "Services", body })
    }
    for (const { heading, paragraphs } of [supply, history].filter(Boolean)) {
      result.push({ heading, body: paragraphs.map((p) => "<p>" + inline(p) + "</p>").join("") })
    }
    return result.map(({ heading, body }) => ({ heading, body: references(body, key) }))
  }
  return { chapters, quarterFacts, serviceBody, serviceChapters }
}
