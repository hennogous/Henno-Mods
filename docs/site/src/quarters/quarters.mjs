import { designs, grandEraUnlocks } from "../content.mjs"
import { base, iconUrl } from "../../settings.mjs"

// Visual order, artwork keys, and district labels belong to the drawing.
// Look up stages, exchanges, Services and traits in the design contract.
const layouts = {
  tailors: {
    stages: ["workshop", "tailor", "fashion"],
    customers: [
      ["LIGHTHOUSE", "lighthouse", "harbor", "Harbor", "dock"],
      ["MARKET", "market", "hub", "Commercial Hub"],
      ["TEMPLE", "temple", "holy", "Holy Site", "sacristan"],
      ["AMPHITHEATER", "amphitheater", "theater", "Theater Square", "manager"],
      ["BOLSHOI_THEATRE", "bolshoi", null, "Wonder", "dancer"],
      ["BROADWAY", "broadway", null, "Wonder", "actor"],
      ["SYDNEY_OPERA_HOUSE", "sydney", null, "Wonder", "singer"],
    ],
    improvements: [
      ["farm", "plantation", "pasture"],
      ["plantation", "mine"],
    ],
  },
  bakers: {
    stages: ["mills", "bakery", "cafe"],
    customers: [
      ["GRANARY", "granary", "city", "City Center", "store"],
      ["MARKET", "market", "hub", "Commercial Hub", "inn"],
      ["ZOO", "zoo", "complex", "Entertainment Complex", "grounds"],
      ["FERRIS_WHEEL", "wheel", "park", "Water Park", "ride"],
      ["LEU_CONSERVATORY", "conservatory", "garden", "Garden (Leugi)", "hort"],
    ],
    improvements: [
      ["farm", "plantation", "pasture"],
      ["camp", "mine", "plantation"],
    ],
  },
  apothecaries: {
    stages: ["herbalist", "apothecary", "alchemist"],
    customers: [
      ["SHRINE", "shrine", "holy", "Holy Site", "bearer"],
      ["MARKET", "market", "hub", "Commercial Hub"],
      ["ARMORY", "armory", "encampment", "Encampment", "surgeon"],
      ["UNIVERSITY", "university", "campus", "Campus", "pharmacologist"],
    ],
    improvements: [["plantation", "camp", "boats"], ["mine"]],
  },
}
// The card, diagram and hover graph share a stable icon key. Grand Eras
// swaps the displayed art without changing the Service's connections.
const serviceIcons = {
  CIVIC_FEUDALISM: "feudal",
  CIVIC_MEDIEVAL_FAIRES: "faires",
  CIVIC_URBANIZATION: "urban",
  CIVIC_NAVAL_TRADITION: "naval",
  CIVIC_DIVINE_RIGHT: "divine",
  CIVIC_OPERA_BALLET: "opera",
  CIVIC_MYSTICISM: "mysticism",
  TECH_GUNPOWDER: "gunpowder",
  TECH_CHEMISTRY: "chemistry",
}
const titleCase = (key) =>
  key
    .toLowerCase()
    .split("_")
    .map((w) => w[0].toUpperCase() + w.slice(1))
    .join(" ")
function unlockName(id) {
  if (id === "CIVIC_OPERA_BALLET") return "Opera and Ballet"
  return titleCase(id.replace(/^(CIVIC|TECH)_/, ""))
}
function grandEras(subject, standard) {
  const replacement = grandEraUnlocks.get(subject)
  if (replacement && replacement.standard !== standard)
    throw Error("Check the Grand Eras row in design/gameplay-integrations.md for " + subject)
  return replacement
}
const yieldKey = (name) => name.replace(/^YIELD_/, "").toLowerCase()

