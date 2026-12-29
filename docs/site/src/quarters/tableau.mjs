import {
  art,
  buyers,
  cost,
  jobs,
  lines,
  makers,
  pair,
  pins,
  rate,
  resources,
  sale,
  specialist,
  y,
} from "./overview.mjs"

function trade(b) {
  const { key, title, district, host, i, job } = b
  return `<div class="order">
 ${pins(key, art(key) + `<span>${title}<small>${host}</small></span>`, lines[i], "customer")}
 ${pins(key, y("+" + makers[i].rate, makers[i].to), lines[i], "return")}
 ${job ? pins(job[0], art(job[0]) + `<span>${job[1]}<small>${job[2]}</small></span>`, lines[i], "post-name") + pins(job[0], jobs(i) + (district && i === 2 ? y("+1", "citizen") : ""), lines[i], "perks") : '<span class="no-job">Ordinary sale only</span>'}
 </div>`
}
export function ledger() {
  const inputs = `<div class="inputs">
 ${pins("base", `${resources()}<span><b>Base</b> → Workshop</span>`, "w t f")}
 ${pins("special", `${resources(true)}<span><b>Specialty</b> → Fashion House</span>`, "f")}
 ${pins("base", `Improvement ${pair()} <span>⇄</span> Buyer ${y("+1", "culture")}`, "w f")}
 ${pins("local", `Workshop ${pair()} <span>⇄</span> Each local buyer ${y("+1", "culture")}`, "w t f")}
 </div>`
  return (
    inputs +
    `<div class="trade-book">
 <div class="colnames"><span>Seller</span><span>Seller earns</span><span>Nearby customer</span><span>Gets</span><span>Service · Civic</span><span>Service yields</span></div>
 ${makers
   .map(
     (m, i) => `<div class="trade-group line${i}">
 ${pins(m.key, art(m.key, "portrait") + `<span><b>${m.title}</b><small>${m.unlock} · ${cost(m)}</small></span>`, lines[i], "seller")}
 ${pins(m.key, `<span>${pair(m.rate)}<small>${rate(i)}</small></span>`, lines[i], "payment")}
 <div class="order-list">${buyers
   .filter((b) => b.i === i)
   .map(trade)
   .join("")}</div></div>`,
   )
   .join("")}
 </div>
 <div class="fineprint">Count the customer city’s Citizens separately for each sale. Only complete groups of five count for the Fashion House. The Dockmaster bonus applies to Renaissance Era or earlier naval units.</div>
 <div class="staff">${[1, 2].map((i) => pins(makers[i].key, `<b>${makers[i].title}</b> ${specialist(i)} · ${y("+1", "amenity")} ${i === 1 ? "local" : "within 6 tiles"}`, lines[i])).join("")}</div>`
  )
}

function client(b) {
  const { key, title, job, i } = b
  return `<div class="client">${pins(key, art(key) + `<span>${title}${b.district ? "<small>" + b.host + "</small>" : ""}</span>`, lines[i])}
 <span>→</span>
 ${job ? pins(job[0], art(job[0]) + job[1], lines[i]) : "<small>Sale only</small>"}</div>`
}
export function cards() {
  return `<div class="deck">${makers
    .map((m, i) => {
      const branch = i
        ? pins(
            "local",
            `${art("workshop")} Requires Textile Workshop · ${y("+1", "culture")}`,
            lines[i] + " w",
            "require",
          )
        : pins("local", `Supplies Tailor &amp; Fashion House`, "w t f", "require")
      const property = i
        ? pins(
            m.key,
            `<span>${specialist(i)}</span><span>${y("+1", "amenity")} ${i === 1 ? "in this city" : "in all cities within 6 tiles"}</span>`,
            lines[i],
            "property",
          )
        : pins(
            "local",
            `<span>${pair()} per local buyer</span><span>Each buyer gets ${y("+1", "culture")}</span>`,
            "w t f",
            "property",
          )
      const material =
        i === 1
          ? ""
          : pins(
              i ? "special" : "base",
              `${resources(i === 2)} <span>${i ? "Specialty" : "Base"} improvement</span> ${y("+1", "culture")}`,
              lines[i],
              "feeding",
            )
      return `<section class="maker-card line${i}">
 ${pins(m.key, `<span class="card-pic">${art(m.key, "hero")}</span><span class="card-title"><small>${m.type} goods</small><b>${m.title}</b><span>${m.unlock} · ${cost(m)}</span></span>`, lines[i], "card-top")}
 <div class="inside">${branch}${material}${property}
 <div class="sale-block"><b>${rate(i)}</b> ${sale(i)}</div>
 <div class="client-names"><span>Customer</span><span>Service</span></div>
 ${buyers
   .filter((b) => b.i === i)
   .map(client)
   .join("")}
 <div class="svc-grant">${pins(buyers.find((b) => b.i === i && b.job).job[0], `<b>${m.civic}</b><span>${jobs(i)}</span>`, lines[i])}
 <small>${["Production toward Renaissance Era or earlier naval units.", "The Temple gains a Sacristan. The Market only buys goods.", "Each venue grants these yields. Only the Theater Square gains a Citizen slot."][i]}</small></div>
 </div></section>`
    })
    .join("")}</div>`
}
