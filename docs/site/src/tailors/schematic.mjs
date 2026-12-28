import { base } from "../../settings.mjs"
import { makers, buyers } from "./overview.mjs"

// Use the 2318 × 1725 coordinate system of the original Tailors’ drawing.
// All dimensions, including labels and arrowheads, scale with the viewBox.
const label = (x, y, s, size = 26, style = "") =>
  `<text x="${x}" y="${y}" font-size="${size}" class="${style}">${s}</text>`
const icon = (x, y, k, d) =>
  `<image x="${x - d / 2}" y="${y - d / 2}" width="${d}" height="${d}" href="${base}images/tailors/${k}.png"/>`
const translate = (x, y, s) => `<g transform="translate(${x} ${y})">${s}</g>`
function amount(x, y, n, k, size = 27) {
  const value = typeof n === "number" && n < 0 ? "−" + -n : "+" + n
  const offset = ((value.length * 0.54 - 0.98) * size) / 2
  return translate(
    x,
    y,
    `<text x="${offset - 4}" y="${size * 0.34}" class="value" font-size="${size}" text-anchor="end">${value}</text>${icon(offset + size * 0.59, 0, k, size * 1.12)}`,
  )
}
const pair = (x, y, n = 1, size = 27) =>
  amount(x, y - 17, n, "production", size) + amount(x, y + 17, n, "gold", size)
const band = (x, y, angle, k, len = 102) =>
  `<path transform="translate(${x} ${y}) rotate(${angle}) scale(${len / 100} 1)" class="band ${k}" d="M0 0L79 -5L79 -12L100 0L79 12L79 5Z"/>`
function path(d, style = "sale", both = true) {
  return `<path class="line ${style}" d="${d}" ${both ? 'marker-start="url(#pin-' + style + ')"' : ""} marker-end="url(#pin-${style})"/>`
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
function materials(special) {
  const x = special ? 1356 : 502,
    w = special ? 545 : 460,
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
    label(rx, 149, "Resources", 23, "subtitle") +
    label(ix, 149, "Improvements", 23, "subtitle") +
    cluster(rx, items, 74) +
    cluster(ix, imps, 70)
  )
}
function inputs() {
  return (
    materials(false) +
    materials(true) +
    panel(1074, 59, 182, 260, "optional") +
    label(1165, 98, "Optional from", 21, "muted") +
    label(1165, 127, "Monopolies &amp;", 22) +
    label(1165, 155, "Corporations", 22) +
    icon(1134, 208, "industry", 53) +
    icon(1134, 266, "corporation", 53) +
    label(1200, 217, "×2", 29) +
    label(1200, 275, "×3", 29) +
    path("M1074 239H965", "mode", false) +
    path("M1256 239H1353", "mode", false) +
    [855, 1456]
      .map((x) => path(`M${x} 324V539`) + pair(x + 55, 376) + amount(x + 55, 500, 1, "culture"))
      .join("") +
    band(658, 337, 90, "production", 86) +
    amount(595, 380, 1, "production") +
    band(1654, 337, 90, "production", 86) +
    amount(1717, 380, 1, "production") +
    label(447, 369, "River", 26, "subtitle") +
    icon(403, 411, "grass", 70) +
    '<path d="M414 391L393 406L414 417L393 432" stroke="#52caff" stroke-width="7" stroke-linejoin="round" fill="none"/>' +
    amount(485, 411, 1, "production") +
    label(447, 478, "per 2 segments", 22, "muted")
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
      `<circle cx="0" cy="72" r="59" class="medal"/>` +
      icon(0, 72, m.key, 105) +
      lines.map((name, j) => label(0, 161 + j * 33, name, size, "headline")).join("") +
      (i ? amount(-46, 192, 1, "amenity") + amount(46, 192, 1, "citizen") : "") +
      rule(-91, 211, 182) +
      amount(0, 238, -m.maintenance, "gold"),
  )
}
function quarter() {
  const local =
    path("M976 681H1335") +
    pair(1041, 630) +
    amount(1278, 646, 1, "culture") +
    path("M855 822V984") +
    pair(792, 861) +
    amount(792, 948, 1, "culture")
  const trade =
    panel(1080, 812, 153, 156, "inset") +
    icon(1156, 857, "trader", 67) +
    label(1156, 915, "Trade routes", 22) +
    label(1156, 943, "to the city", 22) +
    path("M1234 813L1335 752", "trade") +
    pair(1278, 726, 1, 24) +
    path("M1080 964L977 1018", "trade") +
    pair(1030, 1057, 1, 24) +
    [
      [1283, 840],
      [1029, 926],
    ]
      .map(([x, y]) => amount(x, y - 16, 1, "culture", 24) + amount(x, y + 16, 1, "amenity", 24))
      .join("")
  const workers =
    panel(1062, 1052, 189, 211, "inset") +
    icon(1156, 1090, "citizen", 43) +
    label(1156, 1139, "Specialists", 23, "subtitle") +
    [1, 2]
      .map((i) => {
        const y = i === 1 ? 1175 : 1224
        return (
          icon(1094, y, makers[i].key, 42) +
          amount(1150, y, 3 - i, "culture", 22) +
          amount(1212, y, i, "gold", 22)
        )
      })
      .join("")
  return (
    `<rect x="530" y="445" width="1257" height="911" rx="76" fill="url(#quarter)" stroke="#9081b5" stroke-width="4"/>
 <rect x="541" y="456" width="1235" height="889" rx="67" fill="none" stroke="#aba3d5" stroke-width="1.5" opacity=".6"/>` +
    producer(0, 855, 545) +
    producer(1, 855, 990) +
    producer(2, 1456, 545) +
    local +
    trade +
    workers +
    icon(1457, 985, "quarter", 190) +
    label(1457, 1136, "Tailors’", 45, "headline") +
    label(1457, 1190, "Quarter", 45, "headline") +
    label(1420, 1260, "Main yield focus", 26, "muted") +
    icon(1558, 1250, "culture", 43)
  )
}

