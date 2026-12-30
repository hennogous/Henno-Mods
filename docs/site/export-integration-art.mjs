// Optional artwork refresh, independent of Astro and CI. Pass the three
// "Civ Supply Chains" directories holding the reviewed DDS textures.
import { execFileSync } from "node:child_process"
import { mkdirSync } from "node:fs"
import { join } from "node:path"
import sharp from "sharp"

const [beliefs, people, moments] = process.argv.slice(2)
if (!moments) throw Error("Expected Pantheons, Great People and Historic Moments mod directories")
const output = "assets/images/integrations"
mkdirSync(output, { recursive: true })

function decode(root, name) {
  return execFileSync("ffmpeg", [
    "-v", "error", "-i", join(root, "Textures", name + ".dds"),
    "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "pipe:1",
  ], { windowsHide: true })
}

async function save(image, name) {
  await image.webp({ lossless: true, effort: 5 }).toFile(join(output, name + ".webp"))
}

async function atlas(root, name, size, columns, entries) {
  const data = decode(root, name)
  const { width, height } = await sharp(data).metadata()
  if (width !== size * columns || height !== size * Math.ceil(entries.length / columns))
    throw Error("Unexpected atlas dimensions for " + name)
  for (const [i, key] of entries.entries()) {
    const left = (i % columns) * size, top = Math.floor(i / columns) * size
    await save(sharp(data).extract({ left, top, width: size, height: size }), key)
  }
}

// Atlas indices in CSC_ALL_ICONS.sql and ModSupport_RGP.sql respectively.
const quarters = ["Bakers", "Tailors", "Apothecaries"]
await atlas(beliefs, "CSC_Pantheons_256", 256, 2, quarters.map(q => "pantheon-" + q.toLowerCase()))
await atlas(people, "CSC_RGP160", 160, 3, [
  "lydia", "jianzhen", "wang-zhen",
  "bailly", "kilic-ali", "sforza",
  "li-shizhen", "arcimboldo", "sharaku",
  "datini", "genroku", "evans",
])
for (const artist of ["arcimboldo", "sharaku"]) {
  for (const n of [1, 2, 3]) {
    const work = decode(people, "CSC_" + artist.toUpperCase() + "_" + n)
    await save(sharp(work), artist + "-" + n)
  }
}
await save(sharp(decode(moments, "Moment_CSC_FirstService")), "first-service")
for (const kind of ["Splendid", "Thriving"]) {
  for (const quarter of quarters) {
    await save(sharp(decode(moments, "Moment_CSC_" + kind + quarter)), (kind + "-" + quarter).toLowerCase())
  }
}
