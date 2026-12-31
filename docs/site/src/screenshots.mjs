import { readFileSync } from "node:fs"
import { load } from "cheerio"
import { base } from "../settings.mjs"

const { photos, galleries } = JSON.parse(readFileSync("../../design/images/screenshots.json", "utf8"))
export const screenshots = photos

// Cards and full text share a gallery. The two Mill cards have separate
// examples, while their shared article shows both sets of photos.
export function gallery(key, required = false) {
  const ids = galleries[key]
  if (!ids && !required) return ""
  if (!ids?.length) throw Error("Missing screenshot gallery " + key)
  const $ = load('<div class="game-shots"></div>', null, false)
  const group = $(".game-shots").attr("data-gallery", key)
  if (key.endsWith("/quarter")) group.addClass("quarter-scenes")
  for (const item of ids) {
    // One capture can illustrate a different point in another chapter.
    const { id, label, caption } = typeof item === "string" ? { id: item } : item
    const photo = photos[id]
    if (!photo?.caption || !photo.alt || !photo.label || !/^[a-z0-9-]+$/.test(id))
      throw Error("Incomplete screenshot " + id + " in " + key)
    const source = base + "screenshots/" + id
    const figure = $('<figure class="inline-image"></figure>')
    const link = $('<a aria-controls="image-viewer" aria-haspopup="dialog"></a>')
      .attr({ href: source + ".webp", "data-caption": caption ?? photo.caption })
    link.append($('<img loading="lazy" decoding="async" width="640" height="360">')
      .attr({ src: source + "-thumb.webp", alt: photo.alt }))
    link.append($("<span>").text(label ?? photo.label))
    group.append(figure.append(link))
  }
  return $.html()
}
