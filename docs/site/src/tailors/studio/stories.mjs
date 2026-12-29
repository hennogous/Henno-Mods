import { base } from "../../../settings.mjs"
import { tailorsDesign } from "../../content.mjs"
import {
  go,
  mark,
  makers,
  buyers,
  icon,
  y,
  line,
  transfers,
  materialControl,
  population,
  control,
  perks,
  chip,
} from "./model.mjs"

const materials = tailorsDesign.materials
// Material scenes are shared across destinations. Gold can come from either mod.
const scenes = {
  Cotton:
    "By sunrise the pickers have filled a cart with cotton. By noon the spinners have found the end of the first thread.",
  Sheep:
    "The shearers have left a fleece at the workshop door. A weaver teases out a handful and holds it up to the light.",
  Flax: "The flax has soaked long enough. A worker breaks the stalks and combs out the pale fibres.",
  Bamboo: "Strips of bamboo dry in the courtyard. The finest fibres go to the weaver.",
  Hemp: "The rope makers were here first. The spinners bargain for the softest of the remaining hemp.",
  Llamas: "A caravan has brought two sacks of llama fleece. The weavers sort the wool by shade.",
  Dyes: "A dyer lifts a test strip from the vat. This time the colour holds.",
  Silk: "There is just enough silk on the last reel for a gleaming border.",
  Silver: "The silversmith draws a wire so fine the embroiderer can thread it through a needle.",
  Cashmere: "A combful of cashmere turns the roughest edge into a soft lining.",
  Gold: "The goldsmith winds a ribbon of gold around a thread. A little will catch the light from the back row.",
}
const tales = {
  lighthouse: [
    "A sail before the tide",
    "A crew is waiting at the Lighthouse. The last bolt of cloth is already on the sailmaker’s bench.",
    "The Dockmaster gives the signal. The new sail fills just as the tide turns.",
  ],
  market: [
    "Market day",
    "A coat cut for one customer has drawn a crowd. The Tailor stays at the Market until dusk.",
    "The last buyer goes home in a coat still warm from the iron.",
  ],
  temple: [
    "The frayed hem",
    "The Temple has asked the Tailor for a new vestment. Someone has pinned a scrap of the old one to the order.",
    "The Sacristan folds the new vestment along the creases of the old one.",
  ],
  amphitheater: [
    "A change in the wings",
    "The Fashion House sends two nearly identical cloaks to the Amphitheater. A small stitch marks the one that must come off in a hurry.",
    "The Stage Manager swaps the cloaks in the dark. The audience never sees a hand.",
  ],
  bolshoi: [
    "A final turn",
    "At the Bolshoi Theatre the company needs a skirt that will settle on the very last beat. The Fashion House cuts the panels on the bias.",
    "The Ballet Dancer turns. The hem comes to rest with the orchestra.",
  ],
  broadway: [
    "A pocket for the letter",
    "A Broadway costume comes back to the Fashion House. The lead wants a hidden pocket within easy reach.",
    "The Musical Actor finds the letter on cue. The front row gasps.",
  ],
  sydney: [
    "Across the water",
    "A parcel from the Fashion House crosses the water to the Sydney Opera House. Inside is a collar cut low enough to breathe in.",
    "The Opera Singer takes a long breath. The last note carries all the way to the doors.",
  ],
}
const asset = (k) => (k === "GOLD" ? "resource-gold" : k.toLowerCase())
export function swatches(kind) {
  const rows = materials[kind]
  return `<div class="swatches"><b>${kind === "base" ? "Base" : "Specialty"}</b>${rows.map(([k, label, mod, animal], i) => `<button data-choice="${kind}" data-index="${i}" aria-pressed="${i === 0}" title="${label} ${mod}">${icon(asset(k))}<span>${label}${animal ? "*" : ""}<small>${mod}</small></span></button>`).join("")}</div>`
}
const scene = (kind) =>
  materials[kind]
    .map(([k, label], i) => `<span data-scene="${kind}" data-index="${i}">${scenes[label]} </span>`)
    .join("")
