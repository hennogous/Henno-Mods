# CSC_ALL_Decals

One DecalMaterial and a 1024² base/height pair for the six active Quarter
aprons. Both maps have eleven levels and exactly the same alpha. Keep the
height linear, in the 90–99 range used for ground projection. No normal map.
The top-left origin for slot i is (12 + 340 × column, 12 + 340 × row) in DDS
pixels. Each live patch is 320². Extend the gutters separately down to 4².

| Slots | Left | Centre | Right |
| --- | --- | --- | --- |
| 0–2 | Bakery square setts | Rectangular setts | Rectangular and square exposed edges |
| 3–5 | Tailor and Café circle | Reserved Café limestone | Garden run A |
| 6–8 | Garden run B | Left road turn | Right road turn |

The Apothecary and Alchemist piece together straight courses and turns.
They use six and eight patches respectively. A turned left corner and one
continuous exposed edge round the Alchemist's tower side. The Bakery follows the
surveyed mask with staggered square courses. The Café uses overlapping circles
under its terrace entrance, door and outdoor tables. Its former ring wall is
detached. The Fashion House repeats two four-stone runs in reverse
order on the second half. The Tailor keeps the twelve Apron 17 placements.
Rectangles and corners have deliberately non-square world aspect ratios.
The Bakery uses its dedicated apron GEO. Rebuild that receiver from its own
registered descriptor. The earlier square paving survives in the study sources.

Slot 2 packs two ten-course strips in the same 320-pixel cell. The first
200 pixels span nine rectangular stone widths. The last 120 span five
square stone widths. Both measurements include the soil and empty margin.
The opaque ends face outwards in the atlas. Aim the central transparent
gap towards the grass in the model. Trim the inner side at a matching joint
and turn the UVs 180 degrees for the opposite side. Check short runs at
both ends for fragments of neighbouring courses in the filtered image.

The colour and height crops come from the original staggered sides of the
Stage 3 square and rectangular paintings. The soil colour, height and alpha
come from the painted right margin of the Alchemist source. Keep all three
donors for rebuilding. Do not bind the new slot as an opaque field.

Keep the physical stone pitch uniform within each paving type. All twelve
Tailor and Café cards span 44 units, including the hidden parts of the fans. Fit the
road with overlap and centre positions. Both rectangular aprons use 7.035
by 3.596 units per stone. Their corner paintings span ten stones across and
the straight courses eight. Garden runs preserve one scale per source pixel
even though their original crops have different heights. The builder checks
pitch and shear per triangle on the extracted FGX. The standalone verifier
also checks the layout before export.

## Rebuild from the workspace root

Use host Python with NumPy, Pillow and SciPy and the existing CSC CN6
conversion and FGX extraction tools. Use an empty output outside the pantry.

    python -B project/tools/art/aprons/build.py OUT
    blender -b --factory-startup --python-exit-code 1 --python project/tools/art/aprons/masters.py -- OUT
    python -B project/tools/art/aprons/verify.py OUT --cook COOK_ROOT

The first command packs six painted DDS pairs and records their hashes.
Keep the originals in `Desktop/Working Files/3D Art/Decals/CSC_ALL_Decals/Sources`
under `Textures`. The seventh pair supplies the Alchemist paving tool, together
with the Apothecary material and TEX descriptors. The early Tailor study also
reads its geometry and square paving here. To recover these inputs on another
host, copy the corresponding paths from `Civ Supply Chains` at revision
`63526a51` into that Sources folder. Only the combined atlas ships. The builder checks FGX positions,
indices, winding and three UV sets after conversion. The Blender file packs
both maps and has one scene per local frame. Edit layout.py for reproducible
changes. frames.json contains the original model and group names and the
mapping from legacy source coordinates into local geometry.

Review OUT/publish against the current mod. Always rebuild after legacy hero
exports and preserve newer AE edits. Never copy a stale AST over the live one.
The material, maps and Bakery receiver are already registered in ModBuddy.
Cook CSC_Tilebases.xlp from the updated pantry, then use the last command
above with the directory containing BLPs. It checks the paired mips, actual
reuse of opaque texels per mesh and absence of legacy cobble/path textures.
Run the Quarter and applicable native audits. Check edge joins, terrain fit,
overlap order, road clearance and mip transitions in game before acceptance.
