import { base } from "../../settings.mjs"
const serviceIcons = new Set(["dock", "sacristan", "manager", "dancer", "actor", "singer"])
export const picture = (key, cls = "art") =>
  `<img class="${cls}${serviceIcons.has(key) ? " job-icon" : ""}" src="${base}images/tailors/${key}.png" alt="">`
export function amount(n, key, label = key) {
  return `<span class="quantity">${n > 0 ? "+" : ""}${n} ${picture(key, "coin")}<span>${label[0].toUpperCase() + label.slice(1)}</span></span>`
}
export const button = (id, field, value, label, pressed, cls = "") =>
  `<button id="${id}" class="${cls}" type="button" data-field="${field}" data-value="${value}" ${pressed == null ? "" : 'aria-pressed="' + pressed + '"'}>${label}</button>`
export const choice = (field, labels, index) =>
  `<div class="choices">${labels.map((label, i) => button(field + i, field, i, label, i === index)).join("")}</div>`
// Both parties use the customer city's population. Adjacent sales work
// even when the seller lacks the improvements needed for a Service.
export function sale(n, specialty) {
  return specialty ? Math.floor(n / 5) : n / 10
}
export const proceeds = (n) => `${amount(n, "production")} ${amount(n, "gold")}`
export const serviceInfo = {
  lighthouse: [
    "dock",
    "Dockmaster",
    "Naval Tradition",
    "Harbor",
    "+20% Production toward Renaissance Era or earlier naval units",
    "admiral",
    "Great Admiral",
  ],
  temple: [
    "sacristan",
    "Sacristan",
    "Divine Right",
    "Holy Site",
    "+10% Faith",
    "prophet",
    "Great Prophet",
  ],
  amphitheater: [
    "manager",
    "Stage Manager",
    "Opera and Ballet",
    "Theater Square",
    "+2 Tourism",
    "artist",
    "Great Artist",
  ],
  bolshoi: [
    "dancer",
    "Ballet Dancer",
    "Opera and Ballet",
    "",
    "+2 Tourism",
    "artist",
    "Great Artist",
  ],
  broadway: [
    "actor",
    "Musical Actor",
    "Opera and Ballet",
    "",
    "+2 Tourism",
    "artist",
    "Great Artist",
  ],
  sydney: [
    "singer",
    "Opera Singer",
    "Opera and Ballet",
    "",
    "+2 Tourism",
    "artist",
    "Great Artist",
  ],
}
export function benefit(key) {
  const [, , , district, bonus, person, title] = serviceInfo[key]
  return `${picture(person === "artist" ? "tourism" : person === "prophet" ? "faith" : "production", "coin")} ${bonus} · ${amount(1, person, title + " point")}${district ? " · " + amount(1, "citizen", "Citizen slot") + " in the " + district : ""}`
}
