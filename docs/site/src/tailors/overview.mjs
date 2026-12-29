import { base } from "../../settings.mjs"
import { picture, serviceInfo } from "./shared.js"
import { tailorsDesign } from "../content.mjs"

const { rules, materials } = tailorsDesign
export const makers = [
  {
    key: "workshop",
    title: "Textile Workshop",
    type: "Intermediary",
    unlock: "Construction",
    cost: 80,
    maintenance: 2,
    source: "Base",
    rate: "1",
    to: "production",
    civic: "Naval Tradition",
    rules: rules.first,
  },
  {
    key: "tailor",
    title: "Tailor",
    type: "Consumer",
    unlock: "Guilds",
    cost: 160,
    maintenance: 2,
    source: "Base",
    rate: "0.1",
    to: "culture",
    civic: "Divine Right",
    rules: rules.second,
  },
  {
    key: "fashion",
    title: "Fashion House",
    type: "Specialty",
    unlock: "Humanism",
    cost: 250,
    maintenance: 3,
    source: "Base + Specialty",
    rate: "1",
    to: "culture",
    civic: "Opera and Ballet",
    rules: rules.third,
  },
]
export const buyers = [
  ["lighthouse", "Lighthouse", "harbor", "Harbor", 0],
  ["market", "Market", "hub", "Commercial Hub", 1],
  ["temple", "Temple", "holy", "Holy Site", 1],
  ["amphitheater", "Amphitheater", "theater", "Theater Square", 2],
  ["bolshoi", "Bolshoi Theatre", null, "Wonder", 2],
  ["broadway", "Broadway", null, "Wonder", 2],
  ["sydney", "Sydney Opera House", null, "Wonder", 2],
].map(([key, title, district, host, i]) => ({
  key,
  title,
  district,
  host,
  i,
  job: serviceInfo[key],
}))
const words = {
  production: "Production",
  culture: "Culture",
  gold: "Gold",
  amenity: "Amenity",
  citizen: "Citizen slot",
  tourism: "Tourism",
  artist: "Great Artist point",
  prophet: "Great Prophet point",
  admiral: "Great Admiral point",
  faith: "Faith",
}
export const art = (key, cls = "symbol") => picture(key, cls)
export const y = (n, key) =>
  `<span class="yield-token" title="${words[key]}">${n}${art(key, "y-icon")}<span class="visually-hidden"> ${words[key]}</span></span>`
export const pair = (n = 1) => y("+" + n, "production") + y("+" + n, "gold")
export const pins = (id, html, groups = "", cls = "") =>
  `<button type="button" class="inspect-rule ${cls}" data-topic="${id}" data-lines="${groups}" aria-haspopup="dialog">${html}</button>`
export const cost = (m) => y(m.cost, "production") + y("−" + m.maintenance, "gold")
export const rate = (i) => ["Flat sale", "Per Citizen", "Per 5 Citizens"][i]
export const lines = ["w", "t", "f"]
export const resources = (special = false) =>
  (special ? ["dyes", "silk", "silver"] : ["cotton", "sheep"])
    .map(
      (k) =>
        `<img class="resource" src="${base}images/tailors/${k}.png" alt="${k}" title="${k[0].toUpperCase() + k.slice(1)}">`,
    )
    .join("")
export const sale = (i) =>
  pair(makers[i].rate) + `<span class="direction">⇄</span>` + y("+" + makers[i].rate, makers[i].to)
export const specialist = (i) =>
  y("+1", "citizen") +
  ` <span>per worker</span> ` +
  y(i === 1 ? "+2" : "+1", "culture") +
  y(i === 1 ? "+1" : "+2", "gold")
export const jobs = (i) =>
  i === 0
    ? y("+20%", "production") + y("+1", "admiral") + y("+1", "citizen")
    : i === 1
      ? y("+10%", "faith") + y("+1", "prophet") + y("+1", "citizen")
      : y("+2", "tourism") + y("+1", "artist")
export const routes = () =>
  pins(
    "routes",
    art("trader") +
      `<strong>Incoming routes</strong><span>Each supplied Tailor &amp; Fashion House</span>${pair()}<span>Origin without a Tailors’ Quarter</span>${y("+1", "culture")}${y("+1", "amenity")}`,
    "t f",
    "route-strip",
  )
export function placement() {
  return `<div class="placement">${pins("quarter", `<b>Craftsmanship</b> ${cost({ cost: 60, maintenance: 1 })}`)}
 ${pins("placement", `${y("+1", "production")} per material or 2 river segments`)}
 ${pins("districts", `${y("+1", "gold")} per adjacent ${art("harbor")}${art("hub")}${art("holy")}${art("theater")}`)}
 ${pins("districts", `Harbor gets ${y("+1", "production")} · Others ${y("+1", "culture")}`)}
 </div>`
}
const escape = (s) => s.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;")
export const inline = (s) =>
  escape(s).replace(/\{\{(\w+)\}\}/g, (_, k) =>
    ["base", "spec", "sales", "goods"].includes(k)
      ? `<img class="y-icon" alt="" src="${base}images/CSC_TextIcons_${k[0].toUpperCase() + k.slice(1)}.png">`
      : ["food", "science"].includes(k)
        ? `<img class="y-icon" alt="" src="${base}images/${k}.png">`
        : art(k, "y-icon"),
  )
