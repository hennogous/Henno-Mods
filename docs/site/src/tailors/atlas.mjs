import {
  art,
  buyers,
  cost,
  jobs,
  lines,
  makers,
  pins,
  rate,
  resources,
  sale,
  y,
} from "./overview.mjs"

// A city illustration, not a claim that every Wonder fits in one adjacency ring.
function landscape() {
  const grove = (x, y, n) =>
    Array.from(
      { length: n },
      (_, i) => `<use href="#tree" x="${x + ((i * 37) % 95)}" y="${y + ((i * 23) % 40)}"/>`,
    ).join("")
  const block = (x, y, n) =>
    Array.from(
      { length: n },
      (_, i) =>
        `<use href="#roof" x="${x + (i % 6) * 20 + 4 * Math.sin(i)}" y="${y + Math.floor(i / 6) * 14 + 5 * Math.cos(i)}"/>`,
    ).join("")
  const roads = [
    "M160 65 Q313 79 375 212",
    "M595 70 Q627 111 620 228",
    "M120 210 Q240 182 375 212",
    "M375 212 Q337 294 425 331",
    "M375 212 Q509 163 620 228",
    "M425 331 Q294 341 160 411",
    "M425 331 Q560 319 618 411",
    ...[143, 225, 307, 389].map((y) => "M620 228 Q738 229 764 " + y + " H930"),
  ]
    .map(
      (d, i) =>
        `<path d="${d}" data-lines="${["w", "f", "w", "w t", "w f", "t", "t"][i] || "f"}"/>`,
    )
    .join("")
  return `<svg class="land" aria-hidden="true" viewBox="0 0 1120 480" preserveAspectRatio="none">
 <defs>
 <pattern id="plots" patternUnits="userSpaceOnUse" width="50" height="50" patternTransform="rotate(22)">
 <rect width="50" height="50" fill="#dbc783"/><path d="M2 0V50 M9 0V50 M16 0V50 M23 0V50 M30 0V50 M37 0V50 M44 0V50" stroke="#fff1bc" stroke-width="2"/><path d="M0 0H50V50" stroke="#989d59" fill="none" stroke-width="4"/></pattern>
 <pattern id="waves" width="33" height="19" patternUnits="userSpaceOnUse"><path d="M0 7q8-5 16 0t17 0" stroke="#507f8c" fill="none" opacity=".28"/></pattern>
 <pattern id="paper" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1" fill="#947a46" opacity=".15"/><circle cx="8" cy="10" r=".6" fill="#947a46" opacity=".22"/></pattern>
 <g id="tree" stroke="#697f46" stroke-linejoin="round"><path d="M0 0V6" stroke-width="2"/><path d="M-7 0L-3-7H-5L0-17 5-7H3L7 0Z" fill="#98ad69"/><path d="M0-12L4-1H0" fill="#708e5a" stroke="none"/></g>
 <g id="roof" stroke="#b0966a" stroke-linejoin="round"><path d="M0 0H17V11H0Z" fill="#f3e5b7"/><path d="M-2 2L5-6H14L19 2Z" fill="#c47d56"/><path d="M7 11V6H10V11" fill="#97704e"/></g>
 <g id="way" fill="none" stroke-linecap="round">${roads}</g>
 </defs>
 <rect width="1120" height="480" fill="#eee3bc"/>
 <path d="M0 0H1120V70Q930 50 792 114T520 105Q355 79 282 141T0 119Z" fill="#c0ca8e"/>
 <path d="M40 0H314L268 110 190 139 32 92Z M444 0H727L754 72 586 117 477 90Z" fill="url(#plots)"/>
 <path d="M0 316Q120 303 236 360T459 404Q598 398 782 455L1120 398V480H0Z" fill="#cbd29b"/>
 <path d="M330 -15C340 106 252 96 267 190S239 351 330 389 374 421 450 493" fill="none" stroke="#fbf4d0" stroke-width="26"/>
 <path d="M330 -15C340 106 252 96 267 190S239 351 330 389 374 421 450 493" fill="none" stroke="#79b8c2" stroke-width="18"/>
 <path d="M0 86Q152 121 130 194T50 301Q32 335 0 326Z" fill="#8bc3c6" stroke="#5698a6" stroke-width="2"/>
 <path d="M0 86Q152 121 130 194T50 301Q32 335 0 326Z" fill="url(#waves)"/>
 <rect width="1120" height="480" fill="url(#paper)"/>
 <g opacity=".8">${grove(4, 42, 12)}${grove(343, 65, 21)}${grove(656, 104, 11)}${grove(671, 432, 16)}${grove(263, 439, 20)}${grove(48, 323, 14)}${grove(15, 461, 10)}
 ${block(122, 130, 13)}${block(121, 266, 16)}${block(466, 107, 14)}${block(572, 306, 18)}${block(384, 387, 12)}${block(869, 418, 23)}${block(978, 418, 14)}</g>
 <path d="M317 180L455 125 665 138 726 211 653 313 436 377 301 311Z" fill="#b66ba6" fill-opacity=".26" stroke="#9e619c" stroke-width="2.5" stroke-dasharray="6 5"/>
 <use href="#way" stroke="#b69361" stroke-width="9"/><use href="#way" stroke="#fff6d8" stroke-width="6"/><use href="#way" stroke="#9b714d" stroke-width="1.7" stroke-dasharray="3 5"/>
 <g stroke="#905a38" stroke-width="4" fill="none"><path d="M239 190l50 6M239 201l50 6M258 356l42-22M265 367l40-22"/></g>
 <g fill="#e1c589" stroke="#ad8961"><path d="M245 190l38 5-2 11-38-5Z M266 352l28-15 6 11-28 15Z"/></g></svg>`
}
const at = (x, y, width, html, cls = "") =>
  `<div class="map-pin ${cls}" style="left:${x / 11.2}%;top:${y / 4.8}%;width:${width / 11.2}%">${html}</div>`
