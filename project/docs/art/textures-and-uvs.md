# Textures and UV Mapping Reference

> **Documentation audit — 2026-09-12: Needs refresh.** Opening UV percentages repeat analyzer values invalidated by direct studies; island equality and atlas-allocation generalizations are too strong. Recent height/region PBR section matches the current tool direction. Separate current kit convention from historical measurements and resolve effective asset/material bindings.
> Classification: 3D materials reference. See the [full audit](../DOCUMENT-AUDIT.md).

UV channel architecture, texture atlas system, DDS format details, and the full texture pipeline for Civ 6 building assets.

---

## Quarter texture names from 27 December 2026

Use `CSC_<QUARTER>_<map>` for new building textures and `CSC_ALL_<map>`
for shared sheets. Keep the map last. Omit `Atlas` and revision numbers.
Use `AO` for ambient occlusion, including maps sampled with UV2.
Keep the DDS stem, TEX name and relative path, material slots and project
references in sync. A source painting can retain its original filename.

Use `CSC_TAILORS_B` and `CSC_TAILORS_Alt_B` for the two roof palettes.
Use `Modern` before the optional `Alt`, as in `CSC_BAKERS_Modern_Alt_B`
and `CSC_ALL_Modern_N`. Keep both palettes distinct. The Tailors' storage
and crane kit now samples the current Tailors' colour, normal, gloss,
metalness and AO sheets. Its sampled colour pixels, including two pixels
of padding, already matched. The kit still uses the white Bakers' opacity
map. Building windows and the Bakery oven use [CSC_ALL_E](quarter-emissive-atlases.md).

Keep `CSC_Props_Shared_01` for reusable props. As of 27 December, 31 active
assets use the set, including the well, workbenches, coach and Cafe furniture.
An estimate from visible mesh UVs and attachments, with two texels of padding
at the original resolutions, puts the Bakers' surface requirement at 491,000
texels with only 277,000 free. The other two Quarters have enough total
unused area on paper, but it is fragmented. Check island fit before moving
a prop. Count each shared attachment in every Quarter where it appears.

## UV Channel Architecture

Every Civ 6 building mesh has **exactly 3 UV channels**. No more, no fewer. The order matters — the engine reads by index, not name.

### UV1: Diffuse/Albedo (Index 0)

- **Purpose:** Maps to the shared district texture atlas for colour/diffuse
- **Typical utilisation:** 2–8% of 0–1 UV space per building
- **Range:** Can extend outside 0–1 for tiling (brick, wood, ground textures)
  - Market: 0% outside 0–1 (no tiling)
  - Factory: 57% of verts outside 0–1 (heavy tiling on brick/industrial textures)
  - Granary: some tiling on ground textures
- **Island count = mesh island count** — each floating quad gets its own UV island
- Buildings from the same district share the same atlas (e.g., all Encampment buildings use `DIS_ENC_Base`)

### UV2: Lightmap/AO (Index 1)

- **Purpose:** Baked ambient occlusion / lightmap
- **Typical utilisation:** 5–18% per building
- **Range:** Always within 0–1 — **no tiling allowed**
- **Must be non-overlapping** — each surface needs unique lightmap space
- Higher utilisation for complex buildings: Factory 18.5%, Airport 12.2%
- Lower for simple buildings: Market 5.0%, Shrine 4.4%

### UV3: Emissive (Index 2)

- **Purpose:** Night-time window glow, lit elements
- **Typical utilisation:** 0.1–2.5% — tiny areas marking windows/lights
- **Range:** V typically stops at 0.3–0.4 (only bottom third of texture space used)
- **Optional but expected** — not all buildings have meaningful UV3 data
- Controls the `EmissiveEnabled` flag in .ast files

### UV Statistics Across Buildings

