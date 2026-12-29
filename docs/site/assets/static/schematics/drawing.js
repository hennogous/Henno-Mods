const $ = (id) => document.getElementById(id),
  map = $("map"),
  dialog = $("detail"),
  canvas = $("canvas")
const ochre = "#aa7d08",
  plum = "#922b83",
  ink = "#1c1c1c",
  muted = "#595959",
  gray = "#afafaf",
  paper = "#f8f8f8"
let state,
  selected = "",
  v = ""

const esc = (s) =>
  String(s).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;")
const labels = {
  science: "Science",
  faith: "Faith",
  admiral: "Great Admiral",
  general: "Great General",
  prophet: "Great Prophet",
  scientist: "Great Scientist",
  food: "Food",
  culture: "Culture",
  production: "Production",
  gold: "Gold",
  engineer: "Great Engineer",
  artist: "Great Artist",
  merchant: "Great Merchant",
  citizen: "Citizen",
  amenity: "Amenity",
  housing: "Housing",
  tourism: "Tourism",
  water: "Water Mill",
  wind: "Wind Mill",
  cafe: "Café",
}
function box(x, y, w, h, fill, stroke = "none", sw = 2, r = 14, dash = "", cls = "face") {
  v +=
    '<rect class="' +
    cls +
    '" x="' +
    x +
    '" y="' +
    y +
    '" width="' +
    w +
    '" height="' +
    h +
    '" rx="' +
    r +
    '" fill="' +
    fill +
    '" stroke="' +
    stroke +
    '" stroke-width="' +
    sw +
    '" stroke-dasharray="' +
    (dash || "none") +
    '"/>'
}
function text(x, y, s, size = 19, color = ink, weight = 650, anchor = "middle") {
  v +=
    '<text x="' +
    x +
    '" y="' +
    y +
    '" text-anchor="' +
    anchor +
    '" font-size="' +
    size +
    '" fill="' +
    color +
    '" font-weight="' +
    weight +
    '">' +
    esc(s) +
    "</text>"
}
function ic(x, y, id, d, label) {
  if (!icons[id]) throw Error(id)
  v +=
    '<use href="#i' +
    id +
    '" x="' +
    (x - d / 2) +
    '" y="' +
    (y - d / 2) +
    '" width="' +
    d +
    '" height="' +
    d +
    '"><title>' +
    esc(label || labels[id] || id) +
    "</title></use>"
}
// The same details can be reached from a building, its district or an arrow.
// A separate visual identity keeps those three hover targets independent.
function group(id, fn, part = id, tip = sections[id][0]) {
  v +=
    '<g data-part="' +
    part +
    '" data-id="' +
    id +
    '" role="' +
    (dialog ? "button" : "group") +
    '" tabindex="0" aria-label="' +
    esc(tip) +
    '" class="' +
    (id === selected ? "chosen" : "") +
    '"><title>' +
    esc(tip) +
    "</title>"
  fn()
  v += "</g>"
}
function arrow(points, col = ink, dots = false, sw = 3.5) {
  const a = points.at(-1),
    b = points.at(-2),
    angle = (Math.atan2(a[1] - b[1], a[0] - b[0]) * 180) / Math.PI
  // Round the bend without shifting either endpoint or its arrowhead.
  let d = "M" + points[0].join(" ")
  for (let i = 1; i < points.length - 1; i++) {
    const [x, y] = points[i],
      prev = points[i - 1],
      next = points[i + 1]
    const length = ([u, w]) => Math.hypot(u - x, w - y)
    const r = Math.min(28, length(prev) / 2, length(next) / 2)
    const inset = (p) =>
      [x + ((p[0] - x) * r) / length(p), y + ((p[1] - y) * r) / length(p)].join(" ")
    d += " L" + inset(prev) + " Q" + x + " " + y + " " + inset(next)
  }
  d += " L" + a.join(" ")
  v +=
    '<path d="' +
    d +
    '" fill="none" stroke="transparent" stroke-width="28"/><path class="flow" d="' +
    d +
    '" fill="none" stroke="' +
    col +
    '" stroke-width="' +
    sw +
    '" stroke-linecap="round" stroke-linejoin="round" ' +
    (dots ? 'stroke-dasharray="2 7"' : "") +
    '/><path class="tip" transform="translate(' +
    a.join(" ") +
    ") rotate(" +
    angle +
    ')" d="M1 0L-15 -10L-12 0L-15 10Z" fill="' +
    col +
    '"/>'
}
function yld(x, y, n, what, size = 24) {
  const keys = what.split(" "),
    w = (String(n).length + 1) * size * 0.57
  const anchor = x + (w - size - 3) / 2
  v += '<g class="amount" data-yields="' + what + '">'
  keys.forEach((k, i) => {
    const cy = y + (i - (keys.length - 1) / 2) * (size + 8)
    text(anchor, cy + size * 0.34, "+" + n, size, ink, 700, "end")
    ic(anchor + size * 0.66, cy, k, size + 3)
  })
  v += "</g>"
}

const orange = "#e68402",
  yellow = "#f3cd00",
  beige = "#f7f2e6"
