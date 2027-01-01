// Raised supply flow atlas. Rebuild with Node and an explicit destination DDS path.
// 64 camera-facing headings, with a dark edge shadow and 4x coverage AA.
const fs = require("fs");
const width = 1024,
  tile = 128;
const header = [
  124,
  0x21007,
  width,
  width,
  0,
  1,
  11,
  0x54585246,
  ...Array(10).fill(0),
  32,
  0x41,
  0,
  32,
  255,
  65280,
  16711680,
  4278190080,
  0x401008,
  0,
  0,
  0,
  0,
];
const meta = Buffer.alloc(128);
meta.write("DDS ");
header.forEach((v, i) => meta.writeUInt32LE(v, 4 + 4 * i));
const out = [meta];
let m = Buffer.alloc(width * width * 4);
for (let j = 0; j < 64; j++) {
  const a = (j * Math.PI) / 32,
    cos = Math.cos(a),
    sin = Math.sin(a);
  function coverage(x, y) {
    const u = x * cos + y * sin,
      v = Math.abs(x * sin - y * cos);
    return v <= 5.625 && Math.abs(u - (1.1 - (2.2 * v) / 5.625)) <= 2.68;
  }
  for (let y = 0; y < tile; y++)
    for (let x = 0; x < tile; x++) {
      let w = 0,
        b = 0;
      for (let v = 0; v < 4; v++)
        for (let u = 0; u < 4; u++) {
          const xx = (x - 64 + (u + 0.5) / 4) / 8,
            yy = (y - 64 + (v + 0.5) / 4) / 8;
          if (coverage(xx, yy)) w++;
          else if (coverage(xx - 0.32, yy - 0.55)) b += 0.32;
        }
      const i = 4 * ((y + (j >> 3) * 128) * width + x + (j % 8) * 128);
      m[i] =
        m[i + 1] =
        m[i + 2] =
          w + b ? Math.round((255 * w) / (w + b)) : 255;
      m[i + 3] = Math.round((255 * (w + b)) / 16);
    }
}
out.push(m);
for (let n = width; n > 1; n >>= 1) {
  const dst = Buffer.alloc(n * n);
  for (let y = 0; y < n; y += 2)
    for (let x = 0; x < n; x += 2) {
      let alpha = 0,
        c = 0;
      for (let off of [0, 4, n * 4, n * 4 + 4]) {
        let i = (x + y * n) * 4 + off;
        alpha += m[i + 3];
        c += m[i] * m[i + 3];
      }
      let i = x * 2 + y * n;
      dst[i] = dst[i + 1] = dst[i + 2] = alpha ? Math.round(c / alpha) : 255;
      dst[i + 3] = Math.round(alpha / 4);
    }
  m = dst;
  out.push(m);
}
fs.writeFileSync(process.argv[2], Buffer.concat(out));
