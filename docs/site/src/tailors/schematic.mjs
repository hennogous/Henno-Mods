import { tailorsDesign } from "../content.mjs"
import { base } from "../../settings.mjs"
import { transactionParts } from "./schematic-hover.js"
import { makers, buyers } from "./overview.mjs"

// Use the 2318 × 1725 coordinate system of the original Tailors’ drawing.
// All dimensions, including labels and arrowheads, scale with the viewBox.
const label = (x, y, s, size = 26, style = "") =>
  `<text x="${x}" y="${y}" font-size="${size}" class="${style}">${s}</text>`
const icon = (x, y, k, d) =>
  `<image x="${x - d / 2}" y="${y - d / 2}" width="${d}" height="${d}" href="${base}images/tailors/${k}.png"/>`
const translate = (x, y, s) => `<g transform="translate(${x} ${y})">${s}</g>`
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
// Curved inner corners echo the inset rim of the Government policy cards.
function rim(x, y, w, h, r) {
  return `M${x + r} ${y}h${w - 2 * r}a${r} ${r} 0 0 0 ${r} ${r}v${h - 2 * r}a${r} ${r} 0 0 0 -${r} ${r}h-${w - 2 * r}a${r} ${r} 0 0 0 -${r} -${r}v-${h - 2 * r}a${r} ${r} 0 0 0 ${r} -${r}Z`
}
function panel(x, y, w, h, kind = "frame") {
  const simple = kind === "inset" || kind === "optional"
  return translate(
    x,
    y,
    `<rect class="panel ${kind}" width="${w}" height="${h}" rx="${simple ? 9 : 14}" fill="url(#${kind})"/>${simple ? "" : `<path class="rim ${kind}" d="${rim(7, 7, w - 14, h - 14, 10)}"/>`}`,
  )
}
function materials(special, pedia) {
  const x = special ? 1356 : pedia ? 318 : 502,
    w = pedia ? 644 : special ? 545 : 460,
    split = special ? 1554 : 765
  const rx = special ? 1726 : 632,
    ix = special ? 1456 : 862
  const items = special ? ["dyes", "silk", "silver"] : ["cotton", "sheep", "csc_flax"]
  const imps = special ? ["plantation", "mine"] : ["farm", "plantation", "pasture"]
  function cluster(x, keys, size) {
    return keys
      .map((k, i) =>
        icon(
          x + (i === 2 ? 0 : i === 0 ? -41 : 41),
          keys.length === 2 ? 232 : i === 2 ? 269 : 193,
          k,
          size,
        ),
      )
      .join("")
  }
  return (
    panel(x, 59, w, 260) +
    label(x + w / 2, 104, special ? "Specialty materials" : "Base materials", 30, "headline") +
    rule(x + 16, 118, w - 32) +
    `<path class="rule" d="M${split} 129V298"/>` +
    (pedia
      ? resourceRows(special)
      : label(rx, 149, "Resources", 23, "subtitle") + cluster(rx, items, 74)) +
    label(ix, 149, "Improvements", 23, "subtitle") +
    cluster(ix, imps, 70)
  )
}
// The Civilopedia uses the same class, mod and animal-setting data as the design cards.
// The two Gold entries have distinct artwork. Neither uses the Gold yield icon.
const sources = {
  CSC: "Civ Supply Chains",
  R2: "Resourceful 2",
  SR: "Sukritact’s Resources",
  LAR: "Latin American Resources",
  CH: "Cannabis and Hemp",
}
export function resourceList(group) {
  return tailorsDesign.materials[group].map(([id, name, mod, animal]) => ({
    id,
    name,
    mod,
    animal,
    key: id === "GOLD" ? "resource-gold" : id.toLowerCase(),
    title: [name, sources[mod] || "Standard game", animal && "Requires Include animal resources"]
      .filter(Boolean)
      .join(" · "),
  }))
}
function resourceRows(special) {
  const resources = resourceList(special ? "specialty" : "base")
  const x = special ? 1554 : 318
  function row(modded) {
    const entries = resources.filter(({ mod }) => Boolean(mod) === modded)
    const y = modded ? 254 : 173
    return (
      label(x + 76, y + 8, modded ? "Mods" : "Standard", 25, "subtitle") +
      entries
        .map(({ id, key, title, mod, animal }, i) => {
          const cx = x + 284 + (i - (entries.length - 1) / 2) * 73
          return (
            `<g data-resource="${id}" role="img" aria-label="${title}"><title>${title}</title>` +
            icon(cx, y, key, 66) +
            (modded ? label(cx, 303, mod + (animal ? "*" : ""), 21, "muted") : "") +
            "</g>"
          )
        })
        .join("")
    )
  }
  return row(false) + rule(x + 22, 211, 402) + row(true)
}
function inputs(pedia) {
  return (
    part("base", materials(false, pedia)) +
    part("special", materials(true, pedia)) +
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
          path(`M${x} 324V539`) + pair(x + 55, 376) + amount(x + 55, 500, 1, "culture"),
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
        part(
          "river",
          label(447, 369, "River", 26, "subtitle") +
            (pedia
              ? icon(403, 411, "river", 76)
              : icon(403, 411, "grass", 70) +
                '<path d="M414 391L393 406L414 417L393 432" stroke="#52caff" stroke-width="7" stroke-linejoin="round" fill="none"/>') +
            amount(485, 411, 1, "production") +
            yieldLayer(label(447, 478, "per 2 segments", 22, "muted")),
          [358, 342, 171, 140],
        ),
    )
  )
}
function producer(i, x, y) {
  const m = makers[i]
  const lines = i ? [m.title] : ["Textile", "Workshop"]
  const size = i === 2 ? 28 : 32
  return translate(
    x,
    y,
    panel(-115, 0, 230, 271, "policy") +
      `<g class="producer-name"><circle cx="0" cy="72" r="59" class="medal"/>` +
      icon(0, 72, m.key, 105) +
      lines.map((name, j) => label(0, 161 + j * 33, name, size, "headline")).join("") +
      "</g>" +
      (i ? amount(-46, 192, 1, "amenity") + amount(46, 192, 1, "citizen") : "") +
      yieldLayer(rule(-91, 211, 182)) +
      amount(0, 238, -m.maintenance, "gold"),
  )
}
function quarter() {
  const local =
    part(
      "fashionLocal",
      path("M976 681H1335") + pair(1041, 630) + amount(1278, 646, 1, "culture"),
      [976, 588, 358, 104],
    ) +
    part(
      "tailorLocal",
      path("M855 822V984") + pair(792, 861) + amount(792, 948, 1, "culture"),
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
    part(
      "fashionTrade",
      path("M1234 813L1335 752", "trade") +
        pair(1278, 726, 1, 24) +
        amount(1283, 824, 1, "culture", 24) +
        amount(1283, 856, 1, "amenity", 24),
      [1236, 700, 98, 176],
    ) +
    part(
      "tailorTrade",
      path("M1080 964L977 1018", "trade") +
        pair(1030, 1057, 1, 24) +
        amount(1029, 910, 1, "culture", 24) +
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
            amount(1150, y, 3 - i, "culture", 22) +
            amount(1212, y, i, "gold", 22),
          [1063, y - 24, 187, 48],
        )
      })
      .join("")
  return (
    part(
      "quarter",
      `<rect class="quarter-fill" x="530" y="445" width="1257" height="911" rx="76" fill="url(#quarter)" stroke="#9081b5" stroke-width="4"/>
 <rect class="quarter-edge" x="541" y="456" width="1235" height="889" rx="67" fill="none" stroke="#aba3d5" stroke-width="1.5" opacity=".6"/>`,
    ) +
    part(makers[0].key, producer(0, 855, 545)) +
    part(makers[1].key, producer(1, 855, 990)) +
    part(makers[2].key, producer(2, 1456, 545)) +
    local +
    trade +
    yieldLayer(workers) +
    part(
      "quarter",
      icon(1457, 985, "quarter", 190) +
        label(1457, 1136, "Tailors’", 45, "headline") +
        label(1457, 1190, "Quarter", 45, "headline") +
        yieldLayer(
          label(1420, 1260, "Main yield focus", 26, "muted") + icon(1558, 1250, "culture", 43),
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
function district(b, x, y, reverse = false) {
  const by = reverse ? y + 174 : y + 80,
    dy = districtY(y, reverse)
  const building =
    panel(x + 26, by - 56, 267, 113, "inset") +
    icon(x + 72, by, b.key, 76) +
    label(x + 197, by + 9, b.title, b.key === "amphitheater" ? 24 : 27)
  const names = reverse ? b.host.split(" ") : [b.host]
  return (
    part(b.district, panel(x, y, 319, reverse ? 260 : 254)) +
    part(b.key, building) +
    part(
      b.district,
      icon(x + 65, dy, b.district, 77) +
        names
          .map((s, i) => label(x + 205, dy + (reverse ? -6 + i * 30 : 9), s, 26, "subtitle"))
          .join(""),
    )
  )
}
function civic(x, y, key, lines) {
  return part(
    key,
    panel(x - 90, y, 180, lines.length === 1 ? 122 : 147, "civic") +
      icon(x, y + 42, key, 58) +
      lines.map((s, i) => label(x, y + 100 + i * 28, s, 25, "headline civic-name")).join(""),
  )
}
// Leave the middle of vertical civic connectors clear for the Service.
function benefits(x, y, n, yieldKey, person) {
  return (
    amount(x - 86, y, n, yieldKey, 25) +
    amount(x + 11, y, 1, person, 25) +
    amount(x + 94, y, 1, "citizen", 25)
  )
}
function west() {
  const [light, market] = buyers
  const harbor =
    civic(221, 321, "naval", ["Naval", "Tradition"]) +
    district(light, 63, 600) +
    part(
      "dock",
      '<path class="line service" d="M221 471V485"/>' +
        label(221, 509, light.job[1], 26, "subtitle job-name") +
        benefits(221, 537, "20%", "production", "admiral") +
        yieldLayer(label(221, 574, "Naval units through Renaissance", 20, "muted")) +
        path("M221 583V620", "service", false),
      [39, 470, 352, 123],
    ) +
    part(
      "lighthouseSale",
      path("M360 681H734") + amount(452, 645, 1, "production") + pair(656, 630),
      [386, 592, 348, 104],
    )
  const sales =
    district(market, 63, 1004, true) +
    part(
      "marketSale",
      path("M360 1178H734") +
        amount(452, 1217, "0.1n", "culture", 25) +
        pair(645, 1229, "0.1n", 25),
      [385, 1166, 350, 105],
    )
  return (
    harbor +
    sales +
    adjacencyLayer(
      sideBonus("harborBonus", 456, districtY(600), "production") +
        sideBonus("hubBonus", 456, districtY(1004, true), "culture"),
    )
  )
}
function south() {
  const temple = buyers[2]
  const holy =
    part("holy", panel(687, 1500, 566, 150)) +
    part(
      "temple",
      panel(721, 1519, 267, 113, "inset") +
        icon(780, 1575, temple.key, 86) +
        label(899, 1585, temple.title, 28),
    ) +
    part(
      "holy",
      icon(1040, 1575, temple.district, 79) + label(1158, 1585, temple.host, 27, "subtitle"),
    ) +
    part(
      "templeSale",
      path("M855 1267V1515") +
        pair(775, 1312, "0.1n", 25) +
        amount(775, 1460, "0.1n", "culture", 25),
      [700, 1266, 167, 232],
    ) +
    civic(266, 1512, "divine", ["Divine Right"]) +
    part(
      "sacristan",
      path("M359 1575H716", "service", false) +
        label(530, 1546, temple.job[1], 26, "subtitle job-name") +
        benefits(530, 1615, "10%", "faith", "prophet"),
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
  return (
    holy +
    adjacencyLayer(
      lights +
        [1110, 1370, 1545]
          .map((x) => {
            const k = x === 1370 ? "production" : "gold"
            return part(
              x === 1110 ? "holyBonus" : x === 1370 ? "ruralBonus" : "boroughBonus",
              band(x - 13, 1385, 90, "culture", 85) +
                band(x + 13, 1470, -90, k, 85) +
                amount(x - 55, 1429, 1, "culture", 22) +
                amount(x + 55, 1429, 1, k, 22),
              [x - 85, 1374, 170, 113],
            )
          })
          .join(""),
    )
  )
}
function east() {
  const amph = buyers[3]
  const square =
    district(amph, 1961, 415) +
    civic(2121, 802, "opera", ["Opera and", "Ballet"]) +
    part("wonderUnlock", path("M2121 952V1012", "service", false)) +
    part(
      "stage",
      path("M2121 706V676", "service", false) +
        label(2121, 731, amph.job[1], 26, "subtitle job-name") +
        benefits(2121, 761, 2, "tourism", "artist") +
        '<path class="line service" d="M2121 782V798"/>',
      [1960, 682, 345, 115],
    ) +
    adjacencyLayer(sideBonus("theaterBonus", 1877, districtY(415), "culture", true))
  const wonders = buyers
    .slice(4)
    .map((b, i) => {
      const y = 1018 + i * 198
      const lines = i === 2 ? ["Sydney", "Opera House"] : [b.title]
      return part(
        b.key,
        panel(1961, y, 319, 175) +
          icon(2020, y + 56, b.key, 81) +
          lines.map((s, j) => label(2164, y + (i === 2 ? 49 : 66) + j * 30, s, 25)).join("") +
          rule(1980, y + 107, 281) +
          amount(2004, y + 139, 2, "tourism", 21) +
          amount(2066, y + 139, 1, "artist", 21) +
          label(2181, y + 147, b.job[1], 21, "subtitle job-name"),
      )
    })
    .join("")
  const sales =
    part(
      "fashionSale",
      pair(1644, 631, "(n/5)", 24) + path("M1680 681H1577", "sale", false),
      [1578, 590, 121, 99],
    ) +
    // Draw the shared stem once. Otherwise a dimmed branch could paint
    // over a highlighted one on the way down to a different venue.
    part(
      "wonderStem",
      '<path class="line sale" d="M1680 681H1689Q1717 681 1717 709V1045" fill="none"/>',
      [1705, 698, 25, 345],
    ) +
    part(
      "lowerStem",
      '<path class="line sale" d="M1717 1045V1243" fill="none"/>',
      [1705, 1046, 25, 196],
    ) +
    [493, 1073, 1271, 1469]
      .map((y, i) => {
        const start = [
          "M1680 681H1689Q1717 681 1717 653V521",
          "M1717 1045",
          "M1717 1243",
          "M1717 1243V1441",
        ][i]
        const d = `${start}Q1717 ${y} 1745 ${y}H${i === 0 ? 1983 : 1957}`
        return part(
          buyers[i + 3].key + "Sale",
          path(d, "sale", false) + amount(1873, y + (i ? 39 : -35), "(n/5)", "culture", 25),
          [1746, y + (i ? -10 : -55), 210, 72],
        )
      })
      .join("")
  return square + wonders + sales
}
export function illustration(pedia = false) {
  const caption = [
    [1166, 407],
    [444, 935],
    [1870, 1004],
    [959, 1401],
  ]
    .map(([x, y]) => label(x, y, "Adjacent", 25, "muted"))
    .join("")
  return (
    (pedia ? "" : `<path d="${rim(12, 12, 2294, 1701, 22)}" class="outer"/>`) +
    quarter() +
    inputs(pedia) +
    west() +
    south() +
    east() +
    adjacencyLayer(caption)
  )
}
