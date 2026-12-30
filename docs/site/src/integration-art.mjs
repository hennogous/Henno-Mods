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
    const quarter = cells.eq(1).find("a").attr("href").split("/").at(-2)
    if (!designs[quarter]) throw Error("Unknown Pantheon Quarter: " + quarter)
    const card = $('<li class="stat-box"></li>').append(image("pantheon-" + quarter, 256))
    for (const cell of cells) card.append($("<span></span>").append($(cell).contents()))
    beliefs.append(card)
  })
  table.replaceWith(beliefs)

  const lists = $("#great-people").nextUntil("h2", "ul").addClass("great-people")
  lists.children("li").each((_, item) => {
    const row = $(item)
    const name = row.children("strong").first().text()
    if (!portraits[name]) throw Error("No portrait mapped for " + name)
    row.wrapInner("<div></div>").prepend(image(portraits[name], 160).attr("loading", "lazy"))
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
}
