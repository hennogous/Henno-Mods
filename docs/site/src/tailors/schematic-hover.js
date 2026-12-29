// Each row is one exchange and its labels. Only expand rows containing the
// hovered part itself. For instance, the Market must not light up the Temple
// just because the Tailor sells to both.
const exchanges = [
  "base baseSupply workshop",
  "special specialSupply fashion",
  "mode baseMode base",
  "mode specialMode special",
  "quarter baseBorder base",
  "quarter specialBorder special",
  "quarter river",
  "quarter harborBonus harbor",
  "quarter hubBonus hub",
  "quarter holyBonus holy",
  "quarter theaterBonus theater",
  "quarter ruralBonus rural lights",
  "quarter boroughBonus borough lights",
  "workshop tailorLocal tailor",
  "workshop fashionLocal fashion",
  "tailor tailorTrade routes",
  "fashion fashionTrade routes",
  "tailor tailorWorkers specialists",
  "fashion fashionWorkers specialists",
  "workshop lighthouseSale lighthouse naval dock",
  "tailor marketSale market",
  "tailor templeSale temple divine sacristan",
  "fashion fashionSale amphitheaterSale amphitheater opera stage",
  "fashion fashionSale wonderStem bolshoiSale bolshoi opera wonderUnlock",
  "fashion fashionSale wonderStem lowerStem broadwaySale broadway opera wonderUnlock",
  "fashion fashionSale wonderStem lowerStem sydneySale sydney opera wonderUnlock",
].map((row) => row.split(" "))

// Each transaction includes both directions, the attached amounts, and its hit area.
// A sale to several venues shares one stem and splits into four branches.
export const transactionParts = new Set([
  "baseSupply",
  "specialSupply",
  "baseMode",
  "specialMode",
  "mode",
  "routes",
  "tailorLocal",
  "fashionLocal",
  "tailorTrade",
  "fashionTrade",
  "lighthouseSale",
  "marketSale",
  "templeSale",
  "fashionSale",
  "wonderStem",
  "lowerStem",
  "amphitheaterSale",
  "bolshoiSale",
  "broadwaySale",
  "sydneySale",
])

// The improvement multipliers affect material exchanges only. A Service
// can also point to the district where its Citizen slot is added.
const context = {
  mode: ["baseSupply", "workshop", "specialSupply", "fashion"],
  baseMode: ["baseSupply", "workshop"],
  specialMode: ["specialSupply", "fashion"],
  dock: ["harbor"],
  sacristan: ["holy"],
  stage: ["theater"],
}

// Services remain visible when their sales arrows are switched off.
const serviceLinks = new Set(["dock", "sacristan", "stage", "wonderUnlock"])
export function connections(key, { transactions = true, adjacencies = true, yields = true } = {}) {
  if (!transactions && transactionParts.has(key)) return new Set()
  const keep = new Set(context[key])
  for (const row of exchanges) {
    if (!row.includes(key)) continue
    if (!adjacencies && row[0] === "quarter") continue
    if (!yields && row.includes("specialists")) continue
    if (
      !transactions &&
      row.some((id) => transactionParts.has(id)) &&
      !row.some((id) => serviceLinks.has(id))
    )
      continue
    for (const id of row) {
      if (transactions || !transactionParts.has(id)) keep.add(id)
    }
  }
  return keep
}

export function watchSchematic(svg) {
  const parts = svg.querySelectorAll("[data-part]")
  const settings = svg.closest(".schematic").querySelector(".layers")
  const layers = { transactions: true, adjacencies: true, yields: true }
  settings?.addEventListener("change", ({ target }) => {
    layers[target.name] = target.checked
    svg.classList.toggle("hide-" + target.name, !target.checked)
    show()
  })
  let active = ""
  function show(key = "") {
    if (active === key) return
    const keep = connections(key, layers)
    // With adjacencies off, a lone district has no visible connections.
    if (!keep.size) key = ""
    active = key
    svg.classList.toggle("tracing", !!key)
    for (const part of parts) {
      const id = part.dataset.part
      part.classList.toggle("related", keep.has(id))
      part.classList.toggle("source", key === id)
    }
  }
  // Pointer events are deliberately transient. A tap never pins a selection.
  svg.addEventListener("pointerover", (event) => {
    if (event.pointerType === "touch") return
    show(event.target.closest("[data-part]")?.dataset.part)
  })
  for (const type of ["pointerleave", "pointercancel"]) svg.addEventListener(type, () => show())
  window.addEventListener("blur", () => show())
}
