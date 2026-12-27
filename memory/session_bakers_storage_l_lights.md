# Bakers Storage L lighting trial · 27 December 2026

## Service Wind Mill damage fixed

The forced-state gap described below is fixed in CSC_BAKERS_Wind_Mill_2.
Added only the standard mill's CON+PIL and PIL_Decals instances with
Service materials, leaving the previously approved assembly intact.
Both platforms cooked. The installed mill-fix-review copy retained the
prior window assets and Café, with stopped routes regenerated in staging.
The workspace 04 and 05 derived layouts had a trailing blank line and
two empty attachment differences at test time. Preserve ongoing AE edits.
In mill-fix-review/live, compare Pillaged, Day-Pillaged, Standard-Pillaged,
Service-Pillaged, Repaired and Delivery on plot 1137. Confirmed the ruin
with all three flags held high and the return of lights, sails and delivery
on repair. Left DX11 at midnight on the restored Bakers plot.

## Service, damage and repair follow-up

Henno approved the shelter lighting settings on 27 December. No new art
edits in this check. DX11 turn 1, city 65536, plots 1137 Bakers, 1195
Tailors and 1257 Apothecaries, vanilla maximum zoom. Evidence is under
Desktop/Codex/Bakers-Loft-20261227/service-live, prefixed B-, T- and A-.
The 33 midnight captures have matching state readbacks and verified 4K
pixel hashes. The three daylight views are intact Service controls.

The main series holds the three Service source and art properties on for
each Quarter after its standard control. These are visual stress tests.
SetPillaged drives real building and district damage, including both repair
orders. The producer flag changed on each hit and repair. Deliveries
returned with both endpoints intact. Shop lights, worked chimney smoke
and bowl emission go away with damage and return on repair. No turn-based
repair, disaster or economic unlock sweep.

Wind Mill exception with Service forced on through a hit (B-exit).
CSC_BAKERS_Wind_Mill_2.ast lacks the standard CON+PIL and PIL_Decals
geometries and hides all three intact meshes on damage, leaving a gap.
This already exists in HEAD 217823f5. The follow-up cleared the Bakers
overrides, provided a Granary, Feudalism and adjacent farmed wheat, and
observed real stage 2 source/art values 1/1, 0/0 on hit, 1/1 on repair.
The ordinary ruined tower appeared correctly (B-earned-hit). Removing
the farm dropped both flags and the standard hit also showed the ruin.
Treat the gap as a forced-state coverage issue unless it occurs with
normal Service loss. Keep other hero and terrain holds.

## Later permanent update, coffee counter and smoke

The shelter cook supersedes permanent-live. All three donkey exits moved
0.66 AE units inward at intensity 3.05. The Café now has a sixth Bakers
light over the coffee counter. Both the Bakery roof and right Café chimney
use FXm_Chimney_Smoke_Sml_01 at scale 0.68. Keep the Bakery oven smoke.
The Alchemist gradients are now 25% of shift3 in linear light.

The Windows and MacOS builds, calibration and hero reports are under
Desktop/Codex/Bakers-Loft-20261227/shelter. The previous installation
is backed up under shelter-install/before. All seven installed hashes
verified. The standard and Service sources preserve the saved attachment
points. The Bakers and Tailors derived No_Delivery layouts differ from
recent AE base edits, independently of the light changes. Recheck
stopped_deliveries.py after layout edits settle.

After Henno closed FireTuner 2, verified the installed hashes and tested
standard Worked 05 on plot (57,18) in DX11 at vanilla maximum zoom,
midnight and 13:00. Native captures are in shelter-live, with the
Late-Shift-* details under details. The Café coffee can and cups are
visible under shelter. The right Café chimney, Bakery roof and outside
oven have distinct plumes. The aqua and amber fills are fainter. The
Workshop's load emerges from a lit passage. The Mill arch is dimmer at
the threshold and the Herbalist's door is largely edge-on. No bright road
pool at any of the three exits. Left Bakers open at midnight. These are
visual self-checks, with Service and damage transitions still untested.

