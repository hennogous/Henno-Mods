import { base } from "../settings.mjs"

// Match by name, never by list position. The article owns the wording and order.
const portraits = {
  "Francesco di Marco Datini": "datini",
  "Yaezakiya Genroku": "genroku",
  "Oliver Evans": "evans",
  "Wang Zhen": "wang-zhen",
  "Harry Bailly": "bailly",
  "Li Shizhen": "li-shizhen",
  "Kılıç Ali Pasha": "kilic-ali",
  "Caterina Sforza": "sforza",
  "Lydia of Thyatira": "lydia",
  Jianzhen: "jianzhen",
  "Giuseppe Arcimboldo": "arcimboldo",
  "Tōshūsai Sharaku": "sharaku",
}

const districtIcons = {
  "City Center": "city",
  "Commercial Hub": "hub",
  Campus: "campus",
  Harbor: "harbor",
  Encampment: "encampment",
}

// Separate the roster's activation clause from the effect on the card.
// Great Artists and Great Prophets have no fixed CSC destination.
function cardDetails(html, designs) {
  const clause = /^(?:Activate|Retire) in an? <strong>([^<]+)<\/strong>( without a military unit)?(\. | to gain )/
  const match = html.match(clause)
  if (!match) {
    if (/^(Activate|Retire)\b/.test(html)) throw Error("Unrecognized Great Person destination: " + html)
    return { ability: html }
  }
  const [prefix, name, condition, ending] = match
  const quarter = Object.values(designs).find((q) => q.quarterName === name)
  const icon = quarter?.key ?? districtIcons[name]
  if (!icon) throw Error("Missing destination icon for " + name)
  return {
    destination: { name, icon, quarter: quarter?.key, condition: condition?.trim() },
    ability: (ending === " to gain " ? "Gain " : "") + html.slice(prefix.length),
  }
}

export function illustrateIntegrations($, designs) {
  const image = (name, width, height = width, alt = "") =>
    $('<img decoding="async">').attr({
      src: base + "images/integrations/" + name + ".webp",
      width, height, alt,
    })

  const table = $("#pantheons").nextUntil("h2", "table")
  const beliefs = $('<ul class="pantheons"></ul>')
  table.find("tbody tr").each((_, row) => {
    const cells = $(row).children("td")
    const quarter = cells.eq(1).find("a").attr("href")?.split("#")[1]
    if (!designs[quarter]) throw Error("Unknown Pantheon Quarter: " + quarter)
    const card = $('<li class="stat-box"></li>').append(image("pantheon-" + quarter, 256))
    for (const cell of cells) card.append($("<span></span>").append($(cell).contents()))
    beliefs.append(card)
  })
  table.replaceWith(beliefs)

  const people = []
  const lists = $("#great-people").nextUntil("h2", "ul").addClass("great-people")
  lists.children("li").each((_, item) => {
    const row = $(item)
    const name = row.children("strong").first().text()
    if (!portraits[name]) throw Error("No portrait mapped for " + name)
    const key = portraits[name]
    const portrait = image(key, 160).attr("loading", "lazy")
    const role = row.children("em").first().html()
    // Keep the full instruction in the roster.
    const details = row.clone()
    details.children("strong").first().remove()
    details.children("em").first().remove()
    details.children("br").remove()
    people.push({ key, name, role, portrait: portrait.attr("src"), ...cardDetails(details.html().trim(), designs) })
    row.wrapInner("<div></div>").prepend(portrait)
    row.append($('<button type="button" class="read-person" aria-haspopup="dialog"></button>')
      .attr({ "aria-controls": "card-" + key, "aria-label": "Read more about " + name }))
  })

  const moment = (key, title) =>
    $('<figure class="inline-image moment"></figure>').append(
      image(key, 456, 332, title).attr("loading", "lazy"),
    )
  $("#first-service").after(moment("first-service", "First Service"))
  for (const title of ["Splendid", "Thriving"]) {
    const kind = title.toLowerCase()
    const group = $('<div class="moment-series"></div>')
    for (const { key, quarterName } of Object.values(designs)) {
      const art = moment(kind + "-" + key, title + " " + quarterName)
      const caption = $("<figcaption></figcaption>").text(quarterName.replace(/ Quarter$/, " "))
      group.append(art.append(caption.append("<span>Quarter</span>")))
    }
    $("#" + kind + "-quarter").next("p").after(group)
  }
  return people
}