export function list(items) {
  return (
    "<ul>" +
    items
      .map(
        (r) =>
          `<li class="${String(r).startsWith("Maintenance cost") ? "gap" : ""}">${inline(r.text ?? r)}${r.children ? list(r.children) : ""}</li>`,
      )
      .join("") +
    "</ul>"
  )
}
export function topics() {
  const result = {}
  const add = (id, key, title, subtitle, body, more = []) => {
    result[id] = { key, title, subtitle, body, more }
  }
  const supplied = (i) =>
    i === 2
      ? "The Fashion House needs adjacent improved Base and Specialty Materials for Services and trade routes."
      : `The ${makers[i].title} needs an adjacent improved Base Material for ${i ? "Services and trade routes" : "the Dockmaster"}.`
  const note = (s) => `<p class="supply-note">${s}</p>`
  add("quarter", "quarter", "Tailors’ Quarter", "District · Culture", list(rules.quarter), [
    "base",
    "special",
    "workshop",
  ])
  add(
    "placement",
    "grass",
    "Placement",
    "Resources and rivers",
    list(rules.quarter.slice(4, 6)) +
      note(
        "Resources count before improvement. Improve them to trade with buildings and supply Services.",
      ),
    ["quarter", "base", "special"],
  )
  add(
    "districts",
    "theater",
    "District exchanges",
    "Adjacent districts",
    list(rules.quarter.slice(6)),
    ["quarter", "lighthouse", "market", "temple", "amphitheater"],
  )
  for (const [i, group] of ["base", "specialty"].entries()) {
    const names = materials[group]
      .map(
        ([, name, mod, animal]) =>
          escape(name) + (mod ? " (" + escape(mod) + ")" : "") + (animal ? "*" : ""),
      )
      .join(", ")
    add(
      i ? "special" : "base",
      i ? "silk" : "cotton",
      i ? "Specialty Materials" : "Base Materials",
      "Materials and improvements",
      `<p>${names}</p><small>* Requires Include animal resources.</small>` +
        list([rules.materials[i]]) +
        note(
          i
            ? supplied(2)
            : "An improved Base Material supplies the Textile Workshop and Tailor. The Fashion House also needs an improved Specialty Material.",
        ),
      i ? ["fashion"] : ["workshop", "tailor", "fashion"],
    )
  }
  add(
    "local",
    "workshop",
    "Local exchanges",
    "Inside the Quarter",
    list([rules.first[4], rules.second[4], rules.third[4]]) +
      note(
        "The Tailor and Fashion House each require the Workshop. Neither requires the other. These exchanges work without improved materials.",
      ),
    makers.map((m) => m.key),
  )
  add(
    "routes",
    "trader",
    "Incoming trade routes",
    "Per eligible route",
    "<h3>Tailor</h3>" +
      list([rules.second.at(-1)]) +
      "<h3>Fashion House</h3>" +
      list([rules.third.at(-1)]) +
      note(
        "The Tailor needs improved Base Materials. The Fashion House needs both types. Neither needs an adjacent customer for a route sale.",
      ),
    ["tailor", "fashion"],
  )
  makers.forEach((m, i) => {
    add(
      m.key,
      m.key,
      m.title,
      m.type + " goods",
      list(m.rules) + note(supplied(i) + " Ordinary adjacent sales work without local supply."),
      [i === 2 ? "special" : "base", ...buyers.filter((b) => b.i === i).map((b) => b.key)],
    )
  })
  for (const [index, b] of buyers.entries()) {
    const { i, key, title, host, job } = b
    const saleRule = [rules.first[5], rules.second[7], rules.third[8]][i]
    const service = !job
      ? null
      : i === 2
        ? "At Opera and Ballet, " + rules.third[9].children[index - 3]
        : makers[i].rules[i === 0 ? 6 : 8]
    const district = b.district ? `<h3>${host}</h3>` + list([rules.quarter[i === 0 ? 6 : 7]]) : ""
    const detail = service ? `<h3>${job[1]}</h3>` + list([service]) + note(supplied(i)) : ""
    add(key, key, title, host, district + `<h3>${title}</h3>` + list([saleRule]) + detail, [
      makers[i].key,
      ...(job ? [job[0]] : []),
    ])
    if (job)
      add(job[0], job[0], job[1], title, list([service]) + note(supplied(i)), [
        key,
        makers[i].key,
        i === 2 ? "special" : "base",
      ])
  }
  return result
}