## Permanent lighting supersedes the previews below

Henno approved the three-Quarter setup including both awning lights.
The shift-live4 preview restored before promotion. Windows and MacOS
art packages are now installed permanently, with their previous files
backed up under Desktop/Codex/Bakers-Loft-20261227/permanent-live/before.
Do not restore the trials. See project/docs/art/quarter-emissive-atlases.md
for placement rules, the nine definitions and the atlas reservation.

The Bakery light moved to (-15.72, -6.69, 2.44), radius 3.55 at intensity
1.85. Only the ground floor window UV3 islands changed in the revision 17
Bakery. The Alchemist receiver gradients are half strength in linear sRGB.
All three strict Quarter checks, the six available native hero audits
and Firaxis calibration passed. DX11 captures live in permanent-live.
See details/DX11-Bakery.png and details/DX11-bowls.png. The DX11 standard
Worked shots show the loaves catching light, dark ground floor windows,
lit upper panes and oven, and less intense amber and aqua receivers.
Use DX11 going forward. The Bakery ASTs gained additional ground wear
after the cook. Preserve those edits. Check Service and damage separately.

Henno requested native in-game screenshots by default for these lighting
checks. Use FireTuner and Civ VI's own screenshot command. Keep comparisons
static and vertically stacked in chat unless he requests an interactive one.

Preview only, pending Henno's review. No production changes. The test used
the Wind Mill and Bakery on Classical Base 03, with two shadowless points
on the Worked storage model. Their local AE offsets from CSC_Storage_L were
(-2.00, 0.40, 4.80) and (0.30, -3.30, 4.80). The initial radius 19,
intensity 7 and attenuation 3.5 flooded the road, arch and silo. Do not copy
Blender's cutoff number into the game's radius.

After testing five settings and an unlit control, the selected Warm trial
uses radius 2.35, intensity 1.6, attenuation 2.5, RGB (255, 161, 67), Night,
ApplyLightMapWeight true. The barrel and floor read through the south
opening at midnight. The roof partly hides the crane side at this angle.
Daylight and midnight checked in DX12. Other states, gameplay placement,
performance and other Quarters are unverified.

Evidence in Desktop/Codex/Bakers-Loft-20261227, especially details/Original.png,
details/midnight.png and details/daylight.png. The variants test package
uses different base combinations to select test lights. Do not ship those
aliases. The helper waits for game exit and restores only unchanged trial
BLPs. Check variants/restored.json before assuming restoration.

## Combined Café preview later on 27 December

The variants session restored successfully. The Bakery counter install then
completed. The current temporary DX12 preview uses that newer baseline.
Henno asked for a modest increase over Warm. Both loft lights now use
radius 2.7, intensity 2.1, attenuation 2.5. One point in the Café extension
uses radius 3.15, intensity 3.2 and attenuation 2.5 at the pergola's local
(41, 104, 19) rotated back by 30 degrees and divided by 10 for AE. All
three share the earlier night settings and colour. No negative lights.
The eight pergola panes alone sample black on UV3. The conversion preserved
the main windows and the 38 standard and 40 Service attachment points.

Use the isolated cafe1 package and cafe-live1 captures in the same study
directory. The before Café shot uses the previous Base 05 Strong test, so
compare loft brightness against variants/final/midnight.png instead.
Matched details are Loft-previous/new and Extension-previous/new in details.
The renderer preview is Worked, Base 05, standard, at maximum zoom.
Check cafe-live1/restored.json on exit. Production art remains unchanged.

## Three-Quarter late shift, 27 December

The Café preview, shift-live1 and shift-live2 restored their original packages.
All experiments use the same isolated study directory, the revision 17
Bakery counter and the Café's black UV3 glass. The standard Worked control
shots are in cafe-live1/previous. Use shift3.py for the
exact test offsets and bindings. No production art has been edited.