| Building | UV1% | UV2% | Outside 0-1 (UV1) | Notes |
|----------|-----:|-----:|-------------------:|-------|
| Market | 3.0% | 5.0% | 0% | No tiling |
| Market (Modern) | 2.5% | — | — | |
| Library | 3.5% | 5.0% | — | |
| Lighthouse | 6.8% | — | — | Tallest cylindrical surface |
| Workshop | 2.5% | — | — | |
| Stable | 4.0% | — | — | |
| Shrine | 2.0% | — | — | Smallest building |
| University | 5.4% | — | — | |
| Madrasa | 5.0% | — | — | |
| Factory | 7.1% | 18.5% | 57% | Heavy tiling |
| Airport | 7.8% | 12.2% | — | |
| Power Plant | 5.1% | — | — | |
| Stadium | 4.8% | — | — | |

---

## Texture Atlas Architecture

### Per-Quarter Albedo Atlas

The CSC mod uses a **1K texture per Quarter** (district building group), divided into 4 quadrants:

```
┌──────────┬──────────┐
│  512×512 │  512×512 │
│  Bldg A  │  Bldg B  │
├──────────┼──────────┤
│  512×512 │  512×512 │
│  Bldg C  │  Bldg D  │
└──────────┴──────────┘
        1024×1024
```

Each 512×512 quadrant holds one building's diffuse texture. Four buildings per 1K atlas.

### Shared Maps (All Quarters Share These)

| Map | Resolution | Format | Purpose |
|-----|-----------|--------|---------|
| AO | 1024×1024 | DDS BC1 | Ambient occlusion — shared across all Quarters |
| Normal | 1024×1024 | DDS BC1 | Surface detail normals — shared |
| Metalness | 1024×1024 | DDS BC1 | Metal mask — shared |
| Gloss | 1024×1024 | DDS BC1 | Roughness (white=shiny, black=dull) — shared |

These reference textures apply to all buildings uniformly. Create them once for the district.

### Emissive (Per Quarter)

| Map | Resolution | Format | Purpose |
|-----|-----------|--------|---------|
| Emissive | 1024×1024 | DDS BC1 | Lit windows/lights — per Quarter |

**Approach:** Copy the UV1 diffuse layout to UV3. Paint lit windows directly on the emissive map. The result is a mostly-black texture with small bright spots.

**DDS/BC1 is block-compressed at fixed size** — a "mostly black" 1K BC1 texture is the same file size as a fully-painted one. There's no space saving from empty areas. Accept this; it's how block compression works.

---

## Texture Types in Detail

### Generic_BaseColor (Diffuse/Albedo)
- **Format:** sRGB RGB
- **Purpose:** Main colour texture. On metallic surfaces, it scales specular instead of diffuse
- **Resolution:** Typically 1024×1024 per district atlas
- **Density:** ~128 pixels per building story is the Firaxis standard
- **Style:** Hand-painted look, visible brushstrokes, muted palette. Not photorealistic.

### Generic_Normal
- **Format:** Tangent-space normal map
- **Purpose:** Surface detail (brick courses, tile edges, wood grain)
- **Generation:** Use Ndo, CrazyBump, or Substance from simplified heightmap. **Never** just desaturate the base colour
- **Note:** Engine post-processes to CLEAN format during cook

### Authored Relief with the Companion-Map Generator

`project/tools/blender/csc_generate_pbr_maps.mjs` accepts an aligned grayscale
height map and explicit material regions. Prefer this path for building atlases:
painted highlights, dark grain and differences in stone color are not reliable
measurements of surface height. The base-only path remains a quick approximation.

```sh
node project/tools/blender/csc_generate_pbr_maps.mjs \
  --base Textures/Asset_B.png --height Textures/Asset_H.png \
  --regions material-regions.json --normal-strength 4 \
  --reference-size 1024 --normal-y opengl --overwrite
```

Height must match the source base image dimensions; `--size` resizes both together.
White is high, black is low. Height is scalar data, read from the stored red channel
without a gamma transform. Use grayscale RGB or grayscale PNGs. The `_H` image is
an editable authoring source, not an additional runtime texture.

