import { amount, benefit, choice, picture, proceeds, sale, serviceInfo } from "./shared.js"
const buyers = [
  ["market", "Market"],
  ["temple", "Temple"],
]
const venues = [
  ["amphitheater", "Amphitheater"],
  ["bolshoi", "Bolshoi Theatre"],
  ["broadway", "Broadway"],
  ["sydney", "Sydney Opera House"],
]

function graph(n) {
  // Draw the two per-yield amounts, not their sum. Citizens are whole numbers.
  const x = (i) => 36 + 20 * i,
    y = (v) => 207 - 30 * v
  const grid = Array.from(
    { length: 7 },
    (_, i) => `<path d="M36 ${y(i)}H636"/><text x="20" y="${y(i) + 5}">${i}</text>`,
  ).join("")
  const marks = Array.from(
    { length: 7 },
    (_, i) => `<text x="${x(i * 5)}" y="229">${i * 5}</text>`,
  ).join("")
  const step = Array.from({ length: 6 }, (_, i) => `H${x((i + 1) * 5)}v-30`).join("")
  return `<svg viewBox="0 0 666 242" role="img" aria-label="At ${n} Citizens, a Tailor earns ${sale(n, false)} of each yield. A Fashion House earns ${sale(n, true)} of each yield.">
 <g class="plot-grid">${grid}${marks}</g>
 <path class="pin" d="M${x(n)} 16V207"/>
 <path class="series everyday" d="M36 207L636 117"/>
 <path class="series luxury" d="M36 207${step}"/>
 <circle class="everyday" cx="${x(n)}" cy="${y(sale(n, false))}" r="6"/>
 <rect class="luxury" x="${x(n) - 6}" y="${y(sale(n, true)) - 6}" width="12" height="12"/>
 </svg>`
}
function receipt(isLuxury, n, selection, supply, route) {
  const who = isLuxury ? "Fashion House" : "Tailor",
    buyer = isLuxury ? venues[selection] : buyers[selection]
  const [key, name] = buyer
  const v = sale(n, isLuxury)
  const svc = serviceInfo[key]
  const supplied = supply >= (isLuxury ? 2 : 1)
  const routeOn = route === 1 && supplied
  return `<div class="receipt ${isLuxury ? "violet" : "teal"}">
 <div class="duo">${picture(isLuxury ? "fashion" : "tailor")}<div><div class="cap">${isLuxury ? "Specialty" : "Consumer"} goods</div><h3>${who}</h3></div><span>→</span><span class="sr">${name}</span>${picture(key)}</div>
 ${choice(
   isLuxury ? "venue" : "buyer",
   (isLuxury ? venues : buyers).map(([, label]) => label),
   selection,
 )}
 <div class="equation">${isLuxury ? `${v} full ${v === 1 ? "group" : "groups"} of five · ${n % 5} left over` : `${n} × 0.1 per Citizen`}</div>
 <div class="statement"><div><b>${who}</b><div>${proceeds(v)}</div></div>
 <div><b>Customer city</b><div>${amount(v, "culture")}</div></div></div>
 <div class="service-line">${svc ? picture(svc[0]) : picture("hub")}<div><b>${svc ? svc[1] + (supplied ? " active" : " waiting") : "Commercial Hub"}</b><small>${!svc ? "The Market buys clothing. Only the Temple can establish a Sacristan." : supplied ? benefit(key) : "Requires " + (supply === 0 && isLuxury ? "improved Base and Specialty Materials" : isLuxury ? "an improved Specialty Material" : "an improved Base Material") + "."}</small></div></div>
 ${route ? `<div class="route-line"><b>Additional route sale</b><div>${routeOn ? `${who} gets ${proceeds(1)}. Origin gets ${amount(1, "culture")} and ${amount(1, "amenity")}.` : route === 2 ? "The origin has a Tailors’ Quarter, so this route adds no bonus." : "Without local supply this seller gets no route bonus."}</div></div>` : ""}
 </div>`
}
export function sales({ population: n, buyer, venue, supply, route }) {
  const next = 5 * (Math.floor(n / 5) + 1)
  return `<div class="chart">
 <div class="chart-title"><div><div class="cap">Per sale · each yield</div>
 <h2>Every Citizen or every five?</h2></div>
 <div class="legend"><span>● Tailor</span><span>■ Fashion House</span></div></div>
 <div class="compare"><div class="plot">${graph(n)}</div>
 <div class="reading" aria-live="polite">
 <div class="cap">At ${n} ${n === 1 ? "Citizen" : "Citizens"}</div>
 <div><b>● Tailor</b><strong>${sale(n, false).toFixed(1)}</strong></div>
 <div><b>■ Fashion House</b><strong>${sale(n, true)}</strong></div>
 <p>${n === 30 ? "Six full groups of five. Move back one Citizen to see the last jump." : `${next - n} more ${next - n === 1 ? "Citizen" : "Citizens"} to the next jump at ${next}.`}</p>
 </div></div>
 <div class="slider"><label for="population">${picture("citizen", "coin")} Customer population</label><input id="population" type="range" min="1" max="30" value="${n}" step="1"><output for="population">${n}</output></div>
 <small>Each line applies separately to Production and Gold for the seller, and Culture for the customer’s city.</small></div>
 <div class="assumptions">
 <div><div class="cap">Improved materials</div>${choice("supply", ["None", "Base only", "Base + Specialty"], supply)}</div>
 <div><div class="cap">Incoming route</div>${choice("route", ["None", "Eligible origin", "Origin has Quarter"], route)}</div>
 </div>
 <div class="receipts">${receipt(false, n, buyer, supply, route)}${receipt(true, n, venue, supply, route)}</div>
 <p class="scope">These are two single-customer examples with Divine Right and Opera and Ballet unlocked. Each assumes one adjacent seller. Route bonuses are shown separately for each building. District adjacency, specialists and maintenance are excluded.</p>`
}