function hit(x, y, w, h) {
  box(x, y, w, h, "transparent", "none", 0, 0, "", "hit")
}
function both(a, b, c = ink, dots = false) {
  arrow([a, b], c, dots)
  const angle = (Math.atan2(a[1] - b[1], a[0] - b[0]) * 180) / Math.PI
  v +=
    '<path class="tip" transform="translate(' +
    a.join(" ") +
    ") rotate(" +
    angle +
    ')" d="M1 0L-15 -10L-12 0L-15 10Z" fill="' +
    c +
    '"/>'
}
function band(x, y, angle, c, len = 100) {
  v +=
    '<path class="band" transform="translate(' +
    x +
    " " +
    y +
    ") rotate(" +
    angle +
    ") scale(" +
    len / 100 +
    " " +
    Math.min(1, len / 100) +
    ')" d="M0 0L79 -5L79 -12L100 0L79 12L79 5Z" fill="' +
    c +
    '" stroke="' +
    c +
    '" stroke-linejoin="round" stroke-width="1.7"/>'
}
function mini(x, y, n, k) {
  text(x + 6, y + 8, n, 24, ink, 700, "end")
  ic(x + 24, y, k, 29)
}
let hovered = "",
  focusPart = "",
  active = ""
function clearTrace() {
  hovered = focusPart = active = ""
  map.classList.remove("tracing")
  delete map.dataset.trace
  map
    .querySelectorAll(".related,.primary")
    .forEach((el) => el.classList.remove("related", "primary"))
}
function trace() {
  const key = dialog?.open ? "" : hovered || focusPart
  if (key === active) return
  active = key
  const visible = new Set([key])
  for (const row of links) if (row.includes(key)) for (const item of row) visible.add(item)
  if (extras[key]) extras[key].split(" ").forEach((k) => visible.add(k))
  map.classList.toggle("tracing", !!key)
  map.dataset.trace = key
  map.querySelectorAll("[data-part]").forEach((el) => {
    el.classList.toggle("related", !!key && visible.has(el.dataset.part))
    el.classList.toggle("primary", el.dataset.part === key)
  })
}
function part(el) {
  if (!el || el.classList?.contains("backdrop")) return ""
  return el.closest?.("[data-part]")?.dataset.part || ""
}
map.addEventListener("pointerover", (e) => {
  if (e.pointerType === "touch" || dialog?.open) return
  hovered = part(e.target)
  trace()
})
map.addEventListener("pointerleave", () => {
  hovered = ""
  trace()
})
map.addEventListener("focusin", (e) => {
  if (e.target.matches(":focus-visible")) {
    focusPart = part(e.target)
    hovered = ""
    trace()
  }
})
map.addEventListener("focusout", () => {
  focusPart = ""
  trace()
})
map.addEventListener("keydown", (e) => {
  if (e.key === "Escape") clearTrace()
})
const img = (k, c = "y") =>
  '<img class="' + c + '" src="' + icons[k] + '" alt="' + (labels[k] || "") + '">'

// Keep the Markdown hierarchy when showing a whole building or a single exchange.
const textIcons = { base: "base", spec: "specialty", sales: "sales", goods: "goods" }
function ruleText(text) {
  return esc(text).replace(/\{\{(\w+)\}\}/g, (_, key) => {
    if (textIcons[key])
      return `<img class="y" src="../../../images/materials/${textIcons[key]}.svg" alt="">`
    return icons[key] ? img(key) : ""
  })
}
function ruleItem(rule) {
  const text = rule.text ?? rule
  const maintenance = /maintenance/i.test(text) && text.includes("{{gold}}")
  const nested = rule.children ? "<ul>" + rule.children.map(ruleItem).join("") + "</ul>" : ""
  return (maintenance ? '<li class="maintenance">' : "<li>") + ruleText(text) + nested + "</li>"
}
function designRules(refs, headings = []) {
  let html = ""
  if (refs[0]?.paragraph) {
    html += "<p data-source>" + ruleText(refs[0].paragraph) + "</p>"
    refs = refs.slice(1)
  }
  const list = (items) =>
    '<ul class="design-rules" data-source>' + items.map(ruleItem).join("") + "</ul>"
  if (!headings.length) return html + list(refs)
  return html + refs.map((rule, i) => "<h4>" + esc(headings[i]) + "</h4>" + list([rule])).join("")
}

// Only the original standalone Quarter drawings have details.
if (dialog) {
  dialog.addEventListener("close", () => {
    selected = ""
    map.querySelectorAll(".chosen").forEach((el) => el.classList.remove("chosen"))
  })
  $("close").onclick = () => dialog.close()
  dialog.onclick = (e) => {
    if (e.target === dialog) {
      let r = dialog.getBoundingClientRect()
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)
        dialog.close()
    }
  }
  map.onclick = (e) => {
    const el = e.target.closest("[data-id]")
    if (el) show(el.dataset.id)
  }
  map.onkeydown = (e) => {
    if (["Enter", " "].includes(e.key) && e.target.dataset.id) {
      e.preventDefault()
      show(e.target.dataset.id)
    }
  }
}

// Let the article's paper show through embedded Framework diagrams.
const root = document.documentElement
function matchPage() {
  let outer
  try {
    if (window.parent !== window) outer = window.parent.document.documentElement
  } catch {}
  const sync = () => {
    const dark = outer
      ? outer.getAttribute("saved-theme") === "dark"
      : (localStorage.getItem("theme") ||
          (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")) === "dark"
    root.classList.toggle("dark", dark)
    root.style.setProperty(
      "--page",
      outer?.querySelector("body.civilopedia")
        ? "transparent"
        : outer
          ? getComputedStyle(outer).getPropertyValue("--light").trim() || "#faf8f8"
          : dark
            ? "#161618"
            : "#faf8f8",
    )
  }
  if (outer) {
    const observer = new MutationObserver(sync)
    observer.observe(outer, { attributes: true, attributeFilter: ["saved-theme"] })
    window.addEventListener("pagehide", () => observer.disconnect(), { once: true })
  }
  sync()
}
matchPage()