function venue(index, x, top, w) {
  const b = buyers[index],
    i = b.i
  const building = pins(
    b.key,
    art(b.key, "monument") + `<span><b>${b.title}</b><small>${b.host}</small></span>`,
    lines[i],
    "map-client",
  )
  const job = b.job
    ? pins(
        b.job[0],
        art(b.job[0]) +
          `<span>${b.job[1]}${i === 2 ? (b.district ? `<small>${y("+1", "citizen")} slot</small>` : "") : `<small>${b.job[2]}</small><small>${jobs(i)}</small>`}</span>`,
        lines[i],
        "map-role",
      )
    : ""
  return at(x, top, w, building + job, "map-venue " + (index > 2 ? "theatres" : ""))
}
export function atlas() {
  return `<div class="map-scroll" tabindex="0" aria-label="Illustrated Tailors’ Quarter. Scroll sideways on small screens."><div class="town">
 ${landscape()}
 ${at(158, 58, 208, pins("base", resources() + `<span><b>Base</b><small>Cotton · Wool (Sheep)</small></span>`, "w t f"), "field")}
 ${at(588, 57, 286, pins("special", resources(true) + `<span><b>Specialty</b><small>Dyes · Silk · Silver</small></span>`, "f"), "field")}
 ${makers
   .map((m, i) =>
     at(
       ...[
         [365, 186, 182],
         [405, 341, 187],
         [621, 220, 205],
       ][i],
       pins(
         m.key,
         art(m.key, "house") +
           `<b>${m.title}</b><small>${m.unlock} · ${cost(m)}</small>` +
           (i
             ? `<small>${y("+1", "amenity")} ${i === 1 ? "local" : "6 tiles"} · ${y("+1", "citizen")} slot</small><small>Worker ${y(i === 1 ? "+2" : "+1", "culture")}${y(i === 1 ? "+1" : "+2", "gold")}</small>`
             : ""),
         lines[i],
         "map-building",
       ),
       "map-maker",
     ),
   )
   .join("")}
 ${venue(0, 128, 212, 205)}${venue(1, 616, 416, 205)}${venue(2, 146, 405, 215)}
 ${at(932, 61, 340, `<b>Opera and Ballet</b><span>Each Service ${jobs(2)}</span>`, "marquee")}
 ${[3, 4, 5, 6].map((n, i) => venue(n, 932, 143 + 82 * i, 346)).join("")}
 </div></div>
 <div class="map-prices">${makers.map((m, i) => pins(m.key, `<b>${m.title}</b> ${rate(i)} ${sale(i)}`, lines[i])).join("")}</div>`
}
