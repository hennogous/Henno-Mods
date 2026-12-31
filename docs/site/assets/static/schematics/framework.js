// The overview and the annotated summary share one layout. Focused figures
// show the same exchanges at a larger scale, with the current stage picked out in brass.
const icons = {}
for (const [id, label] of [
  ["main", "A"],
  ["thematic", "X"],
]) {
  labels[id] = id === "main" ? "Main yield" : "Thematic yield"
  icons[id] =
    "data:image/svg+xml," +
    encodeURIComponent(
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="46" fill="#24425e" stroke="#cfb477" stroke-width="4"/><text x="50" y="75" font-family="sans-serif" font-weight="700" font-size="71" text-anchor="middle" fill="white">' +
        label +
        "</text></svg>",
    )
}
const figures = {
  overview: ["Supply chain overview", 1600, 1160],
  materials: ["Stage 1 · Materials extraction", 1460, 860],
  intermediary: ["Stage 2 · Intermediary goods", 1520, 980],
  consumer: ["Stage 3 · Consumer goods", 1520, 1000],
  specialty: ["Stage 4 · Specialty goods", 1520, 1000],
  details: ["Supply chain transactions", 1600, 1160],
}
const requested = $("map").dataset.view
const view = Object.hasOwn(figures, requested) ? requested : "overview"
const simple = view === "overview",
  overview = simple || view === "details"
const [title, width, height] = figures[view]
map.setAttribute("viewBox", "0 0 " + width + " " + height)
map.setAttribute(
  "aria-label",
  title +
    ". Hover or focus a component to highlight its connections." +
    (overview ? " Select a stage to open its chapter." : ""),
)
document.title = title + " · Civ Supply Chains"
labels.river = "River"
const sections = {
  quarter: ["Quarter", "Stages 2, 3 and 4"],
  adjacency: ["Adjacency", "Placement bonuses"],
  river: ["River segments", "Placement bonus"],
  base: ["Base materials", "Stage 1"],
  spec: ["Specialty materials", "Stage 1"],
  mc: ["Monopolies & Corporations", "Improvement yields"],
  first: ["Intermediary goods", "Stage 2"],
  second: ["Consumer goods", "Stage 3"],
  third: ["Specialty goods", "Stage 4"],
  sales2: ["Intermediary goods customer", "Stage 5"],
  market: ["Market", "Commercial Hub"],
  sales3: ["Consumer goods customer", "Stage 5"],
  sales4: ["Specialty goods customer", "Stage 5"],
  routes: ["Incoming trade routes", "Stages 3 and 4"],
  specialists: ["Specialists", "Citizens in the Quarter"],
  service2: ["Services", "Stage 2 · Technology or civic unlock"],
  service3: ["Services", "Stage 3 · Technology or civic unlock"],
  service4: ["Services", "Stage 4 · Technology or civic unlock"],
  lights: ["City Lights", "Optional districts"],
  supplier: ["Supplier Quarter", "District adjacency"],
  exchange: ["Transaction"],
  stage5: ["Services", "Stage 5"],
  legend: ["Reading the diagram"],
}
const links = [],
  extras = {}
