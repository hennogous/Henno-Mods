# Apothecary Worked review, 22 December

The first foundation review is in Desktop/Codex/CSC-Apothecary-Dispensing-Hall/Foundation-14.
Use Standard.blend and Service.blend with scene property Night at 0 or 1.
These supersede Barrel-13. The earlier Game-11 decoder overwrites UV2 and UV3
with placeholders. Use the Foundation-14 decoder and run audit.py after
surfaces.py. The stage folder also contains a temporary preview assembly.
Retain the separate ground bench pivot and the native barrel on the terrace.
Do not ship the preview ArtDef overrides.

Both use the same local Cycles bake with the old value wash applied once.
The cart and ground bench have independent charts and cast no baked shadows
on the shared building. The hall and terrace reach −30, stairs and piers
−22, threshold and counter −18. UV3 uses the second shared window cell.
The standard export is 2,066 vertices plus 244 for the bench and 12 for
the cobbles. The alternate adds 504 for the cart. The Pantry barrel is shared.

The full-detail model was captured in game using a disposable package built
on main 99455fa8. See shots/verified.json and the four *-game.png crops.
Standard and Surgeon use Classical 03 by day and night. The temporary
landmark redirects select them via two eras for testing only. No production
installation or commit. Budget-15 is a separate, unapproved working test.
CON/PIL, riverbank checks, final quarter atlas and Working Files remain open.

## 23 December review

Continue from the sibling Sign-16 folder, Standard.blend and Service.blend.
Henno wanted a distinct Apothecary emblem. The blue-banded lidded pharmacy
jar repeats the counter stock. Leave the mortar and pestle to the Herbalist.
The Bakery sign and bracket fit into the two unused areas beside the attic
louvre on the same 512² sheet. Preserve these islands when repacking.
The stone arch and jambs stand 5.4 units proud. End the contrasting roof
caps at the hip. The Apothecary E cell uses a wider amber glow. The
Herbalist cell remains untouched.

The source Classical 03 base now has the 02 Tree_B_Lg and Shrub_90_Curve_End
in the road triangle with the original optional culling. The preview cart
is at (−125, −96.3, 0), 40 degrees, to keep cargo visible past the tree.
Game captures are Sign-16/*-game.png. Only the disposable preview was enabled
on the main 99455fa8 build. The turn-136 save took 96.6 seconds to reach the
FireTuner contexts, 139.3 seconds including launch and setup.
The reviewed geometry is 2,411 / 2,915 vertices including the bench and
cobbles. Budget-15 predates the new sign and arch. Keep it separate.
