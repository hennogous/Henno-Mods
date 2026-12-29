import { go, mark, makers, buyers, icon, cost, y, jobs, pair, perks, civic } from "./model.mjs"

// Positions are in the same abstract space as the supply paths, independent of the skin.
function at(x, y, w, h, body) {
  return `<div class="spot" style="left:${x / 14}%;top:${y / 7.2}%;width:${w / 14}%;height:${h / 7.2}%">${body}</div>`
}
const node = (key, body, cls, path) => go(key, body, "node " + cls, path)
const group = ["w", "t", "f"]
function producer(i) {
  const m = makers[i]
  return node(
    m.key,
    `<div class="portrait">${mark(m.key)}<div><small>${m.type} · 0${i + 2}</small><strong>${m.title}</strong></div></div>
 <div class="facts"><span>${m.unlock}</span>${cost(m)}</div>
 <div class="mini">${i ? y("+1", "citizen") + " " + y("+1", "amenity") + (i === 1 ? " City" : " Within 6 tiles") : "Cloth for both local buyers"}</div>`,
    "producer m" + i,
    group[i],
  )
}
function client(b) {
  const { key, title, host, job, i, district } = b
  return `<div class="node client m${i}" data-path="${group[i]}">
 ${go("story-" + key, `${icon(key)}<div><strong>${title}</strong><small>${host}</small></div>${district ? icon(district, "badge") : ""}`, "customer")}
 ${job ? go("story-" + key, `${icon(job[0])}<b>${job[1]}</b>${i < 2 ? icon(civic[i], "badge") + job[2] : district ? y("+1", "citizen") : ""}`, "role") : ""}
 ${i < 2 && job ? `<div class="mini">${perks(b)} ${i === 0 ? " · Naval ≤ Renaissance" : ""}</div>` : ""}</div>`
}
function material(s) {
  const id = s ? "special" : "base",
    kind = s ? "specialty" : "base",
    group = s ? "f" : "w t f"
  const rows = s ? ["dyes", "silk", "silver"] : ["cotton", "sheep"]
  return `<div class="node material" data-path="${group}"><div>${go(id, "<small>01 · " + (s ? "Specialty" : "Base") + " materials</small>")}${rows.map((k, i) => `<button data-go="${id}" data-pick="${kind}" data-index="${i}" title="${k}" aria-label="Follow ${k}">${icon(k, "resource")}</button>`).join("")}</div>
  ${go(id, "<small>Improvements</small>" + (s ? ["plantation", "mine"] : ["plantation", "pasture"]).map((k) => icon(k)).join(""))}</div>`
}
// The seller is on the right for the west branch and on the left for the east branch.
function flow(story, path, amount, to, unit = "", flip = false, vertical = false) {
  return go(
    "story-" + story,
    `<span class="send">${pair(amount)}</span><span class="back">${y("+" + amount, to)}</span>${unit ? `<small>${unit}</small>` : ""}`,
    "flow " + (flip ? "flip " : "") + (vertical ? "vertical" : ""),
    path,
  )
}
export function board() {
  return `<div class="canvas"><div class="board"><div class="scene">
 ${at(346, 182, 708, 456, '<div class="boundary"></div>')}
 <svg class="lines" viewBox="0 0 1400 720" aria-hidden="true">
 <g data-path="t"><path d="M338 427V471Q338 481 348 481H355M338 620V567Q338 557 348 557H355"/></g>
 <g data-path="f"><path d="M1040 256H1046Q1056 256 1056 266V628M1046 256Q1056 256 1056 246V227"/></g></svg>
 ${at(289, 7, 372, 98, material(false))}
 ${at(736, 7, 372, 98, material(true))}
 ${at(665, 12, 68, 88, go("base", `${icon("industry")}×2<br>${icon("corporation")}×3`, "multipliers", "w f"))}
 ${at(358, 105, 234, 98, flow("cultivate", "w", 1, "culture", "", false, true))}
 ${at(806, 105, 234, 98, flow("silk", "f", 1, "culture", "", false, true))}
 ${at(355, 203, 240, 143, producer(0))}
 ${at(355, 458, 240, 143, producer(1))}
 ${at(800, 203, 240, 143, producer(2))}
 ${at(355, 346, 240, 112, flow("cloth", "w t", 1, "culture", "", false, true))}
 ${at(603, 226, 189, 90, flow("cloth", "w f", 1, "culture", "Local cloth"))}
 ${at(8, 185, 246, 162, client(buyers[0]))}
 ${at(8, 382, 246, 90, client(buyers[1]))}
 ${at(8, 538, 246, 162, client(buyers[2]))}
 ${at(256, 223, 97, 88, flow("lighthouse", "w", 1, "production", "", true))}
 ${[1, 2].map((i, j) => at(255, 377 + j * 192, 82, 100, flow(buyers[i].key, "t", 0.1, "culture", "per Citizen", true))).join("")}
 ${at(1145, 23, 247, 118, node("stories", `<b>${icon("opera")} Opera and Ballet</b><div>${jobs(2)}</div><small>Each supplied Fashion House</small>`, "civic", "f"))}
 ${buyers
   .slice(3)
   .map((b, j) => at(1145, 175 + j * 134, 247, 118, client(b)))
   .join("")}
 ${at(1056, 185, 87, 99, flow("amphitheater", "f", 1, "culture", "per 5 Citizens"))}
 ${[1, 2, 3].map((j) => at(1056, 192 + j * 134, 87, 86, flow(buyers[j + 3].key, "f", 1, "culture", "per 5 Citizens"))).join("")}
 ${at(630, 367, 410, 97, go("quarter", `${icon("quarter")}<div><strong>Tailors’ Quarter</strong><small>Craftsmanship · ${cost({ cost: 60, maintenance: 1 })} · ${icon("culture", "y-icon")} Culture</small></div>`, "crest", "w t f"))}
 ${at(627, 477, 414, 60, go("workers", `${icon("citizen")}<span><b>Per worker</b><small>Plus one slot each</small></span><div>${icon("tailor")}${y("+2", "culture")}${y("+1", "gold")}</div><div>${icon("fashion")}${y("+1", "culture")}${y("+2", "gold")}</div>`, "band", "t f"))}
 ${at(627, 551, 414, 68, go("routes", `${icon("trader")}<span><b>Incoming trade</b><small>Supplied · Tailor & House</small></span><div>${pair()} <b>⇄</b> ${y("+1", "culture")}${y("+1", "amenity")}</div>`, "band", "t f"))}
 ${at(337, 651, 728, 65, go("quarter", `<span>${y("+1", "production")} per resource<br>or 2 river segments</span><span>${icon("harbor")}${y("+1", "gold")} ⇄ ${y("+1", "production")}</span><span>${["hub", "holy", "theater"].map((k) => icon(k)).join("")}${y("+1", "gold")} ⇄ ${y("+1", "culture")}</span><span>City Lights<br>+ 2 districts</span>`, "band footing", "w t f"))}
 </div></div></div>`
}
