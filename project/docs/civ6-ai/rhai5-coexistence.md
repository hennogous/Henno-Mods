# AI Full and RHAI5 coexistence

## Repeat benchmark on seed 71226097

Both games completed Small Continents at Online speed through turn 250
with the same six leaders, CSC build and CE binary. The RHAI5 arm used
v5.32. The comparison counts Services on the shared turns 2–249. The
combined game took a verified turn-250 autosave and physical census,
with its last readable Service observation on turn 249.

| Metric | Full | Full + RHAI5 |
|---|---:|---:|
| Storekeeper turns | 2,116 | 0 |
| Innkeeper turns | 293 | 0 |
| Stage Manager turns | 62 | 0 |
| **Total Service turns** | **2,471** | **0** |
| Distinct operating links | 25 | 0 |
| Bakers / Tailors foundations | 20 / 4 | 10 / 4 |
| Foundations beside owned Base | 24/24 | 3/14 |
| Foundations at +3 adjacency or higher | 15 | 2 |
| Foundations on previously backed Full sites | 24 | 1 |
| Foundations attributed to RHAI5's direct planner | — | 14/14 |
| Cities held by the original AI at turn 250 | 46 | 66 |
| Mean elapsed turn on 191 common popup-free intervals | 7.17 s | 14.16 s |
| Maximum on those intervals | 20.68 s | 63.67 s |

Standalone Full had 23 operating links at turn 250, bringing its full
count to 2,494 Service turns. The combined game had one intact Bakers
with a working Base improvement and an adjacent Stage 2 host at turn
250. It had a Mill and still needed the customer building. No intact
Tailors in that game's final census had adjacent Base. All five
original AI players survived in both games.

The two openings shared terrain, features and rivers. The RHAI5
opening had different resources on 23 plots and different starts for
all six leaders. The repeated Service gap describes the two whole
game configurations. The individual placement receipts independently
show which planner selected the Quarter footprints.

Shadow archives are `csc-full-standalone-online-71226097` and
`csc-full-rhai5-repeat-online`. The turn-250 save SHA-256 prefixes are
`4ad1b9caf0a8` and `95539fa31b54`, respectively.

## The placement collision

On Small Continents seed `51226097`, RHAI5 v5.32's Lua district planner
directly placed all 12 CSC Quarter foundations in the combined game.
Only four had owned Base materials. On turn 14 it placed an unsupplied
Bakers at Nidaros on plot 1193 while Full offered plot 1342 at +3. It
also placed an unsupplied Bakers at Tenochtitlan on plot 1324 while Full
offered plots 1397 and 1472 at +3. A native production contract can
still finish a district on a footprint RHAI5 already selected. See the
[foundation and chain audit](benchmark-51226097.md#why-full--rhai5-recorded-zero-service-turns).

RHAI5 registers ordinary population-limited districts in its initial
candidate list and calls `CreateIncompleteDistrict` after its own
comparison. It can also move an unstarted native foundation through a
separate pass. CSC Full updates the native district valuation and relies
on the engine to select the footprint. The direct Lua call avoids the
native comparison that consumes the CSC site value and material penalty.

## Compatibility tests

The turn-30 isolation replay used the original turn-one save on seed
`51226097` in both arms. With RHAI5's direct district planner enabled, AI
players placed six Quarter foundations, two beside owned Base. The
replay reproduced the original four turn-14 placements. With the
planner disabled, RHAI5's other data still loaded, and CSC recorded
native score writes. The AI placed zero Quarters by turn 30. Meroë,
Nidaros and Tenochtitlan continued to select units and buildings in this
window. The full planner-disabled replay used the same opening through
turn 250 and recovered from the observer's defeat with a turn-170 save.
It founded one Quarter, a Bakers on turn 197 beside both Base and
Specialty materials. It recorded zero Service turns. The original
planner-enabled run had 12 Quarter foundations and also recorded zero
Service turns. Turning off RHAI5's direct district planner removed the
placement collision but did little to deliver competitive Quarter
investments on this opening.

The first cue replay kept RHAI5's direct planner enabled. It gave
Nidaros and Tenochtitlan a city-specific +3 private river adjacency
for Bakers through turn 20. The native preview rose by three on the
intended river alternatives and the cue cleared on turn 21. RHAI5
changed its preferred purchase to a river plot with nearby Bakers
materials in both cities. Neither bought the plot in that window. Both
placed the same unsupplied foundation as the control on turn 21,
seven turns later. This shows a native preference can change RHAI5's
site comparison and that ownership and cue lifetime affect follow-through.

A second replay held the same cue through turn 50. Nidaros directly
placed its Bakers on the owned, supplied plot 1342 on turn 47, the
same plot Full had backed. Tenochtitlan's preferred unowned plot was
still unpurchased, and it placed the original plot 1324 on turn 24
while the cue was active. A signal can improve a real RHAI placement,
and the better supplied site still has to get through RHAI's land and
wait limits. The next full-game candidate reuses Lite's bounded
Quarter placement cues with AI Full and RHAI5 present, leaving the
other Lite interventions out of this comparison.

1. **Isolate the direct planner.** On the same archived opening and
   with all other RHAI5 and CSC rules held fixed, set the existing
   `RH_DPLAN_ENABLED` parameter to `0` before gameplay initializes.
   Compare the early Nidaros and Tenochtitlan choices. Record candidate
   sites, the native choice or reason it was skipped, foundations and
   which district took the slot. The flag also stops RHAI5 district
   relocation and its district planner's related routines. Use this
   comparison to identify the effect of the component as a whole.
2. **Test a shared site preference.** RHAI5's `RH_DPL.Adj` reads
   `GetAdjacencyYield` for every registered yield. Test a bounded CSC
   private adjacency signal on one legal supported Quarter footprint
   and one mapped customer placement. Compare the exact site ranking,
   actual foundation and any later relocation. Keep the existing
   district's intrinsic adjacency in the comparison. Verify that a
   prospective customer cannot take a last working supplier and that
   the extra signal does not count twice in Full's native path.
3. **Verify follow-through.** If the combined planner can secure the
   sites, trace an eligible Mill or Workshop and its customer building
   through production. Test a separate bounded queue offer only where
   the producer is the remaining link. Count realised Service turns
   and intact supply, with ordinary construction and turn time as
   regression checks.

A cooperative RHAI5 integration could read CSC's site preference and
supplier protection before committing a footprint. The same contract
would have to cover relocation, and its protection must be checked
before removing the original foundation. Excluding CSC types from
RHAI5's initial list alone leaves its relocation pass and the risk that
it fills the last district slot with another project.
