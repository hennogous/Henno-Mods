const $ = (s) => document.querySelector(s),
  root = document.documentElement
const theme = $("#theme")
function updateThemeLabel() {
  const next = root.getAttribute("saved-theme") === "dark" ? "light" : "dark"
  theme.title = "Switch to " + next + " mode"
  theme.setAttribute("aria-label", theme.title)
}
updateThemeLabel()
theme.onclick = () => {
  const t = root.getAttribute("saved-theme") === "dark" ? "light" : "dark"
  localStorage.setItem("theme", t)
  root.setAttribute("saved-theme", t)
  updateThemeLabel()
}
$("#menu").onclick = () =>
  $("#menu").setAttribute("aria-expanded", document.body.classList.toggle("opened"))
$("main").onclick = () => {
  document.body.classList.remove("opened")
  $("#menu").setAttribute("aria-expanded", "false")
}
for (const btn of document.querySelectorAll(".expand")) {
  const box = btn.closest(".quarter-schematic")
  btn.onclick = () => {
    const full = box.classList.toggle("full")
    document.body.classList.toggle("lock", full)
    btn.textContent = full ? "Close diagram ×" : "Expand diagram"
    if (full) btn.focus({ preventScroll: true })
  }
  const frame = box.querySelector("iframe")
  function bind() {
    // The initial about:blank document can already report "complete".
    // Wait for the actual themed drawing before revealing the frame.
    const doc = frame.contentDocument
    if (doc?.readyState !== "complete" || !doc.querySelector("#map [data-part]")) return
    frame.dataset.ready = ""
    doc.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && box.classList.contains("full")) btn.click()
    })
  }
  frame.addEventListener("load", bind)
  bind()
}
for (const table of document.querySelectorAll("article table")) {
  const labels = [...table.querySelectorAll("th")].map((t) => t.textContent)
  for (const row of table.tBodies[0].rows)
    for (const cell of row.cells) cell.dataset.column = labels[cell.cellIndex]
}
const tabs = [...document.querySelectorAll(".tabs a")]
const sections = tabs.map((t) => document.getElementById(decodeURIComponent(t.hash.slice(1))))
// The title can wrap on small screens. Keep linked sections below both bars.
const heading = $(".page-heading")
let offset = 0
function activeTab() {
  if (!tabs.length) return
  const atEnd = scrollY > 0 && scrollY + innerHeight >= root.scrollHeight - 1
  const current = atEnd
    ? sections.length - 1
    : sections.findLastIndex((h) => h.getBoundingClientRect().top <= offset + 8)
  tabs.forEach((tab, i) => {
    if (i === current && !tab.classList.contains("active")) {
      const rail = tab.parentElement
      const x = tab.getBoundingClientRect().left - rail.getBoundingClientRect().left
      if (x < 0 || x + tab.offsetWidth > rail.clientWidth)
        rail.scrollLeft += x + (tab.offsetWidth - rail.clientWidth) / 2
    }
    tab.classList.toggle("active", i === current)
  })
}
function measureHeading() {
  offset = $("header").offsetHeight + heading.offsetHeight + 10
  root.style.setProperty("--heading-offset", offset + "px")
  activeTab()
}
measureHeading()
new ResizeObserver(measureHeading).observe(heading)
addEventListener("scroll", activeTab, { passive: true })
const dlg = $("#finder"),
  query = $("#finder input"),
  results = $("#finder section")
let entries
query.oninput = () => {
  const term = query.value.trim().toLowerCase()
  results.replaceChildren()
  for (const d of entries || []) {
    const pos = d.text.toLowerCase().indexOf(term)
    if (pos < 0 && !d.title.toLowerCase().includes(term)) continue
    const a = document.createElement("a")
    a.href = d.url
    a.innerText = d.title
    if (term && pos >= 0) {
      const s = document.createElement("small")
      s.innerText = d.text.slice(Math.max(0, pos - 35), pos + 75)
      a.append(s)
    }
    results.append(a)
  }
  if (!results.children.length) results.textContent = "No matching pages"
}
$("#search").onclick = async () => {
  dlg.showModal()
  query.focus()
  entries ??= await fetch($(".brand").getAttribute("href") + "search.json").then((r) => r.json())
  query.oninput()
}
$("#finder button").onclick = () => dlg.close()
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") $(".full .expand")?.click()
  if (e.key === "/" && !dlg.open) {
    e.preventDefault()
    $("#search").click()
  }
  if (e.key === "Enter" && e.target === query) results.querySelector("a")?.click()
})
