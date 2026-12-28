import { art, makers, buyers, cost, y, pair, jobs } from "../overview.mjs"
export { art, makers, buyers, cost, y, pair, jobs }
export const names = {
  quarter: "Tailors’ Quarter",
  base: "Base Materials",
  special: "Specialty Materials",
  routes: "Trade routes",
  lights: "City Lights",
  tier: "Monopolies & Corporations",
  workers: "Specialists",
  ...Object.fromEntries([...makers, ...buyers].map((o) => [o.key, o.title])),
}
const figures = {
  base: "cotton",
  special: "dyes",
  routes: "trader",
  workers: "citizen",
  tier: "industry",
  lights: "quarter",
}
export function icon(key, cls = "art") {
  return art(figures[key] || key, cls)
}
export const go = (id, html, cls = "", group = "") =>
  `<button type="button" class="${cls}" data-go="${id}" ${group ? 'data-path="' + group + '"' : ""}>${html}</button>`
export const mark = (key) => `<span class="seal">${icon(key)}</span>`
export const chip = (key, route = key) => go(route, icon(key) + names[key], "chip")
export const boosts = (i) =>
  `${y("+1", "citizen")} slot · ${y(i === 1 ? "+2" : "+1", "culture")} ${y(i === 1 ? "+1" : "+2", "gold")} per worker`
export const civic = ["naval", "divine", "opera"]
export const scope = ["Each Lighthouse", "0.1 per Citizen", "1 per 5 Citizens"]
export const perks = (b) => jobs(b.i) + (b.i === 2 && b.district ? y("+1", "citizen") : "")
export const exchange = (kind, n, key) =>
  `<span class="yield-token" title="${key[0].toUpperCase() + key.slice(1)}"><span data-scale="${kind}">+${n}</span>${art(key, "y-icon")}<span class="visually-hidden"> ${key}</span></span>`
export const number = (kind, key) => exchange(kind, { citizens: "1.2", groups: 2 }[kind] || 1, key)
// Seller proceeds, customer benefit, scaling rule and the story or card reached from a sale.
// A building's ordinary exchange does not depend on Service supply.
export const transfers = [
  ["base", "workshop", "base", "cultivate", "Each improved Base Material"],
  ["special", "fashion", "special", "silk", "Each improved Specialty Material"],
  ["workshop", "tailor", "flat", "cloth", "Local cloth"],
  ["workshop", "fashion", "flat", "cloth", "Local cloth"],
  ...buyers.map((b) => [
    makers[b.i].key,
    b.key,
    ["flat", "citizens", "groups"][b.i],
    b.key,
    scope[b.i],
  ]),
  ["tailor", "routes", "route", "routes", "Per eligible route"],
  ["fashion", "routes", "route", "routes", "Per eligible route"],
].map(([from, to, scale, story, unit]) => ({
  from,
  to,
  scale,
  story,
  unit,
  receipt: to === "lighthouse" ? "production" : "culture",
}))
export function twoWay(t) {
  const route = t.to === "routes"
  return `<span class="streams">
 <span class="stream demand"><i></i><b>${number(t.scale, "production")}${number(t.scale, "gold")}</b><i></i></span>
 <span class="stream supply"><i></i><b>${number(t.scale, t.receipt)}${route ? number(t.scale, "amenity") : ""}</b><i></i></span></span>`
}
export function line(t, cls = "") {
  const b = buyers.find((b) => b.key === t.to)
  return `<div class="deal ${cls}" data-actors="${t.from} ${t.to}" data-route="${t.scale === "route" ? t.from : ""}">
 ${go(t.from, mark(t.from) + `<span><b>${names[t.from]}</b><small>${t.unit}</small></span>`, "party")}
 ${go("story-" + t.story, twoWay(t), "read-sale")}
 ${go(b ? "story-" + t.story : t.to, `<span><b>${t.to === "routes" ? "Origin city" : names[t.to]}</b><small>${b ? b.host : routeLabel(t)}</small></span>` + mark(t.to), "party receiver")}
 </div>`
}
function routeLabel(t) {
  if (t.to === "routes") return "No Tailors’ Quarter"
  if (t.scale === "base" || t.scale === "special") return "Adjacent"
  return "Same Quarter"
}
export const control = (name, label, values, selected = 0) =>
  `<div class="switches"><span>${label}</span><div>${values.map((v, i) => `<button type="button" data-choice="${name}" data-index="${i}" aria-pressed="${i === selected}">${v}</button>`).join("")}</div></div>`
export const population = () =>
  `<label class="population">${art("citizen", "y-icon")} Customer city <input type="range" min="1" max="40" value="12" aria-label="Customer city population"><output>12</output></label>`
export const materialControl = () =>
  control("materials", "Improved materials", ["None", "Base", "Specialty", "Both"], 3)
export const tierControl = (name) =>
  control(name, "Improvement", ["Standard", "Industry", "Corporation"])
