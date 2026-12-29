// The overview and the annotated summary share one layout. Focused figures
// show the same exchanges at a larger scale, with the current stage picked out in brass.
const { icons, rules } = frameworkData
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
const [title, width, height] = figures[view]
map.setAttribute("viewBox", "0 0 " + width + " " + height)
map.setAttribute("aria-label", title + ". Select a component to see its rules.")
document.title = title + " · Civ Supply Chains"
icons.river = "../../../images/tailors/river.png"
labels.river = "River"
const simple = view === "overview",
  overview = simple || view === "details"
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
  exchange: [
    "Transaction",
    "Demand, payment and supply",
    "The seller receives Production for demand and Gold for payment. The customer receives the value of the goods, usually the Quarter’s main yield. Adjacent buildings can trade without improved materials.",
  ],
  legend: [
    "Reading the diagram",
    "Symbols",
    "A is the main yield of the Quarter. X represents a thematic or customer-specific yield. The letter n is the population of the customer’s city. Parentheses around n/5 mean count only complete groups of five. Thick arrows show district adjacency. Thin arrows show sales in both directions.",
  ],
}
const links = [],
  extras = {}
state = { base: 1, spec: 1, pop: 12, example: false }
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
function marker(x, y, n, active = true) {
  v += `<circle class="stage-medal ${active ? "active" : ""}" cx="${x}" cy="${y}" r="20"/>`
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
    marker(x, y - h / 2 + 29, stage[id], active || overview)
    linesAt(x, y + (stats ? -1 : 23), names[id], w < 170 ? 19 : 23, active ? "white" : ink)
    if (stats) {
      const yy = y + h / 2 - 26
      if (id !== "first") yld(x - 37, yy, 1, "citizen", 19)
      mini(x + (id === "first" ? -8 : 28), yy, "−" + (id === "third" ? 3 : 2), "gold")
    }
  })
  links.push(["quarter", id])
}
function material(id, x, y, w = 274, h = 148) {
  const active = view === "materials",
    isBase = id === "base"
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
      text(x - 74, y - 6, "Resources", 17, ochre)
      text(x + 68, y - 6, "Improvements", 17, ochre)
      ic(x - 75, y + 34, isBase ? "COTTON" : "DYES", 62)
    } else text(x, y - 5, "Improvements", 19, active ? "white" : muted)
    ic(x + (overview ? 68 : 0), y + 36, isBase ? "plantation" : "mine", 57)
  })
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
function sale(a, b, x, end, y, n = 1, k = "main") {
  const dir = Math.sign(end - x),
    pad = overview && b === "sales4" ? 48 : String(n).length > 2 ? 72 : 48
  connect(a + b, b.startsWith("sales") || b === "market" ? b : "exchange", [a, b], () => {
    both([x, y], [end, y])
    amount(x + dir * pad, y - 43, n, "production gold")
    amount(end - dir * (b === "market" ? (overview ? 45 : 54) : pad), y - 29, n, k)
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
function specialists(x, y, which) {
  group("specialists", () => {
    box(x - 81, y - 74, 162, 148, "none", "none", 2, 9)
    ic(x, y - 46, "citizen", 36)
    text(x, y - 6, "Specialists", 20)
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
    box(x - 71, y - 71, 142, 142, "none", "none", 2, 9)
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
function horizontalBonus(id, x, y, dir, what) {
  connect(id + "Bonus", "adjacency", ["quarter", id], () => {
    band(x + dir * 5, y - 12, dir > 0 ? 0 : 180, muted, 80)
    band(x + dir * 85, y + 11, dir > 0 ? 180 : 0, yellow, 80)
    amount(x + dir * 45, y - 42, 1, what, 18)
    amount(x + dir * 45, y + 46, 1, "gold", 18)
  })
}
function bottomBonus(id, x, k) {
  connect(id + x, "adjacency", ["quarter", id], () => {
    band(x - 10, 924, 90, id === "supplier" ? yellow : muted, 78)
    band(x + 10, 1002, -90, k === "gold" ? yellow : orange, 78)
    amount(x - 48, 964, 1, id === "supplier" ? "gold" : "main", 17)
    amount(x + 48, 964, 1, k, 17)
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
  material("base", 573, 104, 266)
  material("spec", 1060, 104, 266)
  mode(817, 104)
  modeLine("base", [742, 103], [709, 103])
  modeLine("spec", [893, 103], [924, 103])
  legend(1414, 57)
  text(804, 244, "Adjacent", 23, "#999")
  for (const [id, x] of [
    ["base", 476],
    ["spec", 1156],
  ]) {
    connect(id + "Border", "adjacency", [id, "quarter"], () => {
      band(x, 187, 90, orange, 72)
      amount(id === "spec" ? x + 45 : x - 49, 224, 1, "production", 18)
    })
  }
  group("river", () => {
    ic(301, 238, "river", 64)
    if (!simple) {
      text(300, 293, "2 segments", 18, muted)
      amount(300, 319, 1, "production", 18)
    }
  })
  links.push(["quarter", "river"], ["stage1", "base", "spec"])
  node("first", 598, 433, 192, 182)
  node("third", 1035, 433, 192, 182)
  node("second", 598, 734, 192, 182)
  vertical("base", "first", 598, 182, 338, state.base)
  vertical("spec", "third", 1035, 182, 338, state.spec)
  vertical("first", "second", 598, 528, 639, 1, -1)
  sale("first", "third", 698, 935, 433)
  customer("sales2", 145, 455, 242, 190)
  customer("market", 145, 752, 242, 190)
  customer("sales4", 1455, 455, 242, 190)
  sale("first", "sales2", 498, 270, 433, 1, "thematic")
  sale("second", "market", 498, 270, 734, rate)
  sale("third", "sales4", 1135, 1330, 433, five, "thematic")
  horizontalBonus("sales2", 353, 518, -1, "thematic")
  horizontalBonus("market", 353, 815, -1, "main")
  horizontalBonus("sales4", 1236, 518, 1, "thematic")
  service("sales2", "first", 145, 271, [
    [145, 319],
    [145, 356],
  ])
  service("sales4", "third", 1455, 643, [
    [1455, 595],
    [1455, 554],
  ])
  route(821, 583, [
    ["second", [697, 683], [750, 635], 714, 598, 773, 695],
    ["third", [931, 490], [893, 534], 906, 462, 949, 567],
  ])
  specialists(821, 797)
  customer("sales3", 513, 1070, 280, 134)
  connect("secondSale", "sales3", ["second", "sales3"], () => {
    elbow([
      [497, 779],
      [447, 779],
      [447, 999],
    ])
    amount(397, 839, rate, "production gold", 18)
    amount(389, 962, rate, "main", 18)
  })
  service("sales3", "second", 148, 1070, [
    [251, 1070],
    [369, 1070],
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
  bottomBonus("sales3", 583, "gold")
  bottomBonus("lights", 786, "production")
  bottomBonus("lights", 940, "gold")
  bottomBonus("supplier", 1180, "production")
  group(
    "exchange",
    () => {
      marker(160, 921, 5)
      text(160, 974, "Goods sales", 23)
    },
    "stage5",
  )
  links.push(["stage5", "market", "sales2", "sales3", "sales4", "routes"])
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
  vertical("base", "first", 430, 281, 529, state.base)
  vertical("spec", "third", 1080, 281, 529, state.spec)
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
  vertical("base", "first", 667, 223, 428, state.base)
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
  area(408, 60, 743, 670, 958, 139)
  node("first", 698, 204, 174, 152)
  node("second", 698, 527, 214, 220)
  vertical("first", "second", 698, 284, 412, 1, -1)
  customer("market", 167, 546, 268, 202)
  sale("second", "market", 587, 305, 527, rate)
  horizontalBonus("market", 401, 633, -1, "main")
  route(983, 312, [["second", [808, 438], [909, 363], 825, 346, 911, 457]])
  specialists(987, 601, "second")
  customer("sales3", 626, 883, 319, 166)
  connect("secondSale", "sales3", ["second", "sales3"], () => {
    elbow([
      [587, 578],
      [536, 578],
      [536, 795],
    ])
    amount(458, 615, rate, "production gold")
    amount(455, 759, rate, "main")
  })
  service("sales3", "second", 234, 883, [
    [337, 883],
    [462, 883],
  ])
  connect("sales3Bonus", "adjacency", ["sales3", "quarter"], () => {
    band(706, 739, 90, muted, 54)
    band(726, 793, -90, yellow, 54)
    amount(650, 768, 1, "main")
    amount(783, 768, 1, "gold")
  })
  legend(1346, 97)
}
function thirdView(five) {
  area(62, 342, 975, 594, 291, 826)
  material("spec", 640, 119, 288, 183)
  mode(288, 119)
  modeLine("spec", [386, 119], [492, 119])
  node("first", 248, 510, 166, 154)
  node("third", 640, 510, 214, 220)
  vertical("spec", "third", 640, 215, 396, state.spec)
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
function render() {
  clearTrace()
  links.length = 0
  v =
    "<defs>" +
    Object.entries(icons)
      .map(
        ([k, url]) =>
          '<symbol id="i' +
          k +
          '" viewBox="0 0 100 100"><image href="' +
          url +
          '" width="100" height="100"/></symbol>',
      )
      .join("")
  v += "</defs>"
  const rate = state.example ? state.pop / 10 : "0.1n",
    five = state.example ? Math.floor(state.pop / 5) : "(n/5)"
  if (overview) full(rate, five)
  else if (view === "materials") materialsView()
  else if (view === "intermediary") firstView()
  else if (view === "consumer") secondView(rate)
  else thirdView(five)
  map.innerHTML = v
}
function show(id) {
  selected = id
  clearTrace()
  const [name, subtitle, description] = sections[id]
  $("name").textContent = name
  $("subtitle").textContent = subtitle
  const refs = rules[id === "market" ? "sales3" : id]
  const headings = ["routes", "specialists"].includes(id) ? ["Stage 3", "Stage 4"] : []
  let html = refs
    ? "<h3>Design rules</h3>" + designRules(refs, headings)
    : "<p>" + description + "</p>"
  if (["base", "spec", "mc"].includes(id) && !simple) {
    for (const k of ["base", "spec"]) {
      if ((id !== "mc" && k !== id) || !map.querySelector('[data-part="' + k + 'Input"]')) continue
      html +=
        "<h3>" +
        sections[k][0] +
        '</h3><div class="inline">' +
        ["Standard", "Industry", "Corporation"]
          .map(
            (s, i) =>
              '<button data-kind="' +
              k +
              '" data-tier="' +
              (i + 1) +
              '" aria-pressed="' +
              (state[k] === i + 1) +
              '">' +
              s +
              " ×" +
              (i + 1) +
              "</button>",
          )
          .join("") +
        "</div>"
    }
  }
  if (["sales3", "market", "sales4"].includes(id)) {
    html +=
      '<div class="rule"><label for="pop">Customer city · <span id="pn"></span></label><input id="pop" type="range" min="1" max="50" value="' +
      state.pop +
      '"><p id="amount"></p>' +
      (simple ? "" : '<button id="example"></button>') +
      "</div>"
  }
  if (id !== "legend" && !id.startsWith("service"))
    html += "<h3>Reading the diagram</h3><p>" + sections.legend[2] + "</p>"
  $("body").innerHTML = html
  const slider = $("pop")
  if (slider) {
    const update = () => {
      state.pop = +slider.value
      const n = id === "sales4" ? Math.floor(state.pop / 5) : state.pop / 10
      $("pn").textContent = state.pop + (state.pop === 1 ? " Citizen" : " Citizens")
      $("amount").textContent =
        "Seller gains +" +
        n +
        " Production and +" +
        n +
        " Gold. Customer receives +" +
        n +
        " of the " +
        (id === "sales4" ? "designated" : "main") +
        " yield."
      if ($("example"))
        $("example").textContent = state.example ? "Show formulas" : "Use example on diagram"
      if (state.example) render()
    }
    slider.oninput = update
    if ($("example"))
      $("example").onclick = () => {
        state.example = !state.example
        render()
        update()
      }
    update()
  }
  if (!dialog.open) {
    dialog.showModal()
    const frame = window.frameElement
    if (frame && frame.clientWidth > 640 && !frame.closest(".full")) {
      const bounds = frame.getBoundingClientRect()
      const popup = dialog.getBoundingClientRect()
      const top =
        frame.ownerDocument.querySelector(".page-heading")?.getBoundingClientRect().bottom || 0
      if (bounds.top + popup.top < top || bounds.top + popup.bottom > parent.innerHeight)
        frame.scrollIntoView({ block: "center" })
    }
  }
  dialog.scrollTop = 0
}
$("body").addEventListener("click", (e) => {
  const { kind, tier } = e.target.dataset
  if (!kind) return
  state[kind] = +tier
  render()
  show(selected)
  $("body")
    .querySelector('[data-kind="' + kind + '"][data-tier="' + tier + '"]')
    .focus({ preventScroll: true })
})
render()
