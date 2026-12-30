import { base } from "../settings.mjs"

// Match by name, never by list position. The article owns the wording and order.
const portraits = {
  "Francesco di Marco Datini": ["datini", "tailors"],
  "Yaezakiya Genroku": ["genroku", "apothecaries"],
  "Oliver Evans": ["evans", "bakers"],
  "Wang Zhen": ["wang-zhen", "bakers"],
  "Harry Bailly": ["bailly", "bakers"],
  "Li Shizhen": ["li-shizhen", "apothecaries"],
  "Kılıç Ali Pasha": ["kilic-ali", "tailors"],
  "Caterina Sforza": ["sforza", "apothecaries"],
  "Lydia of Thyatira": ["lydia", "tailors"],
  Jianzhen: ["jianzhen", "apothecaries"],
  "Giuseppe Arcimboldo": ["arcimboldo", "tailors", "bakers"],
  "Tōshūsai Sharaku": ["sharaku", "tailors"],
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
    const [key, ...quarters] = portraits[name]
    const portrait = image(key, 160).attr("loading", "lazy")
    const role = row.children("em").first().html()
    // Keep activation conditions and yields identical in the list and the card.
    const details = row.clone()
    details.children("strong").first().remove()
    details.children("em").first().remove()
    details.children("br").remove()
    people.push({ key, name, role, quarters, portrait: portrait.attr("src"), ability: details.html().trim() })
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