const focusId = {
  materials: "base",
  intermediary: "first",
  consumer: "second",
  specialty: "third",
}[view]
const names = {
  first: ["Intermediary", "goods"],
  second: ["Consumer", "goods"],
  third: ["Specialty", "goods"],
}
const stage = { first: 2, second: 3, third: 4 }
function linesAt(x, y, rows, size = 21, color = ink) {
  rows.forEach((s, i) =>
    text(x, y + (i - (rows.length - 1) / 2) * (size + 9) + size * 0.32, s, size, color),
  )
}
// Inset corners match the Quarter panels, including the Service tickets.
function ticket(x, y, w, h, kind) {
  const r = 11
  v += `<path class="face ${kind}" d="M${x + r} ${y}h${w - 2 * r}a${r} ${r} 0 0 0 ${r} ${r}v${h - 2 * r}a${r} ${r} 0 0 0 -${r} ${r}h-${w - 2 * r}a${r} ${r} 0 0 0 -${r} -${r}v-${h - 2 * r}a${r} ${r} 0 0 0 ${r} -${r}Z"/>`
}
function marker(x, y, n) {
  v += `<circle class="stage-medal" cx="${x}" cy="${y}" r="20"/>`
  text(x, y + 8, n, 24, "white", 700)
}
function area(x, y, w, h, tx, ty) {
  group("quarter", () => {
    box(x, y, w, h, "none", "none", 3, 49, "", "backdrop")
    box(x + 9, y + 9, w - 18, h - 18, "none", "none", 1.3, 40, "", "inner")
    hit(tx - 100, ty - 46, 200, 64)
    text(tx, ty, "Quarter", 37)
  })
}
function node(id, x, y, w = 182, h = 174) {
  const active = focusId === id,
    stats = !simple && (overview || active)
  group(id, () => {
    box(
      x - w / 2,
      y - h / 2,
      w,
      h,
      "none",
      "none",
      3,
      13,
      "",
      "face producer" + (active ? " current" : ""),
    )
    ticket(x - w / 2 + 6, y - h / 2 + 6, w - 12, h - 12, "producer-rim")
    marker(x, y - h / 2 + 40, stage[id])
    linesAt(x, y + (stats ? 6 : 25), names[id], w < 170 ? 19 : 23, active ? "white" : ink)
    if (stats) {
      const yy = y + h / 2 - 26
      if (id !== "first") yld(x - 37, yy, 1, "citizen", 19)
      mini(x + (id === "first" ? -8 : 28), yy, "−" + (id === "third" ? 3 : 2), "gold")
    }
  })
  links.push(["quarter", id])
}
// Align the improvement with its buyer. In the complete drawings the
// resource and its adjacency sit on the outer side of that transaction.
function material(id, improvementX, y, w = 274, h = 148) {
  const active = view === "materials",
    isBase = id === "base",
    side = isBase ? -1 : 1,
    x = overview ? improvementX + side * 60 : improvementX,
    resourceX = x + side * 73
  group(id, () => {
    ticket(x - w / 2, y - h / 2, w, h, active ? "material current" : "material")
    text(
      x,
      y - h / 2 + (active ? 52 : 32),
      isBase ? "Base materials" : "Specialty materials",
      21,
      active ? "white" : ink,
    )
    if (overview) {
      text(resourceX, y - 6, "Resources", 17, ochre)
      text(improvementX, y - 6, "Improvements", 17, ochre)
      ic(resourceX, y + 34, isBase ? "COTTON" : "DYES", 62)
    } else text(x, y - 5, "Improvements", 19, active ? "white" : muted)
    ic(improvementX, y + 36, isBase ? "plantation" : "mine", 57)
  })
  if (overview) {
    connect(id + "Border", "adjacency", [id, "quarter"], () => {
      const start = y + h / 2 + 12
      band(resourceX, start, 90, orange, 72)
      amount(resourceX + side * 46, start + 36, 1, "production", 18)
    })
    modeLine(id, [817 + side * 76, y], [x - side * (w / 2 + 4), y])
  }
}
function mode(x, y) {
  group("mc", () => {
    box(x - (overview ? 73 : 94), y - 73, overview ? 146 : 188, 146, beige, ochre, 2, 18, "7 7")
    linesAt(x, y - 42, ["Monopolies &", "Corporations"], 18, muted)
    ic(x - 21, y + 6, "industry", 39)
    text(x + 24, y + 12, "×2", 19)
    ic(x - 21, y + 47, "corporation", 39)
    text(x + 24, y + 53, "×3", 19)
  })
}
function connect(part, id, actors, draw) {
  group(id, draw, part)
  links.push([part, ...actors])
}
function modeLine(k, a, b) {
  connect(k + "Mode", "mc", ["mc", k, k + "Input"], () => arrow([a, b], ochre, true))
}
function amount(x, y, n, k, s = 20) {
  if (!simple) yld(x, y, n, k, s)
}
function vertical(a, b, x, y, end, n = 1, side = 1) {
  const id = a === "base" || a === "spec" ? a : "exchange"
  connect(a + "Input", id, [a, b], () => {
    both([x, y], [x, end])
    const dx = x + side * (String(n).length > 2 ? 70 : 49)
    amount(dx, y + (end - y < 94 ? 31 : 40), n, "production gold")
    amount(end - y < 94 ? x + 49 : dx, end - 29, n, "main")
  })
}
function elbow(points) {
  arrow(points)
  const [x, y] = points[0]
  v +=
    '<path class="tip" transform="translate(' +
    x +
    " " +
    y +
    ')" d="M1 0L-15 -10L-12 0L-15 10Z" fill="' +
    ink +
    '"/>'
}
// Customer returns share the centreline of the matching adjacency pair.
// Focused figures give the district a different gap from the complete chain.
const returnX = overview
  ? { sales2: 312.5, market: 312.5, sales4: 1281.5 }
  : { sales2: 384, market: 354.5, sales4: 1096 }