// The customer sits inside its district. The narrow, coloured pair of arrows
// is the district exchange, separate from the building sale.
function district(b, x, y, reverse = false) {
  const by = reverse ? y + 174 : y + 80,
    dy = reverse ? y + 64 : y + 196
  const building =
    panel(x + 26, by - 56, 267, 113, "inset") +
    icon(x + 72, by, b.key, 76) +
    label(x + 197, by + 9, b.title, b.key === "amphitheater" ? 24 : 27)
  const names = reverse ? b.host.split(" ") : [b.host]
  return (
    panel(x, y, 319, reverse ? 260 : 254) +
    building +
    icon(x + 65, dy, b.district, 77) +
    names
      .map((s, i) => label(x + 205, dy + (reverse ? -6 + i * 30 : 9), s, 26, "subtitle"))
      .join("")
  )
}
function civic(x, y, key, lines) {
  return (
    panel(x - 90, y, 180, lines.length === 1 ? 122 : 147, "civic") +
    icon(x, y + 42, key, 58) +
    lines.map((s, i) => label(x, y + 100 + i * 28, s, 25, "headline")).join("")
  )
}
function west() {
  const [light, market] = buyers
  const harbor =
    civic(221, 321, "naval", ["Naval", "Tradition"]) +
    district(light, 63, 600) +
    path("M221 471V620", "service", false) +
    amount(123, 510, "20%", "production", 25) +
    label(125, 548, "Naval units", 21, "muted") +
    label(117, 576, "through Renaissance", 19, "muted") +
    amount(275, 510, 1, "admiral", 24) +
    amount(349, 510, 1, "citizen", 24) +
    label(309, 553, light.job[1], 22, "subtitle") +
    path("M360 681H734") +
    amount(452, 645, 1, "production") +
    pair(656, 630)
  const sales =
    district(market, 63, 1004, true) +
    path("M360 1178H734") +
    amount(452, 1217, "0.1n", "culture", 25) +
    pair(645, 1229, "0.1n", 25)
  return (
    harbor +
    sales +
    [786, 1065]
      .map((y, i) => {
        const k = i === 0 ? "production" : "culture"
        return (
          band(507, y - 14, 180, k) +
          band(405, y + 14, 0, "gold") +
          amount(454, y - 53, 1, k) +
          amount(454, y + 53, 1, "gold")
        )
      })
      .join("")
  )
}
function south() {
  const temple = buyers[2]
  const holy =
    panel(687, 1500, 566, 150) +
    panel(721, 1519, 267, 113, "inset") +
    icon(780, 1575, temple.key, 86) +
    label(899, 1585, temple.title, 28) +
    icon(1040, 1575, temple.district, 79) +
    label(1158, 1585, temple.host, 27, "subtitle") +
    path("M855 1267V1515") +
    pair(775, 1312, "0.1n", 25) +
    amount(775, 1460, "0.1n", "culture", 25) +
    civic(266, 1512, "divine", ["Divine Right"]) +
    path("M359 1575H716", "service", false) +
    amount(467, 1533, "10%", "faith") +
    amount(596, 1533, 1, "prophet") +
    amount(443, 1615, 1, "citizen", 25) +
    label(568, 1623, temple.job[1], 25, "subtitle")
  const lights =
    panel(1280, 1501, 353, 143, "optional") +
    label(1456, 1625, "Optional from City Lights", 21, "muted") +
    ["Rural Community", "Urban Borough"]
      .map((s, i) => {
        const x = i === 0 ? 1370 : 1545
        return s
          .split(" ")
          .map((word, j) => label(x, 1549 + j * 31, word, 23))
          .join("")
      })
      .join("") +
    '<path class="rule" d="M1456 1522v65"/>'
  return (
    holy +
    lights +
    [1098, 1370, 1545]
      .map((x) => {
        const k = x === 1370 ? "production" : "gold"
        return (
          band(x - 13, 1385, 90, "culture", 85) +
          band(x + 13, 1470, -90, k, 85) +
          amount(x - 55, 1429, 1, "culture", 22) +
          amount(x + 55, 1429, 1, k, 22)
        )
      })
      .join("")
  )
}
function east() {
  const amph = buyers[3]
  const square =
    district(amph, 1961, 415) +
    civic(2121, 802, "opera", ["Opera and", "Ballet"]) +
    path("M2121 798V676", "service", false) +
    path("M2121 952V1012", "service", false) +
    amount(2008, 721, 2, "tourism", 23) +
    amount(2077, 721, 1, "artist", 23) +
    amount(2202, 721, 1, "citizen", 23) +
    label(2210, 764, amph.job[1], 21, "subtitle") +
    band(1824, 669, 0, "culture", 106) +
    band(1930, 700, 180, "gold", 106) +
    amount(1873, 629, 1, "culture") +
    amount(1873, 744, 1, "gold")
  const wonders = buyers
    .slice(4)
    .map((b, i) => {
      const y = 1018 + i * 198
      const lines = i === 2 ? ["Sydney", "Opera House"] : [b.title]
      return (
        panel(1961, y, 319, 175) +
        icon(2020, y + 56, b.key, 81) +
        lines.map((s, j) => label(2164, y + (i === 2 ? 49 : 66) + j * 30, s, 25)).join("") +
        rule(1980, y + 107, 281) +
        amount(2004, y + 139, 2, "tourism", 21) +
        amount(2066, y + 139, 1, "artist", 21) +
        label(2181, y + 147, b.job[1], 21, "subtitle")
      )
    })
    .join("")
  const sales =
    pair(1644, 631, "(n/5)", 24) +
    path("M1680 681H1577", "sale", false) +
    [493, 1073, 1271, 1469]
      .map((y, i) => {
        const r = i === 0 ? -28 : 28
        const d = `M1680 681H1689Q1717 681 1717 ${681 + r}V${y - r}Q1717 ${y} 1745 ${y}H${i === 0 ? 1983 : 1957}`
        return path(d, "sale", false) + amount(1873, y + (i ? 39 : -35), "(n/5)", "culture", 25)
      })
      .join("")
  return square + wonders + sales
}
export function illustration() {
  const caption = [
    [1166, 407],
    [444, 935],
    [1870, 1004],
    [959, 1401],
  ]
    .map(([x, y]) => label(x, y, "Adjacent", 25, "muted"))
    .join("")
  return (
    `<rect width="2318" height="1725" fill="url(#field)"/><path d="${rim(12, 12, 2294, 1701, 22)}" class="outer"/>` +
    quarter() +
    inputs() +
    west() +
    south() +
    east() +
    caption
  )
}
