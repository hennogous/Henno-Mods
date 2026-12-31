import { load } from "cheerio"
import { gallery } from "../screenshots.mjs"
import { pedia } from "./pedia.mjs"

// The leading facts end at maintenance. Quarter adjacency rules follow
// a divider, while building rules continue in the same Markdown list.
export function quarterArticle(q, html) {
  const $ = load(html, null, false)
  const { serviceBody, quarterFacts } = pedia(q)
  $("li.maintenance").each((i, end) => {
    const list = $(end).parent()
    const facts = $(end).prevAll("li").toArray().reverse().concat(end)
    const panel = $('<div class="stat-box"><h3>Traits</h3><dl></dl></div>')
    for (const fact of facts) {
      const row = $(fact)
      const html = (row.children("p").first().html() ?? row.html()).trim()
      const match = html.match(
        /^(Main yield focus:|Base cost:|Maintenance cost:|Costs|Requires|(?:Water Mill |Wind Mill )?Unlocks at)\s+(.+)$/i,
      )
      if (!match) throw Error("Unknown Quarter trait: " + row.text())
      const [, label, value] = match
      if (label === "Requires") {
        const options = value
          .replace(/^an? /, "")
          .replace(/ in the Quarter$/, "")
          .split(" or ")
        const icons = options.map((name) => {
          const required = q.first.find((b) => b.title === name)
          if (!required) throw Error("Missing prerequisite icon for " + name)
          const src = q.src(required.key)
          return `<span><img src="${src}" width="26" height="26" alt="">${name}</span>`
        })
        panel
          .find("dl")
          .append(
            `<div class="prerequisite"><dt>Required building</dt><dd>${icons.join("<small>or</small>")}</dd></div>`,
          )
        row.remove()
        continue
      }
      const term = label === "Costs" ? "Cost" : label.replace(/:$/, "")
      const alternate = label === "Unlocks at" && q.makers[i - 1]?.grandBuilding
      const alt = alternate ? ` data-grand-eras="${alternate.name}"` : ""
      panel.find("dl").append(`<div><dt>${term}</dt><dd${alt}>${value}</dd></div>`)
      row.remove()
    }

    if (i === 0) panel.append($("<small>").text(quarterFacts.construction))

    const layout = $('<div class="rule-section"><div class="rule-text"></div></div>')
    const portraits =
      i === 0 ? ["quarter"] : q.producers.filter((b) => b.i === i - 1).map((b) => b.key)
    const pictures = portraits.map(
      (key) =>
        `<div class="portrait"><img loading="lazy" src="${q.portrait(key)}" width="256" height="256" alt="${q.names[key]}"></div>`,
    )
    const factsColumn = $('<div class="rule-facts"></div>')
    factsColumn.append('<div class="portraits">' + pictures.join("") + "</div>", panel)
    layout.prepend(factsColumn)
    const rules = layout.find(".rule-text")
    const first = list.prev().is("p") && list.prev().prev().is("h2") ? list.prev() : list
    first.before(layout)
    if (i > 0) {
      const photos = gallery(q.id + "/" + q.makers[i - 1].key)
      // Inserting an empty fragment breaks Cheerio's nextAll() traversal below.
      if (photos) layout.after(photos)
    }
    if (!first.is("ul")) rules.append(first)
    if (list.children("li").length) {
      rules.append(list)
    } else {
      const divider = list.next("hr")
      rules.append(divider.next("ul"))
      divider.remove()
      list.remove()
    }

    // Leave ordinary exchanges, including incoming trade, in their original list.
    // The card and article render the same rules, with card links only in the dialog.
    const services = q.buyers.filter((b) => b.job && b.i === i - 1)
    if (services.length) {
      const unlock = rules
        .children("ul")
        .children("li")
        .filter((_, el) => $(el).text().trimStart().startsWith("At "))
      if (unlock.length !== 1)
        throw Error("Expected one Service unlock for " + q.id + " stage " + (i + 1))
      unlock.remove()
      rules.append('<div class="rule-services">' + serviceBody(services) + "</div>")
    }
  })
  // Let Astro insert the illustrated catalogue under the existing Markdown heading.
  const materials = $('h2[id="1-materials"]')
  if (materials.length !== 1) throw Error("Missing Materials heading for " + q.id)
  return {
    intro: gallery(q.id + "/quarter") + $.html(materials.prevAll().addBack()),
    details: $.html(materials.nextAll()),
  }
}