export const sourceNote = `<small>* Requires Include animal resources. Sheep qualify either way. <a href="${base}design/materials/">Material sources ↗</a></small>`
export function destinations(list = buyers) {
  return `<div class="destinations">${list.map((b) => go("story-" + b.key, `${mark(b.key)}<span><small>${b.title} · ${b.job?.[1] || "Sale"}</small><strong>${tales[b.key][0]}</strong></span>${b.job ? icon(b.job[0]) : "›"}`, "destination m" + b.i)).join("")}</div>`
}
export function catalog() {
  return `<h2>Where will the cloth go?</h2>
 <p>Choose a fibre, a finish for the Fashion House, and the person who will put them to work.</p>
 ${swatches("base")}${swatches("specialty")}${sourceNote}
 <h3>Six Services</h3>${destinations(buyers.filter((b) => b.job))}
 <h3>Other journeys</h3><div class="links">${go("story-market", "Market day")}${go("story-cloth", "Two orders at the loom")}${go("story-routes", "The travelling merchant")}<a href="${base}Extras/tailors-story/">Follow the cloth ↗</a></div>`
}
export function outcome(b) {
  if (!b.job) return `<p>The Market buys clothing. This sale has no associated Service.</p>`
  const [k, title, civic, host, bonus, , point] = b.job
  return `<div class="reward m${b.i}" data-service="${b.i}">${mark(k)}<div><small>${civic} · <span data-status></span></small><strong>${title}</strong>
 <div class="benefits">${perks(b)}</div><p>${bonus} and +1 ${point} point per adjacent supplied ${makers[b.i].title}.${host ? " One Citizen slot in the " + host + "." : ""}</p></div></div>`
}
export function story(b) {
  const [title, order, end] = tales[b.key],
    f = b.i === 2
  const path = transfers.filter(
    (t) =>
      t.scale === "base" ||
      (f && t.scale === "special") ||
      (b.i && t.from === "workshop" && t.to === makers[b.i].key) ||
      t.to === b.key,
  )
  return `<div class="split story"><div class="paper m${b.i}">
 <small>${b.host} · ${b.job?.[1] || "Ordinary sale"}</small><h2>${title}</h2>
 <div class="process">${path
   .filter((t) => t.scale !== "special")
   .map((t) =>
     t.from === "fashion"
       ? chip(t.from)
       : chip(t.from) + (t.from === "workshop" && f ? " + " + chip("special") : ""),
   )
   .join(" › ")} › ${mark(b.key)}${b.job ? " › " + mark(b.job[0]) : ""}</div>
 <div class="prose"><p data-needs="base">${scene("base")} ${b.i === 0 ? 'The weaver sets the strongest <span data-fibre="base"></span> aside for the fleet.' : b.i === 1 ? 'The Tailor takes the first roll of <span data-fibre="base"></span> cloth.' : 'The finest <span data-fibre="base"></span> goes to the Fashion House.'}</p>${f ? `<p data-needs="specialty">${scene("specialty")}</p>` : ""}<p>${order}</p>
 ${b.job ? `<p class="ending" data-ending="${b.i}">${end}</p><p data-paused="${b.i}">The order stands. The ${b.job[1]}’s part in the story is still to come.</p>` : `<p>${end}</p>`}</div>
 ${swatches("base")}${f ? swatches("specialty") : ""}${sourceNote}</div>
 <div><h3>From material to adjacent customer</h3>
 ${path.map((t) => line(t)).join("")}
 ${b.i ? population() : ""}
 ${b.job ? `<div class="controls">${materialControl()}${control(["naval", "divine", "opera"][b.i], b.job[2], ["Locked", "Unlocked"], 1)}</div>` : ""}
 ${outcome(b)}
 <small>Ordinary sales between buildings continue without local material supply.</small>
 <div class="links">${go("stories", "Another ending")}${go(makers[b.i].key, "Building card")}${go("ledger", "All exchanges")}</div></div></div>`
}
