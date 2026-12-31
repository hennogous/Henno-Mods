import medallion from "./ui/CSC_ServiceMedallion.webp?url"

// Use the 2318 × 1725 coordinate system of the original Tailors’ drawing.
export function illustration(q, links) {
  const { buyers, makers, resourceList, focus, mills } = q
  const transactionParts = new Set(links.transactions)
  const perCitizen = makers[1].rate + "n"
  const group = "(n/" + makers[2].interval + ")"
  const bonus = (key) => buyers.find((b) => b.key === key).benefit
  const apoth = q.id === "apothecaries"
  // All dimensions, including labels and arrowheads, scale with the viewBox.
  const label = (x, y, s, size = 26, style = "", alternate) =>
    `<text x="${x}" y="${y}" font-size="${size}" class="${style}"` +
    (alternate ? ` data-grand-eras="${alternate}"` : "") + `>${s}</text>`
  const icon = (x, y, k, d, alternate) =>
    `<image x="${x - d / 2}" y="${y - d / 2}" width="${d}" height="${d}" href="${q.src(k)}"` +
    (alternate ? ` data-grand-eras="${alternate}"` : "") + "/>"
  const translate = (x, y, s) => `<g transform="translate(${x} ${y})">${s}</g>`
  // Match the lens badge in the building cards. Centre the whole pair using
  // its rendered SVG bounds, including the actual width of the serif name.
  function serviceName(x, y, [key, name], size = 26) {
    const badge =
      `<image href="${medallion}" width="36" height="36" y="-26" aria-hidden="true"/>` +
      icon(18, -8.5, key, 24)
    const pair = `<g class="service-pair" data-service="${key}">${badge}${label(41, 0, name, size, "subtitle")}</g>`
    return `<g class="job-name">${translate(x, y, pair)}</g>`
  }
  // A part keeps a label, its icons and the relevant line together. Transparent
  // padding bridges the spaces between small marks without changing the drawing.
  function part(id, body, area) {
    const pad = area
      ? `<rect x="${area[0]}" y="${area[1]}" width="${area[2]}" height="${area[3]}" fill="transparent"/>`
      : ""
    const layer = transactionParts.has(id) ? ' class="transaction-layer"' : ""
    return `<g data-part="${id}"${layer}>${pad}${body}</g>`
  }
  const adjacencyLayer = (body) => `<g class="adjacency-layer">${body}</g>`
  const yieldLayer = (body) => `<g class="yield-layer">${body}</g>`
  function amount(x, y, n, k, size = 27) {
    const value = typeof n === "number" && n < 0 ? "−" + -n : "+" + n
    const offset = ((value.length * 0.54 - 0.98) * size) / 2
    return yieldLayer(
      translate(
        x,
        y,
        `<text x="${offset - 4}" y="${size * 0.34}" class="value" font-size="${size}" text-anchor="end">${value}</text>${icon(offset + size * 0.59, 0, k, size * 1.12)}`,
      ),
    )
  }
  const pair = (x, y, n = 1, size = 27) =>
    amount(x, y - 17, n, "production", size) + amount(x, y + 17, n, "gold", size)
  const band = (x, y, angle, k, len = 102) =>
    `<path transform="translate(${x} ${y}) rotate(${angle}) scale(${len / 100} 1)" class="band ${k}" d="M0 0L79 -5L79 -12L100 0L79 12L79 5Z"/>`
  function path(d, style = "sale", both = true) {
    return `<path d="${d}" stroke="transparent" stroke-width="24" fill="none"/><path class="line ${style}" d="${d}" ${both ? 'marker-start="url(#pin-' + style + ')"' : ""} marker-end="url(#pin-${style})"/>`
  }
  const rule = (x, y, w) => `<path class="rule" d="M${x} ${y}h${w}"/>`
  // Centre a 36-unit badge between the divider and the panel's inset rim.
  const serviceHeight = 12 + 36 + 12 + 7
  const serviceRow = (y, job) => rule(1980, y, 281) + serviceName(2121, y + 38, job, 25)
  // Curved inner corners echo the inset rim of the Government policy cards.
  function rim(x, y, w, h, r) {
    return `M${x + r} ${y}h${w - 2 * r}a${r} ${r} 0 0 0 ${r} ${r}v${h - 2 * r}a${r} ${r} 0 0 0 -${r} ${r}h-${w - 2 * r}a${r} ${r} 0 0 0 -${r} -${r}v-${h - 2 * r}a${r} ${r} 0 0 0 ${r} -${r}Z`
  }
  function panel(x, y, w, h, kind = "frame") {
    const simple = kind === "inset" || kind === "optional"
    return translate(
      x,
      y,
      `<rect class="panel ${kind}" width="${w}" height="${h}" rx="${simple ? 9 : 14}" fill="none"/>${simple ? "" : `<path class="rim ${kind}" d="${rim(7, 7, w - 14, h - 14, 10)}"/>`}`,
    )
  }
  // Keep the improvements and their arrows fixed. Only the resource end
  // grows, as far as the outer edge of the district boxes on that side.
  function materialLayout(special) {
    const resources = resourceList(special ? "specialty" : "base")
    const standard = resources.filter((e) => !e.mod)
    const mods = resources.filter((e) => e.mod)
    const rows = mods.length > 8 ? [mods.slice(0, 8), mods.slice(8)] : [mods]
    const columns = Math.max(standard.length, ...rows.map((row) => row.length))
    const extra = columns > 5 ? Math.min(columns * 72 - 315, special ? 280 : 255) : 0
    return { standard, rows, extra }
  }
  const baseLayout = materialLayout(false)
  const specialtyLayout = materialLayout(true)
  function materials(special) {
    const layout = special ? specialtyLayout : baseLayout
    const width = 644 + layout.extra
    const x = special ? 1356 : 318 - layout.extra,
      split = special ? 1554 : 765,
      ix = special ? 1456 : 862
    const imps = q.improvements[+special]
    return (
      panel(x, 59, width, 260) +
      label(
        x + width / 2,
        104,
        special ? "Specialty materials" : "Base materials",
        30,
        "headline",
      ) +
      rule(x + 16, 118, width - 32) +
      `<path class="rule" d="M${split} 129V298"/>` +
      resourceRows(special ? split : x, layout) +
      label(ix, 149, "Improvements", 23, "subtitle") +
      imps
        .map((k, i) =>
          icon(
            ix + (i === 2 || imps.length === 1 ? 0 : i === 0 ? -41 : 41),
            imps.length <= 2 ? 232 : i === 2 ? 269 : 193,
            k,
            70,
          ),
        )
        .join("")
    )
  }
  function resourceRows(x, { standard, rows, extra }) {
    const dense = rows.length > 1
    function row(entries, y) {
      const spacing = Math.min(73, (315 + extra) / entries.length)
      return entries
        .map(({ id, key, title, animal }, i) => {
          const cx = x + 276 + extra / 2 + (i - (entries.length - 1) / 2) * spacing
          const size = Math.min(spacing - 2, dense ? 53 : 66)
          return (
            `<g data-resource="${id}" role="img" aria-label="${title}"><title>${title}</title>` +
            icon(cx, y, key, size) +
            (animal ? label(cx + size * 0.36, y - size * 0.34 + 13, "*", 32, "animal-mark") : "") +
            "</g>"
          )
        })
        .join("")
    }
    return (
      label(x + 70, dense ? 160 : 181, "Standard", 24, "subtitle") +
      row(standard, dense ? 152 : 173) +
      rule(x + 22, dense ? 182 : 215, 402 + extra) +
      label(x + 70, dense ? 254 : 269, "Mods", 25, "subtitle") +
      rows.map((entries, i) => row(entries, dense ? 214 + i * 57 : 261)).join("")
    )
  }
  function inputs() {
    return (
      part("base", materials(false)) +
      part("special", materials(true)) +
      part(
        "mode",
        panel(1074, 59, 182, 260, "optional") +
          label(1165, 98, "Optional from", 21, "muted") +
          label(1165, 127, "Monopolies &amp;", 22) +
          label(1165, 155, "Corporations", 22) +
          icon(1134, 208, "industry", 53) +
          icon(1134, 266, "corporation", 53) +
          yieldLayer(label(1200, 217, "×2", 29) + label(1200, 275, "×3", 29)),
      ) +
      part("baseMode", path("M1074 239H965", "mode", false)) +
      part("specialMode", path("M1256 239H1353", "mode", false)) +
      [855, 1456]
        .map((x) =>
          part(
            x === 855 ? "baseSupply" : "specialSupply",
            path(`M${x} 324V539`) + pair(x + 55, 376) + amount(x + 55, 500, 1, focus),
            [x - 12, 324, 113, 215],
          ),
        )
        .join("") +
      adjacencyLayer(
        part(
          "baseBorder",
          band(658, 337, 90, "production", 86) + amount(595, 380, 1, "production"),
          [554, 332, 125, 94],
        ) +
          part(
            "specialBorder",
            band(1654, 337, 90, "production", 86) + amount(1717, 380, 1, "production"),
            [1633, 332, 125, 94],
          ) +
          (mills
            ? part(
                "river",
                label(434, 360, "Water Mill", 24, "subtitle") +
                  icon(390, 400, "river", 66) +
                  amount(465, 400, 1, "production") +
                  yieldLayer(label(432, 449, "per 2 segments", 22, "muted")),
                [351, 336, 165, 122],
              ) +
              part(
                "hills",
                label(618, 482, "Wind Mill", 24, "subtitle") +
                  icon(580, 520, "hills", 59) +
                  amount(656, 520, 1, "production") +
                  yieldLayer(label(618, 570, "on Hills", 22, "muted")),
                [543, 456, 161, 120],
              )
            : part(
                "river",
                label(447, 369, "River", 26, "subtitle") +
                  icon(403, 411, "river", 76) +
                  amount(485, 411, 1, "production") +
                  yieldLayer(label(447, 478, "per 2 segments", 22, "muted")),
                [358, 342, 171, 140],
              )),
      )
    )
  }
  function producer(i, x, y) {
    const m = makers[i]
    const lines = m.key === "workshop" ? ["Textile", "Workshop"] : [m.title]
    const size = i === 2 ? 28 : 32
    return translate(
      x,
      y,
      panel(-115, 0, 230, 271, "policy") +
        '<g class="producer-name">' +
        icon(0, 72, m.key, 105) +
        lines
          .map((name, j) =>
            label(0, (!i && lines.length === 1 ? 180 : 161) + j * 33, name, size, "headline"),
          )
          .join("") +
        "</g>" +
        (i ? amount(-46, 192, m.amenities, "amenity") + amount(46, 192, m.slots, "citizen") : "") +
        yieldLayer(rule(-91, 211, 182)) +
        amount(0, 238, -m.maintenance, "gold"),
    )
  }
  function millPanel() {
    return (
      '<g class="mill-panel">' +
      translate(
        855,
        545,
        part(
          "mills",
          panel(-115, 0, 230, 271, "policy") +
            label(48, 113, "or", 22, "headline") +
            yieldLayer(rule(-91, 211, 182)) +
            amount(0, 238, -makers[0].maintenance, "gold"),
        ) +
          q.first
            .map((m, i) => {
              const y = i ? 157 : 57
              return part(m.key, buildingRow(0, y, m, 83, 27, m.title.split(" "), "headline"), [
                -108,
                y - 46,
                216,
                92,
              ])
            })
            .join(""),
      ) +
      "</g>"
    )
  }
  function quarter() {
    const local =
      part(
        makers[2].key + "Local",
        path("M976 681H1335") + pair(1041, 630) + amount(1278, 646, 1, focus),
        [976, 588, 358, 104],
      ) +
      part(
        makers[1].key + "Local",
        path("M855 822V984") + pair(792, 861) + amount(792, 948, 1, focus),
        [744, 821, 123, 164],
      )
    const trade =
      part(
        "routes",
        panel(1080, 812, 153, 156, "inset") +
          icon(1156, 857, "trader", 67) +
          label(1156, 915, "Trade routes", 22) +
          label(1156, 943, "to the city", 22),
      ) +
      (mills
        ? part(
            "flourTrade",
            path("M976 797L1080 849", "trade") +
              pair(1028, 765, 1, 24) +
              amount(1029, 863, 1, focus, 24) +
              label(1156, 757, "Flour", 22) +
              label(1156, 785, "With Storekeeper", 19, "muted"),
            [977, 727, 268, 74],
          )
        : "") +
      part(
        makers[2].key + "Trade",
        path("M1234 813L1335 752", "trade") +
          pair(1278, 726, 1, 24) +
          amount(1283, 824, 1, focus, 24) +
          amount(1283, 856, 1, "amenity", 24),
        [1236, 700, 98, 176],
      ) +
      part(
        makers[1].key + "Trade",
        path("M1080 964L977 1018", "trade") +
          pair(1030, 1057, 1, 24) +
          amount(1029, 910, 1, focus, 24) +
          amount(1029, 942, 1, "amenity", 24),
        [980, 890, 96, 199],
      )
    const workers =
      part(
        "specialists",
        panel(1062, 1052, 189, 211, "inset") +
          icon(1156, 1090, "citizen", 43) +
          label(1156, 1139, "Specialists", 23, "subtitle"),
      ) +
      [1, 2]
        .map((i) => {
          const y = i === 1 ? 1175 : 1224
          return part(
            makers[i].key + "Workers",
            icon(1094, y, makers[i].key, 42) +
              makers[i].specialists
                .map(([n, key], j) => amount(1150 + j * 62, y, n, key, 22))
                .join(""),
            [1063, y - 24, 187, 48],
          )
        })
        .join("")
    return (
      part(
        "quarter",
        `<rect class="quarter-fill" x="530" y="445" width="1257" height="911" rx="76" fill="none" stroke="#9081b5" stroke-width="4"/>
 <rect class="quarter-edge" x="541" y="456" width="1235" height="889" rx="67" fill="none" stroke="#aba3d5" stroke-width="1.5" opacity=".6"/>`,
      ) +
      (mills ? millPanel() : part(makers[0].key, producer(0, 855, 545))) +
      part(makers[1].key, producer(1, 855, 990)) +
      part(makers[2].key, producer(2, 1456, 545)) +
      local +
      trade +
      yieldLayer(workers) +
      part(
        "quarter",
        icon(1457, 985, "quarter", 190) +
          label(1457, 1136, q.quarterName.split(" ")[0], apoth ? 37 : 45, "headline") +
          label(1457, 1190, "Quarter", 45, "headline") +
          yieldLayer(
            label(1420, 1260, "Main yield focus", 26, "muted") + icon(1558, 1250, focus, 43),
          ),
        [1308, 884, 300, 408],
      )
    )
  }

  // The customer sits inside its district. The narrow, coloured pair of arrows
  // is the district exchange, separate from the building sale.
  // Share each district's icon and text centre with its entire exchange.
  const districtY = (y, reverse = false) => y + (reverse ? 64 : 196)
  function sideBonus(id, x, y, yieldKey, east = false) {
    const dx = east ? 51 : -51
    return part(
      id,
      band(x - dx, y - 14, east ? 0 : 180, yieldKey) +
        band(x + dx, y + 14, east ? 180 : 0, "gold") +
        amount(x, y - 53, 1, yieldKey) +
        amount(x, y + 53, 1, "gold"),
      [x - 65, y - 77, 130, 154],
    )
  }
  // Lay out the pair from its left edge. SVG fill-box translates the whole
  // row by half its rendered width, including the widest line of the name.
  function buildingRow(cx, y, b, diameter, size, lines = [b.title], style = "") {
    const gap = 14
    const text = lines
      .map((line, i) =>
        label(diameter + gap, y + 9 + (i - (lines.length - 1) / 2) * 30, line, size, style),
      )
      .join("")
    return translate(
      cx,
      0,
      '<g class="building-row">' +
        icon(diameter / 2, y, b.key, diameter) +
        '<g class="building-name">' +
        text +
        "</g></g>",
    )
  }
  function customerBox(b, x, y) {
    return part(
      b.key,
      panel(x, y - 56, 267, 113, "inset") +
        buildingRow(
          x + 267 / 2,
          y,
          b,
          76,
          ["amphitheater", "conservatory"].includes(b.key) ? 24 : 27,
        ),
    )
  }
  function district(b, x, y, reverse = false) {
    const by = reverse ? y + 174 : y + 80,
      dy = districtY(y, reverse)
    const names = reverse ? b.host.split(" ") : [b.host]
    return (
      part(b.district, panel(x, y, 319, reverse ? 260 : 254)) +
      customerBox(b, x + 26, by) +
      part(
        b.district,
        icon(x + 65, dy, b.district, 77) +
          names
            .map((s, i) => label(x + 205, dy + (reverse ? -6 + i * 30 : 9), s, 26, "subtitle"))
            .join(""),
      )
    )
  }
  function civic(x, y, { unlockIcon: key, civic: name, grandService: alternate }) {
    const lines = ["faires", "naval", "opera"].includes(key) ? name.split(/ (?=\S+$)/) : [name]
    if (alternate && lines.length !== 1) throw Error("Review Grand Eras line breaks for " + key)
    return part(
      key,
      panel(x - 90, y, 180, lines.length === 1 ? 122 : 147, "civic") +
        icon(x, y + 42, key, 58, alternate?.art) +
        lines.map((s, i) =>
          label(x, y + 100 + i * 28, s, 25, "headline civic-name", alternate?.name),
        ).join(""),
    )
  }
  // A +1 and its icon span 59 drawing units. Keep a 13-unit gap, allowing
  // extra room for percentages and the Surgeon's text-only healing bonus.
  function benefits(x, y, { value: n, icon: yieldKey, person, points, slots }) {
    const step = 72
    const percent = String(n).endsWith("%")
    // Percentage labels extend three units farther left than amount() estimates.
    const extra = percent ? 17 : yieldKey ? 0 : 8
    return (
      (yieldKey
        ? amount(x - step + (percent ? 3 : 0), y, n, yieldKey, 25)
        : yieldLayer(label(x - step, y + 8, "+" + n, 25))) +
      amount(x + extra, y, points, person, 25) +
      amount(x + extra + step, y, slots, "citizen", 25)
    )
  }
  // Keep the shared effects in one hover target on the civic connector.
  // The missing segment returns when the Yields layer is switched off.
  function sharedUnlock(key, from, to, effect) {
    const { slots, value, icon, points, person } = effect
    const y = (from + to) / 2
    const gap = Math.sign(to - from) * 23
    return part(
      key,
      path(`M2121 ${from}V${y - gap}M2121 ${y + gap}V${to}`, "service", false) +
        `<path class="line service yield-bridge" d="M2121 ${y - gap}V${y + gap}"/>` +
        (slots
          ? benefits(2121, y, effect)
          : amount(2080, y, value, icon, 25) + amount(2162, y, points, person, 25)),
      [1980, y - 25, 282, 50],
    )
  }
  function innkeeper() {
    return (
      civic(221, 1465, makers[1]) +
      part(
        "inn",
        path("M221 1310V1240", "service", false) +
          serviceName(221, 1352, buyers[1].job, 27) +
          benefits(221, 1395, bonus("market")) +
          '<path class="line service" d="M221 1422V1461"/>',
        [65, 1270, 319, 192],
      )
    )
  }
  function west() {
    const [light, market] = buyers
    // Leave space below an extended Base panel by shortening the civic connector.
    const offset = baseLayout.extra ? 14 : 0
    const harbor =
      civic(221, 321 + offset, makers[0]) +
      district(light, 63, 600) +
      part(
        light.job[0],
        '<path class="line service" d="M221 ' +
          ((apoth || mills ? 447 : 471) + offset) +
          'V479"/>' +
          serviceName(221, 509, light.job) +
          (mills
            ? amount(180, 539, light.benefit.value, light.benefit.icon, 25) +
              amount(262, 539, light.benefit.points, light.benefit.person, 25) +
              yieldLayer(label(221, 574, "Food per flour export at origin", 19, "muted"))
            : benefits(221, 537, light.benefit) +
              (apoth
                ? ""
                : yieldLayer(label(221, 574, "Naval units through Renaissance", 20, "muted")))) +
          path("M221 " + (apoth ? 565 : 583) + "V620", "service", false),
        [39, 470, 352, 123],
      ) +
      part(
        light.key + "Sale",
        path("M360 681H734") +
          amount(452, 645, makers[0].rate, makers[0].to) +
          pair(656, 630, makers[0].rate),
        [386, 592, 348, 104],
      )
    const sales =
      district(market, 63, 1004, true) +
      part(
        "marketSale",
        path("M360 1178H734") +
          amount(452, 1217, perCitizen, makers[1].to, 25) +
          pair(645, 1229, perCitizen, 25),
        [385, 1166, 350, 105],
      )
    return (
      harbor +
      sales +
      adjacencyLayer(
        sideBonus(light.district + "Bonus", 456, districtY(600), makers[0].to) +
          sideBonus("hubBonus", 456, districtY(1004, true), focus),
      )
    )
  }
  function bottomBonus(id, x, outgoing, incoming) {
    return part(
      id,
      band(x - 13, 1385, 90, outgoing, 85) +
        band(x + 13, 1470, -90, incoming, 85) +
        amount(x - 55, 1429, 1, outgoing, 22) +
        amount(x + 55, 1429, 1, incoming, 22),
      [x - 85, 1374, 170, 113],
    )
  }
  function south() {
    const southBuyer = buyers[2]
    const holy = mills
      ? innkeeper()
      : part(southBuyer.district, panel(687, 1500, 566, 150)) +
        customerBox(southBuyer, 721, 1575) +
        part(
          southBuyer.district,
          icon(1040, 1575, southBuyer.district, 79) +
            label(1158, 1585, southBuyer.host, apoth ? 24 : 27, "subtitle"),
        ) +
        part(
          southBuyer.key + "Sale",
          path("M855 1267V1515") +
            pair(775, 1312, perCitizen, 25) +
            amount(775, 1460, perCitizen, makers[1].to, 25),
          [700, 1266, 167, 232],
        ) +
        civic(266, 1512, makers[1]) +
        part(
          southBuyer.job[0],
          path("M359 1575H716", "service", false) +
            serviceName(530, 1546, southBuyer.job) +
            benefits(530, 1615, southBuyer.benefit) +
            (apoth
              ? yieldLayer(label(530, 1657, "Friendly units in city territory", 21, "muted"))
              : ""),
          [365, 1500, 320, 151],
        )
    const lights =
      part(
        "lights",
        panel(1280, 1501, 353, 143, "optional") +
          label(1456, 1625, "Optional from City Lights", 21, "muted"),
      ) +
      ["Rural Community", "Urban Borough"]
        .map((s, i) => {
          const x = i === 0 ? 1370 : 1545
          return part(
            i ? "borough" : "rural",
            s
              .split(" ")
              .map((word, j) => label(x, 1549 + j * 31, word, 23))
              .join(""),
            [x - 84, 1507, 168, 88],
          )
        })
        .join("") +
      '<path class="rule" d="M1456 1522v65"/>'
    // On Bakers the Garden occupies the right side, so move both City
    // Lights districts and their arrows under the Bakery as a single unit.
    return (
      holy +
      adjacencyLayer(
        (mills ? "" : bottomBonus(southBuyer.district + "Bonus", 1110, focus, "gold")) +
          translate(
            mills ? -601 : 0,
            0,
            lights +
              bottomBonus("ruralBonus", 1370, focus, "production") +
              bottomBonus("boroughBonus", 1545, focus, "gold"),
          ),
      )
    )
  }
  function campus() {
    // The University is the Alchemist's only customer. Align their centres
    // and position the Campus, Service and unlock relative to that sale.
    const saleY = 681
    const top = saleY - 80
    const university = buyers[3]
    return (
      district(university, 1961, top) +
      civic(2121, top + 387, makers[2]) +
      part(
        "pharmacologist",
        path(`M2121 ${top + 285}v-24`, "service", false) +
          serviceName(2121, top + 316, university.job) +
          benefits(2121, top + 346, bonus("university")) +
          `<path class="line service" d="M2121 ${top + 367}v16"/>`,
        [1960, top + 267, 345, 115],
      ) +
      adjacencyLayer(sideBonus("campusBonus", 1877, districtY(top), focus, true)) +
      part(
        "universitySale",
        path(`M1577 ${saleY}H1983`) +
          pair(1644, saleY - 50, group, 24) +
          amount(1873, saleY - 35, group, makers[2].to, 25),
        [1577, saleY - 90, 406, 102],
      )
    )
  }
  // Urbanization points to the pair of venues above it and separately to
  // the Garden. Each sale branches from the same Café transaction.
  function leisure() {
    const venueTop = [535, 867]
    const splitY = venueTop[1] + 76 - 28
    const venues = buyers
      .slice(2, 4)
      .map((b, i) => {
        const y = venueTop[i],
          by = y + 76,
          dy = districtY(y)
        const names = i === 0 ? ["Entertainment", "Complex"] : [b.host]
        const lines = names
          .map((s, j) => label(2164, dy + (i === 0 ? -6 + j * 30 : 9), s, 25, "subtitle"))
          .join("")
        const start = i === 0 ? "M1680 681H1689Q1717 681 1717 653V639" : `M1717 ${splitY}`
        return (
          part(b.district, panel(1961, y, 319, 244 + serviceHeight)) +
          customerBox(b, 1987, by) +
          part(b.district, icon(2026, dy, b.district, 77) + lines) +
          part(b.job[0], serviceRow(y + 244, b.job), [1970, y + 244, 300, serviceHeight]) +
          adjacencyLayer(sideBonus(b.district + "Bonus", 1877, dy, makers[2].to, true)) +
          part(
            b.key + "Sale",
            path(start + `Q1717 ${by} 1745 ${by}H1983`, "sale", false) +
              amount(1873, by - 35, group, makers[2].to, 25),
          )
        )
      })
      .join("")
    const garden = buyers[4]
    // Centre the Conservatory on the shared Café sales stem. The civic
    // connector turns toward the Garden below the Horticulturist's effects.
    const saleX = 1717
    const gardenX = saleX - 291
    const bottom =
      part(garden.district, panel(saleX - 407, 1500, 566, 150)) +
      part(
        garden.district,
        icon(gardenX - 54, 1575, garden.district, 79) +
          label(gardenX + 49, 1569, "Garden", 26, "subtitle") +
          label(gardenX + 49, 1599, "(Leugi)", 23, "subtitle"),
      ) +
      adjacencyLayer(bottomBonus("gardenBonus", gardenX, makers[2].to, "gold")) +
      part(
        garden.job[0],
        '<path class="line service" d="M2121 1411V1430"/>' +
          serviceName(2121, 1464, garden.job) +
          benefits(2121, 1494, bonus("conservatory")) +
          path(`M2121 1516V1547Q2121 1575 2093 1575H${saleX + 137}`, "service", false),
        [1980, 1411, 282, 105],
      ) +
      customerBox(garden, saleX - 267 / 2, 1575) +
      part(
        garden.key + "Sale",
        path(`M${saleX} ${splitY}V1515`, "sale", false) +
          amount(saleX - 86, 1460, group, makers[2].to, 25),
      )
    return (
      venues +
      bottom +
      civic(2121, 1285, makers[2]) +
      sharedUnlock("leisureUnlock", 1281, venueTop[1] + 244 + serviceHeight + 4, bonus("zoo")) +
      part(
        "cafeSale",
        pair(1644, 631, group, 24) + path("M1680 681H1577", "sale", false),
        [1578, 590, 121, 99],
      ) +
      part(
        "wonderStem",
        `<path class="line sale" d="M1680 681H1689Q1717 681 1717 709V${splitY}"/>`,
        [1705, 698, 25, splitY - 698],
      )
    )
  }
  function east() {
    if (mills) return leisure()
    if (apoth) return campus()
    const amph = buyers[3]
    const wonderTop = [1060, 1240, 1420]
    const saleRows = wonderTop.map((y) => y + 50)
    const [upper, lower] = saleRows.map((y) => y - 28)
    const square =
      district(amph, 1961, 415) +
      civic(2121, 802, makers[2]) +
      sharedUnlock("wonderUnlock", 952, wonderTop[0] - 6, bonus("bolshoi")) +
      part(
        "stage",
        path("M2121 700V676", "service", false) +
          serviceName(2121, 731, amph.job) +
          benefits(2121, 761, amph.benefit) +
          '<path class="line service" d="M2121 782V798"/>',
        [1960, 682, 345, 115],
      ) +
      adjacencyLayer(sideBonus("theaterBonus", 1877, districtY(415), focus, true))
    const wonders = buyers
      .slice(4)
      .map((b, i) => {
        const y = wonderTop[i]
        const lines = i === 2 ? ["Sydney", "Opera House"] : [b.title]
        return part(
          b.key,
          "<g data-wonder>" +
            panel(1961, y, 319, 93 + serviceHeight) +
            buildingRow(1961 + 319 / 2, y + 50, b, 76, 25, lines) +
            "</g>" +
            serviceRow(y + 93, b.job),
        )
      })
      .join("")
    const sales =
      part(
        "fashionSale",
        pair(1644, 631, group, 24) + path("M1680 681H1577", "sale", false),
        [1578, 590, 121, 99],
      ) +
      // Draw the shared stem once. Otherwise a dimmed branch could paint
      // over a highlighted one on the way down to a different venue.
      part(
        "wonderStem",
        `<path class="line sale" d="M1680 681H1689Q1717 681 1717 709V${upper}" fill="none"/>`,
        [1705, 698, 25, upper - 698],
      ) +
      part("lowerStem", `<path class="line sale" d="M1717 ${upper}V${lower}" fill="none"/>`, [
        1705,
        upper,
        25,
        lower - upper,
      ]) +
      [493, ...saleRows]
        .map((y, i) => {
          const start = [
            "M1680 681H1689Q1717 681 1717 653V521",
            `M1717 ${upper}`,
            `M1717 ${lower}`,
            `M1717 ${lower}V${y - 28}`,
          ][i]
          const d = `${start}Q1717 ${y} 1745 ${y}H${i === 0 ? 1983 : 1957}`
          return part(
            buyers[i + 3].key + "Sale",
            path(d, "sale", false) + amount(1873, y + (i ? 39 : -35), group, makers[2].to, 25),
            [1746, y + (i ? -10 : -55), 210, 72],
          )
        })
        .join("")
    return square + wonders + sales
  }

  // Align each side label with its adjacency arrows. The Ferris Wheel
  // transaction crosses the middle gap, so label that pair from below.
  const caption = [
    [1166, 407],
    [456, 940],
    [1877, mills ? 1208 : 940],
    [mills ? 1166 : 959, 1401],
  ]
    .map(([x, y]) => label(x, y, "Adjacent", 25, "muted"))
    .join("")
  return quarter() + inputs() + west() + south() + east() + adjacencyLayer(caption)
}
