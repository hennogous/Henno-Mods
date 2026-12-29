import {
  go,
  mark,
  makers,
  buyers,
  icon,
  cost,
  y,
  jobs,
  boosts,
  transfers,
  line,
  control,
  population,
  materialControl,
  tierControl,
  chip,
} from "./model.mjs"
import { destinations, swatches, sourceNote, outcome } from "./stories.mjs"
const heading = ["2-textile-workshop", "3-tailor", "4-fashion-house"]
const read = (section = "") =>
  `<button data-go="text" data-section="${section}">Design rules ↗</button>`
const rows = (filter) =>
  transfers
    .filter(filter)
    .map((t) => line(t))
    .join("")
const routes = () => rows((t) => t.scale === "route")
const trading = () =>
  `<div class="controls">${materialControl()}${control("origin", "Origin has this Quarter", ["No", "Yes"])}</div>`
const routesNote =
  "Each supplied seller earns its own bonus per incoming route. The origin city must lack a Tailors’ Quarter."
export function card(m, i) {
  const clients = buyers.filter((b) => b.i === i)
  return `<div class="split"><div class="paper m${i}">
 <div class="medal">${mark(m.key)}<div><small>Stage 0${i + 2} · ${m.type} goods</small><h2>${m.title}</h2></div></div>
 <div class="costs"><span>Unlock<b>${m.unlock}</b></span><span>Build${y(m.cost, "production")}</span><span>Upkeep${y("−" + m.maintenance, "gold")}</span></div>
 ${
   i
     ? `<div class="stat">Requires ${chip("workshop")}</div>
 <div class="stat">${y("+1", "amenity")} ${i === 1 ? "in this city" : "in all cities within 6 tiles"}</div><div class="stat">${boosts(i)}</div>`
     : ""
 }
 <h3>Local supply</h3><div class="links">${chip("base")}${i === 2 ? " + " + chip("special") : ""}</div>
 <p>${i === 2 ? "Improve both a Base resource and a Specialty resource next to the Quarter" : "Improve a Base resource next to the Quarter"} for ${i ? "Services and incoming trade bonuses" : "the Dockmaster Service"}.</p>
 ${rows((t) => t.to === m.key || (t.from === m.key && makers.some((n) => n.key === t.to)))}
 ${materialControl()}<div class="links">${read(heading[i])}${go("ledger", "Exchange ledger")}</div></div>
 <div><h3>Adjacent customers</h3>
 ${rows((t) => clients.some((b) => b.key === t.to))}${i ? population() : ""}
 <small>${["One sale per Lighthouse.", "0.1 of each yield per Citizen in the customer city.", "One of each yield per full five Citizens in the customer city."][i]} Sales continue without local supply.</small>
 <h3>${m.civic} · ${icon(["naval", "divine", "opera"][i])} Services</h3>
 ${i === 2 ? `<p>${jobs(i)} per adjacent supplied Fashion House. Only the Amphitheater adds ${y("+1", "citizen")} in the Theater Square.</p>` : outcome(clients.find((b) => b.job))}
 ${destinations(clients.filter((b) => b.job))}
 ${i ? `<h3>Incoming trade</h3>${control("origin", "Origin has this Quarter", ["No", "Yes"])}${rows((t) => t.from === m.key && t.scale === "route")}<small>${routesNote}</small>` : ""}
 </div></div>`
}
const districts = [
  ["harbor", "Harbor", "gold", "production"],
  ["hub", "Commercial Hub"],
  ["holy", "Holy Site"],
  ["theater", "Theater Square"],
  [null, "Rural Community", "production"],
  [null, "Urban Borough"],
]
function neighbours() {
  return `<div class="districts">${districts.map(([k, name, earn = "gold", give = "culture"]) => go("quarter", `<span>${k ? icon(k) : "<small>City Lights</small>"} ${name}</span><b>${y("+1", give)} ←</b><b>→ ${y("+1", earn)}</b><span>Quarter</span>`)).join("")}</div>`
}
export function quarter() {
  return `<div class="split"><div class="paper m2"><div class="medal">${mark("quarter")}<div><small>Craftsmanship · Culture</small><h2>Tailors’ Quarter</h2></div></div>
 <div class="stat">Build & upkeep ${cost({ cost: 60, maintenance: 1 })}</div>
 <div class="stat">${y("+1", "production")} per two adjacent river segments</div><div class="stat">${y("+1", "production")} per adjacent Base or Specialty resource</div>
 <p>Resources count for placement even before improvement. Improve them to supply the buildings.</p>
 <div class="links">${chip("base")}${chip("special")}${read()}</div></div>
 <div><h3>Each adjacent district</h3>${neighbours()}
 <h3>Specialists</h3>${makers
   .slice(1)
   .map((m, i) => `<div class="stat">${chip(m.key)} <span>${boosts(i + 1)}</span></div>`)
   .join("")}</div></div>`
}
export function materials(s) {
  const t = transfers[Number(s)]
  return `<div class="paper"><small>Stage 01 · Materials</small><h2>${s ? "The finishing touch" : "From field to loom"}</h2>
 <p>${s ? "The Fashion House buys its finishing materials directly from the improvement. It also needs local Base supply for Services and trade." : "A weaver buys fibre from a neighbour. One bolt goes to the Tailor, another to the Fashion House. The same source can support both."}</p>
 ${swatches(s ? "specialty" : "base")}${sourceNote}
 <h3>Each adjacent improvement</h3>${line(t)}${materialControl()}${tierControl(t.scale + "Tier")}
 <p>Industry and Corporation rates apply to eligible resources in Monopolies &amp; Corporations.</p>
 <div class="links">${go(s ? "base" : "special", s ? "Base Materials" : "Specialty Materials")}${read("1-materials")}</div>
 <h3>Follow this material</h3>${destinations(buyers.filter((b) => b.job && (!s || b.i === 2)))}</div>`
}
export function journey(trade) {
  return `<div class="paper"><small>${trade ? "Trade routes" : "Local cloth"}</small><h2>${trade ? "The travelling merchant" : "Two orders at the loom"}</h2>
 <p>${trade ? "The merchant leaves home with a list of measurements. In the Quarter she visits two doors, picking up everyday clothes at one and a wedding dress at the other." : "Two orders hang from the same peg. The Tailor wants enough cloth for a dozen coats. The Fashion House wants a single, uncut length for the stage."}</p>
 ${trade ? trading() + routes() + `<p>${routesNote} The Tailor needs Base supply. The Fashion House needs both Base and Specialty.</p>` : rows((t) => t.story === "cloth") + "<p>Both buildings require the Textile Workshop. Each buys from it independently.</p>"}
 <h3>Follow the cloth</h3>${destinations(buyers.filter((b) => b.i))}</div>`
}
export function ledger() {
  const group = (title, fn) => `<div class="group"><h3>${title}</h3>${rows(fn)}</div>`
  return `<h2>Exchange ledger</h2><div class="controls">${control("filter", "Show", ["All", ...makers.map((m) => m.title)])}${population()}</div>
 <div class="key"><b>Seller</b><span>← Demand &amp; payment &nbsp; · &nbsp; Supply →</span><b>Customer</b></div>
 ${group("Adjacent improvements", (t) => ["base", "special"].includes(t.scale))}
 <div class="controls" data-cost-control>${control("baseTier", "Base rate", ["×1", "×2", "×3"])}${control("specialTier", "Specialty rate", ["×1", "×2", "×3"])}<small>Standard · Industry · Corporation on eligible resources</small></div>
 ${group("Local cloth", (t) => t.story === "cloth")}
 ${group("Adjacent sales · independent of supply", (t) => buyers.some((b) => b.key === t.to))}
 <div data-trading>${group("Each incoming trade route", (t) => t.scale === "route")}${trading()}<small>${routesNote}</small></div>
 <div data-districts><h3>Adjacent districts</h3>${neighbours()}</div>`
}
