# Player site captures, 30 December 2026

Captured 57 site photos from a temporary Brazil test game on 488e9967 using FireTuner, native screenshot and screenshot noui, current CSC gameplay and installed art. The six city layouts were prepared through Lua on a generated map. They are illustrative test positions, not a played campaign. Use design/images/screenshots.json and design/README.md to maintain the galleries. The local Desktop/Codex/CSC-site-photos/session request logs have the camera, city setup and UI commands. The temporary package was retired, the original preferences and autosaves verified and all 79 task TGAs removed. No desktop automation.

* PlotToolTip's FetchData, FetchAdditionalData and View worked for native tile tooltips. Standard control hover text on pins and map tacks still needs a player capture. For another session, check that the target state is live and use the owning test session’s restoration workflow.
* Confirmed the matched São Paulo Wheat Farm readout of 3 Food and 1 Production before the Wind Mill, then 3 Food, 2 Production and 1 Gold. Rio’s Wheat and Porto Alegre’s Rice did not display the expected increase during this turn-one setup. Check again in an established game after the turn advances, recording ownership, distance and active modifiers before drawing gameplay conclusions.
* Extended Policy Cards with Better Report Screen logged six forecast failures at CSC_PolicyCardEstimates.lua line 81. Aesthetics, Assize of Bread, Cloth Halls, Naval Infrastructure, Scripture and Town Charters. UI CityDistricts had Members but no GetDistrictByIndex. Check the Lupa fixture alongside any repair, then retest the real Government screen. No gameplay or UI mod files changed during the site work.

## Follow-up, 31 December

Replayed the same seed in DX11. The policy fix and forecast results are in
[the adapter notes](../project/docs/integrations/csc-policy-card-estimates.md).

For future material captures, acquire outer tiles with the normal
`CityCommandTypes.PURCHASE` command, as in `project/tools/qa/tailors_native.py`.
Direct WorldBuilder ownership showed a valid improvement at the root of
the Mill's return effect, but no subject for the child single-plot yield.
The same tile and Mill with normal purchase gave one subject and both returns.
Use the UI plot readout after closing any natural wonder popup.

| UI test tile | WorldBuilder | Normal purchase |
| --- | --- | --- |
| Wheat 829, Wind Mill | 4 Food, 1 Production, 1 Gold | 4 Food, 2 Production, 2 Gold |
| Rice 1070, Water Mill | 4 Food | 4 Food, 1 Production, 1 Gold |

The Rice Farm still failed with a Citizen locked and after repeating the
WorldBuilder grant. Both comparisons kept the Quarter and City Center fixed.
Purchased Cotton 739 also paid +1 Production and +1 Gold after the Workshop
opened and retained the tile bonus when unworked. This isolates a test setup
problem on turn one. It does not establish behavior after save/load or capture.
Evidence is under Desktop/Codex/CSC-site-photos/retest (request logs).
