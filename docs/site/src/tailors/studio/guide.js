import { sale } from "../shared.js"
const $ = (s) => document.querySelector(s)
const all = (s) => [...document.querySelectorAll(s)]
const panels = new Map(all("[data-panel]").map((el) => [el.dataset.panel, el]))
const root = document.documentElement
const defaults = {
  base: 0,
  specialty: 0,
  materials: 3,
  baseTier: 0,
  specialTier: 0,
  naval: 1,
  divine: 1,
  opera: 1,
  origin: 0,
  pop: 12,
  filter: 0,
}
const aliases = {
  routes: "story-routes",
  base: "story-cultivate",
  special: "story-silk",
  workers: "quarter",
}
const materialNames = { base: "Base Materials", special: "Specialty Materials" }
const sellers = ["", "workshop", "tailor", "fashion"]
const state = { ...defaults }
let current,
  skin = root.dataset.ui
history.scrollRestoration = "manual"
function address() {
  const url = new URL(location.href)
  url.search = ""
  if (skin === "civ6") url.searchParams.set("ui", "civ6")
  for (const [k, v] of Object.entries(state)) if (v !== defaults[k]) url.searchParams.set(k, v)
  url.hash = current === "board" ? "" : current
  return url
}
function remember() {
  history.replaceState({ ...history.state, scroll: window.scrollY }, "", address())
}
function show(id, scroll = 0) {
  current = panels.has(id) ? id : "board"
  for (const [key, p] of panels) p.hidden = key !== current
  $(".detail").hidden = current === "board"
  const tab = current.startsWith("story-")
    ? "stories"
    : panels.get(current).querySelector(".medal")
      ? "board"
      : current
  for (const el of all("nav button"))
    el.setAttribute("aria-current", el.dataset.go === tab ? "page" : "false")
  $(".crumb span").textContent = panels.get(current).querySelector("h2")?.textContent || ""
  root.dataset.ui = skin
  for (const el of all("[data-skin]")) el.setAttribute("aria-pressed", el.dataset.skin === skin)
  highlight(null)
  update()
  $("main").focus({ preventScroll: true })
  window.scrollTo(0, scroll)
}
function restore() {
  const params = new URLSearchParams(location.search)
  for (const [key, value] of Object.entries(defaults)) {
    const v = Number(params.get(key))
    state[key] =
      params.has(key) &&
      (key === "pop"
        ? Number.isInteger(v) && v >= 1 && v <= 40
        : !!$('[data-choice="' + key + '"][data-index="' + v + '"]'))
        ? v
        : value
  }
  show(location.hash.slice(1), history.state?.scroll || 0)
}
function navigate(id, section, button) {
  remember()
  if (button?.dataset.pick) state[button.dataset.pick] = Number(button.dataset.index)
  if (id === "ledger") {
    const index = sellers.indexOf(current)
    state.filter = index > 0 && button.closest(".paper") ? index : 0
  }
  current = aliases[id] || id
  history.pushState({ guide: true }, "", address())
  show(current)
  if (section) document.getElementById(section)?.scrollIntoView()
}
function update() {
  const p = panels.get(current)
  for (const btn of p.querySelectorAll("button[data-go]")) {
    btn.disabled = (aliases[btn.dataset.go] || btn.dataset.go) === current
  }
  const find = (s) => [...p.querySelectorAll(s)]
  const base = !!(state.materials & 1),
    specialty = !!(state.materials & 2)
  const supplied = (i) => base && (Number(i) !== 2 || specialty)
  const active = (i) => state[["naval", "divine", "opera"][i]] && supplied(i)
  for (const el of find("[data-choice]"))
    el.setAttribute("aria-pressed", state[el.dataset.choice] === Number(el.dataset.index))
  for (const el of find(".population")) {
    el.querySelector("input").value = state.pop
    el.querySelector("output").value = state.pop
  }
  for (const el of find("[data-scene]"))
    el.hidden = state[el.dataset.scene] !== Number(el.dataset.index)
  for (const el of find("[data-needs]"))
    el.hidden = !(el.dataset.needs === "base" ? base : specialty)
  for (const el of find("[data-ending]")) el.hidden = !active(el.dataset.ending)
  for (const el of find("[data-paused]")) el.hidden = !!active(el.dataset.paused)
  for (const el of find("[data-service]")) {
    const i = el.dataset.service
    el.classList.toggle("off", !active(i))
    el.querySelector("[data-status]").textContent = !supplied(i)
      ? "Needs " + (!base ? "Base" : "Specialty") + " supply"
      : active(i)
        ? "Active"
        : "Civic locked"
  }
  // Each material improvement and each route can drop out independently of building sales.
  for (const row of find(".deal")) {
    const [from] = row.dataset.actors.split(" ")
    const eligible = row.dataset.route
      ? !state.origin && supplied(from === "tailor" ? 1 : 2)
      : from === "base"
        ? base
        : from === "special"
          ? specialty
          : true
    const values = {
      citizens: sale(state.pop, false),
      groups: sale(state.pop, true),
      flat: 1,
      base: state.baseTier + 1,
      special: state.specialTier + 1,
      route: 1,
    }
    for (const el of row.querySelectorAll("[data-scale]"))
      el.textContent = "+" + (eligible ? values[el.dataset.scale] : 0)
    if (row.querySelector('[data-scale="groups"],[data-scale="citizens"]')) {
      const label = row.querySelector(".receiver small")
      if (!label.dataset.host) label.dataset.host = label.textContent
      label.textContent = state.pop + " Citizens · " + label.dataset.host
    }
    row.classList.toggle("off", !eligible)
    row.hidden =
      current === "ledger" &&
      !!state.filter &&
      !row.dataset.actors.split(" ").includes(sellers[state.filter])
  }
  for (const key of ["base", "special"]) {
    const k = key === "base" ? "base" : "specialty"
    const picked = $('[data-choice="' + k + '"][data-index="' + state[k] + '"]')
    for (const el of find('[data-fibre="' + k + '"]'))
      el.textContent = picked
        .querySelector("span")
        .firstChild.textContent.replace("*", "")
        .toLowerCase()
        .replace("sheep", "wool")
        .replace("llamas", "llama wool")
    for (const el of find('.party[data-go="' + key + '"],.chip[data-go="' + key + '"]')) {
      el.querySelector("img").src = picked.querySelector("img").src
      const name = picked.querySelector("span").firstChild.textContent
      const label = el.querySelector("b") || el.lastChild
      label.textContent = name
      el.title = materialNames[key]
    }
  }
  for (const el of find(".group")) el.hidden = !el.querySelector(".deal:not([hidden])")
  for (const el of find("[data-cost-control]")) el.hidden = state.filter === 2
  for (const el of find("[data-trading]")) el.hidden = state.filter === 1
  for (const el of find("[data-districts]")) el.hidden = !!state.filter
}
document.addEventListener("click", (event) => {
  const el = event.target.closest("button")
  if (!el) return
  const { go, skin: next, choice, index, section } = el.dataset
  if (el.dataset.pan) {
    $(".canvas").classList.remove("fit")
    $("#fit").setAttribute("aria-pressed", "false")
    $("#fit").textContent = "Fit diagram"
    pan(Number(el.dataset.pan))
  } else if (next) {
    skin = next
    root.dataset.ui = skin
    for (const btn of all("[data-skin]"))
      btn.setAttribute("aria-pressed", btn.dataset.skin === skin)
    remember()
  } else if (el.id === "back") {
    if (history.state?.guide) history.back()
    else navigate("board")
  } else if (go) {
    if ((aliases[go] || go) !== current) navigate(go, section, el)
  } else if (choice) {
    state[choice] = Number(index)
    update()
    remember()
  } else if (el.id === "fit") {
    const fit = $(".canvas").classList.toggle("fit")
    el.setAttribute("aria-pressed", fit)
    el.textContent = fit ? "Enlarge" : "Fit diagram"
  }
})
document.addEventListener("input", (e) => {
  if (e.target.matches(".population input")) {
    state.pop = Number(e.target.value)
    update()
    remember()
  }
})
window.addEventListener("popstate", restore)
function pan(index) {
  const canvas = $(".canvas")
  canvas.scrollLeft = canvas.scrollWidth * [0, 0.34, 0.66, 1][index] - canvas.clientWidth / 2
}
const paths = all(".scene [data-path]")
function highlight(el) {
  const node = el?.closest("[data-path]")
  const path = node?.dataset.path.split(" ")
  for (const item of paths)
    item.classList.toggle(
      "dim",
      !!path && !path.some((k) => item.dataset.path.split(" ").includes(k)),
    )
}
for (const type of ["pointerover", "focusin"])
  $(".scene").addEventListener(type, (e) => highlight(e.target))
for (const type of ["pointerleave", "focusout"])
  $(".scene").addEventListener(type, () => highlight())
restore()
if (current === "board") pan(1)