Region JSON is an array of rectangles covering the entire atlas without overlap.
Bounds use normalized **top-left image coordinates**, `[left, top, right, bottom]`.
Upper edges are exclusive. For example:

```json
[
  {"name":"stone", "bounds":[0,0,0.5,1], "normal":1, "gloss":0.10, "metalness":0},
  {"name":"iron", "bounds":[0.5,0,1,1], "normal":0.5, "gloss":0.28, "metalness":1}
]
```

`normal` is a nonnegative relief multiplier; `gloss` and `metalness` range from 0
to 1. Omitted settings default to 1, 0.18 and 0. Region boundaries clamp derivative
sampling, so adjacent atlas swatches do not create false cliffs. Material normal
amplitude is applied after differentiation, including in the base-only path.
Explicit regions also prevent painted color changes from changing material class.

`--reference-size` scales X/Y derivatives by output width/height relative to the
chosen reference resolution. This keeps relief approximately stable when resizing;
small details can still disappear through filtering. Omit it for the previous
pixel-based behavior. The default global normal strength remains 2.25.

`--normal-y opengl` produces the tangent convention used by Blender's Normal Map
node. `directx` preserves the generator's legacy green-channel convention and is
the default. Validate the destination material/cook convention before game handoff;
do not infer it solely from the graphics API. In Blender, load `_N`, `_G`, `_M` and
`_AO` as Non-Color data, and use normal node strength 1 as a neutral starting point.

#### Physical relief and painted material masks

For a facade or material patch with known dimensions, use `--height-scale` and
`--surface-size W,H` together. The first is the black-to-white height span; the
second is the patch's width and height, in the **same units**. This converts the
height gradient to a surface slope independently of image resolution. In this
mode, `--normal-strength 1` and a region normal multiplier of 1 represent the
authored relief. Increase them deliberately for stylization. This mode replaces
`--reference-size`; the two cannot be combined. Existing defaults are unchanged.

```sh
node project/tools/blender/csc_generate_pbr_maps.mjs \
  --base BackWall_B.png --height BackWall_H.png --regions wall-regions.json \
  --height-scale 0.014 --surface-size 0.725,0.307 --normal-strength 1 \
  --gloss-map BackWall_G_author.png --metalness-map BackWall_M_author.png \
  --normal-y opengl --out-dir derived
```

Those dimensions are an example from one prototype, not a building preset.
Physical sizing describes the complete image patch, not each atlas rectangle.
For differently scaled atlas islands, generate patches separately and pack them
together, rotating tangent normals with the UV orientation and renormalizing after
filtering. UV stretching still changes perceived relief and must be checked.

`--gloss-map` and `--metalness-map` accept aligned scalar PNGs with the same source
dimensions as B. They override the respective region/preset values per pixel;
`--gloss-bias` still applies. As with height, the stored red channel supplies the
scalar value without luminance weighting. This permits iron fittings, worn areas
and grain to have intentional material variation instead of constant values across
an entire rectangular swatch. Author these masks semantically; dark paint alone
does not identify metal, roughness or depth.

Strong normals require meaningful height shapes and bevel widths. A higher
multiplier cannot create missing joinery or correct misaligned features. Compare
neutral materials with normals off/on under identical lighting, plus the complete
material at the intended display size. Narrow steep ridges can alias or disappear
when packed down; inspect the final atlas rather than only the source maps.

The incomplete `--ao`/`--ao-strength` options now fail with a clear explanation.
AO remains a geometry bake through unique UV2. Reuse it when geometry and UV2 are
unchanged; rebake after changes that affect occlusion or that mapping.
For geometry-only AO, temporarily disconnect shader normal/bump inputs while baking,
retain the other relevant components as occluders, then restore the display shader.
Inspect mapped contact/recess shading and padding in the final atlas.
For rebakes of an existing material, select UV2 explicitly, bake into a fresh image,
and disconnect the old AO texture from the display shader while baking. Restore
links afterward. A Tailors storage rebake developed false ridge stripes after UV2
reallocation; this combined bake-context reset resolved them without geometry or
atlas-size changes. The individual cause was not isolated. Compare unchanged
exposed surfaces before accepting the new AO.