function serviceBenefits(effects) {
  const [[type, points]] = Object.entries(effects.great_person_points)
  const person = type.replace("GREAT_PERSON_CLASS_", "").toLowerCase()
  const options = [
    ["flour_export_food_at_origin", "food", ""],
    ["naval_unit_production_percent", "production", "%"],
    ["city_faith_percent", "faith", "%"],
    ["city_science_percent", "science", "%"],
    ["friendly_unit_healing_per_turn_in_customer_city_territory", null, " HP"],
    ["housing", "housing", ""],
    ["city_tourism_boost", "tourism", ""],
  ]
  const bonus = options.find(([key]) => effects[key] != null)
  if (!bonus) throw Error("Unknown Service effect for " + type)
  const [key, icon, suffix] = bonus
  return { value: effects[key] + suffix, icon, person, points, slots: effects.citizen_slots ?? 0 }
}

const sources = {
  CSC: "Civ Supply Chains",
  R2: "Resourceful 2",
  SR: "Sukritact’s Resources",
  LAR: "Latin American Resources",
  CH: "Cannabis and Hemp",
  SO: "Sukritact’s Oceans",
}
export function model(id) {
  const { stages, customers, improvements } = layouts[id]
  const { rules, materials, quarterName, spec } = designs[id]
  const focus = yieldKey(spec.identity.main_yield)
  const resourceList = (group) =>
    materials[group].map(([id, name, mod, animal]) => ({
      id,
      name,
      mod,
      animal,
      key: id === "GOLD" ? "resource-gold" : id.toLowerCase(),
      title: [name, sources[mod] || "Standard game", animal && "Requires Include animal resources"]
        .filter(Boolean)
        .join(" · "),
    }))
  const makers = stages.map((key, i) => {
    const b = spec.buildings[i]
    const entries = rules[["first", "second", "third"][i]]
    const sale = b.effects.find((e) => e.customers)
    const service = b.effects.find((e) => e.unlock)
    if (!serviceIcons[service.unlock]) throw Error("Missing Service unlock art for " + service.unlock)
    const worker = b.effects.find((e) => e.citizen_yields)
    const amenity = b.effects.find((e) => e.city_amenities || e.amenities)
    const [[receipt, rate]] = Object.entries(
      sale.per_citizen_customer_yields ?? sale.customer_yields,
    )
    const proceeds = sale.per_citizen_building_yields ?? sale.building_yields
    // A single paired symbol represents equal amounts in the current layouts.
    if (b.stage !== i + 2 || rate !== proceeds.YIELD_PRODUCTION || rate !== proceeds.YIELD_GOLD)
      throw Error("Review paired transaction artwork for " + b.name)
    return {
      key,
      typeId: b.type,
      title: b.name,
      i,
      rules: entries,
      to: yieldKey(receipt),
      rate: String(rate),
      interval: sale.population_interval,
      customers: sale.customers,
      service,
      unlockIcon: serviceIcons[service.unlock],
      civic: unlockName(service.unlock),
      technology: service.unlock.startsWith("TECH_"),
      unlock: b.prerequisite && unlockName(b.prerequisite),
      technologyRequired: b.prerequisite?.startsWith("TECH_"),
      grandBuilding: b.prerequisite && grandEras(b.name, unlockName(b.prerequisite)),
      maintenance: b.maintenance_gold,
      cost: b.cost,
      slots: worker?.citizen_slots,
      amenities: amenity?.city_amenities ?? amenity?.amenities,
      radius: amenity?.radius,
      specialists: Object.entries(worker?.citizen_yields ?? {}).map(([k, n]) => [n, yieldKey(k)]),
    }
  })
  const buyers = customers.map(([type, key, district, host, badge]) => {
    const customer = "BUILDING_" + type
    const maker = makers.find((m) => m.customers.includes(customer))
    if (!maker) throw Error("No design for " + customer + " in " + id)
    const rule = maker.service
    const dest = (rule.destinations ?? [rule]).find(
      (d) => (d.required_customer ?? d.wonder) === customer,
    )
    if (!!dest !== !!badge) throw Error("Review service badge for " + customer)
    return {
      key,
      typeId: customer,
      district,
      host,
      i: maker.i,
      title: titleCase(type.replace(/^LEU_/, "")),
      job: dest ? [badge, dest.service_name ?? rule.service_name] : null,
      benefit: dest
        ? serviceBenefits(rule.destinations ? { ...rule.effects, ...dest } : rule.effects)
        : null,
    }
  })
  if (buyers.length !== makers.flatMap((m) => m.customers).length)
    throw Error("Missing customer artwork for " + id)
  // A single connector serves all the Services of a stage, including the Garden.
  for (const maker of makers) {
    const jobs = buyers.filter((b) => b.i === maker.i && b.job)
    const unlocks = jobs.map((b) => grandEras(b.job[1], maker.civic))
    if (new Set(unlocks.map((u) => u?.name)).size > 1)
      throw Error("Split the Grand Eras Service connector for " + maker.title)
    maker.grandService = unlocks[0]
  }
  // Alternative mills share one exchange on the schematic. Each has a separate
  // requirement, terrain condition, history and card, never two simultaneous sales.
  const mills = !!spec.buildings[0].alternatives
  const first = mills
    ? ["water", "wind"].map((key, i) => {
        const m = makers[0],
          alternative = spec.buildings[0].alternatives[i],
          title = alternative.name
        const rules = m.rules
          .filter((r) => !r.paragraph && !/Mill unlocks at/.test(r))
          .map((r) =>
            typeof r === "string" && r.includes("Hills terrain")
              ? r.split(", or ")[i].replace(/\.?$/, ".")
              : r,
          )
        return {
          ...m,
          key,
          title,
          typeId: alternative.type,
          rules,
          unlock: unlockName(alternative.prerequisite),
          technologyRequired: alternative.prerequisite.startsWith("TECH_"),
        }
      })
    : [makers[0]]
  const producers = [...first, ...makers.slice(1)]
  const names = {
    quarter: quarterName,
    base: "Base Materials",
    special: "Specialty Materials",
    routes: "Trade routes",
    ...Object.fromEntries([...producers, ...buyers].map((o) => [o.key, o.title])),
  }
  const transfers = producers.flatMap((m) => [
    ...(m.i === 1
      ? []
      : [
          {
            from: m.i ? "special" : "base",
            to: m.key,
            scale: m.i ? "special" : "base",
            receipt: focus,
          },
        ]),
    ...(m.i
      ? [{ from: m.key, to: "routes", scale: "route", receipt: focus }]
      : makers.slice(1).map((t) => ({ from: m.key, to: t.key, scale: "flat", receipt: focus }))),
    ...buyers
      .filter((b) => b.i === m.i)
      .map((b) => ({
        from: m.key,
        to: b.key,
        scale: ["flat", "citizens", "groups"][m.i],
        receipt: m.to,
      })),
  ])
  const images = base + "images/"
  const src = (k) => iconUrl(k === "quarter" ? id : k)
  const portrait = (key) =>
    images + (key === "market" ? "tailors" : id) + "/portraits/" + key + ".webp"
  const figures = {
    base: resourceList("base")[0].key,
    special: resourceList("specialty")[0].key,
    routes: "trader",
  }
  const icon = (k, cls = "art") =>
    `<img class="${cls}${cls === "medallion" ? " job-icon" : ""}" alt="" src="${src(figures[k] || k)}">`
  const unlockArt = (name) =>
    images +
    ({
      "The Enlightenment": "bakers",
      Engineering: "bakers",
      Machinery: "bakers",
      Irrigation: "apothecaries",
    }[name] || "tailors") +
    "/" +
    name.replaceAll(" ", "-") +
    ".webp"
  return {
    id,
    quarterName,
    district: { ...spec.district, unlock: unlockName(spec.district.prerequisite) },
    rules,
    focus,
    improvements,
    makers,
    producers,
    first,
    mills,
    buyers,
    names,
    transfers,
    resourceList,
    icon,
    src,
    portrait,
    unlockArt,
  }
}
