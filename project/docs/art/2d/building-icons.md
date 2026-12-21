# Building icons from saved AE assets

Use this workflow for CSC building icons. The Herbalist is the first worked
example. The artwork comes from the approved building and the artist's choice
of outlines. Keep strategic-view sprites and Service pictograms on their own
workflows. ImageGen repainting, ComfyUI, automatic edge detection and the
composed-blend trials are optional experiments.

## 1. Read the building before drawing

Check the saved Worked AST, its attachments and materials, the icon SQL and
the existing Quarter XCF. Decide which shape identifies the occupation at
50 px. Compare the nearest Firaxis icons in Pantry `Textures/Buildings256.dds`
with their small versions. Look up indices in the game's
`Base/Assets/UI/Icons/Icons_Buildings.xml`. For the Herbalist, Market (11)
and Workshop (20) show how awnings, roofs and large goods get lines while
windows and woodwork usually read from the painted texture.

Start with the standard assembly and light roof. Preserve the in-game scale,
placement and proportions of the building and tools. Do not enlarge a
signature prop for emphasis. If clutter competes, remove a redundant loose
prop from a separate `_2D.ast` copy and record the omission. Keep AE and the
game files intact. The Herbalist omits two loose pots by the rack. Its bench
and basket retain their original transforms.

## 2. Render and register

Use [the saved-AST renderer](ae-asset-renderer.md) with `--mode icon`.
Stages 2, 3 and 4 use `--L1`, `--L2` and `--L3` respectively. Keep the
exporter's perspective, light roof, emission-free lighting and foundation clip.
Inspect the whole transparent 1024 px image. Centre by translating the layer
and paths together. Budget at least 20 px per edge for the silhouette.
Never re-angle, auto-frame or stretch an icon to fit a template.

If a view looks low, compare the actual `render-report.json` camera matrix,
lens and shift with `project/tools/blender/ae_render_camera_presets.json`.
Perspective can give the ridge a much shallower sightline than the optical
axis. The Herbalist's L1 camera points down 23° but sees the highest roof
vertices at only 4.2–4.4°. Translation in GIMP does not change this.

## 3. Draw only the edges that explain the form

Inspect the render at 1024 and at small UI sizes. Start with the silhouette.
Use the same thin line for these interior decisions.

- Separate major volumes such as the roof from the wall, a projecting storey
  or a canopy from its supports. Trace only the visible boundaries.
- Distinguish the significant tool or prop from the background. Preserve
  uninterrupted painted faces. Let shading describe ordinary windows, doors,
  shelves, tiles, timber seams, folds, leaves and small surface marks.
- Check every overlap. A foreground form can merge into another object even
  when the prop is small. Draw the shortest useful separating line. On the
  Herbalist, outline the exposed edge of the large doorway pot and only the
  top of the tabletop pot against the drying rack. Avoid a second ring around
  the painted lip. Stop when the objects read separately.
- Check enclosed gaps on a light background. The normal 22 px exterior
  stroke can fill small openings between windmill spars. Use
  `build_ae_icon.py --exterior-only` for these cases. It fills holes in
  the outline selection only, keeping the original image transparent.
  Trace only the openings that would disappear without a 7 px path.
  Let painted crossbars divide the canvas.
  Check again at 256, 80, 50 and 32 px.

The approved Wind Mill is the reference for overlaps. Look at Henno's
`Wind Mill outlines` layer in the Bakers icon master. A continuous stroke
runs beneath the left sail, turns down the edge of the lower sail in front
of the timber tower and wraps around its tip. Shorter strokes separate the
upper sail from the roof and keep the open spars clear. Leave the hub,
individual canvas seams and most boundaries inside the sack pile to the
render. Follow the visible edge across an overlap even when it belongs to
more than one object. Avoid a separate loop around every part.

For this icon only, the 3D assembly turns 15° about its vertical axis.
Henno's saved XCF and the full PNG retain those coordinates. For the atlas,
rotate the **finished composite** 3° clockwise on a padded canvas, then crop
to alpha and fit to 220 px. The matching `_Icon_Output.png` includes this
final rotation. Leave the SV view unrotated. Earlier automated paths are
historical studies. The signed-off XCF is the authoritative drawing.

Write named SVG path data in `paths.json` using pixels from the unshifted
render, with the origin at top left. One entry produces one editable path
and one toggleable stroke layer. Use open strokes, multiple subpaths or a
closed contour as the subject requires. This example shows two of the
Herbalist paths. The number of paths is a visual decision for each icon.

