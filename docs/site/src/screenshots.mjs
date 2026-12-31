import { readFileSync } from "node:fs"
import { load } from "cheerio"
import { base } from "../settings.mjs"

const { photos, galleries } = JSON.parse(readFileSync("../../design/images/screenshots.json", "utf8"))
export { photos as screenshots, galleries }

// Automatic galleries can be hidden. Explicit Markdown references must resolve.
export function gallery(key, required = false) {
  const ids = galleries[key] ?? []
  if (!Array.isArray(ids)) throw Error("Expected an array for screenshot gallery " + key)
  if (!ids.length) {
    if (required) throw Error("Missing screenshot gallery " + key)
    return ""
  }
  const $ = load('<div class="game-shots"></div>', null, false)
  const group = $(".game-shots").attr("data-gallery", key)
  if (key.endsWith("/quarter") && ids.length === 3) group.addClass("quarter-scenes")
  if (key.endsWith("/mills") && ids.length === 6) group.addClass("mill-scenes")
  for (const item of ids) {
    // One capture can illustrate a different point in another chapter.
    const { id, label, caption } = typeof item === "string" ? { id: item } : item
    const photo = photos[id]
    const text = [photo?.caption, photo?.alt, photo?.label, caption ?? photo?.caption, label ?? photo?.label]
    if (!/^[a-z0-9-]+$/.test(id) || !text.every(value => typeof value === "string" && value.trim()))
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
