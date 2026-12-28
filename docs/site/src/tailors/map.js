import { amount, benefit, button, picture, proceeds, sale, serviceInfo } from "./shared.js"

// Each position has three states. A resource or district grants adjacency
// before its improvement or building can trade. Only Services require supply.
const sites = [
  ["cotton", "Cotton", "plantation", "Plantation"],
  ["silk", "Silk", "plantation", "Plantation"],
  ["theater", "Theater Square", "amphitheater", "Amphitheater"],
  ["holy", "Holy Site", "temple", "Temple"],
  ["hub", "Commercial Hub", "market", "Market"],
  ["harbor", "Harbor", "lighthouse", "Lighthouse"],
]
export function evaluate(tiles) {
  const [cotton, silk, theater, holy, hub, harbor] = tiles
  const base = cotton === 2,
    specialty = base && silk === 2
  return {
    production: tiles.slice(0, 2).filter(Boolean).length,
    gold: tiles.slice(2).filter(Boolean).length,
    base,
    specialty,
    services: [harbor === 2 && base, holy === 2 && base, theater === 2 && specialty],
  }
}
const places = ["NW", "NE", "E", "SE", "SW", "W"]
function hex(i, value) {
  const [key, name, detail, label] = sites[i]
  const next = [name, detail === "plantation" ? label + " on " + name : label, "Empty"][value]
  const classes = "hex pos" + i + " type" + i + " level" + value
  const face = `<span class="hex-face"><span class="hex-art">${picture(value ? key : "grass")}${value === 2 ? picture(detail, "badge") : ""}</span><b>${value ? name : "Empty"}</b><small>${["Add " + name, i < 2 ? "Unimproved" : "District only", label][value]}</small><span class="sr">. Change to ${next}</span></span>`
  return button("tile" + i, "tile", i, face, null, classes)
}
function inspect(i, level) {
  const [, name, detail, label] = sites[i]
  if (!level)
    return `This space is empty. Add ${name} to give the Quarter ${amount(1, i < 2 ? "production" : "gold")}.`
  if (i < 2) {
    const recipient = i ? "Fashion House" : "Textile Workshop"
    return `${name} gives the Quarter ${amount(1, "production")}. ${level === 1 ? "Improve it to start a sale to the " + recipient + "." : `Its Plantation earns ${proceeds(1)} and gives the ${recipient} ${amount(1, "culture")}.`}`
  }
  const fixed = detail === "lighthouse",
    yieldKey = fixed ? "production" : "culture"
  const seller = fixed ? "Textile Workshop" : i === 2 ? "Fashion House" : "Tailor",
    n = fixed ? 1 : sale(12, i === 2)
  return `The Quarter gets ${amount(1, "gold")}. The ${name} gets ${amount(1, yieldKey)}. ${level === 1 ? "Add the " + label + " to open a sale." : `The ${label} also brings the ${seller} ${proceeds(n)} and returns ${amount(n, yieldKey)} to the ${fixed ? "Lighthouse" : "customer’s city"}.`}`
}
const presets = [
  ["Bare site", "110000"],
  ["Built districts", "112222"],
  ["Full supply", "222222"],
]
export function mapView({ tiles, selected }) {
  const { production, gold, base, specialty, services } = evaluate(tiles)
  const rows = [5, 3, 2]
    .map((i, j) => {
      const [, district, key, buyer] = sites[i]
      const [job, title] = serviceInfo[key]
      const missing = [
        tiles[i] < 2 && buyer,
        !base && "improved Cotton",
        i === 2 && tiles[1] < 2 && "improved Silk",
      ].filter(Boolean)
      return `<details class="post ${services[j] ? "on" : ""}"><summary>${picture(job)}<span><b>${title}</b><small>${services[j] ? district : "Needs " + missing.join(" and ")}</small></span><strong>${services[j] ? "Active" : "Waiting"}</strong></summary><p>${benefit(key)}</p></details>`
    })
    .join("")
  return `<div class="presets"><span class="cap">Start with</span><div class="choices">${presets.map(([label, code], i) => button("preset" + i, "preset", code, label, tiles.join("") === code)).join("")}</div></div>
 <div class="plan"><div class="atlas">
 <div class="hexes">${tiles.map((v, i) => hex(i, v)).join("")}
 <div class="hex center"><div class="hex-face">${picture("quarter")}<b>Tailors’</b><small>Quarter</small></div></div></div>
 <div class="map-key">Select a tile to cycle through its three states</div></div>
 <div class="ledger" aria-live="polite">
 <div class="cap">Quarter adjacency</div>
 <div class="totals">${amount(production, "production")} ${amount(gold, "gold")}</div>
 <div class="cap">Local supply</div>
 <div class="supply-line">${picture("workshop")}${picture("tailor")}<b>Workshop &amp; Tailor</b><span>${base ? "Supplied" : "Needs Cotton"}</span></div>
 <div class="supply-line">${picture("fashion")}<b>Fashion House</b><span>${specialty ? "Supplied" : base ? "Needs Silk" : tiles[1] === 2 ? "Needs Cotton" : "Needs both"}</span></div>
 <div class="cap">Services · ${services.filter(Boolean).length} of 3</div>${rows}
 </div></div>
 <div class="inspect"><div class="cap">${selected < 0 ? "Try this" : places[selected] + " · " + sites[selected][1]}</div>
 <div>${selected < 0 ? (tiles.join("") === "212222" ? "Improve the Silk in the upper right. Watch the Stage Manager and the Quarter’s Production. Now remove the Cotton. Which Services survive?" : "Compare the built districts with full supply. The same districts pay the same fees, but the improvements unlock three Services.") : inspect(selected, tiles[selected])}</div></div>
 <p class="scope">Each customer city has 12 Citizens. The Quarter has all three buildings and the relevant civics are unlocked. The totals count only resource and district adjacency. Select a Service to see its benefits. Terrain, rivers and tile placement restrictions are outside this example.</p>`
}
