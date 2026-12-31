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
for (const frame of document.querySelectorAll(".quarter-schematic iframe")) {
  function bind() {
    // The initial about:blank document can already report "complete".
    // Wait for the actual themed drawing before revealing the frame.
    const doc = frame.contentDocument
    if (doc?.readyState !== "complete" || !doc.querySelector("#map [data-part]")) return
    frame.dataset.ready = ""
  }
  frame.addEventListener("load", bind)
  bind()
}
for (const table of document.querySelectorAll("article table")) {
  const labels = [...table.querySelectorAll("th")].map((t) => t.textContent)
  for (const row of table.tBodies[0].rows)
    for (const cell of row.cells) cell.dataset.column = labels[cell.cellIndex]
}
// Keep the view in the URL so back/forward and old building fragments work.
const views = [...document.querySelectorAll(".quarter-views a")]
if (views.length) {
  function syncView() {
    // During initial navigation the URL can precede the browser's :target update.
    const full = $("#full-text").contains(document.getElementById(location.hash.slice(1)))
    for (const tab of views) {
      const current = tab.hash === (full ? "#full-text" : "#schematic")
      tab.setAttribute("aria-selected", String(current))
      tab.tabIndex = current ? 0 : -1
    }
    if (full) $(".layers").open = false
  }
  syncView()
  addEventListener("hashchange", syncView)
  for (const tab of views)
    tab.addEventListener("keydown", (event) => {
      const next = {
        Home: views[0],
        End: views[1],
        ArrowLeft: views.find((x) => x !== tab),
        ArrowRight: views.find((x) => x !== tab),
        " ": tab,
      }[event.key]
      if (!next) return
      event.preventDefault()
      next.click()
      next.focus({ preventScroll: true })
    })
}
const tabs = [...document.querySelectorAll(".tabs:not(.quarter-views) a")]
const sections = tabs.map((t) => document.getElementById(decodeURIComponent(t.hash.slice(1))))
// The title can wrap on small screens. Keep linked sections below both bars.
const heading = $(".page-heading")
let offset = 0
let activeIndex = -1
function activeTab() {
  if (!tabs.length) return
  const atEnd = scrollY > 0 && scrollY + innerHeight >= root.scrollHeight - 1
  const current = atEnd
    ? sections.length - 1
    : sections.findLastIndex((h) => h.getBoundingClientRect().top <= offset + 8)
  if (current === activeIndex) return
  const tab = tabs[current]
  if (tab) {
    const rail = tab.parentElement
    const x = tab.getBoundingClientRect().left - rail.getBoundingClientRect().left
    if (x < 0 || x + tab.offsetWidth > rail.clientWidth)
      rail.scrollLeft += x + (tab.offsetWidth - rail.clientWidth) / 2
  }
  tabs[activeIndex]?.classList.remove("active")
  tab?.classList.add("active")
  activeIndex = current
}
function measureHeading() {
  offset = $("header").offsetHeight + heading.offsetHeight + 10
  root.style.setProperty("--heading-offset", offset + "px")
  activeTab()
}
measureHeading()
new ResizeObserver(measureHeading).observe(heading)
if (tabs.length) addEventListener("scroll", activeTab, { passive: true })
const viewer = $("#image-viewer")
if (viewer) {
  const caption = $("#image-caption")
  const steps = viewer.querySelectorAll("[data-step]")
  const position = viewer.querySelector(".photo-controls span")
  let group, index
  function display(link) {
    const preview = link.querySelector("img")
    const figure = viewer.querySelector("figure")
    const photo = new Image()
    photo.alt = preview.alt
    // Keep the frame visible on slow connections. A late image must never
    // replace a newer selection after rapid navigation.
    function showPreview() {
      const copy = preview.cloneNode()
      copy.loading = "eager"
      figure.replaceChildren(copy)
    }
    if (!viewer.open) showPreview()
    photo.onload = () => {
      if (group[index] === link) figure.replaceChildren(photo)
    }
    photo.onerror = () => {
      if (group[index] === link) showPreview()
    }
    photo.src = link.href
    caption.textContent = link.dataset.caption || ""
    caption.hidden = !caption.textContent
    caption.scrollTop = 0
    position.textContent = group.length > 1 ? (index + 1) + " / " + group.length : ""
    for (const step of steps) step.hidden = group.length === 1
    viewer.setAttribute("aria-label", photo.alt || "Full-size image")
  }
  for (const link of document.querySelectorAll(".inline-image > a")) {
    link.addEventListener("click", (event) => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return
      event.preventDefault()
      group = Array.from(link.closest(".game-shots")?.querySelectorAll("a") || [link])
      index = group.indexOf(link)
      display(link)
      viewer.showModal()
    })
  }
  function stepBy(offset) {
    index = (index + offset + group.length) % group.length
    display(group[index])
  }
  for (const step of steps) step.onclick = () => stepBy(Number(step.dataset.step))
  viewer.addEventListener("keydown", (event) => {
    if (!["ArrowLeft", "ArrowRight"].includes(event.key) || group.length < 2) return
    event.preventDefault()
    stepBy(event.key === "ArrowRight" ? 1 : -1)
  })
  viewer.querySelector("[autofocus]").onclick = () => viewer.close()
  viewer.onclick = (event) => {
    if (event.target === viewer) viewer.close()
  }
}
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
    a.href =
      d.url +
      (d.hasFullText && term && pos >= 0 && !d.title.toLowerCase().includes(term)
        ? "#full-text"
        : "")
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
// A search result can switch panels in this same document.
results.addEventListener("click", (event) => {
  if (event.target.closest("a")) dlg.close()
})
$("#finder button").onclick = () => dlg.close()
document.addEventListener("keydown", (e) => {
  if (e.key === "/" && !$("dialog[open]")) {
    e.preventDefault()
    $("#search").click()
  }
  if (e.key === "Enter" && e.target === query) results.querySelector("a")?.click()
})