The first pass moved the crane light inside the ground-floor arch and
put a warm point inside the amber receiver. In DX12 it lit the plinth
and wall more than the liquid. The Bakery point was too near the dough.
The second pass moved it into the walk-in room, moved the Café light
slightly inward and added a light to each of the three delivery doorways.
The third pass moved the Mill and Herbalist lights nearer the doors.
The lights belong to Worked buildings, independent of the delivery clock.
They do not follow the donkey. All points use Night, light map weighting,
RGB 255/161/67 and attenuation 2.5. None is negative.

| Position | Radius | Intensity |
|---|---:|---:|
| All three L storage lofts | 3.20 | 2.20 |
| All three L storage arches | 3.05 | 2.70 |
| Wind Mill, Textile Workshop and Herbalist loading bays | 3.05 | 2.65 |
| Bakery walk-in | 3.42 | 2.62 |
| Café pergola | 3.72 | 4.10 |
| Tailor counter | 3.05 | 2.40 |
| Fashion House counter | 2.85 | 2.25 |
| Dispensary | 3.10 | 2.35 |

The Alchemist trial uses an empty cell at (384,0) in the shared 512
window sheet for amber and turquoise gradients up to the painted fill
lines. Only 142 isolated UV3 vertices changed on native FGX readback.
Reserve or repack that trial cell and extend the profile before shipping.
The strict Quarter audits and all six available hero audits passed for
shift2 and shift3. Those profiles do not validate the experimental bowl gradients.
No native hero profile exists for the Bakers kit. Twenty-six ASTs checked
for unchanged non-light attachment positions and FX names, including
Service variants. The full layouts use 5, 5 and 4 points respectively.
Test dense placements and GPU cost before production. Standard captures
do not verify Services, damage transitions or repair.

The second preview still used the original shared texture. In addition
to CSC_Lights and Landmarks/CSC_Tilebases, the third preview backs up
and temporarily replaces SHARED_DATA/TEXTURE_CSC_Quarter_Windows_E.
The shift2 and shift3 native Alchemist geometry and UVs compare equal.
Check shift-live3/restored.json after exit before the next install.

Final preview verified in DX12 on plot (57,18), standard Worked Base 05,
one Quarter at a time, at 00:00 and 13:00. The game was left on Bakers
at midnight and maximum zoom. Native images live under shift-live3.
See details/night-BAKERS-exit.png, night-TAILORS-exit.png and
night-APOTHECARIES.png, plus bak3.png, bowls.png and herbalist.png.
The storage interiors are warm without a visible pool on the road.
The visible Bakery timber and bread hold up at gameplay zoom. The awning
obscures the deeper surfaces. The Herbalist bay faces sideways, so the
light reads mainly inside the doors. Aqua is vivid. Seek Henno's review
before adopting the experimental emission or any of the lights.

## Awning preview, 27 December

The shift-live3 session restored its original files. Henno requested a
new light under the Herbalist canopy and relocation of the Bakery point.
The isolated shift4.py starts from shift3. The four changed ASTs are
the standard and Service versions of those two buildings. The Bakery
point is now at (-15.46, -5.85, 2.29), radius 2.95 and intensity 1.85.
The Herbalist point is at (6.43, -18.76, 2.34), radius 3.10 and intensity
2.35. Both use the same warm Night settings. The Herbalist bay light
remains independent. Each full Quarter now has five positive lights.
Both affected Quarter audits and the Herbalist native audit passed.
Check shift-live4/restored.json after the game exits.

Matched standard Worked captures at midnight and 13:00 in shift-live4.
See details/herbalist4.png and details/bak4.png. At maximum zoom the
Herbalist baskets and pots catch the light. The Bakery prep surface
directly under the green stripes is brightest, with softer light on
the curved bread rack. Left Bakers open at midnight for review.
