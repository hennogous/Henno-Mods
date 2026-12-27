# Tailor • Standard and Sacristan

See [production](production.md) for the active pair, rebuild sequence and
verification scope. Pair 16 uses the approved 14D profile, a rounded tiled
ridge, front oriel with a violet flower box and one left dormer. Both
variants have a kiosk. The Sacristan changes its stock and adds a cart.
The [review record](../../../../memory/hero_reviews/CSC_TAILORS_Tailor.json)
tracks the remaining gameplay tests and art decisions.

## Historical Standard blockout 05

Open Tailor-Standard.blend in Blender 5.1. The editable house, stair,
shop and working yard share one parent. The cobbles retain their saved
placement. The isolated file has a review ground and packed images.
The Quarter renders use separate scenes. See the [brief](../../../docs/art/tailor-research.md).

Review the three roof heights, visibility of the tunics from the street,
and the path between the fitting stand and the door. The Standard study uses
a new painted sheet for plaster, stone, oak and turquoise cloth alongside
the painted Textile Workshop sheet and shared AE prop materials.
Flat-Tiles.png is the original ImageGen painting. The Blender study uses
the first twelve complete rows, with seams aligned at the landing apron.
Colour multipliers come from the Standard kit regions sampled by
`../textile/register_paint.py`. Compare the roof against the Workshop in
both layouts. The curved caps catch extra light on their painted highlights,
so the study reduces their brightness in the sunlit preview.
The study has no production atlas, damage states, night setup or export.

The stair rises 36.64 units over a run of 36. The gallery pass writes
stair-counts.json for the flight and landing, excluding the tunic and peg.
Run count alone to skip rendering. The split estimate counts unique vertex,
UV and corner normal combinations per mesh. It does not include tangents
or any optimisations by the game exporter. Drop the study bevels and
consolidate hidden faces before setting a production budget.

## Rebuild on Shadow

Run from the solution root with host Python and Blender 5.1. Choose a fresh
review folder outside the mod. The two pose files hold sampled Standard
Workshop delivery geometry for the two layouts. Replace the samples and
check the placement transform if the Workshop route or placement changes.

```powershell
$review = "$HOME/Desktop/Codex/CSC-Tailor-Research-20261225/Blockout-05"
$w = "$HOME/Desktop/Codex/Tailor-study-$(Get-Date -Format yyyyMMdd-HHmmss)"
$tools = "project/tools/art/tailor"
$b = "C:/Program Files/Blender Foundation/Blender 5.1/blender.exe"
New-Item -ItemType Directory -Path $w -ErrorAction Stop
foreach ($file in "Workshop.png","Tailor-paint.png","Flat-Tiles.png","poses3.npz","poses5.npz") {
    Copy-Item "$review/Source/$file" $w -ErrorAction Stop
}
python -B "$tools/prepare.py" --mod "Civ Supply Chains" --out $w
if ($LASTEXITCODE) { throw "Preparation failed" }
foreach ($mode in "gallery","03","05","heights") {
    & $b -b --factory-startup --python-exit-code 1 -P "$tools/blockout.py" -- $w $mode
    if ($LASTEXITCODE) { throw "Render failed for $mode" }
}
& $b -b "$w/Tailor-Standard.blend" --python-exit-code 1 -P "$tools/check_blend.py"
```

Check reopened.json for the peak, packed image count and 31 surface probes.
They include sightlines through both shop openings, the interior face
of the timber-framed gable, the projecting window, the flue cap and the passage
beside the counter. One street ray meets the hanging sign. The adjacent ray
and a probe behind the sign check the exposed masonry. The heights pass
includes the saved Apothecary and Bakery at the same camera scale.
Check site-03.json and site-05.json for static mesh intersections and both
body and load results at 2,041 samples each. Static testing omits decal cards
and the parked donkey. The Pantry Hex is a guide in the site views only.
The strict Quarter audit covers the current registered bases. The native
hero audit, exported geometry, terrain, culling and in-game checks remain
production work after review.