### Painterly Detail: Blacksmith Reference Study

The supplied Firaxis watermill and commercial atlases suggest a useful distinction:
simple silhouettes can carry substantial **designed construction detail**. Their
base color includes selective highlights and crevice shading, but broad material
faces remain comparatively calm. “Painterly” should not become dense mottled
grunge, photographic grain or an oil-paint texture over every surface.

For image generation, specify quiet broad faces, restrained color variation,
selective edge wear and short purposeful grain marks. Keep atlas boundaries and
material identities explicit. Inspect the generated result: style words alone do
not guarantee restrained surfaces or exact boundaries.

Author aligned relief around construction: broad stone bevels and recessed mortar,
tile lips, selected grain grooves and shallow fabric structure. Keep plaster nearly
flat. Do not independently generate a normal image and hope it aligns with the base.
An inspected seam mask can seed height authoring, but its thresholds are asset
specific and need review; dark painted shadows are not automatically deep geometry.

Review a neutral-color render with normals enabled/disabled under the same light,
then the textured result at a small size. Stronger normal-map colors are a diagnostic,
not a quality score. Normals cannot replace chunky geometry at silhouette edges.

### Generic_AO (Ambient Occlusion)
- **Format:** Linear greyscale
- **Purpose:** Baked ambient occlusion for self-shadowing
- **Baking:** Geometry bake through UV2; the current CSC workflow uses Blender/Cycles. Follow the shared-atlas AO contract when applicable. Other bakers are optional, not required.
- **Maps to UV2** (lightmap channel)

### Generic_Gloss (Roughness)
- **Format:** Linear greyscale
- **Purpose:** Surface roughness. White = shiny, black = dull
- **Key insight:** Variation in gloss creates visual contrast (e.g., wet vs dry roof shingles). This is more important than colour variation for material read.
- **Model:** GGX via dual Beckman lobes

### Generic_Metalness
- **Format:** Linear greyscale
- **Purpose:** Binary mask — metal (white) vs non-metal (black)
- **Usage:** Most building surfaces are non-metallic. Metal only for handles, fixtures, industrial machinery

### Generic_Emissive
- **Format:** sRGB RGB
- **Purpose:** Lit windows, lamps, glowing elements. Added verbatim after linear conversion
- **Maps to UV3** (emissive channel)
- **Usage:** Paint bright spots where windows should glow at night. Rest is black.

### Generic_OPAC (Opacity)
- **Format:** Linear greyscale
- **Purpose:** Transparency mask for alpha-tested elements (awnings, lattice, foliage)
- **Implementation:** Screendoor transparency via MSAA coverage mask (not true alpha blending)

### Generic_TintMask
- **Format:** Linear greyscale
- **Purpose:** Blends between base colour and an external tint colour (set in ArtDef)
- **Usage:** Player colour tinting on banners, flags

### Generic_BurnMap
- **Format:** sRGB RGB
- **Purpose:** Alternate base colour shown during procedural burn effect (pillaged state)
- **Cook params:** GradientScale, BurnHeight control the burn progression

### Generic_LightMap
- **Format:** sRGB RGB
- **Purpose:** Pre-computed global illumination for buildings
- **Maps to UV2**

---

## DDS Format Notes

### BC1 (DXT1) Compression
- **Block-based:** Compresses 4×4 pixel blocks independently
- **Fixed size:** File size is determined by resolution, not content. A black 1K BC1 = same size as detailed 1K BC1
- **Quality:** Good for diffuse/AO. Some banding on smooth gradients
- **Alpha:** 1-bit alpha only (punch-through transparency)

