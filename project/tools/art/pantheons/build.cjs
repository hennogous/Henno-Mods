// From the repo root, install the pinned renderer with npm ci --prefix docs/site.
// Run node project/tools/art/pantheons/build.cjs [output-directory].
// The SVGs are self-contained. Cell order must match CSC_ALL_ICONS.sql.
const fs = require("node:fs")
const path = require("node:path")
const sharp = require(require.resolve("sharp", { paths: [path.resolve(__dirname, "../../../../docs/site")] }))
const out = process.argv[2] || path.resolve(__dirname, "../../../../Civ Supply Chains/Textures")
const symbols = ["hearth", "threads", "balm"]

// Uncompressed straight-alpha RGBA8. Each UI size has a dedicated file, so
// the game need not sample a smaller mip through neighbouring atlas cells.
function header(width) {
  const dds = Buffer.alloc(128)
  dds.write("DDS ")
  dds.writeUInt32LE(124, 4)
  dds.writeUInt32LE(0x100f, 8) // caps, height, width, pitch, pixel format
  dds.writeUInt32LE(width, 12)
  dds.writeUInt32LE(width, 16)
  dds.writeUInt32LE(4 * width, 20)
  dds.writeUInt32LE(32, 76)
  dds.writeUInt32LE(0x41, 80) // RGB plus alpha
  dds.writeUInt32LE(32, 88)
  for (let c = 0; c < 4; c++) dds.writeUInt32LE(255 * 256 ** c, 92 + c * 4)
  dds.writeUInt32LE(0x1000, 108) // DDSCAPS_TEXTURE
  return dds
}

async function build() {
  fs.mkdirSync(out, { recursive: true })
  const masters = await Promise.all(symbols.map(name =>
    sharp(path.join(__dirname, name + ".svg")).png().toBuffer()
  ))
  for (const size of [32, 50, 64, 256]) {
    const width = 2 * size
    const pixels = Buffer.alloc(width * width * 4)
    for (const [index, master] of masters.entries()) {
      const cell = await sharp(master).resize(size).ensureAlpha().raw().toBuffer()
      const left = index % 2 * size
      const top = Math.floor(index / 2) * size
      for (let y = 0; y < size; y++) {
        cell.copy(pixels, ((top + y) * width + left) * 4, y * size * 4, (y + 1) * size * 4)
      }
    }
    fs.writeFileSync(path.join(out, `CSC_Pantheons_${size}.dds`), Buffer.concat([header(width), pixels]))
  }
}

build().catch(error => {
  console.error(error)
  process.exitCode = 1
})
