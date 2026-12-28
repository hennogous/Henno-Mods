# Fashion House · Pair 10

The current Standard and Service ASTs suspend `CSC_TAILORS_Lantern`
from the balcony above the front door. Preserve the shared
`DLBONE_CSC_Fashion_Sales` attachment for both the mesh and the point.
In house coordinates the glass centre is (0, −8.55, 27.00).
The stem reaches Z 35.35 and seats 0.35 into the underside of the balcony.
The light matches the Tailor entrance
at radius 7.00 and intensity 2.00. The prop uses the Tailor paint material and shared
amber window mask. The wall bracket version now serves the Tailor and storage.

**Coach update, 27 December.** This historical pair uses the original
coach scale. The [revision 03 coach and wardrobe](../../../docs/art/fashion-house-coach.md)
already include that scale. Keep the saved 1.2 placement. Preserve the current
Service AST and revised wardrobe when rebuilding from Pair 10.

Henno approved Arbor 09 and edited the saved Standard. The two editable
masters are in `Desktop/Working Files/3D Art/TAILORS/Fashion House/Pair-10`,
under Standard and Service. Both retain his layout. Masters contains one
weighted Blender file per native model. The wardrobe rides
the second coach at (195, −33, 0), yaw −152°, scale 1.681271. The original
coach nearest the fountain retains its AE placement. Both curtains sample
the gallery wine painting. The arbor is independently movable.

### Mirror finish · revision 11

Both appearances attach the same standing mirror. Keep Pair 10 geometry,
frame, AO and placement. For the glass, `paint.py` reads the original
fixed fitting's pane from `CSC_Props_Shared_01` at (132,772)–(252,892).
The pane occupies (224,400)–(272,512) in the Fashion House cell. Use
silver RGB (219,226,230) for both palettes, N (128,128,255), gloss 246
and metalness 255. The glass is deliberately optically flat. The profile
checks the exact finish in place of painted edge and normal variation.
The permanent Pair-10 maps and both packed scenes include Mirror 11.
See `TAILORS/Review/Installed` for current checks. The original Arbor-09
and Pair-07/models.json remain as inputs to capture.py.

| State | Custom vertices before | Custom vertices now | Including reuse now |
|---|---:|---:|---:|
| Standard | 2,536 | 2,128 | 4,455 |
| Service | 2,602 | 2,184 | 6,385 |
| Construction | 2,726 | 2,106 | 2,122 |
| Pillaged | 2,294 | 1,930 | 1,982 |

The Service baseline includes the approved 160-vertex arbor added to 07.
Shared Worked costs include 1,380 hedge vertices, 931 on the arbor, the
16-vertex stone path and two 937-vertex coaches in Service. The stock
and broken geometry use the house atlas. The scaffold shares that paint.
The garden wrappers reference the original geometry and remove automatic
ruins on Pillaged and detached foliage on Unbuilt. AE sockets keep positive
uniform scale. On the reflected arbor the centres and growth axes match
the study, but individual leaves may face differently.

### Rebuild the isolated pair

Use the solution root, Blender 5.1 and a fresh sibling of Pair-10 for
`$out`. Copy the Source folder. Keep the saved Arbor-09 file, Pair-07
reference meshes and bases.json unchanged. Keep later manual edits separate
from this recipe until reviewed. Capture checks the original vertices,
triangles and UV1 before applying the saved poses to the compact charts.

```powershell
$src = "project/tools/art/fashion_house"
$approved = "$out/../Arbor-09/Fashion-House-09-Balcony-Arbor.blend"
foreach ($kind in 'Standard','Service','Review') {
    New-Item -ItemType Directory -Force "$out/$kind" | Out-Null
}
& $blender -b --factory-startup $approved --python-exit-code 1 --python "$src/capture.py" -- $out
foreach ($part in 'paint','model','lighting') { python -B "$src/$part.py" $out }
& $blender -b --factory-startup --python-exit-code 1 --python project/tools/art/alchemist/bake.py -- $out
python -B "$src/verify.py" $out
foreach ($kind in 'Standard','Service') {
    $file = "$out/$kind/Fashion-House-10-$kind.blend"
    & $blender -b --factory-startup $approved --python-exit-code 1 --python "$src/approved_pair.py" -- "$out/$kind" full
    & $blender -b --factory-startup $file --python-exit-code 1 --python "$src/approved_pair.py" -- "$out/$kind" check
}
python -B "$src/native_pair.py" $out
python -B "$src/review_export.py" $out
```

### Installed revision

Pair 10 entered the ModBuddy project on 26 December 2026. Preserve subsequent
AE edits in the production ASTs. The staged export and Review/mod are snapshots.
The first-install script guards against a second replacement. It archived
the kit under `_old` and copied the generated profile to the hero catalogue.
Rebuild new revisions in isolation and reconcile the latest assembly and
neighbouring atlas cells before updating any live files.

Installation records and the original review evidence are under
`TAILORS/Review/Evidence/CSC-Fashion-House-Research-20261226`.
Only the tilebase packages, affected texture data and foliage manifest entries
were deployed. The review renders use a proxy plume and omit the engine burn
shader. Check smoke, night lighting, repair and Service switching in game.

