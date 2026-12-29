import fs from "node:fs"
import { marked } from "marked"
import { parse } from "yaml"
import { annotate } from "../icons.mjs"

const keys = ["quarter", "materials", "first", "second", "third"]
const specs = (id, name) =>
  parse(fs.readFileSync("../../project/specs/" + id + "/" + name + ".yaml", "utf8"))

// Preserve the author's words, list nesting and order for the Pedia. Numbers,
// unlocks and relationships come from the corresponding reviewed transcription.
function rulesFrom(tokens) {
  function bullet(item) {
    const list = item.tokens.find((part) => part.type === "list")
    const text = annotate(
      item.tokens
        .filter((t) => t.type === "text" || t.type === "paragraph")
        .map((t) => t.text)
        .join(" "),
    )
    return list ? { text, children: list.items.map(bullet) } : text
  }
  const rules = { quarter: [] }
  let section = rules.quarter
  for (const token of tokens) {
    if (token.type === "heading" && token.depth === 2) {
      const key = keys[Number(token.text.match(/^([1-4])\. /)?.[1])]
      if (!key || rules[key]) throw Error("Unexpected Quarter section " + token.text)
      section = rules[key] = []
    } else if (token.type === "list") section.push(...token.items.map(bullet))
    else if (section !== rules.quarter && token.type === "paragraph")
      section.push({ paragraph: token.text })
  }
  return rules
}

// One Quarter table feeds the full text, combined catalogue and schematic.
// Join by source and resource name so sorting for display never changes
// which mod supplies the image. Some resources have two distinct providers.
function materialsFrom(table, contract, id) {
  const materials = {}
  const cells = []
  for (const [i, role] of ["base", "specialty"].entries()) {
    const row = table.rows[i]
    if (row[0].text.toLowerCase() !== role + " materials")
      throw Error("Missing " + role + " row in " + id)
    const byName = new Map()
    for (const [j, cell] of row.slice(1).entries()) {
      const items = cell.text.split(/,\s*/).map((text) => {
        const animal = text.startsWith("*")
        const value = text.replaceAll("*", "")
        const codes = value.match(/ \(([A-Z0-9/ ]+)\)$/)
        const name = codes ? value.slice(0, codes.index) : value
        const mods = codes ? codes[1].split(/\s*\/\s*/) : []
        if (!!j !== !!mods.length) throw Error("Check mod codes on " + name)
        const item = { name, animal, mods, figures: [] }
        for (const code of mods.length ? mods : [""]) {
          const key = (name.match(/\(([^)]+)\)$/)?.[1] ?? name) + ":" + code
          if (byName.has(key)) throw Error("Duplicate material " + key)
          byName.set(key, item)
        }
        return item
      })
      cells.push(items)
    }
    materials[role] = []
    for (const [group, entries] of Object.entries(contract[role])) {
      for (const entry of entries) {
        const mod = entry.mod ?? (group === "csc" ? "CSC" : "")
        const key = entry.source_label.replace(/^.*\((.+)\)$/, "$1") + ":" + mod
        const item = byName.get(key)
        if (!item || item.animal !== !!entry.animal_resource)
          throw Error(id + " material contract differs for " + key)
        byName.delete(key)
        const art = entry.resource.replace(/^(RESOURCE|FEATURE)_/, "")
        item.figures[mod ? item.mods.indexOf(mod) : 0] =
          art === "GOLD" ? "resource-gold" : art.toLowerCase()
        materials[role].push([art, item.name, mod, item.animal])
      }
    }
    if (byName.size) throw Error("Missing material contract for " + [...byName.keys()])
  }
  return { materials, cells }
}

export function quarterDesign({ file, markdown, title }) {
  const id = file.split("/")[1]
  const spec = specs(id, id === "bakers" ? "materials" : "design")
  if (
    spec.canonical_source !== "design/" + file + ".md" ||
    spec.identity.name.replaceAll("'", "’") !== title
  )
    throw Error("Check Quarter identity for " + file)
  if (id === "bakers") {
    const supplement = specs(id, "presentation")
    Object.assign(spec, supplement, { identity: { ...spec.identity, ...supplement.identity } })
  }
  const tokens = marked.lexer(markdown)
  return {
    key: id,
    quarterName: title,
    rules: rulesFrom(tokens),
    spec,
    ...materialsFrom(
      tokens.find((t) => t.type === "table"),
      spec.materials,
      id,
    ),
  }
}
