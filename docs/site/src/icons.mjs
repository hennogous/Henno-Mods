// Decorate visible words only. Never search Markdown link targets, HTML
// attributes, code examples or the resource names in a materials table.
const terms =
  /\b(Great (?:Artist|Merchant|Scientist|General|Engineer|Admiral|Prophet)|Production|Gold|Science|Faith|Culture|Food|Tourism|Citizens?|Housing|Amenit(?:y|ies)|Base|Specialty|Rural Community|Urban Borough|Sales District|City Center|Commercial Hub|Harbor|Entertainment Complex|Holy Site|Campus|Encampment|Theater Square|Water Park|Garden)\b/g

function iconFor(term, offset, text, context) {
  const before = text.slice(0, offset)
  const after = text.slice(offset + term.length)
  // Service chapters can already carry explicit icons from the game.
  if (/\{\{\w+\}\}\s*$/.test(before)) return
  if (term === "Base" || term === "Specialty") {
    if (!/^ (?:(?:or|and) Specialty )?Materials?\b/.test(after)) return
    if (context === "compatibility" || (context === "glossary" && before)) return
    return term === "Base" ? "base" : "spec"
  }
  if (term === "Sales District") return "sales"
  if (
    /^(Rural Community|Urban Borough|City Center|Commercial Hub|Harbor|Entertainment Complex|Holy Site|Campus|Encampment|Theater Square|Water Park|Garden)$/.test(
      term,
    )
  ) {
    // One role symbol for a list of neighbours. The same district can
    // also occur as the destination of a Service, without that symbol.
    if (/from each adjacent $/.test(before)) return term === "Rural Community" ? "goods" : "sales"
    return
  }
  if (term.startsWith("Great ")) return term.slice(6).toLowerCase()
  if (term.startsWith("Citizen")) return "citizen"
  if (term === "Gold") {
    if (/^ \((?:R2|SR)/.test(after)) return
    if (context === "resources" && !/\d%? $/.test(before)) return
  }
  if (term.startsWith("Amenit")) return "amenity"
  return term.toLowerCase()
}

// Internal tokens also let the card renderer choose its own image size.
export function annotate(text, context = "") {
  return text.replace(terms, (word, term, offset) => {
    const key = iconFor(term, offset, text, context)
    return key ? "{{" + key + "}} " + word : word
  })
}

// Escape the original text again before inserting our own HTML.
export function renderIcons(text, render) {
  return text
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replace(/\{\{(\w+)\}\}/g, (_, key) => render(key))
}

export function decorate($, context, render) {
  // The Compatibility resource list discusses Gold deposits. Other tables
  // describe gameplay effects and use the same yield icons as ordinary prose.
  const resources =
    context === "compatibility"
      ? $("h3").filter((_, el) => $(el).text().trim() === "Resources").nextUntil("h2,h3")
      : $()
  $("p, li, td, strong, em, a, blockquote")
    .contents()
    .each((_, node) => {
      if (node.type !== "text" || $(node).parents("pre,code,h1,h2,h3,h4,th").length) return
      const inResources = resources.length && $(node).parents().is(resources)
      const text = annotate(node.data, inResources ? "resources" : context)
      if (text === node.data) return
      $(node).replaceWith(renderIcons(text, render))
    })
}
