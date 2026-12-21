> **Documentation audit — 2026-09-12: Needs refresh.** Mixes an obsolete Mac OneDrive checkout with Windows commands and has an unterminated final path quote. SV command locations are outdated. Examples need a platform-specific rewrite before copy/paste use.
> Classification: Tool commands. See the [full audit](../DOCUMENT-AUDIT.md).

cd "C:\Users\Shadow\Documents\Firaxis ModBuddy\Civilization VI\Henno Mods\project\tools\blender"

py .\export_assets.py `
  --blend-directory "C:\Users\Shadow\Desktop\Working Files\3D Art\TAILORS\Textile Workshop\revision-08-export-ready" `

## 3D Art

### Generate N, M, G PBR textures

cd "/Users/henno.gous/Library/CloudStorage/OneDrive-InterIKEAGroup/Documents/GitHub/Play/Henno Mods"

node project/tools/blender/csc_generate_pbr_maps.mjs \
  --base "C:\Users\Shadow\Desktop\Working Files\3D Art\Textures\CSC_Atlas_Props_2_B.png" \
  --asset-name CSC_Atlas_Props_2 \
  --out-dir "C:\Users\Shadow\Desktop\Working Files\3D Art\Textures" \
  --size 1024 \
  --preset auto \
  --overwrite \
  --backup

or

cd "C:\Users\Shadow\Documents\Firaxis ModBuddy\Civilization VI\Henno Mods"

node project/tools/blender/csc_generate_pbr_maps.mjs `
  --base "C:\Users\Shadow\Desktop\Working Files\3D Art\Textures\CSC_Atlas_Props_2_B.png" `
  --asset-name CSC_Atlas_Props_2 `
  --out-dir "C:\Users\Shadow\Desktop\Working Files\3D Art\Textures" `
  --size 1024 `
  --preset auto `
  --overwrite


## 2D Art

### Building icon

Run from the repo root. [Full building icon workflow](docs/art/2d/building-icons.md).
Keep the saved AE camera and prop transforms. Use L1/L2/L3 for stages 2/3/4.
Only remove distracting extras in an icon-only AST copy.

```powershell
$q = "$HOME/Desktop/Working Files/2D Art/Quarters"
$src = "$q/Apothecaries/Herbalist/Revision 3"
$work = "$HOME/Desktop/Codex/Herbalist-icon-review"
$id = "CSC_APOTHECARIES_Herbalist_2D"
python project/tools/blender/render_ae_asset.py "$src/$id.ast" --mode icon --L1 --output "$work/render" --image-output-dir "$work"
python project/tools/gimp/build_ae_icon.py "$work/${id}_Icon_Input.png" "$src/paths.json" "$q/CSC_L1_Icon.xcf" "$work/Herbalist" --shift -88 65
```

The XCF supplies filters only. For L3 use the L3 camera with the L1 filter
source until the L3 template has the standard stack.
Draw named SVG paths on the unshifted render. Use a fresh output stem.
The shift above is specific to the Herbalist. Outline major volumes and
significant props. Add short strokes where objects merge, such as a pot rim
against a rack. Leave ordinary doors, windows and surface detail to shading.

GIMP settings at 1024 px

- Mean curvature blur 20, sharpen radius 3 and amount 1.5, brightness −20.
- Grow alpha 8 px, stroke exterior 22 px and interior 7 px.
- Fit 220 px on 256 px. Review exported 256/80/50/32 px cells beside Firaxis.

### Building SV sprites

give codex the blend and output location
stroke 8px

-- manual edit shadows

brightness +3
contrast -3

py "C:\Users\Shadow\Documents\Firaxis ModBuddy\Civilization VI\Henno Mods\project\tools\comfyui\sv_pipeline\sv_postprocess.py" "C:\Users\Shadow\Desktop\Working Files\2D Art\Quarters\Bakers\StrategicView\CSC_BAKERS_SV_Water_Mill_Test_Visible_PreShadow.png"

### Quarter SV sprites

py sv_postprocess.py "C:\Users\Shadow\Desktop\Working Files\2D Art\Quarters\Bakers\StrategicView\CSC_BAKERS_SV_Quarter_Visible_PreShadow.png" --quarter

### Archive

& 'C:\Users\Shadow\AppData\Local\Programs\Python\Python312\python.exe' -B `
  'C:\Users\Shadow\Documents\Firaxis ModBuddy\Civilization VI\Henno Mods\project\tools\gimp\create_building_icon_xcf.py' `
  'C:\Users\Shadow\Desktop\Working Files\3D Art\TAILORS\Tailor\revision-09-terrain-attachments\CSC_TAILORS_Tailor.blend' 3

#### Icon
-- start comfyui

cd C:\Users\Shadow\ComfyUI
py -3.12 main.py --listen 127.0.0.1 --port 8188


cd "C:\Users\Shadow\Documents\Firaxis ModBuddy\Civilization VI\Henno Mods\project\tools\comfyui\icon_pipeline"

py icon_img2img.py "C:\Users\Shadow\Desktop\Working Files\2D Art\Quarters\Tailors\CSC_TAILORS_Textile_Workshop_Input.png"

#### SV
cd C:\Users\Shadow\ComfyUI
py -3.12 main.py --listen 127.0.0.1 --port 8188

cd "C:\Users\Shadow\Documents\Firaxis ModBuddy\Civilization VI\Henno Mods\project\tools\comfyui\sv_pipeline"

py sv_img2img.py "C:\Users\Shadow\Desktop\Working Files\2D Art\Quarters\Bakers\StrategicView\CSC_BAKERS_SV_Water_Mill_Test_Input.png"

### Localization regeneration

cd "C:\Users\Shadow\Documents\Firaxis ModBuddy\Civilization VI\Henno Mods\
py -3 project/tools/localization/loc_md_to_sql.py project/localization
py -3 project/tools/localization/loc_md_to_sql.py --check project/localization
