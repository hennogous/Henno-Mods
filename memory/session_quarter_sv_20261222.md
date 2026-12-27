# Quarter Strategic View, 22 December 2026

Henno wants the upper pillage flame behind the district emblem. Both side
flames stay in front. The Quarter path in `sv_postprocess.py` separates the
bundled plates before fitting them. The 256px building path stays unchanged.
Rebuilt only the visible and revealed pillaged states for Bakers and Tailors
from their completed sprites to retain the original fog grain.

The Apothecaries district now uses the remastered caduceus with a navy rim
and brown contour. The UI-to-SV brightness shift varies by district. Compare
the Campus and Spaceport before applying any blanket adjustment. The editable
three-layer XCF and `_Visible_PreShadow.png` are under Working Files, 2D Art,
Quarters, Apothecaries, StrategicView. Use the existing `--quarter` recipe.
The older shared XCF remains unchanged.

The isolated SDK cook produced 66 entries. All 18 Quarter states resolved
through the ArtDefs and XLP, with matching DDS and PNG pixels. Twelve SV
tests passed. The review sheets, original pillage PNG backups and cook log
are in Desktop/Codex/Apothecaries-SV-district-references. No in-game check.

Installed the updated CSC_Districts and CSC_StrategicView ArtDefs and the
Windows and MacOS Strategic View BLPs in the local Civ Supply Chains mod.
Verified all 18 bindings against the installed files and existing dependency
manifest. The previous four files are in the review folder's installed-before
directory. No other installed files changed.
