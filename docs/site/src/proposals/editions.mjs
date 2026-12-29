import { base } from "../../settings.mjs"

// These are alternative views of one article. Keep the originals in search and feeds.
export const editions = [
  { key: "field-journal", title: "Field Journal", theme: "light", color: "#b4603f" },
  { key: "nightfall", title: "Nightfall", theme: "dark", color: "#a790ff" },
  { key: "pattern-book", title: "Pattern Book", theme: "light", color: "#4865ff" },
  { key: "civilopedia", title: "Civilopedia", theme: "light", color: "#c19750" },
].map((e) => ({ ...e, url: base + "proposals/" + e.key + "/" }))