### BC3 (DXT5) Compression
- **Same as BC1** for RGB channels + independent 4-bit alpha channel
- **Use for:** Opacity textures, anything needing smooth alpha gradients

### .tex Companion Files
- Every .dds has a `.tex` wrapper file that the engine loads
- .tex contains internal path references — if you move/rename the .dds, re-cook
- Generated automatically by the ModBuddy cook pipeline

### Common Texture Sizes

| Use | Typical Size | Format |
|-----|-------------|--------|
| Building atlas (per Quarter) | 1024×1024 | BC1 |
| Shared AO/Normal/Metal/Gloss | 1024×1024 | BC1 |
| Emissive | 1024×1024 | BC1 |
| Icons | 256×256 down to 22×22 | BC3 (needs alpha) |
| Strategic view sprites | 256×256 | BC3 |

---

## SDK Pantry Texture Locations

Firaxis SDK provides reference textures at:
```
C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization VI SDK\
  Assets\DLC\Expansion1\pantry\textures\     (R&F)
  Assets\DLC\Expansion2\pantry\textures\     (GS)
  Assets\pantry\textures\                    (Base game)
```

Texture naming pattern:
```
DIS_{DIST}_{Name}_B.tex     (BaseColor)
DIS_{DIST}_{Name}_N.tex     (Normal)
DIS_{DIST}_{Name}_AO.tex    (Ambient Occlusion)
DIS_{DIST}_{Name}_G.tex     (Gloss)
DIS_{DIST}_{Name}_M.tex     (Metalness)
DIS_{DIST}_{Name}_E.tex     (Emissive)
```

---

## Connecting Textures to Materials in Asset Editor

### Material Setup

1. **Create material** (.mat file) in Materials folder
2. **Material class:** `Landmark` for all buildings
3. **Assign texture maps** to slots:
   - BaseColor → your `_B.tex`
   - Normal → your `_N.tex`
   - AO → your `_AO.tex`
   - Gloss → your `_G.tex`
   - Metalness → your `_M.tex`
   - Emissive → your `_E.tex` (optional)

### Asset-Level AO

AO can be assigned at the **asset level** (in the .ast) instead of per-material. This overwrites material AO and ensures consistent occlusion across multi-material assets.

### FOW (Fog of War) Materials

Every building needs a FOW material variant:
- Assigned in the .ast `FOWMaterial` field
- Standard: `FOW/DefaultMaterial`
- Controls the parchment-style rendering when the building is in fog of war
- `FOWLineDrawing` material controls stroke types. Null = invisible in FOW

### Burn/Snow Materials

Standard assignments in .ast:
- `BurnMaterial` → `DefaultBurnMaterial` (for Pillaged state)
- `SnowMaterial` → `DefaultSnowMaterial` (procedural snow overlay)

---

## Practical UV Workflow

### Step 1: UV1 — Diffuse Atlas
1. Unwrap each floating quad/surface
2. Pack into a small region of the 1K atlas (target 5–10% utilisation)
3. Position in the correct 512×512 quadrant for your building
4. Tiling OK for repeating materials (brick, wood)

### Step 2: UV2 — Lightmap
1. Create second UV layer
2. Unwrap with no overlaps
3. Pack within 0–1 range
4. Every surface needs unique space (this is the AO/lightmap)
5. Can be less precise than UV1 — lightmap detail is subtle

### Step 3: UV3 — Emissive
1. Create third UV layer
2. **Shortcut:** Copy UV1 layout (same islands, same positions)
3. The emissive texture is a separate map — paint lit windows on it
4. Only window/light surfaces need meaningful UV3 coordinates
5. Everything else can share UV space with black emissive regions

### Verification
- Check layer count: must be exactly 3
- Check layer order: diffuse first, lightmap second, emissive third
- Names don't matter to the engine — order does
- The pipeline script auto-creates missing layers but won't reorder existing ones