```json
{
  "Main eave": "M242 320 L305 329 605 309",
  "Table pot rim": "M760 616 Q759 607 767 605 Q777 603 790 609 Q795 612 795 619"
}
```

## 4. Build the editable master

Run from the repo root on Shadow. This example reproduces Revision 3.
Use a fresh output stem. The shift belongs to this render only. Redraw
affected paths if the projection changes.

Choose the **camera** and **filter source** independently. The renderer
sets the camera. The GIMP helper reads only the filter stack from the XCF.
Shadow's L1 and L2 templates carry that stack. The current L3 template has a
Cafe colour adjustment and no equivalent stack. Use `--L3` for the stage 4
render and supply `CSC_L1_Icon.xcf` for the standard grade. Keep the L3
camera and draw new paths. Do not copy the Cafe colour adjustment.

```powershell
$q = "$HOME/Desktop/Working Files/2D Art/Quarters"
$src = "$q/Archive/Building art/Apothecaries/Herbalist/Revision 3"
$work = "$HOME/Desktop/Codex/Herbalist-icon-review"
$id = "CSC_APOTHECARIES_Herbalist_2D"
python project/tools/blender/render_ae_asset.py "$src/$id.ast" --mode icon --L1 --output "$work/render" --image-output-dir "$work"
python project/tools/gimp/build_ae_icon.py "$work/${id}_Icon_Input.png" "$src/paths.json" "$q/CSC_L1_Icon.xcf" "$work/Herbalist" --shift -88 65
```

[The GIMP helper](../../../tools/gimp/build_ae_icon.py) loads the live template's
filter stack and leaves it editable. The L1 reference uses mean curvature blur
20 iterations, unsharp mask radius 3, amount 1.5, threshold 0, then brightness
−20 and contrast 0. Grow the source alpha selection by 8 px and stroke it in
black at 22 px. Use 7 px black interior strokes with round joins and caps.
Keep the exterior and interior layers separate from the render. The helper
reopens the saved XCF, verifies the paths, layers and filters, exports a full
PNG and fits the subject to 220 px on a transparent 256 px `_Output.png`.

## 5. Verify the atlas and retain the master

Use a staging copy of the current Quarter XCF with
[the atlas updater](../../../tools/gimp/update_civ6_icon_atlas.py). Resolve the
actual cell from SQL and XCF offsets. The Herbalist uses cell 4 at (0, 256)
in `CSC_APOTHECARIES_Icons.xcf` and `ICON_ATLAS_CSC_APOTHECARIES`. Check the installed GIMP exporter
produced 256, 128, 80, 70, 50, 38, 32 and 22 px cells. Inspect alpha, padding
and every cell outside the target at every size. If rounding affects neighbours
in a single-cell update, preserve original neighbouring pixels after verifying
identical atlas layout and format. Investigate larger changes before promotion.

Compare actual exported cells at 256, 80, 50 and 32 px beside Firaxis and
accepted CSC icons on the same dark background. Check the smallest sizes too.
Look for joined silhouettes, lost tools, stray strokes and lines crossing
foreground objects. Revise the paths, then rebuild and check again.

Use `Desktop/Codex` for temporary trials. Keep review history, path files,
camera records and superseded masters under
`Desktop/Working Files/2D Art/Quarters/Archive/Building art/<Quarter>/<Building>`.
Keep one current set directly in the Quarter folder beside its district atlas.
For example, in `Quarters/Apothecaries`
the stem `CSC_APOTHECARIES_Herbalist_2D` has these files.

| Suffix | Purpose |
|---|---|
| `.ast` and `_Icon_Input.png` | Icon-only assembly and unshifted render |
| `_Icon.xcf` | Editable master at 1024 px |
| `_Icon.png` | Full-size transparent export |
| `_Icon_Output.png` | Transparent 256 px input for the district atlas |
| `_SV_Input.png` | Orthographic light-roof reference |

Keep the painted SV master, unsuffixed full-canvas PNG and six 256 px
state PNGs in the Quarter's existing `StrategicView` subfolder. The texture
wrappers point there. Keep the Quarter's `_Icons.xcf` and eight DDS exports
at the Quarter root. Archive earlier versions before replacing them.

Promote the checked Quarter XCF and all eight DDS files together. The 256 px
atlas has mipmaps. The other seven have a single level. Match Working Files
and mod texture hashes, register the cell in the Quarter icon SQL, and cook
`XLPs/CSC_Icons.xlp`. Treat Desktop/Codex as disposable. Distinguish a staged
preview from a live atlas update, SQL registration, cook and in-game UI verification.
