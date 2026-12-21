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
$src = "$q/Archive/Building art/Apothecaries/Herbalist/Revision 3"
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
- For open frames such as windmill sails use `--exterior-only` on
  `build_ae_icon.py` and outline the enclosed openings by hand.
  Follow [the approved Wind Mill](docs/art/2d/building-icons.md) for connected
  strokes at overlaps. Its atlas export alone gets a 3° clockwise turn.
- Fit 220 px on 256 px. Review exported 256/80/50/32 px cells beside Firaxis.

### Building SV sprites

Use the alternate light roof and dark trim for **both icons and SV**.
Keep the standard prop assembly. Give Codex the saved 2D AST and output
location. Use the SV camera (`render_ae_asset.py --mode sv`) and the
Tailor painting for style.

- Use a 1600 px XCF, an 8 px black silhouette stroke and a live
  **Brightness +5, Contrast 0** adjustment.
- Draw form shadows with editable paths. Start with the Textile Workshop's
  navy GIMP Colorize filter at 30.8% opacity (H 227.2°, S 100%, L −0.7655).
  Let the light sweep across the roof in a shallow curve. Keep it grounded
  at the ridge and eaves. Check the effect at 256 px beside the Wind Mill.
- Export the whole canvas as the matching unsuffixed PNG. The script adds
  the ground shadow and all six states. Check both plates on a light ground.
  Keep the cast shadow behind the building, clear of gaps beside props
  and under tables. Keep `--quarter` for district bases.

```powershell
$sv = "$HOME/Desktop/Working Files/2D Art/Quarters/Apothecaries/StrategicView"
$id = "CSC_APOTHECARIES_SV_Herbalist"
python project/tools/comfyui/sv_pipeline/sv_postprocess.py "$sv/$id.png" "$sv/${id}_Visible.png"
```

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
