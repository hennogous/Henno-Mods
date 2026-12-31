// Each row is one exchange and its labels. Only expand rows containing the
// hovered part itself. For instance, the Market must not light up the Temple
// just because the Tailor sells to both.
// Build each branch from the same producers and customers as the cards.
export function graph({ id, first, makers, buyers, mills }) {
  const suppliers = first.map((m) => m.key)
  if (mills) suppliers.push("mills")
  const [, consumer, specialty] = makers.map((m) => m.key)
  const exchanges = [
    ["base", "baseSupply", ...suppliers],
    ["special", "specialSupply", specialty],
    ["mode", "baseMode", "base"],
    ["mode", "specialMode", "special"],
    ["quarter", "baseBorder", "base"],
    ["quarter", "specialBorder", "special"],
    ["quarter", "river", ...(mills ? ["water"] : [])],
    ["quarter", "ruralBonus", "rural", "lights"],
    ["quarter", "boroughBonus", "borough", "lights"],
  ]
  if (mills) exchanges.push(["quarter", "hills", "wind"])
  const transactions = ["mode", "baseMode", "specialMode", "baseSupply", "specialSupply", "routes"]
  if (mills) {
    const storekeeper = buyers.find((buyer) => buyer.i === 0 && buyer.job).job[0]
    exchanges.push([...suppliers, storekeeper, "flourTrade", "routes"])
    transactions.push("flourTrade")
  }
  for (const key of [consumer, specialty]) {
    exchanges.push(
      [...suppliers, key + "Local", key],
      [key, key + "Trade", "routes"],
      [key, key + "Workers", "specialists"],
    )
    transactions.push(key + "Local", key + "Trade")
  }
  const context = {
    mode: ["baseSupply", ...suppliers, "specialSupply", specialty],
    baseMode: ["baseSupply", ...suppliers],
    specialMode: ["specialSupply", specialty],
  }
  const services = []
  for (const b of buyers) {
    if (b.district) exchanges.push(["quarter", b.district + "Bonus", b.district])
    const row = b.i ? [makers[b.i].key] : [...suppliers]
    const branches = [b.key + "Sale"]
    if (b.i === 2 && id !== "apothecaries") {
      branches.push(specialty + "Sale")
      if (!b.district || b.key === "wheel" || b.key === "conservatory") branches.push("wonderStem")
      if (["sydney", "broadway"].includes(b.key)) branches.push("lowerStem")
    }
    transactions.push(...branches)
    row.push(...branches, b.key)
    if (b.job) {
      const service = !b.district ? "wonderUnlock" : b.key === "amphitheater" ? "stage" : b.job[0]
      row.push(makers[b.i].unlockIcon, service)
      if (mills && b.i === 2 && b.district !== "garden") row.push("leisureUnlock")
      services.push(service)
      if (b.district) context[service] = [b.district]
    }
    exchanges.push(row)
  }
  return { exchanges, transactions, services, context }
}
export function connections(
  { exchanges, transactions: parts, services, context },
  key,
  { transactions = true, adjacencies = true, yields = true } = {},
) {
  const transactionParts = new Set(parts)
  const serviceLinks = new Set(services)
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
  if (key === "water") keep.delete("wind")
  if (key === "wind") keep.delete("water")
  return keep
}

export function watchSchematic(svg) {
  const links = JSON.parse(svg.dataset.graph)
  const parts = svg.querySelectorAll("[data-part]")
  const settings = svg.closest("main").querySelector(".layers")
  const layers = { transactions: true, adjacencies: true, yields: true }
  settings?.addEventListener("change", ({ target }) => {
    if (!Object.hasOwn(layers, target.name)) return
    layers[target.name] = target.checked
    svg.classList.toggle("hide-" + target.name, !target.checked)
    show()
  })
  let active = ""
  function show(key = "") {
    if (active === key) return
    const keep = connections(links, key, layers)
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