## Earlier Pair 07 reference (historical)

The following trial scenes were retired. Use the Pair 10 recipe above.

Henno chose study 04. Keep its clipped gables and quiet, bowed ridge. The
first read at Quarter scale is the private fitting, then the recessed gallery
and the lattice. See the [brief](../../../docs/art/fashion-house-research.md).
Use the approved 04 camera, footprint and garden. Both appearances are staged. Preserve the current AE assembly and shared
stone path until native replacement.

## Allocation before detailing

* Keep the clipped roof, rounded hips, recess, arcade, real returns, bracketed
  balcony, hem and folding screen in the mesh. Allow about 600 split vertices
  for roofs, 550 for masonry and arches, 450 for gallery and work, 400 for
  fitting. Count baked chart splits again before export.
* Use a single southwest 512² cell. Allow four pixels of gutter at every
  edge. Keep 184 × 168 for the whole long roof face (96 × 43 units) and
  preserve course spacing on smaller slopes. Project the trim along the
  timber. Aim for 2–4 pixels per unit on render and masonry, 3 on lattice,
  4–5 on the entrance and paired casements. Share flush window portraits
  on all four elevations. Keep the two 120 × 32 lattice tones separate.
* Paint all small joinery, keystones, cloth ornament, needle, handles and
  petals. Keep the gallery window behind the curtain. Extend the light
  coordinates across the receiving plaster, leaving the glass of the mirror
  and the embroidery dark. Check the lit room separately.
* Keep the cutting table, cloth and planters with their building. Split
  the coat, gown, mirror and screen onto independent ground pivots. Reuse the
  Pantry hedge and shared entry stones as attachments. The review scene
  uses the saved 04 placements for comparison only.

## Reopening the matched review

The former **-States.blend** masters in Standard and Service used
the joint layout. Source includes the ImageGen paintings Atelier.png and
Court-Coat.png (coat front, velvet tails, wardrobe and lid), the
Pair-19 originals and registration, both lattice retints from study 04 and
the Workshop normal. Keep them with the saved model. The two rear stacks
take their height difference and pot proportions from the Café CN6. The
slightly shorter stack is above the studio. The approved ridge is unchanged.

Run the following from the solution root with `$out` set to that folder,
`$blender` to Blender 5.1 and `$study` to Blockout-04/Fashion-House-04.blend.
Use a new folder with a copy of Source to preserve a reviewed revision.

```powershell
$src = "project/tools/art/fashion_house"
foreach ($kind in 'Standard','Service') {
    New-Item -ItemType Directory -Force "$out/$kind" | Out-Null
}
python -B "$src/paint.py" $out
python -B "$src/model.py" $out
python -B "$src/lighting.py" $out
& $blender -b --factory-startup --python-exit-code 1 --python project/tools/art/alchemist/bake.py -- $out
python -B "$src/verify.py" $out
foreach ($kind in 'Standard','Service') {
    $file = "$out/$kind/Fashion-House-07-$kind"
    & $blender -b --factory-startup $study --python-exit-code 1 --python "$src/review.py" -- "$out/$kind" full
    & $blender -b --factory-startup "$file.blend" --python-exit-code 1 --python "$src/states.py"
    & $blender -b --factory-startup "$file-States.blend" --python-exit-code 1 --python "$src/reopen.py"
}
```

The chart assembly has 1,846 vertices in the standing building, 182 in
the gown, 99 in the mirror, 68 in the screen and 181 in the coat. Standard
totals 2,376. Service adds a 66-vertex wardrobe, bringing it to 2,442 before
two reused coaches of 937 each. The coat stand and both sleeves are separate
from the body under the hem. Keep the pole seated inside the waist. The fitting uses local
pivots in placements.json. Yaw is in degrees. The review Blender file
samples B and N locally, while models.json addresses the Quarter sheet.
The Blender lighting rig approximates night. E samples the whole 512²
sheet and keeps a dark reserve. The downstairs core targets one tenth
of upstairs in linear light. Recheck after DDS compression.

The staged profile exercises the native architecture probes on chart meshes.
The two states share 2,014 shell vertices. Construction adds 562 scaffold
and 150 supply vertices. Pillaged adds 280 for fallen timber and tile.
These totals exceed the advisory range. Target hidden ends, scaffold
rails and repeated debris first. Preserve lining, reveals and the two
fittings. Repack UV2 and rebake after edits.

Keep bases.json in the parent directory for the original AE placements.
The Service review shifts only the right coach of the two. Bind the wardrobe
to that coach with shared terrain follow and culling at assembly. The XML
fragments in effects.xml reuse the Tailor timelines and a 0.56 Worked socket
at local (−4, 38, 112.58). Blender volumes show direction only. Never export
them. The damage preview shows the meshes before DefaultBurnMaterial.
Check the screened pillage effect, debris decals, attachments and room
shutdown during integration. The live Quarter audit covers the existing
kit. Keep the installed maps and assets intact until promotion.