function sale(a, b, x, end, y, n = 1, k = "main") {
  const dir = Math.sign(end - x),
    pad = overview && b === "sales4" ? 41 : String(n).length > 2 ? 72 : 48
  connect(a + b, b.startsWith("sales") || b === "market" ? b : "exchange", [a, b], () => {
    both([x, y], [end, y])
    amount(x + dir * pad, y - 43, n, "production gold")
    amount(returnX[b] ?? end - dir * pad, y - 29, n, k)
  })
}
function customer(id, x, y, w = 248, h = 154) {
  const tag = {
    sales2: ["Intermediary", "customer"],
    sales3: ["Consumer", "customer"],
    sales4: ["Specialty", "customer"],
    market: ["Market"],
  }[id]
  group(id, () => {
    ticket(x - w / 2, y - h / 2, w, h, "district")
    box(x - w / 2 + 14, y - h / 2 + 12, w - 28, h * 0.54, "none", "none", 2, 9, "", "face building")
    if (id === "market") {
      ic(x - 42, y - 22, "market", 64)
      ic(x - 66, y + h * 0.32, "hub", 47)
      text(x + 38, y - 15, "Market", 22)
      text(x + 28, y + h * 0.36, "Commercial Hub", 17)
    } else {
      linesAt(x, y - h * 0.15, tag, 20)
      text(
        x,
        y + h * 0.36,
        id === "sales4" ? "Sales district or Wonder" : "Sales district",
        17,
        muted,
      )
    }
  })
}
function service(id, seller, x, y, points) {
  connect(id + "Service", "service" + stage[seller], [seller, id], () => {
    ticket(x - 99, y - 44, 198, 88, "unlock")
    linesAt(x, y, ["Tech or civic", "unlocks Service"], 19, plum)
    arrow(points, plum, true, 4)
  })
}
const routeSize = 142
const specialistHeight = simple ? 94 : 148
function specialists(x, y, which) {
  group("specialists", () => {
    const width = simple ? routeSize : 162
    const top = y - specialistHeight / 2
    box(x - width / 2, top, width, specialistHeight, "none", "none", 2, 9)
    ic(x, top + 28, "citizen", 36)
    text(x, top + 68, "Specialists", 20)
    if (which !== "third") amount(x, y + (which ? 33 : 22), 2, "main")
    if (which !== "second") {
      amount(x - 33, y + (which ? 33 : 52), 1, "main")
      amount(x + 33, y + (which ? 33 : 52), 1, "thematic")
    }
  })
  for (const id of which ? [which] : ["second", "third"]) links.push(["specialists", id])
}
function route(x, y, paths) {
  group("routes", () => {
    box(x - routeSize / 2, y - routeSize / 2, routeSize, routeSize, "none", "none", 2, 9)
    ic(x, y - 21, "trader", 65)
    linesAt(x, y + 35, ["Incoming", "trade routes"], 17)
  })
  for (const [id, p, q, ax, ay, bx, by] of paths) {
    connect(id + "Trade", "routes", [id, "routes"], () => {
      both(p, q, muted, true)
      amount(ax, ay, 1, "production gold", 18)
      amount(bx, by, 1, "main amenity", 18)
    })
  }
}
function legend(x, y, adjacent = true) {
  group("legend", () => {
    hit(x - 125, y - 22, 250, 184)
    if (adjacent) {
      text(x, y, "Adjacency", 18)
      band(x - 44, y + 22, 0, muted, 88)
    }
    text(x, y + 61, "Transaction", 18)
    arrow([
      [x - 46, y + 83],
      [x + 46, y + 83],
    ])
    if (!simple) {
      ic(x - 83, y + 116, "main", 23)
      text(x + 13, y + 122, "Main yield", 17, muted)
      ic(x - 83, y + 145, "thematic", 23)
      text(x + 13, y + 151, "Thematic yield", 17, muted)
    }
  })
}
// Both bands and their labels share the centre of the gap between panels.
// Match the Quarter drawings' arrow proportions, including the space at each end.
function horizontalBonus(id, y, dir, what) {
  const x = returnX[id]
  connect(id + "Bonus", "adjacency", ["quarter", id], () => {
    band(x - dir * 36, y - 10, dir > 0 ? 0 : 180, muted, 72)
    band(x + dir * 36, y + 10, dir > 0 ? 180 : 0, yellow, 72)
    amount(x, y - 37, 1, what, 18)
    amount(x, y + 37, 1, "gold", 18)
  })
}
function bottomBonus(id, x, k, y = 958) {
  connect(id === "lights" ? id + x : id + "Bonus", "adjacency", ["quarter", id], () => {
    const supplier = id === "supplier"
    band(x - 10, y - 34, 90, supplier ? yellow : muted, 68)
    band(x + 10, y + 34, -90, k === "gold" ? yellow : orange, 68)
    amount(x - 43, y, 1, supplier ? "gold" : "main", 18)
    amount(x + 43, y, 1, k, 18)
  })
}
function full(rate, five) {
  area(359, 275, 870, 625, 1059, 793)
  group(
    "base",
    () => {
      marker(207, 89, 1)
      linesAt(207, 155, ["Materials", "extraction"], 22)
    },
    "stage1",
  )
  const firstX = 598,
    thirdX = 1035
  material("base", firstX, 104, 266)
  material("spec", thirdX, 104, 266)
  mode(817, 104)
  legend(1414, 57)
  text(817, 244, "Adjacent", 23, "#999")
  group("river", () => {
    ic(simple ? 339 : 301, simple ? 263 : 238, "river", 64)
    if (!simple) {
      text(300, 293, "2 segments", 18, muted)
      amount(300, 319, 1, "production", 18)
    }
  })
  links.push(["quarter", "river"], ["stage1", "base", "spec"])
  node("first", firstX, 433, 192, 182)
  node("third", thirdX, 433, 192, 182)
  const consumerY = 734, consumerHeight = 182
  node("second", firstX, consumerY, 192, consumerHeight)
  vertical("base", "first", firstX, 182, 338)
  vertical("spec", "third", thirdX, 182, 338)
  vertical("first", "second", firstX, 528, 639, 1, -1)
  sale("first", "third", 698, 935, 433)
  customer("sales2", 145, 455, 242, 190)
  customer("market", 145, 756, 242, 156)
  customer("sales4", 1455, 455, 242, 190)
  sale("first", "sales2", 498, 270, 433, 1, "thematic")
  sale("second", "market", 498, 270, consumerY, rate)
  sale("third", "sales4", 1135, 1330, 433, five, "thematic")
  horizontalBonus("sales2", 517, -1, "thematic")
  horizontalBonus("market", 806, -1, "main")
  horizontalBonus("sales4", 517, 1, "thematic")
  service("sales2", "first", 145, 271, [
    [145, 319],
    [145, 356],
  ])
  service("sales4", "third", 1455, 643, [
    [1455, 595],
    [1455, 554],
  ])
  const middleX = 821
  route(middleX, 583, [
    ["second", [697, 683], [750, 635], 714, 598, 773, 695],
    ["third", [931, 490], [893, 534], 906, 462, 949, 567],
  ])
  // Align the overview bottoms. The detailed figure needs room for yield labels.
  specialists(middleX, simple ? consumerY + (consumerHeight - specialistHeight) / 2 : 797)
  customer("sales3", 535, 1070, 280, 134)
  connect("secondSale", "sales3", ["second", "sales3"], () => {
    elbow([
      [497, 779],
      [455, 779],
      [455, 999],
    ])
    amount(411, 839, rate, "production gold", 18)
    amount(411, 951.5, rate, "main", 18)
  })
  service("sales3", "second", 148, 1070, [
    [251, 1070],
    [391, 1070],
  ])
  group("lights", () => {
    box(709, 1016, 306, 111, paper, gray, 2, 18, "6 7")
    linesAt(786, 1057, ["Rural", "Community"], 17)
    linesAt(940, 1057, ["Urban", "Borough"], 17)
    text(862, 1112, "City Lights", 17, muted)
  })
  group("supplier", () => {
    ticket(1076, 1016, 208, 111, "district")
    linesAt(1180, 1070, ["Supplier", "Quarter"], 22)
  })
  bottomBonus("sales3", 535, "gold", 951.5)
  bottomBonus("lights", 786, "production")
  bottomBonus("lights", 940, "gold")
  bottomBonus("supplier", 1180, "production")
  group("stage5", () => {
    marker(160, 921, 5)
    text(160, 974, "Services", 23)
  })
  for (const id of ["sales2", "sales3", "sales4"]) links.push(["stage5", id, id + "Service"])
}
function materialsView() {
  area(149, 432, 1162, 363, 730, 610)
  group(
    "base",
    () => {
      marker(153, 137, 1)
      linesAt(153, 211, ["Materials", "extraction"], 26)
    },
    "stage1",
  )
  links.push(["stage1", "base", "spec"])
  material("base", 430, 169, 276, 214)
  material("spec", 1080, 169, 276, 214)
  mode(754, 169)
  modeLine("base", [656, 169], [573, 169])
  modeLine("spec", [852, 169], [937, 169])
  node("first", 430, 620)
  node("third", 1080, 620)
  vertical("base", "first", 430, 281, 529)
  vertical("spec", "third", 1080, 281, 529)
  // Stage 4 needs both materials for supply, but only buys Specialty Materials directly.
  extras.third = "base"
  text(730, 400, "Adjacent", 26, "#999")
  group("legend", () => {
    ic(646, 673, "main", 31)
    text(753, 681, "Main yield", 22, muted)
  })
}
function firstView() {
  area(422, 334, 792, 574, 964, 826)
  material("base", 667, 124, 266, 190)
  mode(1010, 124)
  modeLine("base", [913, 124], [804, 124])
  node("first", 667, 539, 218, 212)
  node("second", 667, 790, 158, 142)
  node("third", 1070, 539, 158, 142)
  vertical("base", "first", 667, 223, 428)
  vertical("first", "second", 667, 650, 715, 1, -1)
  sale("first", "third", 780, 986, 539)
  customer("sales2", 204, 558, 284, 190)
  sale("first", "sales2", 554, 350, 539, 1, "thematic")
  service("sales2", "first", 204, 264, [
    [204, 312],
    [204, 459],
  ])
  text(860, 310, "Adjacent", 23, "#999")
  legend(1372, 48, false)
}
function secondView(rate) {
  area(408, 60, 743, 630, 958, 139)
  node("first", 698, 204, 174, 152)
  node("second", 698, 527, 214, 220)
  vertical("first", "second", 698, 284, 412, 1, -1)
  customer("market", 167, 549, 268, 164)
  sale("second", "market", 587, 305, 527, rate)
  horizontalBonus("market", 601, -1, "main")
  route(983, 312, [["second", [808, 438], [909, 363], 825, 346, 911, 457]])
  specialists(987, 601, "second")
  customer("sales3", 626, 883, 319, 166)
  connect("secondSale", "sales3", ["second", "sales3"], () => {
    elbow([
      [587, 578],
      [536, 578],
      [536, 795],
    ])
    amount(474, 615, rate, "production gold")
    amount(474, 745, rate, "main")
  })
  service("sales3", "second", 234, 883, [
    [337, 883],
    [462, 883],
  ])
  bottomBonus("sales3", 626, "gold", 745)
  legend(1346, 97)
}
function thirdView(five) {
  area(62, 342, 975, 594, 291, 826)
  material("spec", 640, 119, 288, 183)
  mode(288, 119)
  modeLine("spec", [386, 119], [492, 119])
  node("first", 248, 510, 166, 154)
  node("third", 640, 510, 214, 220)
  vertical("spec", "third", 640, 215, 396)
  sale("first", "third", 335, 528, 510)
  customer("sales4", 1316, 531, 322, 198)
  sale("third", "sales4", 751, 1151, 510, five, "thematic")
  service("sales4", "third", 1316, 818, [
    [1316, 770],
    [1316, 634],
  ])
  specialists(248, 705, "third")
  route(640, 815, [["third", [640, 624], [640, 740], 568, 672, 714, 700]])
  legend(1230, 50, false)
  text(756, 319, "Adjacent", 23, "#999")
}
// Only the two complete chains navigate. Shared trade and specialist icons
// open Stage 3, where they first appear. Each branch follows its own buyer.
const stagePages = {
  1: ["materials-extraction", "Materials extraction"],
  2: ["stage-2", "Intermediary goods"],
  3: ["stage-3", "Consumer goods"],
  4: ["stage-4", "Specialty goods"],
  5: ["services", "Services"],
}
const chapterByPart = {
  ...stage,
  stage1: 1,
  base: 1,
  spec: 1,
  mc: 1,
  baseMode: 1,
  specMode: 1,
  baseBorder: 1,
  specBorder: 1,
  baseInput: 1,
  specInput: 1,
  firstsales2: 2,
  sales2: 2,
  sales2Bonus: 2,
  firstInput: 3,
  secondmarket: 3,
  market: 3,
  marketBonus: 3,
  secondSale: 3,
  sales3: 3,
  sales3Bonus: 3,
  secondTrade: 3,
  routes: 3,
  specialists: 3,
  firstthird: 4,
  thirdsales4: 4,
  sales4: 4,
  sales4Bonus: 4,
  thirdTrade: 4,
  stage5: 5,
  sales2Service: 5,
  sales3Service: 5,
  sales4Service: 5,
}
function linkStages() {
  for (const group of map.querySelectorAll("[data-part]")) {
    const number = chapterByPart[group.dataset.part]
    if (!number) continue
    const [slug, label] = stagePages[number]
    // Keep each link at the same SVG depth for highlighting and keyboard focus.
    const link = document.createElementNS(map.namespaceURI, "a")
    link.dataset.part = group.dataset.part
    link.dataset.id = group.dataset.id
    link.setAttribute("href", "../../../design/supply-chain-framework/" + slug + "/")
    link.setAttribute("target", "_top")
    const title = "Stage " + number + ": " + label
    link.setAttribute("aria-label", group.getAttribute("aria-label") + " — " + title)
    group.querySelector("title").textContent = title
    link.append(...group.childNodes)
    group.replaceWith(link)
  }
}
function render() {
  clearTrace()
  links.length = 0
  usedIcons.clear()
  v = ""
  const rate = "0.1n",
    five = "(n/5)"
  if (overview) full(rate, five)
  else if (view === "materials") materialsView()
  else if (view === "intermediary") firstView()
  else if (view === "consumer") secondView(rate)
  else thirdView(five)
  // Only request the symbols used by this stage. Shared icons use the
  // same URLs as the Quarter diagrams and the Materials page.
  const symbols = Array.from(usedIcons, (key) => {
    const url = icons[key] ?? "../../../images/icons/" + key.toLowerCase() + ".webp"
    return `<symbol id="i${key}" viewBox="0 0 100 100"><image href="${url}" width="100" height="100"/></symbol>`
  })
  map.innerHTML = "<defs>" + symbols.join("") + "</defs>" + v
  if (overview) linkStages()
}

render()
