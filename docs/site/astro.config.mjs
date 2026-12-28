import { defineConfig } from "astro/config"
import { site, base } from "./settings.mjs"
export default defineConfig({ site, base, publicDir: "./assets", trailingSlash: "always" })
