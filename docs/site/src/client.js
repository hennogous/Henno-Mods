const $ = (s) => document.querySelector(s),
  root = document.documentElement
$("#theme").onclick = () => {
  const t = root.getAttribute("saved-theme") === "dark" ? "light" : "dark"
  localStorage.setItem("theme", t)
  root.setAttribute("saved-theme", t)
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
    const d = frame.contentDocument,
      popup = d.querySelector("dialog")
    if (!popup || frame.dataset.bound) return
    frame.dataset.bound = "yes"
    new MutationObserver(() => {
      if (popup.open) box.style.setProperty("--original-height", frame.clientHeight + "px")
      box.classList.toggle("reading", popup.open)
    }).observe(popup, { attributes: true, attributeFilter: ["open"] })
    d.addEventListener("keydown", (k) => {
      if (k.key === "Escape" && box.classList.contains("full") && !popup.open) btn.click()
    })
  }
  frame.addEventListener("load", bind)
  bind()
}
if ($("#enlarge")) $("#enlarge").onclick = () => $(".expand").click()
for (const table of document.querySelectorAll("article table")) {
  const labels = [...table.querySelectorAll("th")].map((t) => t.textContent)
  for (const row of table.tBodies[0].rows)
    for (const cell of row.cells) cell.dataset.column = labels[cell.cellIndex]
}
const tabs = [...document.querySelectorAll(".tabs a")]
const sections = tabs.map((t) => document.getElementById(decodeURIComponent(t.hash.slice(1))))
addEventListener(
  "scroll",
  () => {
    let index = sections.findLastIndex((h) => h.getBoundingClientRect().top <= 160)
    tabs.forEach((t, i) => t.classList.toggle("active", i === index))
  },
  { passive: true },
)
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
