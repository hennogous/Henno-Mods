import { amount, benefit, button, choice, picture, proceeds, sale, serviceInfo } from "./shared.js"

function tapestry([a, left], [b, right], out, back, active) {
  return `<div class="tapestry ${active ? "" : "broken"}">
 <div class="cameo"><div>${picture(a)}</div><b>${left}</b></div>
 <div class="shuttle"><span>${out}</span><i></i><i></i><span>${back}</span></div>
 <div class="cameo"><div>${picture(b)}</div><b>${right}</b></div></div>`
}
const steps = ["Materials", "Workshop", "Customer", "Service", "Trade route"]
export function story({ step, branch, improved, tier, silk, civic }) {
  const producer = branch ? ["fashion", "Fashion House"] : ["tailor", "Tailor"]
  const buyer = branch ? ["amphitheater", "Amphitheater"] : ["temple", "Temple"]
  const [job, title, unlock, host] = serviceInfo[buyer[0]]
  const supply = improved && (!branch || silk)
  const workshop = ["workshop", "Textile Workshop"]
  const cotton = choice("improved", ["Unimproved", "Improved"], improved)
  const material = tier + 1
  const price = sale(12, branch)
  const path = choice("branch", ["Tailor", "Fashion House"], branch)
  let scene, heading, copy, actions, outcome
  switch (step) {
    case 0:
      heading = "Cotton grows beside the Quarter"
      copy =
        "The resource alone gives the Tailors’ Quarter +1 Production. Build a Plantation and the Textile Workshop can buy its Cotton."
      scene = tapestry(
        [
          "cotton",
          improved
            ? ["Cotton Plantation", "Cotton Industry", "Cotton Corporation"][tier]
            : "Cotton",
        ],
        workshop,
        improved ? "Cotton" : "No sale",
        improved ? "Payment" : "No payment",
        improved,
      )
      actions =
        cotton +
        (improved
          ? `<div class="upgrade"><small>Monopolies &amp; Corporations</small>${choice("tier", ["Standard", "Industry", "Corporation"], tier)}</div>`
          : "")
      outcome = improved
        ? `The improvement earns ${proceeds(material)}. The Workshop receives ${amount(material, "culture")}. The resource still gives the Quarter its original +1 Production.`
        : "The Quarter keeps its placement bonus. The Workshop gets no Culture from Cotton, and this Quarter has no local Base Material supply."
      break
    case 1:
      heading = "Who takes the cloth?"
      copy =
        "Construction unlocks the Textile Workshop. It can supply two local buildings independently. You can build either one first, or build both and make both sales."
      scene = tapestry(workshop, producer, "Cloth", "Payment", true)
      actions = path
      outcome = `The Workshop receives ${proceeds(1)} and the ${producer[1]} receives ${amount(1, "culture")}. ${branch ? "Humanism unlocks the Fashion House. It can also buy Silk from an adjacent Plantation." : "Guilds unlocks the Tailor. It adds one Amenity in the city."} This local exchange works even without improved Cotton.`
      break
    case 2:
      heading = branch ? "Costumes for the stage" : "Vestments for the Temple"
      copy = `The ${buyer[1]} stands next to the Quarter. Its city has 12 Citizens. ${branch ? "The Fashion House counts two complete groups of five. The other two Citizens do not yet add another group." : "The Tailor counts every Citizen, earning a tenth of each yield per person."}`
      scene = tapestry(producer, buyer, branch ? "Costumes" : "Vestments", "Payment", true)
      actions = path
      outcome = `The ${producer[1]} earns ${proceeds(price)}. The customer’s city gains ${amount(price, "culture")}. This sale works even if the ${producer[1]} lacks local materials.`
      break
    case 3: {
      const ready = supply && civic
      heading = `A job for a ${title}`
      copy = `The same sale can support a profession in the ${host}. The ${producer[1]} needs ${branch ? "both improved Cotton and improved Silk" : "improved Cotton"} in this example. The city also needs ${unlock}.`
      scene = tapestry(
        buyer,
        [job, title],
        ready ? "Service" : "Waiting",
        ready ? "Active" : "Inactive",
        ready,
      )
      actions = `<div class="checks">${button("base", "improved", 1 - improved, "Improved Cotton", !!improved)}${branch ? button("silk", "silk", 1 - silk, "Improved Silk", !!silk) : ""}${button("unlock", "civic", 1 - civic, unlock, !!civic)}</div>`
      outcome = ready
        ? benefit(buyer[0])
        : `Still needed — ${[!improved && "improve the Cotton", branch && !silk && "improve the Silk", !civic && "unlock " + unlock].filter(Boolean).join(" and ")}. The ordinary sale continues.`
      break
    }
    case 4:
      heading = "An order from another city"
      copy = `One incoming trade route reaches the city. Its origin has no Tailors’ Quarter. The ${producer[1]} can sell along the route even without an adjacent customer. This example counts only this seller.`
      scene = tapestry(
        producer,
        ["trader", "Origin city"],
        supply ? "Goods" : "No goods",
        supply ? "Payment" : "No payment",
        supply,
      )
      actions = `<div class="checks">${button("routeBase", "improved", 1 - improved, "Improved Cotton", !!improved)}${branch ? button("routeSilk", "silk", 1 - silk, "Improved Silk", !!silk) : ""}</div>`
      outcome = supply
        ? `The ${producer[1]} earns ${proceeds(1)}. The origin gains ${amount(1, "culture")} and ${amount(1, "amenity")}. The Service civic is unnecessary for this sale.`
        : "This seller lacks local supply. The route brings no bonus from this building. Adjacent customers still buy as usual."
      break
  }
  return `<nav class="stitch" aria-label="Story chapters">${steps.map((s, i) => button("step" + i, "step", i, `<span>${i + 1}</span>${s}`, step === i)).join("")}</nav>
 ${scene}
 <div class="story-body"><div><div class="cap">Chapter 0${step + 1} / 05</div>
 <h2>${heading}</h2><p>${copy}</p></div>
 <div class="try">${actions}<p aria-live="polite">${outcome}</p></div></div>
 <div class="turn">${step ? button("prev", "step", step - 1, "← Back") : ""}
 ${button("next", "step", (step + 1) % 5, step === 4 ? "Return to Cotton ↺" : steps[step + 1] + " →", null, "primary")}</div>`
}
