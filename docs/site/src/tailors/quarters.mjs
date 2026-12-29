import { designs } from "../content.mjs"
import { base } from "../../settings.mjs"
import { makers as cloth, buyers as clients } from "./overview.mjs"

// Each stage owns the return to its customers. Internal sales, trade routes
// and City Lights use the Quarter focus even when a customer gets another yield.
const profiles = {
  tailors: {
    stages: cloth.map((m) => [m.key, m.title, m.to, m.civic]),
    customers: clients.map((b) => [b.key, b.title, b.district, b.host, b.i, ...(b.job || [])]),
    improvements: [
      ["farm", "plantation", "pasture"],
      ["plantation", "mine"],
    ],
  },
  bakers: {
    stages: [
      ["mills", "Water Mill or Wind Mill", "food", "Feudalism"],
      ["bakery", "Bakery", "food", "Medieval Faires"],
      ["cafe", "Café", "culture", "Urbanization"],
    ],
    customers: [
      ["granary", "Granary", "city", "City Center", 0, "store", "Storekeeper"],
      ["market", "Market", "hub", "Commercial Hub", 1, "inn", "Innkeeper"],
      ["zoo", "Zoo", "complex", "Entertainment Complex", 2, "grounds", "Groundskeeper"],
      ["wheel", "Ferris Wheel", "park", "Water Park", 2, "ride", "Ride Technician"],
      ["conservatory", "Conservatory", "garden", "Garden (Leugi)", 2, "hort", "Horticulturist"],
    ],
    improvements: [
      ["farm", "plantation", "pasture"],
      ["camp", "mine", "plantation"],
    ],
  },
  apothecaries: {
    stages: [
      ["herbalist", "Herbalist", "faith", "Mysticism"],
      ["apothecary", "Apothecary", "science", "Gunpowder"],
      ["alchemist", "Alchemist", "science", "Chemistry"],
    ],
    customers: [
      ["shrine", "Shrine", "holy", "Holy Site", 0, "bearer", "Incense Bearer"],
      ["market", "Market", "hub", "Commercial Hub", 1],
      ["armory", "Armory", "encampment", "Encampment", 1, "surgeon", "Surgeon"],
      ["university", "University", "campus", "Campus", 2, "pharmacologist", "Pharmacologist"],
    ],
    improvements: [["plantation", "camp", "boats"], ["mine"]],
  },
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
  const { stages, customers, improvements } = profiles[id]
  const { rules, materials, quarterName } = designs[id]
  const focus = rules.quarter[0].match(/\{\{(\w+)\}\}/)[1]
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
  const makers = stages.map(([key, title, to, civic], i) => {
    const entries = rules[["first", "second", "third"][i]]
    const fact = (prefix) =>
      entries.find((r) => typeof r === "string" && r.startsWith(prefix))?.slice(prefix.length)
    const workers =
      entries.find((r) => typeof r === "string" && r.startsWith("+1 {{citizen}}")) || ""
    return {
      key,
      title,
      i,
      to,
      civic,
      rules: entries,
      rate: i === 1 ? "0.1" : "1",
      unlock: fact("Unlocks at "),
      maintenance: parseInt(fact("Maintenance cost: ")),
      cost: parseInt(fact("Costs ")),
      specialists: Array.from(workers.matchAll(/\+(\d+) \{\{(?!citizen)(\w+)\}\}/g), (m) => [
        Number(m[1]),
        m[2],
      ]),
    }
  })
  const buyers = customers.map(([key, title, district, host, i, job, name]) => ({
    key,
    title,
    district,
    host,
    i,
    job: job ? [job, name] : null,
  }))
  // Alternative mills share one exchange on the schematic. Each has a separate
  // requirement, terrain condition, history and card, never two simultaneous sales.
  const mills = id === "bakers"
  const first = mills
    ? ["water", "wind"].map((key, i) => {
        const m = makers[0],
          title = i ? "Wind Mill" : "Water Mill"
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
          rules,
          unlock: m.rules.find((r) => String(r).startsWith(title + " unlocks at")).split(" at ")[1],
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
  const src = (k) => images + (k === "river" ? "tailors" : id) + "/" + k + ".png"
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
